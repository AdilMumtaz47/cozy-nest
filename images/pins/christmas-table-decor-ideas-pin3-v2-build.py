#!/usr/bin/env python3
"""Build pin3 v2 for Cozy Nest: '30+ Christmas Table Decor Ideas For Green
Chargers and Berry Garlands' in the Nicole Sutton reference style.

Style: 2x2 collage of 4 real article photos filling the whole pin, big cream
circular badge in the centre (thin gold rim, olive leaf sprigs on the sides)
holding "30" (crimson serif), "Christmas Table / Decor Ideas" (dark-green
bold serif) and the script line "for Green Chargers & Berry Garlands".
No year badge, no "Click for more", no footer strip.
Canvas 1024x1536. Photos downscaled only, never upscaled.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/christmas-table-decor-ideas")
OUT_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/christmas-table-decor-ideas-pins")

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SCRIPT = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")

W, H = 1024, 1536
CREAM = (247, 242, 231)      # badge fill
GOLD = (176, 141, 62)        # badge rim
GREEN = (45, 74, 18)         # title + script
CRIMSON = (168, 8, 32)       # the "30"
OLIVE = (92, 107, 47)        # leaf sprigs
OLIVE_DARK = (74, 88, 36)

# top-left, top-right, bottom-left, bottom-right
PHOTOS = [
    "christmas-table-decor-green-charger-red-napkin.jpg",   # current pin 3 photo
    "christmas-table-decor-gold-chargers-red-runner.jpg",   # gold chargers, red runner
    "christmas-table-decor-pinecone-garland-runner.jpg",    # pinecone garland runner
    "christmas-table-decor-eucalyptus-red-berries.jpg",     # red berries garland
]


def fit_font(path, text, start_size, max_width):
    size = start_size
    while size > 20:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= max_width:
            return f
        size -= 2
    return ImageFont.truetype(path, 20)


def cover_quadrant(im, qw=512, qh=768):
    """Center-crop to 2:3, resize to quadrant size (downscale only)."""
    w, h = im.size
    assert w >= qw, f"{im.size}: source narrower than quadrant"
    if w / h > qw / qh:
        nw = int(h * qw / qh)
        x0 = (w - nw) // 2
        im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w * qh / qw)
        y0 = (h - nh) // 2
        im = im.crop((0, y0, w, y0 + nh))
    return im.resize((qw, qh), Image.LANCZOS)


def leaf_polygon(cx, cy, length, width, angle_deg):
    """A pointed leaf (lens shape) centred at (cx, cy), pointing along angle."""
    a = math.radians(angle_deg)
    dx, dy = math.cos(a), math.sin(a)          # along leaf
    px, py = -dy, dx                          # across leaf
    tip1 = (cx + dx * length / 2, cy + dy * length / 2)
    tip2 = (cx - dx * length / 2, cy - dy * length / 2)
    s1 = (cx + px * width / 2, cy + py * width / 2)
    s2 = (cx - px * width / 2, cy - py * width / 2)
    return [tip1, s1, tip2, s2]


def draw_sprig(draw, cx, cy, length, mirror=False):
    """Olive sprig: a gently curved stem with 3 leaf pairs + a tip leaf.

    Drawn centred at (cx, cy), running roughly vertically; mirror flips it
    for the opposite side of the badge.
    """
    sign = -1 if mirror else 1
    # stem: slight curve, drawn as short segments
    pts = []
    for i in range(9):
        t = i / 8
        x = cx + sign * 14 * math.sin(t * math.pi * 0.7)
        y = cy - length / 2 + t * length
        pts.append((x, y))
    draw.line(pts, fill=OLIVE_DARK, width=4)
    # 3 leaf pairs along the stem, angled outward
    for i, t in enumerate((0.18, 0.5, 0.82)):
        y = cy - length / 2 + t * length
        x = cx + sign * 14 * math.sin(t * math.pi * 0.7)
        for side in (-1, 1):
            # leaves point outward-up on each side
            base_ang = -90 + side * sign * 50
            lx = x + side * sign * 16
            draw.polygon(
                leaf_polygon(lx, y, 64, 24, base_ang),
                fill=OLIVE,
            )
    # tip leaf at the top of the stem
    draw.polygon(
        leaf_polygon(pts[0][0], pts[0][1] - 18, 56, 22, -90),
        fill=OLIVE,
    )


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)

    canvas = Image.new("RGB", (W, H), "white")
    # thin white gutters between the four photos, like the reference pin
    GUT = 10
    qw, qh = (W - GUT) // 2, (H - GUT) // 2
    for i, photo in enumerate(PHOTOS):
        src = os.path.join(IMG_DIR, photo)
        im = Image.open(src).convert("RGB")
        print(f"quadrant {i}: {photo} {im.size}")
        q = cover_quadrant(im, qw, qh)
        canvas.paste(q, ((i % 2) * (qw + GUT), (i // 2) * (qh + GUT)))

    overlay = canvas.convert("RGBA")
    d = ImageDraw.Draw(overlay)

    # --- centre badge ---
    cx, cy, r = 512, 768, 340
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM + (255,),
              outline=GOLD + (255,), width=6)
    # thin inner olive ring for a finished edge
    d.ellipse([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14],
              outline=OLIVE + (255,), width=2)

    # leaf sprigs on the left and right edges of the badge
    draw_sprig(d, cx - r + 26, cy, 240, mirror=False)
    draw_sprig(d, cx + r - 26, cy, 240, mirror=True)

    # --- badge text, stacked and vertically centred ---
    f30 = fit_font(SERIF, "30", 210, 420)
    f_title = fit_font(SERIF, "Christmas Table", 130, 560)
    f_script = fit_font(SCRIPT, "for Green Chargers & Berry Garlands", 110, 540)

    lines = [
        ("30", f30, CRIMSON, 66),
        ("Christmas Table", f_title, GREEN, 8),
        ("Decor Ideas", f_title, GREEN, 26),
        ("for Green Chargers & Berry Garlands", f_script, GREEN, 0),
    ]
    # measure total height (bbox height per line + gaps)
    heights = []
    for text, font, _, gap in lines:
        bb = d.textbbox((0, 0), text, font=font)
        heights.append(bb[3] - bb[1])
    total = sum(heights) + sum(g for _, _, _, g in lines[:-1])
    y = cy - total // 2 - 30  # whole title block shifted a little upward
    for (text, font, color, gap), hgt in zip(lines, heights):
        tw = d.textlength(text, font=font)
        x = (W - tw) / 2
        d.text((x, y), text, font=font, fill=color + (255,))
        y += hgt + gap

    out_png = os.path.join(OUT_DIR, "christmas-table-decor-ideas-pin3-v2.png")
    overlay.convert("RGB").save(out_png)
    print(f"wrote {out_png}")
    out_jpg = os.path.join(PREVIEW_DIR, "pin3-v2.jpg")
    overlay.convert("RGB").save(out_jpg, quality=92)
    print(f"wrote {out_jpg}")


if __name__ == "__main__":
    main()
