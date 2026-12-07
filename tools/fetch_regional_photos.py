"""Fetch and optimise a broader Japan photography set from Wikimedia Commons.

Each selected image is downloaded at 2600 px, resized to 2400/1600/900 JPEG
variants, and recorded with author/licence metadata for the credits file.
"""
from __future__ import annotations

import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "site" / "assets" / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)
UA = "KurokiConcept/1.0 (portfolio project; hello@kurokitours.com)"

# slug, Commons file title, alt text, usage
PHOTOS = [
    ("hokkaido-shiretoko", "File:140829 Track Near Furepe Falls Shiretoko Hokkaido Japan00s3.jpg",
     "The forested Shiretoko coast in Hokkaido", "region-hokkaido"),
    ("hokkaido-daisetsuzan", "File:姿見の池からの旭岳.jpg",
     "Mount Asahidake reflected in a pond in Daisetsuzan", "region-hokkaido"),
    ("hokkaido-furano", "File:Lavender fields, Furano (48254611081).jpg",
     "Rows of lavender in bloom in Furano, Hokkaido", "region-hokkaido"),
    ("hokkaido-sapporo", "File:SapporoCity Skylines2020.jpg",
     "Sapporo skyline beneath the mountains", "region-hokkaido"),
    ("tohoku-ginzan", "File:銀山温泉 Ginzan Onsen (7809473788).jpg",
     "Lantern-lit ryokan facades along the Ginzan Onsen river", "region-tohoku"),
    ("tohoku-hirosaki", "File:Hirosaki-castle Aomori with Sakura blossoms.jpg",
     "Hirosaki Castle surrounded by cherry blossoms", "region-tohoku"),
    ("tohoku-matsushima", "File:211030 Kameshima Matsushima Miyagi pref Japan01n.jpg",
     "Pine-covered islands in Matsushima Bay", "region-tohoku"),
    ("kanto-nikko", "File:Nikko Toshogu Yomeimon Gate 2024.jpg",
     "The richly carved Yomeimon Gate at Nikko Toshogu", "region-kanto"),
    ("kanto-hakone", "File:Hakonejinja -01.jpg",
     "The lakeside torii of Hakone Shrine", "region-kanto"),
    ("kanto-tokyo", "File:Minato City, Tokyo, Japan (Night).jpg",
     "Tokyo Tower and the Minato skyline at night", "region-kanto"),
    ("chubu-shirakawago", "File:2024-10-25 Shirakawa-go 1.jpg",
     "Gassho-zukuri farmhouses in autumn at Shirakawa-go", "region-chubu"),
    ("chubu-kamikochi", "File:Kamikochi - Kamikochi6529.jpg",
     "The clear Azusa River running through Kamikochi", "region-chubu"),
    ("chubu-kenrokuen", "File:20190705 Kenroku-en-5.jpg",
     "A pond and pines in Kenroku-en garden, Kanazawa", "region-chubu"),
    ("chubu-takayama", "File:Takayama's Early Winter Welcome (NE).jpg",
     "Timber houses and sake breweries in Takayama old town", "region-chubu"),
    ("kansai-kyoto", "File:Kiyomizu-dera, Kyoto, November 2016 -01.jpg",
     "Kiyomizu-dera temple above a sea of autumn leaves", "region-kansai"),
    ("kansai-nara", "File:20190121 Nara deer-3.jpg",
     "A deer standing between the trees of Nara Park", "region-kansai"),
    ("kansai-osaka", "File:Osaka Dotonbori yoru.jpg",
     "Neon signs reflected in the Dotonbori canal at night", "region-kansai"),
    ("chugoku-miyajima", "File:Itsukushima Shrine Torii Gate (13890465459).jpg",
     "The floating torii gate of Itsukushima Shrine, Miyajima", "region-chugoku"),
    ("shikoku-iya", "File:Iya Valley seen from the Iya Valley Observatory 001.jpg",
     "Forested ridges of the Iya Valley seen from above", "region-shikoku"),
    ("shikoku-naoshima", "File:Beachside Torii, Naoshima.jpg",
     "A small torii gate on the shore of Naoshima", "region-shikoku"),
    ("kyushu-yakushima", "File:Yakushima.jpg",
     "Ancient cedar forest on Yakushima", "region-kyushu"),
    ("kyushu-kurokawa", "File:Kurokawa-Onsen Light-up.jpg",
     "Warm lights along the river in Kurokawa Onsen", "region-kyushu"),
    ("kyushu-aso", "File:Mount Aso from Aso Volcano Museum.jpg",
     "The volcanic caldera of Mount Aso", "region-kyushu"),
    ("okinawa-kerama", "File:Okinawa kerama islands.jpg",
     "Turquoise water and white sand in the Kerama Islands", "region-okinawa"),
    ("season-spring", "File:Mount Fuji April Cherry Blossom.jpg",
     "Mount Fuji framed by cherry blossoms in spring", "season-spring"),
    ("season-summer", "File:Kouno Summer Festival Fireworks 2019.jpg",
     "Fireworks over a Japanese summer festival", "season-summer"),
    ("season-autumn", "File:Autumn Leaves in Kiyomizudera Temple 2.JPG",
     "Maple leaves around Kiyomizu-dera in autumn", "season-autumn"),
    ("season-winter", "File:Shirakawa-go 20170202.jpg",
     "Shirakawa-go's thatched houses under deep winter snow", "season-winter"),
    ("experience-onsen", "File:Tsurunoyu onsen rotenburo2.JPG",
     "A steaming outdoor onsen surrounded by forest", "experience-onsen"),
    ("experience-garden", "File:Kenroku-en Gankobashi under blooming sakura.jpg",
     "A stone bridge in Kenroku-en beneath cherry blossoms", "experience-garden"),
    ("experience-anime", "File:Akihabara Night.jpg",
     "Akihabara's glowing arcades at night", "experience-anime"),
    ("experience-hiking", "File:Japan Northern Alps Hiking (53618478118).jpg",
     "Hikers on a ridge in the Northern Japan Alps", "experience-hiking"),
    ("experience-castle", "File:Himeji castle in may 2015.jpg",
     "The white keep of Himeji Castle", "experience-castle"),
    ("experience-flowers", "File:Nemophila flower fields (51847121931).jpg",
     "A hill of blue nemophila flowers at Hitachi Seaside Park", "experience-flowers"),
    ("experience-temple", "File:Kinkakuji Temple (Golden Pavilion) (13547766763).jpg",
     "The golden pavilion reflected in its pond, Kyoto", "experience-temple"),
    ("experience-shopping", "File:Asakusa Nakamise 2021-12 ac.jpg",
     "Nakamise shopping street leading to Senso-ji", "experience-shopping"),
    ("sapporo-snow", "File:Sapporo Snow Festival 2025 (8846078).jpg",
     "A huge snow sculpture at the Sapporo Snow Festival", "journal"),
    ("takachiho-gorge", "File:Takachiho Gorge (52133238863).jpg",
     "The basalt cliffs and waterfall of Takachiho Gorge", "journal"),
    ("fukuoka-yatai", "File:Yatai beside Naka-gawa, Fukuoka, Japan - 20110525-01.jpg",
     "Food stalls along the Naka River in Fukuoka", "journal"),
    ("okinawa-manza", "File:ANA InterContinental Manza Beach Resort from Cape Manzamo.JPG",
     "Manza Beach on the Okinawan coast from Cape Manzamo", "journal"),
]

