from pathlib import Path
from PIL import Image, ImageOps

SRC_DIR = Path(__file__).parent / "uploads"
OUT_DIR = Path(__file__).parent / "uploads"
MAX_SIZE = (512, 512)
ALLOWED_FORMATS = {"JPEG", "MPO", "PNG", "WEBP"}

OUT_DIR.mkdir(exist_ok=True)

for path in SRC_DIR.rglob("*"):
    if not path.is_file():
        continue

    try:
        with Image.open(path) as img:
            if img.format not in ALLOWED_FORMATS:
                print(f"Skipped {path.name}: unsupported format {img.format}")
                continue

            fmt, original_size = img.format, img.size

            img.seek(0)                          
            img = img.convert("RGB")             
            img = ImageOps.exif_transpose(img)   
            img.thumbnail(MAX_SIZE, Image.LANCZOS)

            out_path = OUT_DIR / f"{path.stem}.jpg"
            img.save(out_path, "JPEG", quality=90)

        with Image.open(out_path) as check:
            print(f"{path.name} [{fmt}] {original_size} -> {check.size}")

    except Exception as e:
        print(f"Skipped {path.name}: {e}")