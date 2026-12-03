#!/usr/bin/env python3
"""Build ONE test pin (pin 1 only) for DIY Wood Tree Collar, copying Adil's
reference pin exactly -- single background photo, scalloped badge, and the
reference title structure. Pins 2-3 and the garland pins are NOT built here;
they follow only if Adil approves this one.

Reference (Adil, Dec 3, 2026 -- 'just as it is, nothing change'):
- BACKGROUND: ONE single real article photo, full-bleed 1024x1536. No
  collage, no gutters. Photo: natural-tapered-slat (lit tree at top, wooden
  tapered-slat collar at bottom). Centre-cropped to 1024x1536 so the tree
  shows at the top and the collar at the bottom; the badge covers the middle.
- BADGE: white scalloped badge -- union of circles along an elliptical path
  (NOT a plain rounded rectangle), thin gold outline, soft drop shadow.
  Sized like the reference: ~85% of pin width, ~60% of pin height,
  centred, so the photo is clearly visible on ALL FOUR SIDES. The rejected
  rebuild's badge was ~96% wide and swallowed the photo; this one is
  narrower on purpose. NOTE: the scallop circles stick out ~66px past the
  ellipse, so the ellipse radii are (435-66, 461-66) = (369, 395) -- the
  badge's EXTREME extent is what hits 85% x 60%.
- TITLE (reference structure, top to bottom):
  1. "30" -- big high-contrast serif, black.
  2. Thin gold rule, ~55% of badge width.
  3. "Beautiful" -- LARGE script word (GreatVibes), second-biggest element.
  4. "DIY Wood" / "Tree Collar" / "Ideas" -- bold high-contrast serif,
     3 lines (fix Dec 3: the 2-line version came out small and left a big
     empty patch at the bottom of the badge; the reference's serif lines are
     nearly as tall as the number). "Tree Collar" is the longest line -- fit
     it first at up to 110px in the condensed black cut, other lines same size.
  5. "for a Rustic Christmas" -- SMALL script (GreatVibes).
  The whole text block is re-centred vertically inside the badge (fix Dec 3)
  so the white space above the number and below the subtitle is balanced.
  The small script shrinks on its own if the badge's narrowing bottom
  demands it -- it never drags the serif title down with it.
  Nothing touches the badge edges.

Fonts: Playfair Display is NOT installed on this machine, so Noto Serif
Display Black is used for the number (as in the previous build). The three
serif title lines use Noto Serif Display Condensed Black: "Tree Collar" is
11 characters and cannot fit the badge at a reference-like size in the
regular cut (579px wide at 110px condensed vs ~618px available at its
height), so the condensed cut is what keeps the serif lines bold and
prominent instead of shrinking them to a footnote. Same family, same
high-contrast look.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/diy-tree-collar-wood")
OUT_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/diy-tree-collar-wood-pins")

SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SERIF_COND = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-CondensedBlack.ttf"
SCRIPT = os.path.join(BASE, "fonts/GreatVibes-Regular.ttf")

W, H = 1024, 1536
GOLD = (178, 143, 90)        # badge outline + rule under the number
INK = (18, 18, 18)           # badge text

# Badge geometry -- EXTREME extent 870 x 922 (85% x 60% of the pin).
BADGE_CX, BADGE_CY = 512, 768
SCALLOP_R = 66
BADGE_RX, BADGE_RY = 435 - SCALLOP_R, 461 - SCALLOP_R   # 369, 395

PHOTO = "diy-tree-collar-wood-natural-tapered-slat.jpg"
NUMBER = "30"
SCRIPT_BIG = "Beautiful"
TITLE_LINES = ["DIY Wood", "Tree Collar", "Ideas"]
SCRIPT_SMALL = "for a Rustic Christmas"

# Gaps between stack elements (px).
GAP_NUM_RULE = 14
GAP_RULE_BIG = 14
GAP_BIG_TITLE = 10
GAP_TITLE_TITLE = 6
GAP_TITLE_SMALL = 12
RULE_W = 480                 # ~55% of badge width
RULE_H = 5
# Badge interior (ellipse) vertical extent: 373..1163. The text block is
# centred on the badge centre (768); SIDE_MARGIN is measured against the
# ellipse, and the scallops bulge ~66px past it, so 50px still leaves the
# text well inside the visible badge edge.
SIDE_MARGIN = 50
TOP_MARGIN = 20              # text keeps this far inside the ellipse top
BOTTOM_MARGIN = 20           # ... and inside the ellipse bottom
NUM_SIZE = 230               # number and big script stay fixed
BIG_SIZE = 150


def cover_single(im):
    """Crop the 1024x1365 photo to the 1024x1536 pin aspect (centre crop on
    width only, so the tree stays at the top and the collar at the bottom),
    then resize to the pin size."""
    w, h = im.size
    target_w = int(round(h * W / H))      # 910
    x0 = (w - target_w) // 2
    im = im.crop((x0, 0, x0 + target_w, h))
    return im.resize((W, H), Image.LANCZOS)


def badge_mask():
    """Scalloped badge: filled ellipse + filled circles centred on the
    ellipse perimeter (union => cloud/flower edge)."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([BADGE_CX - BADGE_RX, BADGE_CY - BADGE_RY,
               BADGE_CX + BADGE_RX, BADGE_CY + BADGE_RY], fill=255)
    n = 28
    for i in range(n):
        th = 2 * math.pi * i / n
        x = BADGE_CX + BADGE_RX * math.cos(th)
        y = BADGE_CY + BADGE_RY * math.sin(th)
        d.ellipse([x - SCALLOP_R, y - SCALLOP_R,
                   x + SCALLOP_R, y + SCALLOP_R], fill=255)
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


