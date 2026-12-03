#!/usr/bin/env python3
"""Build 3 scalloped-badge collage Pinterest pins for Cozy Nest:
'30 Garland on Mantle Ideas for a Warm, Festive Home' (publish Dec 4, 2026).

Style (Adil's reference pin, Dec 3, 2026 -- replaces the dark-green band
style): 2x2 collage of real article photos fills the whole 1024x1536 pin
with THIN WHITE GUTTERS (10px) between all photos. A LARGE WHITE
SCALLOPED BADGE sits in the centre, overlapping all four photos -- the
badge is a union of circles along an elliptical path (NOT a plain rounded
rectangle), white fill, THIN GOLD outline, soft drop shadow. Title inside
the badge: huge bold-serif number "30", thin gold rule, bold high-contrast
serif title words, Great Vibes script subtitle. Text must fit INSIDE the
badge with clear breathing room -- never touch the badge edges.

Photos are downscaled only, never upscaled: quadrants are 507x763, every
source here is >=575px wide.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/garland-on-mantle")
OUT_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/garland-on-mantle-pins")

SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SCRIPT = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")

W, H = 1024, 1536
GUT = 10
QW = (W - GUT) // 2          # 507
QH = (H - GUT) // 2          # 763
GOLD = (178, 143, 90)        # badge outline + rule under the number
INK = (18, 18, 18)           # badge text

# Badge geometry (centre, radii). Badge spans x 52..972, y 190..1050 --
# top photos peek above it, bottom photos fill below it, as in the reference.
BADGE_CX, BADGE_CY = 512, 620
BADGE_RX, BADGE_RY = 460, 430
INNER_W, INNER_H = 760, 730  # text must fit inside this box

PINS = [
    {
        "n": 1,
        "script_lines": ["for a Warm, Festive Home"],
        "photos": [
            "garland-on-mantle-classic-stockings-wreath.jpg",
            "garland-on-mantle-mixed-greenery-fairy-lights.jpg",
            "garland-on-mantle-cedar-red-stockings-candles.jpg",
            "garland-on-mantle-pine-pinecones-lights.jpg",
        ],
    },
    {
        "n": 2,
        "script_lines": ["Stockings & Lit Wreaths"],
        "photos": [
            "garland-on-mantle-berry-wreath-candlesticks.jpg",
            "garland-on-mantle-gold-red-stockings.jpg",
            "garland-on-mantle-knit-stockings-pine.jpg",
            "garland-on-mantle-wreath-garland-lanterns.jpg",
        ],
    },
    {
        "n": 3,
        "script_lines": ["Red & Gold Ornaments"],
        "photos": [
            "garland-on-mantle-ornament-garland-gold-mirror.jpg",
            "garland-on-mantle-red-bow-marble-mantel.jpg",
            "garland-on-mantle-red-velvet-stockings.jpg",
            "garland-on-mantle-pinecone-teal-ribbons.jpg",
        ],
    },
]

TITLE_LINES = ["Garland on", "Mantle Ideas"]
NUMBER = "30"


def cover(im, tw, th):
    """Scale to cover (tw, th), centre-crop the overflow (downscale only)."""
    w, h = im.size
    assert w >= tw, f"{im.size}: source narrower than quadrant {tw}"
    scale = max(tw / w, th / h)
    nw, nh = int(round(w * scale)), int(round(h * scale))
    im = im.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return im.crop((x0, y0, x0 + tw, y0 + th))


def badge_mask():
    """Scalloped badge shape: filled ellipse + filled circles centred on
    the ellipse perimeter (union => cloud/flower edge, ~23px scallops)."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([BADGE_CX - BADGE_RX, BADGE_CY - BADGE_RY,
               BADGE_CX + BADGE_RX, BADGE_CY + BADGE_RY], fill=255)
    n, r = 28, 66
    for i in range(n):
        th = 2 * math.pi * i / n
        x = BADGE_CX + BADGE_RX * math.cos(th)
        y = BADGE_CY + BADGE_RY * math.sin(th)
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return mask


def apply_badge(canvas):
    """Shadow, then thin gold outline, then white fill -- all from the mask."""
    mask = badge_mask()
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = mask.filter(ImageFilter.GaussianBlur(20))
    shadow.paste((0, 0, 0, 105), (0, 14), sh)
    canvas.alpha_composite(shadow)
    gold = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gold.paste(GOLD + (255,), (0, 0), mask.filter(ImageFilter.MaxFilter(13)))
    canvas.alpha_composite(gold)
    white = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    white.paste((255, 255, 255, 255), (0, 0), mask)
    canvas.alpha_composite(white)


def line_size(draw, text, font):
    b = draw.textbbox((0, 0), text, font=font)
    return b[2] - b[0], b[3] - b[1]


