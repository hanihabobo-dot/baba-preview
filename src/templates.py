"""Page templates for the Baba Law Firm website.

Three page families, as approved: Home is photographic, the capability and industry
pages are typographic, and the People pages are built around the portraits.
All wording comes from src/content/ (the approved copy); this module adds markup only.
"""
import html
import json
import re
from pathlib import Path

import site_config as C
from markup import inline, plain, strip_arrow, split_lead, split_bold_lead, nowrap

# ---------------------------------------------------------------- small helpers

def esc(s):
    return html.escape(s, quote=True)


# The language being built (set_language). t() gives the translation of a text of the templates or of site_config.py,
# from src/i18n/<code>/ui.json; a text without one stops the build, so no English is left on a translated page.
LANG = C.LANGUAGES[0]
_UI = {}


def set_language(lang):
    global LANG, _UI
    LANG = lang
    _UI = {}
    if lang["code"] != "en":
        path = Path(__file__).resolve().parent / "i18n" / lang["code"] / "ui.json"
        _UI = json.loads(path.read_text(encoding="utf-8"))


def t(text, **values):
    if LANG["code"] != "en":
        if text not in _UI:
            raise SystemExit(f"src/i18n/{LANG['code']}/ui.json: no translation of {text!r}")
        text = _UI[text]
    return text.format(**values) if values else text


def ltr(html_text):
    """A number such as +963 ..., kept left to right inside right-to-left text."""
    return f'<span dir="ltr">{html_text}</span>' if LANG["dir"] == "rtl" else html_text


def slugify(text):
    t = plain(text).lower().replace("&", "and")
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t


ARROW = ('<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
         '<path d="M4 12h15M13.5 6.5 19 12l-5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"/></svg>')
EXT = ('<svg class="ext" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
       '<path d="M14 5h5v5M19 5l-8 8M17 14v5H5V7h5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')
ICON_MAIL = ('<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
             '<path d="M3.75 6.25h16.5v11.5H3.75zM4.5 7l7.5 6 7.5-6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>')
ICON_CHAT = ('<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
             '<path d="M4.25 5.25h15.5v10.5h-8.5l-4.5 3.75v-3.75h-2.5z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>')
ICON_PHONE = ('<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
              '<path d="M7.2 3.75h2.6l1.3 4.1-2 1.5a10.6 10.6 0 0 0 5.6 5.6l1.5-2 4.05 1.3v2.6a2 2 0 0 1-2.2 2A15.9 15.9 0 0 1 5.2 5.95a2 2 0 0 1 2-2.2z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>')

ICON_GLOBE = ('<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
              '<path d="M12 3.75a8.25 8.25 0 1 0 0 16.5 8.25 8.25 0 0 0 0-16.5zM3.75 12h16.5M12 3.75c2.3 2.2 3.5 5 3.5 8.25s-1.2 6.05-3.5 8.25c-2.3-2.2-3.5-5-3.5-8.25s1.2-6.05 3.5-8.25z" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>')

CTA_TARGETS = {
    "Explore Our Capabilities": "capabilities/",
    "Explore Our Industries": "industries/",
    "Contact Us": "contact",
    "Meet Our People": "our-people/",
    "Contact the Firm": "contact",
}


def cta_target(label, default=None):
    """The page a button label of the copy leads to (the label in the language being built)."""
    targets = {t(k): v for k, v in CTA_TARGETS.items()}
    return targets[label] if default is None else targets.get(label, default)


def depth(href):
    d = href.rsplit("/", 1)[0] if "/" in href else ""
    return len(d.split("/")) if d else 0


class Ctx:
    """Build context: the page registry, the parsed documents and the build mode."""

    def __init__(self, pages, production, login=None):
        self.pages = pages                    # key -> page dict
        self.production = production
        self.preview = not production
        self.login = login                    # preview password hash (src/preview-login.json), or None
        self.by_href = {p["href"]: p for p in pages.values()}
        self.cap_by_title = {t(title): s for s, title in C.CAPABILITIES}
        self.ind_by_title = {t(title): s for s, title in C.INDUSTRIES}
        self.optional = list(C.OPTIONAL_CATEGORIES)
        if C.MAP["VERIFIED"]:
            self.optional.append({
                "key": "maps", "name": "Maps",
                "description": "Google Maps on the Contact page. When allowed, the map loads automatically; otherwise it loads only when you choose to load it.",
                # Shown under the register until the cookie scan lists what Google sets (our wording).
                "register_note": "Google Maps (optional): when the map on the Contact page loads, Google may set cookies of its own.",
            })


def rel(frm, to):
    """Relative URL from the page at `frm` to the asset (or the page, with its language folder) at `to`."""
    r = "../" * depth(frm) + to
    return r or "./"


def link(frm, to):
    """Relative URL from the page at `frm` to the page `to` in the same language."""
    return rel(frm, LANG["prefix"] + to)


def canonical(href):
    """Production URL (Dr. Baba's table: lowercase, no extensions). The index pages of a folder keep the trailing
    slash that every menu link uses, so the canonical, the sitemap and the links name one address."""
    return C.DOMAIN + "/" + href


# ---------------------------------------------------------------- media

_ASSET_VERSION = None


def asset_version():
    """Short hash of the stylesheet sources and site.js, added to their addresses as ?v=..., so that a browser or
    host cache never pairs a new page with an older script or stylesheet."""
    global _ASSET_VERSION
    if _ASSET_VERSION is None:
        import hashlib
        root = Path(__file__).resolve().parent
        digest = hashlib.sha256()
        for f in sorted((root / "css").glob("*.css")) + [root.parent / "assets" / "js" / "site.js"]:
            digest.update(f.read_bytes())
        _ASSET_VERSION = digest.hexdigest()[:10]
    return _ASSET_VERSION


_OG_IMAGE = None


def og_image():
    """Absolute address of the share picture, with ?v=<hash of the file>: a redrawn picture (src/make_og_image.py)
    gets a new address, so messaging apps and social sites do not keep showing the old one."""
    global _OG_IMAGE
    if _OG_IMAGE is None:
        import hashlib
        f = Path(__file__).resolve().parent.parent / "assets" / "img" / "og-image.png"
        _OG_IMAGE = f"{C.DOMAIN}/assets/img/og-image.png?v={hashlib.sha256(f.read_bytes()).hexdigest()[:10]}"
    return _OG_IMAGE


def photo_widths(key):
    """Widths of the files {key}-{w}.jpg in C.PHOTO_DIR, ascending; each width must also have an .avif and a .webp."""
    folder = Path(__file__).resolve().parent.parent / C.PHOTO_DIR
    ws = sorted(int(f.stem.rsplit("-", 1)[1]) for f in folder.glob(f"{key}-[0-9]*.jpg"))
    if not ws:
        raise SystemExit(f"No files for photograph '{key}' in {C.PHOTO_DIR}")
    missing = [f"{key}-{w}.{ext}" for w in ws for ext in ("avif", "webp") if not (folder / f"{key}-{w}.{ext}").is_file()]
    if missing:
        raise SystemExit(f"Missing in {C.PHOTO_DIR}: {', '.join(missing)}")
    return ws


def arch_fit(a, ratio=1.25):
    """Inline style that lines a photographed arch up with the arched frame (.arch-crop: width W, height ratio * W,
    a semicircle of radius W/2 on top, so the centre of its curve is W/2 from the left and W/2 from the top).

    With the picture drawn s times the frame's width, the arch centre (cx, cy) lands on the frame's centre when
        left = W/2 - s*W*cx/w        top = W/2 - s*W*cy/w
    The picture must still cover the frame, so left <= 0 and left + s*W >= W: s >= w / (2*cx) and s >= w / (2*(w - cx)).
    The smallest such s keeps the most of the picture and the least difference between the two curves."""
    w, h, cx, cy = a["w"], a["h"], a["cx"], a["cy"]
    s = max(w / (2 * cx), w / (2 * (w - cx)))
    left = 0.5 - s * cx / w                  # in frame widths
    top = 0.5 - s * cy / w                   # in frame widths
    if top > 0 or top + s * h / w < ratio:
        raise SystemExit("arch_fit: the photograph does not cover the frame at this position")
    return (f"position:absolute;max-width:none;width:{s * 100:.2f}%;height:auto;"
            f"left:{left * 100:.2f}%;top:{top / ratio * 100:.2f}%")     # top is a share of the frame's height


def img(key, sizes, frm, eager=False, cls="", dims=None):
    """A self-hosted photograph as seen from the page `frm`: AVIF and WebP sources with a JPEG fallback.
    `dims` (width, height) adds the size attributes, so the page keeps the picture's space before it loads.
    A photograph with "file" uses that key's files (same picture, own alt text and position)."""
    p = C.PHOTOS[key]
    widths = photo_widths(p.get("file", key))
    base = rel(frm, f"{C.PHOTO_DIR}/{p.get('file', key)}")
    srcset = lambda ext: esc(", ".join(f"{base}-{w}.{ext} {w}w" for w in widths))
    fallback = max([w for w in widths if w <= 1600] or widths[:1])
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    if dims:
        c += ' width="{}" height="{}"'.format(*dims)
    if "place" in p:        # set by hand by Hani (alignment tool, removed after use; see git history); wins over the computed fit
        style = "position:absolute;max-width:none;height:auto;width:{width};left:{left};top:{top}".format(**p["place"])
    else:
        style = arch_fit(p["arch"]) if "arch" in p else f'object-position:{p["pos"]}'
    return (f'<picture><source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{srcset("webp")}" sizes="{sizes}">'
            f'<img{c} src="{esc(f"{base}-{fallback}.jpg")}" srcset="{srcset("jpg")}" sizes="{sizes}" '
            f'alt="{esc(t(p["alt"]))}" {load} decoding="async" style="{style}"></picture>')


def jpeg_size(path):
    """(width, height) of a JPEG file, read from its start-of-frame marker."""
    data = Path(path).read_bytes()
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker == 0xFF:          # fill byte before a marker
            i += 1
            continue
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + int.from_bytes(data[i + 2:i + 4], "big")
    raise SystemExit(f"Not a readable JPEG: {path}")


def header_photo(page):
    """The arched photograph beside a page's title (C.PAGE_PHOTOS), or "".
    The frame is 4:5 and at most 320 px wide (240 px below 960 px). object-fit: cover draws a wider photograph at
    the frame's height, so it is drawn wider than the frame: `sizes` gives the drawn width, or browsers would
    pick a file that is too small."""
    key = C.PAGE_PHOTOS.get(page["path"])
    if not key:
        return ""
    folder = Path(__file__).resolve().parent.parent / C.PHOTO_DIR
    w, h = jpeg_size(folder / f"{key}-{photo_widths(key)[-1]}.jpg")
    k = max(1.0, (w / h) / (4 / 5))
    sizes = f"(min-width: 960px) {round(320 * k)}px, {round(240 * k)}px"
    return f'<figure class="head-photo arch-crop">{img(key, sizes, page["href"], eager=True)}</figure>'


def certificate(key, caption, frm):
    """A framed certificate (Our Firm, Our Heritage), with its `caption` in English. The picture and the "View full size" link under the caption both
    open the largest JPEG on its own, where a phone's browser lets the reader zoom in. The picture's link is left out
    of the Tab order (the caption's link does the same job), but it stays a link with the picture's alt text."""
    caption = t(caption)
    folder = Path(__file__).resolve().parent.parent / C.PHOTO_DIR
    largest = f"{key}-{photo_widths(key)[-1]}.jpg"
    full = rel(frm, f"{C.PHOTO_DIR}/{largest}")
    picture = img(key, "(min-width: 500px) 460px, 100vw", frm, dims=jpeg_size(folder / largest))
    return f'''
    <figure class="firm-cert reveal">
      <a class="firm-cert-img" href="{esc(full)}" tabindex="-1">{picture}</a>
      <figcaption class="firm-cert-caption">
        <span>{esc(caption)}</span>
        {link_arrow(full, t("View full size"), hidden_suffix=f": {caption}")}
      </figcaption>
    </figure>'''


