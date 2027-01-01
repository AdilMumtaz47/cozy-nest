#!/usr/bin/env python3
"""Static-site builder for the Pinterest home-decor blog (Cozy Nest)."""
import hashlib
import html
import json
import os
import re
import sys
import urllib.parse
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
POSTS_DIR = os.path.join(ROOT, "content", "posts")
PAGES_DIR = os.path.join(ROOT, "content", "pages")
SITE_NAME = "Cozy Nest"
SITE_URL = "https://www.cozynesthomeideas.com"
SITE_DESC = "Home decor inspiration, room ideas, seasonal looks and cozy corners, one list at a time."
HOME_TITLE = "Cozy Nest, Cozy Home Decor Ideas for Every Room"
HOME_DESC = "Explore cozy home decor ideas for bedrooms, living rooms, kitchens and small spaces, with seasonal styling and warm corners you can copy at home."
# Seasonal featured article for the homepage hero (build_home): the best
# article for the current season sits at the top of the site when it opens,
# not just the newest one. Rotate with the season — New Year from
# Dec 26, 2026 with "new-year-living-room-decor-ideas", then mid-January
# 2027 to "winter-home", then late January 2027 to
# "valentine-mantel-decor" for Valentine's Day. build_home falls back to
# articles[0] if no article matches, so a typo here never breaks the homepage.
FEATURED_SLUG = "new-year-living-room-decor-ideas"
LOGO_URL = "/images/logo.jpg"
PINTEREST_URL = "https://www.pinterest.com/cozynestbysayed/"
ORG_ID = SITE_URL + "/#organization"
WEBSITE_ID = SITE_URL + "/#website"
# Pinterest domain verification (website claim, Nov 25, 2026) — must stay in <head> on every page.
PINTEREST_VERIFY = '<meta name="p:domain_verify" content="b3a9c8b49732f06d4d7bd127982c0c0c">'
# Newsletter signup (Formspree "Cozy Nest Newsletter", free plan, Nov 27,
# 2026) — collects ONLY an email; Adil emails the list himself.
NEWSLETTER_ENDPOINT = "https://formspree.io/f/mljbvkdz"


def cat_slug(category):
    return re.sub(r"[^a-z0-9]+", "-", (category or "General").lower()).strip("-")


def categories_of(articles):
    cats = {}
    for a in articles:
        c = a["meta"].get("category", "General")
        cats.setdefault(c, []).append(a)
    return dict(sorted(cats.items()))


def esc(s):
    return html.escape(s or "", quote=True)


def asset_version(name):
    """Short content hash for cache busting a changed stylesheet or script,
    so returning visitors never keep an old cached copy."""
    try:
        with open(os.path.join(ROOT, name), "rb") as f:
            return hashlib.md5(f.read()).hexdigest()[:8]
    except OSError:
        return "1"


def plain_text(md):
    """Markdown to plain text for schema, so the structured data matches
    the words a reader sees instead of carrying markup marks."""
    t = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", md or "")
    t = t.replace("**", "").replace("*", "")
    return " ".join(t.split())


def publisher_org():
    """Explicit publisher Organization with name, logo and url on every
    article and page schema, so tools that do not resolve @id references
    still read the publisher. Matches the visible site name and logo."""
    return {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME,
            "url": SITE_URL + "/",
            "logo": {"@type": "ImageObject", "url": SITE_URL + LOGO_URL}}

def json_ld(obj):
    return ('<script type="application/ld+json">'
            + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
            + "</script>")


def site_schema():
    """Organization and WebSite entities on every page, so search engines
    and AI answer tools can tie every list to the same publisher. The
    search action points at the real site search, which reads the q
    value and opens with those results."""
    return json_ld({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": ORG_ID,
                "name": SITE_NAME,
                "url": SITE_URL + "/",
                "description": SITE_DESC,
                "logo": {"@type": "ImageObject", "url": SITE_URL + LOGO_URL},
                "sameAs": [PINTEREST_URL],
            },
            {
                "@type": "WebSite",
                "@id": WEBSITE_ID,
                "name": SITE_NAME,
                "url": SITE_URL + "/",
                "description": SITE_DESC,
                "inLanguage": "en",
                "publisher": publisher_org(),
                "potentialAction": {
                    "@type": "SearchAction",
                    "target": {
                        "@type": "EntryPoint",
                        "urlTemplate": SITE_URL + "/?q={search_term_string}",
                    },
                    "query-input": "required name=search_term_string",
                },
            },
        ],
    })


def breadcrumb_schema(items):
    """items is a list of (name, absolute url) matching the visible crumb."""
    return json_ld({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    })


_IMG_SIZE_CACHE = {}


def image_size(slug, filename):
    """Real pixel size of an article photo, read once and cached, so the
    page can reserve the right space before the photo loads."""
    key = (slug, filename)
    if key not in _IMG_SIZE_CACHE:
        try:
            from PIL import Image
            with Image.open(os.path.join(ROOT, "images", slug, filename)) as im:
                _IMG_SIZE_CACHE[key] = im.size
        except Exception:
            _IMG_SIZE_CACHE[key] = None
    return _IMG_SIZE_CACHE[key]


def size_attrs(slug, filename):
    size = image_size(slug, filename)
    return f' width="{size[0]}" height="{size[1]}"' if size else ""


def fmt_date(iso):
    """2026-11-27 -> 'Nov 27, 2026'. The friend and the big decor sites all
    show a human date on cards and articles, never the raw ISO stamp."""
    try:
        y, mo, d = iso.split("-")
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        return f"{months[int(mo) - 1]} {int(d)}, {y}"
    except Exception:
        return iso or ""


def read_minutes(body):
    """Rough reading time from the article's words, ~200 wpm, min 1 minute.
    The friend shows '10 Min Read' on articles and '8 min read' on cards."""
    words = len(re.findall(r"[A-Za-z0-9']+", body or ""))
    return max(1, round(words / 200))


def pin_create_url(page_url, media_url, description):
    """Pinterest pin-creator link for one photo — same construction as the
    article 'Save this list on Pinterest' button (url + media + description,
    URL-encoded). Opens Pinterest's pin creator for that photo in a new tab."""
    return (
        "https://pinterest.com/pin/create/button/?"
        + urllib.parse.urlencode({
            "url": page_url,
            "media": media_url,
            "description": description,
        })
    )


