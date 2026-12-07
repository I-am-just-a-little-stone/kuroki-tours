"""Build the Kuroki Tours vector identity from paths.

The mark is an original reconstruction of the supplied Kuroki logo:
a rising sun, a location pin, a torii gate and a single brush sweep.
The wordmark is converted to outlines from Montserrat ExtraBold so it
behaves as a real vector logo (no font dependency).
"""
from __future__ import annotations

from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "site" / "assets" / "brand"
FIGMA = ROOT / "figma" / "brand"
BRAND.mkdir(parents=True, exist_ok=True)
FIGMA.mkdir(parents=True, exist_ok=True)

INK = "#0B1B2B"
RED = "#D6202A"
PAPER = "#F5F1E8"
WHITE = "#FFFFFF"

FONT_PATH = ROOT / "tools" / "fonts" / "Montserrat-Variable.ttf"


def load_font(weight: int = 800) -> TTFont:
    font = TTFont(FONT_PATH)
    return instantiateVariableFont(font, {"wght": weight})


def text_path(text: str, font: TTFont, size: float, tracking: float) -> tuple[str, float]:
    """Return an SVG path in font units plus its advance width."""
    cmap = font.getBestCmap()
    glyph_set = font.getGlyphSet()
    metrics = font["hmtx"].metrics
    pieces: list[str] = []
    x = 0.0
    for char in text:
        if char == " ":
            x += metrics[cmap["space"]][0] + tracking
            continue
        glyph_name = cmap[ord(char)]
        pen = SVGPathPen(glyph_set)
        glyph_set[glyph_name].draw(pen)
        commands = pen.getCommands()
        pieces.append(
            f'<path transform="translate({x:.2f} 0)" d="{commands}"/>'
        )
        x += metrics[glyph_name][0] + tracking
    return "".join(pieces), x


HEAD_FONT = load_font(800)
UNIT = HEAD_FONT["head"].unitsPerEm
CAP_HEIGHT = getattr(HEAD_FONT["OS/2"], "sCapHeight", 700)

MAIN_SIZE = 118.0
MAIN_TRACK = 10.0
MAIN_PATH, MAIN_WIDTH = text_path("KUROKI", HEAD_FONT, MAIN_SIZE, MAIN_TRACK)
SUB_SIZE = 22.0


def spaced_text(text: str, font: TTFont, size: float, target_width: float) -> tuple[str, float]:
    """Letter-space a short word so it spans a target width in px."""
    cmap = font.getBestCmap()
    metrics = font["hmtx"].metrics
    natural_units = sum(metrics[cmap[ord(ch)]][0] for ch in text if ch != " ")
    natural_px = natural_units * size / font["head"].unitsPerEm
    gaps = max(len(text) - 1, 1)
    tracking_units = ((target_width - natural_px) / gaps) / (size / font["head"].unitsPerEm)
    path, _ = text_path(text, font, size, tracking_units)
    return path, target_width


SUB_TARGET = MAIN_WIDTH * (MAIN_SIZE / UNIT)
SUB_PATH, SUB_WIDTH = spaced_text("TOURS", HEAD_FONT, SUB_SIZE, SUB_TARGET)

# baseline placement inside the lockup
MAIN_SCALE = MAIN_SIZE / UNIT
SUB_SCALE = SUB_SIZE / UNIT
MAIN_BASE = 178.0
SUB_BASE = 242.0
SYMBOL_SIZE = 230.0
LOGO_W = int(44 + SYMBOL_SIZE + 48 + max(MAIN_WIDTH * MAIN_SCALE, SUB_WIDTH) + 44)
LOGO_H = 290


def symbol(color_ink: str = INK, color_red: str = RED, color_pin: str = WHITE) -> str:
    return f"""<g id="kuroki-symbol">
  <path id="sun" fill="{color_red}" d="M58 96 A70 70 0 0 1 198 96 Z"/>
  <path id="kasagi" fill="{color_ink}" d="M30 82 C66 94 98 100 128 100 C158 100 190 94 226 82 L222 98 C190 110 158 116 128 116 C98 116 66 110 34 98 Z"/>
  <rect id="nuki" fill="{color_ink}" x="66" y="132" width="124" height="12" rx="2"/>
  <rect id="strut" fill="{color_ink}" x="122" y="112" width="12" height="22" rx="2"/>
  <rect id="pillar-left" fill="{color_ink}" x="82" y="112" width="16" height="94" rx="3"/>
  <rect id="pillar-right" fill="{color_ink}" x="158" y="112" width="16" height="94" rx="3"/>
  <path id="brush" fill="{color_ink}" d="M24 224 C64 234 118 230 160 214 C186 204 206 192 222 180 C213 197 196 211 176 219 C134 237 74 243 24 236 Z"/>
  <path id="brush-hair" fill="{color_ink}" d="M46 244 C84 244 120 238 152 227 C126 241 92 247 52 246 Z"/>
  <path id="pin" fill="{color_pin}" d="M128 36 C106 36 88 54 88 76 C88 98 108 116 128 132 C148 116 168 98 168 76 C168 54 150 36 128 36 Z"/>
  <path id="pin-tip" fill="{color_red}" d="M128 130 C122 121 114 113 108 106 C117 109 123 113 128 119 C133 113 139 109 148 106 C142 113 134 121 128 130 Z"/>
  <circle id="pin-dot" fill="{color_red}" cx="128" cy="74" r="15"/>
</g>"""


