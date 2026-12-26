"""Parchment backgrounds for quest chapters. Deterministic: the noise is seeded from the chapter key (crc32, not str hash())."""

import random
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from packwright.core.constants.quests import PIXELS_PER_UNIT


def clear_stale(out_dir: Path) -> None:
    """Chapters that no longer exist must not leave art behind."""
    if out_dir.is_dir():
        for stale in out_dir.glob('bg_*.png'):
            stale.unlink()


def paint(key: str, w_units: float, h_units: float, accent: tuple, out_dir: Path) -> None:
    """Paint a chapter's parchment background; the same input gives the same image."""
    random.seed(zlib.crc32(key.encode()) & 0xFFFF)  # str hash() differs per run; crc32 keeps the art reproducible
    px = PIXELS_PER_UNIT
    W, H = int(w_units * px), int(h_units * px)
    img = Image.new('RGB', (W, H), (200, 176, 136))
    d = ImageDraw.Draw(img, 'RGBA')
    for _ in range(int(W * H / 9000)):  # paper fibre blotches
        x, y, r = random.randrange(W), random.randrange(H), random.randint(14, 60)
        a = random.randint(6, 18)
        c = random.choice([(150, 112, 70), (222, 202, 160), (176, 140, 92)])
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,))
    img = img.filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(img, 'RGBA')
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(
        [-W * 0.25, -H * 0.4, W * 0.5, H * 0.45], fill=accent + (46,)
    )  # soft accent glow, top-left
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img.convert('RGBA'), glow).convert('RGB')
    vig = Image.new('L', (W, H), 0)
    vd = ImageDraw.Draw(vig)
    for i in range(60):  # edge vignette
        vd.rectangle([i, i, W - i - 1, H - i - 1], outline=int(150 * (1 - i / 60) ** 2))
    dark = Image.new('RGB', (W, H), (70, 44, 20))
    img = Image.composite(dark, img, vig.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle([10, 10, W - 11, H - 11], outline=(104, 72, 40, 255), width=4)  # wood trim
    d.rectangle([18, 18, W - 19, H - 19], outline=(184, 136, 48, 220), width=2)  # gold inner line
    for cx, cy in [(10, 10), (W - 22, 10), (10, H - 22), (W - 22, H - 22)]:  # gold studs
        d.rectangle([cx, cy, cx + 11, cy + 11], fill=(184, 136, 48, 255), outline=(80, 48, 24, 255))
    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out_dir / ('bg_%s.png' % key))
