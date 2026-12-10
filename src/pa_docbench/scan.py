"""Simulated scans: render a born-digital PDF to grey images with slight tilt, noise and blur, and keep no text layer."""
import random
from pathlib import Path

from PIL import Image, ImageFilter

DPI = 150
MAX_TILT_DEGREES = 0.8
NOISE_STRENGTH = 0.08
BLUR_RADIUS = 0.6
JPEG_QUALITY = 60


def _degrade(page: Image.Image, rng: random.Random) -> Image.Image:
    grey = page.convert("L").rotate(rng.uniform(-MAX_TILT_DEGREES, MAX_TILT_DEGREES), fillcolor=255)
    noise = Image.frombytes("L", grey.size, rng.randbytes(grey.width * grey.height))
    return Image.blend(grey, noise, NOISE_STRENGTH).filter(ImageFilter.GaussianBlur(BLUR_RADIUS))


def simulate_scan(source: Path, dest: Path, seed: str) -> Path:
    import pypdfium2 as pdfium

    rng = random.Random(seed)  # same seed, same scan
    doc = pdfium.PdfDocument(source)
    try:
        pages = [_degrade(page.render(scale=DPI / 72).to_pil(), rng) for page in doc]
    finally:
        doc.close()
    dest.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(dest, "PDF", save_all=True, append_images=pages[1:], resolution=DPI, quality=JPEG_QUALITY)
    return dest


def ensure_scan(doc: dict, pdf_dir: Path) -> Path:
    """Return the scan of doc['derived_from'], building it once from the already fetched source PDF."""
    # shortcut: no sha256 for scans, since the bytes depend on the Pillow/pdfium versions; the source PDF is hash-checked.
    path = Path(pdf_dir) / f"{doc['id']}.pdf"
    if path.exists():
        return path
    source = Path(pdf_dir) / f"{doc['derived_from']}.pdf"
    if not source.exists():
        raise FileNotFoundError(f"{source} is missing: list {doc['derived_from']} before {doc['id']} in manifest.yaml")
    return simulate_scan(source, path, seed=doc["id"])
