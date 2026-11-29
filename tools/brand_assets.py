"""Build every Tapis logo file from the master artwork.

    python tools/brand_assets.py [docs/brand/source/tapis-logo-master.png]

The master is the designer's square PNG on a white background: the app icon (rounded tile with a
"T" and a sound wave) on top and the "tapis" wordmark below. This script removes the white
background (soft edges are un-mixed from white, so the files sit cleanly on any colour), splits the
two parts and writes:

  docs/brand/            icon, wordmark, stacked logo (navy and white versions), social preview
  noise_filter/assets/   icon.png, icon_small.png, icon.ico, wordmark*.png used by the app
  packaging/windows/     Inno Setup wizard images (BMP)
  cloud/worker/src/review_logo.js   logo of the sample review page

Needs numpy, scipy and Pillow.
"""
from __future__ import annotations

import base64
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "docs" / "brand" / "source" / "tapis-logo-master.png"
BRAND = ROOT / "docs" / "brand"
ASSETS = ROOT / "noise_filter" / "assets"
WIN = ROOT / "packaging" / "windows"

NAVY = (5, 32, 68)           # wordmark colour in the master (measured)
WHITE = (255, 255, 255)
EDGE = 4                     # px of soft edge around every shape


def cut_out(rgb: np.ndarray, split: int) -> np.ndarray:
    """RGBA image with the white background removed.

    Background is near-white touching the border, plus every near-white hole below `split` (the
    insides of the letters a and p). The white "T" inside the icon tile is kept.
    """
    lo = rgb.min(axis=2)
    white = lo >= 240
    lab, n = ndimage.label(white)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    holes = [i + 1 for i, sl in enumerate(ndimage.find_objects(lab)) if sl[0].start >= split]
    bg = np.isin(lab, np.concatenate([border[border > 0], holes]))
    dist = ndimage.distance_transform_edt(~bg)          # distance of each pixel from the background
    core = dist > EDGE                                   # solid inside of a shape
    _, (iy, ix) = ndimage.distance_transform_edt(~core, return_indices=True)
    fg = rgb[iy, ix].astype(np.float64)                  # nearest solid colour for every pixel
    c = rgb.astype(np.float64)
    # pixel = a * fg + (1 - a) * white  ->  a from the channel with most contrast against white
    k = np.argmax(255.0 - fg, axis=2)[..., None]
    den = np.take_along_axis(255.0 - fg, k, 2)[..., 0]
    num = np.take_along_axis(255.0 - c, k, 2)[..., 0]
    a = np.clip(num / np.maximum(den, 1.0), 0.0, 1.0)
    a[core] = 1.0
    a[bg] = 0.0
    out = np.empty(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = np.where(core[..., None], rgb, fg).astype(np.uint8)
    out[..., 3] = np.round(a * 255).astype(np.uint8)
    return out


def trim(im: Image.Image) -> Image.Image:
    return im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())


def pad_square(im: Image.Image, margin: float) -> Image.Image:
    side = round(max(im.size) * (1 + 2 * margin))
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
    return canvas


def pad(im: Image.Image, px: int) -> Image.Image:
    canvas = Image.new("RGBA", (im.width + 2 * px, im.height + 2 * px), (0, 0, 0, 0))
    canvas.paste(im, (px, px), im)
    return canvas


def recolor_navy(im: Image.Image, color) -> Image.Image:
    """Wordmark for dark backgrounds: the navy letters become `color`, the teal dot stays."""
    a = np.asarray(im).copy()
    rgb = a[..., :3].astype(int)
    navy = (np.abs(rgb - np.array(NAVY)).sum(axis=2) < 120) & (rgb[..., 1] < 110)
    a[navy, :3] = color
    return Image.fromarray(a)


def resize(im: Image.Image, size) -> Image.Image:
    if isinstance(size, int):
        size = (size, round(im.height * size / im.width))
    out = im.resize(size, Image.LANCZOS)
    if size[0] <= 48:                                    # keep the T crisp at tray sizes
        out = out.filter(ImageFilter.UnsharpMask(radius=0.6, percent=60, threshold=0))
    return out


