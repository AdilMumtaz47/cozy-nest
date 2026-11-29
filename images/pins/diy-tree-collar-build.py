#!/usr/bin/env python3
"""Build the 3 DIY Tree Collar pins in the HUGE BOLD CONDENSED TITLE style.

Rebuild (Nov 28, 2026) — supersedes the first Big Serif Title build.
Matches Adil's favourite reference pin ("15 Warm Farmhouse Living Room
Ideas with Rustic Touch", screenshot image-7799650b.png):
- Full-bleed real article photo, centre-cropped to 2:3, filling the pin.
- HUGE bold condensed title (Anton) stacked in 4 lines, filling ~70% of
  the pin height, cream fill (#f5ead0) with a dark-brown outline (#4a2c14)
  and a soft drop shadow for readability. No badge, panel, ribbon, year.
- Small Great Vibes script line just below the title block.

Photos (all 1024x1365, viewed and checked sharp, no watermark, no people):
- pin 1: diy-tree-collar-silver-textured-metal.jpg (real tree + plain silver
  collar; top half is dark green branches so the cream title reads cleanly.
  Replaces the red-truck photo: its printed "HAVE YOURSELF A Merry little
  CHRISTMAS" text would have peeked through the gaps in the huge title.)
- pin 2: diy-tree-collar-burlap-gingham-bow.jpg (real tree + burlap collar
  with gingham bow; replaces the galvanized-snowflake product shot Nov 28 —
  Adil rejected it: the collar alone with no tree. Script updated to match.)
- pin 3: diy-tree-collar-dark-wicker-basket.jpg (decorated tree + dark
  wicker basket collar; replaces the gray-brown-wicker product shot Nov 28 —
  Adil rejected it: the basket alone with no tree.)

Note on scale: every article photo is 3:4, so a full-bleed 2:3 pin crops the
width (1024 -> 910px) and Lanczos-resizes to 1024x1536 -- a 1.13x upscale
from a sharp 1024px master. No 2:3 source exists in the folder, so this is
unavoidable; the result was visually verified sharp. Nothing smaller was used.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/diy-tree-collar")
PIN_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/diy-tree-collar-pins")
FONT_DIR = os.path.join(BASE, "fonts")

W, H = 1024, 1536
CREAM = (245, 234, 208)      # #f5ead0
BROWN = (74, 44, 20)         # #4a2c14
ANTON = os.path.join(FONT_DIR, "Anton-Regular.ttf")
SCRIPT = os.path.join(FONT_DIR, "GreatVibes-Regular.ttf")

PINS = [
    {
        "n": 1,
        "photo": "diy-tree-collar-silver-textured-metal.jpg",
        "title": ["30 DIY", "TREE", "COLLAR", "IDEAS"],
        "script": "for a Finished Christmas Tree",
    },
    {
        "n": 2,
        "photo": "diy-tree-collar-burlap-gingham-bow.jpg",
        "title": ["30 DIY", "TREE", "COLLAR", "IDEAS"],
        "script": "Burlap & Gingham Bows",
    },
    {
        "n": 3,
        "photo": "diy-tree-collar-dark-wicker-basket.jpg",
        "title": ["30 DIY", "TREE", "COLLAR", "IDEAS"],
        "script": "Wicker, Rattan & Seagrass",
    },
]


def centre_crop(im, tw, th):
    """Crop image to target aspect (centred), then resize to target size."""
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
    return im.resize((tw, th), Image.LANCZOS)


def text_width(draw, line, font, stroke=0):
    bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke)
    return bbox[2] - bbox[0]


def draw_centered(draw, y, line, font, fill, stroke=0, stroke_fill=None):
    bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) / 2 - bbox[0], y), line, font=font, fill=fill,
              stroke_width=stroke, stroke_fill=stroke_fill)
    return bbox[3] - bbox[1]


def build(pin):
    im = Image.open(os.path.join(IMG_DIR, pin["photo"])).convert("RGB")
    canvas = centre_crop(im, W, H).convert("RGBA")

    # --- size the title: widest line <= 940px AND 4 lines <= ~70% of height ---
    probe = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    size = 360
    while size > 100:
        font = ImageFont.truetype(ANTON, size)
        stroke = max(4, size // 28)
        widths = [text_width(probe, l, font, stroke) for l in pin["title"]]
        lh = int(size * 0.94)
        if max(widths) <= 940 and lh * len(pin["title"]) <= 1080:
            break
        size -= 2
    title_font = ImageFont.truetype(ANTON, size)
    title_stroke = max(4, size // 28)
    title_lh = int(size * 0.94)

    # --- size the script line (fit width, one line) ---
    ssize = 120
    while ssize > 40:
        sfont = ImageFont.truetype(SCRIPT, ssize)
        if text_width(probe, pin["script"], sfont, 3) <= 900:
            break
        ssize -= 2
    script_font = ImageFont.truetype(SCRIPT, ssize)

    top = 48
    script_gap = 30

    # --- soft drop shadow layer (dark brown, blurred, offset down-right) ---
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    y = top
    for line in pin["title"]:
        draw_centered(sd, y + 9, line, title_font, BROWN + (255,),
                      stroke=title_stroke, stroke_fill=BROWN + (255,))
        y += title_lh
    y += script_gap
    draw_centered(sd, y + 6, pin["script"], script_font, BROWN + (255,),
                  stroke=3, stroke_fill=BROWN + (255,))
    shadow = shadow.filter(ImageFilter.GaussianBlur(7))
    sa = shadow.split()[3].point(lambda a: int(a * 0.60))
    shadow.putalpha(sa)
    canvas = Image.alpha_composite(canvas, shadow)

    # --- title + script: cream fill, dark-brown outline ---
    draw = ImageDraw.Draw(canvas)
    y = top
    for line in pin["title"]:
        draw_centered(draw, y, line, title_font, CREAM,
                      stroke=title_stroke, stroke_fill=BROWN)
        y += title_lh
    y += script_gap
    draw_centered(draw, y, pin["script"], script_font, CREAM,
                  stroke=3, stroke_fill=BROWN)
    return canvas.convert("RGB"), size, title_lh, ssize


os.makedirs(PIN_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)
for pin in PINS:
    img, ts, lh, ss = build(pin)
    png = os.path.join(PIN_DIR, f"diy-tree-collar-pin{pin['n']}.png")
    jpg = os.path.join(PREVIEW_DIR, f"pin{pin['n']}.jpg")
    img.save(png)
    img.save(jpg, quality=92)
    print(f"pin{pin['n']}: {img.size} anton={ts}px line_h={lh}px "
          f"title_block={lh * 4}px script={ss}px "
          f"photo={pin['photo']} -> {png} + {jpg}")