def badge_halfwidth(y):
    """Half-width of the badge ellipse at height y (scallop bumps ignored --
    conservative)."""
    dy = (y - BADGE_CY) / BADGE_RY
    if abs(dy) >= 1:
        return 0
    return BADGE_RX * math.sqrt(1 - dy * dy)


def fit_block(draw, script_lines):
    """Shrink number/title/script together until every line fits the badge
    width at its own height (the ellipse narrows toward top and bottom, so
    a line that fits at the middle can overflow near the top/bottom) and the
    whole block fits vertically inside the badge. Returns
    (num_font, title_font, script_font, total_height)."""
    num_s, tit_s, scr_s = 230, 132, 92
    while True:
        nf = ImageFont.truetype(SERIF, num_s)
        tf = ImageFont.truetype(SERIF, tit_s)
        sf = ImageFont.truetype(SCRIPT, scr_s)
        lines = [(NUMBER, nf)]
        lines += [(l, tf) for l in TITLE_LINES]
        lines += [(l, sf) for l in script_lines]
        heights = [line_size(draw, t, f)[1] for t, f in lines]
        widths = [line_size(draw, t, f)[0] for t, f in lines]
        total = heights[0] + 18 + 5 + 16
        total += sum(heights[1:1 + len(TITLE_LINES)]) + 12 * (len(TITLE_LINES) - 1)
        total += 16 + sum(heights[1 + len(TITLE_LINES):]) \
            + 10 * (len(script_lines) - 1)
        # y-centre of each line (block centred on the badge)
        top = BADGE_CY - total // 2
        y = top
        centres = [(widths[0], y + heights[0] // 2)]
        y += heights[0] + 18 + 5 + 16
        for i in range(len(TITLE_LINES)):
            centres.append((widths[1 + i], y + heights[1 + i] // 2))
            y += heights[1 + i] + 12
        y -= 12
        y += 16
        for i in range(len(script_lines)):
            idx = 1 + len(TITLE_LINES) + i
            centres.append((widths[idx], y + heights[idx] // 2))
            y += heights[idx] + 10
        ok = total <= 2 * BADGE_RY - 60
        for w, yc in centres:
            if w > 2 * badge_halfwidth(yc) - 80:
                ok = False
                break
        if ok:
            return nf, tf, sf, total
        num_s = int(num_s * 0.96)
        tit_s = int(tit_s * 0.96)
        scr_s = int(scr_s * 0.96)
        if num_s < 60:
            raise AssertionError("badge text will not fit inside the badge")


def draw_centered(draw, y, text, font, fill):
    """Draw one line centred at x=W/2 with its ink top exactly at y.
    PIL anchors text at the ascender top, so the glyph top sits b[1] below
    the passed y; compensating by -b[1] makes the returned height exact --
    without it, the gold rule after the number lands across the digits."""
    b = draw.textbbox((0, 0), text, font=font)
    tw = b[2] - b[0]
    draw.text(((W - tw) / 2 - b[0], y - b[1]), text, font=font, fill=fill)
    return b[3] - b[1]


def build(pin):
    canvas = Image.new("RGB", (W, H), "white")
    for i, fname in enumerate(pin["photos"]):
        im = Image.open(os.path.join(IMG_DIR, fname)).convert("RGB")
        print(f"pin{pin['n']} quadrant {i + 1}: {fname} {im.size}")
        q = cover(im, QW, QH)
        q = q.filter(ImageFilter.UnsharpMask(radius=2, percent=55, threshold=3))
        x = (i % 2) * (QW + GUT)
        y = 0 if i < 2 else QH + GUT
        canvas.paste(q, (x, y))
    canvas = canvas.convert("RGBA")
    apply_badge(canvas)

    # --- badge text, sized to fit the inner box, centred on the badge ---
    probe = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    nf, tf, sf, total = fit_block(probe, pin["script_lines"])

    draw = ImageDraw.Draw(canvas)
    y = BADGE_CY - total // 2
    y += draw_centered(draw, y, NUMBER, nf, INK)
    y += 18
    draw.rectangle([W // 2 - 200, y, W // 2 + 200, y + 5], fill=GOLD)
    y += 5 + 16
    for line in TITLE_LINES:
        y += draw_centered(draw, y, line, tf, INK)
        y += 12
    y -= 12
    y += 16
    for line in pin["script_lines"]:
        y += draw_centered(draw, y, line, sf, INK)
        y += 10
    print(f"pin{pin['n']}: number={nf.size}px title={tf.size}px "
          f"script={sf.size}px block={total}px (inner {INNER_W}x{INNER_H})")
    return canvas.convert("RGB")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    for pin in PINS:
        img = build(pin)
        png = os.path.join(OUT_DIR, f"garland-on-mantle-pin{pin['n']}.png")
        jpg = os.path.join(PREVIEW_DIR, f"pin{pin['n']}.jpg")
        img.save(png)
        img.save(jpg, quality=92)
        print(f"pin{pin['n']}: {img.size} -> {png} + {jpg}")


if __name__ == "__main__":
    main()