WIDTHS = [2400, 1600, 900]

# A few files have non-ASCII titles the Commons API normalises oddly; their
# original URLs are stable and come from the Wikipedia page-image endpoint.
DIRECT_URLS = {
    "hokkaido-daisetsuzan": "https://upload.wikimedia.org/wikipedia/commons/9/91/%E5%A7%BF%E8%A6%8B%E3%83%8E%E6%B1%A0%E3%81%8B%E3%82%89%E3%81%AE%E6%97%AD%E5%B2%B3.jpg",
    "tohoku-ginzan": "https://upload.wikimedia.org/wikipedia/commons/b/b7/%E9%8A%80%E5%B1%B1%E6%B8%A9%E6%B3%89_Ginzan_Onsen_%287809473788%29.jpg",
}


def safe(text: str) -> str:
    return text.encode("ascii", "backslashreplace").decode("ascii")


def api(params: dict) -> dict:
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as response:
        return response.read()


def strip_html(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value or "")
    return re.sub(r"\s+", " ", value).strip()


def main() -> None:
    manifest_path = ROOT / "tools" / "regional-photo-manifest.json"
    manifest = []
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    by_slug = {item["slug"]: item for item in manifest}

    for slug, title, alt, use in PHOTOS:
        existing = [w for w in WIDTHS if (IMG_DIR / f"{slug}-{w}.jpg").exists()]
        if existing:
            print(f"skip {slug} ({len(existing)} variants)")
            if slug not in by_slug:
                by_slug[slug] = {"slug": slug, "title": title, "alt": alt, "use": use}
            continue

        info = {}
        image_url = DIRECT_URLS.get(slug)
        if not image_url:
            try:
                data = api({
                    "action": "query",
                    "format": "json",
                    "prop": "imageinfo",
                    "iiprop": "url|size|extmetadata",
                    "iiurlwidth": 2600,
                    "titles": title,
                })
                pages = data.get("query", {}).get("pages", {})
                page = next(iter(pages.values()), {})
                info = (page.get("imageinfo") or [{}])[0]
                image_url = info.get("thumburl") or info.get("url")
            except Exception as exc:  # noqa: BLE001
                print(safe(f"  metadata/download lookup failed for {slug}: {exc}"))
        if not image_url:
            print(safe(f"FAILED {slug}: no image URL for {title}"))
            continue
        print(f"download {slug}...")
        try:
            raw = fetch(image_url)
            with Image.open(io.BytesIO(raw)) as image:
                image = image.convert("RGB")
                for width in WIDTHS:
                    if width > image.width + 2:
                        continue
                    height = round(image.height * width / image.width)
                    resized = image.resize((width, height), Image.Resampling.LANCZOS)
                    out = IMG_DIR / f"{slug}-{width}.jpg"
                    resized.save(out, "JPEG", quality=85, optimize=True, progressive=True)
                    print(f"  {out.name}: {resized.width}x{resized.height} {out.stat().st_size // 1024} KB")
        except Exception as exc:  # noqa: BLE001
            print(safe(f"FAILED {slug}: {exc}"))
            continue

        meta = info.get("extmetadata", {})
        by_slug[slug] = {
            "slug": slug,
            "title": title,
            "alt": alt,
            "use": use,
            "source": info.get("descriptionurl") or ("https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title)),
            "artist": strip_html(meta.get("Artist", {}).get("value", "")),
            "license": strip_html(meta.get("LicenseShortName", {}).get("value", "Wikimedia Commons — see source")),
            "credit": strip_html(meta.get("Credit", {}).get("value", "")),
        }

    ordered = []
    seen = set()
    for slug, *_ in PHOTOS:
        if slug in by_slug:
            ordered.append(by_slug[slug])
            seen.add(slug)
    # keep any older entries not in the current list
    for slug, item in by_slug.items():
        if slug not in seen:
            ordered.append(item)
    manifest_path.write_text(json.dumps(ordered, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n{len(ordered)} regional photos recorded")


if __name__ == "__main__":
    main()
