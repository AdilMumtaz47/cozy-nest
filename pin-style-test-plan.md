# Pin Style Test Plan — Cozy Nest

Prepared Nov 27, 2026. Adil's ask: "see the way people are making thumbnails for their pins and bring some good ideas so I can choose easily — every group of pins in a different style of thumbnail so we can test which kind of thumbnail attracts more."

## The 6 styles

**Control — Friend's Style (already in use, Cozy Christmas, Nov 28).**
Big number on top flanked by leaf sprigs, script + bold condensed text over a warm room photo, year badge where sensible. The @IndoorDecorHub / Decor Canvas style Adil chose Nov 27. This is the benchmark the new styles must beat.

**1. Photo-Only Editorial** — no text on the image at all; one beautiful sharp photo fills the frame. Different because the photo is the entire pitch. Should work best when the photo itself is the scroll-stopper (a stunning table/room). Sample: `photo-only-editorial` (base: dinner-served-candlelight).

**2. Solid Top Text Band** — a solid deep-green band across the top ~30% carries the headline in bold white serif; the photo fills the bottom ~70% clean. Different because readability is decoupled from the photo — text never fights the image. Should work best for busy photos and small screens. Sample: `top-text-band` (base: red-green-gold centerpiece, idea #1).

**3. Collage Grid** — four different photos in a 2×2 grid with a slim cream title band across the centre. Different because it previews the *variety* inside the listicle instead of one hero shot. Should work best for listicles where several ideas are equally strong. Sample: `collage-grid` (bases: dinner-served-candlelight, red-plaid-runner-floral-plates, poinsettia-lantern-white-table, white-cloth-red-goblets).

**4. Text-Over-Photo** — one single photo filling the whole pin as the background, title laid directly over it, big and filling the image — like the friend's pin (big number on top, script + bold text over the photo, soft cream glow behind the text for readability). Title font is **RED** (deep crimson, Adil's call Nov 27: "make the font in red color rest is absouluty stunning ok"). No bands, no panels, no sprigs, no year badge. Renamed from Centre Panel on Adil's feedback (Nov 27: "not ok i want single image in the background and filled the image with the titile like the image i gave you the refrance of my friends pin") — the solid cream band was the problem. Same photo, same words as the Centre Panel sample. Sample: `text-over-photo` (base: bright-white-woven-placemats).

