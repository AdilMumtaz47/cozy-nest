#!/usr/bin/env python3
"""Build the 3 Boho Living Room Pinterest pins — BIG SERIF TITLE style.

Rebuild (Nov 28, 2026): Adil rejected the photo-only versions ("no title
on it why i never asked for plain images") — every pin now carries a title.
Style matches his "Fall Decorations 2026" sample: bold serif title across
the top of the full-bleed photo + small script subtitle line underneath.
Layout (1024x1536):
- Full-bleed real article photo, centre-cropped to 2:3.
- Cream gradient scrim over the top ~700px so the dark title reads.
- "30" in big rust serif, "BOHO LIVING" / "ROOM IDEAS" in bold rust serif,
  then a Great Vibes script subtitle line per pin.

Sources (all in ~/workspace/pinterest-blog/images/boho-living-room/):
  pin1: boho-living-room-terracotta-arch-wall.jpg   (1024x1536, idea #21)
  pin2: boho-living-room-hanging-plants-floor-cushions.jpg (1000x1500, idea #19)
  pin3: boho-living-room-afrohemian-baskets-mudcloth.jpg   (1024x1536, idea #24)

Outputs:
  PNG masters: ~/workspace/pinterest-blog/images/pins/boho-living-room-pin{N}.png
  JPG previews (q92): ~/workspace/your_files/boho-living-room-pins/pin{N}.jpg
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/boho-living-room")
PIN_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/boho-living-room-pins")

W, H = 1024, 1536
SCRIPT_FONT = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

RUST = (122, 59, 30)       # deep terracotta brown — title + script
CREAM = (250, 246, 238)    # scrim

PINS = [
    {
        "n": 1,
        "photo": "boho-living-room-terracotta-arch-wall.jpg",
        "script": "for a Relaxed, Layered Home",
    },
    {
        "n": 2,
        "photo": "boho-living-room-hanging-plants-floor-cushions.jpg",
        "script": "Hanging Plants & Floor Cushions",
    },
    {
        "n": 3,
        "photo": "boho-living-room-afrohemian-baskets-mudcloth.jpg",
        "script": "Basket Walls & Mudcloth Layers",
    },
]


def cover(im, tw, th):
    """Scale to cover (tw, th), centre-crop the overflow."""
    w, h = im.size
    scale = max(tw / w, th / h)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return im.crop((x0, y0, x0 + tw, y0 + th))


def fit_font(path, text, max_w, start_size):
    size = start_size
    while size > 20:
        font = ImageFont.truetype(path, size)
        if font.getbbox(text)[2] <= max_w:
            return font, size
        size -= 2
    return ImageFont.truetype(path, size), size


def draw_centred(draw, cx, y, text, font, fill):
    b = draw.textbbox((0, 0), text, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    draw.text((cx - tw / 2 - b[0], y - b[1]), text, font=font, fill=fill)
    return th


def build(pin):
    im = Image.open(os.path.join(IMG_DIR, pin["photo"])).convert("RGB")
    canvas = cover(im, W, H)
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=3))

    # cream gradient scrim over the top ~700px
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(700):
        if y < 380:
            a = 242
        else:
            a = int(242 * (1 - (y - 380) / 320))
        od.line([(0, y), (W, y)], fill=CREAM + (a,))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(canvas)

    y = 40
    # big "30"
    num_font, _ = fit_font(SERIF_BOLD, "30", 560, 230)
    y += draw_centred(draw, W // 2, y, "30", num_font, RUST)
    y += 4
    # "BOHO LIVING"
    line_font, _ = fit_font(SERIF_BOLD, "BOHO LIVING", 880, 130)
    y += draw_centred(draw, W // 2, y, "BOHO LIVING", line_font, RUST)
    y += 4
    # "ROOM IDEAS"
    line_font2, _ = fit_font(SERIF_BOLD, "ROOM IDEAS", 880, 130)
    y += draw_centred(draw, W // 2, y, "ROOM IDEAS", line_font2, RUST)
    y += 14
    # script subtitle
    script_font, _ = fit_font(SCRIPT_FONT, pin["script"], 800, 110)
    y += draw_centred(draw, W // 2, y, pin["script"], script_font, RUST)
    print(f"pin{pin['n']}: text block ends y={y} ({y / H:.0%} of height), "
          f"photo={pin['photo']}")
    return canvas


os.makedirs(PIN_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)
for pin in PINS:
    img = build(pin)
    png = os.path.join(PIN_DIR, f"boho-living-room-pin{pin['n']}.png")
    jpg = os.path.join(PREVIEW_DIR, f"pin{pin['n']}.jpg")
    img.save(png)
    img.save(jpg, quality=92)
    print(f"pin{pin['n']}: {img.size} -> {png} + {jpg}")
