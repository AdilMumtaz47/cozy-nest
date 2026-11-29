#!/usr/bin/env python3
"""Build the 3 Doorway Garland pins in the BIG NUMBER + RIBBON style.

Reference: Adil's Nov 28 sample ("8 Floor Lamp Ideas" pin) — big red number
on top, script title line, bold title line, ribbon line underneath.
Layout (1024x1536, full-bleed real photo, text in the top ~35%):
- Full-bleed photo, cover-cropped to 2:3 (all sources are 1024x1365, the
  largest in the folder; the cover resize is 1024 -> 1152 wide, then a
  centre side-crop — the mildest resize the 2:3 canvas allows).
- Cream gradient scrim over the top ~600px so the red/green text reads
  over the greenery, fading to the bare photo below.
- "30" in big red DejaVu Serif Bold, "Doorway" in Great Vibes script (red),
  "GARLAND IDEAS" in dark-green DejaVu Serif Bold, then a dark-green
  ribbon (rounded rect + side tails) with cream text.

Photos (all 1024x1365, sharpest in the folder, no watermark, no people):
  pin1: doorway-garland-cedar-navy-door.jpg       (idea 2, classic hero)
  pin2: doorway-garland-hanging-ornaments-doorway.jpg (idea 14, hanging ornaments)
  pin3: doorway-garland-lit-hallway.jpg           (idea 22, lit hallway)
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/doorway-garland")
PIN_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/doorway-garland-pins")

W, H = 1024, 1536
SCRIPT_FONT = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")
SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

RED = (163, 22, 33)        # deep Christmas red — number + script
DARK_RED = (143, 29, 29)   # script
GREEN = (47, 74, 30)       # dark green — bold line + ribbon
GREEN_DARK = (36, 58, 22)  # ribbon tails
CREAM = (250, 246, 238)    # scrim + ribbon text
CREAM_TEXT = (247, 241, 227)

PINS = [
    {
        "n": 1,
        "photo": "doorway-garland-cedar-navy-door.jpg",
        "script": "Doorway",
        "bold": "GARLAND IDEAS",
        "ribbon": "for a Welcoming Home",
    },
    {
        "n": 2,
        "photo": "doorway-garland-hanging-ornaments-doorway.jpg",
        "script": "Doorway",
        "bold": "GARLAND IDEAS",
        "ribbon": "with Hanging Ornaments",
    },
    {
        "n": 3,
        "photo": "doorway-garland-simple-white-double-doors.jpg",
        "script": "Doorway",
        "bold": "GARLAND IDEAS",
        "ribbon": "for a Welcoming Home",
        # Adil Nov 28: top-left white doors swapped for the lit cream door
        # removed from the top-right before; the four images are equal-sized
        # and never overlap — the title sits in its own dark-green middle
        # strip, touching no photo.
        "collage": [
            "doorway-garland-lit-cream-door.jpg",
            "doorway-garland-arched-glass-door.jpg",
            "doorway-garland-berry-white-entry.jpg",
            "doorway-garland-pinecone-berry-wood-door.jpg",
        ],
        "title_lines": ["30 DOORWAY", "GARLAND IDEAS"],
        "tagline": "for a Welcoming Home",
        "middle": True,
    },
]


def cover(im, tw, th):
    """Scale to cover (tw, th), centre-crop the overflow (sides only here:
    every source is 3:4, the canvas 2:3)."""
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


def text_w(draw, text, font):
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0]


def draw_centred(draw, cx, y, text, font, fill, stroke_w=0, stroke_fill=None,
                 canvas=None, shadow=False):
    b = draw.textbbox((0, 0), text, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    x = cx - tw / 2 - b[0]
    top = y - b[1]
    if shadow and canvas is not None:
        # soft dark drop shadow so the text reads directly on the photo
        # with no scrim band behind it
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((x + 5, top + 6), text, font=font, fill=(30, 25, 15, 170))
        layer = layer.filter(ImageFilter.GaussianBlur(7))
        canvas.paste(layer, (0, 0), layer)
    draw.text((x, top), text, font=font, fill=fill,
              stroke_width=stroke_w, stroke_fill=stroke_fill)
    return th


def build(pin):
    im = Image.open(os.path.join(IMG_DIR, pin["photo"])).convert("RGB")
    canvas = cover(im, W, H)
    # keep it crisp after the cover resize
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=3))

    # cream scrim behind the text block: top pins get the top ~700px band;
    # a "middle" pin gets a band centred on the text block; a "bottom" pin
    # gets a band at the bottom. A "no_scrim" pin gets NO shade at all —
    # the text carries a soft shadow instead (Adil Nov 28: the white shade
    # looks very off).
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    if pin.get("no_scrim"):
        pass
    elif pin.get("bottom"):
        for y in range(900, H):
            if y < 960:
                a = int(242 * (y - 900) / 60)
            else:
                a = 242
            od.line([(0, y), (W, y)], fill=CREAM + (a,))
    elif pin.get("middle"):
        for y in range(1110):
            if y < 420:
                a = 0
            elif y < 480:
                a = int(242 * (y - 420) / 60)
            elif y <= 1050:
                a = 242
            else:
                a = int(242 * (1 - (y - 1050) / 60))
            if a:
                od.line([(0, y), (W, y)], fill=CREAM + (a,))
    else:
        for y in range(700):
            if y < 320:
                a = 242
            else:
                a = int(242 * (1 - (y - 320) / 380))
            od.line([(0, y), (W, y)], fill=CREAM + (a,))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(canvas)

    # --- text block: top ~35%, centred for a "middle" pin, at the bottom ---
    if pin.get("bottom"):
        y = 970
    elif pin.get("middle"):
        y = 512
    else:
        y = 28
    # big red number
    # no_scrim pins: no cream stroke anywhere, text carries a soft shadow
    sh = bool(pin.get("no_scrim"))
    num_font, _ = fit_font(SERIF_BOLD, "30", 560, 260)
    y += draw_centred(draw, W // 2, y, "30", num_font, RED,
                      stroke_w=0 if sh else 4,
                      stroke_fill=None if sh else CREAM,
                      canvas=canvas, shadow=sh)
    y += 6
    # script line
    script_font, _ = fit_font(SCRIPT_FONT, pin["script"], 700, 150)
    y += draw_centred(draw, W // 2, y, pin["script"], script_font, DARK_RED,
                      canvas=canvas, shadow=sh)
    y += 16  # clear the Great Vibes descender before the bold line
    # bold line
    bold_font, bold_size = fit_font(SERIF_BOLD, pin["bold"], 880, 118)
    y += draw_centred(draw, W // 2, y, pin["bold"], bold_font, GREEN,
                      canvas=canvas, shadow=sh)
    y += 22
    # ribbon: dark-green rounded rect + side tails, cream text
    rib_font, rib_size = fit_font(SERIF_BOLD, pin["ribbon"], 760, 46)
    tw = text_w(draw, pin["ribbon"], rib_font)
    rh = 68
    rw = tw + 96
    rx0, rx1 = (W - rw) // 2, (W + rw) // 2
    ry0, ry1 = y, y + rh
    # tails (small triangles pointing outward, slightly darker green)
    draw.polygon([(rx0 + 6, ry0 + 12), (rx0 - 26, ry0 + rh // 2),
                  (rx0 + 6, ry1 - 12)], fill=GREEN_DARK)
    draw.polygon([(rx1 - 6, ry0 + 12), (rx1 + 26, ry0 + rh // 2),
                  (rx1 - 6, ry1 - 12)], fill=GREEN_DARK)
    draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=34, fill=GREEN)
    b = draw.textbbox((0, 0), pin["ribbon"], font=rib_font)
    draw.text(((W - (b[2] - b[0])) / 2 - b[0],
               ry0 + (rh - (b[3] - b[1])) / 2 - b[1]),
              pin["ribbon"], font=rib_font, fill=CREAM_TEXT)
    print(f"pin{pin['n']}: text block ends y={ry1} ({ry1 / H:.0%} of height), "
          f"bold size={bold_size}, ribbon size={rib_size}")
    return canvas


def build_collage(pin):
    """2x2 collage, four equal-sized photos that never overlap, with the
    title in its own dark-green middle strip (no white band anywhere).
    Title in the HUGE FARMHOUSE CONDENSED TITLE style (Anton, cream fill
    — same as the approved DIY tree collar pins)."""
    strip_y0, strip_y1 = 576, 960
    strip_h = strip_y1 - strip_y0
    qw, qh = W // 2, strip_y0
    canvas = Image.new("RGB", (W, H), (47, 74, 30)).convert("RGBA")
    for i, fname in enumerate(pin["collage"]):
        im = Image.open(os.path.join(IMG_DIR, fname)).convert("RGB")
        im = cover(im, qw, qh)
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=3))
        x, y = (i % 2) * qw, 0 if i < 2 else strip_y1
        canvas.paste(im, (x, y))
        print(f"  collage quadrant {i + 1}: {fname} at ({x}, {y}) {qw}x{qh}")

    anton = os.path.join(BASE, "fonts/Anton-Regular.ttf")
    cream = (245, 234, 208)   # #f5ead0
    dark = (30, 45, 18)       # soft shadow on the dark-green strip

    def text_w(draw, line, font, stroke=0):
        b = draw.textbbox((0, 0), line, font=font, stroke_width=stroke)
        return b[2] - b[0]

    def draw_centered(draw, y, line, font, fill, stroke=0, stroke_fill=None):
        b = draw.textbbox((0, 0), line, font=font, stroke_width=stroke)
        tw = b[2] - b[0]
        draw.text(((W - tw) / 2 - b[0], y), line, font=font, fill=fill,
                  stroke_width=stroke, stroke_fill=stroke_fill)
        return b[3] - b[1]

    # --- size the title: widest line <= 940px, 2 lines <= 250px ---
    probe = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    size = 200
    while size > 80:
        font = ImageFont.truetype(anton, size)
        widths = [text_w(probe, l, font) for l in pin["title_lines"]]
        lh = int(size * 0.94)
        if max(widths) <= 940 and lh * len(pin["title_lines"]) <= 250:
            break
        size -= 2
    title_font = ImageFont.truetype(anton, size)
    title_lh = int(size * 0.94)

    # --- size the script tagline (keep the whole block inside the strip) ---
    ssize = 96
    while ssize > 40:
        sfont = ImageFont.truetype(SCRIPT_FONT, ssize)
        if text_w(probe, pin["tagline"], sfont) <= 860:
            break
        ssize -= 2
    script_font = ImageFont.truetype(SCRIPT_FONT, ssize)
    script_h = probe.textbbox((0, 0), pin["tagline"], font=script_font)[3]
    total = title_lh * len(pin["title_lines"]) + 12 + script_h
    top = strip_y0 + (strip_h - total) // 2

    # --- soft drop shadow layer (dark, blurred, offset down-right) ---
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    y = top
    for line in pin["title_lines"]:
        draw_centered(sd, y + 5, line, title_font, dark + (255,))
        y += title_lh
    y += 12
    draw_centered(sd, y + 4, pin["tagline"], script_font, dark + (255,))
    shadow = shadow.filter(ImageFilter.GaussianBlur(5))
    sa = shadow.split()[3].point(lambda a: int(a * 0.55))
    shadow.putalpha(sa)
    canvas = Image.alpha_composite(canvas, shadow)

    # --- title + tagline in cream on the dark-green strip ---
    draw = ImageDraw.Draw(canvas)
    y = top
    for line in pin["title_lines"]:
        draw_centered(draw, y, line, title_font, cream)
        y += title_lh
    y += 12
    draw_centered(draw, y, pin["tagline"], script_font, cream)
    print(f"pin{pin['n']}: anton={size}px line_h={title_lh}px "
          f"title block top={top} total={total}px script={ssize}px "
          f"strip={strip_y0}-{strip_y1}")
    return canvas.convert("RGB")


os.makedirs(PIN_DIR, exist_ok=True)
os.makedirs(PREVIEW_DIR, exist_ok=True)
for pin in PINS:
    img = build_collage(pin) if pin.get("collage") else build(pin)
    png = os.path.join(PIN_DIR, f"doorway-garland-pin{pin['n']}.png")
    jpg = os.path.join(PREVIEW_DIR, f"pin{pin['n']}.jpg")
    img.save(png)
    img.save(jpg, quality=92)
    print(f"pin{pin['n']}: {img.size} -> {png} + {jpg}")
    print(f"   photo: {pin['photo']}")