def portrait(slug, name, frm, role=""):
    p = C.PORTRAITS[slug]
    if p["src"]:
        base = rel(frm, p["src"])
        return (f'<div class="portrait"><picture>'
                f'<source type="image/avif" srcset="{base}-640.avif 640w, {base}-800.avif 800w" sizes="(min-width: 960px) 30vw, 90vw">'
                f'<source type="image/webp" srcset="{base}-640.webp 640w, {base}-800.webp 800w" sizes="(min-width: 960px) 30vw, 90vw">'
                f'<img src="{base}-800.jpg" width="800" height="1000" alt="{esc(t(", ").join(x for x in (name, role, t(C.SITE_NAME)) if x))}" loading="lazy" decoding="async">'
                f'</picture></div>')
    return (f'<div class="portrait"><div class="portrait-ph" aria-hidden="true">'
            f'<span class="portrait-initials">{p["initials"]}</span></div></div>')


# ---------------------------------------------------------------- links and buttons

def btn(href, label, variant="btn--primary", extra=""):
    return f'<a class="btn {variant}" href="{esc(href)}"{extra}><span>{esc(label)}</span>{ARROW}</a>'


def link_arrow(href, label, extra_cls="", hidden_suffix=""):
    hs = f'<span class="visually-hidden">{esc(hidden_suffix)}</span>' if hidden_suffix else ""
    c = f"link-arrow {extra_cls}".strip()
    return f'<a class="{c}" href="{esc(href)}"><span>{esc(label)}{hs}</span>{ARROW}</a>'


def cta_href(ctx, page, label):
    return link(page["href"], cta_target(label))


# ---------------------------------------------------------------- The Legal 500 (C.LEGAL500; "on": False hides it)

def legal500_on():
    """True once C.LEGAL500 is switched on; stops the build if it is on without the firm's page (or its badge file)."""
    L = C.LEGAL500
    if not L["on"]:
        return False
    if not L["url"].startswith("https://"):
        raise SystemExit('LEGAL500 is on: set "url" to the firm\'s page in The Legal 500 (https://...)')
    if L["badge"] and not (Path(__file__).resolve().parent.parent / L["badge"]).is_file():
        raise SystemExit(f'LEGAL500: badge file not found: {L["badge"]}')
    return True


def legal500_line():
    """Our Firm: a line linking to the firm's page in The Legal 500 (C.LEGAL500["firm_line"]); "" while off."""
    if not legal500_on():
        return ""
    return (f'<p class="cta-line firm-l500"><a class="link-arrow" href="{esc(C.LEGAL500["url"])}" target="_blank" '
            f'rel="noopener"><span>{esc(t(C.LEGAL500["firm_line"]))}<span class="visually-hidden"> {esc(t("(opens in a new tab)"))}'
            f'</span></span>{EXT}</a></p>')


def legal500_mark(frm, cls, label):
    """The firm's page in The Legal 500, opening in a new tab: the badge if one is set, else the wordmark "Legal500"
    in the site's serif ("Legal" regular, "500" bold), which screen readers hear as `label`; "" while off."""
    if not legal500_on():
        return ""
    L = C.LEGAL500
    inner = (f'<img src="{esc(rel(frm, L["badge"]))}" alt="{esc(t(L["badge_alt"]))}" decoding="async">' if L["badge"]
             else f'<span class="l500-word" aria-hidden="true">Legal<span class="l500-num">500</span></span>'
                  f'<span class="visually-hidden">{esc(t(label))}</span>')
    return (f'<a class="{cls}" href="{esc(L["url"])}" target="_blank" rel="noopener">{inner}'
            f'<span class="visually-hidden"> {esc(t("(opens in a new tab)"))}</span></a>')


def email_links(text):
    links = {}
    for addr in (C.EMAIL, C.CAREERS_EMAIL):
        if addr in text:
            links[addr] = f'<a href="mailto:{addr}">{addr}</a>'
    return links


def enquiry_mail_links(text):
    """Every address in `text` as a link with the enquiry subject of C.EMAIL_HREF (a personal address too)."""
    return {m: f'<a href="{esc(C.EMAIL_HREF.replace(C.EMAIL, m))}">{m}</a>'
            for m in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)} or None


def para(text, links=None, cls=""):
    l = email_links(text)
    if links:
        l.update({k: v for k, v in links.items() if k in plain(text)})
    c = f' class="{cls}"' if cls else ""
    return f"<p{c}>{inline(text, l or None)}</p>"


def two_lines(text):
    """'A. B.' -> two spans, so a two-sentence tagline sets on two lines."""
    parts = re.split(r"(?<=\.)\s+(?=\w)", text)
    if len(parts) == 1:
        return inline(text)
    return " ".join(f'<span class="line">{inline(p)}</span>' for p in parts)


def lead_items(items, cls, name_cls, desc_cls, numbered=False, tag="ul"):
    out = []
    for i, it in enumerate(items, 1):
        name, desc = split_lead(it)
        num = f'<span class="{cls}-num" aria-hidden="true">{i:02d}</span>' if numbered else ""
        out.append(f'<li class="{cls}-item">{num}<strong class="{name_cls}">{inline(name)}</strong>'
                   f'<span class="sep"> — </span><span class="{desc_cls}">{inline(desc)}</span></li>')
    return f'<{tag} class="{cls}" role="list">' + "".join(out) + f"</{tag}>"


def render_blocks(ctx, page, blocks, links=None):
    """Generic rendering of paragraphs, lists, sub-headings and arrow links."""
    out = []
    for b in blocks:
        if b.kind == "p":
            out.append(para(b.text, links))
        elif b.kind == "note":
            out.append(f'<p class="italic-line">{inline(b.text, email_links(b.text) or None)}</p>')
        elif b.kind == "h3":
            out.append(f'<h3 class="sub-h">{inline(b.text)}</h3>')
        elif b.kind == "ul":
            if all(split_lead(i)[0] for i in b.items):
                out.append(lead_items(b.items, "svc-list", "svc-name", "svc-desc"))
            else:
                out.append('<ul class="bullets">' + "".join(f"<li>{inline(i)}</li>" for i in b.items) + "</ul>")
        elif b.kind == "cta":
            label = strip_arrow(b.text)
            out.append(f'<p class="cta-line">{link_arrow(cta_href(ctx, page, label), label)}</p>')
    return "\n".join(out)


# ---------------------------------------------------------------- shared blocks

def breadcrumb_html(page):
    crumbs = page["crumbs"]
    items = []
    for i, (label, href) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            items.append(f'<li><span aria-current="page">{esc(label)}</span></li>')
        else:
            items.append(f'<li><a href="{esc(link(page["href"], href))}">{esc(label)}</a></li>')
    return f'<nav class="breadcrumb" aria-label="{esc(t("Breadcrumb"))}"><ol>{"".join(items)}</ol></nav>'


def page_hero(ctx, page, doc, intro_html=None, cls="", show_crumbs=False, title=None):
    crumbs = breadcrumb_html(page) if show_crumbs else ""
    tagline = f'<p class="page-tagline">{inline(doc.tagline)}</p>' if doc.tagline else ""
    intro = intro_html if intro_html is not None else (
        '<div class="page-intro">' + "".join(para(b.text) for b in doc.intro if b.kind == "p") + "</div>" if doc.intro else "")
    photo = header_photo(page)
    if photo:
        cls += " page-hero--photo"
    return f'''
<section class="page-hero page-hero--ivory {cls}" aria-labelledby="page-title">
  <div class="container">
    {crumbs}
    <h1 class="h1 page-title" id="page-title">{esc(title or doc.title)}</h1>
    {tagline}
    {photo}
    {intro}
  </div>
</section>'''


def cta_band(ctx, page, section, statement=None, body_blocks=None, button_label=None, sid="contact"):
    """Closing 'Contact' block: label, statement, sentence and button on navy."""
    blocks = section.blocks if body_blocks is None else body_blocks
    if statement is None:
        h3 = [b for b in blocks if b.kind == "h3"]
        statement = h3[0].text if h3 else section.tagline
    paras = "".join(para(b.text, cls="lead") for b in blocks if b.kind == "p")
    cta = [b for b in blocks if b.kind == "cta"]
    label = strip_arrow(cta[0].text) if cta else button_label or t("Contact Us")
    target = link(page["href"], cta_target(label, "contact"))
    stmt = f'<p class="cta-statement">{inline(statement)}</p>' if statement else ""
    return f'''
<section class="section cta-band cta-band--navy" aria-labelledby="{sid}-title">
  <div class="container cta-inner">
    <div class="cta-text">
      <h2 class="label sec-label" id="{sid}-title">{esc(section.heading)}</h2>
      {stmt}
      {paras}
    </div>
    <div class="cta-actions">{btn(target, label, "btn--light")}</div>
  </div>
</section>'''


def rail_section(ctx, page, s, cls="", body=None, sid=None, links=None, after=""):
    sid = sid or slugify(s.key)
    tagline = f'<p class="sec-tagline">{inline(s.tagline)}</p>' if s.tagline else ""
    content = body if body is not None else render_blocks(ctx, page, s.blocks, links)
    return f'''
<section class="doc-sec rail {cls}" aria-labelledby="{sid}">
  <h2 class="label sec-label" id="{sid}">{esc(s.heading)}</h2>
  <div class="doc-sec-body">
    {tagline}
    <div class="prose">{content}</div>{after}
  </div>
</section>'''


# ---------------------------------------------------------------- home