def layout_for(draw, tit_s, sml_s):
    """Lay the stack out at the given title / small-script sizes (number and
    big script are fixed), centred vertically on the badge centre.
    Returns (total_height, top_y, lines) where lines is a list of
    (text, width, height, centre_y)."""
    nf = ImageFont.truetype(SERIF, NUM_SIZE)
    bf = ImageFont.truetype(SCRIPT, BIG_SIZE)
    tf = ImageFont.truetype(SERIF_COND, tit_s)
    sf = ImageFont.truetype(SCRIPT, sml_s)
    lines = [(NUMBER, nf), (SCRIPT_BIG, bf)]
    lines += [(l, tf) for l in TITLE_LINES]
    lines.append((SCRIPT_SMALL, sf))
    heights = [line_size(draw, t, f)[1] for t, f in lines]
    widths = [line_size(draw, t, f)[0] for t, f in lines]
    gaps = [GAP_NUM_RULE + RULE_H + GAP_RULE_BIG, GAP_BIG_TITLE,
            GAP_TITLE_TITLE, GAP_TITLE_TITLE, GAP_TITLE_SMALL]
    total = sum(heights) + sum(gaps)
    top = BADGE_CY - total // 2
    y = top
    out = []
    for i, (wdt, hgt) in enumerate(zip(widths, heights)):
        out.append((lines[i][0], wdt, hgt, y + hgt // 2))
        y += hgt
        if i < len(gaps):
            y += gaps[i]
    return total, top, out


def fit_stack(draw):
    """Fit the serif title first (largest size up to 110px that fits its own
    width -- "Tree Collar" is the longest line), then the small script on
    its own (it shrinks alone; it never drags the title down). The block is
    centred vertically inside the badge, so the white space above the number
    and below the subtitle is balanced. Returns (num_font, big_font,
    title_font, small_font, total_height, top_y, line_metrics)."""
    for tit_s in range(110, 94, -1):
        for sml_s in range(65, 44, -1):
            total, top, metrics = layout_for(draw, tit_s, sml_s)
            if top < BADGE_CY - BADGE_RY + TOP_MARGIN:
                continue
            if top + total > BADGE_CY + BADGE_RY - BOTTOM_MARGIN:
                continue
            ok = True
            for _text, wdt, _hgt, yc in metrics:
                if wdt > 2 * badge_halfwidth(yc) - SIDE_MARGIN:
                    ok = False
                    break
            if ok:
                nf = ImageFont.truetype(SERIF, NUM_SIZE)
                bf = ImageFont.truetype(SCRIPT, BIG_SIZE)
                tf = ImageFont.truetype(SERIF_COND, tit_s)
                sf = ImageFont.truetype(SCRIPT, sml_s)
                return nf, bf, tf, sf, total, top, metrics
    raise AssertionError("badge text will not fit inside the badge")


def draw_centered(draw, y, text, font, fill):
    """Draw one line centred at x=W/2 with its ink top exactly at y.
    PIL anchors text at the ascender top, so the glyph top sits b[1] below
    the passed y; compensating by -b[1] makes the returned height exact."""
    b = draw.textbbox((0, 0), text, font=font)
    tw = b[2] - b[0]
    draw.text(((W - tw) / 2 - b[0], y - b[1]), text, font=font, fill=fill)
    return b[3] - b[1]


def build():
    im = Image.open(os.path.join(IMG_DIR, PHOTO)).convert("RGB")
    print(f"background: {PHOTO} {im.size}")
    canvas = cover_single(im)
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=2, percent=55,
                                                   threshold=3))
    canvas = canvas.convert("RGBA")
    apply_badge(canvas)

    probe = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    nf, bf, tf, sf, total, top, metrics = fit_stack(probe)
    for text, wdt, hgt, yc in metrics:
        avail = int(2 * badge_halfwidth(yc) - SIDE_MARGIN)
        print(f"  line {text!r}: width {wdt}px (avail {avail}px at y={yc}), "
              f"height {hgt}px")

    draw = ImageDraw.Draw(canvas)
    y = top
    y += draw_centered(draw, y, NUMBER, nf, INK)
    y += GAP_NUM_RULE
    draw.rectangle([W // 2 - RULE_W // 2, y,
                    W // 2 + RULE_W // 2, y + RULE_H], fill=GOLD)
    y += RULE_H + GAP_RULE_BIG
    y += draw_centered(draw, y, SCRIPT_BIG, bf, INK)
    y += GAP_BIG_TITLE
    for line in TITLE_LINES:
        y += draw_centered(draw, y, line, tf, INK)
        y += GAP_TITLE_TITLE
    y -= GAP_TITLE_TITLE
    y += GAP_TITLE_SMALL
    y += draw_centered(draw, y, SCRIPT_SMALL, sf, INK)
    print(f"pin1: number={nf.size}px script-big={bf.size}px "
          f"title={tf.size}px script-small={sf.size}px block={total}px "
          f"(top {top}, bottom {top + total})")
    return canvas.convert("RGB")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    img = build()
    png = os.path.join(OUT_DIR, "diy-tree-collar-wood-pin1.png")
    jpg = os.path.join(PREVIEW_DIR, "pin1.jpg")
    img.save(png)
    img.save(jpg, quality=92)
    print(f"pin1: {img.size} -> {png} + {jpg}")


if __name__ == "__main__":
    main()
