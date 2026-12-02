#!/usr/bin/env python3
"""Optimize images for the personal website using Pillow.

Examples:
    python3 scripts/optimize_images.py input.png --out assets/images/projects/demo.webp
    python3 scripts/optimize_images.py input.jpg --out assets/images/papers/paper.webp --max-width 1200
"""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageOps


def optimize_image(
    src: Path,
    dst: Path,
    max_width: int = 1400,
    quality: int = 86,
) -> tuple[tuple[int, int], tuple[int, int], int, int]:
    orig_bytes = src.stat().st_size
    with Image.open(src) as img:
        img = ImageOps.exif_transpose(img)
        orig_size = img.size

        if img.width > max_width:
            ratio = max_width / float(img.width)
            new_height = max(1, int(round(img.height * ratio)))
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

        dst.parent.mkdir(parents=True, exist_ok=True)
        ext = dst.suffix.lower()
        if ext == ".webp":
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
            img.save(dst, format="WEBP", quality=quality, method=6)
        elif ext in (".jpg", ".jpeg"):
            if img.mode in ("RGBA", "LA", "P"):
                bg = Image.new("RGB", img.size, (255, 255, 255))
                if img.mode == "P":
                    img = img.convert("RGBA")
                bg.paste(img, mask=img.split()[-1] if "A" in img.getbands() else None)
                img = bg
            elif img.mode != "RGB":
                img = img.convert("RGB")
            img.save(dst, format="JPEG", quality=quality, optimize=True, progressive=True)
        else:
            img.save(dst, optimize=True)

        new_size = img.size
    new_bytes = dst.stat().st_size
    return orig_size, new_size, orig_bytes, new_bytes


def main() -> None:
    parser = argparse.ArgumentParser(description="Resize and optimize an image for the web.")
    parser.add_argument("src", type=Path, help="Source image path")
    parser.add_argument("--out", type=Path, required=True, help="Destination image path (.webp, .jpg, or .png)")
    parser.add_argument("--max-width", type=int, default=1400, help="Maximum pixel width (default: 1400)")
    parser.add_argument("--quality", type=int, default=86, help="Output quality 1-100 (default: 86)")
    args = parser.parse_args()

    orig_size, new_size, orig_bytes, new_bytes = optimize_image(
        args.src, args.out, max_width=args.max_width, quality=args.quality
    )
    saved_pct = (1.0 - new_bytes / orig_bytes) * 100 if orig_bytes else 0.0
    print(
        f"{args.src.name} ({orig_size[0]}x{orig_size[1]}, {orig_bytes/1024:.1f} KB) -> "
        f"{args.out} ({new_size[0]}x{new_size[1]}, {new_bytes/1024:.1f} KB, -{saved_pct:.1f}%)"
    )


if __name__ == "__main__":
    main()