def render_home(ctx, page):
    d = page["doc"]
    h = page["href"]
    intro = "".join(para(b.text) for b in d.intro if b.kind == "p")
    # The photograph with the tagline at its foot, bottom left, and (C.LEGAL500) the wordmark "Legal500" bottom right,
    # as in the client's mock-up (requests of 25, 29 and 30 November and 2 December 2026); the introduction and buttons
    # follow on navy.
    stage = "hero-stage hero-stage--mark" if legal500_on() else "hero-stage"
    hero = f'''
<section class="hero" aria-labelledby="hero-title">
  <div class="{stage}">
    <div class="hero-media">{img("hero", "100vw", h, eager=True)}</div>
    <div class="container hero-content">
      <h1 class="hero-title" id="hero-title">{two_lines(d.tagline)}</h1>{legal500_mark(h, "hero-mark", "Legal 500")}
    </div>
  </div>
  <div class="container hero-sub">
    <div class="hero-intro">{intro}</div>
    <div class="hero-actions">
      {btn(link(h, "capabilities/"), t("Explore Our Capabilities"), "btn--light")}
      {btn(link(h, "contact"), t("Contact Us"), "btn--ghost-light")}
    </div>
  </div>
</section>'''

    s = d.section("At a Glance")
    glance = f'''
<section class="section section--white home-glance" aria-labelledby="glance-title">
  <div class="container">
    <div class="glance-head">
      <h2 class="label sec-label" id="glance-title">{esc(s.heading)}</h2>
      <p class="sec-tagline">{inline(s.tagline)}</p>
    </div>
    {lead_items(s.blocks[0].items, "glance", "glance-term", "glance-desc")}
  </div>
</section>'''

    s = d.section("A Market Opening to Investment")
    market = f'''
<section class="section home-market" aria-labelledby="market-title">
  <div class="container home-split">
    <figure class="home-split-media arch-crop reveal">{img("door", "(min-width: 960px) 34vw, 220px", h)}</figure>
    <div class="home-split-text reveal">
      <h2 class="label sec-label" id="market-title">{esc(s.heading)}</h2>
      <p class="sec-tagline">{inline(s.tagline)}</p>
      <div class="prose">{"".join(para(b.text) for b in s.blocks if b.kind == "p")}</div>
    </div>
  </div>
</section>'''

    s = d.section("How We Help")
    items = [i for b in s.blocks if b.kind == "ul" for i in b.items]
    helpsec = f'''
<section class="section section--white home-help" aria-labelledby="help-title">
  <div class="container rail">
    <h2 class="label sec-label" id="help-title">{esc(s.heading)}</h2>
    <div>
      <p class="sec-tagline">{inline(s.tagline)}</p>
      {lead_items(items, "stage", "stage-name", "stage-desc", numbered=True)}
      <p class="cta-line">{link_arrow(link(h, "capabilities/"), t("Explore Our Capabilities"))}</p>
    </div>
  </div>
</section>'''

    s = d.section("Why Baba Law Firm")
    why = f'''
<section class="section section--navy home-why" aria-labelledby="why-title">
  <div class="container rail">
    <h2 class="label sec-label" id="why-title">{esc(s.heading)}</h2>
    <div>
      <p class="sec-tagline">{inline(s.tagline)}</p>
      {lead_items(s.blocks[0].items, "why", "why-name", "why-desc")}
    </div>
  </div>
</section>'''

    s = d.section("Industries We Serve")
    ind_items = [b for b in s.blocks if b.kind == "ul"][0].items
    links = []
    for name in ind_items:
        slug = ctx.ind_by_title[plain(name)]
        links.append(f'<li><a class="ind-link" href="{esc(link(h, "industries/" + slug))}"><span>{inline(name)}</span>{ARROW}</a></li>')
    industries = f'''
<section class="section home-industries" aria-labelledby="industries-title">
  <div class="container rail">
    <h2 class="label sec-label" id="industries-title">{esc(s.heading)}</h2>
    <div>
      <p class="sec-tagline">{inline(s.tagline)}</p>
      <div class="prose">{"".join(para(b.text) for b in s.blocks if b.kind == "p")}</div>
      <ul class="ind-links" role="list">{"".join(links)}</ul>
      <p class="cta-line">{link_arrow(link(h, "industries/"), t("Explore Our Industries"))}</p>
    </div>
  </div>
</section>'''

    s = d.section("Our People")
    people = f'''
<section class="section section--sand home-people" aria-labelledby="people-title">
  <div class="container home-people-grid">
    <div class="home-people-head reveal">
      <h2 class="label sec-label" id="people-title">{esc(s.heading)}</h2>
      <p class="sec-tagline">{inline(s.tagline)}</p>
    </div>
    <div class="home-people-text reveal">
      <div class="prose">{"".join(para(b.text) for b in s.blocks if b.kind == "p")}</div>
      <p class="cta-line">{link_arrow(link(h, "our-people/"), t("Meet Our People"))}</p>
    </div>
  </div>
</section>'''

    s = d.section("Contact")
    contact = f'''
<section class="section home-contact" aria-labelledby="contact-title">
  <div class="container home-contact-centre reveal">
    <h2 class="label sec-label" id="contact-title">{esc(s.heading)}</h2>
    <p class="sec-tagline">{inline(s.tagline)}</p>
    {"".join(para(b.text, cls="lead") for b in s.blocks if b.kind == "p")}
    <div class="actions">{btn(link(h, "contact"), t("Contact Us"))}</div>
  </div>
</section>'''
    return hero + glance + market + helpsec + why + industries + people + contact


# ---------------------------------------------------------------- our firm

def render_firm(ctx, page):
    d = page["doc"]
    h = page["href"]
    ps = [b for b in d.intro if b.kind == "p"]
    intro = f'''
    <div class="firm-hero-body">
      {para(ps[0].text, cls="serif-lg firm-hero-lead")}
      <div class="prose firm-hero-text">{"".join(para(b.text) for b in ps[1:])}{legal500_line()}</div>
    </div>'''
    hero = page_hero(ctx, page, d, intro_html=intro, cls="firm-hero")

    # Our Heritage: label in the rail and the story beside it, as Our Leadership and Our Practice below, with
    # Tawfeeq Baba's two certificates under the story. Its arched photograph stands beside the page title since the
    # client's request of 2 December 2026 (PAGE_PHOTOS), as on the other pages.
    s = d.section("Our Heritage")
    certs = f'''
    <div class="firm-certs">{"".join(certificate(key, cap, h) for key, cap in C.FIRM_CERTIFICATES)}
    </div>'''
    heritage = f'''
<div class="section section--white firm-heritage">
  <div class="container">{rail_section(ctx, page, s, after=certs)}</div>
</div>'''

    leadership = d.section("Our Leadership")
    practice = d.section("Our Practice")
    body = f'''
<div class="section firm-body">
  <div class="container">
    {rail_section(ctx, page, leadership)}
    {rail_section(ctx, page, practice)}
  </div>
</div>'''

    a, b = d.section("Working Across Borders"), d.section("How We Work")
    pair = f'''
<section class="section section--sand firm-pair" aria-label="{esc(a.heading)}; {esc(b.heading)}">
  <div class="container firm-pair-grid">
    <div class="firm-pair-col reveal">
      <h2 class="label sec-label" id="{slugify(a.key)}">{esc(a.heading)}</h2>
      <p class="sec-tagline">{inline(a.tagline)}</p>
      <div class="prose">{render_blocks(ctx, page, a.blocks)}</div>
    </div>
    <div class="firm-pair-col reveal">
      <h2 class="label sec-label" id="{slugify(b.key)}">{esc(b.heading)}</h2>
      <p class="sec-tagline">{inline(b.tagline)}</p>
      <div class="prose">{render_blocks(ctx, page, b.blocks)}</div>
    </div>
  </div>
</section>'''
    contact = d.section("Contact Baba Law Firm")
    return hero + heritage + body + pair + cta_band(ctx, page, contact, statement=contact.tagline)


# ---------------------------------------------------------------- people

def person_row(ctx, page, name, blocks, alt=False):
    """A lawyer on Our People: portrait, role, name, credentials, introduction, link."""
    slug = [s for s, n in C.PEOPLE if t(n) == name][0]
    head = blocks[0].text                                   # **Role** \\ credentials
    role, cred = [x.strip() for x in head.split(" \\\\ ", 1)]
    role = plain(role)
    paras = [b for b in blocks[1:] if b.kind == "p"]
    href = link(page["href"], "our-people/" + slug)
    return f'''
      <li class="person-row{' person-row--alt' if alt else ''}">
        <a class="person-portrait" href="{esc(href)}" tabindex="-1" aria-hidden="true">{portrait(slug, name, page["href"], role)}</a>
        <div class="person-text reveal">
          <p class="person-role">{esc(role)}</p>
          <h3 class="h2 person-name"><a href="{esc(href)}">{esc(name)}</a></h3>
          <p class="person-cred">{cred_line(cred)}</p>
          <div class="prose">{"".join(para(p.text) for p in paras)}</div>
          <p class="cta-line">{link_arrow(href, t("View Profile"), hidden_suffix=": " + name)}</p>
        </div>
      </li>'''


def cred_line(text):
    """'A | B' credentials: keep the separator, styled."""
    parts = [inline(p.strip()) for p in text.split("|")]
    return '<span class="cred-sep"> | </span>'.join(f'<span class="cred">{p}</span>' for p in parts)


def render_people(ctx, page):
    d = page["doc"]
    hero = page_hero(ctx, page, d, cls="people-hero")
    lead = d.section("Our Leadership")
    rows, cur = [], None
    for b in lead.blocks:
        if b.kind == "h3":
            cur = [b.text, []]
            rows.append(cur)
        elif cur:
            cur[1].append(b)
    people_html = "".join(person_row(ctx, page, n, bl, alt=i % 2 == 1) for i, (n, bl) in enumerate(rows))
    leadership = f'''
<section class="section section--white people-list" aria-labelledby="our-leadership">
  <div class="container">
    <h2 class="label sec-label people-list-label" id="our-leadership">{esc(lead.heading)}</h2>
    <ul class="people-rows" role="list">{people_html}
    </ul>
  </div>
</section>'''
    team = d.section("Our Legal Team")
    team_html = f'''
<div class="section people-team">
  <div class="container">{rail_section(ctx, page, team)}</div>
</div>'''
    contact = d.section("Contact Our Team")
    return hero + leadership + team_html + cta_band(ctx, page, contact, statement=contact.tagline)


def render_profile(ctx, page):
    d = page["doc"]
    slug = page["slug"]
    role, cred = [x.strip() for x in d.intro[0].text.split(" \\\\ ", 1)]
    hero = f'''
<section class="profile-hero" aria-labelledby="page-title">
  <div class="container">{breadcrumb_html(page)}</div>
  <div class="container profile-grid">
    <div class="profile-head">
      <p class="profile-role">{esc(plain(role))}</p>
      <h1 class="h1 profile-name" id="page-title">{esc(d.title)}</h1>
      <p class="profile-cred">{cred_line(cred)}</p>
    </div>
    <div class="profile-portrait">{portrait(slug, d.title, page["href"], plain(role))}</div>
  </div>
</section>'''

    bio = d.section("Profile")
    facts = []
    for s in d.sections:
        if s.key in ("Profile", "Contact"):
            continue
        sid = slugify(s.key)
        if s.key.startswith("Areas of"):
            items = s.blocks[0].items
            body = '<ul class="fact-list" role="list">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"
        elif s.key == "Professional Background":
            rows = []
            for b in s.blocks:
                parts = b.text.split(" \\\\ ")
                when = plain(parts[0])
                rest = "".join(f'<span class="tl-line">{inline(x)}</span>' for x in parts[1:])
                rows.append(f'<li class="tl-item"><strong class="tl-when">{esc(when)}</strong>{rest}</li>')
            body = '<ol class="timeline" role="list">' + "".join(rows) + "</ol>"
        elif s.key == "Education":
            rows = []
            for b in s.blocks:
                parts = b.text.split(" \\\\ ")
                lines = "".join(f'<span class="edu-line">{inline(x)}</span>' for x in parts[1:])
                rows.append(f'<li class="edu-item"><strong class="edu-degree">{inline(plain(parts[0]))}</strong>{lines}</li>')
            body = '<ul class="edu-list" role="list">' + "".join(rows) + "</ul>"
        elif s.key == "Languages":
            body = "".join(f'<p class="langs">{cred_line(b.text)}</p>' for b in s.blocks)
        else:   # memberships
            body = "".join(para(b.text) for b in s.blocks)
        facts.append(f'<section class="fact" aria-labelledby="{sid}"><h2 class="fact-title" id="{sid}">{esc(s.heading)}</h2>{body}</section>')

    body = f'''
<div class="section section--white profile-body">
  <div class="container profile-grid">
    <section class="profile-bio" aria-labelledby="profile">
      <h2 class="label sec-label" id="profile">{esc(bio.heading)}</h2>
      <div class="prose">{"".join(para(b.text) for b in bio.blocks)}</div>
    </section>
    <div class="profile-facts">{"".join(facts)}</div>
  </div>
</div>'''
    contact = d.section("Contact")
    # **Baba Law Firm** \\ Damascus, Syria \\ Email: info@babalawfirm.net (the email line since 29 October;
    # the notes allow a personal address instead, which is linked the same way)
    firm, place, *more = [plain(x).strip() for x in contact.blocks[0].text.split(" \\\\ ")]
    more_html = "".join(f'<p class="lead profile-contact-line">{inline(x, enquiry_mail_links(x))}</p>' for x in more)
    label = strip_arrow([b for b in contact.blocks if b.kind == "cta"][0].text)
    band = f'''
<section class="section cta-band cta-band--navy profile-contact" aria-labelledby="contact-title">
  <div class="container cta-inner">
    <div class="cta-text">
      <h2 class="label sec-label" id="contact-title">{esc(contact.heading)}</h2>
      <p class="cta-statement">{esc(firm)}</p>
      <p class="lead">{esc(place)}</p>{more_html}
    </div>
    <div class="cta-actions">{btn(link(page["href"], cta_target(label)), label, "btn--light")}</div>
  </div>
</section>'''
    return hero + body + band