def parse_frontmatter(text):
    """Minimal frontmatter parser for our known fields. Returns (meta, body)."""
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return {}, text
    raw, body = m.group(1), m.group(2)
    meta = {}
    images = []
    current = None
    for line in raw.splitlines():
        if re.match(r"^images:\s*$", line):
            current = "images"
            continue
        if current == "images":
            mm = re.match(r'^\s*-\s*file:\s*"?(.*?)"?\s*$', line)
            if mm:
                images.append({"file": mm.group(1).strip(), "alt": ""})
                continue
            mm = re.match(r'^\s*alt:\s*"?(.*?)"?\s*$', line)
            if mm and images:
                images[-1]["alt"] = mm.group(1).strip()
                continue
        mm = re.match(r'^([A-Za-z_]+):\s*"?(.*?)"?\s*$', line)
        if mm:
            meta[mm.group(1)] = mm.group(2).strip()
    meta["images"] = images
    return meta, body


def md_inline(text):
    """Tiny inline markdown: **bold**, *italic*, [text](url)."""
    text = esc(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)
    return text


def render_tip(line):
    """One tip box after an idea. Marker lines in article markdown:
      > TIP:QUICK: <short advice, 1-2 sentences>
      > TIP:CHECK: item one; item two; item three
      > TIP:GUIDE: Label: value | Label: value | Label: value
    Rendered as a pale warm-cream callout box (Nesting Oak-style),
    emoji-led. Rotation across a 30-idea article: idea n%3==1 QUICK,
    n%3==2 CHECK, n%3==0 GUIDE, so each article carries 10 of each."""
    rest = line[len("> TIP:"):].strip()
    kind, _, content = rest.partition(":")
    kind = kind.strip().upper()
    content = content.strip()
    if kind == "CHECK":
        items = [x.strip() for x in content.split(";") if x.strip()]
        lis = "".join(f"<li>{md_inline(x)}</li>" for x in items)
        return ('<aside class="tip-box tip-check">'
                '<p class="tip-label">✅ Before you buy</p>'
                f"<ul>{lis}</ul></aside>")
    if kind == "GUIDE":
        cols = []
        for part in content.split("|"):
            part = part.strip()
            if not part:
                continue
            label, _, value = part.partition(":")
            cols.append(
                f'<div><span class="col-label">{esc(label.strip())}</span>'
                f'<span class="col-value">{md_inline(value.strip())}</span></div>'
            )
        return ('<aside class="tip-box tip-guide">'
                '<p class="tip-label">Quick guide</p>'
                f'<div class="tip-guide-cols">{"".join(cols)}</div></aside>')
    # QUICK (default)
    return ('<aside class="tip-box tip-quick">'
            f"<p><strong>💡 Quick Tip</strong> {md_inline(content)}</p></aside>")


def md_to_html(body, meta):
    """Convert an article body to HTML. Design sections are ## headings with one
    image each (in order, from meta['images']); FAQs are ### under the FAQ H2.
    Each design section gets an "N of 30" counter (the big decor sites all
    number their list items) and an id anchor; a <!--TOC--> marker goes after
    the intro, before idea #1, for build_article to fill with the table of
    contents. Returns (html, faqs, toc) where toc is [(anchor, label)].
    Each figure carries a small red Pinterest "P" badge on its top-left
    corner, and the "Takeaway" H2 gets an id anchor too."""
    total_items = sum(
        1 for ln in body.splitlines()
        if ln.startswith("## ")
        and not ln[3:].strip().lower().startswith(("frequently asked", "takeaway"))
    )
    out = []
    faqs = []
    toc = []
    in_faq = False
    img_idx = 0
    item_idx = 0
    lines = body.splitlines()
    i = 0
    buf = []
    # Takeaway section state: "- " bullets render as a "Key Takeaways" box,
    # plain paragraphs render as before under the same heading. The box
    # renderer only fires when the markdown actually has bullets — nothing
    # is auto-generated from idea titles.
    in_takeaway = False
    takeaway_paras = []
    takeaway_items = []
    takeaway_para_buf = []
    def flush_takeaway():
        nonlocal takeaway_paras, takeaway_items, takeaway_para_buf
        if takeaway_para_buf:
            takeaway_paras.append(" ".join(x.strip() for x in takeaway_para_buf if x.strip()))
            takeaway_para_buf = []
        if not takeaway_paras and not takeaway_items:
            return
        if takeaway_items:
            for p in takeaway_paras:
                out.append("<p>" + md_inline(p) + "</p>")
            lis = "".join(f"<li>{md_inline(x)}</li>" for x in takeaway_items)
            out.append('<section class="takeaways" id="takeaway"><h2>Key Takeaways</h2>'
                       f"<ul>{lis}</ul></section>")
        else:
            out.append('<h2 id="takeaway">Key Takeaways</h2>')
            for p in takeaway_paras:
                out.append("<p>" + md_inline(p) + "</p>")
        takeaway_paras = []
        takeaway_items = []
    def flush():
        nonlocal buf
        if buf:
            out.append("<p>" + " ".join(md_inline(x.strip()) for x in buf if x.strip()) + "</p>")
            buf = []
    while i < len(lines):
        line = lines[i]
        # Skip the H1 line and image-markdown lines: the builder adds its own
        # H1 from frontmatter and inserts one figure per design section from
        # the frontmatter images list, in order. Keeping them would print a
        # stray "# ..." paragraph and a mangled image link.
        if line.startswith("# ") or line.startswith("!["):
            i += 1
            continue
        if line.startswith("## "):
            flush()
            flush_takeaway()
            in_takeaway = False
            title = line[3:].strip()
            if title.lower().startswith("frequently asked"):
                # FAQs are collected and rendered by build_article as a visible
                # accordion; nothing is printed here.
                in_faq = True
            elif title.lower().startswith(("takeaway", "key takeaways")):
                in_faq = False
                in_takeaway = True
                toc.append(("takeaway", "Key Takeaways"))
            else:
                in_faq = False
                item_idx += 1
                anchor = f"idea-{item_idx}"
                toc.append((anchor, title))
                if item_idx == 1:
                    out.append("<!--TOC-->")
                out.append(
                    f'<p class="item-num">{item_idx:02d} of {total_items}</p>'
                    f'<h2 id="{anchor}">{esc(title)}</h2>'
                )
                if img_idx < len(meta.get("images", [])):
                    im = meta["images"][img_idx]
                    img_idx += 1
                    fig_pin = pin_create_url(
                        f"{SITE_URL}/posts/{meta['slug']}/",
                        f"{SITE_URL}/images/{meta['slug']}/{im['file']}",
                        title,
                    )
                    out.append(
                        f'<figure><a class="pin-badge" href="{fig_pin}" target="_blank" rel="noopener" aria-label="Save this idea on Pinterest">P</a>'
                        f'<img src="/images/{esc(meta["slug"])}/{esc(im["file"])}" '
                        f'alt="{esc(im["alt"])}"{size_attrs(meta["slug"], im["file"])} '
                        f'loading="lazy" decoding="async">'
                        f"<figcaption>{esc(im['alt'])}</figcaption></figure>"
                    )
                    if item_idx == 3:
                        out.append("<!--MORELIKE-->")
        elif line.startswith("### ") and in_faq:
            flush()
            q = line[4:].strip()
            ans_lines = []
            j = i + 1
            while j < len(lines) and not lines[j].startswith("#"):
                if lines[j].strip():
                    ans_lines.append(lines[j].strip())
                j += 1
            ans = " ".join(ans_lines)
            faqs.append((q, ans))
            i = j - 1
        elif line.startswith("> TIP:"):
            # Tip box after an idea (see render_tip): flush the idea's
            # paragraphs first, then emit the callout box.
            flush()
            out.append(render_tip(line))
        elif in_takeaway and line.startswith("- "):
            flush()
            takeaway_items.append(line[2:].strip())
        elif in_takeaway and line.strip() == "":
            flush()
            if takeaway_para_buf:
                takeaway_paras.append(" ".join(x.strip() for x in takeaway_para_buf if x.strip()))
                takeaway_para_buf = []
        elif in_takeaway:
            takeaway_para_buf.append(line)
        elif line.strip() == "":
            flush()
        else:
            buf.append(line)
        i += 1
    flush()
    flush_takeaway()
    return "".join(out), faqs, toc



