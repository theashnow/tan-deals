#!/usr/bin/env python3
"""TAN Deals static site builder.
Add/edit products in products.json, put Amazon SiteStripe image codes in images.txt, then run:  python3 build.py
"""
import json, html, os, re, datetime

SITE = "https://deals.theashnow.com"
NAME = "TAN Deals"
GTM_ID = "GTM-KDH7N389"          # Google Tag Manager container (GA4, Meta Pixel, Cuelinks go inside GTM)
GA_ID = "G-B1FE0M7YMG"           # GA4 ID, set up as a "Google tag" inside GTM. Direct gtag below stays OFF to avoid double counting.
DIRECT_GA = False                # True only if you stop using GTM
GSC_VERIFY = ""                  # Google Search Console meta token (content value), optional
BING_VERIFY = ""                 # Bing Webmaster meta token (content value), optional
OG_IMAGE = SITE_OG = "https://deals.theashnow.com/assets/og-default.png"
LOGO_PNG = "https://deals.theashnow.com/assets/logo-512.png"
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-Web", "anthropic-ai", "PerplexityBot",
           "Google-Extended", "Applebot-Extended", "CCBot", "Bingbot", "Amazonbot", "cohere-ai", "Meta-ExternalAgent"]
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
GROUP_URL = "https://group.theashnow.com"

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700;800&family=Public+Sans:wght@400;600;700&display=swap" rel="stylesheet">')

# slug: (name, description, hue)
CATS = {
    "hosting": ("Hosting & Website Tools", "Web hosting and website tools for blogs, businesses and online stores.", 235),
    "watches-accessories": ("Watches & Accessories", "Watches and everyday accessories worth a look on Amazon India.", 275),
    "fashion": ("Fashion", "Clothing and innerwear picks from popular brands on Amazon India.", 335),
    "baby": ("Baby", "Baby care essentials, picked for everyday use.", 190),
    "beauty": ("Beauty & Personal Care", "Skincare and body care picks from well-known brands.", 20),
    "electronics": ("Electronics", "Useful everyday gadgets and accessories.", 160),
}

# Pages whose content is not written yet. They get a "coming soon" page (noindex) and a footer link.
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
products = json.load(open(os.path.join(ROOT, "products.json"), encoding="utf-8"))
today = datetime.date.today().isoformat()
YEAR = datetime.date.today().year
import hashlib
def _ver():
    h = hashlib.md5()
    for f in ("style.css", "site.js"):
        h.update(open(os.path.join(ROOT, "assets", f), "rb").read())
    return h.hexdigest()[:8]
VER = _ver()
CRIT = "<style>.search:not(.open){display:none}.mobile-nav:not(.open){display:none}svg{max-width:100%}</style>"

def asin(u):
    m = re.search(r"/dp/([A-Z0-9]{10})", u)
    return m.group(1) if m else None

# Images pasted from Amazon SiteStripe (images.txt) -> {ASIN: src}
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

def img_src(p):
    if p.get("image"): return p["image"]
    a = asin(p["url"])
    return IMG.get(a)

def ph(p):
    return '<div class="ph" style="--h:%d" aria-hidden="true">%s</div>' % (CATS[p["category"]][2], e(p["brand"]))

def pic(p, lazy=True):
    s = img_src(p)
    if not s: return ph(p)
    return '<img src="%s" alt="%s"%s>' % (e(s), e(p["title"]), ' loading="lazy"' if lazy else "")

ICON_SEARCH = '<svg width="18" height="18" viewBox="0 0 24 24"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>'
LOGO_SVG = ('<svg width="26" height="30" viewBox="0 0 28 34" aria-hidden="true"><g class="swing"><path d="M14 0v7" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/>'
            '<path d="M5 12a3 3 0 0 1 3-3h12a3 3 0 0 1 3 3v16l-9 5-9-5z" fill="#ffc533"/><circle cx="14" cy="15" r="2.3" fill="#1b1400"/>'
            '<path d="M9.5 22h9M9.5 26h5.5" stroke="#1b1400" stroke-width="1.8" stroke-linecap="round"/></g></svg>')

def header(active):
    cats = [(k, v[0]) for k, v in CATS.items() if any(p["category"] == k for p in products)]
    cur = ' aria-current="page"'
    nav = "".join('<a href="/category/%s/"%s>%s</a>' % (k, cur if k == active else "", e(n)) for k, n in cats)
    mob = "".join(f'<a href="/category/{k}/">{e(n)}</a>' for k, n in cats) + '<a href="/products/">All products</a><a href="/guides/">Buying guides</a>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">Independent picks from Amazon India and trusted brands. We may earn a commission when you buy through our links. <a href="/affiliate-disclosure/">Learn more</a></div></div>
