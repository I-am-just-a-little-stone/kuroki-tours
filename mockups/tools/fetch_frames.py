"""Generate transparent device frames for the Kuroki mockup set via SetGet.

SetGet (https://setget.net/tools/device-mockup) is a free online tool with a
no-key HTTP API. Each screenshot is uploaded, framed, and downloaded as a PNG
with a transparent backdrop so it can be composed onto Kuroki layouts.

Usage: python mockups/tools/fetch_frames.py [--force]
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
OUT = ROOT / "frames"
OUT.mkdir(parents=True, exist_ok=True)

API = "https://setget.net/v1/tools/device-mockup"
DROP = "https://setget.net/drop/"

JOBS = [
    ("home-desktop", "home-desktop.png", "browser", "dark"),
    ("home-mobile", "home-mobile.png", "phone", "dark"),
    ("destinations-desktop", "destinations-desktop.png", "browser", "dark"),
    ("guide-kyoto-mobile", "guide-kyoto-mobile.png", "phone", "dark"),
    ("map-desktop", "map-desktop.png", "browser", "dark"),
    ("packages-desktop", "packages-desktop.png", "browser", "dark"),
    ("package-imersao-mobile", "package-imersao-mobile.png", "phone", "dark"),
    ("seasonal-tablet", "seasonal-tablet.png", "tablet", "dark"),
    ("admin-desktop", "admin-desktop.png", "browser", "dark"),
    ("journal-mobile", "journal-mobile.png", "phone", "dark"),
    ("contacto-desktop", "contacto-desktop.png", "browser", "dark"),
    ("guide-kyoto-desktop", "guide-kyoto-desktop.png", "browser", "dark"),
    ("map-desktop-light", "map-desktop.png", "browser", "light"),
    ("admin-desktop-light", "admin-desktop.png", "browser", "light"),
    ("admin-pages-light", "admin-pages.png", "browser", "light"),
    ("contacto-desktop-light", "contacto-desktop.png", "browser", "light"),
    ("packages-desktop-cards", "packages-desktop-scroll-1500.png", "browser", "dark"),
]


def curl(*args: str, timeout: int = 150) -> str:
    proc = subprocess.run(
        ["curl.exe", "-sS", "--max-time", str(timeout), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"curl failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc.stdout


def upload(path: pathlib.Path) -> str:
    text = curl("-H", "Expect:", "-T", str(path), DROP)
    match = re.search(r"ref\s+([A-Za-z0-9_-]+/f1)", text)
    if not match:
        raise RuntimeError(f"no ref in upload response: {text[:500]}")
    return match.group(1)


def frame(ref: str, device: str, frame_color: str) -> dict:
    payload = {
        "input": {
            "image": ref,
            "device": device,
            "frame": frame_color,
            "background": "transparent",
            "padding": 0,
            "shadow": False,
            "format": "png",
        },
        "wait": 30,
    }
    with tempfile.NamedTemporaryFile(
        "w", suffix=".json", delete=False, encoding="utf-8"
    ) as handle:
        json.dump(payload, handle)
        body_path = pathlib.Path(handle.name)
    try:
        text = curl(
            "-X",
            "POST",
            API,
            "-H",
            "Content-Type: application/json",
            "--data-binary",
            f"@{body_path}",
        )
    finally:
        body_path.unlink(missing_ok=True)
    data = json.loads(text)
    if "error" in data:
        raise RuntimeError(json.dumps(data["error"])[:500])
    return data


def download(url: str, path: pathlib.Path) -> None:
    curl("-L", url, "-o", str(path), timeout=120)


def main() -> None:
    force = "--force" in sys.argv
    meta = {}
    for name, filename, device, color in JOBS:
        dest = OUT / f"{name}.png"
        if dest.exists() and not force:
            print(f"skip   {name} (already framed)")
            continue
        raw = RAW / filename
        if not raw.exists():
            print(f"missing {raw}")
            continue
        last_error = None
        for attempt in range(1, 4):
            try:
                ref = upload(raw)
                data = frame(ref, device, color)
                result = data["files"][0]
                download(result["url"], dest)
                info = data.get("result", {})
                meta[name] = {
                    "device": device,
                    "width": info.get("width"),
                    "height": info.get("height"),
                    "screen": info.get("screen"),
                    "source": filename,
                }
                print(
                    f"ok     {name:26s} {info.get('width')}x{info.get('height')} "
                    f"({dest.stat().st_size / 1024:.0f} KB)"
                )
                break
            except Exception as exc:  # noqa: BLE001 - retry the online tool
                last_error = exc
                print(f"retry  {name} attempt {attempt}: {exc}")
                time.sleep(2 * attempt)
        else:
            print(f"FAIL   {name}: {last_error}")
    meta_path = OUT / "frames.json"
    if meta:
        existing = {}
        if meta_path.exists():
            try:
                existing = json.loads(meta_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                existing = {}
        existing.update(meta)
        meta_path.write_text(
            json.dumps(existing, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    print(f"metadata -> {meta_path}")


if __name__ == "__main__":
    main()
