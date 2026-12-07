#!/usr/bin/env python3
"""Build the 3 Modern Farmhouse Bedroom pins in code (Adil, Dec 7, 2026).

Why code: Adil built v1 in Gemini, but verification showed the photos drifted
(pin 1 showed the barn-door bedroom, pins 2-3 were regenerated rooms, not the
article's photos). Code build keeps the real article photo pixel-exact.

Style (from Adil's Dec 7 reference pin "10 Beautiful Farmhouse Master
Bedroom Ideas"): cream title panel on top with ornate serif typography —
large "30 Modern Farmhouse" in display serif, "Bedroom Ideas" below, script
line on a dark ribbon banner, small farmhouse line illustration at the top,
dark brown text with gold accents; the real article photo below, cropped
only (top-anchored, to keep ceilings/pendants), never altered.
Canvas 1024x1536. Output JPG quality 92.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/modern-farmhouse-bedroom")
OUT_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/modern-farmhouse-bedroom-pins")

SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
if not os.path.exists(SERIF):
    SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SCRIPT = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")

W, H = 1024, 1536
PANEL_H = 470                      # cream title panel height
CREAM = (247, 242, 231)            # panel fill
DARK = (59, 44, 32)                # title brown
GOLD = (176, 141, 62)              # accents
RIBBON = (38, 38, 38)              # ribbon band
RIBBON_DARK = (22, 22, 22)         # ribbon tails
SCRIPT_CREAM = (247, 242, 231)

PINS = [
    {
        "file": "modern-farmhouse-bedroom-shiplap-dark-beams.jpg",
        "line1": "30 Modern Farmhouse",
        "ribbon": "for a Fresh, Calm Retreat",
        "out": "pin1.jpg",
    },
    {
        "file": "modern-farmhouse-bedroom-barn-door-charcoal-bedding.jpg",
        "line1": "30+ Modern Farmhouse",
        "ribbon": "For a Sliding Barn Door",
        "out": "pin2.jpg",
    },
    {
        "file": "modern-farmhouse-bedroom-sage-bedding-wicker-pendant.jpg",
        "line1": "30+ Modern Farmhouse",
        "ribbon": "For Sage Bedding and Soft Neutrals",
        "out": "pin3.jpg",
    },
]


def fit_font(path, text, start_size, max_width):
    size = start_size
    while size > 20:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= max_width:
            return f
        size -= 2
    return ImageFont.truetype(path, 20)


def draw_farmhouse(d, cx, top):
    """Small farmhouse line sketch, centred at cx, top edge at `top`."""
    # roof: peak + eaves
    d.line([(cx - 88, top + 42), (cx, top + 4), (cx + 88, top + 42)],
           fill=DARK, width=4)
    # body
    d.rectangle([cx - 68, top + 42, cx + 68, top + 98], outline=DARK, width=4)
    # chimney
    d.rectangle([cx + 44, top + 2, cx + 60, top + 30], outline=DARK, width=3)
    # door
    d.rectangle([cx - 11, top + 68, cx + 11, top + 98], outline=DARK, width=3)
    # windows
    d.rectangle([cx - 56, top + 56, cx - 34, top + 78], outline=DARK, width=3)
    d.rectangle([cx + 34, top + 56, cx + 56, top + 78], outline=DARK, width=3)
    # tree on the left
    d.line([(cx - 108, top + 98), (cx - 108, top + 66)], fill=DARK, width=3)
    d.ellipse([cx - 126, top + 40, cx - 90, top + 72], outline=DARK, width=3)
    # gold flourish line under the house, curls at both ends
    y = top + 112
    d.line([(cx - 165, y), (cx + 165, y)], fill=GOLD, width=3)
    for sx in (-1, 1):
        ex = cx + sx * 165
        d.arc([ex - 16 if sx > 0 else ex, y - 8, ex + 16 if sx > 0 else ex + 32, y + 8],
              start=90 if sx > 0 else 270, end=270 if sx > 0 else 90,
              fill=GOLD, width=3)


def draw_flourish(d, cx, cy, side):
    """Small gold curl: a tail line leading into a two-turn spiral.
    side -1 = sits left of the text (tail points left), +1 = right."""
    d.line([(cx + side * 14, cy), (cx + side * 52, cy)], fill=GOLD, width=3)
    d.arc([cx - 15, cy - 15, cx + 15, cy + 15], start=0, end=270,
          fill=GOLD, width=3)
    d.arc([cx - 7, cy - 7, cx + 7, cy + 7], start=90, end=360,
          fill=GOLD, width=3)


def draw_ribbon(d, text, y0=420, y1=508):
    """Dark ribbon banner with swallowtail ends and script text."""
    # tails behind the band
    d.polygon([(78, y0 + 6), (28, y0 + 22), (56, (y0 + y1) // 2),
               (28, y1 - 22), (78, y1 - 6)], fill=RIBBON_DARK)
    d.polygon([(W - 78, y0 + 6), (W - 28, y0 + 22), (W - 56, (y0 + y1) // 2),
               (W - 28, y1 - 22), (W - 78, y1 - 6)], fill=RIBBON_DARK)
    # main band
    d.rectangle([70, y0, W - 70, y1], fill=RIBBON)
    # thin gold rules top and bottom of the band
    d.line([(70, y0 + 5), (W - 70, y0 + 5)], fill=GOLD, width=2)
    d.line([(70, y1 - 5), (W - 70, y1 - 5)], fill=GOLD, width=2)
    # script text centred
    f = fit_font(SCRIPT, text, 72, 840)
    tw = d.textlength(text, font=f)
    bb = d.textbbox((0, 0), text, font=f)
    th = bb[3] - bb[1]
    d.text(((W - tw) / 2, (y0 + y1) / 2 - th / 2 - bb[1] - 4),
           text, font=f, fill=SCRIPT_CREAM)


def build(pin):
    src = os.path.join(IMG_DIR, pin["file"])
    im = Image.open(src).convert("RGB")
    print(f"{pin['out']}: source {pin['file']} {im.size}")

    canvas = Image.new("RGB", (W, H), CREAM)

    # --- photo: top-anchored crop to the slot, downscale only ---
    slot_h = H - PANEL_H
    scale = W / im.size[0]
    im2 = im.resize((W, int(im.size[1] * scale)), Image.LANCZOS)
    assert im2.size[1] >= slot_h, f"scaled photo too short: {im2.size}"
    photo = im2.crop((0, 0, W, slot_h))
    canvas.paste(photo, (0, PANEL_H))

    d = ImageDraw.Draw(canvas)

    # --- farmhouse sketch ---
    draw_farmhouse(d, W // 2, 24)

    # --- title lines ---
    f1 = fit_font(SERIF, pin["line1"], 118, 940)
    f2 = fit_font(SERIF, "Bedroom Ideas", 100, 940)
    y = 152
    for text, font in ((pin["line1"], f1), ("Bedroom Ideas", f2)):
        tw = d.textlength(text, font=font)
        bb = d.textbbox((0, 0), text, font=font)
        th = bb[3] - bb[1]
        d.text(((W - tw) / 2, y), text, font=font, fill=DARK)
        y += th + 6
    # gold flourishes flanking "Bedroom Ideas"
    f2w = d.textlength("Bedroom Ideas", font=f2)
    cy = 152 + (d.textbbox((0, 0), pin["line1"], font=f1)[3]
                - d.textbbox((0, 0), pin["line1"], font=f1)[1]) + 6 + 42
    draw_flourish(d, (W - f2w) / 2 - 62, cy, -1)
    draw_flourish(d, (W + f2w) / 2 + 62, cy, +1)

    # --- ribbon, straddling the panel/photo boundary ---
    draw_ribbon(d, pin["ribbon"], y0=420, y1=508)

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    out_png = os.path.join(OUT_DIR,
                           "modern-farmhouse-bedroom-" + pin["out"].replace(".jpg", ".png"))
    canvas.save(out_png)
    print(f"wrote {out_png}")
    out_jpg = os.path.join(PREVIEW_DIR, pin["out"])
    canvas.save(out_jpg, quality=92)
    print(f"wrote {out_jpg}")


def main():
    for pin in PINS:
        build(pin)


if __name__ == "__main__":
    main()