# ---------------------------------------------------------------- capabilities and industries

def related_band(ctx, page, sections):
    cols = []
    for s in sections:
        kind = "capabilities" if s.key == "Related Capabilities" else "industries"
        lookup = ctx.cap_by_title if kind == "capabilities" else ctx.ind_by_title
        items = []
        for name in s.blocks[0].items:
            slug = lookup[plain(name)]
            items.append(f'<li><a class="related-link" href="{esc(link(page["href"], kind + "/" + slug))}"><span>{inline(name)}</span>{ARROW}</a></li>')
        sid = slugify(s.key)
        cols.append(f'''
    <section class="related-col" aria-labelledby="{sid}">
      <h2 class="label sec-label" id="{sid}">{esc(s.heading)}</h2>
      <ul class="related-list" role="list">{"".join(items)}</ul>
    </section>''')
    return f'''
<div class="section section--sand related-band">
  <div class="container related-grid{' related-grid--single' if len(cols) == 1 else ''}">{"".join(cols)}
  </div>
</div>'''


def render_practice(ctx, page):
    d = page["doc"]
    kind = page["type"]
    hero = page_hero(ctx, page, d, cls="practice-hero", show_crumbs=True,
                     intro_html='<div class="page-intro practice-intro">' +
                     "".join(para(b.text, cls="lead" if i == 0 else "") for i, b in enumerate(d.intro)) + "</div>")
    secs = []
    for s in d.sections:
        if s.key in ("Related Capabilities", "Related Industries", "Contact"):
            continue
        if s.key == "How We Assist":
            intro = "".join(para(b.text, cls="svc-intro") for b in s.blocks if b.kind == "p")
            lists = "".join(lead_items(b.items, "svc-list", "svc-name", "svc-desc") for b in s.blocks if b.kind == "ul")
            secs.append(rail_section(ctx, page, s, cls="doc-sec--assist", body=intro + lists))
        elif s.key.startswith("Key Legal Issues"):
            rows = []
            for b in s.blocks:
                lead, rest = split_bold_lead(b.text)
                rows.append(f'<p class="issue"><strong class="issue-lead">{inline(lead)}</strong> {inline(rest)}</p>'
                            if lead else para(b.text))
            secs.append(rail_section(ctx, page, s, cls="doc-sec--issues", body='<div class="issues">' + "".join(rows) + "</div>"))
        else:
            secs.append(rail_section(ctx, page, s))
    body = f'''
<div class="section section--white practice-body">
  <div class="container">{"".join(secs)}
  </div>
</div>'''
    related = related_band(ctx, page, [s for s in d.sections if s.key.startswith("Related ")])
    contact = d.section("Contact")
    return hero + body + related + cta_band(ctx, page, contact)


