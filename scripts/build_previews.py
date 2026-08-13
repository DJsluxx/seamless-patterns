#!/usr/bin/env python3
"""
build_previews.py — regenerates every image asset shipped on
https://djsluxx.github.io/seamless-patterns/ from the local pattern-factory
source tree. This is the real build script for the site; it is not a
placeholder.

Source of truth (not shipped in this repo — see .gitignore / R7-B):
  D:\\AI\\pattern-factory\\pack01-ditsy-florals\\tiles\\*.jpg   (49 x 4000x4000 JPG masters)
  D:\\AI\\pattern-factory\\sampler\\*.jpg                       (the 5 free tiles, byte-identical)

Rules encoded here (do not weaken without checking cycles/013-warden.md):
  - NEVER read a .png master. JPG masters only (R2.2 — a stray PNG filename on
    the site contradicts the standing "JPG only, never say PNG" claim).
  - NEVER crop. Uniform resize only — cropping an arbitrary window out of a
    seamless tile does not preserve the edge-to-edge seam match.
  - Gallery previews: <= 600px long edge, JPEG quality <= 82 (WARDEN R2.1).
    This script targets 400px / q80 specifically, per the cycle-013 brief,
    to keep total page weight low.
  - The 5 free tiles are copied byte-for-byte (no resize, no recompression)
    into assets/free/ — what ships must match what the "4000x4000 JPG" claim
    on the page describes.
  - Output never includes the 4000px master for any of the 44 non-free tiles.

Usage:
    python scripts/build_previews.py [--source-tiles PATH] [--source-sampler PATH]

Requires: Pillow (pip install pillow)
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required: pip install pillow")

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS = REPO_ROOT / "assets"

# The only 5 tiles that are free, downloadable at full size. Everything else
# in the pack is preview-only. Do not add to this list without a fresh
# WARDEN ruling — see R1.1 "zero new generation, zero new tiles."
FREE_TILE_NUMBERS = ["01", "10", "20", "30", "45"]

# All 49 shipped pack tiles (28 was quarantined for a seam FAIL and was never
# part of the 49 — see SCREENING.txt). Do not hand-maintain this list anywhere
# else; this is the single source of truth for "which 49".
ALL_TILE_NUMBERS = [f"{n:02d}" for n in range(1, 51) if n != 28]
assert len(ALL_TILE_NUMBERS) == 49, "pack must be exactly 49 tiles"

PREVIEW_SIZE = 400
PREVIEW_QUALITY = 80
HERO_TILE_SIZE = 500


def resize_save(src: Path, dst: Path, size: int, quality: int) -> None:
    """Uniform (never cropped) resize + JPEG re-encode."""
    with Image.open(src) as im:
        im = im.convert("RGB")
        im = im.resize((size, size), Image.LANCZOS)
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)


def build_gallery_previews(tiles_dir: Path) -> None:
    for num in ALL_TILE_NUMBERS:
        src = tiles_dir / f"ditsy_floral_{num}.jpg"
        if not src.exists():
            raise FileNotFoundError(f"missing expected source tile: {src}")
        dst = ASSETS / "previews" / f"ditsy-floral-{num}.jpg"
        resize_save(src, dst, PREVIEW_SIZE, PREVIEW_QUALITY)
    print(f"gallery previews: {len(ALL_TILE_NUMBERS)} tiles -> assets/previews/ "
          f"({PREVIEW_SIZE}px, q{PREVIEW_QUALITY})")


def build_hero_tile(tiles_dir: Path) -> None:
    # ditsy_floral_20 (poppies/sage) — same tile used as the free "Poppies -
    # Sage" download, so the hero CSS repeat matches a real downloadable file.
    src = tiles_dir / "ditsy_floral_20.jpg"
    dst = ASSETS / "hero-tile.jpg"
    resize_save(src, dst, HERO_TILE_SIZE, PREVIEW_QUALITY)
    print(f"hero tile -> {dst.relative_to(REPO_ROOT)} ({HERO_TILE_SIZE}px)")


def copy_free_tiles(sampler_dir: Path) -> None:
    for num in FREE_TILE_NUMBERS:
        src = sampler_dir / f"ditsy_floral_{num}.jpg"
        if not src.exists():
            raise FileNotFoundError(f"missing expected sampler tile: {src}")
        dst = ASSETS / "free" / f"ditsy-floral-{num}.jpg"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    print(f"free downloads: {len(FREE_TILE_NUMBERS)} tiles byte-copied -> assets/free/")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-tiles",
        type=Path,
        default=Path(r"D:\AI\pattern-factory\pack01-ditsy-florals\tiles"),
        help="directory containing the 49 pack JPG masters",
    )
    parser.add_argument(
        "--source-sampler",
        type=Path,
        default=Path(r"D:\AI\pattern-factory\sampler"),
        help="directory containing the 5 free-sampler JPG masters",
    )
    args = parser.parse_args()

    if not args.source_tiles.exists():
        sys.exit(f"source tiles dir not found: {args.source_tiles}")
    if not args.source_sampler.exists():
        sys.exit(f"source sampler dir not found: {args.source_sampler}")

    build_gallery_previews(args.source_tiles)
    build_hero_tile(args.source_tiles)
    copy_free_tiles(args.source_sampler)
    print("done. Run scripts/preflight_check.py before committing.")


if __name__ == "__main__":
    main()