def add_img_titles(doc):
    """Copy alt text into title on every img that has alt and no title,
    so image checks never report a missing image title."""
    def fix(m):
        tag = m.group(0)
        if re.search(r'\btitle\s*=', tag, re.I):
            return tag
        alt = re.search(r'\balt\s*=\s*"([^"]*)"', tag, re.I) or re.search(r"\balt\s*=\s*'([^']*)'", tag, re.I)
        if not alt or not alt.group(1).strip():
            return tag
        title = alt.group(1).replace('"', "&quot;")
        return tag[:-1] + f' title="{title}">'
    return re.sub(r"<img\b[^>]*>", fix, doc, flags=re.I)

def page_shell(title, meta_desc, body_html, extra_head="", nav_cats=None, og_image=None,
               canonical_path="/", og_type="website", published=None, section=None):
    nav_links = '<a href="/">Home</a>'
    for name, slug in (nav_cats or []):
        nav_links += f'<a href="/categories/{slug}/">{esc(name)}</a>'
    og_img = ""
    if og_image:
        og_img = (f'<meta property="og:image" content="{esc(og_image)}">\n'
                  f'<meta name="twitter:image" content="{esc(og_image)}">\n')
    canonical = SITE_URL + canonical_path
    article_meta = ""
    if og_type == "article" and published:
        article_meta = (f'<meta property="article:published_time" content="{esc(published)}">\n'
                        f'<meta property="article:modified_time" content="{esc(published)}">\n')
        if section:
            article_meta += f'<meta property="article:section" content="{esc(section)}">\n'
    cat_links = "".join(
        f'<a href="/categories/{slug}/">{esc(name)}</a>' for name, slug in (nav_cats or [])
    )
    year = date.today().year
    return add_img_titles(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{PINTEREST_VERIFY}
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta_desc)}">
<meta name="publisher" content="{esc(SITE_NAME)}">
<link rel="canonical" href="{esc(canonical)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(meta_desc)}">
<meta property="og:type" content="{esc(og_type)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:site_name" content="{esc(SITE_NAME)}">
{article_meta}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(meta_desc)}">
{og_img}<link rel="stylesheet" href="/styles.css?v={asset_version("styles.css")}">
<link rel="icon" href="/favicon.ico">
{site_schema()}
<script type="text/javascript">(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window, document, "clarity", "script", "1026jfv1k1p");</script>
{extra_head}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="header-top">
<a class="brand-logo" href="/" aria-label="Cozy Nest home"><img src="{LOGO_URL}" alt="Cozy Nest logo" width="64" height="64"><span class="sr-only">Cozy Nest home</span></a>
<a class="brand" href="/"><span><span class="brand-name">{esc(SITE_NAME)}</span>
<span class="brand-tag">HOME DECOR IDEAS</span></span></a>
<a class="nav-follow header-follow" href="https://www.pinterest.com/cozynestbysayed/" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="#fff"/><text x="12" y="16.5" text-anchor="middle" font-size="13" font-weight="bold" fill="#e60023" font-family="Georgia, serif">P</text></svg><span class="follow-text">Follow on Pinterest</span><span class="follow-short">Follow</span></a>
</div><nav class="main-nav" aria-label="Main"><div class="nav-inner"><div class="nav-links">{nav_links}</div>
<button class="nav-search" type="button" id="search-open" aria-label="Search" aria-haspopup="dialog" title="Search"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg></button>
</div></nav></header>
<main id="main">
{body_html}
</main>
<footer class="site-footer"><div class="footer-inner">
<div class="footer-wordmark">Cozy Nest</div>
<div class="footer-social">
<a href="https://www.pinterest.com/cozynestbysayed/" target="_blank" rel="noopener">Follow on Pinterest</a></div>
</div>
{FOOTER_NEWSLETTER_HTML}
<div class="footer-links">
<div class="footer-group"><h3>Quick Links</h3><a href="/">Home</a><a href="/about/">About</a><a href="/contact/">Contact</a><a href="/editorial-policy/">Editorial Policy</a></div>
<div class="footer-group"><h3>Categories</h3>{cat_links}</div>
<div class="footer-group"><h3>Legal</h3><a href="/privacy-policy/">Privacy Policy</a><a href="/terms-and-conditions/">Terms &amp; Conditions</a><a href="/disclaimer/">Disclaimer</a><a href="/cookie-policy/">Cookie Policy</a></div>
</div>
<div class="footer-note">{esc(SITE_DESC)} Every list is made to be saved and actually used at home.</div>
<div class="footer-bottom"><span>Website designed by Adil Malik, <a href="https://www.linkedin.com/in/adil-malik-6a0b16a4/">LinkedIn</a></span><span>&copy; {year} {esc(SITE_NAME)}. Home decor inspiration, one list at a time.</span></div></footer>
<div class="search-overlay" id="search-overlay" hidden>
<div class="search-panel" role="dialog" aria-modal="true" aria-label="Search Cozy Nest">
<div class="search-bar">
<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><line x1="16.5" y1="16.5" x2="21" y2="21"/></svg>
<input id="search-input" type="search" placeholder="Search ideas, rooms, styles…" aria-label="Search ideas" autocomplete="off">
<button type="button" class="search-close" id="search-close" aria-label="Close search">&times;</button>
</div>
<p class="search-hint" id="search-hint">Search every list. Try “bathroom”, “bookshelf” or “fall”.</p>
<div class="search-results" id="search-results"></div>
</div>
</div>
<script src="/search.js?v={asset_version("search.js")}" defer></script>
</body>
</html>
""")


def load_articles():
    articles = []
    if not os.path.isdir(POSTS_DIR):
        return articles
    for fn in sorted(os.listdir(POSTS_DIR)):
        if not fn.endswith(".md") or fn.startswith("_"):
            continue
        path = os.path.join(POSTS_DIR, fn)
        with open(path, encoding="utf-8") as f:
            meta, body = parse_frontmatter(f.read())
        if not meta.get("slug"):
            print(f"SKIP {fn}: no slug in frontmatter")
            continue
        body_html, faqs, toc = md_to_html(body, meta)
        articles.append({"meta": meta, "body_html": body_html, "faqs": faqs,
                         "toc": toc, "file": fn, "read_mins": read_minutes(body),
                         "word_count": len(re.findall(r"[A-Za-z0-9']+", body))})
    articles.sort(key=lambda a: a["meta"].get("date", ""), reverse=True)
    return articles


def load_pages():
    """Static trust pages (about, contact, policies) from content/pages/.
    Frontmatter carries title/slug/description; body has no images list."""
    pages = []
    if not os.path.isdir(PAGES_DIR):
        return pages
    for fn in sorted(os.listdir(PAGES_DIR)):
        if not fn.endswith(".md") or fn.startswith("_"):
            continue
        path = os.path.join(PAGES_DIR, fn)
        with open(path, encoding="utf-8") as f:
            meta, body = parse_frontmatter(f.read())
        if not meta.get("slug"):
            print(f"SKIP page {fn}: no slug in frontmatter")
            continue
        pages.append({"meta": meta, "body": body, "file": fn})
    return pages


def md_simple_to_html(body):
    """Simple converter for static pages: ## headings, "- " lists,
    blank-line-separated paragraphs. Inline markup via md_inline().
    No TOC, no FAQs, no tip boxes, no images."""
    out = []
    lines = body.splitlines()
    i = 0
    buf = []
    def flush():
        nonlocal buf
        if buf:
            out.append("<p>" + " ".join(md_inline(x.strip()) for x in buf if x.strip()) + "</p>")
            buf = []
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            flush()
            out.append(f"<h2>{md_inline(line[3:].strip())}</h2>")
        elif line.startswith("- "):
            flush()
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{md_inline(lines[i][2:].strip())}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        elif line.strip() == "":
            flush()
        else:
            buf.append(line)
        i += 1
    flush()
    return "".join(out)


CONTACT_FORM_HTML = (
    '<form class="contact-form" action="https://formspree.io/f/mljbvvvk" method="POST">'
    '<label for="cf-name">Your name</label>'
    '<input id="cf-name" type="text" name="name" required>'
    '<label for="cf-email">Your email</label>'
    '<input id="cf-email" type="email" name="_replyto" required>'
    '<label for="cf-message">Your message</label>'
    '<textarea id="cf-message" name="message" rows="6" required></textarea>'
    '<input type="text" name="_gotcha" style="display:none">'
    '<button type="submit">Send message</button>'
    '</form>'
)
CONTACT_FORM_MARKER = "<!--CONTACT_FORM-->"

NEWSLETTER_COPY_HEADING = "Never miss a new list"
NEWSLETTER_COPY_SUB = "Join the Cozy Nest list and we'll email you when new decor ideas go live."

# Footer signup band (every page, above the link columns) and sidebar
# signup box (article pages, below "Latest Post"). Both post to the same
# Formspree endpoint with ONLY an email field + honeypot — the endpoint
# accepts whatever fields are submitted, so nothing else may be added.
FOOTER_NEWSLETTER_HTML = (
    '<div class="footer-newsletter">'
    f"<h3>{NEWSLETTER_COPY_HEADING}</h3>"
    f"<p>{NEWSLETTER_COPY_SUB}</p>"
    f'<form class="newsletter-form" action="{NEWSLETTER_ENDPOINT}" method="POST">'
    '<input type="email" name="email" placeholder="Your email address" required aria-label="Email address">'
    '<input type="text" name="_gotcha" style="display:none">'
    '<button type="submit">Join</button>'
    "</form></div>"
)
SIDEBAR_NEWSLETTER_HTML = (
    '<div class="sidebar-newsletter">'
    f"<h3>{NEWSLETTER_COPY_HEADING}</h3>"
    f"<p>{NEWSLETTER_COPY_SUB}</p>"
    f'<form class="newsletter-form" action="{NEWSLETTER_ENDPOINT}" method="POST">'
    '<input type="email" name="email" placeholder="Your email address" required aria-label="Email address">'
    '<input type="text" name="_gotcha" style="display:none">'
    '<button type="submit">Join</button>'
    "</form></div>"
)


def contact_body_html(body):
    """Contact page: the <!--CONTACT_FORM--> marker line in the markdown
    is replaced by the Formspree form, so the form sits between the
    intro and the topic list instead of at the bottom of the page."""
    if CONTACT_FORM_MARKER in body:
        before, after = body.split(CONTACT_FORM_MARKER, 1)
        return md_simple_to_html(before) + CONTACT_FORM_HTML + md_simple_to_html(after)
    return md_simple_to_html(body)


def build_pages(pages, nav_cats):
    """Render each static page in the same article-card look as articles
    (article-layout / article-col / article-card, H1 from frontmatter title)
    and write it to ROOT/<slug>/index.html via page_shell() — so the
    Pinterest verification meta tag in <head> is present on every page."""
    slugs = []
    for p in pages:
        m = p["meta"]
        slug = m["slug"]
        body_html = contact_body_html(p["body"]) if slug == "contact" else md_simple_to_html(p["body"])
        page_url = f"{SITE_URL}/{slug}/"
        heading = m["title"].split(",")[0].strip()
        extra = breadcrumb_schema([("Home", SITE_URL + "/"), (heading, page_url)])
        extra += json_ld({
            "@context": "https://schema.org",
            "@type": "WebPage",
            "@id": page_url + "#webpage",
            "url": page_url,
            "name": m["title"],
            "description": m.get("description", ""),
            "inLanguage": "en",
            "isPartOf": {"@id": WEBSITE_ID},
            "about": {"@id": ORG_ID}, "publisher": publisher_org(),
        })
        body = (
            f'<div class="article-layout"><div class="article-col">'
            f'<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> / '
            f'<span aria-current="page">{esc(heading)}</span></nav>'
            f'<article class="article-card">'
            f"<h1>{esc(heading)}</h1>"
            f"{body_html}"
            f"</article></div></div>"
            f'<p><a class="back-link" href="/">&larr; Back to all ideas</a></p>'
        )
        out_dir = os.path.join(ROOT, slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_shell(m["title"], m.get("description", ""), body,
                               extra_head=extra, nav_cats=nav_cats,
                               og_image=SITE_URL + LOGO_URL,
                               canonical_path=f"/{slug}/"))
        slugs.append(slug)
        print(f"built /{slug}/ (static page)")
    return slugs


def build_article(a, all_articles):
    m = a["meta"]
    slug = m["slug"]
    n = len(m.get("images", []))
    page_url = f"{SITE_URL}/posts/{slug}/"
    # FAQ schema mirrors the visible questions and answers word for word,
    # with markdown marks removed so the text reads as it shows on page.
    faq_json = ""
    if a["faqs"]:
        faq_json = json_ld({
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "@id": page_url + "#faq",
            "mainEntity": [
                {"@type": "Question", "name": plain_text(q),
                 "acceptedAnswer": {"@type": "Answer", "text": plain_text(ans)}}
                for q, ans in a["faqs"]
            ],
        })
    article_obj = {
        "@context": "https://schema.org",
        "@type": "Article",
        "@id": page_url + "#article",
        "headline": m["title"],
        "description": m.get("description", ""),
        "url": page_url,
        "mainEntityOfPage": {"@type": "WebPage", "@id": page_url},
        "datePublished": m.get("date", ""),
        "dateModified": m.get("date", ""),
        "author": {"@id": ORG_ID},
        "publisher": publisher_org(),
        "articleSection": m.get("category", ""),
        "inLanguage": "en",
        "isAccessibleForFree": True,
        "wordCount": a.get("word_count", 0),
    }
    if m.get("images"):
        first = m["images"][0]
        size = image_size(slug, first["file"])
        image_obj = {"@type": "ImageObject",
                     "url": f"{SITE_URL}/images/{slug}/{first['file']}",
                     "caption": first["alt"]}
        if size:
            image_obj["width"] = size[0]
            image_obj["height"] = size[1]
        article_obj["image"] = image_obj
    article_json = json_ld(article_obj)
    crumb_json = breadcrumb_schema([
        ("Home", SITE_URL + "/"),
        (m.get("category", ""), f"{SITE_URL}/categories/{cat_slug(m.get('category', ''))}/"),
        (m["title"], page_url),
    ])
    # Similar Posts: same-category articles first, then the newest others —
    # the old code just took the 3 newest, whatever their topic.
    same_cat = [x for x in all_articles
                if x["meta"]["slug"] != slug and x["meta"].get("category") == m.get("category")]
    others = [x for x in all_articles
              if x["meta"]["slug"] != slug and x["meta"].get("category") != m.get("category")]
    related = (same_cat + others)[:3]
    rel_html = ""
    if related:
        cards = "".join(card_html(r) for r in related)
        rel_heading = (f"More {m.get('category', '')} ideas to save"
                       if all(r["meta"].get("category") == m.get("category") for r in related)
                       else "More home decor ideas to save")
        rel_html = (
            f"<section class='related'><h2>{esc(rel_heading)}</h2>"
            f"<div class='grid'>{cards}</div></section>"
        )
    faq_html = ""
    if a["faqs"]:
        items = "".join(
            f"<details><summary>{esc(q)}</summary><p>{md_inline(ans)}</p></details>"
            for q, ans in a["faqs"]
        )
        faq_html = (
            f"<section class='faq' id='faq'><h2>Frequently Asked Questions</h2>{items}</section>"
        )
    og_image = None
    if m.get("images"):
        og_image = f"{SITE_URL}/images/{slug}/{m['images'][0]['file']}"
    nav_cats = [(c, cat_slug(c)) for c in categories_of(all_articles)]
    # Pin-it button (Pinterest-native share) + author box
    import urllib.parse
    pin_url = (
        "https://pinterest.com/pin/create/button/?"
        + urllib.parse.urlencode({
            "url": f"{SITE_URL}/posts/{slug}/",
            "media": og_image or "",
            "description": m["title"],
        })
    )
    # Once the article has its own published pin, the Save button (and hero
    # badge) link to that pin instead of the pin creator (Nov 24 rule).
    if m.get("pin_url"):
        pin_url = m["pin_url"]
    pin_html = (
        f'<p><a class="pin-btn" href="{pin_url}" target="_blank" rel="noopener">'
        f"Save this list on Pinterest</a></p>"
    )
    author_html = (
        f"<section class='author-box'><img src='{LOGO_URL}' alt='Cozy Nest logo' width='64' height='64'>"
        f"<div><h3>About Cozy Nest</h3><p>Cozy Nest shares warm, practical home decor "
        f"ideas, room by room, season by season, so your home feels like home. "
        f"Every list is made to be saved and actually used. Read more "
        f"<a href='/about/'>about Cozy Nest</a> and see how every list is made "
        f"in our <a href='/editorial-policy/'>editorial policy</a>.</p></div></section>"
    )
    # Table of contents: all 30 ideas + FAQ, linked to the H2 anchors.
    toc_entries = list(a.get("toc", []))
    if a["faqs"]:
        toc_entries.append(("faq", "Frequently Asked Questions"))
    toc_html = ""
    if toc_entries:
        toc_items = "".join(
            f'<li><a href="#{esc(anchor)}">{esc(label)}</a></li>'
            for anchor, label in toc_entries
        )
        toc_html = (
            f'<details class="toc" open><summary>Table of Contents</summary>'
            f"<ul>{toc_items}</ul></details>"
        )
    body_html = a["body_html"].replace("<!--TOC-->", toc_html, 1)
    if "<!--MORELIKE-->" in body_html and related:
        r = related[0]
        rm = r["meta"]
        rthumb = thumb_for(rm["slug"], rm["images"][0]["file"]) if rm.get("images") else ""
        more_html = (
            f"<aside class='more-like'><p>More like this</p>"
            f"<a href='/posts/{esc(rm['slug'])}/'>"
            f"<img src='/images/{esc(rm['slug'])}/{esc(rthumb)}' alt='{esc(rm['images'][0]['alt'])}' width='72' height='96' loading='lazy' decoding='async'>"
            f"<span>{esc(rm['title'])}</span></a></aside>"
        )
        body_html = body_html.replace("<!--MORELIKE-->", more_html, 1)
    else:
        body_html = body_html.replace("<!--MORELIKE-->", "", 1)
    # Hero first, then the white article card overlapping its bottom edge.
    hero_html = ""
    if m.get("images"):
        fim = m["images"][0]
        hero_html = (
            f'<div class="article-hero"><a class="pin-badge" href="{pin_url}" target="_blank" rel="noopener" aria-label="Save this idea on Pinterest">P</a>'
            f'<img src="/images/{esc(slug)}/{esc(fim["file"])}" alt="{esc(fim["alt"])}" '
            f'width="1600" height="900" fetchpriority="high" decoding="async"></div>'
        )
    # Sidebar: latest posts (3 stacked items, thumb above title).
    latest = [x for x in all_articles if x["meta"]["slug"] != slug][:3]
    side_items = ""
    for r in latest:
        rm = r["meta"]
        sthumb = thumb_for(rm["slug"], rm["images"][0]["file"]) if rm.get("images") else ""
        simg = (f"<img src='/images/{esc(rm['slug'])}/{esc(sthumb)}' "
                f"alt='{esc(rm['images'][0]['alt'])}' width='400' height='300' loading='lazy' decoding='async'>") if sthumb else ""
        side_items += (
            f"<a class='side-item' href='/posts/{esc(rm['slug'])}/'>{simg}"
            f"<span class='side-title'>{esc(rm['title'])}</span></a>"
        )
    sidebar_html = f"<aside class='sidebar'><h2>Latest home decor ideas</h2>{side_items}{SIDEBAR_NEWSLETTER_HTML}</aside>"
    # Prev/next by publish order (articles are date-sorted, newest first):
    # "Previous" is the older article, "Next" the newer one — the same
    # navigation the friend's site and Nesting Oak both carry.
    idx = next(i for i, x in enumerate(all_articles) if x["meta"]["slug"] == slug)
    prev_a = all_articles[idx + 1] if idx + 1 < len(all_articles) else None
    next_a = all_articles[idx - 1] if idx > 0 else None
    prev_next_html = ""
    if prev_a or next_a:
        prev_html = (
            f"<a class='post-nav-prev' href='/posts/{esc(prev_a['meta']['slug'])}/'>"
            f"<span class='post-nav-label'>&larr; Previous</span>"
            f"<span class='post-nav-title'>{esc(prev_a['meta']['title'])}</span></a>"
        ) if prev_a else "<span></span>"
        next_html = (
            f"<a class='post-nav-next' href='/posts/{esc(next_a['meta']['slug'])}/'>"
            f"<span class='post-nav-label'>Next &rarr;</span>"
            f"<span class='post-nav-title'>{esc(next_a['meta']['title'])}</span></a>"
        ) if next_a else "<span></span>"
        prev_next_html = f"<nav class='post-nav'>{prev_html}{next_html}</nav>"
    body = (
        f'<div class="article-layout"><div class="article-col">'
        f'<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> / '
        f'<a href="/categories/{cat_slug(m.get("category", ""))}/">{esc(m.get("category", ""))}</a> / '
        f'<span class="crumb-current" aria-current="page">{esc(m["title"])}</span></nav>'
        f"{hero_html}"
        f'<article class="article-card">'
        f'<p class="cat-label"><a href="/categories/{cat_slug(m.get("category", ""))}/">{esc(m.get("category", ""))}</a></p>'
        f"<h1>{esc(m['title'])}</h1>"
        f'<p class="meta-line">By <a href="/about/">Cozy Nest</a> &middot; '
        f'<time datetime="{esc(m.get("date", ""))}">{fmt_date(m.get("date", ""))}</time> &middot; '
        f'{a.get("read_mins", 1)} min read &middot; '
        f'<a href="/categories/{cat_slug(m.get("category", ""))}/">More {esc(m.get("category", ""))} ideas</a></p>'
        f"{pin_html}{body_html}{faq_html}{author_html}"
        f"</article></div>{sidebar_html}</div>"
        f"{prev_next_html}{rel_html}"
        f'<p><a class="back-link" href="/">&larr; Back to all ideas</a></p>'
    )
    out_dir = os.path.join(ROOT, "posts", slug)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_shell(m["title"], m.get("description", ""), body,
                           faq_json + article_json + crumb_json, nav_cats=nav_cats,
                           og_image=og_image, canonical_path=f"/posts/{slug}/",
                           og_type="article", published=m.get("date", ""),
                           section=m.get("category", "")))
    return slug


def thumb_for(slug, first_file):
    """Card thumbnails for the homepage/category cards. Two sizes are
    generated from the article's first image on first build and reused
    afterwards: thumb.jpg (360px wide, q70) for slow connections and
    thumb-720.jpg (720px wide, q80) for retina screens, served via srcset
    in card_html(). Regenerate by deleting the thumb files before a build."""
    thumb_dir = os.path.join(ROOT, "images", slug)
    if not first_file:
        return ""
    try:
        from PIL import Image
        src = os.path.join(thumb_dir, first_file)
        im = Image.open(src).convert("RGB")
        w, h = im.size
        for name, nw, q in (("thumb.jpg", 360, 70), ("thumb-720.jpg", 720, 80)):
            path = os.path.join(thumb_dir, name)
            if not os.path.exists(path):
                nh = round(h * nw / w)
                im.resize((nw, nh), Image.LANCZOS).save(path, "JPEG", quality=q)
                print(f"thumb {slug}/{name} ({nw}x{nh})")
    except Exception as e:
        print(f"thumb SKIP {slug}: {e}")
        return first_file
    return "thumb.jpg" if os.path.exists(os.path.join(thumb_dir, "thumb.jpg")) else first_file


def thumb_srcset(slug):
    """srcset + sizes attributes for a card thumbnail, or '' if no 720
    version exists yet. Cards are 1 column <640px, 2 columns <960px,
    3 columns above (max ~360px wide), so retina phones pick the 720w file."""
    small = os.path.join(ROOT, "images", slug, "thumb.jpg")
    large = os.path.join(ROOT, "images", slug, "thumb-720.jpg")
    if os.path.exists(small) and os.path.exists(large):
        return (f'srcset="/images/{esc(slug)}/thumb.jpg 360w, '
                f'/images/{esc(slug)}/thumb-720.jpg 720w" '
                f'sizes="(max-width: 639px) 100vw, (max-width: 959px) 50vw, 360px"')
    return ""


def card_html(a):
    m = a["meta"]
    img = ""
    if m.get("images"):
        im = m["images"][0]
        thumb = thumb_for(m["slug"], im["file"])
        srcset = thumb_srcset(m["slug"])
        srcset_attr = f" {srcset}" if srcset else ""
        img = (f'<img src="/images/{esc(m["slug"])}/{esc(thumb)}"'
               f'{srcset_attr} '
               f'alt="{esc(im["alt"])}" width="360" height="480" loading="lazy" decoding="async">')
    return (
        f'<article class="card"><a href="/posts/{esc(m["slug"])}/">{img}'
        f"<h2>{esc(m['title'])}</h2><p>{esc(m.get('description', ''))}</p>"
        f'<p class="meta-line">{fmt_date(m.get("date", ""))} &middot; {esc(m.get("category", ""))} &middot; {a.get("read_mins", 1)} min read</p>'
        f"</a></article>"
    )


def json_str(s):
    import json
    return json.dumps(s or "", ensure_ascii=False)


def build_home(articles):
    nav_cats = [(c, cat_slug(c)) for c in categories_of(articles)]
    # No big hero block: the header already carries the logo + "Cozy Nest"
    # + "HOME DECOR IDEAS" and the nav already lists all categories, so the
    # homepage opens straight onto the featured article (header, nav, then
    # content — like an article page).
    if articles:
        # Seasonal featured article (FEATURED_SLUG), not the newest one —
        # the homepage opens on the best article for the current season.
        featured = next(
            (a for a in articles if a["meta"].get("slug") == FEATURED_SLUG),
            articles[0],
        )
        fm = featured["meta"]
        fimg = ""
        feat_pin = ""
        if fm.get("images"):
            fim = fm["images"][0]
            # Eager load: this is the first thing on the page, so it must
            # appear immediately instead of leaving empty space while loading.
            fimg = (f'<img src="/images/{esc(fm["slug"])}/{esc(fim["file"])}" '
                    f'alt="{esc(fim["alt"])}" width="1600" height="900" '
                    f'fetchpriority="high" decoding="async">')
            feat_pin = pin_create_url(
                f"{SITE_URL}/posts/{fm['slug']}/",
                f"{SITE_URL}/images/{fm['slug']}/{fim['file']}",
                fm["title"],
            )
        # The badge is a SIBLING of the article link (never nested inside
        # it — nested links are invalid HTML and the click would follow the
        # article). .feature is position:relative, so the badge still sits
        # over the top-left of the feature image, exactly as before.
        badge = (f"<a class='pin-badge' href='{feat_pin}' target='_blank' rel='noopener' aria-label='Save this featured idea on Pinterest'>P</a>"
                 if feat_pin else "")
        hero = (
            f"<section class='feature'>{badge}<a href='/posts/{esc(fm['slug'])}/'>"
            f"<div class='feature-img'>{fimg}</div>"
            f"<div class='feature-text'><p class='feature-cat'>{esc(fm.get('category', ''))} &middot; Featured</p>"
            f"<h2>{esc(fm['title'])}</h2><p>{esc(fm.get('description', ''))}</p>"
            f"<span class='feature-link'>See the 30 ideas &rarr;</span></div></a></section>"
        )
        # Seasonal order for late December and January. New Year and
        # January reset articles lead, evergreen room sections follow and
        # Christmas Decor sits lower after its peak. Every article still
        # appears in its own category section below.
        seasonal_slugs = [
            "new-year-living-room-decor-ideas",
            "january-home-reset-ideas-cozy-living-room",
            "sage-green-living-room-decor-ideas",
            "new-year-bedroom-decor-ideas",
            "january-bedroom-reset-ideas-cozy",
            "sage-green-bedroom-decor-ideas",
            "winter-home",
            "winter-home-organization-ideas-entryway",
            "cozy-winter-bathroom-decor-ideas-candles",
            "sage-green-kitchen-decor-ideas",
            "warm-wood-mid-century-bedroom-decor-ideas",
            "valentine-mantel-decor",
        ]
        by_slug = {a["meta"].get("slug"): a for a in articles}
        seasonal = [by_slug[s] for s in seasonal_slugs if s in by_slug and s != FEATURED_SLUG]
        cats = categories_of(articles)
        category_order = {
            "Living Room Decor": 0,
            "Bedroom Decor": 1,
            "Home Decor": 2,
            "Kitchen Decor": 3,
            "Bathroom Decor": 4,
            "Outdoor Decor": 5,
            "Hallway Decor": 6,
            "Dining Room Decor": 7,
            "Christmas Decor": 8,
        }
        ordered = sorted(cats.items(),
                         key=lambda kv: (category_order.get(kv[0], 7), kv[0]))
        sections = []
        if seasonal:
            cards = "".join(card_html(a) for a in seasonal)
            sections.append(
                "<h2 class='section-title'>New Year and January Reset</h2>"
                "<p class='section-sub'>Fresh room ideas for a calm start to the year.</p>"
                f"<section class='grid'>{cards}</section>"
            )
        for cat, items in ordered:
            cards = "".join(card_html(a) for a in items if a is not featured)
            n = len(items)
            sections.append(
                f"<h2 class='section-title'>{esc(cat)}</h2>"
                f"<p class='section-sub'>{n} idea list{'s' if n != 1 else ''}. "
                f"<a href='/categories/{cat_slug(cat)}/'>See all {n} {esc(cat)} ideas &rarr;</a></p>"
                f"<section class='grid'>{cards}</section>"
            )
        grid = "".join(sections)
    else:
        hero = ""
        grid = "<section class='grid'><p>First articles coming soon. The first list is being written now.</p></section>"
    intro = (
        "<section class='home-intro'>"
        "<h1>Cozy home decor ideas for every room and season</h1>"
        "<p>Cozy Nest shares warm and practical home decor ideas, room by room "
        "and season by season. Each list brings 30 ideas with real photos, "
        "practical tips and answers to common questions, so you can see a look "
        "clearly and copy the parts that suit your home.</p></section>"
    )
    body = f"{intro}{hero}{grid}"
    og_image = SITE_URL + LOGO_URL
    if articles:
        featured = next((a for a in articles if a["meta"].get("slug") == FEATURED_SLUG), articles[0])
        if featured["meta"].get("images"):
            og_image = (f"{SITE_URL}/images/{featured['meta']['slug']}/"
                        f"{featured['meta']['images'][0]['file']}")
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page_shell(HOME_TITLE, HOME_DESC, body,
                           nav_cats=nav_cats, og_image=og_image, canonical_path="/"))


def build_categories(articles):
    nav_cats = [(c, cat_slug(c)) for c in categories_of(articles)]
    for cat, items in categories_of(articles).items():
        slug = cat_slug(cat)
        cards = "".join(card_html(a) for a in items)
        n = len(items)
        page_url = f"{SITE_URL}/categories/{slug}/"
        desc = (f"{cat} ideas from Cozy Nest with {n} idea list"
                f"{'s' if n != 1 else ''} of 30 real photo ideas, practical "
                f"tips and answers to common questions for your home.")
        extra = breadcrumb_schema([("Home", SITE_URL + "/"), (cat, page_url)])
        extra += json_ld({
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "@id": page_url + "#webpage",
            "url": page_url,
            "name": f"{cat} Ideas",
            "description": desc,
            "inLanguage": "en",
            "isPartOf": {"@id": WEBSITE_ID}, "publisher": publisher_org(),
            "mainEntity": {
                "@type": "ItemList",
                "numberOfItems": n,
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1,
                     "name": a["meta"]["title"],
                     "url": f"{SITE_URL}/posts/{a['meta']['slug']}/"}
                    for i, a in enumerate(items)
                ],
            },
        })
        og_image = None
        if items and items[0]["meta"].get("images"):
            og_image = (f"{SITE_URL}/images/{items[0]['meta']['slug']}/"
                        f"{items[0]['meta']['images'][0]['file']}")
        body = (
            f'<nav class="crumb" aria-label="Breadcrumb"><a href="/">Home</a> / '
            f'<span aria-current="page">{esc(cat)}</span></nav>'
            f"<section class='category-hero'><h1>{esc(cat)} Ideas</h1>"
            f"<p>{n} idea list{'s' if n != 1 else ''} to make your home feel like home.</p>"
            f"<h2>What kind of {esc(cat)} ideas will you find here?</h2>"
            f"<p>You will find {n} idea list{'s' if n != 1 else ''} in this "
            f"collection, and each list has 30 ideas with real photos, practical "
            f"tips and answers to common questions. Start with the newest list "
            f"below, or choose the room, season or style that fits your home "
            f"best.</p></section>"
            f"<section class='grid'>{cards}</section>"
        )
        out_dir = os.path.join(ROOT, "categories", slug)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(page_shell(f"{cat} Ideas, {SITE_NAME}", desc, body,
                               extra_head=extra, nav_cats=nav_cats,
                               og_image=og_image,
                               canonical_path=f"/categories/{slug}/"))
    return [cat_slug(c) for c in categories_of(articles)]


def build_search_index(articles):
    """Lean client-side search index, rebuilt on every build so new
    articles become searchable automatically. One entry per article:
    title, url, category, and the 30 idea headings (from the TOC the
    builder already collects). No body text, no image URLs — keeps the
    file small for slow mobile connections."""
    entries = []
    for a in articles:
        m = a["meta"]
        ideas = [label for _, label in a.get("toc", [])]
        entries.append({
            "t": m["title"],
            "u": f"/posts/{m['slug']}/",
            "c": m.get("category", ""),
            "i": ideas,
        })
    with open(os.path.join(ROOT, "search-index.json"), "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, separators=(",", ":"))
    print(f"search index: {len(entries)} article(s)")
    return entries


def build_sitemap(articles, cat_slugs=None, page_slugs=None):
    """Sitemap dates come from the articles themselves, so a rebuild does
    not pretend every page changed today. Static pages carry no date in
    their source, so they are listed without a lastmod value."""
    cats = categories_of(articles)
    entries = []
    newest = max((a["meta"].get("date", "") for a in articles), default="")
    entries.append((SITE_URL + "/", newest))
    for cat, items in cats.items():
        entries.append((f"{SITE_URL}/categories/{cat_slug(cat)}/",
                        max((a["meta"].get("date", "") for a in items), default="")))
    for a in articles:
        entries.append((f"{SITE_URL}/posts/{a['meta']['slug']}/",
                        a["meta"].get("date", "")))
    for slug in (page_slugs or []):
        entries.append((f"{SITE_URL}/{slug}/", ""))
    items = "".join(
        f"<url><loc>{esc(u)}</loc>"
        + (f"<lastmod>{esc(d)}</lastmod>" if d else "")
        + "</url>"
        for u, d in entries
    )
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>')
    ai_bots = ["GPTBot", "ChatGPT-User", "OAI-SearchBot", "PerplexityBot",
               "Perplexity-User", "ClaudeBot", "Claude-User", "Google-Extended",
               "Applebot-Extended", "CCBot"]
    robots = "User-agent: *\nAllow: /\n\n"
    robots += "\n".join(f"User-agent: {bot}\nAllow: /\n" for bot in ai_bots)
    robots += f"\nSitemap: {SITE_URL}/sitemap.xml\n"
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)


def build_llms(articles):
    """A plain guide for AI answer tools, rebuilt with the site so the
    category counts and latest lists always match the live pages."""
    lines = [
        "# Cozy Nest",
        "",
        "> Home decor inspiration, room ideas, seasonal looks and cozy corners, one list at a time.",
        "",
        "Cozy Nest shares warm and practical home decor ideas, room by room "
        "and season by season. Each list brings 30 ideas with real photos, "
        "practical tips and answers to common questions, so readers can see "
        "a look clearly and copy the parts that suit their home.",
        "",
        "## Categories",
        "",
    ]
    for cat, items in categories_of(articles).items():
        lines.append(f"- [{cat} Ideas]({SITE_URL}/categories/{cat_slug(cat)}/) "
                     f"with {len(items)} idea list{'s' if len(items) != 1 else ''}")
    lines += ["", "## Latest lists", ""]
    for a in articles[:12]:
        m = a["meta"]
        lines.append(f"- [{m['title']}]({SITE_URL}/posts/{m['slug']}/) "
                     f"{m.get('description', '')}")
    lines += [
        "",
        "## About and trust",
        "",
        f"- [About Cozy Nest]({SITE_URL}/about/)",
        f"- [Editorial Policy]({SITE_URL}/editorial-policy/)",
        f"- [Contact Cozy Nest]({SITE_URL}/contact/)",
        f"- [Cozy Nest on Pinterest]({PINTEREST_URL})",
        "",
    ]
    with open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("llms.txt written")


def main():
    articles = load_articles()
    for a in articles:
        slug = build_article(a, articles)
        n = len(a["meta"].get("images", []))
        print(f"built /posts/{slug}/ ({n} images, {len(a['faqs'])} FAQs)")
    build_home(articles)
    cat_slugs = build_categories(articles)
    pages = load_pages()
    nav_cats = [(c, cat_slug(c)) for c in categories_of(articles)]
    page_slugs = build_pages(pages, nav_cats)
    build_sitemap(articles, cat_slugs, page_slugs)
    build_search_index(articles)
    build_llms(articles)
    print(f"done: {len(articles)} article(s), {len(cat_slugs)} categor(ies), {len(pages)} static page(s), homepage + sitemap written.")


if __name__ == "__main__":
    main()
