#!/usr/bin/env python3
"""TAN Deals GLOBAL static site builder.

  countries.json : supported countries (add a country = add one object)
  products.json  : products; each has per-country "offers": {cc: {store, url, local?, image?}}
  posts/*.json   : TAN Picks articles (a post dated in the future stays hidden until that date)
  images.txt     : optional Amazon SiteStripe image codes

Run:  python3 build.py
"""
import json, html, os, re, datetime, glob, hashlib

SITE = "https://deals.theashnow.com"
NAME = "TAN Deals"
GTM_ID = "GTM-KDH7N389"
GA_ID = "G-B1FE0M7YMG"
DIRECT_GA = False
GSC_VERIFY = ""
BING_VERIFY = ""
OG_IMAGE = SITE_OG = "https://deals.theashnow.com/assets/og-default.png"
LOGO_PNG = "https://deals.theashnow.com/assets/logo-512.png"
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-Web", "anthropic-ai", "PerplexityBot",
           "Google-Extended", "Applebot-Extended", "CCBot", "Bingbot", "Amazonbot", "cohere-ai", "Meta-ExternalAgent"]
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
GROUP_URL = "https://group.theashnow.com"
PICKS_NAME = "TAN Picks"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700;800&family=Public+Sans:wght@400;600;700&display=swap" rel="stylesheet">')

# slug: (name, description, hue)
CATS = {
    "hosting": ("Hosting & Website Tools", "Web hosting and website tools for blogs, businesses and online stores.", 235),
    "watches-accessories": ("Watches & Accessories", "Watches and everyday accessories worth a look.", 275),
    "fashion": ("Fashion", "Clothing and innerwear picks from popular brands.", 335),
    "baby": ("Baby", "Baby care essentials, picked for everyday use.", 190),
    "beauty": ("Beauty & Personal Care", "Skincare and body care picks from well-known brands.", 20),
    "electronics": ("Electronics", "Useful everyday gadgets and accessories.", 160),
}

FOOTER_PAGES = {
    "Company": [("about", "About Us"), ("contact", "Contact Us"), ("how-we-choose-products", "How We Choose Products"),
                ("editorial-policy", "Editorial Policy"), ("advertise", "Advertise With Us"), ("careers", "Careers"), ("press", "Press & Media")],
    "Help": [("faq", "FAQ"), ("help-center", "Help Center"), ("submit-a-deal", "Submit a Deal"), ("report-an-issue", "Report an Issue"),
             ("feedback", "Feedback"), ("newsletter", "Newsletter"), ("sitemap", "Site Map")],
    "Legal": [("privacy-policy", "Privacy Policy"), ("terms-of-use", "Terms of Use"), ("affiliate-disclosure", "Affiliate Disclosure"),
              ("cookie-policy", "Cookie Policy"), ("disclaimer", "Disclaimer"), ("privacy-rights", "Your Privacy Rights (GDPR & CCPA)"),
              ("dmca-copyright", "DMCA & Copyright"), ("grievance-redressal", "Grievance Redressal"), ("accessibility", "Accessibility")],
}
REAL_PAGES = {"affiliate-disclosure", "sitemap"}
EXTRA_STUBS = [("guides", "Buying Guides"), ("hosting-guides", "Hosting Guides"), ("gift-guides", "Gift Guides")]

SOCIAL = [
    ("LinkedIn", "https://www.linkedin.com/in/ashutosh-kumar-tan", '<svg viewBox="0 0 24 24"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>'),
    ("X (Twitter)", "https://x.com/Ashutosh_TAN", '<svg class="fill" viewBox="0 0 24 24"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>'),
    ("Instagram", "https://www.instagram.com/ashutosh.officiall", '<svg viewBox="0 0 24 24"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg>'),
    ("Facebook", "https://www.facebook.com/AshutoshTheAshNow", '<svg viewBox="0 0 24 24"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>'),
    ("All TheAshNow links", "https://theashnow.com/new/links/", '<svg viewBox="0 0 24 24"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>'),
]
GROUP_BRANDS = [
    ("TheAshNow (English News)", "https://theashnow.com"), ("TheAshNow Bharat (Hindi)", "https://theashnow.in"),
    ("TheAshNow AI", "https://ai.theashnow.com"), ("TheAshNow Tools", "https://tools.theashnow.com"),
    ("TheAshNow Services", "https://services.theashnow.com"), ("TheAshNow Invitation", "https://tools.theashnow.com/invitation"),
    ("TheAshNow Study", GROUP_URL), ("Partner Program", "https://partner.theashnow.com"),
]

e = html.escape
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = ROOT
today = datetime.date.today().isoformat()
YEAR = datetime.date.today().year

COUNTRIES = json.load(open(os.path.join(ROOT, "countries.json"), encoding="utf-8"))
CC = {c["cc"]: c for c in COUNTRIES}
products = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
PM = {p["slug"]: p for p in products}

def _ver():
    h = hashlib.md5()
    for f in ("style.css", "site.js"):
        h.update(open(os.path.join(ROOT, "assets", f), "rb").read())
    return h.hexdigest()[:8]
VER = _ver()
CRIT = "<style>.search:not(.open){display:none}.mobile-nav:not(.open){display:none}svg{max-width:100%}</style>"

