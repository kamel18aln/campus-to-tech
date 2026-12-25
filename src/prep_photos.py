"""Compress the slide photos to web-sized WebP files in assets/photos."""
import sys, pathlib
from PIL import Image
root = pathlib.Path(__file__).resolve().parent.parent
out = root / "assets" / "photos"; out.mkdir(parents=True, exist_ok=True)
for src, name in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert("RGB"); im.thumbnail((900, 900))
    im.save(out / f"{name}.webp", quality=80, method=6); print(name, im.size, (out / f"{name}.webp").stat().st_size // 1024, "KB")