NUMBER_WORDS = {w: n for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty".split())}


def render_index(ctx, page):
    kind = page["type"]            # cap-index | ind-index
    items = C.CAPABILITIES if kind == "cap-index" else C.INDUSTRIES
    folder = "capabilities/" if kind == "cap-index" else "industries/"
    titles = dict(items)

    def row(i, slug, tag):
        doc = ctx.pages[folder + slug]["doc"]
        return f'''
      <li><a class="cap-row" href="{esc(link(page["href"], folder + slug))}">
        <span class="cap-row-num" aria-hidden="true">{i:02d}</span>
        <{tag} class="cap-row-title">{esc(t(titles[slug]))}</{tag}>
        <p class="cap-row-desc">{inline(doc.tagline)}</p>
        <span class="cap-row-arrow">{ARROW}</span>
      </a></li>'''

    jump = ""
    if kind == "ind-index":
        rows = "".join(row(i, slug, "h2") for i, (slug, _) in enumerate(items, 1))
        body = f'''
    <ol class="cap-rows" role="list">{rows}
    </ol>'''
    else:
        # Capabilities: four groups, each page exactly once, with links to the groups at the top.
        grouped = [s for _, slugs in C.CAPABILITY_GROUPS for s in slugs]
        if sorted(grouped) != sorted(titles):
            raise ValueError("CAPABILITY_GROUPS must list every capability exactly once")
        chips = "".join(f'<li><a class="chip" href="#{slugify(g)}">{esc(t(g))}</a></li>' for g, _ in C.CAPABILITY_GROUPS)
        jump = f'''
      <nav class="chips cap-jump" aria-label="{esc(t("Capability groups"))}">
        <ul role="list">{chips}</ul>
      </nav>'''
        groups, n = [], 0
        for g, slugs in C.CAPABILITY_GROUPS:
            rows = "".join(row(n + i, slug, "h3") for i, slug in enumerate(slugs, 1))
            n += len(slugs)
            groups.append(f'''
    <section class="cap-group" aria-labelledby="{slugify(g)}">
      <h2 class="label sec-label cap-group-title" id="{slugify(g)}">{esc(t(g))}</h2>
      <ol class="cap-rows" role="list">{rows}
      </ol>
    </section>''')
        body = "".join(groups)
    d = page["doc"]
    # The introduction may give the number of entries in words ("seventeen areas of practice"): the build stops if
    # an entry is added or removed and the sentence is not changed with it.
    said = re.search(r"\b([A-Za-z]+|\d+) areas of practice\b", " ".join(b.src for b in d.intro if b.kind == "p"))
    if said and (int(said[1]) if said[1].isdigit() else NUMBER_WORDS.get(said[1].lower())) != len(items):
        raise ValueError(f'{page["href"]}: the introduction says "{said[0]}", but {len(items)} entries are listed')
    photo = header_photo(page)
    tagline = f'<p class="page-tagline">{inline(d.tagline)}</p>' if d.tagline else ""
    intro = ('<div class="page-intro index-intro">' + "".join(para(b.text, cls="lead") for b in d.intro if b.kind == "p")
             + "</div>") if d.intro else ""
    # Title, tagline, photograph, introduction, then the links to the groups: the order on a phone. From 600 px the
    # photograph stands in the left column, with the text beside it, as on the other pages with a header photograph
    # (40-practice.css). The closing Contact block follows the lists (client request of 24 November 2026).
    return f'''
<section class="index-page{' index-page--photo' if photo else ''}" aria-labelledby="page-title">
  <div class="container">
    {breadcrumb_html(page)}
    <div class="index-head">
      <h1 class="h1 page-title" id="page-title">{esc(page["h1"])}</h1>
      {tagline}
      {photo}
      {intro}{jump}
    </div>{body}
  </div>
</section>''' + cta_band(ctx, page, d.section("Contact"))


# ---------------------------------------------------------------- contact

def render_contact(ctx, page):
    d = page["doc"]
    h = page["href"]
    # Section order as the client set it on 21 November: Contact (hero) -> Get in Touch -> Contact Details ->
    # Send an Enquiry -> What Happens Next -> Visit Our Office. The hero holds the title, the tagline and the two
    # introductory paragraphs, which stand beside the arched photograph from 960 px (as on the index pages).
    welcome = "".join(para(b.text) for b in d.intro if b.kind == "p")
    hero = page_hero(ctx, page, d, cls="contact-hero",
                     intro_html=f'<div class="page-intro contact-welcome">{welcome}</div>' if welcome else "")

    git = d.section("Get in Touch")
    ps = [b for b in git.blocks if b.kind == "p"]
    ctas = [strip_arrow(b.text) for b in git.blocks if b.kind == "cta"]
    # Blocks as supplied: introduction, "Send Us an Email ->", "Contact Us on WhatsApp ->", caution. Two buttons only,
    # without the address or the number on them (client request of 23 November); both are in the menu and the footer.
    if len(ps) != 2 or len(ctas) != 2:
        raise ValueError("Get in Touch: expected an introduction, two buttons and the caution")
    intro_p, notice_p = ps
    methods = f'''
      <ul class="methods" role="list">
        <li><a class="method" href="{esc(C.EMAIL_HREF)}">
          <span class="method-icon">{ICON_MAIL}</span>
          <span class="method-label">{esc(ctas[0])}</span>
          <span class="method-arrow">{ARROW}</span>
        </a></li>
        <li><a class="method" href="{esc(C.WHATSAPP_HREF)}" rel="noopener">
          <span class="method-icon">{ICON_CHAT}</span>
          <span class="method-label">{esc(ctas[1])}</span>
          <span class="method-arrow">{ARROW}</span>
        </a></li>
      </ul>'''
    git_html = f'''
    <section class="contact-git" aria-labelledby="get-in-touch">
      <h2 class="label sec-label" id="get-in-touch">{esc(git.heading)}</h2>
      <p class="sec-tagline">{inline(git.tagline)}</p>
      {para(intro_p.text, cls="contact-git-intro")}
      {methods}
    </section>'''

    det = d.section("Contact Details")
    # In the order of the copy (client request of 23 November): name, address, P.O. Box, Telephone, Mobile (added on
    # 3 December 2026), Fax. A line "Label: value" shows its label like Telephone; the telephone and mobile numbers are
    # links, and a number that is not in C.PHONES (or, for Mobile, not C.WHATSAPP_DISPLAY) stops the build.
    firm, *lines = det.blocks[0].text.split(" \\\\ ")
    office_lines = []
    for line in lines:
        label, sep, value = line.partition(": ")
        if not sep:
            office_lines.append(nowrap(esc(line)))
            continue
        if label == t("Telephone"):
            value_html = '<span class="cred-sep"> | </span>'.join(
                f'<a href="tel:{dict(C.PHONES)[n.strip()]}">{esc(n.strip())}</a>' for n in value.split("|"))
        elif label == t("Mobile"):
            if value.strip() != C.WHATSAPP_DISPLAY:
                raise ValueError(f"Contact Details: Mobile {value!r} is not WHATSAPP_DISPLAY in site_config.py")
            value_html = f'<a href="tel:{C.MOBILE_TEL}">{esc(value.strip())}</a>'
        else:
            value_html = ltr(esc(value))
        office_lines.append(f'<span class="office-label">{esc(label)}:</span> {value_html}')
    office_html = "".join(f'\n        <p class="office-line">{x}</p>' for x in office_lines)
    det_html = f'''
    <section class="contact-details" aria-labelledby="contact-details">
      <h2 class="label sec-label" id="contact-details">{esc(det.heading)}</h2>
      <p class="sec-tagline">{inline(det.tagline)}</p>
      <address class="office-card">
        <p class="office-firm">{esc(plain(firm))}</p>{office_html}
      </address>
    </section>'''
    top = f'''
<section class="section section--white contact-top" aria-label="{esc(git.heading)}; {esc(det.heading)}">
  <div class="container contact-top-grid">
    {git_html}{det_html}
  </div>
</section>'''

    enq = d.section("Send an Enquiry")
    # Blocks as supplied: introduction, the fields, then the lines after the form. The contact line that stood above
    # the form was removed on the client's request of 23 November.
    fields_at = next(i for i, b in enumerate(enq.blocks) if b.kind == "ul")
    before = [b for b in enq.blocks[:fields_at] if b.kind == "p"]
    fields = enq.blocks[fields_at].items
    form = enquiry_form(ctx, page, fields)
    after = "".join(para(b.text, cls="form-after") for b in enq.blocks[fields_at:] if b.kind == "p")
    # The caution of Get in Touch is shown once, directly beneath the form (review of 24 September), where it is
    # read before the enquiry is sent.
    nxt = d.section("What Happens Next")
    steps = lead_items(nxt.blocks[0].items, "steps", "step-name", "step-desc", numbered=True, tag="ol")
    enquiry = f'''
<section class="section enquiry" aria-label="{esc(enq.heading)}; {esc(nxt.heading)}">
  <div class="container enquiry-grid">
    <section class="enquiry-main" aria-labelledby="send-an-enquiry">
      <h2 class="label sec-label" id="send-an-enquiry">{esc(enq.heading)}</h2>
      <p class="sec-tagline">{inline(enq.tagline)}</p>
      {para(before[0].text, cls="enquiry-intro")}
      {form}
      {para(notice_p.text, cls="contact-caution")}
      <div class="form-after-wrap">{after}</div>
    </section>
    <section class="enquiry-next" aria-labelledby="what-happens-next">
      <h2 class="label sec-label" id="what-happens-next">{esc(nxt.heading)}</h2>
      <p class="sec-tagline">{inline(nxt.tagline)}</p>
      {steps}
    </section>
  </div>
</section>'''

    visit = d.section("Visit Our Office")
    visit_ps = [b for b in visit.blocks if b.kind == "p" and not b.text.startswith("[")]
    other = d.section("Other Enquiries")
    oname, otext = split_lead(other.blocks[0].items[0])
    # "please visit Careers →": the last word is the link to the Careers page
    otext_plain = strip_arrow(otext)
    head, last = otext_plain.rsplit(" ", 1)
    other_html = (f'<p class="other-line"><strong>{inline(oname)}</strong><span class="sep"> — </span>'
                  f'{inline(head)} <a class="inline-arrow" href="{esc(link(h, "careers"))}">{esc(last)}{ARROW}</a></p>')
    visit_html = f'''
<section class="section visit" aria-labelledby="visit-our-office">
  <div class="visit-band on-dark">
    <div class="visit-band-media" aria-hidden="true">{img("panorama", "100vw", h)}</div>
    <div class="container visit-band-text">
      <h2 class="label sec-label" id="visit-our-office">{esc(visit.heading)}</h2>
      <p class="sec-tagline">{inline(visit.tagline)}</p>
    </div>
  </div>
  <div class="container visit-grid">
    <div class="visit-text">
      <div class="prose">{"".join(para(b.text) for b in visit_ps)}</div>
      <section class="other-enquiries" aria-labelledby="other-enquiries">
        <h2 class="label sec-label" id="other-enquiries">{esc(other.heading)}</h2>
        {other_html}
      </section>{quick_contact(h)}
    </div>
    <div class="visit-map">{map_block(ctx, page)}</div>
  </div>
</section>'''
    return hero + top + enquiry + visit_html


def quick_contact(h):
    """Quick Contact (client request of 21 November): a QR code that opens an email to the firm, beside the map.
    Computers only — CSS hides it on phones and tablets, where the Send Us an Email button above is tapped instead.
    The SVG is generated locally by src/make_email_qr.py from C.EMAIL_HREF; no QR service is called."""
    return f'''
      <section class="quick-contact" aria-labelledby="quick-contact">
        <h2 class="label sec-label" id="quick-contact">{esc(t("Quick Contact"))}</h2>
        <p class="quick-contact-text">{esc(t("Scan the QR code to email us directly."))}</p>
        <div class="quick-contact-card">
          <img class="quick-contact-qr" src="{esc(rel(h, "assets/img/qr/email-qr.svg"))}" width="168" height="168" alt="{esc(t("QR code to email Baba Law Firm at {email}", email=C.EMAIL))}" loading="lazy" decoding="async">
          <a class="quick-contact-mail" href="{esc(C.EMAIL_HREF)}">{C.EMAIL}</a>
        </div>
      </section>'''


def policy_link(frm):
    """The words "Cookie Policy" as a link to that page."""
    return f'<a href="{esc(link(frm, "cookie-policy"))}">{esc(t("Cookie Policy"))}</a>'


def map_block(ctx, page):
    if C.MAP["VERIFIED"]:
        lat, lng = C.MAP["LAT"], C.MAP["LNG"]
        src = f"https://maps.google.com/maps?q={lat},{lng}&z=17&output=embed" + ("" if LANG["code"] == "en" else f"&hl={LANG['code']}")
        directions = f"https://www.google.com/maps/dir/?api=1&destination={lat},{lng}"
        note = t("Loading the map connects to Google, which may set cookies. See our {link}.", link=policy_link(page["href"]))
        return f'''
      <div class="contact-map" data-map data-map-src="{esc(src)}" data-map-title="{esc(t("Google Map: Baba Law Firm, Damascus"))}">
        <div class="contact-map-ph">
          <p class="contact-map-addr">{nowrap(esc(t(C.ADDRESS_LINE)))}</p>
          <button type="button" class="btn btn--light btn--sm" data-map-load><span>{esc(t("Load Google Map"))}</span></button>
          <p class="contact-map-note">{note}</p>
        </div>
      </div>
      <p class="map-directions"><a class="link-arrow" href="{esc(directions)}" target="_blank" rel="noopener"><span>{esc(t("Get Directions"))}<span class="visually-hidden"> {esc(t("(opens in a new tab)"))}</span></span>{EXT}</a></p>'''
    note = ('<p class="preview-note">Preview: the map and a “Get Directions” link will be added once the exact office location is confirmed.</p>'
            if ctx.preview else "")
    return f'''
      <div class="map-pending">
        <div class="map-pending-media" aria-hidden="true">{img("panorama", "(min-width: 960px) 50vw, 100vw", page["href"])}</div>
        <div class="map-pending-text">
          <p class="map-pending-firm">{esc(t(C.SITE_NAME))}</p>
          <p class="map-pending-addr">{nowrap(esc(t(C.ADDRESS_LINE)))}</p>
          {note}
        </div>
      </div>'''


def enquiry_form(ctx, page, fields):
    """The enquiry form, with the labels exactly as supplied."""
    def label_parts(raw):
        req = raw.endswith(" *")
        return (raw[:-2] if req else raw), req

    def field(fid, raw, control, full=False, name_attr=None):
        lab, req = label_parts(raw)
        star = ' <span class="req" aria-hidden="true">*</span>' if req else ""
        return (f'<div class="field{" field--full" if full else ""}" data-label="{esc(lab)}">'
                f'<label for="{fid}">{esc(lab)}{star}</label>{control}'
                f'<p class="field-error" id="{fid}-error"></p></div>')

    names = [plain(x) for x in fields]
    def option(text):
        # The value stays English in every language, so the firm's enquiry emails read the same.
        value = "" if LANG["code"] == "en" else f' value="{esc(text)}"'
        return f"<option{value}>{esc(t(text))}</option>"

    area_opts = "".join(option(title) for _, title in C.CAPABILITIES) + option("Other")
    lang_opts = "".join(option(l) for l in ("Arabic", "English", "French"))
    ack_label = [x for x in fields if split_lead(x)[0]][0]         # **Privacy acknowledgement *** — ...
    ack_title, ack_text = split_lead(ack_label)
    ack_title = plain(ack_title)
    pp = link(page["href"], "privacy-policy")
    ack_html = inline(ack_text, {t("Privacy Policy"): f'<a href="{esc(pp)}" target="_blank" rel="noopener">{esc(t("Privacy Policy"))}<span class="visually-hidden"> {esc(t("(opens in a new tab)"))}</span></a>'})
    req_ack = ack_title.endswith(" *")
    ack_legend = ack_title[:-2] if req_ack else ack_title

    def inp(fid, name, typ="text", req=False, auto="", extra=""):
        r = " required" if req else ""
        a = f' autocomplete="{auto}"' if auto else ""
        return f'<input class="input" type="{typ}" id="{fid}" name="{name}"{r}{a} aria-describedby="{fid}-error"{extra}>'

    # Where the form sends: a form service (C.FORM_ENDPOINT), else on the live site the firm's own PHP script
    # (C.FORM_HANDLER, written by build.py). The preview sends nothing and says so.
    target = C.FORM_ENDPOINT or (rel(page["href"], C.FORM_HANDLER) if ctx.production and C.FORM_HANDLER else "")
    endpoint = f' action="{esc(target)}" data-endpoint="{esc(target)}"' if target else ""
    preview = (' data-preview="true"' if ctx.preview and not target else "")
    # The live site with neither: the enquiry goes into a new email in the visitor's own email app
    # (assets/js/site.js), never a "Thank you" for a message that was not sent.
    by_email = not ctx.preview and not target
    mailto = f' data-mailto="{esc(C.EMAIL)}"' if by_email else ""
    # The maxlength values match the longest lengths that src/php/enquiry.php accepts (FIELDS there). The hidden
    # spam-trap field below is named "extra" (TRAP there), a name that autofill and password managers leave alone.
    rows = [
        '<div class="form-row form-row--2">'
        + field("enq-name", names[0], inp("enq-name", "name", req=True, auto="name", extra=' autocapitalize="words" maxlength="200"'))
        + field("enq-org", names[1], inp("enq-org", "organisation", auto="organization", extra=' maxlength="200"'))
        + "</div>",
        '<div class="form-row form-row--2">'
        + field("enq-email", names[2], inp("enq-email", "email", "email", req=True, auto="email", extra=' spellcheck="false" maxlength="254"'))
        + field("enq-tel", names[3], inp("enq-tel", "telephone", "tel", auto="tel", extra=' inputmode="tel" maxlength="40"'))
        + "</div>",
        '<div class="form-row form-row--2">'
        + field("enq-area", names[4], f'<select class="select" id="enq-area" name="area" aria-describedby="enq-area-error"><option value="">{esc(t("Select…"))}</option>{area_opts}</select>')
        + field("enq-lang", names[5], f'<select class="select" id="enq-lang" name="language" aria-describedby="enq-lang-error"><option value="">{esc(t("Select…"))}</option>{lang_opts}</select>')
        + "</div>",
        field("enq-subject", names[6], inp("enq-subject", "subject", req=True, extra=' maxlength="200"'), full=True),
        field("enq-message", names[7], '<textarea class="textarea" id="enq-message" name="message" required maxlength="8000" aria-describedby="enq-message-error" rows="7"></textarea>', full=True),
        f'''<fieldset class="field field--consent" data-label="{esc(ack_legend)}">
          <legend>{esc(ack_legend)}{' <span class="req" aria-hidden="true">*</span>' if req_ack else ""}</legend>
          <label class="check"><input type="checkbox" id="enq-privacy" name="privacy" value="yes"{" required" if req_ack else ""} aria-describedby="enq-privacy-error"><span>{ack_html}</span></label>
          <p class="field-error" id="enq-privacy-error"></p>
        </fieldset>''',
    ]
    mail_link = f'<a href="{esc(C.EMAIL_HREF)}">{C.EMAIL}</a>'
    by_email_note = (f'''
      <div class="form-failure form-mailto" id="enquiry-mailto" tabindex="-1" hidden role="status">
        <p class="form-success-title">{esc(t("One more step"))}</p>
        <p>{t("""Your enquiry is ready in a new email to {address}. Please press Send in your email app. If no email opened,
        write to {email} or call {phones}.""", address=C.EMAIL, email=mail_link, phones=tel_links("cred-sep"))}</p>
      </div>''' if by_email else "")
    submit_label = esc(t("Submit Enquiry"))
    preview_note = t("Preview: this form is not yet connected, so no message has been sent. "
                     "On the live website, enquiries are delivered to {email}.", email=C.EMAIL)
    success_note = f'<p class="preview-note">{preview_note}</p>' if preview else ""
    return f'''
      <form class="form enquiry-form" id="enquiry-form" method="post" novalidate data-form data-success="enquiry-success"{endpoint}{preview}{mailto} aria-labelledby="send-an-enquiry">
        <div class="error-summary" data-error-summary tabindex="-1" hidden role="alert"></div>
        {"".join(rows)}
        <div class="hp" aria-hidden="true"><label for="enq-extra">{esc(t("Leave this field empty"))}</label><input type="text" id="enq-extra" name="extra" tabindex="-1" autocomplete="off"></div>
        <div class="form-submit"><button class="btn btn--primary" type="submit"><span>{submit_label}</span>{ARROW}</button></div>
      </form>
      <div class="form-success" id="enquiry-success" tabindex="-1" hidden role="status">
        <p class="form-success-title">{esc(t("Thank you."))}</p>
        <p>{esc(t("We will review your message and contact you to discuss how we may assist."))}</p>
        {success_note}
      </div>
      <div class="form-failure" id="enquiry-failure" tabindex="-1" hidden role="alert">
        <p>{t("Your enquiry could not be sent. Please email {email} or call {phones}.", email=mail_link, phones=tel_links("cred-sep"))}</p>
      </div>{by_email_note}'''


# ---------------------------------------------------------------- legal pages, careers, sitemap, 404

def legal_heading(text):
    m = re.match(r"^(\d+)\.\s+(.*)$", text)
    if m:
        return f'<span class="legal-num">{m.group(1)}.</span> {esc(m.group(2))}', m.group(2)
    return esc(text), text


def render_legal(ctx, page):
    d = page["doc"]
    h = page["href"]
    meta = ""
    intro_blocks = list(d.intro)
    if intro_blocks and intro_blocks[0].kind == "p" and intro_blocks[0].src.startswith("Effective from"):
        meta = f'<div class="legal-meta"><p class="legal-updated"><span>{esc(intro_blocks[0].text)}</span></p></div>'
        intro_blocks = intro_blocks[1:]
    hero = page_hero(ctx, page, d, intro_html=meta, cls="legal-hero")

    links = {
        t(name): f'<a href="{esc(link(h, target))}">{esc(t(name))}</a>'
        for name, target in (("Contact page", "contact"), ("Cookie Policy", "cookie-policy"), ("Privacy Policy", "privacy-policy"))
    }
    settings = t("Cookie Settings")
    settings_btn = f'<button type="button" class="inline-link" data-cookie-settings>{esc(settings)}</button>'
    toc, secs = [], []
    for s in d.sections:
        sid = slugify(re.sub(r"^\d+\.\s+", "", s.key))
        head_html, head_text = legal_heading(s.heading)
        num = re.match(r"^(\d+)\.", s.heading)
        toc_num = f'<span class="legal-toc-num">{num.group(1)}</span>' if num else ""
        toc.append(f'<li><a href="#{sid}">{toc_num}<span class="legal-toc-text">{esc(head_text)}</span></a></li>')
        parts = []
        if s.tagline:
            parts.append(f'<p class="italic-line">{inline(s.tagline, email_links(s.tagline) or None)}</p>')
        if s.key == "Contact Information":
            parts.append(legal_address(d, s))
        else:
            for b in s.blocks:
                if b.kind == "p":
                    l = {k: v for k, v in links.items() if k in b.text and k != d.title}
                    if settings + " →" in b.text:
                        l[settings + " →"] = settings_btn
                    elif settings in b.text:
                        l[settings] = settings_btn
                    parts.append(para(b.text, l))
                elif b.kind == "ul":
                    parts.append('<ul class="legal-list bullets">' + "".join(f"<li>{inline(i)}</li>" for i in b.items) + "</ul>")
                elif b.kind == "h3":
                    parts.append(f'<h3 class="legal-h3">{inline(b.text)}</h3>')
        secs.append(f'<section class="legal-section" aria-labelledby="{sid}"><h2 class="legal-h2" id="{sid}">{head_html}</h2>{"".join(parts)}</section>')
    intro_html = "".join(para(b.text, {k: v for k, v in links.items() if k in b.text and k != d.title}) for b in intro_blocks)
    intro_sec = f'<div class="legal-intro">{intro_html}</div>' if intro_html else ""
    toc_list = "".join(toc)
    return hero + f'''
<div class="section legal-body">
  <div class="container legal-layout">
    <div class="legal-toc-col">
      <nav class="legal-toc" aria-labelledby="toc-title">
        <p class="legal-toc-title" id="toc-title">{esc(t("On this page"))}</p>
        <ol class="legal-toc-list" role="list">{toc_list}</ol>
      </nav>
      <details class="legal-toc-m">
        <summary><span>{esc(t("On this page"))}</span><span class="legal-toc-m-icon" aria-hidden="true"></span></summary>
        <nav aria-label="{esc(t("On this page (collapsed list)"))}"><ol class="legal-toc-list" role="list">{toc_list}</ol></nav>
      </details>
    </div>
    <article class="legal-article">
      {intro_sec}
      {"".join(secs)}
    </article>
  </div>
</div>'''


def legal_address(d, s):
    """Legal Notice > Contact Information, with email and telephone as links."""
    ps = [b.text for b in s.blocks]
    first = '<span class="legal-sep">|</span>'.join(f"<span>{esc(x.strip())}</span>" for x in ps[0].split("|"))
    addr_label, addr = ps[1].split(": ", 1)
    mail_label, mail = ps[2].split(": ", 1)
    tel_label, tels = ps[3].split(": ", 1)
    tel_html = '<span class="legal-sep">|</span>'.join(
        f'<a href="tel:{dict(C.PHONES)[n.strip()]}">{esc(n.strip())}</a>' for n in tels.split("|"))
    return f'''
      <address class="legal-address">
        <p class="legal-address-firm">{first}</p>
        <p>{esc(addr_label)}: {nowrap(esc(addr))}</p>
        <p class="legal-address-contact">{esc(mail_label)}: <a href="mailto:{esc(mail)}">{esc(mail)}</a></p>
        <p class="legal-address-contact">{esc(tel_label)}: {tel_html}</p>
      </address>'''


def render_careers(ctx, page):
    d = page["doc"]
    h = page["href"]
    hero = page_hero(ctx, page, d, cls="careers-hero")
    secs = []
    for s in d.sections:
        if s.key == "What We Look For":
            body = lead_items(s.blocks[0].items, "skills", "skill-name", "skill-desc")
            secs.append(rail_section(ctx, page, s, body=body))
        elif s.key == "Current Opportunities":
            ps = [b for b in s.blocks if not b.text.startswith("[")]
            body = "".join(para(b.text) for b in ps)
            body += ('<div class="vacancies" role="status"><p>'
                     + esc(t("There are currently no advertised vacancies. General applications are welcome.")) + '</p></div>')
            secs.append(rail_section(ctx, page, s, body=body))
        elif s.key == "Apply to Join Us":
            parts = []
            for b in s.blocks:
                if b.kind == "cta":
                    parts.append(f'<div class="actions apply-actions">{btn("mailto:" + C.CAREERS_EMAIL, strip_arrow(b.text))}</div>')
                else:
                    parts.append(para(b.text))
            secs.append(rail_section(ctx, page, s, cls="doc-sec--apply", body="".join(parts)))
        elif s.key == "Applicant Privacy":
            l = {t("Privacy Policy"): f'<a href="{esc(link(h, "privacy-policy"))}">{esc(t("Privacy Policy"))}</a>'}
            secs.append(rail_section(ctx, page, s, links=l))
        else:
            secs.append(rail_section(ctx, page, s))
    return hero + f'''
<div class="section section--white careers-body">
  <div class="container">{"".join(secs)}
  </div>
</div>'''


def render_sitemap(ctx, page):
    h = page["href"]

    def li(href, label):
        return f'<li><a href="{esc(link(h, href))}">{esc(t(label))}</a></li>'
    groups = [
        ("The Firm", [("", "Home"), ("our-firm", "Our Firm"), ("our-people/", "Our People")] +
         [("our-people/" + s, n) for s, n in C.PEOPLE]),
        ("Capabilities", [("capabilities/", "All Capabilities")] + [("capabilities/" + s, n) for s, n in C.CAPABILITIES]),
        ("Industries", [("industries/", "All Industries")] + [("industries/" + s, n) for s, n in C.INDUSTRIES]),
        ("Contact and Information", [("contact", "Contact"), ("careers", "Careers"), ("privacy-policy", "Privacy Policy"),
                                     ("cookie-policy", "Cookie Policy"), ("legal-notice", "Legal Notice")]),
    ]
    cols = "".join(
        f'<section class="sitemap-group" aria-labelledby="sm-{slugify(g)}"><h2 class="label sec-label" id="sm-{slugify(g)}">{esc(t(g))}</h2>'
        f'<ul class="sitemap-list" role="list">{"".join(li(a, b) for a, b in items)}</ul></section>'
        for g, items in groups)
    return f'''
<section class="index-page sitemap-page" aria-labelledby="page-title">
  <div class="container">
    {breadcrumb_html(page)}
    <h1 class="h1 page-title" id="page-title">{esc(t("Sitemap"))}</h1>
    <div class="sitemap-grid">{cols}</div>
  </div>
</section>'''


def render_404(ctx, page):
    links = [("our-firm", "Our Firm"), ("capabilities/", "Capabilities"), ("industries/", "Industries"), ("contact", "Contact")]
    items = "".join(f"<li>{link_arrow(link(page['href'], href) if LANG['prefix'] else href, t(label))}</li>" for href, label in links)
    return f'''
<section class="nf" aria-labelledby="nf-title">
  <div class="container nf-grid">
    <div class="nf-text">
      <h1 class="h1" id="nf-title">{esc(t("Page Not Found"))}</h1>
      <p class="lead">{esc(t("The page you are looking for may have been moved or renamed, or may no longer be available."))}</p>
      <ul class="nf-links" role="list">{items}</ul>
    </div>
    <div class="nf-arch" aria-hidden="true"><div class="nf-arch-frame"><span class="nf-code">404</span></div></div>
  </div>
</section>'''


# ---------------------------------------------------------------- structured data

def firm_node():
    return {
        "@type": "LegalService",
        "@id": C.DOMAIN + "/#firm",
        "name": C.SITE_NAME,
        "url": C.DOMAIN + "/",
        "logo": C.DOMAIN + "/assets/img/logo/baba-law-firm-logo.png",
        "image": og_image(),
        "foundingDate": C.FOUNDING_YEAR,
        "email": C.EMAIL,
        "telephone": C.PHONES[0][0],
        "faxNumber": C.FAX,
        "address": {
            "@type": "PostalAddress",
            "streetAddress": C.STREET,
            "postOfficeBoxNumber": C.PO_BOX,
            "addressLocality": "Damascus",
            "addressCountry": "SY",
        },
        "availableLanguage": ["ar", "en", "fr"],
        "areaServed": {"@type": "Country", "name": "Syria"},
    }


PERSON_SCHEMA = {
    "mohamad-baba": {
        "name": "Mohamad Baba", "honorificPrefix": "Dr.", "jobTitle": "Managing Partner",
        "alumniOf": ["Islamic University of Lebanon", "Fordham University School of Law", "Beirut Arab University"],
        "knowsLanguage": ["ar", "en", "fr"],
        "memberOf": "Syrian Bar Association — Damascus Branch",
    },
    "tawfeeq-baba": {
        "name": "Tawfeeq Baba", "jobTitle": "Senior Counsel",
        "alumniOf": ["University of Aleppo"],
    },
}


def jsonld(ctx, page):
    graph = [firm_node()]
    crumbs = page.get("crumbs") or []
    if crumbs:
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": label, "item": canonical(LANG["prefix"] + href)}
                for i, (label, href) in enumerate(crumbs)
            ],
        })
    url = canonical(page["href"])
    if page["type"] == "profile":
        p = PERSON_SCHEMA[page["slug"]]
        node = {"@type": "Person", "@id": url + "#person", "name": p["name"], "jobTitle": p["jobTitle"],
                "url": url, "worksFor": {"@id": C.DOMAIN + "/#firm"},
                "alumniOf": [{"@type": "CollegeOrUniversity", "name": n} for n in p["alumniOf"]]}
        if "honorificPrefix" in p:
            node["honorificPrefix"] = p["honorificPrefix"]
        if "knowsLanguage" in p:
            node["knowsLanguage"] = p["knowsLanguage"]
        if "memberOf" in p:
            node["memberOf"] = {"@type": "Organization", "name": p["memberOf"]}
        if C.PORTRAITS[page["slug"]]["src"]:
            node["image"] = C.DOMAIN + "/" + C.PORTRAITS[page["slug"]]["src"] + "-800.jpg"
        graph.append(node)
    if page["type"] in ("capability", "industry"):
        graph.append({"@type": "Service", "@id": url + "#service", "name": page["h1"], "serviceType": page["h1"],
                      "url": url, "description": page["seo"]["description"],
                      "provider": {"@id": C.DOMAIN + "/#firm"},
                      "areaServed": {"@type": "Country", "name": "Syria"}})
    if page["type"] == "home":
        graph.append({"@type": "WebSite", "@id": url + "#website", "url": url,
                      "name": t(C.SITE_NAME), "inLanguage": LANG["code"], "publisher": {"@id": C.DOMAIN + "/#firm"}})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>"


