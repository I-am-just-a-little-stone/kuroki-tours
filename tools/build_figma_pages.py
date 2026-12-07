"""Build the six editable 1440 px Figma page compositions.

The output is plain SVG with:
  * live <text> layers (Fraunces / Plus Jakarta Sans / IBM Plex Mono)
  * named groups and clip paths
  * embedded, pre-cropped JPEG photography so the files are self-contained

Run from the project root:  python tools/build_figma_pages.py
"""
from __future__ import annotations

import base64
import json
import math
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
IMG = SITE / "assets" / "img"
OUT = ROOT / "figma" / "pages"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1440, 1024
INK = "#0B1B2B"
DEEP = "#071420"
PAPER = "#F4F0E6"
PAPER_2 = "#EDE7DA"
CARD = "#FBF8F0"
CREAM = "#F5F1E8"
RED = "#D6202A"
MUTED_DARK = "#9FB0BE"
MUTED_LIGHT = "#6F6A60"
LINE_DARK = "#F4F0E6"
LINE_LIGHT = "#D8D1C2"
SEA = "#D8E4DF"
LAND = "#EDE9DB"
COAST = "#AAB6AE"
SERIF = "Fraunces"
SANS = "Plus Jakarta Sans"
MONO = "IBM Plex Mono"

CAT_COLORS = {
    "nature": "#5E7F5A",
    "culture": "#A9854D",
    "food": "#B45A44",
    "onsen": "#6C8FA8",
    "city": "#4A5B6E",
}


def esc(value: object) -> str:
    return escape(str(value))


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------
def rect(x, y, w, h, fill, rx=0, stroke=None, sw=1, opacity=None, extra=""):
    parts = [f'x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"']
    if rx:
        parts.append(f'rx="{rx}"')
    if stroke:
        parts.append(f'stroke="{stroke}" stroke-width="{sw}"')
    if opacity is not None:
        parts.append(f'opacity="{opacity}"')
    if extra:
        parts.append(extra)
    return f"<rect {' '.join(parts)}/>"


def line(x1, y1, x2, y2, stroke=LINE_DARK, sw=1, opacity=None):
    op = f' opacity="{opacity}"' if opacity is not None else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{op}/>'


def circle(cx, cy, r, fill="none", stroke=None, sw=1, opacity=None):
    parts = [f'cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"']
    if stroke:
        parts.append(f'stroke="{stroke}" stroke-width="{sw}"')
    if opacity is not None:
        parts.append(f'opacity="{opacity}"')
    return f"<circle {' '.join(parts)}/>"


def text(
    x,
    y,
    value,
    size=16,
    fill=INK,
    family=SANS,
    weight=400,
    ls=0,
    anchor="start",
    style="normal",
    opacity=None,
    name=None,
):
    attrs = [
        f'x="{x}"',
        f'y="{y}"',
        f'fill="{fill}"',
        f'font-family="{family}"',
        f'font-size="{size}"',
        f'font-weight="{weight}"',
        f'letter-spacing="{ls}"',
        f'text-anchor="{anchor}"',
    ]
    if style != "normal":
        attrs.append(f'font-style="{style}"')
    if opacity is not None:
        attrs.append(f'opacity="{opacity}"')
    if name:
        attrs.append(f'id="{name}"')
    return f"<text {' '.join(attrs)}>{esc(value)}</text>"


def mono(x, y, value, size=9.5, fill=MUTED_DARK, anchor="start", ls=1.5, weight=400, opacity=None, name=None):
    return text(x, y, value, size=size, fill=fill, family=MONO, weight=weight, ls=ls, anchor=anchor, opacity=opacity, name=name)


def pill(x, y, w, h, label, dark=True, active=False, fill=None, stroke=None, color=None, size=9):
    if fill is None:
        fill = RED if active else ("none" if dark else "none")
    if stroke is None:
        stroke = "none" if active else (LINE_DARK if dark else LINE_LIGHT)
    if color is None:
        color = CREAM if dark else INK
    body = rect(x, y, w, h, fill, rx=h / 2, stroke=None if stroke == "none" else stroke, sw=1, opacity=None if fill != "none" else None)
    if stroke != "none":
        body = rect(x, y, w, h, fill if fill != "none" else "none", rx=h / 2, stroke=stroke, sw=1)
    return (
        f'<g id="pill-{esc(label.lower().replace(" ", "-"))}">'
        + body
        + text(x + w / 2, y + h / 2 + size * 0.36, label, size=size, fill=color, family=MONO, weight=500, ls=1.2, anchor="middle")
        + "</g>"
    )


def group(name, *children):
    return f'<g id="{name}">' + "".join(children) + "</g>"