def stack(icon: Image.Image, word: Image.Image, gap: int) -> Image.Image:
    """Icon above, wordmark below, centred (same layout as the master)."""
    w = max(icon.width, word.width)
    out = Image.new("RGBA", (w, icon.height + gap + word.height), (0, 0, 0, 0))
    out.paste(icon, ((w - icon.width) // 2, 0), icon)
    out.paste(word, ((w - word.width) // 2, icon.height + gap), word)
    return out


def on_background(im: Image.Image, color) -> Image.Image:
    bg = Image.new("RGBA", im.size, color + (255,))
    bg.alpha_composite(im)
    return bg.convert("RGB")


def gradient(size, top, bottom) -> Image.Image:
    w, h = size
    t = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top) * (1 - t) + np.array(bottom) * t) * np.ones((1, w, 1))
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def font(size: int, bold=False):
    for name in ("Inter-SemiBold.otf" if bold else "Inter-Regular.otf", "DejaVuSans.ttf"):
        for d in ("/usr/share/fonts/opentype/inter", "/usr/share/fonts/truetype/dejavu",
                  "C:/Windows/Fonts"):
            p = Path(d) / name
            if p.exists():
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def main(master: Path = MASTER) -> None:
    rgb = np.asarray(Image.open(master).convert("RGB"))
    # split at the empty band between tile and wordmark
    rows = (rgb.min(axis=2) < 235).any(axis=1)
    filled = np.where(rows)[0]
    gaps = [y for y in range(filled[0], filled[-1]) if not rows[y]]
    split = gaps[len(gaps) // 2]
    gap_px = len(gaps)
    cut = Image.fromarray(cut_out(rgb, split))
    icon = trim(cut.crop((0, 0, cut.width, split)))
    word = trim(cut.crop((0, split, cut.width, cut.height)))
    word_white = recolor_navy(word, WHITE)

    BRAND.mkdir(parents=True, exist_ok=True)
    icon_sq = pad_square(icon, 0.02)
    resize(icon_sq, 512).save(BRAND / "tapis-icon.png")
    icon_sq.save(BRAND / "tapis-icon-full.png")
    pad(word, 24).save(BRAND / "tapis-wordmark.png")
    pad(word_white, 24).save(BRAND / "tapis-wordmark-white.png")
    pad(stack(icon, word, gap_px), 32).save(BRAND / "tapis-logo.png")
    pad(stack(icon, word_white, gap_px), 32).save(BRAND / "tapis-logo-white.png")
    resize(Image.open(BRAND / "tapis-logo.png"), 360).save(BRAND / "tapis-logo-360.png")
    resize(Image.open(BRAND / "tapis-logo-white.png"), 360).save(BRAND / "tapis-logo-white-360.png")

    # app: window/taskbar/tray icon at every size, wordmark for the header
    resize(icon_sq, 512).save(ASSETS / "icon.png")
    resize(icon_sq, 256).save(ASSETS / "icon_small.png")
    ico_sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
    frames = [resize(icon_sq, s) for s in ico_sizes]
    frames[-1].save(ASSETS / "icon.ico", sizes=[(s, s) for s in ico_sizes], append_images=frames[:-1])
    for name, im in (("wordmark.png", word), ("wordmark_white.png", word_white)):
        resize(im, 240).save(ASSETS / name)

    # GitHub social preview (Settings > Social preview), 1280 x 640
    bg = gradient((1280, 640), (8, 30, 70), (4, 18, 46))
    ic = resize(icon_sq, 300)
    wm = resize(word_white, 470)
    bg.alpha_composite(ic, (130, (640 - ic.height) // 2))
    x = 130 + ic.width + 60
    y = 640 // 2 - wm.height + 10
    bg.alpha_composite(wm, (x, y))
    d = ImageDraw.Draw(bg)
    d.text((x + 6, y + wm.height + 34), "Real-time microphone noise removal", font=font(38, True),
           fill=(232, 240, 250))
    d.text((x + 6, y + wm.height + 88), "for Windows  ·  AI denoiser  ·  virtual mic", font=font(30),
           fill=(140, 200, 230))
    bg.convert("RGB").save(BRAND / "social-preview.png")

    # Inno Setup wizard images: 100 %, 150 %, 200 % scale (24-bit BMP)
    for scale, tag in ((1.0, "100"), (1.5, "150"), (2.0, "200")):
        w, h = round(164 * scale), round(314 * scale)
        big = gradient((w, h), (8, 34, 78), (4, 18, 46))
        logo = resize(stack(icon, word_white, gap_px), round(w * 0.72))
        big.alpha_composite(logo, ((w - logo.width) // 2, round(h * 0.30)))
        big.convert("RGB").save(WIN / f"wizard-large-{tag}.bmp")
        s = round(55 * scale)
        small = on_background(resize(pad_square(icon, 0.04), s), WHITE)
        small.save(WIN / f"wizard-small-{tag}.bmp")

    # sample review page (Cloudflare Worker) logo, 128 px
    buf = io.BytesIO()
    resize(icon_sq, 128).save(buf, "PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    (ROOT / "cloud" / "worker" / "src" / "review_logo.js").write_text(
        "// App logo (noise_filter/assets/icon.png, 128 px) served at /review/logo.png.\n"
        "// Generated by tools/brand_assets.py.\n"
        f'export const LOGO_PNG_BASE64 =\n  "{b64}";\n', encoding="utf-8")
    print("split at row", split, "gap", gap_px, "icon", icon.size, "wordmark", word.size)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else MASTER)
