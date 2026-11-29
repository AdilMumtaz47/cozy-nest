#!/usr/bin/env python3
"""Build the 3 Christmas Living Room pins in the CENTER LABEL style.

Style (from Adil's Nov 28 sample screenshots — Bambrise "Living Room Ideas
for More Warmth" + "Fall Indoor Decorations Ideas"):
- Full-bleed real article photo, 1024x1536.
- Cream ornamental label (#f7f2e7) centred on the photo, like a classic
  plaque/card: thin double border, small leaf sprigs decorating the top
  and bottom of the label, dark-green serif title, rust script subtitle.
- Pin 1: "30" + "Christmas Living Room Ideas" + script "for a Warm, Festive Home"
- Pin 2: "30+" + same serif + script "lit trees & garland mantels"
- Pin 3: "30+" + same serif + script "string lights & candlelight"

Photos are all 1024x1536 already, so they are used as-is (downscale only,
never upscale — centre_crop keeps that guarantee for any other source).
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/christmas-living-room")
PIN_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/christmas-living-room-pins")

W, H = 1024, 1536
CREAM = (247, 242, 231)
GREEN = (51, 64, 31)        # dark green/charcoal serif
RUST = (169, 80, 46)        # script accent
OLIVE = (90, 107, 63)       # leaf sprigs
GOLD = (176, 141, 79)       # inner border
SERIF_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SCRIPT_PATH = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")

LABEL_W = 780
LABEL_X0 = (W - LABEL_W) // 2
LABEL_CX = W // 2

PINS = [
    {
        "n": 1,
        "photo": "christmas-living-room-big-tree-stone-fireplace.jpg",  # idea 25
        "number": "30",
        "serif": ["Christmas Living", "Room Ideas"],
        "script": "for a Warm, Festive Home",
    },
    {
        "n": 2,
        "photo": "christmas-living-room-stone-fireplace-wreath-garland.jpg",  # idea 20
        "number": "30+",
        "serif": ["Christmas Living", "Room Ideas"],
        "script": "lit trees & garland mantels",
    },
    {
        "n": 3,
        "photo": "christmas-living-room-string-light-canopy-candles.jpg",  # idea 21
        "number": "30+",
        "serif": ["Christmas Living", "Room Ideas"],
        "script": "string lights & candlelight",
    },
]


def centre_crop(im, tw, th):
    """Crop image to target aspect (centred), then resize (downscale only)."""
    w, h = im.size
    target = tw / th
    if w / h > target:  # too wide: crop width
        nw = int(h * target)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:  # too tall: crop height
        nh = int(w / target)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    if im.size[0] > tw or im.size[1] > th:
        return im.resize((tw, th), Image.LANCZOS)
    return im


def fit_font(path, text, max_w, start_size, min_size=24):
    size = start_size
    while size > min_size:
        font = ImageFont.truetype(path, size)
        if font.getbbox(text)[2] <= max_w:
            return font, size
        size -= 2
    return ImageFont.truetype(path, size), size


def draw_leaf(layer, cx, cy, length, angle, color):
    """Draw one small pointed leaf (slim rotated ellipse) on an RGBA layer."""
    leaf = Image.new("RGBA", (length * 2, length), (0, 0, 0, 0))
    d = ImageDraw.Draw(leaf)
    d.ellipse([0, length // 4, length * 2 - 1, length * 3 // 4],
              fill=color + (255,))
    leaf = leaf.rotate(angle, expand=True, resample=Image.BICUBIC)
    layer.alpha_composite(leaf, (int(cx - leaf.width // 2),
                                 int(cy - leaf.height // 2)))


def draw_sprig(layer, cx, y, flip=False):
    """Small horizontal branch: thin stem + leaves, centred at (cx, y).

    flip=True mirrors it vertically (for the bottom of the label).
    """
    d = ImageDraw.Draw(layer)
    half = 70
    d.line([(cx - half, y), (cx + half, y)], fill=OLIVE + (255,), width=2)
    # leaves along the stem, alternating sides
    for dx, side in [(-52, -1), (-30, 1), (-10, -1), (10, 1), (30, -1), (52, 1)]:
        ang = -38 * side if not flip else 38 * side
        draw_leaf(layer, cx + dx, y + side * 9 * (-1 if flip else 1),
                  22, ang, OLIVE)
    # centre leaf pointing up (down when flipped)
    draw_leaf(layer, cx, y + (-14 if not flip else 14), 24,
              -90 if not flip else 90, OLIVE)


def build(pin):
    photo = Image.open(os.path.join(IMG_DIR, pin["photo"])).convert("RGB")
    canvas = centre_crop(photo, W, H).convert("RGBA")

    inner_w = LABEL_W - 2 * 48  # text must fit inside the borders + padding
    num_font, num_size = fit_font(SERIF_PATH, pin["number"], inner_w, 132)
    serif_font, serif_size = fit_font(
        SERIF_PATH, max(pin["serif"], key=len), inner_w, 76)
    script_font, script_size = fit_font(
        SCRIPT_PATH, pin["script"], inner_w, 72)

    # measure the stack
    gap_num = 6
    gap_serif = 4
    gap_script = 10
    sprig_h = 34
    pad_top, pad_bottom = 34, 34
    num_h = int(num_size * 1.05)
    serif_h = int(serif_size * 1.12)
    script_h = int(script_size * 1.0)
    content_h = (sprig_h + 18 + num_h + gap_num + serif_h * len(pin["serif"])
                 + gap_serif * (len(pin["serif"]) - 1) + gap_script
                 + script_h + 18 + sprig_h)
    label_h = content_h + pad_top + pad_bottom
    label_y0 = (H - label_h) // 2 - 20  # a touch above exact centre
    label_y1 = label_y0 + label_h

    # soft shadow
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([LABEL_X0, label_y0 + 10, LABEL_X0 + LABEL_W,
                          label_y1 + 10], radius=26, fill=(0, 0, 0, 110))
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(16)))

    # cream label
    label = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(label)
    ld.rounded_rectangle([LABEL_X0, label_y0, LABEL_X0 + LABEL_W, label_y1],
                         radius=26, fill=CREAM + (255,))
    # double border: dark green outer, gold inner
    ld.rounded_rectangle([LABEL_X0 + 13, label_y0 + 13,
                          LABEL_X0 + LABEL_W - 13, label_y1 - 13],
                         radius=18, outline=GREEN + (255,), width=3)
    ld.rounded_rectangle([LABEL_X0 + 22, label_y0 + 22,
                          LABEL_X0 + LABEL_W - 22, label_y1 - 22],
                         radius=13, outline=GOLD + (255,), width=2)
    canvas = Image.alpha_composite(canvas, label)

    draw = ImageDraw.Draw(canvas)
    y = label_y0 + pad_top

    # top sprig
    sprig_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_sprig(sprig_layer, LABEL_CX, y + sprig_h // 2)
    canvas = Image.alpha_composite(canvas, sprig_layer)
    draw = ImageDraw.Draw(canvas)
    y += sprig_h + 18

    # number
    bbox = draw.textbbox((0, 0), pin["number"], font=num_font)
    tw = bbox[2] - bbox[0]
    draw.text((LABEL_CX - tw / 2, y), pin["number"], font=num_font, fill=GREEN)
    y += num_h + gap_num

    # serif lines
    for line in pin["serif"]:
        bbox = draw.textbbox((0, 0), line, font=serif_font)
        tw = bbox[2] - bbox[0]
        draw.text((LABEL_CX - tw / 2, y), line, font=serif_font, fill=GREEN)
        y += serif_h + gap_serif
    y -= gap_serif
    y += gap_script

    # script subtitle
    bbox = draw.textbbox((0, 0), pin["script"], font=script_font)
    tw = bbox[2] - bbox[0]
    draw.text((LABEL_CX - tw / 2, y), pin["script"], font=script_font, fill=RUST)
    y += script_h + 18

    # bottom sprig (mirrored)
    sprig_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_sprig(sprig_layer, LABEL_CX, y + sprig_h // 2, flip=True)
    canvas = Image.alpha_composite(canvas, sprig_layer)

    return canvas.convert("RGB")


os.makedirs(PIN_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)
for pin in PINS:
    img = build(pin)
    png = os.path.join(PIN_DIR, f"christmas-living-room-pin{pin['n']}.png")
    jpg = os.path.join(PREVIEW_DIR, f"pin{pin['n']}.jpg")
    img.save(png)
    img.save(jpg, quality=92)
    print(f"pin{pin['n']}: {img.size} -> {png} + {jpg}")
    print(f"   photo: {pin['photo']}")
    print(f"   label: {pin['number']} / {' / '.join(pin['serif'])} / script: {pin['script']}")
