"""Build a 3-column sequence sheet from the exported Behance boards."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
OUT = ROOT / "contact-sheet.jpg"

FILES = sorted(EXPORTS.glob("*.jpg"))
if len(FILES) != 9:
    raise SystemExit(f"expected 9 JPGs, found {len(FILES)}")

LABELS = [
    "01 / COVER",
    "02 / BRIEF",
    "03 / IDENTITY",
    "04 / HOME PAGE",
    "05 / ATLAS",
    "06 / ROUTES",
    "07 / MOBILE",
    "08 / SYSTEM",
    "09 / CLOSING",
]
COLUMNS = [[0, 3, 6], [1, 4, 7], [2, 5, 8]]

WIDTH = 1400
MARGIN = 50
COLUMN = 400
GUTTER = 50
LABEL_H = 44
THUMB_GAP = 30
HEADER = 168
FOOTER = 74

font_root = ROOT / "assets" / "fonts"
title_font = ImageFont.truetype(str(font_root / "Fraunces-Variable.ttf"), 44)
label_font = ImageFont.truetype(str(font_root / "IBMPlexMono-Medium.ttf"), 11)
small_font = ImageFont.truetype(str(font_root / "IBMPlexMono-Medium.ttf"), 9)

thumbs = {}
orig_sizes = {}
for index, path in enumerate(FILES):
    image = Image.open(path).convert("RGB")
    orig_sizes[index] = image.size
    height = round(COLUMN * image.height / image.width)
    thumbs[index] = image.resize((COLUMN, height), Image.LANCZOS)

column_heights = [
    sum(thumbs[index].height + LABEL_H + THUMB_GAP for index in column)
    for column in COLUMNS
]
height = HEADER + max(column_heights) + FOOTER

canvas = Image.new("RGB", (WIDTH, height), "#171717")
draw = ImageDraw.Draw(canvas)

draw.text((MARGIN, 46), "KUROKI TOURS", font=title_font, fill="#f4f0e6")
draw.text(
    (MARGIN, 104),
    "BEHANCE SEQUENCE / 09 BOARDS / 2800 PX / UPLOAD 01-09",
    font=label_font,
    fill="#8b918e",
)
draw.text((WIDTH - MARGIN, 56), "2026/27", font=label_font, fill="#8b918e", anchor="ra")

for column_index, column in enumerate(COLUMNS):
    x = MARGIN + column_index * (COLUMN + GUTTER)
    y = HEADER
    for index in column:
        image = thumbs[index]
        draw.line([(x, y), (x + COLUMN, y)], fill="#343a3a", width=1)
        y += 10
        canvas.paste(image, (x, y))
        y += image.height + 12
        draw.text((x, y), LABELS[index], font=label_font, fill="#d9d5ca")
        width, height_px = orig_sizes[index]
        draw.text(
            (x + COLUMN, y),
            f"{width} x {height_px}",
            font=small_font,
            fill="#6f7673",
            anchor="ra",
        )
        y += LABEL_H + THUMB_GAP

draw.line(
    [(MARGIN, height - FOOTER + 18), (WIDTH - MARGIN, height - FOOTER + 18)],
    fill="#343a3a",
    width=1,
)
draw.text(
    (MARGIN, height - FOOTER + 32),
    "INK #0B1B2B  /  PAPER #F4F0E6  /  VERMILION #D6202A",
    font=small_font,
    fill="#8b918e",
)
draw.text(
    (WIDTH - MARGIN, height - FOOTER + 32),
    "KUROKI TOURS - CASE STUDY",
    font=small_font,
    fill="#8b918e",
    anchor="ra",
)

canvas.save(OUT, quality=93, optimize=True)
print(f"{OUT.name}: {canvas.width} x {canvas.height}, {OUT.stat().st_size / 1024 / 1024:.2f} MB")
