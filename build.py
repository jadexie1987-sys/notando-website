#!/usr/bin/env python3
"""notando.it static site generator: 5 pages x 5 languages (it at root, en/es/fr/de in sub-folders)."""
import importlib.util, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = bool(os.environ.get("PREVIEW"))
ROOT_LANG = None if PREVIEW else "it"   # preview build puts Italian in /it/ too
DIST = os.path.join(HERE, "dist_preview" if PREVIEW else "dist")
SITE = "https://www.notando.it"

# ---------- things the owner will supply ----------
SHOP_URL = os.environ.get("SHOP_URL", "https://store.ark-europe.com/products/notando-pro-taccuino-digitale-e-ink-da-10-64-gb-con-penna-inclusa")  # Pro
COVER_URL = os.environ.get("COVER_URL", "https://store.ark-europe.com/products/notando-cover")
COVER_LINK_TEXT = {
    "it": "Vedi su A.R.K Store", "en": "View on A.R.K Store", "es": "Ver en A.R.K Store",
    "fr": "Voir sur A.R.K Store", "de": "Im A.R.K Store ansehen",
}
FILM_URL = os.environ.get("FILM_URL", "https://youtu.be/Q7xpRrKqY_c")   # local MP4 (relative to site root) or a YouTube/Vimeo link
VIDEO_URLS = [None, None, None]
# Cover gallery: images 2-4 carry Italian text baked into the picture, so other languages use only the clean ones until localised versions exist
# Pro gallery / brand-page mosaic. Images 2-5 carry Italian headlines inside the picture, so other languages use only 1 and 6
PRO_IMAGES = {"default": [1, 6], "it": [1, 2, 3, 4, 5, 6]}
MOSAIC_IMAGES = {"default": [6, 1], "it": [6, 4, 5]}
COVER_IMAGES = {"default": [1, 5], "it": [1, 2, 3, 4, 5]}                      # support-page tutorial videos (MP4 path or YouTube/Vimeo link)
# --------------------------------------------------

LANGS = ["it", "en", "es", "fr", "de"]
PAGES = ["index", "pro", "cover", "support", "contacts"]
NAV = ["index", "products", "support", "contacts"]   # "products" is a dropdown: pro + cover
SHOW_VIDEOS = False   # support page: tutorial videos (turn on when the videos exist)
SHOW_FAQ = False      # support page: FAQ (currently hidden, support shows the manual only)
SOCIAL = [
    ("LinkedIn", "https://www.linkedin.com/company/notando/", '<path d="M4.98 3.5a2.5 2.5 0 11-.02 5 2.5 2.5 0 01.02-5zM3 9.75h4V21H3zM9.75 9.75h3.8v1.6h.06c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.77 2.65 4.77 6.1V21h-4v-5.1c0-1.22-.02-2.78-1.7-2.78-1.7 0-1.96 1.32-1.96 2.69V21h-4z"/>', "fill"),
    ("Instagram", "https://www.instagram.com/notando.it/", '<rect x="3.2" y="3.2" width="17.6" height="17.6" rx="5"/><circle cx="12" cy="12" r="4.1"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor" stroke="none"/>', "stroke"),
]
SOCIAL.append(("TikTok", "https://www.tiktok.com/@notando.it", '<path d="M16.6 3c.3 2.4 1.7 3.9 4 4.1v3c-1.4.1-2.7-.3-4-1.1v6.1c0 3.9-3.4 6.5-6.8 5.6-2.6-.7-4.2-3.2-3.8-5.9.4-2.8 3-4.7 5.8-4.3v3.2c-1.5-.4-3 .6-3 2.1 0 1.4 1.2 2.4 2.5 2.2 1.1-.2 1.8-1 1.8-2.2V3z"/>', "fill"))
FACEBOOK_URL = os.environ.get("FACEBOOK_URL", "https://www.facebook.com/")   # TODO: replace with the real notando Facebook page URL
if FACEBOOK_URL:
    SOCIAL.append(("Facebook", FACEBOOK_URL, '<path d="M14 8.5V6.9c0-.8.2-1.2 1.3-1.2H17V3h-2.4C11.9 3 10.5 4.4 10.5 6.6v1.9H8.3V11.5h2.2V21H14v-9.5h2.4l.4-3z"/>', "fill"))


def social_icon(svg, kind):
    attrs = 'fill="currentColor"' if kind == "fill" else 'fill="none" stroke="currentColor" stroke-width="1.8"'
    return f'<svg viewBox="0 0 24 24" width="20" height="20" {attrs} aria-hidden="true">{svg}</svg>'


