"""Build the HTML index and the PNG contact sheet for the mockup set."""

from __future__ import annotations

import html
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compose import PIECES  # noqa: E402

FONTS = ROOT / "assets" / "fonts"
OUT_HTML = ROOT / "index.html"
OUT_SHEET = ROOT / "contact-sheet.png"

INK = (11, 27, 43)
PAPER = (244, 240, 230)
RED = (214, 32, 42)
MUTED = (98, 106, 107)


def display(size: int, weight: int = 520, italic: bool = False) -> ImageFont.FreeTypeFont:
    path = FONTS / ("Fraunces-Italic-Variable.ttf" if italic else "Fraunces-Variable.ttf")
    font = ImageFont.truetype(str(path), size)
    font.set_variation_by_axes([144, weight, 0, 1])
    return font


def mono(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / "IBMPlexMono-Medium.ttf"), size)


def draw_top(img: Image.Image, x: int, y: int, text: str, font, fill, anchor: str = "l") -> None:
    d = ImageDraw.Draw(img)
    ascent = font.getmetrics()[0]
    if anchor == "r":
        d.text((x, y + ascent), text, font=font, fill=fill, anchor="rs")
    elif anchor == "m":
        d.text((x, y + ascent), text, font=font, fill=fill, anchor="ms")
    else:
        d.text((x, y + ascent), text, font=font, fill=fill, anchor="ls")


