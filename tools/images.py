#!/usr/bin/env python3
"""
Generate the responsive image variants the pages reference through srcset.

    python3 tools/images.py

Run this after adding or replacing any photo in img/. It is safe to re-run —
existing variants are simply rewritten.

Menu photos get 200px and 390px versions; the hero, being full-bleed, gets
640/900/1170. Each is written as both WebP and JPEG so the pages can offer
WebP with a JPEG fallback.

Requires Pillow:  pip install Pillow
"""

import glob
import os
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required:  pip install Pillow")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

THUMB_WIDTHS = [200, 390]
HERO_WIDTHS = [640, 900, 1170]

JPEG_QUALITY = 84
WEBP_QUALITY = 80

BADGE_MAX = 200  # the badge never displays larger than ~96px, even at 2x


def is_variant(path):
    stem = os.path.splitext(os.path.basename(path))[0]
    tail = stem.rsplit("-", 1)[-1]
    return tail.isdigit()


def write_variants(path, widths):
    base, _ = os.path.splitext(path)
    src = Image.open(path).convert("RGB")
    written = 0

    for w in widths:
        if w > src.width:
            continue
        h = round(src.height * w / src.width)
        resized = src.resize((w, h), Image.LANCZOS)
        resized.save(f"{base}-{w}.jpg", "JPEG", quality=JPEG_QUALITY,
                     optimize=True, progressive=True)
        resized.save(f"{base}-{w}.webp", "WEBP", quality=WEBP_QUALITY, method=6)
        written += 2

    return written


def main():
    os.chdir(ROOT)
    total = 0

    menu_photos = [p for p in sorted(glob.glob("img/menu/*.jpg")) if not is_variant(p)]
    for path in menu_photos:
        total += write_variants(path, THUMB_WIDTHS)
    print(f"{len(menu_photos)} menu photos -> {THUMB_WIDTHS} px")

    if os.path.exists("img/hero.jpg"):
        total += write_variants("img/hero.jpg", HERO_WIDTHS)
        print(f"hero -> {HERO_WIDTHS} px")

    badge = "img/logo-badge.png"
    if os.path.exists(badge):
        b = Image.open(badge)
        if b.width > BADGE_MAX:
            b.resize((BADGE_MAX, BADGE_MAX), Image.LANCZOS).save(badge, optimize=True)
            print(f"badge downsized to {BADGE_MAX}px")

    print(f"\n{total} variant files written (WebP + JPEG)")
    print("run  python3 tools/build.py  if you added or renamed any photo")


if __name__ == "__main__":
    sys.exit(main())
