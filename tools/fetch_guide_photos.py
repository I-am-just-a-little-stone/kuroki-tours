"""Download one distinct Wikimedia Commons photograph per priority guide.

Each image is fetched through the Commons API at 2600 px, then resized to the
same 2400/1600/900 JPEG variants used by the regional set. Metadata is saved
to tools/guide-photo-manifest.json and a contact sheet is written for review.
"""
from __future__ import annotations

import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "site" / "assets" / "img"
TOOLS = ROOT / "tools"
IMG_DIR.mkdir(parents=True, exist_ok=True)
UA = "KurokiConcept/1.0 (portfolio project; hello@kurokitours.com)"
WIDTHS = [2400, 1600, 900]

# slug, Commons file title, alt text
PHOTOS = [
    ("hokkaido-akan", "File:Mashu Lake (52357155626).jpg",
     "The blue water of Lake Mashu seen from its wooded rim"),
    ("hokkaido-hakodate", "File:Views from Mount Hakodate at night 20140806-1.jpg",
     "Hakodate's harbour lights seen from Mount Hakodate at night"),
    ("hokkaido-otaru", "File:Otaru Canal HDR1.jpg",
     "Warehouses and lamplight along the Otaru Canal"),
    ("tohoku-yamadera", "File:211029 Risshaku-ji Yamagata Yamagata pref Japan65s3.jpg",
     "The temple halls of Risshaku-ji on the cliff at Yamadera"),
    ("tohoku-dewa", "File:Mt Haguro Five-storied Pagoda (51843219816).jpg",
     "The five-storey pagoda on Mount Haguro at Dewa Sanzan"),
    ("tohoku-zao", "File:Okama crater lake, Mt. Zao, Tohoku region, Japan (north facing view).jpg",
     "The emerald crater lake of Okama on Mount Zao"),
    ("tohoku-sendai", "File:Sendai skyline and Hirose River from Hyojogawara Bridge.jpg",
     "Sendai's skyline and the Hirose River from Hyojogawara Bridge"),
    ("tohoku-hiraizumi", "File:Konjikido (Chusonji) 01.jpg",
     "The gold-leafed Konjikido pavilion at Chuson-ji, Hiraizumi"),
    ("kanto-kamakura", "File:Kamakura Daibutsu 20170210.jpg",
     "The Great Buddha of Kotoku-in temple in Kamakura"),
    ("kanto-yokohama", "File:Minato Mirai.jpg",
     "The Minato Mirai waterfront and ferris wheel in Yokohama"),
    ("kanto-kawagoe", "File:Kurazukuri Street in Little Edo.jpg",
     "Clay-walled kurazukuri warehouses on Kawagoe's old merchant street"),
    ("chubu-matsumoto", "File:Matsumoto Castle05s5s4592.jpg",
     "The black-and-white keep of Matsumoto Castle"),
    ("chugoku-kurashiki", "File:Kurashiki Bikan historical quarter 20190324.jpg",
     "Willows and white warehouses along the Kurashiki canal"),
    ("chugoku-hiroshima", "File:Atomic Bomb Dome and Motoyaso River, Hiroshima, Northwest view 20190417 1.jpg",
     "The Atomic Bomb Dome beside the Motoyasu River in Hiroshima"),
    ("chugoku-iwakuni", "File:20100724 Iwakuni 5235.jpg",
     "The five-arched Kintai Bridge at Iwakuni"),
    ("chugoku-izumo", "File:Haiden of Izumo-taisha-1.JPG",
     "The great worship hall of Izumo Taisha"),
    ("chugoku-matsue", "File:Matsue castle01bs4592.jpg",
     "Matsue Castle rising above its moat and trees"),
    ("kansai-koyasan", "File:Koyasan Okunoin Rosoku01.jpg",
     "Stone lanterns and cedars along the Okunoin cemetery at Koyasan"),
    ("kansai-kumano", "File:Kumano Nachi Taisha 201908-2.jpg",
     "The pagoda and falls of Nachi Taisha on the Kumano pilgrimage"),
    ("kansai-uji", "File:Byodoin Phoenix Hall Uji 2009.jpg",
     "The Phoenix Hall of Byodo-in reflected in its pond at Uji"),
    ("chugoku-onomichi", "File:Onomichi city huukei.jpg",
     "Onomichi's hillside houses and harbour seen from above"),
    ("shikoku-kotohira", "File:Kotohira-gu01s.jpg",
     "The stone steps and shrine buildings of Kotohira-gu"),
    ("shikoku-naruto", "File:Naruto whirlpools 20170609-3.jpg",
     "Whirlpools churning in the Naruto Strait"),
    ("chugoku-tottori", "File:Tottori Sand Dunes 20170128-8.jpg",
     "Rippled sand and wind patterns at the Tottori Sand Dunes"),
    ("kyushu-kagoshima", "File:2025-09-08 Sakurajima Sunrise.jpg",
     "Sakurajima's volcano across the bay at sunrise, Kagoshima"),
    ("kyushu-nagasaki", "File:Nagasaki City view from Mt Inasa02s5.jpg",
     "Nagasaki's harbour and hills seen from Mount Inasa"),
    ("okinawa-yaeyama", "File:Kabira Bay Ishigaki Island40bs3s4592.jpg",
     "Turquoise water and green islets in Kabira Bay, Ishigaki"),
    ("okinawa-miyako", "File:202408 Yonaha Maehama Beach around 11 o'clock in summer (JK-DSC0765).jpg",
     "White sand and pale water at Yonaha Maehama Beach, Miyako"),
    ("okinawa-kume", "File:Okinawa-kumejima Hatenohama Beach-xl.jpg",
     "The long white sandbar of Hatenohama off Kume Island"),
    ("kanto-kusatsu", "File:251130 Yubatake, Kusatsu 10.jpg",
     "Steam rising from the Yubatake hot-spring field at Kusatsu"),
    ("kansai-kinosaki", "File:Kinosaki onsen Kita-yanagi street.jpg",
     "Willows and lanterns along the canal in Kinosaki Onsen"),
    ("kyushu-yufuin", "File:Mount Yufudake and Yufumi-dori Street in front of Yufuin Station.jpg",
     "Mount Yufudake above the main street in front of Yufuin Station"),
    ("shikoku-kochi", "File:Kochi Castle08s3872.jpg",
     "The keep of Kochi Castle above the city"),
    ("shikoku-uchiko", "File:Traditional house in Yokaichi (6453957847).jpg",
     "A white-walled merchant house on the Yokaichi street in Uchiko"),
    ("kanto-oze", "File:Mt.Shibutsu 16.jpg",
     "Mount Shibutsu rising above the Oze wetlands"),
    ("chubu-hakuba", "File:Nature paths Happo, Hakuba, Nagano Prefecture.jpg",
     "A walking path through the green slopes of Happo, Hakuba"),
    ("shikoku-matsuyama", "File:Matsuyama Castle Main.jpg",
     "The hilltop keep of Matsuyama Castle"),
]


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


