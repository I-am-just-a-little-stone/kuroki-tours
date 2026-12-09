"""Build the nine-page review PDF from the exported Behance boards."""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
OUT = ROOT / "Kuroki_Tours_Behance.pdf"

files = sorted(EXPORTS.glob("*.jpg"))
if len(files) != 9:
    raise SystemExit(f"expected 9 JPGs, found {len(files)}")

pages = [Image.open(path).convert("RGB") for path in files]
pages[0].save(
    OUT,
    save_all=True,
    append_images=pages[1:],
    resolution=144.0,
)
print(f"{OUT.name}: {len(pages)} pages, {OUT.stat().st_size / 1024 / 1024:.2f} MB")
