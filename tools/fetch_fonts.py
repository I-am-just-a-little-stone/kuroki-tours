"""Download the latin woff2 files for the site's typefaces."""
from __future__ import annotations

import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "assets" / "fonts"
OUT.mkdir(parents=True, exist_ok=True)

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
CSS_URL = (
    "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1"
    "&family=Manrope:wght@200..800&family=IBM+Plex+Mono:wght@400;500&display=swap"
)

# family, style, weight substring -> output filename
WANTED = {
    ("Instrument Serif", "normal", "400"): "instrument-serif-regular.woff2",
    ("Instrument Serif", "italic", "400"): "instrument-serif-italic.woff2",
    ("Manrope", "normal", "200 800"): "manrope-variable.woff2",
    ("IBM Plex Mono", "normal", "400"): "ibm-plex-mono-400.woff2",
    ("IBM Plex Mono", "normal", "500"): "ibm-plex-mono-500.woff2",
}


def main() -> None:
    request = urllib.request.Request(CSS_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=30) as response:
        css = response.read().decode("utf-8")

    blocks = re.findall(r"@font-face\s*\{([^}]+)\}", css)
    found = {}
    for block in blocks:
        if "unicode-range" not in block or "U+0000-00FF" not in block:
            continue  # latin subset only
        family = re.search(r"font-family:\s*'([^']+)'", block)
        style = re.search(r"font-style:\s*([^;]+);", block)
        weight = re.search(r"font-weight:\s*([^;]+);", block)
        url = re.search(r"url\((https://[^)]+\.woff2)\)", block)
        if not (family and style and weight and url):
            continue
        key = (family.group(1), style.group(1).strip(), weight.group(1).strip())
        if key in WANTED:
            found[WANTED[key]] = url.group(1)

    for filename, url in found.items():
        target = OUT / filename
        if target.exists() and target.stat().st_size > 1000:
            print(f"exists {filename}")
            continue
        request = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(request, timeout=30) as response:
            target.write_bytes(response.read())
        print(f"saved {filename} ({target.stat().st_size // 1024} KB)")

    missing = set(WANTED.values()) - set(found)
    if missing:
        print("MISSING:", ", ".join(sorted(missing)))


if __name__ == "__main__":
    main()