def draw_tracked(img: Image.Image, x: int, y: int, text: str, font, fill, tracking: float, anchor: str = "l") -> None:
    d = ImageDraw.Draw(img)
    ascent = font.getmetrics()[0]
    widths = [d.textlength(ch, font=font) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    if anchor == "r":
        x -= total
    elif anchor == "m":
        x -= total / 2
    for ch, width in zip(text, widths):
        d.text((x, y + ascent), ch, font=font, fill=fill, anchor="ls")
        x += width + tracking


def make_contact_sheet() -> None:
    W, H = 2120, 2760
    img = Image.new("RGBA", (W, H), (*PAPER, 255))
    d = ImageDraw.Draw(img)

    logo = Image.open(ROOT / "assets" / "logo-ink.png").convert("RGBA")
    logo_h = 40
    logo_w = round(logo.width * logo_h / logo.height)
    logo = logo.resize((logo_w, logo_h), Image.LANCZOS)
    img.alpha_composite(logo, (64, 56))

    draw_tracked(img, 2056, 62, "12 PIECES · 2026/27", mono(13), (11, 27, 43, 150), 2.4, anchor="r")
    d.line([(64, 126), (2056, 126)], fill=(11, 27, 43, 32), width=1)

    draw_top(img, 64, 160, "Twelve screens,", display(62, 520), (*INK, 255))
    draw_top(img, 64, 222, "one country.", display(62, 500, True), (*INK, 255))
    draw_top(
        img,
        64,
        306,
        "Kuroki Tours · desktop, tablet and mobile · 1000 × 1500",
        mono(14),
        (11, 27, 43, 150),
    )

    thumbs = sorted((ROOT / "pinterest").glob("*.png"))
    tw, th, gap = 480, 720, 24
    x0, y0 = 64, 380
    for i, path in enumerate(thumbs[:12]):
        col, row = i % 4, i // 4
        x = x0 + col * (tw + gap)
        y = y0 + row * (th + gap)
        thumb = Image.open(path).convert("RGB").resize((tw, th), Image.LANCZOS)
        img.paste(thumb, (x, y))
        d.rectangle([x, y, x + tw - 1, y + th - 1], outline=(11, 27, 43, 40), width=1)

    d.line([(64, 2650), (2056, 2650)], fill=(11, 27, 43, 32), width=1)
    draw_tracked(img, 64, 2674, "KUROKI TOURS · MOCKUP SET", mono(12), (11, 27, 43, 150), 2.0)
    draw_tracked(
        img,
        1060,
        2675,
        "i-am-just-a-little-stone.github.io/kuroki-tours",
        mono(11),
        (11, 27, 43, 120),
        1.0,
        anchor="m",
    )
    draw_tracked(img, 2056, 2674, "12 / 12", mono(12), (11, 27, 43, 150), 2.0, anchor="r")

    img.convert("RGB").save(OUT_SHEET, optimize=True)
    print(f"contact sheet -> {OUT_SHEET.name} ({OUT_SHEET.stat().st_size / 1024:.0f} KB)")


def make_html() -> None:
    layout_label = {
        "cover": "DESKTOP + MOBILE",
        "browser": "DESKTOP",
        "phone": "MOBILE",
        "tablet": "TABLET",
    }

    cards = []
    for piece in PIECES:
        title_html = "<br>".join(
            f"<em>{html.escape(text)}</em>" if italic else html.escape(text)
            for text, italic in piece["title"]
        )
        cards.append(
            f"""
        <article class="card">
          <a class="card__image" href="pinterest/{piece['slug']}.png">
            <img src="pinterest/{piece['slug']}.png" alt="{html.escape(' '.join(t for t, _ in piece['title']))}" loading="lazy">
          </a>
          <div class="card__meta">
            <span>{piece['index']:02d} / {html.escape(piece['page'])}</span>
            <span>{layout_label.get(piece['layout'], piece['layout'].upper())}</span>
          </div>
          <h3>{title_html}</h3>
          <p>{html.escape(piece['caption'])}</p>
          <a class="card__link" href="pinterest/{piece['slug']}.png">VIEW 1000 × 1500 ↗</a>
        </article>"""
        )

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kuroki Tours — Mockup set 2026/27</title>
<meta name="description" content="Twelve device mockups of the Kuroki Tours website, captured from the live site and composed for client decks and Pinterest.">
<style>
  @font-face {{
    font-family: "Fraunces";
    src: url("assets/fonts/Fraunces-Variable.ttf") format("truetype");
    font-weight: 100 900;
    font-style: normal;
  }}
  @font-face {{
    font-family: "Fraunces";
    src: url("assets/fonts/Fraunces-Italic-Variable.ttf") format("truetype");
    font-weight: 100 900;
    font-style: italic;
  }}
  @font-face {{
    font-family: "Jakarta";
    src: url("assets/fonts/PlusJakartaSans-Variable.ttf") format("truetype");
    font-weight: 200 800;
  }}
  @font-face {{
    font-family: "Plex Mono";
    src: url("assets/fonts/IBMPlexMono-Medium.ttf") format("truetype");
    font-weight: 500;
  }}
  :root {{
    --ink: #0b1b2b;
    --ink-2: #142b40;
    --paper: #f4f0e6;
    --paper-2: #ece6d8;
    --red: #d6202a;
    --muted: #626a6b;
    --line: rgba(11, 27, 43, 0.15);
    --line-light: rgba(244, 240, 230, 0.2);
    --display: "Fraunces", Georgia, serif;
    --body: "Jakarta", "Helvetica Neue", Arial, sans-serif;
    --mono: "Plex Mono", "Courier New", monospace;
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font-family: var(--body);
    -webkit-font-smoothing: antialiased;
  }}
  a {{ color: inherit; }}
  .mono {{
    font-family: var(--mono);
    font-size: 10px;
    letter-spacing: 0.16em;
    text-transform: uppercase;
  }}
  .hero {{
    position: relative;
    overflow: hidden;
    background: var(--ink);
    color: var(--paper);
    padding: 52px 64px 72px;
  }}
  .hero::after {{
    content: "";
    position: absolute;
    width: 720px;
    height: 720px;
    border: 1px solid rgba(244, 240, 230, 0.1);
    border-radius: 50%;
    top: -310px;
    right: -140px;
    pointer-events: none;
  }}
  .hero__top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    position: relative;
    z-index: 1;
  }}
  .hero__logo {{ height: 34px; width: auto; }}
  .hero__top .mono {{ color: rgba(244, 240, 230, 0.55); }}
  .hero__grid {{
    display: grid;
    grid-template-columns: minmax(0, 1.25fr) minmax(300px, 0.75fr);
    gap: 64px;
    align-items: end;
    margin-top: 88px;
    position: relative;
    z-index: 1;
  }}
  .eyebrow {{
    display: flex;
    align-items: center;
    gap: 14px;
    margin: 0 0 22px;
    color: rgba(244, 240, 230, 0.72);
  }}
  .eyebrow::before {{
    content: "";
    width: 30px;
    height: 2px;
    background: var(--red);
    display: block;
  }}
  h1 {{
    font-family: var(--display);
    font-weight: 520;
    font-size: clamp(58px, 7.2vw, 104px);
    line-height: 0.94;
    letter-spacing: -0.025em;
    margin: 0;
  }}
  h1 em {{ font-weight: 480; }}
  .hero__copy p {{
    color: rgba(244, 240, 230, 0.7);
    font-size: 16px;
    line-height: 1.65;
    max-width: 440px;
    margin: 0;
  }}
  .stats {{
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
    margin-top: 28px;
    padding-top: 18px;
    border-top: 1px solid var(--line-light);
    color: rgba(244, 240, 230, 0.55);
  }}
  .actions {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px; }}
  .button {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 13px 20px;
    border: 1px solid rgba(244, 240, 230, 0.4);
    border-radius: 999px;
    color: var(--paper);
    text-decoration: none;
    font-family: var(--mono);
    font-size: 10px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    transition: transform 0.3s ease, background 0.3s ease, color 0.3s ease, border-color 0.3s ease;
  }}
  .button:hover {{
    transform: translateY(-2px);
    background: var(--paper);
    color: var(--ink);
    border-color: var(--paper);
  }}
  .button--red {{
    background: var(--red);
    border-color: var(--red);
    color: #fffdf8;
  }}
  .button--red:hover {{
    background: #e63840;
    border-color: #e63840;
    color: #fffdf8;
  }}
  main {{
    max-width: 1480px;
    margin: 0 auto;
    padding: 56px 64px 88px;
  }}
  .intro {{
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 32px;
    padding-bottom: 24px;
    margin-bottom: 34px;
    border-bottom: 1px solid var(--line);
  }}
  .intro h2 {{
    font-family: var(--display);
    font-weight: 520;
    font-size: 38px;
    line-height: 1;
    letter-spacing: -0.02em;
    margin: 0;
  }}
  .intro p {{
    max-width: 520px;
    margin: 0;
    color: var(--muted);
    font-size: 14px;
    line-height: 1.6;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 44px 32px;
  }}
  .card {{ display: flex; flex-direction: column; min-width: 0; }}
  .card__image {{
    display: block;
    border: 1px solid var(--line);
    background: var(--paper-2);
    overflow: hidden;
    box-shadow: 0 24px 60px rgba(11, 27, 43, 0.08);
    transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.45s ease;
  }}
  .card__image img {{
    display: block;
    width: 100%;
    height: auto;
    transition: transform 0.7s cubic-bezier(0.22, 1, 0.36, 1);
  }}
  .card:hover .card__image {{
    transform: translateY(-5px);
    box-shadow: 0 34px 80px rgba(11, 27, 43, 0.14);
  }}
  .card:hover .card__image img {{ transform: scale(1.015); }}
  .card__meta {{
    display: flex;
    justify-content: space-between;
    gap: 12px;
    margin-top: 14px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--line);
    color: var(--muted);
    font-family: var(--mono);
    font-size: 9px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
  }}
  .card h3 {{
    font-family: var(--display);
    font-weight: 520;
    font-size: 27px;
    line-height: 1.04;
    letter-spacing: -0.015em;
    margin: 14px 0 8px;
  }}
  .card h3 em {{ font-weight: 480; }}
  .card p {{
    margin: 0;
    color: var(--muted);
    font-size: 13.5px;
    line-height: 1.6;
  }}
  .card__link {{
    align-self: flex-start;
    margin-top: 14px;
    padding-bottom: 2px;
    border-bottom: 1px solid var(--line);
    font-family: var(--mono);
    font-size: 9px;
    letter-spacing: 0.14em;
    text-decoration: none;
    text-transform: uppercase;
    transition: border-color 0.2s ease, color 0.2s ease;
  }}
  .card__link:hover {{ color: var(--red); border-color: var(--red); }}
  footer {{
    background: var(--ink);
    color: var(--paper);
    padding: 44px 64px;
  }}
  .footer__inner {{
    max-width: 1480px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 28px;
    flex-wrap: wrap;
  }}
  .footer__logo {{ height: 30px; width: auto; }}
  footer .mono {{ color: rgba(244, 240, 230, 0.5); }}
  footer a {{ text-decoration: none; border-bottom: 1px solid rgba(244, 240, 230, 0.25); }}
  footer a:hover {{ color: #fffdf8; border-color: rgba(244, 240, 230, 0.7); }}
  @media (max-width: 1100px) {{
    .hero__grid {{ grid-template-columns: 1fr; gap: 40px; }}
    .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  }}
  @media (max-width: 720px) {{
    .hero {{ padding: 32px 24px 48px; }}
    .hero__grid {{ margin-top: 56px; }}
    .hero__top .mono {{ display: none; }}
    main {{ padding: 40px 24px 64px; }}
    .intro {{ display: block; }}
    .intro h2 {{ font-size: 32px; margin-bottom: 12px; }}
    .grid {{ grid-template-columns: 1fr; gap: 36px; }}
    footer {{ padding: 36px 24px; }}
    .footer__inner {{ align-items: flex-start; flex-direction: column; }}
  }}
</style>
</head>
<body>
  <header class="hero">
    <div class="hero__top">
      <img class="hero__logo" src="assets/logo-paper.png" alt="Kuroki Tours">
      <span class="mono">Mockup set · 2026/27</span>
    </div>
    <div class="hero__grid">
      <div>
        <p class="eyebrow mono">Client + Pinterest delivery</p>
        <h1>Twelve screens,<br><em>one country.</em></h1>
      </div>
      <div class="hero__copy">
        <p>Device mockups of the Kuroki Tours site, captured from the live GitHub Pages build and composed in the studio's editorial system. Built for client decks, social posts and Pinterest.</p>
        <div class="stats mono">
          <span>12 pieces</span><span>03 devices</span><span>10 pages</span><span>1000 × 1500</span>
        </div>
        <div class="actions">
          <a class="button button--red" href="Kuroki_Tours_Mockups.pdf">Download the PDF ↗</a>
          <a class="button" href="https://i-am-just-a-little-stone.github.io/kuroki-tours/">Open the live site ↗</a>
        </div>
      </div>
    </div>
  </header>

  <main>
    <div class="intro">
      <h2>The set, in order.</h2>
      <p>Screenshots of the public site; the admin piece is a local browser demo. Frames by SetGet, composition and type by the studio. Every piece is 1000 × 1500 px.</p>
    </div>
    <section class="grid" aria-label="Mockup pieces">
{''.join(cards)}
    </section>
  </main>

  <footer>
    <div class="footer__inner">
      <img class="footer__logo" src="assets/logo-paper.png" alt="Kuroki Tours">
      <span class="mono">12 mockups · 1000 × 1500 · 2026/27</span>
      <span class="mono"><a href="contact-sheet.png">Contact sheet ↗</a> &nbsp;·&nbsp; <a href="https://i-am-just-a-little-stone.github.io/kuroki-tours/">Live site ↗</a></span>
    </div>
  </footer>
</body>
</html>
"""
    OUT_HTML.write_text(html_doc, encoding="utf-8")
    print(f"index -> {OUT_HTML.name} ({OUT_HTML.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    make_html()
    make_contact_sheet()