<header class="site-header" id="siteHeader"><div class="wrap bar">
<a class="logo" href="/" aria-label="{NAME} home">{LOGO_SVG}<span class="word"><b>TAN</b>Deals</span></a>
<nav class="main-nav" aria-label="Main">{nav}</nav>
<div class="actions"><button class="icon-btn" id="searchOpen" type="button" aria-label="Search products (press /)">{ICON_SEARCH}</button>
<button class="icon-btn menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mobileNav" aria-label="Menu"><span></span><span></span><span></span></button></div></div>
<div class="progress" id="progress"></div><nav class="mobile-nav" id="mobileNav" aria-label="Mobile">{mob}</nav></header>
<div class="search" id="searchPanel" role="dialog" aria-modal="true" aria-label="Search products"><div class="search-box">
<input id="searchInput" type="search" placeholder="Search products, brands, categories" autocomplete="off"><ul id="searchList"></ul></div></div>"""

def footer():
    shop = "".join(f'<li><a href="/category/{k}/">{e(v[0])}</a></li>' for k, v in CATS.items() if any(p["category"] == k for p in products))
    shop += '<li><a href="/products/">All Products</a></li>' + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in EXTRA_STUBS)
    cols = "".join(f'<div class="f-col"><h2>{g}</h2><ul>' + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in items) + "</ul></div>" for g, items in FOOTER_PAGES.items())
    soc = "".join(f'<a href="{u}" target="_blank" rel="noopener me" aria-label="{n}" title="{n}">{i.replace("<svg ", "<svg width=17 height=17 ", 1)}</a>' for n, u, i in SOCIAL)
    brands = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in GROUP_BRANDS)
    return f"""<footer class="site-footer"><div class="wrap f-top">
<div class="f-brand"><div class="f-logo"><b>TAN</b>Deals</div><p>Independent product picks for Amazon India and beyond, with what to check before you buy.</p><div class="social">{soc}</div></div>
<div class="f-col"><h2>Shop</h2><ul>{shop}</ul></div>{cols}</div>
<div class="f-disclose"><div class="wrap"><p><strong>{DISCLOSURE}</strong></p>
<p>{NAME} contains affiliate links. We may earn a commission if you buy through them, at no extra cost to you. We are not Amazon, and prices and availability can change, so check the current details on the store before you buy.</p></div></div>
<div class="f-group"><div class="wrap inner"><div><h2>TheAshNow Group</h2>
<p>TheAshNow Group is a multi-brand digital group building media, education, free tools, AI automation and web services for audiences in India and around the world.</p>
<a class="visit" href="{GROUP_URL}" target="_blank" rel="noopener">Visit group.theashnow.com</a></div><ul>{brands}</ul></div></div>
<div class="wrap f-copy"><span>&copy; {YEAR} {NAME}, a TheAshNow Group brand. All rights reserved.</span><span>Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</span></div></footer>"""

def page(path, title, desc, body, canonical, extra_head="", active="", noindex=False, filename="index.html", og_image=None, og_type="website"):
    gtm_head = (f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>") if GTM_ID else ""
    gtm_body = (f'<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>') if GTM_ID else ""
    ga = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>'
          f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA_ID}');</script>") if (DIRECT_GA and GA_ID) else ""
    robots = '<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">'
    verify = (f'<meta name="google-site-verification" content="{GSC_VERIFY}">' if GSC_VERIFY else "") + (f'<meta name="msvalidate.01" content="{BING_VERIFY}">' if BING_VERIFY else "")
    img = og_image or OG_IMAGE
    doc = f"""<!doctype html>