**5. List Preview** — plain warm-cream background, one small framed photo on top, headline + a numbered list of 4 real idea names from the article. Different because it delivers usable value *inside* the pin — a mini-preview, not just a cover. Should work best for planners/savers. Sample: `list-preview` (photo: red-velvet-napkin-gold-charger, idea #6; ideas #6, #1, #8, #10, verbatim headings).

All 5 samples use the SAME pin text (the exact article title, "30 Christmas Table Ideas for a Festive Dinner") and NO year on the image, so only the design varies. All are 1024×1536, real photos from the christmas-table article, verified (spelling, cut-off, watermark, people, sharpness). PNG masters: `images/pins/style-test/`; JPG q92 previews: `~/workspace/your_files/pin-style-test/`.

## Rotation — which group gets which style

One style per pin group (all 3 pins of a group share the style; the 3 angles/texts from each group's brief stay, only the design changes). Everything else stays constant: same 3 daily slots (5 AM / 11 AM / 5 PM PKT), same board practice, same description style.

| Date | Group (article) | Style |
|---|---|---|
| Nov 28 | Cozy Christmas | Control (friend's style) — done |
| Nov 29 | Christmas Table | **Collage Grid** — Adil's pick (Nov 27, "both are nice") — 3 pins built, Collage Grid style, verified |
| Nov 30 | christmas-table-decor-ideas | **Text-Over-Photo** — Adil's other pick (Nov 27, "both are nice"); remade Nov 27 on his feedback (band rejected — title overlaid directly on the single photo, like the friend's pin) |
| Nov 30 | christmas-living-room | **Center Label** (cream ornamental label on the photo, Bambrise sample "Living Room Ideas for More Warmth") — replaces Top Text Band, per Adil's Nov 28 samples |
| Dec 1 | doorway-garland | **Big Number + Ribbon** (like the "8 Floor Lamp Ideas" sample) — FIRST by GSC, 61 impressions Nov 28 |
| Dec 1 | diy-tree-collar | **Big Bold Title Filling the Frame** (like the "15 Warm Farmhouse Living Room Ideas" sample — Adil's favourite, Nov 28; huge bold condensed title over the photo) — SECOND by GSC, 18 impressions Nov 28 |
| Dec 2 | boho-living-room | **Big Serif Title Over Photo** (like the "Fall Decorations 2026" sample) — REBUILT Nov 28: Adil rejected the photo-only versions ("no title on it why i never asked for plain images"). **Photo-Only Editorial is DEAD — every pin carries a title, never use plain pins again.** |
| Dec 2 | christmas-dining-room-decor-ideas | **Collage + Scalloped Badge** (like the "24 Moroccan Themed Bedroom Ideas" sample — Adil's favourite, Nov 28; 4-photo collage + white scalloped centre badge + "Click for more" button + "Cozy Nest" footer strip) — replaces List Preview, moved from Dec 1 by the GSC re-order |

**GSC re-order (Adil, Nov 28, ~14:46 PKT): "see again google console and see which keyword of artical getting impression move that first than rest of each".** Fresh 24h check Nov 28, ~2:51 PM PKT (period Nov 27 1 PM – Nov 28 12 PM): 87 impressions, 2 clicks. Doorway Garland 61 impressions / 1 click (pos 9.4), DIY Tree Collar 18 / 1 click (pos 8.4), Cozy Christmas 6 / 0 (pos 8.0, already pinned Nov 28), Afrohemian 1 (pos 5.0), Valentine Mantel 1 (pos 11.0). Top queries: "christmas tree collar ideas" 5 (pos 7.6), "hallway garland ideas" 5 (pos 7.6), "entryway garland ideas" 3 (pos 4.7). Queue now follows impression order: Doorway Garland first, DIY Tree Collar second; Afrohemian + Valentine Mantel are next in line by impressions (1 each) after the Dec 2 groups, unless Adil says otherwise.

Final assignments set Nov 27 by Adil's picks (Collage Grid + Bottom Panel, now Text-Over-Photo) and the parent agent's expert call: the two table articles are near-identical topics on consecutive days, so the Collage Grid vs Text-Over-Photo pair is the cleanest style comparison in the whole test. The remaining three styles fill the Nov 30 / Dec 1 groups in the default order.

## Adil's sample styles (Nov 28, 2026 — 16 screenshots, use in upcoming pins)

Adil sent a batch of Pinterest pin screenshots as the style reference for upcoming groups ("these are the sample use them in upcoming pins and create images accordingly"). Grouped into families — several overlap the test styles above, these are the concrete references:

1. **Big Number + Ribbon** — big number on top, script/bold title, ribbon line underneath ("56 Christmas Coffee Table Decor", "8 Floor Lamp Ideas", "15 Farmhouse Living Room Ideas").
2. **Circle Badge** — large circular/oval badge with number + title centred over the photo ("19 Conversation-Friendly Seating Ideas", "40 Easy Home Decorating & Simple Hacks", ribbon at the bottom on the 40 one).
3. **Center Label** — cream ornamental label/badge in the middle of the photo ("Fall Indoor Decorations Ideas", "Living Room Ideas for More Warmth").
4. **Script Title Over Photo** — large script/serif title laid directly on the photo ("Cozy Wall Decor Ideas", "Cozy Living Room Ideas on a Budget", "Small Space Decor Ideas big on style").
5. **Big Serif Title Over Photo** — bold serif title across the top of the photo ("Fall Decorations 2026").
6. **Collage + Center Label** — grid of photos with a title label in the centre ("Winter Favourites", "21 Stunning Cozy Living Room Ideas", "23 Stunning Cozy Living Room Ideas").
7. **Scalloped Badge Over Collage** — white scalloped/cloud badge with the title over a photo collage ("10 Beautiful Living Room Decor Ideas").
8. **Step-by-Step Collage** — hero photo + numbered step photos ("DIY Christmas Table Centerpiece").
9. **Clean Photo, No Text** — full photo, no overlay at all ("Luxury Fall Entryway Decor Ideas").

**Rule still stands (Adil, Nov 27): pin images are built ON the day of posting, never pre-pulled.** These samples set the STYLE for each upcoming group; the images themselves get finalised on Nov 30 / Dec 1 / Dec 2 as the day comes. **OVERRIDE (Adil, Nov 28, ~14:55 PKT): "start desiging images so i see them and you schdule them for upcoming days" — he now wants the images designed in advance so he can see and approve them first, then they get scheduled. A build run for Nov 30 + Dec 1 + Dec 2 (15 pins) started Nov 28 afternoon; scheduling happens only after his approval of the images.** Source screenshots: `~/workspace/user/media_library/image/image-69fa128a.png`, `image-7f71ca1d.png`, `image-f69dbe14.png`, `image-5473b7d3.png`, `image-2e600cc8.png`, `image-57df6d2b.png`, `image-695f2fea.png`, `image-58b9e4a1.png`, `image-cbcba81d.png`, `image-cd7e2d63.png`, `image-238475dc.png`, `image-245ccfdf.png`, `image-86778695.png`, `image-520bff91.png`, `image-49ebd018.png`, `image-9f53986f.png`.

## How to measure (and how honest the read is)

Per pin, record from Pinterest Analytics: impressions, outbound clicks, saves, plus CTR (clicks ÷ impressions) and save rate (saves ÷ impressions). Record in a tracking table: style, article, pin #, post date/time, impressions, clicks, saves.

- **First read: 2 weeks after posting** — early and directional only.
- **Verdict: 6–8 weeks** — Pinterest distribution typically builds over the first 90 days; viral pins peak 6–12 months after posting. Do not crown a winner at week 2.
- **Winner =** the best outbound-click rate + save rate across its 3 pins (not raw totals — later groups post into different seasonal demand).
- **Honest limits (tell Adil plainly):** this is directional, NOT a clean A/B test. Topics differ between groups (a Christmas table and a boho living room attract different audiences); the control carries a year badge while the 5 samples do not; the 3 pins in a group share a style but have different angles/photos. A style that wins here is "worth making the default", not proven better in isolation. If the winner and runner-up are close, re-test them head-to-head on two similar topics.

## What happens after

- Winner becomes the default style for later groups; the runner-up stays as the alternate.
- If a style clearly flops (bottom of the table on both clicks and saves), drop it.
- Keep 3 fresh designs per article (different images/angles) — fresh pins drive 90%+ of site traffic; never re-pin the same image.

## Styles considered and NOT tested (and why)

- **Before/After split** — needs a genuine makeover; faking one from listicle stock photos would break the site's real-photos rule. Only if a real before/after article exists.
- **Video pins** — a format change, not a thumbnail style; test separately if video capacity exists (vendor claims ~2× engagement, no published methodology — treat as directional).
- **"X Ways to Y" headlines / Single-Promise Hero** — copy formulas, not layouts; they look identical to the control once placed. Test as headline variants inside a style, not as styles.

## Research behind this (2026, sources)

- GenSumo 148k-pin dataset (2025–early 2026): text overlay (5–8 words) vs image-only = **2.1× outbound clicks overall, 1.6× in home decor**; 2:3 vertical = +45% impressions vs square; light/warm backgrounds = +38% saves vs dark; infographic/text-heavy pins = +22% saves, +28% clicks. https://gensumo.com/research/pinterest-pin-design-report/
- Fresh pins (new image + layout + overlay) drive 90%+ of creator-site traffic (Tailwind 1.2M-pin benchmark). 3–5 visually distinct designs per article.
- Text: 5–8 words, bold/semi-bold, headline 60–72pt equivalent; 15+ words = 29% lower close-up rate; script only for accent words. Contrast ≥ 4.5:1. Keep overlay out of the bottom edge (Direct Links CTA). No thick black/white borders (−9% impressions).
- Judge slowly: distribution builds over 90 days; ~20% of pins show no distribution in week 1; test needs 6–8 weeks minimum (84Pins CTR benchmarks, July 2026).
- Research method note: no live Pinterest browser was available for this pass — findings come from text web search and fetched pages (PinsRank, PinAutopilot, PostEverywhere, GenSumo, 84Pins). The friend's exact pin layout could not be independently verified from text (Pinterest profile returned 403); it rests on the Nov 27 brief + Adil's screenshot. A live-browser look at @IndoorDecorHub pins is still worth doing once to lock the control spec.
