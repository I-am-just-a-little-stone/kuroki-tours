"""Build the public destination dataset used by the site, map and admin.

Outputs:
  site/assets/js/destinations.js  (browser data)
  tools/destinations-build.json   (build/debug data, priority pages, stats)
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from destinations_data import (  # noqa: E402
    BLOG_SERIES,
    COMMUNITY,
    DESTINATIONS,
    INTERESTS,
    NEWS_SEASONAL,
    PRIORITY_ORDER,
    REGIONS,
    TRIP_PLAN,
)

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "site" / "assets" / "img"
OUT_JS = ROOT / "site" / "assets" / "js" / "destinations.js"
OUT_JSON = ROOT / "tools" / "destinations-build.json"

COORD_FIXES = {
    "kansai:Osaka": (34.6937, 135.5023, "Osaka"),
    "chugoku:Miyajima": (34.2952, 132.3197, "Miyajima"),
    "chugoku:Mount Daisen": (35.3711, 133.5464, "Mount Daisen"),
    "kanto:Oze National Park": (36.9360, 139.2040, "Oze marshland"),
    "okinawa:Miyako Island": (24.8055, 125.2811, "Miyako Island"),
    "kyushu:Goto Islands": (32.6950, 128.8400, "Goto Islands"),
    "chubu:Echigo Tsumari": (37.1270, 138.7600, "Tokamachi"),
    "tohoku:Sanriku Coast": (39.5000, 141.9500, "Sanriku coast"),
    "chubu:Kiso Valley": (35.5900, 137.6100, "Kiso Valley"),
    "tohoku:Bandai": (37.6000, 140.0700, "Mount Bandai"),
}

# Destination slugs whose Commons download was unavailable or too small for a
# hero. Cards still use the given image; heroes fall back to these.
HERO_FALLBACKS = {
    "hokkaido-sapporo": "hokkaido-daisetsuzan",
    "tohoku-hirosaki": "tohoku-ginzan",
    "shikoku-naoshima": "chugoku-miyajima",
    "okinawa-kerama": "okinawa-manza",
    "experience-onsen": "kyushu-kurokawa",
    "kyushu-yakushima": "kyushu-kurokawa",
}

PRIMARY = "temple shrine castle onsen food anime garden hiking shopping flowers".split()

# Manual tags and primary category for places whose name alone is not enough.
MANUAL_TAGS = {
    "Shiretoko": ["nature", "hiking"], "Rishiri and Rebun": ["nature", "flowers", "hiking"],
    "Daisetsuzan": ["nature", "hiking", "flowers"], "Niseko": ["nature", "hiking"],
    "Sapporo": ["city", "food", "shopping"], "Furano": ["flowers", "nature"],
    "Noboribetsu": ["onsen", "nature"], "Hakodate": ["city", "food"],
    "Otaru": ["city", "food", "shopping"], "Akan Mashu": ["nature", "onsen"],
    "Lake Toya": ["nature", "onsen"], "Lake Shikotsu": ["nature"],
    "Matsumae": ["castle", "nature"], "Asahikawa": ["city", "food"],
    "Rusutsu": ["nature"], "Jozankei Onsen": ["onsen", "nature"],
    "Tomamu": ["nature"], "Kushiro": ["nature", "food"], "Abashiri": ["nature"],
    "Kiroro": ["nature"],
    "Yamadera": ["temple", "hiking"], "Dewa Sanzan": ["shrine", "hiking"],
    "Ginzan Onsen": ["onsen"], "Towada": ["nature", "hiking"],
    "Matsushima": ["nature", "shrine"], "Sanriku Coast": ["nature", "food"],
    "Hiraizumi": ["temple", "garden"], "Shimokita Hanto": ["nature"],
    "Zao": ["nature", "hiking", "onsen"], "Hachimantai": ["nature", "hiking"],
    "Kakunodate": ["castle", "flowers"], "Hirosaki": ["castle", "flowers"],
    "Aizu": ["castle", "history"], "Appi Kogen": ["nature"],
    "Bandai": ["nature", "hiking"], "Tono": ["nature", "history"],
    "Shirakami Sanchi": ["nature", "hiking"], "Naruko Gorge": ["nature", "onsen"],
    "Kamakura Festival (Yokote)": ["culture", "flowers"], "Sakata": ["city", "food"],
    "Kaminoyama Onsen": ["onsen"], "Sendai": ["city", "food"],
    "Aomori": ["city", "food", "flowers"], "Kitakami": ["city", "flowers"],
    "Fukushima": ["city", "food"], "Akita": ["city", "food"],
    "Morioka": ["city", "food"], "Iwaki": ["city", "nature"],
    "Tokyo": ["city", "food", "anime", "shopping", "temple", "shrine"],
    "Nikko": ["temple", "shrine", "nature"], "Ogasawara Islands": ["nature", "hiking"],
    "Kamakura": ["temple", "shrine", "hiking"], "Hakone": ["onsen", "nature", "shrine"],
    "Kusatsu Onsen": ["onsen"], "Yokohama": ["city", "food", "shopping"],
    "Oze National Park": ["nature", "hiking", "flowers"], "Manza Onsen": ["onsen"],
    "Izu Oshima": ["nature"], "Shima Onsen": ["onsen"], "Chichibu": ["nature", "shrine"],
    "Minakami": ["nature", "hiking", "onsen"], "Kawagoe": ["city", "temple", "food"],
    "Boso Peninsula": ["nature", "food"], "Ikaho Onsen": ["onsen"],
    "Mito": ["garden", "flowers"], "Nasu-Shiobara": ["nature", "onsen"],
    "Kinugawa Onsen": ["onsen"], "Tomioka": ["city", "history"],
    "Saitama": ["city", "food"], "Narita": ["temple", "city"],
    "Utsunomiya": ["city", "food"], "Kawasaki": ["city", "food", "anime"],
    "Fukuroda Falls": ["nature", "hiking"], "Ushiku Daibutsu": ["temple"],
    "Mount Fuji": ["nature", "hiking"], "Alpine Route": ["nature", "hiking"],
    "Shirakawago and Gokayama": ["culture", "nature"], "Kamikochi": ["nature", "hiking"],
    "Kiso Valley": ["nature", "hiking", "culture"], "Takayama": ["city", "food", "shopping"],
    "Yamanouchi": ["onsen", "nature"], "Kanazawa": ["city", "garden", "food", "shopping"],
    "Kurobe Gorge": ["nature", "hiking"], "Fuji Five Lakes": ["nature", "flowers"],
    "Okuhida": ["onsen", "nature"], "Sado Island": ["nature", "culture"],
    "Izu Peninsula": ["nature", "onsen", "food"], "Matsumoto": ["castle", "city"],
    "Gujo-Hachiman": ["nature", "culture"], "Hakuba": ["nature", "hiking"],
    "Yuzawa": ["onsen", "nature"], "Furukawa": ["city", "culture"],
    "Nagano": ["city", "temple"], "Echigo Tsumari": ["culture", "nature"],
    "Nagoya": ["city", "food", "castle"], "Takato Castle Park": ["castle", "flowers"],
    "Nozawa Onsen": ["onsen", "nature"], "Noto Peninsula": ["nature", "food"],
    "Norikura": ["nature", "hiking"], "Obuse": ["culture", "food"],
    "Gero Onsen": ["onsen"], "Inuyama": ["castle", "city"],
    "Karuizawa": ["nature", "shopping"], "Bessho Onsen": ["onsen"],
    "Kaga Onsen": ["onsen"], "Shizuoka": ["city", "food"],
    "Fukui": ["city", "temple"], "Fujinomiya": ["shrine", "nature"],
    "Takaoka": ["city", "culture"], "Togura Kamiyamada": ["onsen"],
    "Toyama": ["city", "food"], "Kofu": ["city", "food"],
    "Lake Hamanako": ["nature"], "Kakegawa": ["castle", "city"],
    "Myoko": ["nature", "hiking", "onsen"], "Tsuruga": ["city", "temple"],
    "Sekigahara": ["history", "nature"],
    "Kyoto": ["temple", "shrine", "garden", "food", "city"],
    "Koyasan": ["temple", "nature"], "Nara": ["temple", "shrine", "nature"],
    "Kinosaki": ["onsen"], "Osaka": ["city", "food", "anime", "shopping"],
    "Himeji": ["castle", "garden"], "Ise Shima": ["shrine", "nature", "food"],
    "Takeda Castle Ruins": ["castle", "hiking"], "Kumano": ["shrine", "hiking"],
    "Yoshino": ["nature", "flowers", "temple"], "Uji": ["temple", "food", "garden"],
    "Amanohashidate": ["nature", "shrine"], "Kobe": ["city", "food"],
    "Omi Hachiman": ["culture", "city"], "Iga Ueno": ["castle", "history"],
    "Miyama": ["culture", "nature"], "Asuka and Sakurai": ["history", "temple"],
    "Hikone": ["castle", "garden"], "Koka": ["history", "nature"],
    "Wakayama": ["city", "garden"],
    "Miyajima": ["shrine", "nature"], "Hiroshima": ["city", "food", "history"],
    "Inujima Island": ["culture", "nature"], "Bitchu-Takahashi": ["castle", "city"],
    "Akiyoshidai": ["nature", "hiking"], "Izumo": ["shrine", "nature"],
    "Matsue": ["castle", "garden", "city"], "Onomichi": ["city", "temple", "hiking"],
    "Kurashiki": ["culture", "city", "garden"], "Hagi": ["city", "culture"],
    "Iwakuni": ["castle", "nature"], "Motonosumi Shrine": ["shrine", "nature"],
    "Tsuwano": ["culture", "nature"], "Iwami Ginzan": ["history", "hiking"],
    "Okayama": ["garden", "city"], "Mount Daisen": ["nature", "hiking"],
    "Tottori": ["nature", "city"], "Shimonoseki": ["city", "food"],
    "Yamaguchi": ["temple", "city"], "Fukuyama": ["castle", "city"],
    "Naoshima": ["culture", "nature"], "Iya Valley": ["nature", "hiking"],
    "Kotohira": ["shrine", "onsen"], "Matsuyama": ["castle", "onsen", "city"],
    "Kochi": ["city", "food", "castle"], "Uchiko": ["culture", "city"],
    "Takamatsu": ["garden", "city", "food"], "Ozu": ["culture", "castle"],
    "Shodoshima": ["nature", "food"], "Naruto": ["nature", "food"],
    "Uwajima": ["castle", "nature"], "Tokushima": ["city", "food"],
    "Marugame": ["castle", "city"],
    "Yakushima": ["nature", "hiking"], "Kurokawa Onsen": ["onsen", "nature"],
    "Nagasaki": ["city", "food", "history"], "Amami Oshima": ["nature"],
    "Yutoku Inari Shrine": ["shrine"], "Takachiho": ["nature", "shrine"],
    "Yufuin": ["onsen", "nature", "food"], "Kirishima": ["nature", "onsen", "hiking"],
    "Aso": ["nature", "hiking"], "Kunisaki Peninsula": ["temple", "nature"],
    "Kagoshima": ["city", "food", "nature"], "Beppu": ["onsen"],
    "Fukuoka": ["city", "food"], "Satsuma Peninsula": ["nature", "food"],
    "Kumamoto": ["castle", "city", "food"], "Dazaifu": ["shrine", "temple"],
    "Udo Shrine": ["shrine", "nature"], "Huis Ten Bosch": ["culture", "city"],
    "Yoshinogari Park": ["history", "nature"], "Amakusa": ["nature"],
    "Shimabara Peninsula": ["nature", "onsen"], "Usuki": ["temple", "city"],
    "Arita and Imari": ["shopping", "culture"], "Ureshino Onsen": ["onsen"],
    "Kuju Mountains": ["nature", "hiking"], "Hirado": ["city", "history"],
    "Miyazaki": ["city", "food", "nature"], "Karatsu": ["castle", "food"],
    "Munakata Taisha": ["shrine", "nature"], "Kitakyushu": ["city", "food"],
    "Takeo Onsen": ["onsen"], "Minamata": ["nature", "city"],
    "Goto Islands": ["nature", "history"], "Tokunoshima": ["nature"],
    "Yaeyama Islands": ["nature"], "Kerama Islands": ["nature"],
    "Okinawa Island": ["nature", "culture", "food"], "Miyako Island": ["nature"],
    "Kume Island": ["nature"],
}

REGION_FACTS = {
    "hokkaido": {"prefectures": "1", "gateways": "New Chitose (CTS)", "best": "Jun–Oct · Feb", "signature": "Drift ice, lavender, volcanoes"},
    "tohoku": {"prefectures": "6", "gateways": "Sendai (SDJ) · Tokyo rail", "best": "May–Nov · Feb", "signature": "Onsen, craft, deep snow"},
    "kanto": {"prefectures": "7", "gateways": "Tokyo (HND/NRT)", "best": "Mar–May · Oct–Nov", "signature": "Capital energy, temple edges"},
    "chubu": {"prefectures": "9", "gateways": "Nagoya (NGO) · Tokyo rail", "best": "May–Nov · Jan", "signature": "Alps, castles, thatched villages"},
    "kansai": {"prefectures": "7", "gateways": "Osaka (KIX) · Kyoto rail", "best": "Mar–May · Oct–Nov", "signature": "Old capitals, food, pilgrimage"},
    "chugoku": {"prefectures": "5", "gateways": "Hiroshima (HIJ) · Okayama rail", "best": "Mar–Nov", "signature": "Seto Sea, gardens, crossings"},
    "shikoku": {"prefectures": "4", "gateways": "Takamatsu (TAK) · Matsuyama (MYJ)", "best": "Apr–Nov", "signature": "Pilgrim roads, art islands"},
    "kyushu": {"prefectures": "8", "gateways": "Fukuoka (FUK) · Kagoshima (KOJ)", "best": "Mar–May · Oct–Nov", "signature": "Volcanoes, onsen, appetite"},
    "okinawa": {"prefectures": "1", "gateways": "Naha (OKA) · Ishigaki (ISG)", "best": "Apr–Jun · Oct–Nov", "signature": "Coral, Ryukyu, island time"},
}

REGION_KEYWORDS = {
    "hokkaido": "northern Hokkaido",
    "tohoku": "the Tohoku backcountry",
    "kanto": "the Kanto edges",
    "chubu": "the Chubu highlands",
    "kansai": "the Kansai old roads",
    "chugoku": "the Chugoku coast",
    "shikoku": "the Shikoku interior",
    "kyushu": "the Kyushu loop",
    "okinawa": "the Okinawan islands",
}


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = value.lower().replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def available_widths(image: str) -> list[int]:
    widths = []
    for width in (900, 1600, 2400):
        if (IMG / f"{image}-{width}.jpg").exists():
            widths.append(width)
    return widths


def best_image(image: str, minimum: int = 900) -> str:
    widths = available_widths(image)
    if not widths:
        alt = HERO_FALLBACKS.get(image) or "tokyo-dusk"
        widths = available_widths(alt)
        image = alt
    widths = [w for w in widths if w >= minimum] or widths
    return f"{image}-{max(widths)}.jpg"


def tags_for(name: str) -> list[str]:
    if name in MANUAL_TAGS:
        return MANUAL_TAGS[name]
    lowered = name.lower()
    tags: list[str] = []
    rules = [
        (("onsen",), "onsen"),
        (("shrine", "taisha", "jinja", "jinja", "hachimangu", "inari"), "shrine"),
        (("temple", "dera", "ji ", "tera"), "temple"),
        (("castle",), "castle"),
        (("garden", "park", "en", "koen"), "garden"),
        (("valley", "gorge", "falls", "lake", "island", "coast", "peninsula",
          "mountain", "mount", "dake", "sanchi", "forest", "alps"), "nature"),
        (("city", "hachiman", "okayama", "fukui", "tokushima"), "city"),
    ]
    for keys, tag in rules:
        if any(k in lowered for k in keys) and tag not in tags:
            tags.append(tag)
    return tags or ["culture"]


def main() -> None:
    coords = json.loads((ROOT / "tools" / "coordinates.json").read_text(encoding="utf-8"))
    region_by_id = {r["id"]: r for r in REGIONS}
    priority = set(PRIORITY_ORDER)
    seen_slugs: dict[str, int] = {}
    records = []

    for name, region_id, query, blurb, image in DESTINATIONS:
        key = f"{region_id}:{name}"
        coord = coords.get(key, {})
        lat, lng = coord.get("lat"), coord.get("lng")
        label = coord.get("label", name)
        source = coord.get("source", "photon")
        if key in COORD_FIXES:
            lat, lng, label = COORD_FIXES[key]
            source = "manual"
        if lat is None or lng is None:
            centre = {
                "hokkaido": (43.2, 142.9), "tohoku": (38.9, 140.7), "kanto": (36.0, 139.7),
                "chubu": (36.2, 137.6), "kansai": (34.7, 135.5), "chugoku": (34.7, 132.5),
                "shikoku": (33.7, 133.5), "kyushu": (32.2, 130.7), "okinawa": (26.3, 127.8),
            }[region_id]
            lat, lng = centre
            source = "fallback"
        base = slugify(name)
        count = seen_slugs.get(base, 0) + 1
        seen_slugs[base] = count
        slug = base if count == 1 else f"{base}-{count}"
        tags = tags_for(name)
        primary = next((t for t in tags if t in PRIMARY), "culture")
        cat = {
            "onsen": "onsen", "temple": "culture", "shrine": "culture",
            "castle": "culture", "garden": "culture", "food": "food",
            "city": "city", "anime": "city", "shopping": "city",
            "hiking": "nature", "flowers": "nature", "nature": "nature",
        }.get(primary, "culture")
        has_page = name in priority
        records.append({
            "name": name,
            "slug": slug,
            "region": region_id,
            "regionName": region_by_id[region_id]["name"],
            "lat": round(float(lat), 5),
            "lng": round(float(lng), 5),
            "label": label,
            "coordSource": source,
            "tags": tags,
            "cat": cat,
            "blurb": blurb or "",
            "image": image,
            "cardImage": best_image(image, 900),
            "cardSlug": re.sub(r"-\d+\.jpg$", "", best_image(image, 900)),
            "heroImage": best_image(HERO_FALLBACKS.get(image, image), 1600),
            "heroSlug": re.sub(r"-\d+\.jpg$", "", best_image(HERO_FALLBACKS.get(image, image), 1600)),
            "page": f"dest-{slug}.html" if has_page else "",
        })

    records.sort(key=lambda r: (
        [x["id"] for x in REGIONS].index(r["region"]),
        PRIORITY_ORDER.index(r["name"]) if r["name"] in priority else 1000,
        r["name"],
    ))

    missing_priority = [n for n in PRIORITY_ORDER if not any(d["name"] == n and d["page"] for d in records)]
    if missing_priority:
        raise SystemExit(f"Priority names not in dataset: {missing_priority}")

    region_payload = []
    for region in REGIONS:
        items = [d for d in records if d["region"] == region["id"]]
        region_payload.append({
            "id": region["id"],
            "name": region["name"],
            "jp": region["jp"],
            "tagline": region["tagline"],
            "intro": region["intro"],
            "highlights": region["highlights"],
            "months": region["months"],
            "image": region["image"],
            "imageHero": best_image(HERO_FALLBACKS.get(region["image"], region["image"]), 1600),
            "heroSlug": re.sub(r"-\d+\.jpg$", "", best_image(HERO_FALLBACKS.get(region["image"], region["image"]), 1600)),
            "count": len(items),
            "guideCount": sum(1 for d in items if d["page"]),
            "facts": REGION_FACTS[region["id"]],
            "page": f"region-{region['id']}.html",
        })

    payload = {
        "regions": region_payload,
        "destinations": records,
        "interests": [{"id": i, "name": n, "intro": d, "image": img} for i, n, d, img in INTERESTS],
        "tripPlan": [{"id": i, "name": n, "intro": d, "page": f"plan-{i}.html"} for i, n, d in TRIP_PLAN],
        "journal": [{"id": i, "name": n, "intro": d, "page": f"series-{i}.html"} for i, n, d in BLOG_SERIES],
        "news": [{"id": i, "name": n, "intro": d, "date": date, "page": f"news-{i}.html"} for i, n, d, date in NEWS_SEASONAL],
        "community": [{"id": i, "name": n, "intro": d, "page": page} for i, n, d, page in COMMUNITY],
        "generated": "2026-12-06",
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    js = "/* Kuroki Tours destination atlas — generated by tools/build_destinations.py */\n"
    js += "window.KUROKI_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n"
    OUT_JS.write_text(js, encoding="utf-8")
    print(f"Wrote {len(records)} destinations ({sum(1 for d in records if d['page'])} guides), {len(region_payload)} regions")
    for r in region_payload:
        print(f"  {r['name']}: {r['count']} places, {r['guideCount']} guides")


if __name__ == "__main__":
    main()
