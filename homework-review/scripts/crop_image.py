#!/usr/bin/env python3
"""crop_image.py — full-resolution region crop for Pass 3 visual inspection.

Replaces inline python heredocs so harnesses can match a simple script prefix.
Supports JPG, PNG, and (when pillow-heif is installed) HEIC/HEIF. Applies EXIF
orientation before cropping with normalized [0.0, 1.0] box coordinates.

Usage:
    python3 scripts/crop_image.py INPUT OUTPUT --top 0.20 --bottom 0.40
    python3 scripts/crop_image.py INPUT OUTPUT --top 0.15 --bottom 0.55 --left 0.10 --right 0.90
"""
import argparse
import os
import sys


def main():
    ap = argparse.ArgumentParser(description="Crop a normalized region from an original photo.")
    ap.add_argument("src", help="Source image path (original resolution)")
    ap.add_argument("dst", help="Destination JPG path")
    ap.add_argument("--top", type=float, default=0.0, help="Normalized top [0.0..1.0)")
    ap.add_argument("--bottom", type=float, default=1.0, help="Normalized bottom (0.0..1.0]")
    ap.add_argument("--left", type=float, default=0.0, help="Normalized left [0.0..1.0)")
    ap.add_argument("--right", type=float, default=1.0, help="Normalized right (0.0..1.0]")
    ap.add_argument("--max-edge", type=int, default=1700, help="Max output edge px (default 1700)")
    ap.add_argument("--quality", type=int, default=92, help="JPEG quality (default 92)")
    args = ap.parse_args()

    if not os.path.isfile(args.src):
        print(f"FAIL: source image not found: {args.src}", file=sys.stderr)
        return 1
    if not (0.0 <= args.left < args.right <= 1.0 and 0.0 <= args.top < args.bottom <= 1.0):
        print("FAIL: crop bounds must satisfy 0 <= left < right <= 1 and 0 <= top < bottom <= 1",
              file=sys.stderr)
        return 1

    from PIL import Image, ImageOps
    if args.src.lower().endswith((".heic", ".heif", ".hif")):
        try:
            from pillow_heif import register_heif_opener
            register_heif_opener()
        except ImportError:
            print("FAIL: HEIC crop needs pillow-heif (pip install pillow-heif)", file=sys.stderr)
            return 1

    os.makedirs(os.path.dirname(os.path.abspath(args.dst)), exist_ok=True)
    with Image.open(args.src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        box = (
            int(args.left * w),
            int(args.top * h),
            int(args.right * w),
            int(args.bottom * h),
        )
        crop = im.crop(box)
        crop.thumbnail((args.max_edge, args.max_edge))
        crop.save(args.dst, "JPEG", quality=args.quality)
        cw, ch = crop.size
    print(f"ok: {args.src} {box} -> {args.dst} ({cw}x{ch}, {os.path.getsize(args.dst)//1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
