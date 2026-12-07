"""Download Fraunces + Plus Jakarta Sans for the site and Figma.

Fraunces: variable display serif (normal + italic)
Plus Jakarta Sans: variable UI/body sans
IBM Plex Mono TTFs are fetched for the Figma bundle as well.

All typefaces are SIL Open Font License. Site gets WOFF2 (latin);
Figma gets TTF files so text remains editable after import.
"""
from __future__ import annotations

import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_FONTS = ROOT / "site" / "assets" / "fonts"
FIGMA_FONTS = ROOT / "figma" / "fonts"
SITE_FONTS.mkdir(parents=True, exist_ok=True)
FIGMA_FONTS.mkdir(parents=True, exist_ok=True)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
CSS_URL = (
    "https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@"
    "0,9..144,300..700;1,9..144,300..700"
    "&family=Plus+Jakarta+Sans:wght@300..800&display=swap"
)

WOFF_TARGETS = {
    ("Fraunces", "normal"): "fraunces-variable-latin.woff2",
    ("Fraunces", "italic"): "fraunces-italic-variable-latin.woff2",
    ("Plus Jakarta Sans", "normal"): "plus-jakarta-sans-variable-latin.woff2",
}

TTF_SOURCES = {
    "Fraunces-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/fraunces/"
        "Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf"
    ),
    "Fraunces-Italic-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/fraunces/"
        "Fraunces-Italic%5BSOFT,WONK,opsz,wght%5D.ttf"
    ),
    "PlusJakartaSans-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/plusjakartasans/"
        "PlusJakartaSans%5Bwght%5D.ttf"
    ),
    "PlusJakartaSans-Italic-Variable.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/plusjakartasans/"
        "PlusJakartaSans-Italic%5Bwght%5D.ttf"
    ),
    "IBMPlexMono-Regular.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/"
        "IBMPlexMono-Regular.ttf"
    ),
    "IBMPlexMono-Medium.ttf": (
        "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/"
        "IBMPlexMono-Medium.ttf"
    ),
}


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def main() -> None:
    css = fetch(CSS_URL).decode("utf-8")
    blocks = re.findall(r"@font-face\s*\{([^}]+)\}", css)
    found: list[str] = []
    for block in blocks:
        # Keep only the latin subset: it ends at U+FFFD and begins at U+0000.
        if "U+0000-00FF" not in block:
            continue
        family = re.search(r"font-family:\s*'([^']+)'", block)
        style = re.search(r"font-style:\s*([^;]+);", block)
        url = re.search(r"url\((https://[^)]+\.woff2)\)", block)
        if not (family and style and url):
            continue
        key = (family.group(1), style.group(1).strip())
        filename = WOFF_TARGETS.get(key)
        if not filename:
            continue
        target = SITE_FONTS / filename
        if not target.exists() or target.stat().st_size < 5000:
            target.write_bytes(fetch(url.group(1)))
        found.append(filename)
        print(f"site  {filename}: {target.stat().st_size // 1024} KB")

    missing = set(WOFF_TARGETS.values()) - set(found)
    if missing:
        print("MISSING WOFF2:", sorted(missing))

    for filename, url in TTF_SOURCES.items():
        target = FIGMA_FONTS / filename
        if target.exists() and target.stat().st_size > 10000:
            print(f"figma {filename}: exists")
            continue
        try:
            target.write_bytes(fetch(url))
            print(f"figma {filename}: {target.stat().st_size // 1024} KB")
        except Exception as exc:  # noqa: BLE001
            print(f"figma {filename}: FAILED {exc}")


if __name__ == "__main__":
    main()