def horizontal(ink: str = INK, red: str = RED, pin: str = WHITE) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LOGO_W} {LOGO_H}" role="img" aria-label="Kuroki Tours">
  <g id="kuroki-horizontal">
    <g id="symbol-lockup" transform="translate(30 30) scale({SYMBOL_SIZE / 256:.4f})">
      {symbol(ink, red, pin)}
    </g>
    <g id="wordmark" fill="{ink}" transform="translate({30 + SYMBOL_SIZE + 44} {MAIN_BASE}) scale({MAIN_SCALE:.6f} {-MAIN_SCALE:.6f})">
      {MAIN_PATH}
    </g>
    <g id="sub-wordmark" fill="{ink}" transform="translate({30 + SYMBOL_SIZE + 46} {SUB_BASE}) scale({SUB_SCALE:.6f} {-SUB_SCALE:.6f})">
      {SUB_PATH}
    </g>
  </g>
</svg>"""


def stacked(ink: str = INK, red: str = RED, pin: str = WHITE) -> str:
    width = 900
    main_size = 146.0
    scale = main_size / UNIT
    main_width = MAIN_WIDTH * scale
    sub_size = 27.0
    sub_scale = sub_size / UNIT
    sub_path, _ = spaced_text("TOURS", HEAD_FONT, sub_size, main_width)
    sub_width = main_width
    main_x = (width - main_width) / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 640" role="img" aria-label="Kuroki Tours">
  <g id="kuroki-stacked">
    <g transform="translate(322 36)">{symbol(ink, red, pin)}</g>
    <g fill="{ink}" transform="translate({main_x:.2f} 484) scale({scale:.6f} {-scale:.6f})">
      {MAIN_PATH}
    </g>
    <g fill="{ink}" transform="translate({(width - sub_width) / 2:.2f} 560) scale({sub_scale:.6f} {-sub_scale:.6f})">
      {sub_path}
    </g>
  </g>
</svg>"""


def symbol_only(ink: str = INK, red: str = RED, pin: str = WHITE) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" role="img" aria-label="Kuroki Tours symbol">
  {symbol(ink, red, pin)}
</svg>"""


def app_icon() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="Kuroki Tours app icon">
  <rect id="background" width="512" height="512" rx="112" fill="{INK}"/>
  <g transform="translate(56 54) scale(1.56)">
    {symbol(WHITE, RED, WHITE)}
  </g>
</svg>"""


def favicon() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="Kuroki Tours">
  <rect width="64" height="64" rx="15" fill="{INK}"/>
  <g transform="translate(7 7) scale(0.195)">
    {symbol(WHITE, RED, WHITE)}
  </g>
</svg>"""


def write(name: str, content: str) -> None:
    for directory in (BRAND, FIGMA):
        (directory / name).write_text(content, encoding="utf-8")
    print("wrote", name)


if __name__ == "__main__":
    print("main wordmark width", round(MAIN_WIDTH * MAIN_SCALE), "sub", round(SUB_WIDTH))
    write("kuroki-logo-horizontal.svg", horizontal())
    write("kuroki-logo-horizontal-reversed.svg", horizontal(PAPER, RED, PAPER))
    write("kuroki-logo-mono.svg", horizontal(INK, INK, WHITE))
    write("kuroki-logo-stacked.svg", stacked())
    write("kuroki-symbol.svg", symbol_only())
    write("kuroki-symbol-reversed.svg", symbol_only(PAPER, RED, PAPER))
    write("kuroki-symbol-mono.svg", symbol_only(INK, INK, WHITE))
    write("kuroki-app-icon.svg", app_icon())
    write("kuroki-favicon.svg", favicon())
