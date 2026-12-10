"""Compose the Kuroki Tours mockup set (2000 x 3000, Pinterest / client ready).

Screenshots are captured from the live site at retina scale, framed with the
SetGet device-mockup API (transparent PNG), then composed here with the Kuroki
editorial system. Rendered at 3x and downsampled for crisp type and edges.

Usage:
    python mockups/tools/compose.py            # all pieces + PDF
    python mockups/tools/compose.py --only 01  # one or more index prefixes
    python mockups/tools/compose.py --no-pdf
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FRAMES = ROOT / "frames"
ASSETS = ROOT / "assets"
OUT = ROOT / "pinterest"
FONTS = ROOT.parent / "figma" / "fonts"
OUT.mkdir(parents=True, exist_ok=True)

S = 3  # supersampling factor
OUT_W, OUT_H = 2000, 3000
W, H = 1000 * S, 1500 * S

INK = (11, 27, 43)
INK_TOP = (13, 33, 52)
INK_BOTTOM = (7, 19, 31)
PAPER = (244, 240, 230)
PAPER_TOP = (247, 243, 234)
PAPER_BOTTOM = (238, 232, 219)
PAPER2 = (236, 230, 216)
PAPER2_TOP = (240, 234, 222)
PAPER2_BOTTOM = (231, 223, 208)
RED = (214, 32, 42)
WHITE = (255, 253, 248)

FONT_DISPLAY = FONTS / "Fraunces-Variable.ttf"
FONT_DISPLAY_ITALIC = FONTS / "Fraunces-Italic-Variable.ttf"
FONT_BODY = FONTS / "PlusJakartaSans-Variable.ttf"
FONT_MONO = FONTS / "IBMPlexMono-Medium.ttf"

_font_cache: dict[tuple, ImageFont.FreeTypeFont] = {}


def sc(value: float) -> int:
    return int(round(value * S))


def rgba(color: tuple[int, int, int], alpha: float = 1.0) -> tuple[int, int, int, int]:
    return (*color, int(round(255 * max(0.0, min(1.0, alpha)))))


def display(size: float, weight: int = 520, italic: bool = False) -> ImageFont.FreeTypeFont:
    key = ("display", size, weight, italic)
    if key not in _font_cache:
        path = FONT_DISPLAY_ITALIC if italic else FONT_DISPLAY
        font = ImageFont.truetype(str(path), sc(size))
        font.set_variation_by_axes([144, weight, 0, 1])
        _font_cache[key] = font
    return _font_cache[key]


def body(size: float, weight: int = 400) -> ImageFont.FreeTypeFont:
    key = ("body", size, weight)
    if key not in _font_cache:
        font = ImageFont.truetype(str(FONT_BODY), sc(size))
        font.set_variation_by_axes([weight])
        _font_cache[key] = font
    return _font_cache[key]


def mono(size: float) -> ImageFont.FreeTypeFont:
    key = ("mono", size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(str(FONT_MONO), sc(size))
    return _font_cache[key]


def tracked_width(text: str, font: ImageFont.FreeTypeFont, tracking: float) -> float:
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    return sum(d.textlength(ch, font=font) for ch in text) + sc(tracking) * max(0, len(text) - 1)


def draw_top(
    img: Image.Image,
    x: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    anchor: str = "l",
) -> None:
    """Draw text with the top of its box at (x, y), using a baseline anchor."""
    d = ImageDraw.Draw(img)
    ascent = font.getmetrics()[0]
    x_s, y_s = sc(x), sc(y) + ascent
    if anchor == "r":
        d.text((x_s, y_s), text, font=font, fill=fill, anchor="rs")
    elif anchor == "m":
        d.text((x_s, y_s), text, font=font, fill=fill, anchor="ms")
    else:
        d.text((x_s, y_s), text, font=font, fill=fill, anchor="ls")


def draw_tracked(
    img: Image.Image,
    x: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    tracking: float = 0.0,
    anchor: str = "l",
) -> None:
    d = ImageDraw.Draw(img)
    ascent = font.getmetrics()[0]
    tr = sc(tracking)
    total = tracked_width(text, font, tracking)
    x_s = sc(x)
    if anchor == "r":
        x_s -= total
    elif anchor == "m":
        x_s -= total / 2
    y_s = sc(y) + ascent
    for ch in text:
        d.text((x_s, y_s), ch, font=font, fill=fill, anchor="ls")
        x_s += d.textlength(ch, font=font) + tr


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: float) -> list[str]:
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    max_s = sc(max_width)
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if not current or d.textlength(trial, font=font) <= max_s:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_para(
    img: Image.Image,
    x: float,
    y: float,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int, int],
    max_width: float,
    size: float,
    line_height: float = 1.55,
) -> float:
    lines = wrap_text(text, font, max_width)
    for line in lines:
        draw_top(img, x, y, line, font, fill)
        y += size * line_height
    return y


def background(kind: str) -> Image.Image:
    if kind == "ink":
        top, bottom = INK_TOP, INK_BOTTOM
        dark = True
    elif kind == "paper2":
        top, bottom = PAPER2_TOP, PAPER2_BOTTOM
        dark = False
    else:
        top, bottom = PAPER_TOP, PAPER_BOTTOM
        dark = False

    base = Image.new("RGBA", (W, H), rgba(top))
    bottom_img = Image.new("RGBA", (W, H), rgba(bottom))
    mask = Image.linear_gradient("L").resize((W, H), Image.BILINEAR)
    img = Image.composite(bottom_img, base, mask)

    noise = Image.effect_noise((W // 2, H // 2), 22).resize((W, H), Image.BILINEAR)
    grain = Image.new("RGBA", (W, H), (255, 255, 255, 0) if dark else (11, 27, 43, 0))
    if dark:
        grain.putalpha(noise.point(lambda v: int(v * 0.045)))
    else:
        grain.putalpha(noise.point(lambda v: int((255 - v) * 0.035)))
    img.alpha_composite(grain)

    # Oversized editorial circle, echoing the site's hero arc.
    arc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(arc)
    d.ellipse(
        [sc(980 - 380), sc(110 - 380), sc(980 + 380), sc(110 + 380)],
        outline=rgba(PAPER if dark else INK, 0.07),
        width=sc(1),
    )
    img.alpha_composite(arc)
    return img


def add_glow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color: tuple[int, int, int],
    alpha: int,
    blur: float,
) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([sc(cx - rx), sc(cy - ry), sc(cx + rx), sc(cy + ry)], fill=(*color, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    img.alpha_composite(layer)


def load_frame(name: str, width: float) -> Image.Image:
    frame = Image.open(FRAMES / f"{name}.png").convert("RGBA")
    height = round(frame.height * sc(width) / frame.width)
    return frame.resize((sc(width), height), Image.LANCZOS)


def add_shadow(
    img: Image.Image,
    frame: Image.Image,
    x: float,
    y: float,
    offset_y: float = 22,
    blur: float = 28,
    opacity: int = 65,
) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    black = Image.new("RGBA", frame.size, (0, 0, 0, 255))
    black.putalpha(frame.getchannel("A"))
    layer.alpha_composite(black, (sc(x), sc(y + offset_y)))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    alpha = layer.getchannel("A").point(lambda v: int(v * opacity / 255))
    layer.putalpha(alpha)
    img.alpha_composite(layer)


def add_rim(
    img: Image.Image,
    frame: Image.Image,
    x: float,
    y: float,
    color: tuple[int, int, int] = PAPER,
    alpha: int = 55,
) -> None:
    a = frame.getchannel("A")
    dilated = a.filter(ImageFilter.MaxFilter(7))
    rim_alpha = ImageChops.subtract(dilated, a).point(lambda v: int(v * alpha / 255))
    rim = Image.new("RGBA", frame.size, (*color, 0))
    rim.putalpha(rim_alpha)
    img.alpha_composite(rim, (sc(x), sc(y)))


def paste_frame(
    img: Image.Image,
    name: str,
    x: float,
    y: float,
    width: float,
    *,
    dark_bg: bool,
    light_frame: bool = False,
    shadow_opacity: int = 65,
    rim: bool = False,
) -> tuple[float, float]:
    frame = load_frame(name, width)
    add_shadow(img, frame, x, y, offset_y=22 if dark_bg else 20, blur=30, opacity=shadow_opacity)
    if rim:
        add_rim(img, frame, x, y)
    img.alpha_composite(frame, (sc(x), sc(y)))
    return width, frame.height / S


def draw_header(img: Image.Image, dark: bool, label: str) -> None:
    logo_name = "logo-paper.png" if dark else "logo-ink.png"
    logo = Image.open(ASSETS / logo_name).convert("RGBA")
    logo_h = sc(31)
    logo_w = round(logo.width * logo_h / logo.height)
    logo = logo.resize((logo_w, logo_h), Image.LANCZOS)
    img.alpha_composite(logo, (sc(64), sc(52)))

    fg = rgba(PAPER if dark else INK, 0.55)
    font = mono(10.5)
    draw_tracked(img, 936, 67, label, font, fg, tracking=1.7, anchor="r")

    width = tracked_width(label, font, 1.7) / S
    dot_x = 936 - width - 13
    d = ImageDraw.Draw(img)
    d.ellipse([sc(dot_x - 3), sc(70), sc(dot_x + 3), sc(76)], fill=rgba(RED, 0.95))

    d.line([(sc(40), sc(116)), (sc(960), sc(116))], fill=rgba(PAPER if dark else INK, 0.11), width=sc(1))
    d.line([(sc(40), sc(116)), (sc(40), sc(1424))], fill=rgba(PAPER if dark else INK, 0.075), width=sc(1))
    d.line([(sc(960), sc(116)), (sc(960), sc(1424))], fill=rgba(PAPER if dark else INK, 0.075), width=sc(1))


def draw_footer(img: Image.Image, dark: bool, index: int, page: str) -> None:
    fg = rgba(PAPER if dark else INK, 0.52)
    d = ImageDraw.Draw(img)
    d.line([(sc(40), sc(1424)), (sc(960), sc(1424))], fill=rgba(PAPER if dark else INK, 0.12), width=sc(1))
    draw_tracked(img, 64, 1443, "KUROKI TOURS", mono(10), fg, tracking=1.8)
    draw_tracked(
        img,
        500,
        1445,
        "i-am-just-a-little-stone.github.io/kuroki-tours",
        mono(8.6),
        rgba(PAPER if dark else INK, 0.4),
        tracking=0.7,
        anchor="m",
    )
    draw_tracked(img, 936, 1443, f"{index:02d} / 12   ·   {page}", mono(10), fg, tracking=1.6, anchor="r")


def draw_eyebrow(img: Image.Image, dark: bool, text: str) -> None:
    d = ImageDraw.Draw(img)
    d.line([(sc(64), sc(174)), (sc(94), sc(174))], fill=rgba(RED, 0.95), width=sc(2))
    draw_tracked(img, 106, 165, text, mono(10.5), rgba(PAPER if dark else INK, 0.72), tracking=2.1)


def draw_tag(img: Image.Image, dark: bool, x: float, y: float, text: str, anchor: str = "l") -> None:
    fg = rgba(PAPER if dark else INK, 0.44)
    d = ImageDraw.Draw(img)
    width = tracked_width(text, mono(9), 1.4) / S
    dot_x = x if anchor == "l" else x - width - 10
    d.ellipse([sc(dot_x), sc(y + 5), sc(dot_x + 5), sc(y + 10)], fill=rgba(RED, 0.9))
    text_x = x + 10 if anchor == "l" else x
    draw_tracked(img, text_x, y, text, mono(9), fg, tracking=1.4, anchor=anchor)


def draw_meta(img: Image.Image, dark: bool, items: list[str], y: float = 1225) -> None:
    d = ImageDraw.Draw(img)
    d.line([(sc(64), sc(y - 20)), (sc(936), sc(y - 20))], fill=rgba(PAPER if dark else INK, 0.12), width=sc(1))
    fg = rgba(PAPER if dark else INK, 0.56)
    for i, item in enumerate(items[:4]):
        x = 64 + i * 218
        draw_tracked(img, x, y, item.upper(), mono(9.8), fg, tracking=1.35)
        if i:
            d.line([(sc(x - 18), sc(y - 2)), (sc(x - 18), sc(y + 12))], fill=rgba(PAPER if dark else INK, 0.12), width=sc(1))


def draw_watermark(img: Image.Image, dark: bool, index: int, x: float, y: float, size: float, anchor: str = "r") -> None:
    font = display(size, weight=420)
    draw_top(img, x, y, f"{index:02d}", font, rgba(PAPER if dark else INK, 0.045), anchor=anchor)


def draw_title(img: Image.Image, dark: bool, lines: list[tuple[str, bool]], y: float, size: float) -> float:
    color = rgba(PAPER if dark else INK, 0.98)
    line_h = size * 0.96
    for i, (text, italic) in enumerate(lines):
        draw_top(img, 64, y + i * line_h, text, display(size, 520, italic), color)
    return y + len(lines) * line_h


def draw_quote(img: Image.Image, dark: bool, quote: str, y: float) -> None:
    d = ImageDraw.Draw(img)
    d.line([(sc(64), sc(y)), (sc(108), sc(y))], fill=rgba(RED, 0.9), width=sc(2))
    font = display(26, 500, True)
    end = draw_para(img, 64, y + 20, quote, font, rgba(PAPER if dark else INK, 0.8), 370, 26, 1.18)
    draw_tracked(img, 64, end + 12, "KUROKI FIELD NOTES", mono(8.6), rgba(PAPER if dark else INK, 0.42), tracking=1.6)


def draw_spec(img: Image.Image, dark: bool, rows: list[tuple[str, str]], y: float = 600) -> None:
    for i, (label, value) in enumerate(rows):
        row_y = y + i * 36
        draw_tracked(img, 64, row_y, label, mono(8.8), rgba(PAPER if dark else INK, 0.42), tracking=1.5)
        draw_tracked(img, 178, row_y - 1, value, mono(9.8), rgba(PAPER if dark else INK, 0.7), tracking=1.2)
        d = ImageDraw.Draw(img)
        d.line([(sc(64), sc(row_y + 22)), (sc(404), sc(row_y + 22))], fill=rgba(PAPER if dark else INK, 0.08), width=sc(1))


def draw_seasons(img: Image.Image, dark: bool) -> None:
    seasons = [
        ("01 / SPRING", "MARCH – MAY", (217, 166, 180)),
        ("02 / SUMMER", "JUNE – AUGUST", (111, 143, 126)),
        ("03 / AUTUMN", "SEPT – NOV", (185, 71, 42)),
        ("04 / WINTER", "DEC – FEB", (108, 127, 146)),
    ]
    d = ImageDraw.Draw(img)
    d.line([(sc(64), sc(1300)), (sc(936), sc(1300))], fill=rgba(PAPER if dark else INK, 0.12), width=sc(1))
    for i, (title, months, color) in enumerate(seasons):
        x = 64 + i * 218
        d.rectangle([sc(x), sc(1320), sc(x + 7), sc(1327)], fill=(*color, 255))
        draw_tracked(img, x + 14, 1318, title, mono(9.8), rgba(PAPER if dark else INK, 0.62), tracking=1.3)
        draw_tracked(img, x + 14, 1342, months, mono(8.4), rgba(PAPER if dark else INK, 0.4), tracking=1.2)


def render_browser(cfg: dict) -> Image.Image:
    dark = cfg["bg"] == "ink"
    img = background(cfg["bg"])
    draw_header(img, dark, cfg.get("top_label", "DIGITAL FIELD GUIDES · 2026/27"))
    draw_eyebrow(img, dark, cfg["eyebrow"])
    title_bottom = draw_title(img, dark, cfg["title"], 200, cfg.get("title_size", 86))
    draw_para(
        img,
        64,
        title_bottom + 28,
        cfg["caption"],
        body(20, 400),
        rgba(PAPER if dark else INK, 0.66),
        cfg.get("caption_width", 640),
        20,
        1.55,
    )
    frame_y = cfg.get("frame_y", 520)
    draw_tag(img, dark, 64, frame_y - 26, cfg.get("tag", "LIVE PREVIEW / 1440 × 1000"))
    width, height = paste_frame(
        img,
        cfg["frame"],
        64,
        frame_y,
        872,
        dark_bg=dark,
        light_frame=cfg.get("light", False),
        shadow_opacity=105 if dark else 62,
    )
    if dark and cfg.get("light", False):
        # a soft paper halo behind a light browser on ink
        pass
    draw_meta(img, dark, cfg["meta"], 1225)
    draw_watermark(img, dark, cfg["index"], 936, 1288, 116)
    draw_footer(img, dark, cfg["index"], cfg["page"])
    return img


def render_phone(cfg: dict) -> Image.Image:
    dark = cfg["bg"] == "ink"
    img = background(cfg["bg"])
    if dark:
        add_glow(img, 710, 860, 300, 440, PAPER, 13, 100)
    else:
        add_glow(img, 710, 860, 300, 440, RED, 8, 110)

    draw_header(img, dark, cfg.get("top_label", "DIGITAL FIELD GUIDES · 2026/27"))
    draw_eyebrow(img, dark, cfg["eyebrow"])
    title_bottom = draw_title(img, dark, cfg["title"], 205, cfg.get("title_size", 62))
    draw_para(
        img,
        64,
        title_bottom + 30,
        cfg["caption"],
        body(19, 400),
        rgba(PAPER if dark else INK, 0.68),
        392,
        19,
        1.55,
    )
    draw_spec(img, dark, cfg["spec"], 600)
    draw_quote(img, dark, cfg["quote"], 792)

    phone_x, phone_y, phone_w = 486, 390, 450
    draw_tag(img, dark, phone_x, phone_y - 26, cfg.get("tag", "LIVE PREVIEW / 390 × 844"))
    paste_frame(
        img,
        cfg["frame"],
        phone_x,
        phone_y,
        phone_w,
        dark_bg=dark,
        shadow_opacity=115 if dark else 58,
        rim=dark,
    )
    draw_watermark(img, dark, cfg["index"], 64, 1108, 168, anchor="l")
    draw_footer(img, dark, cfg["index"], cfg["page"])
    return img


def render_tablet(cfg: dict) -> Image.Image:
    dark = False
    img = background(cfg["bg"])
    add_glow(img, 500, 880, 350, 340, RED, 8, 110)
    draw_header(img, dark, cfg.get("top_label", "DIGITAL FIELD GUIDES · 2026/27"))
    draw_eyebrow(img, dark, cfg["eyebrow"])
    title_bottom = draw_title(img, dark, cfg["title"], 200, cfg.get("title_size", 84))
    draw_para(
        img,
        64,
        title_bottom + 28,
        cfg["caption"],
        body(20, 400),
        rgba(INK, 0.66),
        640,
        20,
        1.55,
    )
    paste_frame(
        img,
        cfg["frame"],
        190,
        480,
        620,
        dark_bg=False,
        shadow_opacity=55,
    )
    draw_seasons(img, dark)
    draw_footer(img, dark, cfg["index"], cfg["page"])
    return img


def render_cover(cfg: dict) -> Image.Image:
    dark = False
    img = background(cfg["bg"])
    add_glow(img, 760, 1030, 330, 320, RED, 7, 110)
    draw_header(img, dark, cfg.get("top_label", "DIGITAL FIELD GUIDES · 2026/27"))
    draw_eyebrow(img, dark, cfg["eyebrow"])
    title_bottom = draw_title(img, dark, cfg["title"], 200, cfg.get("title_size", 88))
    draw_para(
        img,
        64,
        title_bottom + 28,
        cfg["caption"],
        body(20, 400),
        rgba(INK, 0.66),
        cfg.get("caption_width", 660),
        20,
        1.55,
    )
    draw_tag(img, dark, 64, 504, cfg.get("tag", "LIVE PREVIEW / DESKTOP + MOBILE"))
    paste_frame(img, cfg["frame"], 64, 530, 760, dark_bg=False, shadow_opacity=62)
    paste_frame(
        img,
        cfg["phone"],
        716,
        725,
        220,
        dark_bg=False,
        shadow_opacity=85,
    )
    draw_meta(img, dark, cfg["meta"], 1290)
    draw_footer(img, dark, cfg["index"], cfg["page"])
    return img


PIECES: list[dict] = [
    {
        "slug": "01-home",
        "index": 1,
        "layout": "cover",
        "bg": "paper",
        "eyebrow": "HOME · DESKTOP + MOBILE",
        "title": [("Japan, without", False), ("the guesswork.", True)],
        "caption": "Nine regions, 209 mapped places and field guides written like a friend lives there. Independent travel, with the details already handled.",
        "meta": ["09 REGIONS", "209 PLACES", "69 FIELD GUIDES", "ONE SEARCH"],
        "frame": "home-desktop",
        "phone": "home-mobile",
        "page": "HOME",
    },
    {
        "slug": "02-home-mobile",
        "index": 2,
        "layout": "phone",
        "bg": "ink",
        "eyebrow": "HOME · MOBILE",
        "title": [("The country,", False), ("in your pocket.", True)],
        "caption": "The full atlas, map and field guides on a 390px screen. No app needed.",
        "spec": [("VIEWPORT", "390 × 844"), ("PAGE", "HOME / MOBILE"), ("BUILD", "2026/27")],
        "quote": "Nine regions. One search. No guesswork.",
        "frame": "home-mobile",
        "page": "HOME",
    },
    {
        "slug": "03-destinations",
        "index": 3,
        "layout": "browser",
        "bg": "paper",
        "eyebrow": "ATLAS · DESKTOP",
        "title": [("209 places,", False), ("properly edited.", True)],
        "caption": "Every destination in the Kuroki atlas, from the Okhotsk coast to the Yaeyama islands. Nine regions, one search.",
        "meta": ["09 REGIONS", "209 PLACES", "69 FIELD GUIDES", "ONE SEARCH"],
        "frame": "destinations-desktop",
        "page": "ATLAS",
    },
    {
        "slug": "04-kyoto-guide",
        "index": 4,
        "layout": "phone",
        "bg": "paper",
        "eyebrow": "FIELD GUIDE · KYOTO",
        "title": [("Kyoto,", False), ("before eight.", True)],
        "caption": "The old capital is at its best off the main streets and before eight in the morning. Gardens, small counters, and the space between famous places.",
        "spec": [("COORDINATES", "35.012 N / 135.768 E"), ("REGION", "KANSAI / JAPAN"), ("GUIDES", "69 FIELD NOTES")],
        "quote": "Off the main streets, before eight.",
        "frame": "guide-kyoto-mobile",
        "page": "KYOTO",
    },
    {
        "slug": "05-map",
        "index": 5,
        "layout": "browser",
        "bg": "ink",
        "eyebrow": "ATLAS · LIVE MAP",
        "title": [("The atlas,", False), ("mapped.", True)],
        "caption": "A live map of the atlas: filter by region or mood, search for a place, then hand the last mile to Google Maps.",
        "meta": ["09 REGIONS", "209 PLACES", "REGION + MOOD", "OPENSTREETMAP"],
        "frame": "map-desktop-light",
        "light": True,
        "page": "MAP",
    },
    {
        "slug": "06-packages",
        "index": 6,
        "layout": "browser",
        "bg": "paper",
        "eyebrow": "ROUTES · 2026/27",
        "title": [("Three ways", False), ("in.", True)],
        "caption": "Same country. Three trip lengths. Choose by time and pace, not by how many stops you can collect.",
        "meta": ["03 DIGITAL ROUTES", "ONE PAYMENT", "EUR · USD", "INSTANT ACCESS"],
        "frame": "packages-desktop-cards",
        "page": "ROUTES",
    },
    {
        "slug": "07-imersao",
        "index": 7,
        "layout": "phone",
        "bg": "ink",
        "eyebrow": "ROUTE 03 · IMMERSION",
        "title": [("Nine days.", False), ("Three cities.", False), ("One rhythm.", True)],
        "caption": "Tokyo, Kyoto, Osaka — temples before breakfast, neon after dark, and enough unplanned space for the trip to become yours.",
        "spec": [("DURATION", "9 DAYS / 24 STOPS"), ("CITIES", "TOKYO · KYOTO · OSAKA"), ("PRICE", "EUR 109 / USD 125")],
        "quote": "Temples before breakfast, neon after dark.",
        "frame": "package-imersao-mobile",
        "page": "IMMERSION",
    },
    {
        "slug": "08-seasonal",
        "index": 8,
        "layout": "tablet",
        "bg": "paper2",
        "eyebrow": "SEASONS · TABLET",
        "title": [("The year, in", False), ("four movements.", True)],
        "caption": "Japan does not have one high season; it has a calendar that moves north and uphill.",
        "frame": "seasonal-tablet",
        "page": "SEASONS",
    },
    {
        "slug": "09-admin",
        "index": 9,
        "layout": "browser",
        "bg": "ink",
        "eyebrow": "STUDIO · BACK OFFICE",
        "title": [("Good morning,", False), ("studio.", True)],
        "caption": "A working demo of the Kuroki control room, reached from the account icon: pages, seasons, reviews and journal drafts, saved in this browser.",
        "meta": ["133 PAGES", "209 MAPPED", "69 GUIDES", "LOCAL-FIRST"],
        "frame": "admin-desktop-light",
        "light": True,
        "page": "STUDIO",
    },
    {
        "slug": "10-journal",
        "index": 10,
        "layout": "phone",
        "bg": "paper",
        "eyebrow": "JOURNAL · MOBILE",
        "title": [("Field notes,", False), ("not content.", True)],
        "caption": "Twelve series about the parts of Japan that do not fit on a highlights page: rebuilding a coast, sleeping in a mountain hut, eating alone at a counter.",
        "spec": [("SERIES", "12 / UPDATED MONTHLY"), ("EDITORIAL", "WRITTEN BY THE STUDIO"), ("SPONSORS", "NONE")],
        "quote": "The coast remembers. So do the people.",
        "frame": "journal-mobile",
        "page": "JOURNAL",
    },
    {
        "slug": "11-contact",
        "index": 11,
        "layout": "browser",
        "bg": "ink",
        "eyebrow": "CONTACT · THE STUDIO",
        "title": [("Tell us about", False), ("your Japan.", True)],
        "caption": "Dates, doubts, dietary needs, a route that almost fits. A person reads every message, and the answer is usually useful.",
        "meta": ["HELLO@KUROKITOURS.COM", "HUMAN REPLY", "NO SALES SCRIPT", "REAL PEOPLE"],
        "frame": "contacto-desktop-light",
        "light": True,
        "page": "CONTACT",
    },
    {
        "slug": "12-guide-desktop",
        "index": 12,
        "layout": "browser",
        "bg": "paper",
        "eyebrow": "FIELD GUIDE · DESKTOP",
        "title": [("A guide,", False), ("in full.", True)],
        "caption": "Sixty-nine field guides with the practical detail: when to go, what it costs, and where to stay. Kyoto is one of them.",
        "meta": ["69 FIELD GUIDES", "209 PLACES", "09 REGIONS", "FREE TO READ"],
        "frame": "guide-kyoto-desktop",
        "page": "KYOTO",
    },
]


def render_piece(cfg: dict) -> Path:
    layout = cfg["layout"]
    if layout == "browser":
        img = render_browser(cfg)
    elif layout == "phone":
        img = render_phone(cfg)
    elif layout == "tablet":
        img = render_tablet(cfg)
    elif layout == "cover":
        img = render_cover(cfg)
    else:
        raise ValueError(f"unknown layout {layout}")

    final = img.convert("RGB").resize((OUT_W, OUT_H), Image.LANCZOS)
    path = OUT / f"{cfg['slug']}.png"
    final.save(path, optimize=True)
    print(f"{cfg['slug']:22s} -> {path.name} ({path.stat().st_size / 1024:.0f} KB)")
    return path


def make_pdf(paths: list[Path]) -> None:
    images = [Image.open(p).convert("RGB") for p in paths]
    pdf = ROOT / "Kuroki_Tours_Mockups.pdf"
    images[0].save(
        pdf,
        save_all=True,
        append_images=images[1:],
        resolution=300,
        quality=94,
    )
    print(f"PDF                     -> {pdf.name} ({pdf.stat().st_size / 1024 / 1024:.1f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=None, help="index prefixes, e.g. 01 05")
    parser.add_argument("--no-pdf", action="store_true")
    args = parser.parse_args()

    selected = PIECES
    if args.only:
        selected = [p for p in PIECES if any(p["slug"].startswith(prefix) for prefix in args.only)]
    paths = [render_piece(p) for p in selected]
    if not args.no_pdf and len(selected) == len(PIECES):
        make_pdf(paths)

    meta = {
        "tool": "SetGet device-mockup API (https://setget.net/tools/device-mockup)",
        "size": f"{OUT_W}x{OUT_H}",
        "render": f"{W}x{H} supersampled, LANCZOS downsample",
        "pieces": [
            {
                "slug": p["slug"],
                "index": p["index"],
                "page": p["page"],
                "device": p["layout"],
                "source": p.get("frame"),
            }
            for p in PIECES
        ],
    }
    (ROOT / "mockups.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