# ---------------------------------------------------------------------------
# Photography
# ---------------------------------------------------------------------------
@lru_cache(maxsize=64)
def photo(rel, w, h, focus_x=0.5, focus_y=0.5, quality=82):
    image = Image.open(IMG / rel).convert("RGB")
    target = w / h
    source = image.width / image.height
    if source > target:
        new_w = int(image.height * target)
        left = int((image.width - new_w) * focus_x)
        image = image.crop((left, 0, left + new_w, image.height))
    else:
        new_h = int(image.width / target)
        top = int((image.height - new_h) * focus_y)
        image = image.crop((0, top, image.width, top + new_h))
    image = image.resize((w, h), Image.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def image_tag(rel, x, y, w, h, clip=None, focus_x=0.5, focus_y=0.5, opacity=None, quality=82):
    clip_attr = f' clip-path="url(#{clip})"' if clip else ""
    op = f' opacity="{opacity}"' if opacity is not None else ""
    data = photo(rel, int(w), int(h), focus_x, focus_y, quality)
    return (
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" '
        f'href="{data}"{clip_attr}{op}/>'
    )


# ---------------------------------------------------------------------------
# Brand header
# ---------------------------------------------------------------------------
LOGO_SVG = (SITE / "assets" / "brand" / "kuroki-logo-horizontal-reversed.svg").read_text(encoding="utf-8")
LOGO_START = LOGO_SVG.index('<g id="kuroki-horizontal">')
LOGO_INNER = LOGO_SVG[LOGO_START : LOGO_SVG.rindex("</svg>")]

NAV = [
    ("DESTINATIONS", 384),
    ("EXPERIENCES", 506),
    ("PLAN", 622),
    ("JOURNAL", 674),
    ("SEASONS", 760),
    ("MAP", 838),
    ("STUDIO", 886),
]


def brand_logo(x=64, y=14, scale=0.195, name="brand-logo"):
    return f'<g id="{name}" transform="translate({x} {y}) scale({scale})">{LOGO_INNER}</g>'


def header(active="DESTINATIONS", season="WINTER 2026/27"):
    parts = [rect(0, 0, W, 92, INK)]
    parts.append(brand_logo())
    for label, x in NAV:
        parts.append(text(x, 50, label, size=10, fill=CREAM if label == active else "#C9D2D9", family=SANS, weight=500, ls=1.55))
        if label == active:
            parts.append(rect(x, 62, len(label) * 7.1, 1.4, CREAM))
    parts.append(rect(1082, 30, 136, 32, "none", rx=16, stroke=LINE_DARK, sw=1, opacity=0.45))
    parts.append(circle(1099, 46, 3.8, fill="#8FB3C9"))
    parts.append(mono(1111, 49.5, season, size=9.4, fill=CREAM, ls=0.9))
    parts.append(rect(1234, 23, 142, 45, PAPER, rx=22.5))
    parts.append(text(1299, 50, "PLAN A TRIP  →", size=9.4, fill=INK, family=MONO, weight=500, ls=1.0, anchor="middle"))
    return group("site-header", *parts)


def crumbs(x, y, items, dark=True):
    parts = []
    cursor = x
    for index, item in enumerate(items):
        color = MUTED_DARK if dark else MUTED_LIGHT
        label = item.upper()
        parts.append(mono(cursor, y, label, size=8.6, fill=color, ls=1.4, opacity=0.9))
        cursor += len(label) * 6.6
        if index < len(items) - 1:
            parts.append(mono(cursor + 6, y, "/", size=8.6, fill=color, ls=0, opacity=0.55))
            cursor += 22
    return group("breadcrumbs", *parts)


def eyebrow(x, y, label, color=MUTED_DARK, dash=32):
    return group(
        "eyebrow",
        line(x, y - 4, x + dash, y - 4, stroke=color, sw=1, opacity=0.8),
        mono(x + dash + 12, y, label, size=9, fill=color, ls=1.7),
    )


# ---------------------------------------------------------------------------
# Page 01 — Home
# ---------------------------------------------------------------------------
def page_home():
    defs = [
        '<clipPath id="artboard"><rect width="1440" height="1024"/></clipPath>',
        '<linearGradient id="home-left" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#06121F" stop-opacity=".98"/>'
        '<stop offset=".38" stop-color="#06121F" stop-opacity=".82"/>'
        '<stop offset=".66" stop-color="#06121F" stop-opacity=".38"/>'
        '<stop offset="1" stop-color="#06121F" stop-opacity=".22"/>'
        "</linearGradient>",
        '<linearGradient id="home-bottom" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset=".55" stop-color="#06121F" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#06121F" stop-opacity=".92"/>'
        "</linearGradient>",
    ]
    body = [rect(0, 0, W, H, DEEP)]
    body.append(image_tag("kanto-tokyo-1600.jpg", 0, 0, W, H, focus_x=0.58, focus_y=0.45, opacity=0.92))
    body.append(rect(0, 0, W, H, "url(#home-left)"))
    body.append(rect(0, 0, W, H, "url(#home-bottom)"))
    body.append(header("DESTINATIONS"))

    body.append(eyebrow(64, 254, "NATIONWIDE FIELD GUIDES · 2026/27 EDITION"))
    body.append(text(58, 378, "Japan,", size=112, fill=CREAM, family=SERIF, weight=300, ls=-2.4, name="hero-title-1"))
    body.append(text(58, 490, "without the", size=112, fill=CREAM, family=SERIF, weight=300, ls=-2.8, name="hero-title-2"))
    body.append(text(58, 602, "guesswork.", size=116, fill=CREAM, family=SERIF, weight=300, style="italic", ls=-2.8, name="hero-title-3"))

    body.append(text(64, 656, "Nine regions, 209 mapped places and field guides written", size=17.5, fill="#DDD8CD", family=SANS, weight=400, ls=0.1))
    body.append(text(64, 682, "like a friend lives there. Independent travel, with the details", size=17.5, fill="#DDD8CD", family=SANS, weight=400, ls=0.1))
    body.append(text(64, 708, "already handled.", size=17.5, fill="#DDD8CD", family=SANS, weight=400, ls=0.1))

    body.append(rect(64, 744, 212, 56, RED, rx=28))
    body.append(text(170, 777, "EXPLORE THE ATLAS  →", size=9.6, fill=CREAM, family=MONO, weight=500, ls=1.1, anchor="middle"))
    body.append(rect(292, 744, 174, 56, "none", rx=28, stroke=LINE_DARK, sw=1, opacity=0.5))
    body.append(text(379, 777, "OPEN THE MAP", size=9.6, fill=CREAM, family=MONO, weight=500, ls=1.2, anchor="middle"))

    body.append(mono(1138, 208, "KANTO  ·  01 / 05", size=9, fill="#D8D2C7", ls=1.8))
    body.append(text(1138, 244, "Tokyo — After dark,", size=25, fill=CREAM, family=SERIF, weight=400, ls=-0.2))
    body.append(text(1138, 274, "the city becomes a", size=25, fill=CREAM, family=SERIF, weight=400, ls=-0.2))
    body.append(text(1138, 304, "set of small rooms.", size=25, fill=CREAM, family=SERIF, weight=400, ls=-0.2))

    body.append(line(64, 838, 1376, 838, stroke=LINE_DARK, sw=1, opacity=0.2))
    body.append(circle(71, 870, 3.4, fill=RED))
    body.append(mono(84, 874, "HOKKAIDO TO OKINAWA", size=8.8, fill="#CFC9BD", ls=1.5))
    body.append(mono(252, 874, "9 REGIONS", size=8.8, fill="#CFC9BD", ls=1.5))
    body.append(mono(344, 874, "209 PLACES", size=8.8, fill="#CFC9BD", ls=1.5))
    body.append(mono(440, 874, "69 FIELD GUIDES", size=8.8, fill="#CFC9BD", ls=1.5))

    for i in range(5):
        x = 1145 + i * 28
        if i == 0:
            body.append(rect(x - 10, 864, 34, 18, "none", rx=9, stroke=CREAM, sw=1, opacity=0.65))
            body.append(circle(x, 873, 2.4, fill=CREAM))
        else:
            body.append(circle(x, 873, 3.2, fill="none", stroke=CREAM, sw=1, opacity=0.5))
    body.append(circle(1294, 873, 18, fill="none", stroke=CREAM, sw=1, opacity=0.5))
    body.append(mono(1294, 877, "←", size=10, fill=CREAM, anchor="middle", ls=0))
    body.append(circle(1344, 873, 18, fill="none", stroke=CREAM, sw=1, opacity=0.5))
    body.append(mono(1344, 877, "→", size=10, fill=CREAM, anchor="middle", ls=0))

    return svg_doc(
        "01-home",
        "Kuroki Tours — homepage",
        "Night Tokyo hero with the line Japan, without the guesswork, and the atlas call to action.",
        defs,
        group("page-home", *body),
    )


# ---------------------------------------------------------------------------
# Page 02 — Destinations
# ---------------------------------------------------------------------------
def region_card(x, y, number, name, counts, title, photo_rel, accent):
    w, h = 416, 212
    clip = f"card-clip-{number}"
    parts = [f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath>']
    body = [
        f'<g id="region-card-{number}" clip-path="url(#{clip})">',
        rect(x, y, w, h, CARD),
        image_tag(photo_rel, x, y, w, 118, focus_y=0.55),
        rect(x, y, w, 118, INK, opacity=0.12),
        rect(x, y + 118, w, h - 118, CARD),
        mono(x + 22, y + 146, f"{number} / {name}", size=8.5, fill=MUTED_LIGHT, ls=1.5),
        mono(x + w - 22, y + 146, counts, size=8.5, fill=MUTED_LIGHT, ls=1.2, anchor="end"),
        text(x + 22, y + 178, title, size=23, fill=INK, family=SERIF, weight=400, ls=-0.3),
        rect(x + 22, y + 192, 24, 2, accent),
        mono(x + w - 22, y + 190, "→", size=13, fill=INK, anchor="end", ls=0),
        "</g>",
    ]
    return parts, body


def page_destinations():
    defs = [
        '<clipPath id="artboard"><rect width="1440" height="1024"/></clipPath>',
        '<linearGradient id="dest-fade" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#0B1B2B"/><stop offset="1" stop-color="#0B1B2B"/>'
        "</linearGradient>",
    ]
    body = [rect(0, 0, W, 540, INK)]
    body.append(circle(1460, 40, 250, fill="none", stroke=LINE_DARK, sw=1, opacity=0.08))
    body.append(header("DESTINATIONS"))
    body.append(crumbs(64, 180, ["Home", "Destinations"]))
    body.append(text(58, 286, "Two hundred and nine", size=72, fill=CREAM, family=SERIF, weight=300, ls=-1.6, name="dest-title-1"))
    body.append(
        '<text x="58" y="364" fill="#F5F1E8" font-family="Fraunces" font-size="72" font-weight="300" letter-spacing="-1.6">'
        'places, <tspan font-style="italic">properly edited.</tspan></text>'
    )
    body.append(line(64, 404, 1376, 404, stroke=LINE_DARK, sw=1, opacity=0.22))
    body.append(text(64, 448, "Every destination in the Kuroki atlas, from the Okhotsk coast to the Yaeyama islands.", size=16.5, fill="#D7D2C6"))
    body.append(text(64, 474, "Sixty-nine have full field guides; the rest are mapped, tagged and ready to fold into", size=16.5, fill="#D7D2C6"))
    body.append(text(64, 500, "a route.", size=16.5, fill="#D7D2C6"))
    for i, label in enumerate(["9 REGIONS", "209 PLACES", "69 FIELD GUIDES", "ONE SEARCH"]):
        body.append(mono(1376, 430 + i * 24, label, size=9.2, fill="#B9C2C9", anchor="end", ls=1.6))

    body.append(rect(0, 540, W, 484, PAPER))
    body.append(eyebrow(64, 622, "START WITH A REGION", color=MUTED_LIGHT))
    body.append(mono(64, 654, "HOKKAIDO  →  OKINAWA", size=9.2, fill=MUTED_LIGHT, ls=1.5))
    body.append(text(596, 632, "Nine chapters,", size=48, fill=INK, family=SERIF, weight=300, ls=-0.8))
    body.append(text(596, 684, "one country.", size=48, fill=INK, family=SERIF, weight=300, ls=-0.8))
    body.append(text(596, 724, "Each region has its own weather, food and pace. Open a chapter for the field", size=15, fill=MUTED_LIGHT))
    body.append(text(596, 748, "guides, the full atlas and a map.", size=15, fill=MUTED_LIGHT))
    body.append(line(596, 776, 1376, 776, stroke=LINE_LIGHT, sw=1))

    for args in [
        ("01", "HOKKAIDO", "20 PLACES · 8 GUIDES", "The north, in full.", "hokkaido-shiretoko-900.jpg", "#5E7F5A"),
        ("02", "TOHOKU", "28 PLACES · 8 GUIDES", "The Japan that keeps quiet.", "tohoku-ginzan-900.jpg", "#A9854D"),
        ("03", "KANTO", "26 PLACES · 8 GUIDES", "City energy, country edges.", "kanto-hakone-900.jpg", "#B45A44"),
    ]:
        defs_card, card = region_card(*[64 + (int(args[0]) - 1) * 448, 796, *args])
        defs.extend(defs_card)
        body.extend(card)

    return svg_doc(
        "02-destinations",
        "Kuroki Tours — destinations",
        "Destinations index hero and the first three regional chapters.",
        defs,
        group("page-destinations", *body),
    )


# ---------------------------------------------------------------------------
# Page 03 — Kyoto field guide
# ---------------------------------------------------------------------------
def page_guide():
    defs = [
        '<clipPath id="artboard"><rect width="1440" height="1024"/></clipPath>',
        '<clipPath id="guide-media"><rect x="0" y="0" width="1440" height="660"/></clipPath>',
        '<linearGradient id="guide-left" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#081420" stop-opacity=".92"/>'
        '<stop offset=".52" stop-color="#081420" stop-opacity=".54"/>'
        '<stop offset="1" stop-color="#081420" stop-opacity=".20"/>'
        "</linearGradient>",
        '<linearGradient id="guide-bottom" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset=".35" stop-color="#081420" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#081420" stop-opacity=".94"/>'
        "</linearGradient>",
    ]
    body = [rect(0, 0, W, 660, DEEP)]
    body.append(image_tag("kansai-kyoto-1600.jpg", 0, 0, 1440, 660, clip="guide-media", focus_x=0.52, focus_y=0.45, opacity=0.95))
    body.append(rect(0, 0, 1440, 660, "url(#guide-left)"))
    body.append(rect(0, 0, 1440, 660, "url(#guide-bottom)"))
    body.append(header("DESTINATIONS"))
    body.append(crumbs(64, 190, ["Japan", "Kansai", "Kyoto"]))
    body.append(pill(64, 214, 92, 26, "KANSAI", dark=True, fill="#F4F0E6", stroke="none", color=INK, size=8.5))
    tags = [("TEMPLES", 170), ("SHRINES", 258), ("GARDENS", 352), ("FOOD & DRINK", 446)]
    for label, x in tags:
        body.append(rect(x, 214, len(label) * 7.2 + 28, 26, "none", rx=13, stroke=LINE_DARK, sw=1, opacity=0.45))
        body.append(mono(x + (len(label) * 7.2 + 28) / 2, 231, label, size=8.2, fill=CREAM, anchor="middle", ls=0.8))
    body.append(text(58, 500, "Kyoto", size=136, fill=CREAM, family=SERIF, weight=300, ls=-4.6, name="guide-title"))
    body.append(text(64, 578, "The old capital is at its best off the main streets and before eight in the morning.", size=18.5, fill="#E6E0D4"))
    body.append(text(64, 604, "Our Kyoto days are built around gardens, small counters and the space between famous places.", size=18.5, fill="#E6E0D4"))
    body.append(mono(64, 636, "FIELD GUIDE KYOTO", size=8.8, fill="#CFC9BD", ls=1.5))
    body.append(mono(236, 636, "MARCH TO MAY · OCTOBER TO NOVEMBER", size=8.8, fill="#CFC9BD", ls=1.3))
    body.append(mono(604, 636, "35.012°N · 135.768°E", size=8.8, fill="#CFC9BD", ls=1.3))

    body.append(rect(0, 660, W, 364, PAPER))
    body.append(eyebrow(64, 726, "01 / THE PLACE", color=MUTED_LIGHT))
    body.append(text(64, 770, "Why Kyoto belongs on the list.", size=42, fill=INK, family=SERIF, weight=300, ls=-0.7))
    body.append(text(64, 812, "The old capital is at its best off the main streets and before eight in the morning. Our Kyoto days are built", size=15.5, fill=MUTED_LIGHT))
    body.append(text(64, 836, "around gardens, small counters and the space between famous places. Kyoto rewards one thing properly", size=15.5, fill=MUTED_LIGHT))
    body.append(text(64, 860, "rather than five things quickly. Arrive at opening, sit with the main building for longer than feels efficient,", size=15.5, fill=MUTED_LIGHT))
    body.append(text(64, 884, "then walk the side lanes. The detail is in the joinery, the moss and the way the path reveals the view.", size=15.5, fill=MUTED_LIGHT))
    body.append(line(64, 914, 824, 914, stroke=LINE_LIGHT, sw=1))
    body.append(text(64, 956, "“Go at opening. The same place at noon is", size=25, fill=INK, family=SERIF, weight=300, style="italic", ls=-0.3))
    body.append(text(64, 988, "a different, louder building.”", size=25, fill=INK, family=SERIF, weight=300, style="italic", ls=-0.3))
    body.append(mono(64, 1014, "KUROKI FIELD NOTE · KYOTO", size=8.4, fill=MUTED_LIGHT, ls=1.5))

    body.append(rect(920, 706, 456, 292, PAPER_2, rx=10, stroke=LINE_LIGHT, sw=1))
    body.append(mono(944, 742, "AT A GLANCE", size=8.6, fill=MUTED_LIGHT, ls=1.7))
    body.append(line(944, 756, 1352, 756, stroke=LINE_LIGHT, sw=1))
    rows = [
        ("BEST MONTHS", "March to May · October to November"),
        ("SUGGESTED STAY", "1–2 nights, longer if coming from afar"),
        ("GETTING THERE", "Osaka (KIX) · Kyoto rail"),
        ("PAIR IT WITH", "Koyasan · Nara · Kinosaki"),
    ]
    for i, (label, value) in enumerate(rows):
        yy = 786 + i * 44
        body.append(mono(944, yy, label, size=8.2, fill=MUTED_LIGHT, ls=1.3))
        body.append(text(944, yy + 18, value, size=12.5, fill=INK))
    body.append(rect(944, 950, 152, 32, INK, rx=16))
    body.append(mono(1020, 970, "OPEN IN MAP  →", size=8.2, fill=CREAM, anchor="middle", ls=0.9))
    body.append(mono(1116, 970, "SAVE FOR LATER", size=8.2, fill=MUTED_LIGHT, ls=1.2))

    return svg_doc(
        "03-guide-kyoto",
        "Kuroki Tours — Kyoto field guide",
        "Kyoto field guide hero, article opening, pull quote and at-a-glance panel.",
        defs,
        group("page-guide-kyoto", *body),
    )


# ---------------------------------------------------------------------------
# Page 04 — Map atlas
# ---------------------------------------------------------------------------
def mercator(lat):
    lat = max(min(lat, 85.0), -85.0)
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def load_destinations():
    raw = (SITE / "assets" / "js" / "destinations.js").read_text(encoding="utf-8")
    return json.loads(raw[raw.index("{") : raw.rindex("}") + 1])["destinations"]


def load_east_asia():
    data = json.loads((ROOT / "tools" / "geo" / "east-asia-50m.geojson").read_text(encoding="utf-8"))
    return data["features"]


def map_projection(x, y, w, h, bounds=(104, 14, 155, 56)):
    west, south, east, north = bounds
    span_x = math.radians(east - west)
    span_y = mercator(north) - mercator(south)
    scale = min(w / span_x, h / span_y)
    ox = x + (w - span_x * scale) / 2
    oy = y + (h - span_y * scale) / 2

    def project(lng, lat):
        px = ox + (math.radians(lng) - math.radians(west)) * scale
        py = oy + (mercator(north) - mercator(lat)) * scale
        return px, py

    return project


def polylabel_point(points):
    return points[len(points) // 2]


def page_map():
    body = [rect(0, 0, W, 600, INK)]
    body.append(circle(1440, 20, 240, fill="none", stroke=LINE_DARK, sw=1, opacity=0.07))
    body.append(header("MAP"))
    body.append(crumbs(64, 194, ["Home", "The map"]))
    body.append(
        '<text x="58" y="318" fill="#F5F1E8" font-family="Fraunces" font-size="76" font-weight="300" letter-spacing="-1.8">'
        'Every pin <tspan font-style="italic">has a reason.</tspan></text>'
    )
    body.append(line(64, 360, 1376, 360, stroke=LINE_DARK, sw=1, opacity=0.22))
    body.append(text(64, 404, "Two hundred and nine places, from the Okhotsk coast to the Yaeyama islands. Filter by", size=16.2, fill="#D7D2C6"))
    body.append(text(64, 428, "region or mood, search for a name, then hand the last mile to Google Maps. Positions are", size=16.2, fill="#D7D2C6"))
    body.append(text(64, 452, "approximate; the notes are not.", size=16.2, fill="#D7D2C6"))
    for i, label in enumerate(["209 PLACES", "9 REGIONS", "69 FIELD GUIDES", "OPENSTREETMAP TILES"]):
        body.append(mono(1376, 392 + i * 24, label, size=9.1, fill="#B9C2C9", anchor="end", ls=1.5))

    body.append(rect(64, 492, 204, 50, RED, rx=25))
    body.append(text(166, 522, "BROWSE THE ATLAS  →", size=9.4, fill=CREAM, family=MONO, weight=500, ls=1.0, anchor="middle"))
    body.append(rect(284, 492, 166, 50, "none", rx=25, stroke=LINE_DARK, sw=1, opacity=0.5))
    body.append(text(367, 522, "SEE THE ROUTES", size=9.4, fill=CREAM, family=MONO, weight=500, ls=1.1, anchor="middle"))

    # Atlas shell ---------------------------------------------------------
    body.append(rect(0, 600, W, 424, PAPER))
    body.append(rect(0, 600, 380, 424, PAPER))
    body.append(line(380, 600, 380, 1024, stroke=LINE_LIGHT, sw=1))
    body.append(eyebrow(32, 644, "THE ATLAS", color=MUTED_LIGHT, dash=28))
    body.append(text(30, 686, "209 places.", size=34, fill=INK, family=SERIF, weight=300, ls=-0.6))
    body.append(text(30, 722, "One map.", size=34, fill=INK, family=SERIF, weight=300, ls=-0.6))
    body.append(text(32, 750, "Search, filter, then open a pin. Each place links", size=12.5, fill=MUTED_LIGHT))
    body.append(text(32, 768, "to its field guide or a transport hand-off.", size=12.5, fill=MUTED_LIGHT))

    body.append(rect(24, 790, 332, 42, CARD, rx=21, stroke=LINE_LIGHT, sw=1))
    body.append(circle(46, 811, 6.2, fill="none", stroke=MUTED_LIGHT, sw=1.4))
    body.append(line(51, 816, 56, 821, stroke=MUTED_LIGHT, sw=1.4))
    body.append(text(66, 816, "Search 209 places…", size=11.2, fill=MUTED_LIGHT))

    body.append(rect(24, 842, 332, 36, CARD, rx=5, stroke=LINE_LIGHT, sw=1))
    body.append(mono(40, 864, "ALL NINE REGIONS", size=8.4, fill=INK, ls=1.1))
    body.append(mono(334, 864, "⌄", size=10, fill=MUTED_LIGHT, anchor="end", ls=0))
    body.append(rect(24, 890, 332, 1, LINE_LIGHT))

    chips = ["ALL PLACES", "NATURE", "CULTURE", "FOOD", "ONSEN", "CITY"]
    positions = [(24, 906, 82), (114, 906, 62), (184, 906, 66), (258, 906, 50), (24, 940, 60), (92, 940, 50)]
    for label, (x, y, w) in zip(chips, positions):
        active = label == "ALL PLACES"
        body.append(rect(x, y, w, 26, INK if active else "none", rx=13, stroke="none" if active else LINE_LIGHT, sw=1))
        body.append(mono(x + w / 2, y + 17, label, size=7.8, fill=CREAM if active else MUTED_LIGHT, anchor="middle", ls=0.7))
    body.append(mono(32, 1004, "209 PLACES", size=8.6, fill=INK, ls=1.4))
    body.append(mono(334, 1004, "MAP DATA © OPENSTREETMAP", size=7.4, fill=MUTED_LIGHT, anchor="end", ls=0.6))

    # Map canvas ----------------------------------------------------------
    map_x, map_y, map_w, map_h = 380, 600, 1060, 424
    body.append(rect(map_x, map_y, map_w, map_h, SEA))
    project = map_projection(map_x, map_y, map_w, map_h)
    # Graticule
    for lng in range(110, 156, 10):
        x1, y1 = project(lng, 14)
        x2, y2 = project(lng, 56)
        body.append(line(x1, y1, x2, y2, stroke="#FFFFFF", sw=1, opacity=0.22))
    for lat in range(20, 56, 10):
        x1, y1 = project(104, lat)
        x2, y2 = project(155, lat)
        body.append(line(x1, y1, x2, y2, stroke="#FFFFFF", sw=1, opacity=0.22))

    # Land context, clipped to the map canvas so large neighbours cannot
    # spill into the hero above.
    body.append('<g id="map-land-context" clip-path="url(#map-clip)">')
    for feature in load_east_asia():
        name = feature["properties"].get("ADMIN")
        geom = feature["geometry"]
        polygons = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        paths = []
        for polygon in polygons:
            for ring in polygon[:1]:
                if len(ring) < 6:
                    continue
                step = max(1, len(ring) // 120)
                sampled = ring[::step]
                if ring[-1] not in sampled:
                    sampled.append(ring[-1])
                points = [project(lng, lat) for lng, lat in sampled]
                if all(p[0] < map_x - 40 or p[0] > map_x + map_w + 40 or p[1] < map_y - 40 or p[1] > map_y + map_h + 40 for p in points):
                    continue
                d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in points) + " Z"
                paths.append(d)
        if paths:
            fill = "#E4E0D1" if name != "Japan" else LAND
            body.append(f'<path d="{" ".join(paths)}" fill="{fill}" stroke="{COAST}" stroke-width="0.8" fill-rule="evenodd"/>')

    body.append("</g>")

    # Country labels
    labels = [("CHINA", 116, 36), ("RUSSIA", 133, 50), ("KOREA", 127.5, 38.5), ("JAPAN", 138.6, 37.4), ("PACIFIC OCEAN", 148, 30)]
    for label, lng, lat in labels:
        lx, ly = project(lng, lat)
        if map_x < lx < map_x + map_w and map_y < ly < map_y + map_h:
            body.append(mono(lx, ly, label, size=8.2, fill="#6B7D79" if label != "JAPAN" else "#435A54", anchor="middle", ls=2.2, opacity=0.65))

    # Pins, clustered on a 14 px grid
    destinations = load_destinations()
    clusters = {}
    for place in destinations:
        px, py = project(place["lng"], place["lat"])
        if not (map_x + 6 < px < map_x + map_w - 6 and map_y + 6 < py < map_y + map_h - 6):
            continue
        key = (round(px / 14), round(py / 14))
        cluster = clusters.setdefault(key, {"x": 0, "y": 0, "n": 0, "cats": {}})
        cluster["x"] += px
        cluster["y"] += py
        cluster["n"] += 1
        cluster["cats"][place.get("cat", "culture")] = cluster["cats"].get(place.get("cat", "culture"), 0) + 1
    for cluster in clusters.values():
        cx = cluster["x"] / cluster["n"]
        cy = cluster["y"] / cluster["n"]
        cat = max(cluster["cats"], key=cluster["cats"].get)
        color = CAT_COLORS.get(cat, CAT_COLORS["culture"])
        radius = 3.6 + math.sqrt(cluster["n"]) * 1.9
        body.append(circle(cx, cy, radius, fill=color, stroke=CREAM, sw=1))
        if cluster["n"] >= 4:
            body.append(text(cx, cy + 2.7, str(cluster["n"]), size=7.4, fill=CREAM, family=MONO, weight=500, anchor="middle"))

    # Kyoto callout
    kx, ky = project(135.768, 35.012)
    body.append(circle(kx, ky, 10, fill="none", stroke=RED, sw=1.2, opacity=0.9))
    body.append(circle(kx, ky, 3.4, fill=RED))
    body.append(line(kx + 8, ky - 8, kx + 62, ky - 38, stroke=RED, sw=1, opacity=0.7))
    body.append(rect(kx + 60, ky - 66, 112, 30, CARD, rx=4, stroke=LINE_LIGHT, sw=1))
    body.append(mono(kx + 70, ky - 47, "KYOTO · 35.01N", size=7.4, fill=INK, ls=0.7))

    # Legend, controls, note
    body.append(rect(map_x + 20, map_y + 18, 392, 34, CARD, rx=17, stroke=LINE_LIGHT, sw=1, opacity=0.96))
    items = [("NATURE", "nature"), ("CULTURE", "culture"), ("FOOD", "food"), ("ONSEN", "onsen"), ("CITY", "city")]
    lx = map_x + 38
    for label, cat in items:
        body.append(circle(lx, map_y + 35, 3.4, fill=CAT_COLORS[cat]))
        body.append(mono(lx + 9, map_y + 38, label, size=7.4, fill=MUTED_LIGHT, ls=0.6))
        lx += 74
    body.append(rect(map_x + map_w - 76, map_y + map_h - 94, 30, 30, CARD, rx=4, stroke=LINE_LIGHT, sw=1))
    body.append(mono(map_x + map_w - 61, map_y + map_h - 72, "+", size=15, fill=INK, anchor="middle", ls=0))
    body.append(rect(map_x + map_w - 76, map_y + map_h - 60, 30, 30, CARD, rx=4, stroke=LINE_LIGHT, sw=1))
    body.append(mono(map_x + map_w - 61, map_y + map_h - 38, "−", size=15, fill=INK, anchor="middle", ls=0))
    body.append(mono(map_x + map_w - 18, map_y + map_h - 10, "© OPENSTREETMAP", size=6.8, fill="#5D6F69", anchor="end", ls=0.5, opacity=0.8))

    return svg_doc(
        "04-map",
        "Kuroki Tours — the map",
        "Atlas hero and 209-pin Japan map with filters and a Kyoto callout.",
        [
            '<clipPath id="artboard"><rect width="1440" height="1024"/></clipPath>',
            '<clipPath id="map-clip"><rect x="380" y="600" width="1060" height="424"/></clipPath>',
        ],
        group("page-map", *body),
    )


# ---------------------------------------------------------------------------
# Page 05 — Seasonal
# ---------------------------------------------------------------------------
def page_seasonal():
    defs = ['<clipPath id="artboard"><rect width="1440" height="1024"/></clipPath>']
    body = [rect(0, 0, W, 560, INK)]
    body.append(circle(1450, 20, 250, fill="none", stroke=LINE_DARK, sw=1, opacity=0.07))
    body.append(header("SEASONS"))
    body.append(crumbs(64, 182, ["Home", "Seasons"]))
    body.append(text(58, 302, "The year, in", size=78, fill=CREAM, family=SERIF, weight=300, ls=-1.8))
    body.append(text(58, 382, "four movements.", size=82, fill=CREAM, family=SERIF, weight=300, style="italic", ls=-2.2))
    body.append(line(64, 422, 1376, 422, stroke=LINE_DARK, sw=1, opacity=0.22))
    body.append(text(64, 462, "Japan does not have one high season; it has a calendar that moves north and uphill. This is", size=16.2, fill="#D7D2C6"))
    body.append(text(64, 486, "the honest version: what each season is good at, what it costs you, and where the", size=16.2, fill="#D7D2C6"))
    body.append(text(64, 510, "weather is likely to change the plan.", size=16.2, fill="#D7D2C6"))
    for i, label in enumerate(["SPRING · SUMMER · AUTUMN · WINTER", "CHERRY & AUTUMN 2026", "MONTH-BY-MONTH NOTES", "UPDATED 2026.12"]):
        body.append(mono(1376, 448 + i * 23, label, size=8.8, fill="#B9C2C9", anchor="end", ls=1.3))

    body.append(rect(0, 560, W, 464, PAPER))
    body.append(eyebrow(64, 620, "THE CALENDAR", color=MUTED_LIGHT))
    body.append(mono(64, 650, "MARCH  →  FEBRUARY", size=8.8, fill=MUTED_LIGHT, ls=1.5))
    body.append(text(596, 630, "Four seasons, not", size=46, fill=INK, family=SERIF, weight=300, ls=-0.7))
    body.append(text(596, 680, "four brochures.", size=46, fill=INK, family=SERIF, weight=300, ls=-0.7))
    body.append(text(596, 718, "Every season has an argument. The trick is to match it to the trip you actually want,", size=14.5, fill=MUTED_LIGHT))
    body.append(text(596, 740, "not the one the photos promise.", size=14.5, fill=MUTED_LIGHT))
    body.append(line(596, 762, 1376, 762, stroke=LINE_LIGHT, sw=1))

    seasons = [
        ("SPRING", "03 — 05", "Cherry & first warmth", "season-spring-900.jpg", "#C46A72"),
        ("SUMMER", "06 — 08", "Festivals & high country", "season-summer-900.jpg", "#5E7F5A"),
        ("AUTUMN", "09 — 11", "Colour, slowly", "season-autumn-900.jpg", "#B45A44"),
        ("WINTER", "12 — 02", "Snow & quiet cities", "season-winter-900.jpg", "#6C8FA8"),
    ]
    for i, (name, months, title, rel, accent) in enumerate(seasons):
        x = 64 + i * 334
        y = 784
        w, h = 310, 220
        clip = f"season-clip-{i}"
        defs.append(f'<clipPath id="{clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9"/></clipPath>')
        body.append(f'<g id="season-card-{name.lower()}" clip-path="url(#{clip})">')
        body.append(rect(x, y, w, h, CARD))
        body.append(image_tag(rel, x, y, w, 126, focus_y=0.5))
        body.append(rect(x, y, w, 126, INK, opacity=0.08))
        body.append(rect(x, y + 126, w, 94, CARD))
        body.append(mono(x + 18, y + 150, f"{name}  ·  {months}", size=8.2, fill=accent, ls=1.2))
        body.append(text(x + 18, y + 180, title, size=20.5, fill=INK, family=SERIF, weight=400, ls=-0.2))
        body.append(line(x + 18, y + 198, x + 42, y + 198, stroke=accent, sw=2))
        body.append(mono(x + w - 18, y + 198, "→", size=12, fill=INK, anchor="end", ls=0))
        body.append("</g>")

    return svg_doc(
        "05-seasonal",
        "Kuroki Tours — seasons",
        "Seasonal hub hero and four season cards.",
        defs,
        group("page-seasonal", *body),
    )


# ---------------------------------------------------------------------------
# Page 06 — Admin
# ---------------------------------------------------------------------------
def nav_icon(kind, x, y, color):
    if kind == "grid":
        return "".join(rect(x + (i % 2) * 7, y + (i // 2) * 7, 5, 5, "none", rx=1, stroke=color, sw=1.2) for i in range(4))
    if kind == "sun":
        return circle(x + 8, y + 8, 3.4, fill="none", stroke=color, sw=1.2) + "".join(
            line(x + 8 + 6.5 * math.cos(a), y + 8 + 6.5 * math.sin(a), x + 8 + 8.5 * math.cos(a), y + 8 + 8.5 * math.sin(a), stroke=color, sw=1.2)
            for a in [i * math.pi / 4 for i in range(8)]
        )
    if kind == "file":
        return f'<path d="M{x + 3} {y + 1.5}h7l4 4V{y + 15}h-11z" fill="none" stroke="{color}" stroke-width="1.2"/><path d="M{x + 10} {y + 1.5}v4h4" fill="none" stroke="{color}" stroke-width="1.2"/>'
    if kind == "star":
        return f'<path d="M{x + 8} {y + 1.5}l1.8 3.7 4 .6-2.9 2.8.7 4-3.6-1.9-3.6 1.9.7-4L{x + 2.2} {y + 5.8}l4-.6z" fill="none" stroke="{color}" stroke-width="1.1"/>'
    if kind == "mail":
        return rect(x + 1.5, y + 3, 13, 10, "none", rx=1.5, stroke=color, sw=1.2) + line(x + 2, y + 4, x + 8, y + 9, stroke=color, sw=1.2) + line(x + 14, y + 4, x + 8, y + 9, stroke=color, sw=1.2)
    if kind == "sliders":
        return line(x + 1, y + 5, x + 15, y + 5, stroke=color, sw=1.2) + line(x + 1, y + 11, x + 15, y + 11, stroke=color, sw=1.2) + circle(x + 6, y + 5, 2, fill=INK, stroke=color, sw=1.2) + circle(x + 11, y + 11, 2, fill=INK, stroke=color, sw=1.2)
    return rect(x + 2, y + 2, 12, 12, "none", rx=2, stroke=color, sw=1.2) + line(x + 2, y + 6, x + 14, y + 6, stroke=color, sw=1.2)


def page_admin():
    defs = [
        '<clipPath id="artboard"><rect width="1440" height="1024"/></clipPath>',
        '<pattern id="admin-grid" width="32" height="32" patternUnits="userSpaceOnUse">'
        '<path d="M32 0H0V32" fill="none" stroke="#0B1B2B" stroke-opacity=".045" stroke-width="1"/>'
        "</pattern>",
    ]
    body = [rect(0, 0, W, H, PAPER)]
    body.append(rect(244, 0, 1196, H, "url(#admin-grid)"))

    # Sidebar -------------------------------------------------------------
    body.append(rect(0, 0, 244, H, INK))
    body.append(brand_logo(24, 24, 0.16, name="admin-brand-logo"))
    body.append(circle(28, 92, 3, fill="#77A98B"))
    body.append(mono(38, 95, "STATIC DEMO · LOCALSTORAGE", size=7.2, fill="#8295A4", ls=0.8))
    body.append(mono(24, 138, "STUDIO", size=7.6, fill="#718391", ls=1.5))
    nav_items = [
        ("Overview", "grid", True),
        ("Season & year", "sun", False),
        ("Pages", "file", False),
        ("Reviews", "star", False),
        ("Newsletter", "mail", False),
        ("Settings", "sliders", False),
        ("Data & export", "data", False),
    ]
    for i, (label, icon, active) in enumerate(nav_items):
        yy = 154 + i * 44
        if active:
            body.append(rect(12, yy, 220, 38, "#14293C", rx=6))
            body.append(rect(12, yy + 8, 2.5, 22, RED))
        color = "#E6E0D5" if active else "#A9B6C1"
        body.append(nav_icon(icon, 28, yy + 11, color))
        body.append(text(54, yy + 24, label, size=11.5, fill=color, family=SANS, weight=500 if active else 400, ls=0.1))
        if label == "Pages":
            body.append(mono(212, yy + 23, "133", size=7.4, fill="#8295A4", anchor="end", ls=0.5))
        if label == "Reviews":
            body.append(mono(212, yy + 23, "4", size=7.4, fill="#8295A4", anchor="end", ls=0.5))
        if label == "Newsletter":
            body.append(mono(212, yy + 23, "0", size=7.4, fill="#8295A4", anchor="end", ls=0.5))

    body.append(line(24, 910, 220, 910, stroke=LINE_DARK, sw=1, opacity=0.14))
    body.append(mono(24, 940, "↗  VIEW THE SITE", size=8.4, fill="#D9D4C9", ls=1.2))
    body.append(text(24, 968, "Log out", size=11.5, fill="#8FA0AE"))
    body.append(mono(24, 1000, "KUROKI TOURS · ADMIN DEMO", size=7, fill="#5F7282", ls=0.8))
    body.append(mono(24, 1014, "V1.0 · 2026", size=7, fill="#5F7282", ls=0.8))

    # Topbar --------------------------------------------------------------
    body.append(rect(244, 0, 1196, 64, PAPER))
    body.append(line(244, 64, 1440, 64, stroke=LINE_LIGHT, sw=1))
    body.append(mono(296, 38, "KUROKI  /  OVERVIEW", size=8.2, fill=MUTED_LIGHT, ls=1.5))
    body.append(circle(1092, 33, 3.4, fill="#8FB3C9"))
    body.append(mono(1103, 36, "WINTER 2026/27", size=8.2, fill=INK, ls=1.1))
    body.append(rect(1224, 18, 76, 28, "none", rx=14, stroke=LINE_LIGHT, sw=1))
    body.append(mono(1262, 36, "VIEW SITE", size=7.6, fill=INK, anchor="middle", ls=0.8))
    body.append(circle(1349, 32, 16, fill=INK))
    body.append(mono(1349, 36, "ST", size=8, fill=CREAM, anchor="middle", ls=0.5))

    # Intro ---------------------------------------------------------------
    body.append(mono(296, 112, "STUDIO OVERVIEW · DEMO", size=8.2, fill=MUTED_LIGHT, ls=1.6))
    body.append(
        '<text x="294" y="184" fill="#0B1B2B" font-family="Fraunces" font-size="52" font-weight="300" letter-spacing="-0.8">'
        'Good morning, <tspan font-style="italic">studio.</tspan></text>'
    )
    body.append(text(296, 220, "This is the control room for the Kuroki site. Change the seasonal layer, add a page, replace the sample", size=14, fill=MUTED_LIGHT))
    body.append(text(296, 242, "reviews, or pause the preview. Every change is stored in this browser.", size=14, fill=MUTED_LIGHT))

    # Stat cards ----------------------------------------------------------
    stats = [
        ("PAGES IN THE REGISTRY", "133", "0 hidden · 0 custom"),
        ("CURRENT SEASONAL LAYER", "Winter", "2026 · calendar season"),
        ("POSTCARDS LIST", "0", "local email addresses"),
        ("SAMPLE REVIEWS", "4", "editorial demo content"),
    ]
    for i, (label, value, sub) in enumerate(stats):
        x = 296 + i * 274
        y = 280
        w = 254
        body.append(rect(x, y, w, 132, CARD, rx=10, stroke=LINE_LIGHT, sw=1))
        body.append(f'<path d="M{x + w - 52} {y + 1}q51 0 51 51v-52z" fill="none"/>')
        body.append(circle(x + w - 4, y + 2, 30, fill="none", stroke=LINE_LIGHT, sw=1, opacity=0.8))
        body.append(mono(x + 20, y + 28, label, size=7.4, fill=MUTED_LIGHT, ls=1.1))
        body.append(text(x + 18, y + 76, value, size=36, fill=INK, family=SERIF, weight=300, ls=-0.6))
        body.append(text(x + 20, y + 104, sub, size=10.5, fill=MUTED_LIGHT))

    # Health card ---------------------------------------------------------
    body.append(rect(296, 438, 640, 426, CARD, rx=10, stroke=LINE_LIGHT, sw=1))
    body.append(mono(320, 472, "HEALTH CHECK", size=7.8, fill=MUTED_LIGHT, ls=1.5))
    body.append(rect(760, 456, 150, 28, "none", rx=14, stroke=LINE_LIGHT, sw=1))
    body.append(mono(835, 474, "ALL LOCAL", size=7.4, fill=MUTED_LIGHT, anchor="middle", ls=1.0))
    body.append(text(318, 520, "What this build contains.", size=28, fill=INK, family=SERIF, weight=300, ls=-0.3))
    body.append(line(320, 540, 912, 540, stroke=LINE_LIGHT, sw=1))
    rows = [
        ("Static pages generated", "133", "READY"),
        ("Destination atlas", "209", "MAPPED"),
        ("Field guides", "69", "WRITTEN"),
        ("Photography & fonts", "Local", "OFFLINE"),
        ("Map tiles", "OpenStreetMap", "INTERNET"),
        ("Admin storage", "localStorage", "PER BROWSER"),
    ]
    for i, (label, value, tag) in enumerate(rows):
        yy = 572 + i * 46
        body.append(text(320, yy, label, size=12, fill=INK))
        body.append(mono(760, yy, value, size=8.2, fill=MUTED_LIGHT, anchor="end", ls=0.8))
        body.append(mono(900, yy, tag, size=7, fill=MUTED_LIGHT, anchor="end", ls=0.7))
        body.append(line(320, yy + 16, 912, yy + 16, stroke=LINE_LIGHT, sw=0.8, opacity=0.7))

    # Preview card --------------------------------------------------------
    body.append(rect(960, 438, 416, 426, CARD, rx=10, stroke=LINE_LIGHT, sw=1))
    body.append(image_tag("kanto-tokyo-900.jpg", 960, 438, 416, 158, focus_x=0.55, focus_y=0.5))
    body.append(rect(960, 438, 416, 158, INK, opacity=0.1))
    body.append(rect(980, 568, 128, 18, "#0B1B2B", rx=9, opacity=0.72))
    body.append(mono(1044, 581, "WINTER 2026/27", size=6.8, fill=CREAM, anchor="middle", ls=0.8))
    body.append(mono(984, 626, "LIVE PREVIEW", size=7.4, fill=MUTED_LIGHT, ls=1.4))
    body.append(
        '<text x="982" y="662" fill="#0B1B2B" font-family="Fraunces" font-size="25" font-weight="300">'
        'The seasonal layer</text>'
    )
    body.append(
        '<text x="982" y="690" fill="#0B1B2B" font-family="Fraunces" font-size="25" font-weight="300">'
        'is <tspan font-style="italic">Winter 2026/27.</tspan></text>'
    )
    body.append(text(984, 720, "The season changes accent colours, the chip in the header,", size=11.2, fill=MUTED_LIGHT))
    body.append(text(984, 738, "the seasonal atlas and the note in the homepage hero.", size=11.2, fill=MUTED_LIGHT))
    body.append(text(984, 756, "The year travels with it.", size=11.2, fill=MUTED_LIGHT))
    body.append(rect(984, 784, 114, 34, INK, rx=4))
    body.append(mono(1041, 805, "CHANGE SEASON", size=7.4, fill=CREAM, anchor="middle", ls=0.6))
    body.append(rect(1108, 784, 132, 34, "none", rx=4, stroke=LINE_LIGHT, sw=1))
    body.append(mono(1174, 805, "OPEN SEASONS PAGE", size=7.2, fill=INK, anchor="middle", ls=0.5))

    # Bottom cards --------------------------------------------------------
    body.append(rect(296, 884, 640, 112, CARD, rx=10, stroke=LINE_LIGHT, sw=1))
    body.append(mono(320, 914, "ACTIVITY", size=7.6, fill=MUTED_LIGHT, ls=1.5))
    body.append(mono(912, 914, "CLEAR", size=7.2, fill=MUTED_LIGHT, anchor="end", ls=1.2))
    body.append(text(320, 946, "Season changed to winter", size=12, fill=INK))
    body.append(mono(912, 946, "JUST NOW", size=7.2, fill=MUTED_LIGHT, anchor="end", ls=0.8))
    body.append(line(320, 960, 912, 960, stroke=LINE_LIGHT, sw=0.8))

    body.append(rect(960, 884, 416, 112, CARD, rx=10, stroke=LINE_LIGHT, sw=1))
    body.append(mono(984, 914, "SHORTCUTS", size=7.6, fill=MUTED_LIGHT, ls=1.5))
    body.append(text(984, 946, "Open the atlas", size=12, fill=INK))
    body.append(text(1188, 946, "Add a page", size=12, fill=INK))
    body.append(text(1298, 946, "Reviews", size=12, fill=INK))
    body.append(line(984, 960, 1352, 960, stroke=LINE_LIGHT, sw=0.8))

    return svg_doc(
        "06-admin",
        "Kuroki Tours — admin demo",
        "Static admin overview with sidebar, registry stats, health check and seasonal preview.",
        defs,
        group("page-admin", *body),
    )


# ---------------------------------------------------------------------------
# Document wrapper
# ---------------------------------------------------------------------------
def svg_doc(slug, title, desc, defs, body):
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1024" viewBox="0 0 1440 1024" '
        'role="img" aria-labelledby="page-title page-desc">\n'
        f"<title id=\"page-title\">{esc(title)}</title>\n"
        f"<desc id=\"page-desc\">{esc(desc)}</desc>\n"
        f"<defs>{''.join(defs)}</defs>\n"
        f"{body}\n"
        "</svg>\n"
    )


PAGES = [
    ("01-home.svg", page_home),
    ("02-destinations.svg", page_destinations),
    ("03-guide-kyoto.svg", page_guide),
    ("04-map.svg", page_map),
    ("05-seasonal.svg", page_seasonal),
    ("06-admin.svg", page_admin),
]


def main():
    manifest = []
    for filename, builder in PAGES:
        content = builder()
        path = OUT / filename
        path.write_text(content, encoding="utf-8")
        manifest.append({"file": filename, "bytes": path.stat().st_size})
        print(f"{filename:24} {path.stat().st_size / 1024:8.1f} KB")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Figma page SVGs written to", OUT)


if __name__ == "__main__":
    main()