<html lang="en-IN"><head>{gtm_head}<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">{robots}{verify}
<link rel="canonical" href="{canonical}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="text/plain" href="/llms.txt" title="LLMs.txt">
<meta name="author" content="TheAshNow Group"><meta name="theme-color" content="#2a2f9e">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{og_type}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="{NAME}"><meta property="og:locale" content="en_IN">
<meta property="og:image" content="{e(img)}"><meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{e(img)}"><meta name="twitter:site" content="@Ashutosh_TAN">
<link rel="preconnect" href="https://www.googletagmanager.com" crossorigin>
{FONTS}{CRIT}<link rel="stylesheet" href="/assets/style.css?v={VER}">{extra_head}{ga}
</head><body>{gtm_body}
{header(active)}
<main id="main" class="wrap">{body}</main>
{footer()}
<script src="/assets/site.js?v={VER}" defer></script>
</body></html>"""
    d = os.path.join(OUT, path)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, filename), "w", encoding="utf-8").write(doc)

def card(p):
    return (f'<li class="card"><a class="cover" href="/p/{p["slug"]}/">{pic(p)}<div class="body">'
            f'<h3>{e(p["title"])}</h3><p>{e(p["summary"])}</p></div></a></li>')
def grid(ps): return '<ul class="grid">' + "".join(card(p) for p in ps) + "</ul>"
notice = f'<p class="notice">{DISCLOSURE} Prices change, so we do not show them. Tap through to see the current price on the store.</p>'
used = [k for k in CATS if any(p["category"] == k for p in products)]

# Home
chips = "".join(f'<li><a href="/category/{k}/">{e(CATS[k][0])}</a></li>' for k in used)
body = f'<section class="hero"><h1>Smart picks from Amazon India and trusted brands</h1><p>{NAME} lists products people buy often, with what to check before you order. Prices stay on the store, where they are always current.</p><ul class="chips">{chips}</ul></section>{notice}'
for k in used:
    ps = [p for p in products if p["category"] == k]
    body += f'<h2><a href="/category/{k}/" style="color:inherit;text-decoration:none">{e(CATS[k][0])}</a></h2>{grid(ps)}'
org = {"@context": "https://schema.org", "@graph": [
    {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "url": SITE + "/", "logo": LOGO_PNG, "email": "ceo@theashnow.com",
     "parentOrganization": {"@type": "Organization", "name": "TheAshNow Group", "url": GROUP_URL},
     "sameAs": [u for n, u, i in SOCIAL if "theashnow.com" not in u] + ["https://theashnow.com", "https://group.theashnow.com"]},
    {"@type": "WebSite", "@id": SITE + "/#website", "name": NAME, "url": SITE + "/", "inLanguage": "en-IN", "publisher": {"@id": SITE + "/#org"}}]}
page("", f"{NAME} | Amazon India Deals and Product Picks", "Popular Amazon India products across fashion, beauty, baby, watches and electronics, plus hosting tools, with what to check before you buy.",
     body, SITE + "/", f'<script type="application/ld+json">{json.dumps(org)}</script>')

# All products
page("products", f"All Products | {NAME}", f"Every product listed on {NAME}.",
     f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / All products</nav><section class="hero"><h1>All products</h1></section>{notice}{grid(products)}', SITE + "/products/")

# Categories
for k in used:
    n, dsc, _ = CATS[k]; ps = [p for p in products if p["category"] == k]
    b = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / {e(n)}</nav><section class="hero"><h1>{e(n)}</h1><p>{e(dsc)}</p></section>{notice}{grid(ps)}'
    page(f"category/{k}", f"{n} | {NAME}", dsc, b, f"{SITE}/category/{k}/", active=k)

# Products
for p in products:
    cn = CATS[p["category"]][0]; url = f'{SITE}/p/{p["slug"]}/'; store = p.get("store", "Amazon")
    cta = f'<a class="btn" href="{e(p["url"])}" target="_blank" rel="sponsored nofollow noopener">Check price on {store}</a>'
    s = img_src(p)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Product", "name": p["title"], "brand": {"@type": "Brand", "name": p["brand"]}, "description": p["summary"], "url": url, **({"image": s} if s else {})},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": cn, "item": f'{SITE}/category/{p["category"]}/'},
            {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}]}
    more = [q for q in products if q["category"] == p["category"] and q["slug"] != p["slug"]][:4]
    note = DISCLOSURE if store == "Amazon" else "We may earn a commission if you buy through our link, at no extra cost to you."
    b = f"""<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/category/{p['category']}/">{e(cn)}</a> / {e(p['title'])}</nav>
<article class="product"><div class="hero-img">{pic(p, False)}</div><div>
<h1>{e(p['title'])}</h1><p class="tag">By {e(p['brand'])} &middot; {e(cn)}</p><p>{e(p['summary'])}</p>{cta}
<p class="notice">{note} The button opens {store}, where the current price is shown.</p>
<h2>Why people consider it</h2><ul class="plain">{''.join(f'<li>{e(x)}</li>' for x in p['why'])}</ul>
<h2>Check before you buy</h2><ul class="plain">{''.join(f'<li>{e(x)}</li>' for x in p['check'])}</ul>
{cta}</div></article>""" + (f"<h2>More in {e(cn)}</h2>{grid(more)}" if more else "")
    page(f"p/{p['slug']}", f"{p['title']} | {NAME}", p["summary"] + f" What to check before you buy on {store}.", b, url,
         f'<script type="application/ld+json">{json.dumps(ld)}</script>', active=p["category"], og_image=(s or None))

# Disclosure (written)
page("affiliate-disclosure", f"Affiliate Disclosure | {NAME}", f"How {NAME} earns money from Amazon and other affiliate links.",
     f"""<section class="hero"><h1>Affiliate disclosure</h1></section><div class="prose">