def social_buttons():
    return "".join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}" title="{n}">{social_icon(s, k)}</a>' for n, u, s, k in SOCIAL)


PLAY = '<svg viewBox="0 0 24 24" fill="#141617" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>'


def load(lang):
    spec = importlib.util.spec_from_file_location("c_" + lang, os.path.join(HERE, "lang", lang + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.C


C = {l: load(l) for l in LANGS}
_spec = importlib.util.spec_from_file_location("c_more", os.path.join(HERE, "lang", "more.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
MORE, DATA = _mod.MORE, _mod.DATA
# which Pro image sits next to each section (None = text only). Italian pictures carry Italian headlines, other languages use the clean ones.
SECTION_IMAGES = {"manifesto": {"default": 6, "it": 4}, "pen": {"default": 1, "it": 3}, "screen": {"default": None, "it": 5}}


def pre(lang):
    return "" if lang == ROOT_LANG else "../"


def fname(page):
    return page + ".html"


def rel(cur, tgt, page):
    if cur == tgt:
        return fname(page)
    return pre(cur) + ("" if tgt == ROOT_LANG else tgt + "/") + fname(page)


def abs_url(lang, page):
    path = ("" if lang == ROOT_LANG else lang + "/") + ("" if page == "index" else fname(page))
    return SITE + "/" + path


def media(lang, src):
    """FILM_URL / VIDEO_URLS entries: external links stay as they are, local paths get the language prefix."""
    return src if src.startswith("http") else pre(lang) + src


def head(lang, page, title, desc, noindex=False):
    c = C[lang]
    p = pre(lang)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{abs_url(l, page)}">\n' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{abs_url("it", page)}">\n'
    og = "".join(f'<meta property="og:locale:alternate" content="{C[l]["locale"]}">\n' for l in LANGS if l != lang)
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}<link rel="canonical" href="{abs_url(lang, page)}">
{alts}<meta name="theme-color" content="#111314">
<meta property="og:type" content="website">
<meta property="og:site_name" content="notando">
<meta property="og:locale" content="{c['locale']}">
{og}<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{abs_url(lang, page)}">
<meta property="og:image" content="{SITE}/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{p}img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{p}css/site.css">
</head>
'''


def header(lang, page):
    c = C[lang]
    p = pre(lang)
    chev = '<svg class="chev" viewBox="0 0 12 12" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M2 4.2l4 4 4-4"/></svg>'
    nav = ""
    for key, label in zip(NAV, c["nav"]):
        if key == "products":
            items = ""
            for k, name, sub in (("pro", "notando Pro", c["p"]["pro_eyebrow"]), ("cover", "notando Cover", c["p"]["cover_eyebrow"])):
                ic = ' aria-current="page"' if page == k else ""
                items += f'<a href="{fname(k)}"{ic}><b>{name}</b><span>{sub}</span></a>'
            cur = ' data-cur="1"' if page in ("pro", "cover") else ""
            nav += f'<details class="navdd"{cur}><summary>{label}{chev}</summary><div class="dd-menu">{items}</div></details>'
        else:
            cur = ' aria-current="page"' if key == page else ""
            nav += f'<a href="{fname(key)}"{cur}>{label}</a>'
    sw = ""
    for l in LANGS:
        cur = ' aria-current="true"' if l == lang else ""
        sw += f'<a href="{rel(lang, l, page)}" hreflang="{l}" lang="{l}"{cur}><b>{C[l]["short"]}</b><span>{C[l]["name"]}</span></a>'
    globe = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.6 3.9 5.6 3.9 9s-1.3 6.4-3.9 9c-2.6-2.6-3.9-5.6-3.9-9S9.4 5.6 12 3z"/></svg>'
    langbox = f'''<details class="lang"><summary aria-label="{c['lang_aria']}">{globe}<span class="cur">{c['short']}</span>{chev}</summary><div class="lang-menu" role="group" aria-label="{c['lang_aria']}">{sw}</div></details>'''
    return f'''<body>
<a class="skip" href="#main">{c['skip']}</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{fname('index')}" aria-label="notando">
      <img class="logo logo-i" src="{p}img/logo-ink.svg" alt="notando" width="109" height="22">
      <img class="logo logo-w" src="{p}img/logo-white.svg" alt="" aria-hidden="true" width="109" height="22">
    </a>
    <nav class="nav" aria-label="notando">{nav}</nav>
    {langbox}
    <button class="menu-btn" type="button" aria-expanded="false">{c['menu']}</button>
  </div>
</header>
<main id="main">
'''


def footer(lang):
    c = C[lang]
    p = pre(lang)
    fn = c["nav"]
    nav = "".join(f'<a href="{fname(k)}">{lbl}</a>' for k, lbl in (("index", fn[0]), ("pro", "notando Pro"), ("cover", "notando Cover"), ("support", fn[2]), ("contacts", fn[3])))
    return f'''</main>
<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <a href="{fname('index')}" aria-label="notando"><img class="logo" src="{p}img/logo-white.svg" alt="notando" width="109" height="22"></a>
      <nav class="foot-nav" aria-label="notando">{nav}</nav>
      <div class="social" aria-label="Social">{social_buttons()}</div>
    </div>
    <div class="foot-bot">
      <span>{c['f']['rights']} &middot; <a href="{p}privacy.html">{c['f']['privacy']}</a></span>
      <span>{c['f']['ark']}</span>
    </div>
  </div>
</footer>
<script src="{p}js/site.js" defer></script>
</body>
</html>
'''


def cta(lang, *, cover=False):
    c = C[lang]["p"]
    url = COVER_URL if cover else SHOP_URL
    if url:
        label = COVER_LINK_TEXT[lang] if cover else c["buy"]
        return f'<a class="btn btn-primary" href="{url}" target="_blank" rel="noopener">{label}</a>'
    if cover:
        return f'<a class="btn btn-primary" href="contacts.html">{C[lang]["s"]["help_btn"]}</a>'
    return f'<a class="btn btn-primary" href="#avvisami">{c["notify"]}</a>'


# ---------------------------------------------------------------- pages
def page_index(lang):
    c = dict(C[lang]["b"])
    c["caps"], c["alts"] = C[lang]["p"]["pro_caps"], C[lang]["p"]["pro_alts"]
    p = pre(lang)
    story = f'''<section class="section alt" id="storia">
  <div class="wrap story-grid">
    <div class="story-head"><span class="eyebrow">{c['story_eyebrow']}</span><h2>{c['story_h2']}</h2></div>
    <div class="prose">
      <p>{c['p1']}</p>
      <p>{c['p2']}</p>
      <blockquote class="pull"><span class="q">{c['quote']}</span>{f'<span class="orig" lang="it">{c["quote_orig"]}</span>' if c['quote_orig'] else ''}<small>{c['quote_by']}</small></blockquote>
      <p>{c['p3']}</p>
      <p>{c['p4']}</p>
      <p>{c['p5']}</p>
      <div class="strike"><span class="old">{c['strike_old']}</span><span class="arrow" aria-hidden="true">&darr;</span><span class="new">{c['strike_new']}</span></div>
      <p>{c['p6']}</p>
    </div>
  </div>
</section>
<section class="band section closing">
  <div class="wrap">
    <span class="eyebrow">{c['p7']}</span>
    <h2>{c['p8']}</h2>
    <p class="lead">{c['p9']}</p>
    <img class="lockup" src="{p}img/logo-lockup-white.svg" alt="notando – Scrivi. Leggi. Crea." width="606" height="172">
  </div>
</section>
'''
    figs = ""
    mi = MOSAIC_IMAGES.get(lang, MOSAIC_IMAGES["default"])
    for k in mi:
        figs += f'<figure><div class="photo"><img src="{p}img/pro-{k}.webp" alt="{c["alts"][k-1]}" width="1254" height="1254" loading="lazy"></div><figcaption>{c["caps"][k-1]}</figcaption></figure>'
    life = f'''<section class="section">
  <div class="wrap">
    <div class="head"><span class="eyebrow">{c['life_eyebrow']}</span><h2>{c['life_h2']}</h2></div>
    <div class="mosaic" style="--n:{len(mi)}">{figs}</div>
  </div>
</section>
'''
    film = f'''<section class="section film" id="film">
  <div class="wrap">
    <div class="vbox film-box" data-video="{media(lang, FILM_URL)}" data-title="{c['film_h2']}">
      <img class="poster" src="{p}img/pro-5.webp" alt="" width="1254" height="1254" loading="lazy">
      <button class="play" type="button"><i>{PLAY}</i><span>{c['film_play']}</span></button>
      <p class="msg" hidden>{c['film_unavail']}</p>
    </div>
  </div>
</section>
'''
    hero = f'''<section class="band hero">
  <div class="wrap hero-grid">
    <div>
      <span class="eyebrow">SCRIVI. LEGGI. CREA.</span>
      <h1>{c['slogan']}</h1>
      <p class="lead">{c['lead']}</p>
      <div class="cta-row"><a class="btn btn-primary" href="#storia">{c['cta1']}</a><a class="btn btn-ghost" href="{fname('pro')}">{c['cta2']}</a></div>
    </div>
    <div class="photo"><img src="{p}img/pro-6.webp" alt="{c['alts'][5]}" width="1254" height="1254"></div>
  </div>
</section>
'''
    end = f'''<section class="section helpcta"><div class="wrap"><h2>{c['end_h2']}</h2><a class="btn btn-primary" href="{fname('pro')}">{c['end_btn']}</a></div></section>
'''
    org = json.dumps({"@context": "https://schema.org", "@type": "Organization", "name": "notando", "url": SITE + "/",
                      "logo": SITE + "/img/logo-ink.svg", "sameAs": [u for _, u, _, _ in SOCIAL if u.rstrip("/") != "https://www.facebook.com"]}, ensure_ascii=False)
    return hero + story + film + life + end + f'<script type="application/ld+json">{org}</script>\n'


def _parts(lang):
    c = C[lang]["p"]
    p = pre(lang)
    ck = '<svg aria-hidden="true"><use href="#ck"/></svg>'
    ticks = "".join(f'<li>{ck}<span><b>{a}</b> {b}</span></li>' for a, b in c["ticks"])
    assure = "".join(f'<div><b>{a}</b>{b}</div>' for a, b in c["assure"])
    thumbs = ""
    idx = PRO_IMAGES.get(lang, PRO_IMAGES["default"])
    for n, i in enumerate(idx):
        cur = ' aria-current="true"' if n == 0 else ""
        ph = ' data-photo="1"' if i != 1 else ""
        thumbs += f'<button type="button" data-src="{p}img/pro-{i}.webp" data-cap="{c["pro_caps"][i-1]}" data-alt="{c["pro_alts"][i-1]}"{ph}{cur}><img src="{p}img/pro-{i}.webp" alt="{c["pro_caps"][i-1]}" width="200" height="200" loading="lazy"></button>'
    g0 = idx[0]
    pro = f'''<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><symbol id="ck" viewBox="0 0 20 20"><circle cx="10" cy="10" r="10" fill="#39E991"/><path d="M5.6 10.4l3 3 5.9-6.4" stroke="#141617" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></symbol></svg>
<section class="product" id="pro">
  <div class="wrap product-grid">
    <div class="gallery">
      <div class="g-main{'' if g0 == 1 else ' photo'}"><img src="{p}img/pro-{g0}.webp" alt="{c['pro_alts'][g0-1]}" width="1254" height="1254"></div>
      <div class="g-cap" aria-live="polite">{c['pro_caps'][g0-1]}</div>
      <div class="g-thumbs" role="group" aria-label="{c['gal_label']}">{thumbs}</div>
    </div>
    <div class="buy">
      <span class="soon">{c['soon']}</span>
      <span class="eyebrow">{c['pro_eyebrow']}</span>
      <h1 class="pname">notando Pro</h1>
      <p class="sku">{c['model']} ND-P100</p>
      <p class="lead">{c['pro_lead']}</p>
      <div class="price"><strong>{c['price']}</strong><span><b>{c['price_label']}</b> &middot; {c['price_note']}<br>{c['list_price']}</span></div>
      <ul class="ticks">{ticks}</ul>
      <div class="cta-row">{cta(lang)}<a class="btn btn-ghost" href="#specifiche">{c['specs_btn']}</a></div>
      <div class="assure">{assure}</div>
    </div>
  </div>
</section>
'''
    stats = "".join(f'<div class="stat"><b>{a}</b><span>{b}</span></div>' for a, b in c["stats"])
    stats = f'<section class="stats"><div class="wrap stats-grid">{stats}</div></section>\n'
    facts = "".join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in c["cover_facts"])
    idx = COVER_IMAGES.get(lang, COVER_IMAGES["default"])
    cthumbs = ""
    for n, i in enumerate(idx):
        cur = ' aria-current="true"' if n == 0 else ""
        ph = ' data-photo="1"' if i != 1 else ""
        cthumbs += f'<button type="button" data-src="{p}img/cover-{i}.webp" data-cap="{c["cover_caps"][i-1]}" data-alt="{c["cover_alts"][i-1]}"{ph}{cur}><img src="{p}img/cover-{i}.webp" alt="{c["cover_caps"][i-1]}" width="200" height="200" loading="lazy"></button>'
    i0 = idx[0]
    cover_gallery = f'''<div class="gallery">
      <div class="g-main{'' if i0 == 1 else ' photo'}"><img src="{p}img/cover-{i0}.webp" alt="{c['cover_alts'][i0-1]}" width="1254" height="1254"></div>
      <div class="g-cap" aria-live="polite">{c['cover_caps'][i0-1]}</div>
      <div class="g-thumbs" role="group" aria-label="{c['gal_label']}">{cthumbs}</div>
    </div>'''
    cover = f'''<section class="section" id="cover">
  <div class="wrap cover-grid">
    {cover_gallery}
    <div class="cover-copy">
      <span class="soon">{c['soon']}</span>
      <span class="eyebrow">{c['cover_eyebrow']}</span>
      <h1 class="pname">notando Cover</h1>
      <p class="lead" style="margin-top:1rem">{c['cover_lead']}</p>
      <div class="price" style="margin-top:1.4rem"><strong>{c['cover_price']}</strong><span><b>{c['cover_price_label']}</b> &middot; {c['cover_price_note']}</span></div>
      <dl class="facts" style="margin-top:0">{facts}</dl>
      <div class="cta-row">{cta(lang, cover=True)}</div>
    </div>
  </div>
</section>
'''
    box_items = "".join(f'<li><i>×1</i><div><strong>{a}</strong><span>{b}</span></div></li>' for a, b in c["box"])
    box = f'''<section class="section alt box">
  <div class="wrap box-grid">
    <div class="box-img"><img src="{p}img/pro-1.webp" alt="{c['pro_alts'][0]}" width="1254" height="1254" loading="lazy"></div>
    <div><span class="eyebrow">{c['box_eyebrow']}</span><h2>{c['box_h2']}</h2><ul>{box_items}</ul></div>
  </div>
</section>
'''
    cols = ""
    for col in c["specs"]:
        cols += "<div>"
        for title, rows in col:
            cols += f'<div class="sg"><h3>{title}</h3><dl>' + "".join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in rows) + "</dl></div>"
        cols += "</div>"
    specs = f'''<section class="section" id="specifiche">
  <div class="wrap">
    <div class="head"><span class="eyebrow">{c['spec_eyebrow']}</span><h2>{c['spec_h2']}</h2></div>
    <div class="specs-grid">{cols}</div>
    <p class="fine">{c['fine']}</p>
  </div>
</section>
'''
    wl = ""
    if not SHOP_URL:
        act = ("/" if lang == ROOT_LANG else f"/{lang}/") + "thanks.html"
        wl = f'''<section class="band section final" id="avvisami">
  <div class="wrap">
    <h2>{c['wl_h2']}</h2>
    <p class="lead">{c['wl_lead']}</p>
    <form class="notify" name="lancio" method="POST" action="{act}" data-netlify="true" netlify-honeypot="bot-field">
      <input type="hidden" name="form-name" value="lancio"><input type="hidden" name="lingua" value="{lang}">
      <p hidden><label>Do not fill: <input name="bot-field"></label></p>
      <div class="nrow">
        <label class="sr" for="nemail">{c['wl_email_label']}</label>
        <input id="nemail" type="email" name="email" required autocomplete="email" placeholder="{c['wl_email']}">
        <button class="btn btn-primary" type="submit">{c['notify']}</button>
      </div>
      <label class="consent" for="nconsent"><input id="nconsent" type="checkbox" name="consenso" value="si" required><span>{c['wl_consent'].format(privacy=p + 'privacy.html')}</span></label>
    </form>
    <p class="priceline"><strong>{c['price']}</strong> {c['wl_price']}</p>
  </div>
</section>
'''
    return dict(pro=pro, stats=stats, cover=cover, box=box, specs=specs, wl=wl)


def _teaser(lang, to, alt=True):
    """Cross-link to the other product at the bottom of a product page."""
    c = C[lang]["p"]
    if to == "cover":
        eb, name, lead, btn = c["cover_eyebrow"], "notando Cover", c["cover_lead"], c["see_cover"]
    else:
        eb, name, lead, btn = c["pro_eyebrow"], "notando Pro", c["pro_lead"], c["see_pro"]
    return f'''<section class="section alt teaser"><div class="wrap">
  <span class="eyebrow">{eb}</span><h2>{name}</h2><p class="lead">{lead}</p>
  <a class="btn btn-ghost" href="{fname(to)}">{btn}</a>
</div></section>
'''


def _extra(lang):
    """Pro page sections taken from the original notando.it page: manifesto, pen, screen, features, use cases."""
    m = MORE[lang]
    c = C[lang]["p"]
    p = pre(lang)

    def img(key, rev=False):
        n = SECTION_IMAGES[key].get(lang, SECTION_IMAGES[key]["default"])
        if not n:
            return ""
        return f'<div class="row-media photo sq"><img src="{p}img/pro-{n}.webp" alt="{c["pro_alts"][n-1]}" width="1254" height="1254" loading="lazy"></div>'

    pts = "".join(f"<div><b>{a}</b><span>{d}</span></div>" for a, d in m["m_pts"])
    n6 = SECTION_IMAGES["manifesto"].get(lang, SECTION_IMAGES["manifesto"]["default"])
    manifesto = f'''<section class="band section manifesto">
  <div class="wrap manifesto-grid">
    <div>
      <span class="eyebrow">{m['m_eyebrow']}</span>
      <h2>{m['m_h2']}</h2>
      <p class="lead">{m['m_lead']}</p>
      <div class="pts">{pts}</div>
    </div>
    {img("manifesto")}
  </div>
</section>
'''
    facts = "".join(f"<div><dt>{a}</dt><dd>{d}</dd></div>" for a, d in m["pen_facts"])
    pen_img = img("pen")
    pen = f'''<section class="section" id="scrittura">
  <div class="wrap row{'' if pen_img else ' solo'}">
    {pen_img}
    <div>
      <span class="eyebrow">{m['pen_eyebrow']}</span>
      <h2>{m['pen_h2']}</h2>
      <p class="lead">{m['pen_lead']}</p>
      <div class="pen-demo">
        <svg id="penstroke" viewBox="0 0 560 64" role="img" aria-label="{m['pen_aria']}"></svg>
        <div class="cap"><span>{m['pen_cap'][0]}</span><span>{m['pen_cap'][1]}</span></div>
      </div>
      <dl class="facts">{facts}</dl>
    </div>
  </div>
</section>
'''
    s_img = img("screen")
    screen = f'''<section class="section alt" id="schermo">
  <div class="wrap row rev{'' if s_img else ' solo'}">
    {s_img}
    <div>
      <span class="eyebrow">{m['s_eyebrow']}</span>
      <h2>{m['s_h2']}</h2>
      <p class="lead">{m['s_p1']}</p>
      <p class="lead">{m['s_p2']}</p>
      <div class="temp">
        <div class="temp-bar" role="img" aria-label="{m['s_aria']}"></div>
        <div class="cap"><span>{m['s_cap'][0]}</span><span>{m['s_cap'][1]}</span><span>{m['s_cap'][2]}</span></div>
      </div>
    </div>
  </div>
</section>
'''
    items = "".join(f'<div class="fitem"><span class="data">{d}</span><h3>{t}</h3><p>{x}</p></div>' for d, (t, x) in zip([(s.replace("2,4", "2.4") if lang == "en" else s) for s in DATA], m["f_items"]))
    chips = "".join(f"<li>{f}</li>" for f in "PDF ePub DjVu MOBI HTML TXT DOC FB2 RTF".split()) + "".join(f'<li class="img">{f}</li>' for f in "JPG PNG BMP".split())
    features = f'''<section class="section" id="caratteristiche">
  <div class="wrap">
    <div class="head"><span class="eyebrow">{m['f_eyebrow']}</span><h2>{m['f_h2']}</h2><p class="lead">{m['f_lead']}</p></div>
    <div class="fgrid">{items}</div>
    <p class="chips-label">{m['fmt_label']}</p>
    <ul class="chips" aria-label="{m['fmt_aria']}">{chips}</ul>
  </div>
</section>
'''
    cols = "".join(f"<div><h3>{t}</h3><p>{x}</p></div>" for t, x in m["u_cols"])
    usecases = f'''<section class="section alt">
  <div class="wrap">
    <div class="head"><span class="eyebrow">{m['u_eyebrow']}</span><h2>{m['u_h2']}</h2><p class="lead">{m['u_lead']}</p></div>
    <div class="uc-cols">{cols}</div>
  </div>
</section>
'''
    return dict(manifesto=manifesto, pen=pen, screen=screen, features=features, usecases=usecases)


def _faq(lang):
    c = C[lang]["s"]
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in c["faq"])
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                     "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]},
                    ensure_ascii=False)
    return f'''<section class="section" id="faq">
  <div class="wrap">
    <div class="head"><span class="eyebrow">{c['f_eyebrow']}</span><h2>{c['f_h2']}</h2></div>
    <div class="faq">{faq}</div>
  </div>
</section>
<script type="application/ld+json">{ld}</script>
'''


def page_pro(lang):
    x = _parts(lang)
    e = _extra(lang)
    return (x["pro"] + x["stats"] + e["manifesto"] + e["pen"] + e["screen"] + e["features"] + e["usecases"]
            + x["box"].replace('section alt box', 'section box') + x["specs"].replace('<section class="section" id="specifiche">', '<section class="section alt" id="specifiche">')
            + _faq(lang) + _teaser(lang, "cover") + x["wl"])


def page_cover(lang):
    x = _parts(lang)
    return x["cover"] + _teaser(lang, "pro")


def page_support(lang):
    c = C[lang]["s"]
    p = pre(lang)
    cards = ""
    for i, ((t, d), url) in enumerate(zip(c["videos"], VIDEO_URLS), 1):
        if url:
            inner = f'<button class="play" type="button"><i>{PLAY}</i><span class="sr">{c["v_play"]}</span></button><p class="msg" hidden>{c["v_unavail"]}</p>'
            attrs = f' data-video="{media(lang, url)}" data-title="{t}"'
        else:
            inner = f'<span class="badge">{c["v_soon"]}</span>'
            attrs = ""
        cards += f'''<article class="vcard"><div class="vbox"{attrs}><div class="lockup"><img src="{p}img/logo-white.svg" alt="" aria-hidden="true" width="109" height="22"></div>{inner}</div><h3><span class="num">0{i}</span><br>{t}</h3><p>{d}</p></article>'''
    videos = f'''<section class="section alt" id="video">
  <div class="wrap">
    <div class="head"><span class="eyebrow">{c['v_eyebrow']}</span><h2>{c['v_h2']}</h2></div>
    <div class="vcards">{cards}</div>
  </div>
</section>
'''
    note = f'<p class="note">{c["m_note"]}</p>' if c["m_note"] else ""
    manual = f'''<section class="section" id="manuale">
  <div class="wrap manual">
    <div><span class="eyebrow">{c['m_eyebrow']}</span><h2>{c['m_h2']}</h2><p class="lead">{c['m_p']}</p><p class="meta">{c['m_meta']}</p>{note}</div>
    <a class="btn btn-primary" href="{p}manuale.pdf" target="_blank" rel="noopener">{c['m_btn']}</a>
  </div>
</section>
'''
    faq = "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in c["faq"])
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                     "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]},
                    ensure_ascii=False)
    faqs = f'''<section class="section alt" id="faq">
  <div class="wrap">
    <div class="head"><span class="eyebrow">{c['f_eyebrow']}</span><h2>{c['f_h2']}</h2></div>
    <div class="faq">{faq}</div>
  </div>
</section>
<script type="application/ld+json">{ld}</script>
<section class="section helpcta"><div class="wrap"><h2>{c['help_h2']}</h2><a class="btn btn-primary" href="{fname('contacts')}">{c['help_btn']}</a></div></section>
'''
    head_ = f'''<section class="pagehead"><div class="wrap"><span class="eyebrow">{c['eyebrow']}</span><h1>{c['h1']}</h1><p class="lead">{c['lead']}</p></div></section>
'''
    help_ = f'''<section class="section alt helpcta"><div class="wrap"><h2>{c['help_h2']}</h2><a class="btn btn-primary" href="{fname('contacts')}">{c['help_btn']}</a></div></section>
'''
    out = head_
    if SHOW_VIDEOS:
        out += videos
    out += manual
    if SHOW_FAQ:
        out += faqs
    else:
        out += help_
    return out


def page_contacts(lang):
    c = C[lang]["c"]
    p = pre(lang)
    act = ("/" if lang == ROOT_LANG else f"/{lang}/") + "thanks.html"
    info = f'''<dl class="info">
  <div><dt>{c['company']}</dt><dd>A.R.K. Commercial Services S.R.L.</dd></div>
  <div><dt>{c['address']}</dt><dd>{c['addr_text']}</dd></div>
  <div><dt>{c['email']}</dt><dd><a href="mailto:info@ark-europe.com">info@ark-europe.com</a></dd></div>
  <div><dt>{c['social']}</dt><dd><span class="social social-inline">{''.join(f'<a href="{u}" target="_blank" rel="noopener">{social_icon(s, k)}<span>{n}</span></a>' for n, u, s, k in SOCIAL)}</span></dd></div>
</dl>'''
    form = f'''<form class="form" name="contatti" method="POST" action="{act}" data-netlify="true" netlify-honeypot="bot-field">
  <h2>{c['f_h2']}</h2>
  <input type="hidden" name="form-name" value="contatti"><input type="hidden" name="lingua" value="{lang}">
  <p hidden><label>Do not fill: <input name="bot-field"></label></p>
  <div class="field"><label for="fn">{c['f_name']}</label><input id="fn" name="nome" required autocomplete="name"></div>
  <div class="field"><label for="fe">{c['f_email']}</label><input id="fe" type="email" name="email" required autocomplete="email"></div>
  <div class="field"><label for="fm">{c['f_msg']}</label><textarea id="fm" name="messaggio" required></textarea></div>
  <label class="consent" for="fc"><input id="fc" type="checkbox" name="consenso" value="si" required><span>{c['f_consent'].format(privacy=p + 'privacy.html')}</span></label>
  <button class="btn btn-primary" type="submit">{c['f_send']}</button>
</form>'''
    q = "Via+Bisceglie+68,+20152+Milano"
    mapb = f'''<section class="section alt">
  <div class="wrap">
    <div class="head"><h2>{c['map_h2']}</h2></div>
    <div class="map" id="map" data-src="https://www.google.com/maps?q={q}&output=embed" data-title="{c['map_h2']}">
      <span class="eyebrow">Via Bisceglie 68 &middot; 20152 Milano</span>
      <div class="map-actions"><button class="btn btn-primary" id="mapbtn" type="button">{c['map_btn']}</button><a class="btn btn-ghost" href="https://www.google.com/maps/search/?api=1&query={q}" target="_blank" rel="noopener">{c['map_open']}</a></div>
      <p>{c['map_note']}</p>
    </div>
  </div>
</section>
'''
    head_ = f'''<section class="pagehead"><div class="wrap"><span class="eyebrow">{c['eyebrow']}</span><h1>{c['h1']}</h1><p class="lead">{c['lead']}</p></div></section>
<section class="section" style="padding-top:0"><div class="wrap contact-grid"><div>{info}</div>{form}</div></section>
'''
    return head_ + mapb


def page_thanks(lang):
    c = C[lang]["th"]
    return f'''<section class="pagehead"><div class="wrap"><h1>{c['h1']}</h1><p class="lead">{c['p']}</p><div class="cta-row" style="margin-top:2rem"><a class="btn btn-primary" href="{fname('index')}">{c['btn']}</a></div></div></section>
'''


BUILDERS = {"index": page_index, "pro": page_pro, "cover": page_cover, "support": page_support, "contacts": page_contacts}


def write(lang, filename, html):
    d = DIST if lang == ROOT_LANG else os.path.join(DIST, lang)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, filename), "w", encoding="utf-8") as f:
        f.write(html)


def main():
    if os.path.exists(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST)
    for item in ["css", "js", "img", "fonts", "legal.css", "privacy.html", "manuale.pdf", "grazie.html"]:
        src = os.path.join(HERE, item)
        dst = os.path.join(DIST, item)
        if os.path.isdir(src):
            shutil.copytree(src, dst)
        else:
            shutil.copy(src, dst)
    for lang in LANGS:
        c = C[lang]
        for page in PAGES:
            title, desc = c["meta"][page]
            html = head(lang, page, title, desc) + header(lang, page) + BUILDERS[page](lang) + footer(lang)
            write(lang, fname(page), html)
        # thank-you page
        th = c["th"]
        html = head(lang, "thanks", th["title"], th["p"], noindex=True) + header(lang, "index") + page_thanks(lang) + footer(lang)
        write(lang, "thanks.html", html)

    # sitemap, robots, redirects, headers
    urls = ""
    for lang in LANGS:
        for page in PAGES:
            alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{abs_url(l, page)}"/>' for l in LANGS)
            alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{abs_url("it", page)}"/>'
            urls += f"<url><loc>{abs_url(lang, page)}</loc>{alts}</url>\n"
    with open(os.path.join(DIST, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
    with open(os.path.join(DIST, "robots.txt"), "w") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    with open(os.path.join(DIST, "_redirects"), "w") as f:
        f.write("/manuale.html  /support.html#manuale  301\n/manuale  /support.html#manuale  301\n" + "".join(f"/{l + '/' if l != ROOT_LANG else ''}products.html  /{l + '/' if l != ROOT_LANG else ''}pro.html  301\n" for l in LANGS))
    with open(os.path.join(DIST, "_headers"), "w") as f:
        f.write("/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/img/*\n  Cache-Control: public, max-age=2592000\n/css/*\n  Cache-Control: public, max-age=3600\n/js/*\n  Cache-Control: public, max-age=3600\n")
    os.makedirs(os.path.join(DIST, "video"), exist_ok=True)
    with open(os.path.join(DIST, "video", "README.txt"), "w") as f:
        f.write("Put the brand film here as le-quattro.mp4 (or set FILM_URL to a YouTube/Vimeo link in build.py).\n")
    print("built", len(LANGS) * (len(PAGES) + 1), "pages ->", DIST)


if __name__ == "__main__":
    main()
