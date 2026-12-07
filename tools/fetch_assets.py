"""Fetch and optimise Kuroki Tours photography and fonts.

Photos: Unsplash (Unsplash License, free to use, attribution appreciated).
Outputs responsive JPEG variants into site/assets/img.
"""
from __future__ import annotations

import io
import os
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "site" / "assets" / "img"
FONT_DIR = ROOT / "site" / "assets" / "fonts"
IMG_DIR.mkdir(parents=True, exist_ok=True)
FONT_DIR.mkdir(parents=True, exist_ok=True)

PHOTOS = [
    # slug, unsplash id, alt, use
    ("tokyo-dusk", "photo-1513407030348-c983a97b98d8",
     "Tokyo skyline at dusk with Tokyo Tower rising above the city", "hero"),
    ("fuji-dawn", "photo-1578637387939-43c525550085",
     "Mount Fuji at dawn with a clear sky above the summit", "cta"),
    ("yokocho", "photo-1533050487297-09b450131914",
     "A narrow Tokyo yokocho alley lit by paper lanterns at night", "route-essential"),
    ("shibuya", "photo-1540959733332-eab4deabeeaf",
     "Shibuya Crossing at night with neon screens and crowds", "route-explorer"),
    ("kyoto-lane", "photo-1493780474015-ba834fd0ce2f",
     "Two people in kimono walking through a stone-paved Kyoto lane", "route-immersion"),
    ("shinjuku", "photo-1542051841857-5f90071e7989",
     "Shinjuku street at night with bright signs and traffic", "city-tokyo"),
    ("kyoto-pagoda", "photo-1545569341-9eb8b30979d9",
     "Kyoto pagoda overlooking the city at sunset", "city-kyoto"),
    ("osaka-tower", "photo-1590559899731-a382839e5549",
     "Shinsekai street in Osaka with Tsutenkaku tower above", "city-osaka"),
    ("yasaka", "photo-1493976040374-85c8e12f0c0e",
     "Yasaka pagoda at the end of a lantern-lit Kyoto street", "editorial"),
    ("torii-tunnel", "photo-1478436127897-769e1b3f0f36",
     "Vermilion torii gates forming a tunnel at Fushimi Inari", "editorial"),
    ("torii-path", "photo-1601823984263-b87b59798b70",
     "A quiet forest path lined with small torii gates", "about"),
    ("art-lanterns", "photo-1554797589-7241bb691973",
     "A dark gallery filled with suspended glowing lanterns", "gallery"),
    ("ramen", "photo-1569718212165-3a8278d5f624",
     "A bowl of ramen with egg and chopsticks on a wooden table", "gallery"),
    ("sakura", "photo-1524413840807-0c3cb6fa808d",
     "A tunnel of cherry blossoms lit at night", "gallery"),
    ("shotengai", "photo-1480796927426-f609979314bd",
     "A neighbourhood shopfront in Japan with signs and bicycles", "gallery"),
    ("fuji-pagoda", "photo-1528164344705-47542687000d",
     "Chureito Pagoda with Mount Fuji in the distance", "gallery"),
    ("fuji-water", "photo-1570459027562-4a916cc6113f",
     "Mount Fuji reflected across still water", "contact"),
    ("lantern-alley", "photo-1528360983277-13d401cdc186",
     "A narrow night alley with a red paper lantern and signs", "map"),
    ("tokyo-night", "photo-1493514789931-586cb221d7a7",
     "Tokyo at night seen from above, streets glowing", "detail"),
    ("tokyo-tower", "photo-1536098561742-ca998e48cbcc",
     "Tokyo Tower at sunset reflected in the water", "detail"),
    ("sushi", "photo-1554502078-ef0fc409efce",
     "A platter of sushi on a dark restaurant table", "detail"),
    ("cherry", "photo-1522383225653-ed111181a951",
     "Close-up of pale cherry blossoms against a blue sky", "detail"),
    ("tokyo-day", "photo-1531219572328-a0171b4448a3",
     "Tokyo skyline in daylight under a blue sky", "detail"),
    ("hibiscus", "photo-1490806843957-31f4c9a91c65",
     "Mount Fuji framed by pink cherry blossoms", "detail"),
]

WIDTHS = [2400, 1600, 900]


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "image/*"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def main() -> None:
    manifest = []
    for slug, photo_id, alt, use in PHOTOS:
        existing = [w for w in WIDTHS if (IMG_DIR / f"{slug}-{w}.jpg").exists()]
        if not existing:
            url = f"https://images.unsplash.com/{photo_id}?w=2600&q=88&fm=jpg&fit=max"
            print(f"downloading {slug} …")
            try:
                data = download(url)
            except Exception as exc:  # noqa: BLE001
                print(f"  FAILED {slug}: {exc}")
                continue
            with Image.open(io.BytesIO(data)) as image:
                image = image.convert("RGB")
                for width in WIDTHS:
                    if width > image.width:
                        continue
                    height = round(image.height * width / image.width)
                    resized = image.resize((width, height), Image.Resampling.LANCZOS)
                    out = IMG_DIR / f"{slug}-{width}.jpg"
                    resized.save(out, "JPEG", quality=84, optimize=True, progressive=True)
                    print(f"  {out.name}: {resized.width}x{resized.height} {out.stat().st_size // 1024} KB")
        existing = [w for w in WIDTHS if (IMG_DIR / f"{slug}-{w}.jpg").exists()]
        if not existing:
            print(f"  SKIPPED {slug}: no output")
            continue
        with Image.open(IMG_DIR / f"{slug}-{max(existing)}.jpg") as image:
            manifest.append({
                "slug": slug,
                "photo_id": photo_id,
                "alt": alt,
                "use": use,
                "source": f"https://unsplash.com/photos/{photo_id}",
                "width": image.width,
                "height": image.height,
            })
    print(f"\n{len(manifest)} images ready")
    (ROOT / "tools" / "photo-manifest.json").write_text(
        __import__("json").dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