# ---------------------------------------------------------------- page shell

def tel_links(sep="footer-sep"):
    """Both telephone numbers, 'A | B', as in the footer and the mobile menu (`sep`: the separator's class)."""
    return f'<span class="{sep}" aria-hidden="true"> | </span>'.join(f'<a href="tel:{tel}">{d}</a>' for d, tel in C.PHONES)


def language_menu(page):
    """The language menu in the header: the same page in each language. It opens without JavaScript (<details>)."""
    path = "" if page["type"] == "404" else page["path"]
    items = "".join(
        f'<li><a href="{esc(rel(page["href"], l["prefix"] + path))}" lang="{l["code"]}" hreflang="{l["code"]}" dir="{l["dir"]}"'
        f'{" aria-current=" + chr(34) + "true" + chr(34) if l is LANG else ""}>{esc(l["name"])}</a></li>' for l in C.LANGUAGES)
    return (f'<details class="lang" data-lang><summary class="lang-button"><span class="visually-hidden">{esc(t("Language"))}: {esc(LANG["name"])}</span>'
            f'{ICON_GLOBE}<span class="lang-short" aria-hidden="true">{esc(LANG["short"])}</span></summary>'
            f'<ul class="lang-list" role="list">{items}</ul></details>')


def header(ctx, page, overlay):
    h = page["href"]
    # One item is current: the page itself when it is in the menu (Sanctions & Compliance), else its section.
    cur = page["path"] if page["path"] in dict(C.PRIMARY_NAV) else page.get("section_href")
    def current(href):
        if href != cur:
            return ""
        return ' aria-current="page"' if href == page["path"] else ' aria-current="true"'
    items = "".join(f'<li><a href="{esc(link(h, href))}"{current(href)}>{esc(t(label))}</a></li>'
                    for href, label in C.PRIMARY_NAV)
    home = link(h, "")
    brand = (f'<a class="brand" href="{esc(home)}"><svg class="brand-logo" viewBox="0 0 1230 314" aria-hidden="true" focusable="false">'
             f'<use href="#baba-logo"/></svg><span class="visually-hidden">{esc(t("Baba Law Firm — home"))}</span></a>')
    return f'''
<a class="skip-link" href="#main">{esc(t("Skip to main content"))}</a>
<header class="site-header{' is-overlay' if overlay else ''}" data-header>
  <div class="container header-inner">
    {brand}
    <nav class="primary-nav" aria-label="{esc(t("Main"))}"><ul class="nav-list" role="list">{items}</ul></nav>
    {language_menu(page)}
    <div class="header-actions">
      <a class="header-icon" href="{esc(C.EMAIL_HREF)}">{ICON_MAIL}<span class="visually-hidden">{esc(t("Email"))} {C.EMAIL}</span></a>
      <a class="header-icon header-icon--chat" href="{esc(C.WHATSAPP_HREF)}" rel="noopener">{ICON_CHAT}<span class="visually-hidden">{esc(t("WhatsApp"))} {ltr(C.WHATSAPP_DISPLAY)}</span></a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" data-menu-open>
        <span class="menu-toggle-label">{esc(t("Menu"))}</span><span class="menu-icon" aria-hidden="true"><span></span><span></span></span>
      </button>
    </div>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu" role="dialog" aria-modal="true" aria-label="{esc(t("Menu"))}" hidden data-menu>
  <div class="mobile-menu-top container">
    {brand.replace('class="brand"', 'class="brand" tabindex="-1"')}
    <button class="menu-close" type="button" data-menu-close><span>{esc(t("Close"))}</span><span class="menu-x" aria-hidden="true"></span></button>
  </div>
  <nav class="container mobile-nav" aria-label="{esc(t("Main menu"))}"><ul class="mobile-nav-list" role="list">{items}</ul></nav>
  <div class="container mobile-menu-foot">
    <ul class="mobile-contact" role="list">
      <li><span class="mobile-contact-label">{esc(t("Email"))}</span><a href="{esc(C.EMAIL_HREF)}">{C.EMAIL}</a></li>
      <li><span class="mobile-contact-label">{esc(t("Mobile"))}</span><a href="tel:{C.MOBILE_TEL}">{C.WHATSAPP_DISPLAY}</a></li>
      <li><span class="mobile-contact-label">{esc(t("Telephone"))}</span><span class="mobile-contact-tels">{tel_links()}</span></li>
    </ul>
  </div>
</div>'''