def contact_sheet(items: list[dict]) -> None:
    thumb_w, thumb_h, pad, label_h = 320, 200, 12, 42
    cols = 5
    rows = (len(items) + cols - 1) // cols
    width = cols * (thumb_w + pad) + pad
    height = rows * (thumb_h + label_h + pad) + pad
    sheet = Image.new("RGB", (width, height), "#141414")
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        font = ImageFont.load_default()

    for index, item in enumerate(items):
        path = IMG_DIR / f"{item['slug']}-900.jpg"
        if not path.exists():
            continue
        col, row = index % cols, index // cols
        x = pad + col * (thumb_w + pad)
        y = pad + row * (thumb_h + label_h + pad)
        with Image.open(path) as image:
            image = image.convert("RGB")
            ratio = max(thumb_w / image.width, thumb_h / image.height)
            resized = image.resize(
                (round(image.width * ratio), round(image.height * ratio)),
                Image.Resampling.LANCZOS,
            )
            left = (resized.width - thumb_w) // 2
            top = (resized.height - thumb_h) // 2
            sheet.paste(resized.crop((left, top, left + thumb_w, top + thumb_h)), (x, y))
        draw.text((x, y + thumb_h + 8), item["slug"], fill="#F4F0E6", font=font)

    out = TOOLS / "guide-photo-contact.jpg"
    sheet.save(out, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"contact sheet: {out} ({sheet.width}x{sheet.height})")


def main() -> None:
    manifest_path = TOOLS / "guide-photo-manifest.json"
    manifest = []
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    by_slug = {item["slug"]: item for item in manifest}

    for slug, title, alt in PHOTOS:
        existing = [w for w in WIDTHS if (IMG_DIR / f"{slug}-{w}.jpg").exists()]
        if existing:
            print(f"skip {slug} ({len(existing)} variants)")
            if slug not in by_slug:
                by_slug[slug] = {"slug": slug, "title": title, "alt": alt, "use": "guide"}
            continue

        try:
            data = api({
                "action": "query",
                "format": "json",
                "prop": "imageinfo",
                "iiprop": "url|size|extmetadata",
                "iiurlwidth": 2600,
                "titles": title,
                "redirects": 1,
            })
            pages = data.get("query", {}).get("pages", {})
            page = next(iter(pages.values()), {})
            info = (page.get("imageinfo") or [{}])[0]
            image_url = info.get("thumburl") or info.get("url")
            resolved_title = page.get("title") or title
        except Exception as exc:  # noqa: BLE001
            print(safe(f"  metadata lookup failed for {slug}: {exc}"))
            continue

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
            "title": resolved_title,
            "alt": alt,
            "use": "guide",
            "source": info.get("descriptionurl") or (
                "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(resolved_title)
            ),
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
    for slug, item in by_slug.items():
        if slug not in seen:
            ordered.append(item)

    manifest_path.write_text(json.dumps(ordered, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n{len(ordered)} guide photos recorded")
    contact_sheet(ordered)


if __name__ == "__main__":
    main()
