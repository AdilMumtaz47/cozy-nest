#!/usr/bin/env python3
"""Build 3 text-over-photo Pinterest pins for Cozy Nest:
'30 Christmas Table Decor Ideas for a Warm, Festive Feast' (publish Nov 30, 2026).

Style (LOCKED, approved Nov 27; TITLE COLOUR CHANGED Nov 29): single full-bleed
photo, big title overlaid directly on it -- big "30", bold serif
"Christmas Table / Decor Ideas", Great Vibes script angle line. Title colour
was deep Christmas crimson (168, 8, 32) with a cream glow; Adil said Nov 29
the crimson looks odd over the red candles on pins 1 and 2, so the title is
now light CREAM (236, 229, 211) with a soft DARK halo behind it, which stays
dominant on the warm candle photos. Pin 3 (collage + badge v2) is unaffected.
Soft glow method: the text is rendered in the halo colour on its own layer,
blurred, and composited behind the title text. NEVER blur black/dark pixels
from the photo itself (an earlier build had a dark-smudge glow bug). No band,
no panel, no leaf sprigs, no year badge.

Photos are downscaled only, NEVER upscaled: every source used here is
>=1024px wide, so the 1024x1536 canvas is reached by crop + downscale only.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/christmas-table-decor-ideas")
OUT_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/christmas-table-decor-ideas-pins")

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SCRIPT = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")

W, H = 1024, 1536
CRIMSON = (168, 8, 32)          # retired Nov 29 (looked odd over red candles)
CREAM = (236, 229, 211)         # title colour since Nov 29
DARK_HALO = (38, 20, 10)        # soft dark halo behind the cream title

PINS = [
    {
        "photo": "christmas-table-decor-red-green-pillar-candles.jpg",
        "out": "christmas-table-decor-ideas-pin1.png",
        "script": "for a Warm, Festive Feast",
    },
    {
        "photo": "christmas-table-decor-candlelit-dinner-served.jpg",
        "out": "christmas-table-decor-ideas-pin2.png",
        "script": "for Candlelit Centerpieces",
    },
    {
        "photo": "christmas-table-decor-green-charger-red-napkin.jpg",
        "out": "christmas-table-decor-ideas-pin3.png",
        "script": "for Green Chargers & Berry Garlands",
    },
]


def fit_font(path, text, start_size, max_width):
    """Largest font size at which `text` fits within max_width."""
    size = start_size
    while size > 20:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= max_width:
            return f
        size -= 2
    return ImageFont.truetype(path, 20)


def draw_centered_with_glow(base, text, font, y, color=CREAM, glow_color=DARK_HALO):
    """Draw one centered line with a soft dark halo behind it.

    Halo method: render the text in the halo colour on a transparent layer,
    blur THAT layer (only halo-coloured pixels exist, so no smudge), composite
    it twice for strength, then draw the cream text on top.
    Returns the y-coordinate just below the drawn line.
    """
    tmp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    tw = d.textlength(text, font=font)
    x = (W - tw) / 2
    d.text((x, y), text, font=font, fill=glow_color + (255,))
    glow = tmp.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(glow)
    base.alpha_composite(glow)  # second pass strengthens the halo
    d2 = ImageDraw.Draw(base)
    d2.text((x, y), text, font=font, fill=color + (255,))
    bbox = d2.textbbox((x, y), text, font=font)
    return bbox[3]


def cover_crop(im):
    """Center-crop to 2:3, then resize to 1024x1536 (downscale only)."""
    w, h = im.size
    assert w >= W, f"{im.size}: source narrower than 1024, would need upscale"
    target = W / H
    if w / h > target:  # too wide -> crop width
        nw = int(h * target)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:               # too tall -> crop height
        nh = int(w / target)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((W, H), Image.LANCZOS)


def build(pin):
    src = os.path.join(IMG_DIR, pin["photo"])
    im = Image.open(src).convert("RGB")
    print(f"{pin['out']}: source {pin['photo']} {im.size}")
    canvas = cover_crop(im).convert("RGBA")

    y = 48
    f30 = fit_font(SERIF, "30", 320, 900)
    y = draw_centered_with_glow(canvas, "30", f30, y) - 18
    f_title = fit_font(SERIF, "Christmas Table", 168, 920)
    y = draw_centered_with_glow(canvas, "Christmas Table", f_title, y) - 8
    y = draw_centered_with_glow(canvas, "Decor Ideas", f_title, y) + 6
    f_script = fit_font(SCRIPT, pin["script"], 118, 820)
    draw_centered_with_glow(canvas, pin["script"], f_script, y)

    out_png = os.path.join(OUT_DIR, pin["out"])
    canvas.convert("RGB").save(out_png)
    print(f"  wrote {out_png}")
    jpg = os.path.join(PREVIEW_DIR, pin["out"].replace(".png", ".jpg")
                       .replace("christmas-table-decor-ideas-pin", "pin"))
    canvas.convert("RGB").save(jpg, quality=92)
    print(f"  wrote {jpg}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    for pin in PINS:
        build(pin)


if __name__ == "__main__":
    main()