def footer(ctx, page):
    h = page["href"]
    nav = "".join(f'<li><a href="{esc(link(h, href))}">{esc(t(label))}</a></li>' for href, label in C.FOOTER_NAV)
    legal = "".join(f'<li><a href="{esc(link(h, href))}">{esc(t(label))}</a></li>' for href, label in C.FOOTER_LEGAL)
    return f'''
<footer class="site-footer">
  <div class="ablaq-band" aria-hidden="true"></div>
  <div class="container footer-top">
    <div class="footer-brand">
      <a class="brand" href="{esc(link(h, ''))}"><svg class="brand-logo" viewBox="0 0 1230 314" aria-hidden="true" focusable="false"><use href="#baba-logo"/></svg><span class="visually-hidden">{esc(t("Baba Law Firm — home"))}</span></a>{legal500_mark(h, "footer-l500", "The Legal 500")}
    </div>
    <nav class="footer-nav" aria-label="{esc(t("Footer"))}"><ul role="list">{nav}</ul></nav>
    <ul role="list" class="footer-contact">
      <li><span class="footer-label">{esc(t("Email"))}</span><a href="{esc(C.EMAIL_HREF)}">{C.EMAIL}</a></li>
      <li><span class="footer-label">{esc(t("Mobile"))}</span><a href="tel:{C.MOBILE_TEL}">{C.WHATSAPP_DISPLAY}</a></li>
      <li><span class="footer-label">{esc(t("Telephone"))}</span><span class="footer-tels">{tel_links()}</span></li>
    </ul>
    <address class="footer-address">
      <span class="footer-label">{esc(t("Office"))}</span>
      <span class="footer-firm">{esc(t(C.SITE_NAME))}</span>
      <span>{nowrap(esc(t(C.ADDRESS_LINE)))}</span>
      <span>{esc(t(C.PO_BOX_LINE))}</span>
    </address>
  </div>
  <div class="container footer-bottom">
    <ul role="list" class="footer-legal">{legal}<li><button type="button" class="link-button" data-cookie-settings>{esc(t("Cookie Settings"))}</button></li><li><a href="{esc(link(h, 'sitemap'))}">{esc(t("Sitemap"))}</a></li></ul>
    <p class="footer-copy">&copy; <span data-year>2026</span> {esc(t(C.SITE_NAME))}. {esc(t("All rights reserved."))}</p>
  </div>
</footer>'''


def whatsapp_button():
    """Floating WhatsApp link, bottom right on every page (client notes of 29 October); site.js keeps it clear of the cookie banner."""
    return (f'<a class="wa-float" href="{esc(C.WHATSAPP_HREF)}" rel="noopener" title="{esc(t("WhatsApp"))}" data-wa-float>{ICON_CHAT}'
            f'<span class="visually-hidden">{esc(t("WhatsApp"))} {ltr(C.WHATSAPP_DISPLAY)}</span></a>')


def cookie_ui(ctx, page):
    h = page["href"]
    opt = ctx.optional
    toggles = ""
    if opt:
        rows = "".join(f'''
        <div class="consent-row">
          <div><h3 class="consent-name" id="c-{o["key"]}-l">{esc(t(o["name"]))}</h3><p id="c-{o["key"]}-d">{esc(t(o["description"]))}</p></div>
          <label class="switch"><input type="checkbox" name="{o["key"]}" aria-labelledby="c-{o["key"]}-l" aria-describedby="c-{o["key"]}-d" data-consent-toggle="{o["key"]}"><span class="switch-ui" aria-hidden="true"></span></label>
        </div>''' for o in opt)
        toggles = f'''
      <fieldset class="consent-list">
        <legend class="visually-hidden">{esc(t("Cookie categories"))}</legend>
        <div class="consent-row">
          <div><h3 class="consent-name">{esc(t("Strictly necessary"))}</h3><p>{esc(t("Required for the website to work securely, including the record of your choices here."))}</p></div>
          <span class="consent-fixed">{esc(t("Always on"))}</span>
        </div>{rows}
      </fieldset>'''
    if C.COOKIE_REGISTER:
        trs = "".join(
            f'<tr><th scope="row" data-label="{esc(t("Name"))}"><code>{esc(c["name"])}</code></th>'
            + "".join(f'<td data-label="{esc(t(k))}">{esc(t(c[k.lower()]))}</td>' for k in ("Provider", "Purpose", "Category", "Duration"))
            + "</tr>"
            for c in C.COOKIE_REGISTER)
        heads = "".join(f'<th scope="col">{esc(t(k))}</th>' for k in ("Name", "Provider", "Purpose", "Category", "Duration"))
        register = f'''
      <div class="cookie-table-wrap"><table class="cookie-table">
        <caption class="visually-hidden">{esc(t("Cookie register"))}</caption>
        <thead><tr>{heads}</tr></thead>
        <tbody>{trs}</tbody>
      </table></div>'''
    elif not opt:
        register = f'<p class="register-empty">{esc(t("This website currently sets no cookies and uses no similar technologies."))}</p>'
    else:
        register = ""
    listed = {c["category"] for c in C.COOKIE_REGISTER}
    register += "".join(f'<p class="register-note">{esc(t(o["register_note"]))}</p>'
                        for o in opt if o.get("register_note") and o["name"] not in listed)
    actions = (f'<button type="submit" class="btn btn--primary btn--sm" value="save" data-consent="save"><span>{esc(t("Save Choices"))}</span></button>'
               f'<button type="submit" class="btn btn--ghost btn--sm" value="reject" data-consent="reject"><span>{esc(t("Reject Optional"))}</span></button>'
               if opt else f'<button type="submit" class="btn btn--primary btn--sm" value="close"><span>{esc(t("Close"))}</span></button>')
    intro = t("Strictly necessary technologies are always active. Optional technologies are used only with your consent, "
             "and you can change your choice here at any time." if opt else
             "Strictly necessary technologies are always active. Optional technologies, if introduced, will be used only with your consent.")
    dialog = f'''
<dialog class="cookie-dialog" aria-labelledby="cookie-dialog-title" data-cookie-dialog>
  <form method="dialog" class="cookie-dialog-inner">
    <h2 id="cookie-dialog-title" class="h3">{esc(t("Cookie Settings"))}</h2>
    <p>{intro} {t("See our {link}.", link=policy_link(h))}</p>
    {toggles}
    <h3 class="register-title">{esc(t("Cookie Register"))}</h3>
    {register}
    <div class="cookie-actions">{actions}</div>
  </form>
</dialog>'''
    banner = ""
    if opt:
        names = t(", ").join(t(o["name"]).lower() for o in opt)
        ask = t("We use strictly necessary technologies to run this website. With your consent, we would also like to use "
                "optional technologies ({names}). See our {link}.", names=esc(names), link=policy_link(h))
        banner = f'''
<div class="cookie-banner" role="region" aria-label="{esc(t("Cookie consent"))}" hidden data-cookie-banner>
  <div class="cookie-banner-inner">
    <p class="cookie-title">{esc(t("Cookies on this website"))}</p>
    <p>{ask}</p>
    <div class="cookie-actions">
      <button type="button" class="btn btn--primary btn--sm" data-consent="reject"><span>{esc(t("Reject"))}</span></button>
      <button type="button" class="btn btn--primary btn--sm" data-consent="accept"><span>{esc(t("Accept"))}</span></button>
      <button type="button" class="link-button" data-cookie-settings>{esc(t("Settings"))}</button>
    </div>
  </div>
</div>'''
    return banner + dialog