<p><strong>{DISCLOSURE}</strong></p>
<p>{NAME} contains affiliate links. If you click a link and buy something, we may earn a small commission at no extra cost to you. This helps us run the site.</p>
<p>We choose products on their own merits. We do not show prices, because prices change often. Always check the current price and details on the retailer's site before buying.</p>
<p>{NAME} is operated by TheAshNow Group. Questions? Write to <a href="mailto:ceo@theashnow.com">ceo@theashnow.com</a>.</p></div>""",
     f"{SITE}/affiliate-disclosure/")

# Stub pages (content to be written later)
stubs = [(s, n) for items in FOOTER_PAGES.values() for s, n in items if s not in REAL_PAGES] + EXTRA_STUBS
for s, n in stubs:
    page(s, f"{n} | {NAME}", f"{n} on {NAME}.",
         f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / {e(n)}</nav><section class="hero"><h1>{e(n)}</h1></section><div class="soon"><p>This page is being prepared and will be published soon.</p><p><a href="/">Back to the homepage</a></p></div>',
         f"{SITE}/{s}/", noindex=True)

# HTML sitemap (written)
mp = '<div class="map"><h2>Shop</h2><ul>' + "".join(f'<li><a href="/category/{k}/">{e(CATS[k][0])}</a></li>' for k in used) + '<li><a href="/products/">All Products</a></li></ul>'
mp += '<h2>Products</h2><ul>' + "".join(f'<li><a href="/p/{p["slug"]}/">{e(p["title"])}</a></li>' for p in products) + "</ul>"
mp += '<h2>Guides</h2><ul>' + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in EXTRA_STUBS) + "</ul>"
for g, items in FOOTER_PAGES.items():
    mp += f"<h2>{g}</h2><ul>" + "".join(f'<li><a href="/{s}/">{e(n)}</a></li>' for s, n in items) + "</ul>"
page("sitemap", f"Site Map | {NAME}", f"All pages on {NAME}.", f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / Site Map</nav><section class="hero"><h1>Site map</h1></section>{mp}</div>', f"{SITE}/sitemap/")

# 404
page("", f"Page not found | {NAME}", "Page not found.", '<section class="hero"><h1>Page not found</h1><p>The page you want is not here. Try the search button at the top, or go back to the homepage.</p><ul class="chips"><li><a href="/">Homepage</a></li><li><a href="/products/">All products</a></li></ul></section>',
     SITE + "/404.html", noindex=True, filename="404.html")

# search index, favicon, sitemap.xml, robots, CNAME
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
json.dump([{"t": p["title"], "b": p["brand"], "c": CATS[p["category"]][0], "s": p["summary"], "u": f"/p/{p['slug']}/"} for p in products],
          open(os.path.join(OUT, "assets", "search.json"), "w", encoding="utf-8"), ensure_ascii=False)
open(os.path.join(OUT, "assets", "favicon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#2a2f9e"/><path d="M9 9a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7 4-7-4z" fill="#ffc533"/><circle cx="16" cy="12" r="2" fill="#1b1400"/></svg>')
urls = ["/", "/products/", "/sitemap/", "/affiliate-disclosure/"] + [f"/category/{k}/" for k in used] + [f"/p/{p['slug']}/" for p in products]
open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\nDisallow: /assets/search.json\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in AI_BOTS) + f"Sitemap: {SITE}/sitemap.xml\n")
llms = f"# {NAME}\n> {NAME} is an independent product-picks site by TheAshNow Group. It lists popular Amazon India products and hosting tools with what to check before buying. Prices are not shown; they stay on the store. Contains affiliate links.\n\n## Main pages\n- [Home]({SITE}/): All categories\n- [All products]({SITE}/products/): Every listed product\n- [Affiliate disclosure]({SITE}/affiliate-disclosure/): How the site earns\n\n## Categories\n" + "".join(f"- [{CATS[k][0]}]({SITE}/category/{k}/): {CATS[k][1]}\n" for k in used) + "\n## Products\n" + "".join(f"- [{p['title']}]({SITE}/p/{p['slug']}/): {p['summary']}\n" for p in products) + f"\n## Publisher\nTheAshNow Group - {GROUP_URL}\nContact: ceo@theashnow.com\n"
open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write(llms)
open(os.path.join(OUT, "CNAME"), "w").write("deals.theashnow.com\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")
print(f"Built {len(products)} products, {len(stubs)} placeholder pages, {len(IMG)} images from images.txt")