# ---------- products & offers ----------
for p in products:
    if "offers" not in p:  # legacy single-URL product = India offer
        p["offers"] = {"in": {"store": p.get("store", "Amazon India"), "url": p["url"]}}
    for cc in p["offers"]:
        if cc not in CC: raise SystemExit(f"Unknown country '{cc}' in product {p['slug']}")

def in_cc(cc): return [p for p in products if cc in p["offers"]]
def local_offers(cc): return [p for p in in_cc(cc) if p["offers"][cc].get("local", True)]
PCOUNT = {c["cc"]: len(in_cc(c["cc"])) for c in COUNTRIES}
INDEXABLE = {c["cc"]: len(local_offers(c["cc"])) > 0 for c in COUNTRIES}   # real local store present
def cats_in(cc): return [k for k in CATS if any(p["category"] == k for p in in_cc(cc))]

def asin(u):
    m = re.search(r"/dp/([A-Z0-9]{10})", u)
    return m.group(1) if m else None

IMG = {}
ip = os.path.join(ROOT, "images.txt")
if os.path.exists(ip):
    for line in open(ip, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"): continue
        m = re.search(r'src=["\']([^"\']+)["\']', line) or re.search(r"(https?:)?//\S+", line)
        if not m: continue
        src = m.group(1) if m.groups() and m.group(1) and m.group(1).startswith(("http", "/")) else m.group(0)
        src = html.unescape(src.strip("\"'"))
        if src.startswith("//"): src = "https:" + src
        a = re.search(r"ASIN=([A-Z0-9]{10})", src) or re.search(r"/dp/([A-Z0-9]{10})", line) or re.search(r"\b(B[A-Z0-9]{9})\b", line)
        if a: IMG[a.group(1)] = src

def img_src(p, cc=None):
    if p.get("image"): return p["image"]
    first = p["offers"].get(cc) if cc else None
    pool = ([first] if first else []) + list(p["offers"].values())
    for o in pool:
        if o.get("image"): return o["image"]
    for o in pool:
        a = asin(o["url"])
        if a and a in IMG: return IMG[a]
    return None

def ph(p):
    return ('<div class="ph" style="--h:%d" aria-hidden="true"><b>%s</b><small>%s</small></div>'
            % (CATS[p["category"]][2], e(p["brand"]), e(CATS[p["category"]][0])))

def pic(p, cc=None, lazy=True):
    s = img_src(p, cc)
    if not s: return ph(p)
    return '<img src="%s" alt="%s" width="400" height="300"%s decoding="async">' % (e(s), e(p["title"]), ' loading="lazy"' if lazy else "")

# ---------- posts (TAN Picks) ----------
posts = []
for f in sorted(glob.glob(os.path.join(ROOT, "posts", "*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    if d.get("status", "published") != "published" or d["date"] > today: continue
    if d["product"] not in PM: raise SystemExit(f"Post {d['slug']} points to unknown product {d['product']}")
    posts.append(d)
posts.sort(key=lambda d: d["date"], reverse=True)

def nice_date(iso): return datetime.date.fromisoformat(iso).strftime("%-d %B %Y")

# ---------- icons ----------
ICON_SEARCH = '<svg width="18" height="18" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
ICON_GLOBE = '<svg width="18" height="18" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg>'
LOGO_SVG = ('<svg width="26" height="30" viewBox="0 0 28 34" aria-hidden="true"><g class="swing"><path d="M14 0v7" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/>'
            '<path d="M5 12a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3v16l-9 5-9-5z" fill="#ffc533"/><circle cx="14" cy="15" r="2.3" fill="#1b1400"/>'
            '<path d="M9.5 22h9M9.5 26h5.5" stroke="#1b1400" stroke-width="1.8" stroke-linecap="round"/></g></svg>')

def U(*parts):
    return "/" + "/".join(x.strip("/") for x in parts if x) + "/"

def status(cc):
    if INDEXABLE[cc]: return ("live", "Live")
    return ("soon", "Opening")

def stores_of(cc):
    n = {}
    for p in in_cc(cc):
        s = p["offers"][cc]["store"]; n[s] = n.get(s, 0) + 1
    return sorted(n, key=lambda s: -n[s])

def topbar_text(cc):
    if not cc: return "Independent product picks, matched to the stores in your country. We may earn a commission when you buy through our links."
    st = stores_of(cc)
    lead = st[0] if st else "trusted stores"
    return f"Independent picks from {e(lead)} and trusted brands. We may earn a commission when you buy through our links."

def country_sheet(cur):
    rows = ""
    for c in COUNTRIES:
        k, lab = status(c["cc"])
        rows += (f'<li><a href="{U(c["cc"])}" data-cc="{c["cc"]}" data-cc-pick{" aria-current=\"true\"" if c["cc"] == cur else ""}>'
                 f'<span class="code">{c["iso"]}</span><span class="nm">{e(c["name"])}<small>{c["currency"]} &middot; {PCOUNT[c["cc"]]} picks &middot; {lab}</small></span></a></li>')
    return (f'<div class="search sheet" id="ccPanel" role="dialog" aria-modal="true" aria-label="Choose your country"><div class="search-box">'
            f'<div class="sheet-h">Choose your country</div><ul>{rows}</ul>'
            f'<div class="search-hint">Links, stores and currency follow the country you pick. <a href="/?all">See all countries</a></div></div></div>')

def header(active, cc):
    if cc:
        cats = [(k, CATS[k][0]) for k in cats_in(cc)]
        top = sorted(cats, key=lambda kn: -sum(1 for p in in_cc(cc) if p["category"] == kn[0]))[:4]
        top = [x for x in cats if x in top]
        nav = "".join('<a href="%s"%s>%s</a>' % (U(cc, "category", k), ' aria-current="page"' if k == active else "", e(n)) for k, n in top)
        nav += '<a href="/picks/"%s>%s</a>' % (' aria-current="page"' if active == "picks" else "", PICKS_NAME)
        mob = "".join(f'<a href="{U(cc, "category", k)}">{e(n)}</a>' for k, n in cats) + f'<a href="/picks/">{PICKS_NAME}</a><a href="{U(cc, "products")}">All products</a><a href="/guides/">Buying guides</a>'
        btn = f'<span class="code">{CC[cc]["iso"]}</span><span class="nm">{e(CC[cc]["name"])}</span>'
    else:
        nav = f'<a href="/#countries">Countries</a><a href="/picks/"{" aria-current=\"page\"" if active == "picks" else ""}>{PICKS_NAME}</a><a href="/guides/">Buying guides</a>'
        mob = f'<a href="/#countries">Countries</a><a href="/picks/">{PICKS_NAME}</a><a href="/guides/">Buying guides</a>'
        btn = f'{ICON_GLOBE}<span class="nm">All countries</span>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">{topbar_text(cc)} <a href="/affiliate-disclosure/">Learn more</a></div></div>
<header class="site-header" id="siteHeader"><div class="wrap bar">
<a class="logo" href="/" aria-label="{NAME} home">{LOGO_SVG}<span class="word"><b>TAN</b>Deals</span></a>
<nav class="main-nav" aria-label="Main">{nav}</nav>
<div class="actions"><a class="cc-btn" id="ccBtn" href="/?all" aria-haspopup="dialog" aria-label="Choose country">{btn}</a>
<button class="icon-btn" id="searchOpen" type="button" aria-label="Search products (press /)">{ICON_SEARCH}</button>
<button class="icon-btn menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mobileNav" aria-label="Menu"><span></span><span></span><span></span></button></div></div>
<div class="progress" id="progress"></div><nav class="mobile-nav" id="mobileNav" aria-label="Mobile">{mob}</nav></header>
<div class="search" id="searchPanel" role="dialog" aria-modal="true" aria-label="Search products"><div class="search-box">
<input id="searchInput" type="search" placeholder="Search products, brands, categories" autocomplete="off"><ul id="searchList"></ul></div></div>
{country_sheet(cc)}"""

def footer():
    shop = '<li><a href="/picks/">%s</a></li>' % PICKS_NAME
    shop += "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in EXTRA_STUBS)
    cols = "".join(f'<div class="f-col"><h2>{g}</h2><ul>' + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in items) + "</ul></div>" for g, items in FOOTER_PAGES.items())
    soc = "".join(f'<a href="{u}" target="_blank" rel="noopener me" aria-label="{n}" title="{n}">{i.replace("<svg ", "<svg width=17 height=17 ", 1)}</a>' for n, u, i in SOCIAL)
    brands = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in GROUP_BRANDS)
    ccs = "".join(f'<li><a href="{U(c["cc"])}" data-cc-pick data-cc="{c["cc"]}"><span class="code">{c["iso"]}</span>{e(c["name"])}</a></li>' for c in COUNTRIES)
    return f"""<footer class="site-footer"><div class="wrap f-top">
<div class="f-brand"><div class="f-logo"><b>TAN</b>Deals</div><p>Independent product picks for shoppers around the world, matched to local stores, with what to check before you buy.</p><div class="social">{soc}</div></div>
<div class="f-col"><h2>Explore</h2><ul>{shop}</ul></div>{cols}</div>
<div class="f-countries"><div class="wrap"><h2>Shop by country</h2><ul>{ccs}</ul></div></div>
<div class="f-disclose"><div class="wrap"><p><strong>{DISCLOSURE}</strong></p>
<p>{NAME} contains affiliate links. We may earn a commission if you buy through them, at no extra cost to you. We are not Amazon or any store we link to, and prices and availability can change, so check the current details on the store before you buy.</p></div></div>
<div class="f-group"><div class="wrap inner"><div><h2>TheAshNow Group</h2>
<p>TheAshNow Group is a multi-brand digital group building media, education, free tools, AI automation and web services for audiences in India and around the world.</p>
<a class="visit" href="{GROUP_URL}" target="_blank" rel="noopener">Visit group.theashnow.com</a></div><ul>{brands}</ul></div></div>
<div class="wrap f-copy"><span>&copy; {YEAR} {NAME}, a TheAshNow Group brand. All rights reserved.</span><span>Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</span></div></footer>"""

SITEMAP = []   # (path, alternates{hreflang:url})
def hreflangs(alts, xdefault=None):
    s = "".join(f'<link rel="alternate" hreflang="{h}" href="{u}">' for h, u in alts.items())
    if xdefault: s += f'<link rel="alternate" hreflang="x-default" href="{xdefault}">'
    return s

def page(path, title, desc, body, canonical, extra_head="", active="", noindex=False, filename="index.html",
         og_image=None, og_type="website", cc=None, pg="", alts=None, xdefault=None, sitemap=True):
    gtm_head = (f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>") if GTM_ID else ""
    gtm_body = (f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>') if GTM_ID else ""
    ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>'
          f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA_ID}');</script>") if (DIRECT_GA and GA_ID) else ""
    robots = '<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">'
    verify = (f'<meta name="google-site-verification" content="{GSC_VERIFY}">' if GSC_VERIFY else "") + (f'<meta name="msvalidate.01" content="{BING_VERIFY}">' if BING_VERIFY else "")
    img = og_image or OG_IMAGE
    lang = CC[cc]["hreflang"] if cc else "en"
    loc = CC[cc]["locale"] if cc else "en_US"
    hl = hreflangs(alts, xdefault) if alts else ""
    doc = f"""<!doctype html>
<html lang="{lang}"><head>{gtm_head}<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">{robots}{verify}
<link rel="canonical" href="{canonical}">{hl}
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="text/plain" href="/llms.txt" title="LLMs.txt">
<meta name="author" content="TheAshNow Group"><meta name="theme-color" content="#2a2f9e">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{og_type}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="{NAME}"><meta property="og:locale" content="{loc}">
<meta property="og:image" content="{e(img)}"><meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{e(img)}"><meta name="twitter:site" content="@Ashutosh_TAN">
<link rel="preconnect" href="https://www.googletagmanager.com" crossorigin>
{FONTS}{CRIT}<link rel="stylesheet" href="/assets/style.css?v={VER}">{extra_head}{ga}
</head><body data-cc="{cc or ''}" data-page="{pg}">{gtm_body}
{header(active, cc)}
<main id="main" class="wrap">{body}</main>
{footer()}
<script src="/assets/site.js?v={VER}" defer></script>
</body></html>"""
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, filename), "w", encoding="utf-8").write(doc)
    if sitemap and not noindex and filename == "index.html":
        SITEMAP.append((canonical, alts or {}, xdefault))

# ---------- components ----------
def card(p, cc):
    return (f'<li class="card"><a class="cover" href="{U(cc, "p", p["slug"])}">{pic(p, cc)}<div class="body">'
            f'<h3>{e(p["title"])}</h3><p>{e(p["summary"])}</p></div></a></li>')
def grid(ps, cc): return '<ul class="grid">' + "".join(card(p, cc) for p in ps) + "</ul>"

def post_card(d):
    p = PM[d["product"]]
    return (f'<li class="card"><a class="cover" href="/picks/{d["slug"]}/">{pic(p)}<div class="body">'
            f'<p class="tag">{nice_date(d["date"])} &middot; {e(CATS[p["category"]][0])}</p><h3>{e(d["title"])}</h3><p>{e(d["summary"])}</p></div></a></li>')

def picks_strip(n=3):
    if not posts: return ""
    return (f'<div class="sec-head"><h2>{PICKS_NAME}</h2><a href="/picks/">All picks</a></div>'
            f'<p class="sub">Short, honest write-ups: what is good, what is not, and who should skip it.</p>'
            f'<ul class="grid">{"".join(post_card(d) for d in posts[:n])}</ul>')

def the(nm): return "the " + nm if nm in ("United States", "United Kingdom", "United Arab Emirates") else nm

def notice_for(cc):
    amz = (not cc) or any(x.lower().startswith("amazon") for x in stores_of(cc))
    lead = DISCLOSURE if amz else "We may earn a commission when you buy through our links, at no extra cost to you."
    return f'<p class="notice">{lead} Prices change, so we do not show them. Tap through to see the current price on the store.</p>'

def tag_cards():
    out = ""
    for c in COUNTRIES:
        k, lab = status(c["cc"])
        sym = c["symbol"]
        out += (f'<li><a class="tag-card s-{k}" href="{U(c["cc"])}" data-cc="{c["cc"]}" data-cc-pick>'
                f'<span class="sym{" long" if len(sym) > 2 else ""}">{e(sym)}</span>'
                f'<strong>{e(c["name"])}</strong>'
                f'<small>{c["currency"]} &middot; {PCOUNT[c["cc"]]} picks</small>'
                f'<em class="pill s-{k}">{lab}</em></a></li>')
    return out

# ====================== GLOBAL HOME ======================
live_alts = {CC[c]["hreflang"]: SITE + U(c) for c in CC if INDEXABLE[c]}
org = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "url": SITE + "/", "logo": LOGO_PNG, "email": "ceo@theashnow.com",
     "parentOrganization": {"@type": "Organization", "name": "TheAshNow Group", "url": GROUP_URL},
     "sameAs": [u for n, u, i in SOCIAL if "theashnow.com" not in u] + ["https://theashnow.com", "https://group.theashnow.com"]},
    {"@type": "WebSite", "@id": SITE + "/#website", "name": NAME, "url": SITE + "/", "inLanguage": "en", "publisher": {"@id": SITE + "/#org"}}]}
body = f"""<section class="hero hero-global"><h1>Smart picks, matched to your country's stores.</h1>
<p>{NAME} links each product to a store in the country you shop from. Prices are never shown here, so what you see on the store is always current.</p>
<p class="hero-note" id="ccSuggest" hidden></p></section>
<h2 id="countries" class="sr-only">Choose your country</h2>
<ul class="tags">{tag_cards()}</ul>
<p class="notice">Countries marked <b>Opening</b> already work, with a small set of global picks. We add local stores as each affiliate program approves us, and the country switches to <b>Live</b>.</p>
{picks_strip(3)}
<section class="promise"><h2>How we keep it honest</h2><ul>
<li><b>Local stores only.</b> A product appears in a country only when we have a verified link for that country.</li>
<li><b>No made-up numbers.</b> We never show prices, ratings or reviews we have not checked.</li>
<li><b>Clear about money.</b> Every page says we may earn a commission. <a href="/affiliate-disclosure/">Read the disclosure</a>.</li></ul></section>"""
page("", f"{NAME} | Smart Product Picks for Every Country",
     f"Independent product picks linked to local stores in the USA, India, UK, Canada, Australia, Germany, France, UAE, Singapore and Japan, with what to check before you buy.",
     body, SITE + "/", f'<script type="application/ld+json">{json.dumps(org)}</script>', pg="global", alts=(live_alts if len(live_alts) > 1 else None), xdefault=(SITE + "/" if len(live_alts) > 1 else None))

# ====================== COUNTRY STOREFRONTS ======================
def cluster(kind, key=None):
    """hreflang alternates for pages that exist in several indexable countries."""
    alts = {}
    for c in COUNTRIES:
        cc = c["cc"]
        if not INDEXABLE[cc]: continue
        if kind == "home": alts[c["hreflang"]] = SITE + U(cc)
        elif kind == "cat" and key in cats_in(cc): alts[c["hreflang"]] = SITE + U(cc, "category", key)
        elif kind == "p" and key in [p["slug"] for p in in_cc(cc)]: alts[c["hreflang"]] = SITE + U(cc, "p", key)
    return alts if len(alts) > 1 else None

for c in COUNTRIES:
    cc, nm = c["cc"], c["name"]
    ps_all = in_cc(cc)
    idx = INDEXABLE[cc]
    noidx = not idx
    used = cats_in(cc)
    home_alts = cluster("home") if idx else None
    stores = stores_of(cc)
    chips = "".join(f'<li><a href="{U(cc, "category", k)}">{e(CATS[k][0])}</a></li>' for k in used)
    where = "Links go to " + (", ".join(stores[:-1]) + " and " + stores[-1] if len(stores) > 1 else stores[0]) + "." if stores else ""
    soonline = "" if idx else (f'<p class="early"><b>Opening soon.</b> We are lining up verified local stores for {e(the(nm))}. Until then, these global picks work here. '
                               f'<a href="mailto:ceo@theashnow.com?subject=TAN%20Deals%20{e(c["short"])}%20stores">Suggest a store</a></p>')
    sections = ""
    for k in used:
        ps = [p for p in ps_all if p["category"] == k]
        sections += f'<h2><a href="{U(cc, "category", k)}" style="color:inherit;text-decoration:none">{e(CATS[k][0])}</a></h2>{grid(ps[:8], cc)}'
    body = f"""<section class="hero hero-cc"><div class="cc-mark" aria-hidden="true">{e(c["symbol"])}</div>
<p class="tag">{e(nm)} &middot; {c["currency"]}</p><h1>Smart picks for shoppers in {e(the(nm))}</h1>
<p>{e(where)} We list what is worth a look and what to check before you order. Prices stay on the store, where they are always current.</p>
<ul class="chips">{chips}</ul></section>{soonline}{notice_for(cc)}{sections}
<p class="sub more-soon">We add a category to a country only when we have a verified store link for it there.</p>{picks_strip(3)}"""
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": f"{NAME} {nm}", "url": SITE + U(cc), "inLanguage": c["hreflang"], "isPartOf": {"@id": SITE + "/#website"}}
    page(cc, f"{NAME} {c['short']} | Product Picks and Deals", f"Independent product picks for shoppers in {nm}, linked to local stores, with what to check before you buy.",
         body, SITE + U(cc), f'<script type="application/ld+json">{json.dumps(ld)}</script>', cc=cc, pg="country", alts=home_alts, xdefault=(SITE + "/" if home_alts else None), noindex=noidx)

    page(f"{cc}/products", f"All Products in {c['short']} | {NAME}", f"Every product listed on {NAME} for shoppers in {nm}.",
         f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{U(cc)}">{e(nm)}</a> / All products</nav><section class="hero"><h1>All products in {e(nm)}</h1></section>{notice_for(cc)}{grid(ps_all, cc)}',
         SITE + U(cc, "products"), cc=cc, noindex=noidx)

    for k in used:
        n, dsc, _ = CATS[k]; ps = [p for p in ps_all if p["category"] == k]
        b = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{U(cc)}">{e(nm)}</a> / {e(n)}</nav><section class="hero"><h1>{e(n)} in {e(nm)}</h1><p>{e(dsc)}</p></section>{notice_for(cc)}{grid(ps, cc)}'
        page(f"{cc}/category/{k}", f"{n} in {c['short']} | {NAME}", dsc, b, SITE + U(cc, "category", k), active=k, cc=cc, alts=cluster("cat", k) if idx else None, noindex=noidx)

    for p in ps_all:
        o = p["offers"][cc]; store = o["store"]
        cn = CATS[p["category"]][0]; url = SITE + U(cc, "p", p["slug"])
        s = img_src(p, cc)
        cta = f'<a class="btn" href="{e(o["url"])}" target="_blank" rel="sponsored nofollow noopener">Check price on {e(store)}</a>'
        note = DISCLOSURE if store.lower().startswith("amazon") else "We may earn a commission if you buy through our link, at no extra cost to you."
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "Product", "name": p["title"], "brand": {"@type": "Brand", "name": p["brand"]}, "description": p["summary"], "url": url, **({"image": s} if s else {})},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": nm, "item": SITE + U(cc)},
                {"@type": "ListItem", "position": 3, "name": cn, "item": SITE + U(cc, "category", p["category"])},
                {"@type": "ListItem", "position": 4, "name": p["title"], "item": url}]}]}
        more = [q for q in ps_all if q["category"] == p["category"] and q["slug"] != p["slug"]][:4]
        others = [x for x in COUNTRIES if x["cc"] != cc and x["cc"] in p["offers"]]
        avail = ('<p class="tag avail">Also available in: ' + ", ".join(f'<a href="{U(x["cc"], "p", p["slug"])}" data-cc-pick data-cc="{x["cc"]}">{e(x["name"])}</a>' for x in others) + "</p>") if others else ""
        related = [d for d in posts if d["product"] == p["slug"]]
        rel = "".join(f'<p class="readmore"><a href="/picks/{d["slug"]}/">Read the pros and cons: {e(d["title"])}</a></p>' for d in related)
        b = f"""<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="{U(cc)}">{e(nm)}</a> / <a href="{U(cc, 'category', p['category'])}">{e(cn)}</a> / {e(p['title'])}</nav>
<article class="product"><div class="hero-img">{pic(p, cc, False)}</div><div>
<h1>{e(p['title'])}</h1><p class="tag">By {e(p['brand'])} &middot; {e(cn)}</p><p>{e(p['summary'])}</p>{cta}
<p class="notice">{note} The button opens {e(store)}, where the current price is shown.</p>
<h2>Why people consider it</h2><ul class="plain">{''.join(f'<li>{e(x)}</li>' for x in p['why'])}</ul>
<h2>Check before you buy</h2><ul class="plain">{''.join(f'<li>{e(x)}</li>' for x in p['check'])}</ul>
{cta}{rel}{avail}</div></article>""" + (f"<h2>More in {e(cn)}</h2>{grid(more, cc)}" if more else "")
        page(f"{cc}/p/{p['slug']}", f"{p['title']} | {NAME} {c['short']}", p["summary"] + f" What to check before you buy on {store}.", b, url,
             f'<script type="application/ld+json">{json.dumps(ld)}</script>', active=p["category"], og_image=(s or None), cc=cc, alts=cluster("p", p["slug"]) if idx else None, noindex=noidx)

# ====================== TAN PICKS ======================
def buy_list(p):
    li = ""
    for c in COUNTRIES:
        o = p["offers"].get(c["cc"])
        if not o: continue
        li += (f'<li data-cc="{c["cc"]}"><span class="code">{c["iso"]}</span><span class="who"><b>{e(c["name"])}</b><small>{e(o["store"])}</small></span>'
               f'<a class="btn sm" href="{e(o["url"])}" target="_blank" rel="sponsored nofollow noopener">Check price</a></li>')
    return f'<ul class="buy" id="buyList">{li}</ul>'

pk_cats = sorted({PM[d["product"]]["category"] for d in posts}, key=list(CATS).index)
chips = '<li><a href="/picks/" aria-current="page">All</a></li>' + "".join(f'<li><a href="/picks/category/{k}/">{e(CATS[k][0])}</a></li>' for k in pk_cats)
empty = '<div class="soon"><p>The first picks are on the way.</p><p><a href="/">Back to the homepage</a></p></div>'
page("picks", f"{PICKS_NAME}: Honest Product Pros and Cons | {NAME}", "Short, honest write-ups of products worth a look: what is good, what is not, and who should skip it.",
     f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / {PICKS_NAME}</nav><section class="hero"><h1>{PICKS_NAME}</h1><p>Short, honest write-ups of products worth a look: what is good, what is not, and who should skip it. New picks are added regularly.</p><ul class="chips">{chips}</ul></section>{notice_for(None)}'
     + (f'<ul class="grid">{"".join(post_card(d) for d in posts)}</ul>' if posts else empty), SITE + "/picks/", active="picks", pg="picks")
for k in pk_cats:
    ds = [d for d in posts if PM[d["product"]]["category"] == k]
    ch = '<li><a href="/picks/">All</a></li>' + "".join(f'<li><a href="/picks/category/{x}/"{" aria-current=\"page\"" if x == k else ""}>{e(CATS[x][0])}</a></li>' for x in pk_cats)
    page(f"picks/category/{k}", f"{CATS[k][0]} {PICKS_NAME} | {NAME}", f"Pros and cons of {CATS[k][0].lower()} picks, in plain language.",
         f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/picks/">{PICKS_NAME}</a> / {e(CATS[k][0])}</nav><section class="hero"><h1>{e(CATS[k][0])} picks</h1><ul class="chips">{ch}</ul></section>{notice_for(None)}<ul class="grid">{"".join(post_card(d) for d in ds)}</ul>',
         SITE + f"/picks/category/{k}/", active="picks", pg="picks")

for d in posts:
    p = PM[d["product"]]; s = img_src(p); url = f'{SITE}/picks/{d["slug"]}/'; cn = CATS[p["category"]][0]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": d["title"], "description": d["summary"], "datePublished": d["date"], "dateModified": d.get("updated", d["date"]),
         "author": {"@type": "Organization", "name": NAME, "url": SITE + "/"}, "publisher": {"@id": SITE + "/#org"}, "mainEntityOfPage": url, **({"image": s} if s else {})},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": PICKS_NAME, "item": SITE + "/picks/"},
            {"@type": "ListItem", "position": 3, "name": d["title"], "item": url}]}]}
    pros = "".join(f"<li>{e(x)}</li>" for x in d["pros"]); cons = "".join(f"<li>{e(x)}</li>" for x in d["cons"])
    b = f"""<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/picks/">{PICKS_NAME}</a> / {e(d['title'])}</nav>
<article class="post"><header><p class="tag">{nice_date(d['date'])} &middot; {e(cn)}</p><h1>{e(d['title'])}</h1><p class="lede">{e(d['summary'])}</p></header>
<div class="post-hero">{pic(p, None, False)}</div>
<div class="prose"><p>{e(d['intro'])}</p></div>
<div class="proscons"><section class="pros"><h2>Pros</h2><ul>{pros}</ul></section><section class="cons"><h2>Cons</h2><ul>{cons}</ul></section></div>
<div class="prose"><h2>Who it suits</h2><p>{e(d['best_for'])}</p><h2>Who should skip it</h2><p>{e(d['skip_if'])}</p><h2>Our take</h2><p>{e(d['verdict'])}</p></div>
<h2>Where to buy</h2><p class="sub">Pick your country. Each button opens that country's store, where the current price is shown.</p>{buy_list(p)}
<p class="notice">{DISCLOSURE} We may earn a commission if you buy through our links, at no extra cost to you. Prices change, so we do not show them.</p></article>"""
    page(f"picks/{d['slug']}", f"{d['title']} | {NAME}", d["summary"], b, url, f'<script type="application/ld+json">{json.dumps(ld)}</script>',
         active="picks", og_image=(s or None), og_type="article", pg="post")

# ====================== LEGACY URL REDIRECTS (India) ======================
def redirect(path, target):
    d = os.path.join(OUT, path); os.makedirs(d, exist_ok=True)
    t = SITE + target
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
        f'<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><title>Redirecting | {NAME}</title><meta name="robots" content="noindex,follow">'
        f'<link rel="canonical" href="{t}"><meta http-equiv="refresh" content="0;url={target}"><script>location.replace("{target}")</script></head>'
        f'<body><p>This page has moved to <a href="{target}">{t}</a>.</p></body></html>')
RED = []
if "in" in CC:
    for p in in_cc("in"): redirect(f"p/{p['slug']}", U("in", "p", p["slug"])); RED.append((f"/p/{p['slug']}/", U("in", "p", p["slug"])))
    for k in cats_in("in"): redirect(f"category/{k}", U("in", "category", k)); RED.append((f"/category/{k}/", U("in", "category", k)))
    redirect("products", U("in", "products")); RED.append(("/products/", U("in", "products")))
open(os.path.join(OUT, "_redirects"), "w").write("".join(f"{a} {b} 301\n{a.rstrip('/')} {b} 301\n" for a, b in RED))

# ====================== WRITTEN + STUB PAGES ======================
page("affiliate-disclosure", f"Affiliate Disclosure | {NAME}", f"How {NAME} earns money from Amazon and other affiliate links.",
     f"""<section class="hero"><h1>Affiliate disclosure</h1></section><div class="prose">
<p><strong>{DISCLOSURE}</strong></p>
<p>{NAME} contains affiliate links. If you click a link and buy something, we may earn a small commission at no extra cost to you. This helps us run the site. We work with Amazon's Associates programs and with other stores and brands, and the stores we link to differ by country.</p>
<p>We choose products on their own merits. We do not show prices, because prices change often. Always check the current price and details on the retailer's site before buying.</p>
<p>{NAME} is operated by TheAshNow Group. Questions? Write to <a href="mailto:ceo@theashnow.com">ceo@theashnow.com</a>.</p></div>""",
     f"{SITE}/affiliate-disclosure/")

stubs = [(s, n) for items in FOOTER_PAGES.values() for s, n in items if s not in REAL_PAGES] + EXTRA_STUBS
for s, n in stubs:
    page(s, f"{n} | {NAME}", f"{n} on {NAME}.",
         f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / {e(n)}</nav><section class="hero"><h1>{e(n)}</h1></section><div class="soon"><p>This page is being prepared and will be published soon.</p><p><a href="/">Back to the homepage</a></p></div>',
         f"{SITE}/{s}/", noindex=True)

mp = '<div class="map"><h2>Countries</h2><ul>' + "".join(f'<li><a href="{U(c["cc"])}">{e(c["name"])}</a></li>' for c in COUNTRIES) + "</ul>"
mp += f'<h2>{PICKS_NAME}</h2><ul><li><a href="/picks/">All picks</a></li>' + "".join(f'<li><a href="/picks/{d["slug"]}/">{e(d["title"])}</a></li>' for d in posts) + "</ul>"
mp += "<h2>India storefront</h2><ul>" + "".join(f'<li><a href="{U("in", "category", k)}">{e(CATS[k][0])}</a></li>' for k in cats_in("in")) + f'<li><a href="{U("in", "products")}">All products</a></li></ul>'
mp += "<h2>Guides</h2><ul>" + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in EXTRA_STUBS) + "</ul>"
for g, items in FOOTER_PAGES.items():
    mp += f"<h2>{g}</h2><ul>" + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in items) + "</ul>"
page("sitemap", f"Site Map | {NAME}", f"All pages on {NAME}.", f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / Site Map</nav><section class="hero"><h1>Site map</h1></section>{mp}</div>', f"{SITE}/sitemap/")

page("", f"Page not found | {NAME}", "Page not found.", '<section class="hero"><h1>Page not found</h1><p>The page you want is not here. Try the search button at the top, or go back to the homepage.</p><ul class="chips"><li><a href="/">Homepage</a></li><li><a href="/picks/">TAN Picks</a></li></ul></section>',
     SITE + "/404.html", noindex=True, filename="404.html")

# ====================== DATA FILES ======================
A = os.path.join(OUT, "assets"); os.makedirs(A, exist_ok=True)
search = []
for c in COUNTRIES:
    for p in in_cc(c["cc"]):
        search.append({"t": p["title"], "b": p["brand"], "c": CATS[p["category"]][0], "s": p["summary"], "u": U(c["cc"], "p", p["slug"]), "k": c["cc"]})
for d in posts:
    p = PM[d["product"]]
    search.append({"t": d["title"], "b": p["brand"], "c": PICKS_NAME, "s": d["summary"], "u": f"/picks/{d['slug']}/", "k": ""})
json.dump(search, open(os.path.join(A, "search.json"), "w", encoding="utf-8"), ensure_ascii=False)
json.dump([{"cc": c["cc"], "iso": c["iso"], "name": c["name"], "tz": c["tz"]} for c in COUNTRIES], open(os.path.join(A, "countries.json"), "w", encoding="utf-8"), ensure_ascii=False)
open(os.path.join(A, "favicon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#2a2f9e"/><path d="M9 9a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7 4-7-4z" fill="#ffc533"/><circle cx="16" cy="12" r="2" fill="#1b1400"/></svg>')

# sitemap.xml with hreflang alternates
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
for loc, alts, xd in SITEMAP:
    sm += f"<url><loc>{loc}</loc><lastmod>{today}</lastmod>"
    for h, u in (alts or {}).items(): sm += f'<xhtml:link rel="alternate" hreflang="{h}" href="{u}"/>'
    if xd and alts: sm += f'<xhtml:link rel="alternate" hreflang="x-default" href="{xd}"/>'
    sm += "</url>\n"
open(os.path.join(OUT, "sitemap.xml"), "w").write(sm + "</urlset>\n")
open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\nDisallow: /assets/search.json\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS) + f"Sitemap: {SITE}/sitemap.xml\n")

live = [c for c in COUNTRIES if INDEXABLE[c["cc"]]]
llms = (f"# {NAME}\n> {NAME} is an independent, global product-picks site by TheAshNow Group. Each product links to a store in the visitor's country. "
        f"Prices are not shown; they stay on the store. Contains affiliate links.\n\n## Main pages\n- [Home]({SITE}/): Choose a country\n- [{PICKS_NAME}]({SITE}/picks/): Product pros and cons\n"
        f"- [Affiliate disclosure]({SITE}/affiliate-disclosure/): How the site earns\n\n## Country storefronts\n"
        + "".join(f"- [{c['name']}]({SITE}{U(c['cc'])}): {PCOUNT[c['cc']]} picks{'' if INDEXABLE[c['cc']] else ' (global picks only, local stores opening soon)'}\n" for c in COUNTRIES)
        + f"\n## {PICKS_NAME}\n" + "".join(f"- [{d['title']}]({SITE}/picks/{d['slug']}/): {d['summary']}\n" for d in posts)
        + f"\n## Publisher\nTheAshNow Group - {GROUP_URL}\nContact: ceo@theashnow.com\n")
open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(llms)
open(os.path.join(OUT, "CNAME"), "w").write("deals.theashnow.com\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")
print(f"Built {len(COUNTRIES)} countries ({len(live)} indexable), {len(products)} products, {len(posts)} picks, {len(SITEMAP)} sitemap URLs, {len(IMG)} images")
