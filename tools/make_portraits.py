"""Turn the uploaded photos in static/img/staff/ into matching passport-style portraits.

Uploads are named "<Full Name>-<role>" or "<Full Name>_<role>" (e.g. "Aashik joshi-center_back.jpeg").
Each one is cropped to a 3:4 head-and-shoulders frame, lightly touched up and
saved as static/img/portraits/<full-name>.jpg. Originals are never modified.

Run after adding photos:  python tools/make_portraits.py
"""
import re
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
UPLOADS = ROOT / "static" / "img" / "staff"
OUT = ROOT / "static" / "img" / "portraits"
SIZE = (600, 800)

# Hand-picked head-and-shoulders boxes (left, top, right, bottom) in original pixels.
# Photos not listed here get the top 85% of the image, centred, which suits
# passport-style uploads. A box may reach past the image edge; the gap is
# filled with the photo's background colour.
CROPS = {
    "shivesh-pandey": (0, 111, 1073, 1541),
    "aashik-joshi": (425, 483, 725, 883),
    "aayush-tamang": (712, 235, 1042, 675),
}


def person_slug(stem: str) -> str:
    """'Sudip sk_second striker' -> 'sudip-sk' (the name is everything before the first - or _)."""
    return "-".join(re.split(r"[-_]", stem, maxsplit=1)[0].lower().split())


def default_box(w: int, h: int) -> tuple[int, int, int, int]:
    ch = round(h * 0.85)
    cw = ch * 3 // 4
    left = (w - cw) // 2
    return left, 0, left + cw, ch


def trim_black_bars(img: Image.Image) -> Image.Image:
    """Remove solid black bars around a photo (e.g. from a phone screenshot)."""
    mask = img.convert("L").point(lambda v: 255 if v > 24 else 0)
    bbox = mask.getbbox()
    return img.crop(bbox) if bbox else img


def portrait(src: Path, box) -> Image.Image:
    img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    if box is None:
        img = trim_black_bars(img)
    left, top, right, bottom = box or default_box(*img.size)
    canvas = Image.new("RGB", (right - left, bottom - top), img.getpixel((0, 0)))
    canvas.paste(img, (-left, -top))
    img = canvas.resize(SIZE, Image.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=0.5)
    img = ImageEnhance.Color(img).enhance(1.08)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for src in sorted(UPLOADS.iterdir()):
        if src.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        name = person_slug(src.stem)
        portrait(src, CROPS.get(name)).save(OUT / f"{name}.jpg", quality=90, optimize=True)
        print(f"{src.name} -> portraits/{name}.jpg")


if __name__ == "__main__":
    main()