# The form's messages in assets/js/site.js (MSG there), by their names.
SCRIPT_MESSAGES = {
    "required": "This field is required.",
    "confirm": "Please confirm to continue.",
    "email": "Enter an email address in the format name@example.com.",
    "tel": "Enter a telephone number using digits, spaces and an optional +.",
    "emailRefused": "This email address could not be accepted. Please check it for typing errors.",
    "summary": "Please correct the following",
    "map": "Map",
}
PRELOAD_FONTS = {
    "en": ["manrope-latin-wght-normal.woff2", "cormorant-garamond-latin-wght-normal.woff2"],
    "ar": ["ibm-plex-sans-arabic-arabic-400-normal.woff2", "noto-naskh-arabic-arabic-wght-normal.woff2"],
    "tr": ["manrope-latin-wght-normal.woff2", "manrope-latin-ext-wght-normal.woff2", "cormorant-garamond-latin-wght-normal.woff2"],
}


def layout(ctx, page, main_html, body_class, overlay=False, logo_defs=""):
    h = page["href"]
    seo = page["seo"]
    is404 = page["type"] == "404"
    # The server answers a missing address with /404.html, whatever its folder: hence its <base>, and the script that
    # sends a visitor of a translated section on to the 404 page in that language.
    root404 = is404 and not LANG["prefix"]
    site_root = C.PREVIEW_BASE_PATH if ctx.preview else "/"
    base = f'<base href="{site_root}">\n' if root404 else ""
    robots = "noindex, nofollow" if (ctx.preview or is404) else "index, follow"
    url = canonical(h)
    canon = "" if is404 else f'<link rel="canonical" href="{url}">\n'
    og_url = "" if is404 else f'<meta property="og:url" content="{url}">\n'
    a = lambda p: esc(rel(h, p))
    title = esc(seo["title"])
    desc = esc(seo["description"])
    ld = "" if is404 else jsonld(ctx, page)
    opt_keys = ",".join(o["key"] for o in ctx.optional)
    html_dir = "" if LANG["dir"] == "ltr" else f' dir="{LANG["dir"]}"'
    # The same page in the other languages, for search engines (each page lists all of them and itself).
    alternates = "" if is404 else "".join(
        f'<link rel="alternate" hreflang="{code}" href="{canonical(prefix + page["path"])}">\n'
        for code, prefix in [(l["code"], l["prefix"]) for l in C.LANGUAGES] + [("x-default", "")])
    preload = "".join(f'<link rel="preload" href="{a("assets/fonts/" + f)}" as="font" type="font/woff2" crossorigin>\n'
                      for f in PRELOAD_FONTS.get(LANG["code"], PRELOAD_FONTS["en"])
                      if (Path(__file__).resolve().parent.parent / "assets" / "fonts" / f).is_file())
    messages = ""
    if LANG["code"] != "en":       # site.js holds the English messages
        data = json.dumps({k: t(v) for k, v in SCRIPT_MESSAGES.items()}, ensure_ascii=False).replace("</", "<\\/")
        messages = f"<script>window.BLF_MSG={data}</script>\n"
    moved = ""
    if root404 and ctx.preview:
        # Old preview addresses with no stub file (C.LEGACY_404_REDIRECTS): sent on before the login gate runs.
        targets = json.dumps({C.PREVIEW_BASE_PATH + old: C.PREVIEW_BASE_PATH + new for old, new in C.LEGACY_404_REDIRECTS.items()})
        moved = (f"<script>var BLF_MOVED={targets}[location.pathname];"
                 f"if(BLF_MOVED)location.replace(BLF_MOVED+location.search+location.hash)</script>\n")
    if root404:
        folders = "|".join(l["code"] for l in C.LANGUAGES if l["prefix"])
        moved += (f"<script>(function(){{var m=location.pathname.slice({len(site_root)}).match(/^({folders})(?=\\/)/);"
                  f"if(m)location.replace('{site_root}'+m[1]+'/404.html')}})()</script>\n")
    gate = ""
    if ctx.login:
        # Preview login: the page stays hidden until the password has been entered on this device.
        to = C.PREVIEW_BASE_PATH + "login" if root404 else rel(h, "login")
        gate = (f"<script>{'if(!BLF_MOVED)' if root404 else ''}try{{if(localStorage.getItem('blf-preview')!=='{ctx.login['hash']}')throw 0}}catch(e){{"
                f"document.documentElement.style.display='none';"
                f"location.replace('{to}?next='+encodeURIComponent(location.pathname+location.search+location.hash))}}</script>\n")
    return f'''<!doctype html>
<html lang="{LANG["code"]}"{html_dir}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{base}{moved}{gate}<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
{canon}{alternates}<meta property="og:type" content="{"profile" if page["type"] == "profile" else "website"}">
<meta property="og:locale" content="{LANG["og_locale"]}">
<meta property="og:site_name" content="{esc(t(C.SITE_NAME))}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{og_url}<meta property="og:image" content="{og_image()}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(t(C.SITE_NAME))}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og_image()}">
<meta name="theme-color" content="#101C2C">
<link rel="icon" href="{a('assets/img/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{a('assets/img/favicon-32.png')}" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{a('assets/img/apple-touch-icon.png')}">
{preload}<link rel="stylesheet" href="{a('assets/css/site.css')}?v={asset_version()}">
<script>document.documentElement.classList.add('js');setTimeout(function(){{if(!window.BLF_READY)document.documentElement.classList.remove('js')}},2500)</script>
{ld}
</head>
<body class="{body_class}" data-optional="{opt_keys}">
{logo_defs}{header(ctx, page, overlay)}
<main id="main" tabindex="-1"{' class="has-overlay-header"' if overlay else ''}>
{main_html}
</main>
{footer(ctx, page)}
{whatsapp_button()}
{cookie_ui(ctx, page)}
{messages}<script src="{a('assets/js/site.js')}?v={asset_version()}" defer></script>
</body>
</html>
'''


LOGIN_JS = r"""
(function () {
  var form = document.querySelector('[data-login]');
  var input = form.querySelector('input');
  var field = input.closest('.field');
  var error = document.getElementById('login-error');
  var button = form.querySelector('button');
  var KEY = 'blf-preview';
  function hex(buf) { return Array.prototype.map.call(new Uint8Array(buf), function (b) { return ('0' + b.toString(16)).slice(-2); }).join(''); }
  function bytes(h) { return new Uint8Array(h.match(/../g).map(function (x) { return parseInt(x, 16); })); }
  function next() {
    /* Pages on this site only: resolve the target as the browser will (it drops tabs and newlines), compare
       origins, and return the full URL; a bare path such as //host (from /.//host) would leave the site. */
    try {
      var u = new URL(new URLSearchParams(location.search).get('next') || './', location.href);
      if (u.origin === location.origin) return u.href;
    } catch (e) {}
    return './';
  }
  function fail(msg) {
    error.textContent = msg;
    field.classList.add('is-invalid');
    input.setAttribute('aria-invalid', 'true');
    button.disabled = false;
    input.focus();
    input.select();
  }
  try { if (localStorage.getItem(KEY) === form.dataset.hash) location.replace(next()); } catch (e) {}
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!input.value) return fail('Please enter the password.');
    if (!window.crypto || !crypto.subtle) return fail('This browser cannot check the password. Please use an up-to-date browser.');
    button.disabled = true;
    crypto.subtle.importKey('raw', new TextEncoder().encode(input.value), 'PBKDF2', false, ['deriveBits'])
      .then(function (key) {
        return crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: bytes(form.dataset.salt), iterations: +form.dataset.iterations }, key, 256);
      })
      .then(function (bits) {
        if (hex(bits) !== form.dataset.hash) return fail('That password is not correct.');
        try { localStorage.setItem(KEY, form.dataset.hash); } catch (x) {
          return fail('Your browser blocks storage for this site, so the preview cannot stay open. Please allow it and try again.');
        }
        location.replace(next());
      }, function () { fail('The password could not be checked. Please try again.'); });
  });
})();
"""


def login_page(ctx, logo_defs):
    """Preview only: asks for the password whose salted hash is in src/preview-login.json."""
    L = ctx.login
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview Login | Baba Law Firm</title>
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#101C2C">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="stylesheet" href="assets/css/site.css">
</head>
<body class="page-login">
{logo_defs}
<main id="main" class="login">
  <div class="login-card">
    <svg class="brand-logo login-logo" viewBox="0 0 1230 314" role="img" aria-label="Baba Law Firm"><use href="#baba-logo"/></svg>
    <h1 class="h3 login-title">Website Preview</h1>
    <p class="login-text">This preview is shared for review before launch. Please enter the password you were given.</p>
    <form class="login-form" data-login data-salt="{esc(L["salt"])}" data-iterations="{int(L["iterations"])}" data-hash="{esc(L["hash"])}" novalidate>
      <div class="field">
        <label for="login-password">Password</label>
        <input class="input" type="password" id="login-password" name="password" autocomplete="current-password" required aria-describedby="login-error">
        <p class="field-error" id="login-error" role="alert"></p>
      </div>
      <button type="submit" class="btn btn--primary"><span>Enter</span></button>
    </form>
  </div>
</main>
<script>{LOGIN_JS}</script>
</body>
</html>
'''


def redirect_stub(target_rel, target_canonical):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Baba Law Firm</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{target_canonical}">
<meta http-equiv="refresh" content="0; url={target_rel}">
</head>
<body>
<p>This page has moved: <a href="{target_rel}">continue to the new page</a>.</p>
</body>
</html>
'''
