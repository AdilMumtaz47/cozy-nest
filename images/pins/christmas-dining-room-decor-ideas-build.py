#!/usr/bin/env python3
"""Rebuild christmas-dining-room-decor-ideas pins v2 — MOROCCAN BADGE COLLAGE style.

Overwrites the v1 List Preview build.
Style (from Adil's favourite reference, the "24 Moroccan Themed Bedroom Ideas" pin):
  - 2x2 collage of 4 different real article photos filling the whole 1024x1536 pin
  - White ornamental scalloped/quatrefoil centre badge overlapping the middle,
    white fill, thin gold outline, small gold star accents
  - Inside badge, top to bottom: big black number "30"; bold black condensed
    caps title over 3 lines; small gold script subtitle; small gold
    "Click for more" button
  - Gold footer strip at the very bottom with "Cozy Nest" in small dark caps
  - No year badge anywhere.
Fonts: Anton (condensed caps), GreatVibes (script), DejaVuSerif-Bold (small caps).
Outputs: PNG masters in images/pins/ + JPG q92 previews in ~/workspace/your_files/.
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

BASE = os.path.expanduser("~/workspace/pinterest-blog")
IMG_DIR = os.path.join(BASE, "images/christmas-dining-room-decor-ideas")
PIN_DIR = os.path.join(BASE, "images/pins")
PREVIEW_DIR = os.path.expanduser("~/workspace/your_files/christmas-dining-room-decor-ideas-pins")
FONT_DIR = os.path.join(BASE, "fonts")

W, H = 1024, 1536
TILE_W, TILE_H = 512, 768
FOOTER_H = 40
GOLD = (201, 162, 39)          # badge outline / accents
GOLD_BTN = (212, 168, 46)      # button fill
GOLD_FOOTER = (217, 166, 46)   # footer strip
GOLD_DARK = (138, 109, 27)     # script subtitle
BLACK = (20, 20, 20)
DARK_BTN_TEXT = (40, 30, 0)

ANTON = os.path.join(FONT_DIR, "Anton-Regular.ttf")
SCRIPT = os.path.join(FONT_DIR, "GreatVibes-Regular.ttf")
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

PINS = {
    1: {
        "photos": [
            "christmas-dining-room-decor-ideas-long-wooden-table-greenery-runner.jpg",
            "christmas-dining-room-decor-ideas-candlelit-table-wine-glasses-tree.jpg",
            "christmas-dining-room-decor-ideas-grand-table-greenery-chandelier.jpg",
            "christmas-dining-room-decor-ideas-fireplace-wreath-christmas-tree.jpg",
        ],
        "subtitle": "for a Warm, Festive Gathering",
    },
    2: {
        "photos": [
            "christmas-dining-room-decor-ideas-candlelit-table-christmas-tree.jpg",
            "christmas-dining-room-decor-ideas-bright-table-chair-bows.jpg",
            "christmas-dining-room-decor-ideas-formal-table-velvet-tablecloth.jpg",
            "christmas-dining-room-decor-ideas-chandelier-greenery-ornaments.jpg",
        ],
        "subtitle": "Candlelight, Chair Bows & Velvet",
    },
    3: {
        "photos": [
            "christmas-dining-room-decor-ideas-lavish-table-red-runner-candles.jpg",
            "christmas-dining-room-decor-ideas-plaid-place-settings-greenery.jpg",
            "christmas-dining-room-decor-ideas-rustic-farmhouse-table-linen-runner.jpg",
            "christmas-dining-room-decor-ideas-farmhouse-nook-checkered-placemats.jpg",
        ],
        "subtitle": "Red Runners, Plaid & Farmhouse Charm",
    },
}

TITLE_LINES = ["CHRISTMAS", "DINING ROOM", "DECOR IDEAS"]


def cover_tile(path):
    """Centre-crop to 512x768 aspect, downscale only (never upscale)."""
    im = Image.open(path).convert("RGB")
    w, h = im.size
    s = max(TILE_W / w, TILE_H / h)
    im = im.resize((int(w * s + 0.5), int(h * s + 0.5)), Image.LANCZOS)
    x = (im.width - TILE_W) // 2
    y = (im.height - TILE_H) // 2
    return im.crop((x, y, x + TILE_W, y + TILE_H))


def star4(draw, cx, cy, r, fill):
    """Four-point sparkle star."""
    p = r
    q = int(r * 0.28)
    pts = [(cx, cy - p), (cx + q, cy - q), (cx + p, cy),
           (cx + q, cy + q), (cx, cy + p), (cx - q, cy + q),
           (cx - p, cy), (cx - q, cy - q)]
    draw.polygon(pts, fill=fill)


def badge_shape(draw, inset, fill):
    """Scalloped/quatrefoil badge: rounded rect + 4 lobe ellipses.
    inset shrinks the whole shape toward its centre (512, 770)."""
    cx, cy = 512, 770
    # base rounded rect
    x0, y0, x1, y1 = 210 + inset, 470 + inset, 814 - inset, 1070 - inset
    draw.rounded_rectangle([x0, y0, x1, y1], radius=100, fill=fill)
    # top / bottom lobes (bulge out vertically)
    draw.ellipse([cx - 150 + inset, y0 - 60 + inset, cx + 150 - inset, y0 + 60 - inset], fill=fill)
    draw.ellipse([cx - 150 + inset, y1 - 60 + inset, cx + 150 - inset, y1 + 60 - inset], fill=fill)
    # left / right lobes (bulge out horizontally)
    draw.ellipse([x0 - 60 + inset, cy - 150 + inset, x0 + 60 - inset, cy + 150 - inset], fill=fill)
    draw.ellipse([x1 - 60 + inset, cy - 150 + inset, x1 + 60 - inset, cy + 150 - inset], fill=fill)


def fit_font(path, text, start_size, max_width, min_size=20):
    size = start_size
    while size > min_size:
        f = ImageFont.truetype(path, size)
        if f.getlength(text) <= max_width:
            return f
        size -= 2
    return ImageFont.truetype(path, min_size)


def draw_centered(draw, cx, y, text, font, fill):
    w = font.getlength(text)
    draw.text((cx - w / 2, y), text, font=font, fill=fill)


def draw_tracked(draw, text, font, fill, cy, tracking=8):
    """Draw centred text with letter tracking, vertically centred on cy."""
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = 512 - total / 2
    ascent, descent = font.getmetrics()
    y = cy - (ascent + descent) / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + tracking


def build_pin(n, spec):
    pin = Image.new("RGB", (W, H), "white")
    # 2x2 collage
    for i, fname in enumerate(spec["photos"]):
        tile = cover_tile(os.path.join(IMG_DIR, fname))
        pin.paste(tile, ((i % 2) * TILE_W, (i // 2) * TILE_H))

    # --- badge layer (shadow + gold rim + white fill) ---
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # soft drop shadow
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    badge_shape(ds, 0, (0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    layer.alpha_composite(shadow)
    # gold rim, then white fill inset by 10px
    badge_shape(d, 0, GOLD + (255,))
    badge_shape(d, 10, (255, 255, 255, 255))
    # thin gold inner border
    d.rounded_rectangle([238, 500, 786, 1040], radius=70, outline=GOLD + (255,), width=3)
    pin = Image.alpha_composite(pin.convert("RGBA"), layer)
    d = ImageDraw.Draw(pin)

    # gold star accents: top/bottom lobe tips, flanking the number
    star4(d, 512, 428, 16, GOLD)
    star4(d, 512, 1112, 16, GOLD)
    star4(d, 300, 585, 13, GOLD)
    star4(d, 724, 585, 13, GOLD)

    # big number "30"
    num_font = ImageFont.truetype(ANTON, 150)
    draw_centered(d, 512, 505, "30", num_font, BLACK)

    # title, 3 lines, Anton, fit to 540px
    y = 668
    for line in TITLE_LINES:
        f = fit_font(ANTON, line, 78, 540)
        draw_centered(d, 512, y, line, f, BLACK)
        y += 74

    # small gold rule + script subtitle
    d.line([(432, 905), (592, 905)], fill=GOLD, width=3)
    star4(d, 512, 905, 9, GOLD)
    script_font = fit_font(SCRIPT, spec["subtitle"], 58, 520)
    draw_centered(d, 512, 922, spec["subtitle"], script_font, GOLD_DARK)

    # gold "Click for more" button
    btn_font = ImageFont.truetype(SERIF_B, 29)
    btn_text = "Click for more"
    bw = int(btn_font.getlength(btn_text)) + 56
    bx0, by0 = 512 - bw // 2, 990
    bx1, by1 = 512 + bw // 2, 990 + 58
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=8, fill=GOLD_BTN,
                        outline=(120, 90, 10), width=2)
    draw_centered(d, 512, by0 + 12, btn_text, btn_font, DARK_BTN_TEXT)

    # --- gold footer strip ---
    d.rectangle([0, H - FOOTER_H, W, H], fill=GOLD_FOOTER)
    foot_font = ImageFont.truetype(SERIF_B, 24)
    draw_tracked(d, "COZY NEST", foot_font, (40, 30, 0), H - FOOTER_H // 2, tracking=7)

    return pin.convert("RGB")


def main():
    os.makedirs(PIN_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    for n, spec in PINS.items():
        assert len(set(spec["photos"])) == 4, f"pin {n}: tiles must differ"
        pin = build_pin(n, spec)
        assert pin.size == (W, H)
        png_path = os.path.join(PIN_DIR, f"christmas-dining-room-decor-ideas-pin{n}.png")
        jpg_path = os.path.join(PREVIEW_DIR, f"pin{n}.jpg")
        pin.save(png_path)
        pin.save(jpg_path, quality=92)
        print(f"pin{n}: {png_path} + {jpg_path}")
    all_photos = [p for s in PINS.values() for p in s["photos"]]
    assert len(set(all_photos)) == 12, "12 distinct photos required across pins"
    print("OK: 12 distinct photos, 3 pins built")


if __name__ == "__main__":
    main()
