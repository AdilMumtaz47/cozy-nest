#!/usr/bin/env python3
"""Build the 3 Gingerbread Man Door Decoration Ideas pins in code (Adil, Dec 7, 2026).

Same approach as the Farmhouse pins (Dec 7, approved): the Dec 7 Farmhouse lesson
showed Gemini regenerates the photo instead of keeping the exact source, so the
pins are built in code from the article's real photos — pixel-exact, only cropped
(top-anchored) to fit the slot, never altered.

Style (Adil's Dec 7 reference pick, same as Farmhouse): cream title panel on top
with ornate serif typography — large "30 Gingerbread Man" in display serif,
"Door Decoration Ideas" below, script line on a dark ribbon banner, small
gingerbread-man line sketch at the top, dark brown text with gold accents;
the real article photo below. Canvas 1024x1536. Output JPG quality 92.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/gingerbread-man-door-decoration-ideas")
OUT_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser(
    "~/workspace/your_files/gingerbread-man-door-decoration-ideas-pins")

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
        "file": "gingerbread-man-door-decoration-ideas-giant-door-hanger.jpg",
        "line1": "30 Gingerbread Man",
        "ribbon": "for a Sweet, Smiling Welcome",
        "out": "pin1.jpg",
    },
    {
        "file": "gingerbread-man-door-decoration-ideas-life-size-porch-cutout.jpg",
        "line1": "30+ Gingerbread Man",
        "ribbon": "For a Life-Size Porch Cutout",
        "out": "pin2.jpg",
    },
    {
        "file": "gingerbread-man-door-decoration-ideas-gingerbread-man-wreath.jpg",
        "line1": "30+ Gingerbread Man",
        "ribbon": "For a Gingerbread Man Wreath",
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


def draw_gingerbread_man(d, cx, top):
    """Small gingerbread-man line sketch, centred at cx, top edge at `top`."""
    # head
    d.ellipse([cx - 22, top + 4, cx + 22, top + 48], outline=DARK, width=4)
    # eyes + smile
    d.ellipse([cx - 10, top + 20, cx - 6, top + 24], fill=DARK)
    d.ellipse([cx + 6, top + 20, cx + 10, top + 24], fill=DARK)
    d.arc([cx - 10, top + 24, cx + 10, top + 40], start=15, end=165,
          fill=DARK, width=3)
    # body
    d.ellipse([cx - 27, top + 50, cx + 27, top + 106], outline=DARK, width=4)
    # arms
    d.line([(cx - 24, top + 62), (cx - 50, top + 86)], fill=DARK, width=4)
    d.line([(cx + 24, top + 62), (cx + 50, top + 86)], fill=DARK, width=4)
    # legs
    d.line([(cx - 12, top + 100), (cx - 26, top + 124)], fill=DARK, width=4)
    d.line([(cx + 12, top + 100), (cx + 26, top + 124)], fill=DARK, width=4)
    # buttons
    for by in (64, 78, 92):
        d.ellipse([cx - 3, top + by - 3, cx + 3, top + by + 3], fill=DARK)
    # gold flourish line under the figure, curls at both ends
    y = top + 138
    d.line([(cx - 165, y), (cx + 165, y)], fill=GOLD, width=3)
    for sx in (-1, 1):
        ex = cx + sx * 165
        d.arc([ex - 16 if sx > 0 else ex, y - 8,
               ex + 16 if sx > 0 else ex + 32, y + 8],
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
    d.polygon([(78, y0 + 6), (28, y0 + 22), (56, (y0 + y1) // 2),
               (28, y1 - 22), (78, y1 - 6)], fill=RIBBON_DARK)
    d.polygon([(W - 78, y0 + 6), (W - 28, y0 + 22), (W - 56, (y0 + y1) // 2),
               (W - 28, y1 - 22), (W - 78, y1 - 6)], fill=RIBBON_DARK)
    d.rectangle([70, y0, W - 70, y1], fill=RIBBON)
    d.line([(70, y0 + 5), (W - 70, y0 + 5)], fill=GOLD, width=2)
    d.line([(70, y1 - 5), (W - 70, y1 - 5)], fill=GOLD, width=2)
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

    # --- gingerbread-man sketch ---
    draw_gingerbread_man(d, W // 2, 24)

    # --- title lines ---
    f1 = fit_font(SERIF, pin["line1"], 118, 940)
    f2 = fit_font(SERIF, "Door Decoration Ideas", 96, 940)
    y = 178
    for text, font in ((pin["line1"], f1), ("Door Decoration Ideas", f2)):
        tw = d.textlength(text, font=font)
        bb = d.textbbox((0, 0), text, font=font)
        th = bb[3] - bb[1]
        d.text(((W - tw) / 2, y), text, font=font, fill=DARK)
        y += th + 6
    # gold flourishes flanking "Door Decoration Ideas" — only if they fit
    # with a clear margin; the line is wide, so skip them when they'd
    # touch the frame edges
    f2w = d.textlength("Door Decoration Ideas", font=f2)
    bb1 = d.textbbox((0, 0), pin["line1"], font=f1)
    cy = 178 + (bb1[3] - bb1[1]) + 6 + 40
    left_x = (W - f2w) / 2 - 62
    if left_x >= 50:
        draw_flourish(d, left_x, cy, -1)
        draw_flourish(d, (W + f2w) / 2 + 62, cy, +1)

    # --- ribbon, straddling the panel/photo boundary ---
    draw_ribbon(d, pin["ribbon"], y0=420, y1=508)

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    out_png = os.path.join(
        OUT_DIR, "gingerbread-man-door-decoration-ideas-" +
        pin["out"].replace(".jpg", ".png"))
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
