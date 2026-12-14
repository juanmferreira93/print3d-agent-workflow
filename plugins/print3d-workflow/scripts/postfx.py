#!/usr/bin/env python3
"""Camera finish for a Blender cover: what makes a clean render read as a
photo. Runs in the plugin's venv (numpy + Pillow).

    postfx.py <in.png> <out.jpg> [--seed 0]

Radial chromatic aberration (±0.0009), vignetting 0.22·r^2.2, luminance
grain (σ 0.012 + 0.012·(1 − lum), stronger in the shadows), UnsharpMask
(1.2, 40, 2), then a JPG at quality 95 without chroma subsampling.
Deterministic: the grain comes from --seed.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p3d  # noqa: E402

CA = 0.0009
VIGNETTE = 0.22
GRAIN = 0.012


def load(path: Path) -> np.ndarray:
    """RGB float 0–1. Pillow reads a 16-bit PNG as 8-bit RGB; that is enough
    for a JPG with grain on top."""
    from PIL import Image  # noqa: PLC0415

    with Image.open(path) as im:
        if im.mode in ("I;16", "I;16B", "I"):
            arr = np.asarray(im, dtype=np.float32) / 65535.0
            return np.repeat(arr[..., None], 3, axis=2)
        return np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0


def chromatic_aberration(img: np.ndarray) -> np.ndarray:
    """Red a little larger than green, blue a little smaller, about the centre."""
    from PIL import Image  # noqa: PLC0415

    h, w = img.shape[:2]
    cx, cy = w / 2, h / 2
    out = img.copy()
    pad = 8  # edge pixels repeated, so a shrunk channel has no empty border
    for ch, scale in ((0, 1 + CA), (2, 1 - CA)):
        band = Image.fromarray(np.pad(img[..., ch], pad, mode="edge").astype(np.float32), mode="F")
        inv = 1 / scale  # output pixel → input pixel
        band = band.transform((w, h), Image.AFFINE,
                              (inv, 0, cx - cx * inv + pad, 0, inv, cy - cy * inv + pad), resample=Image.BICUBIC)
        out[..., ch] = np.asarray(band)
    return out


def vignette(img: np.ndarray) -> np.ndarray:
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) / np.sqrt(2)  # 0 centre, 1 corners
    return img * (1 - VIGNETTE * r ** 2.2)[..., None]


def grain(img: np.ndarray, seed: int) -> np.ndarray:
    lum = img @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    sigma = GRAIN + GRAIN * (1 - np.clip(lum, 0, 1))
    noise = np.random.default_rng(seed).standard_normal(lum.shape).astype(np.float32) * sigma
    return img + noise[..., None]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    from PIL import Image, ImageFilter  # noqa: PLC0415

    src, dst = Path(a.src), Path(a.dst)
    if not src.exists():
        p3d.die(f"{src} does not exist")
    if "source" in dst.resolve().parts:
        p3d.die("refusing to write into a source/ folder: originals are read-only")
    img = grain(vignette(chromatic_aberration(load(src))), a.seed)
    out = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))
    out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
    dst.parent.mkdir(parents=True, exist_ok=True)
    out.save(dst, "JPEG", quality=95, subsampling=0, optimize=True)
    print(dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
