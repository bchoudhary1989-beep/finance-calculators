#!/usr/bin/env python3
"""Builds the static HTML pages of the site.

The site itself is plain HTML, CSS and JavaScript and needs no build step to run.
This script writes every page from one shared layout, so you never edit the header
and footer by hand. Calculator content lives in tools/calculators.py. Run:

    python3 tools/build.py

It rewrites the .html files, sitemap.xml, robots.txt and manifest.json in the folder above.
Icons are made once by tools/make_icons.py.

contact.html holds the contact email. It is only rewritten when the SITE_EMAIL
environment variable is set to your address before running the script.
Without it, contact.html is left exactly as it is.
"""
import hashlib
import html
import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculators import CALCS, CATEGORIES, COMING_SOON  # noqa: E402

SITE_NAME = "NiveshCalc"
DOMAIN = "https://niveshcalc.com"   # no trailing slash
EMAIL = os.environ.get("SITE_EMAIL", "").strip()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = date.today()


def ver(rel):
    """Short content hash, added as ?v= so browsers fetch a file again whenever it changes."""
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return rel + "?v=" + hashlib.md5(fh.read()).hexdigest()[:8]
REVIEWED = f"{TODAY.day} {TODAY.strftime('%B %Y')}"
THEME_COLOR = "#0f6e56"
# Google AdSense auto ads. Goes in the head of every page except 404.
ADSENSE = '\n<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5225937731498824" crossorigin="anonymous"></script>'
BY_SLUG = {c["slug"]: c for c in CALCS}
CAT_NAME = dict(CATEGORIES)
CAT_ICON = {"investment": "&#128200;", "loans": "&#127968;", "tax": "&#129534;", "trading": "&#128202;"}

THEME_INIT = ("<script>try{var t=localStorage.getItem('theme');"
              "if(t)document.documentElement.setAttribute('data-theme',t)}catch(e){}</script>")


def esc(s):
    return html.escape(html.unescape(s), quote=True)


def strip_tags(s):
    out, skip = [], False
    for ch in s:
        if ch == "<":
            skip = True
        elif ch == ">":
            skip = False
        elif not skip:
            out.append(ch)
    return html.unescape("".join(out))


def clean(path):
    """Public URL of a page. Cloudflare Pages serves x.html at /x and 308-redirects /x.html there,
    so canonical, og:url, schema and sitemap use the address without .html."""
    if path == "index.html":
        return DOMAIN + "/"
    return DOMAIN + "/" + (path[:-5] if path.endswith(".html") else path)


def page(path, title, desc, body, calc=None, schemas=None, scripts=False, ads=True, cat=None):
    url = clean(path)
    nav = "".join(f'<a href="./#{k}">{v}</a>' for k, v in CATEGORIES)
    foot_calcs = "".join(f'<a href="{c["slug"]}">{c["name"]} calculator</a>' for c in CALCS)
    ld = "".join(f'\n<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>'
                 for s in (schemas or [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": url}]))
    js = (f'\n<script src="{ver("js/finance.js")}" defer></script>' if scripts else "") + \
         f'\n<script src="{ver("js/app.js")}" defer></script>'
    out = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/icons/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{THEME_COLOR}">
<meta name="msvalidate.01" content="CF2A52293A53A1D7C1FC58FD5C532598">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="icons/icon-96.png" sizes="96x96" type="image/png">
<link rel="icon" href="icons/icon-48.png" sizes="48x48" type="image/png">
<link rel="icon" href="icons/icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="manifest" href="manifest.json">
{THEME_INIT}
<link rel="stylesheet" href="{ver('css/style.css')}">{ld}{ADSENSE if ads else ''}
</head>
<body{f' data-calc="{calc}"' if calc else ''}{f' data-cat="{cat}"' if cat else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="logo" href="./"><span>&#8377;</span>{SITE_NAME}</a>
<nav class="main" aria-label="Calculator categories">{nav}</nav>
<button class="theme" type="button" aria-label="Switch light or dark mode" title="Light or dark mode"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z"/></svg></button>
</div></header>
<main id="main"><div class="wrap">
{body.strip()}
</div></main>
<footer class="site"><div class="wrap">
<nav aria-label="Site"><a href="about.html">About</a><a href="contact.html">Contact</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="disclaimer.html">Disclaimer</a></nav>
<nav aria-label="All calculators">{foot_calcs}</nav>
<p>Results are estimates for education and planning only, not financial, tax or investment advice. Check with a qualified adviser before you decide. <a href="disclaimer.html">Read the disclaimer</a>.</p>
<p>&copy; {TODAY.year} {SITE_NAME}</p>
</div></footer>{js}
</body>
</html>
"""
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(out)


def ad_slot(name):
    # Leave empty until AdSense approves the site. Paste the ad unit code inside the div.
    return f'<div class="ad-slot" data-slot="{name}"><!-- AD SLOT: {name}. Empty until AdSense approval; never above the calculator. --></div>'


def tile(slug):
    c = BY_SLUG[slug]
    return f'<a class="card tile" data-cat="{c["cat"]}" href="{slug}"><span class="ico" aria-hidden="true">{CAT_ICON[c["cat"]]}</span><h3>{c["name"]} calculator</h3><p>{c["tile"]}</p></a>'


def calc_page(c):
    url = clean(c["slug"])
    legend = "".join(f'<span><i class="k{n}"></i>{l}</span>' for n, l in enumerate(c["legend"], 1) if l)
    if c.get("head"):
        th = "".join(f"<th>{h}</th>" for h in c["head"])
        table = f"""<section class="card">
<h2>{c.get("table_title", "Year-by-year table")}</h2>
<div class="scroll tall"><table>
<thead><tr>{th}</tr></thead>
<tbody id="tbl"></tbody>
</table></div>
</section>"""
    else:
        table = f'<section class="card">\n{c["table_html"]}\n</section>'
    faqs = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in c["faqs"])
    related = "".join(tile(s) for s in c["related"])
    reviewed = c.get("reviewed", f"Last reviewed: {REVIEWED}.")
    body = f"""
<div class="hero">
<p class="crumbs"><a href="./">Home</a> &rsaquo; <a href="./#{c['cat']}">{CAT_NAME[c['cat']]}</a> &rsaquo; {c['name']}</p>
<h1>{c['h1']}</h1>
<p class="lead">{c['lead']}</p>
</div>
<section class="calc">
<div class="card">
{c['inputs']}
</div>
{c['results']}
</section>
{ad_slot("below-result")}
<div class="duo">
<section class="card chart">
<h2>{c['chart']}</h2>
<div class="legend">{legend}</div>
<div id="chart"></div>
</section>
{table}
</div>
<div class="duo">
<section class="card">
<h2>How to read the result</h2>
{c['read']}
</section>
<section class="card example">
<h2>Worked example</h2>
{c['example']}
</section>
</div>
<section class="prose">
<h2>The formula</h2>
{c['formula']}
</section>
{ad_slot("in-content")}
<section class="prose">
{c['prose']}
</section>
<section class="prose faq">
<h2>Common questions</h2>
{faqs}
</section>
<section>
<h2>Related calculators</h2>
<div class="grid">{related}</div>
</section>
<p class="disclaimer">{reviewed} This calculator gives estimates for learning and planning. It is not financial, tax or investment advice. <a href="disclaimer.html">Disclaimer</a>.</p>
"""
    schemas = [
        {"@context": "https://schema.org", "@type": "WebApplication", "name": html.unescape(c["title"]), "description": html.unescape(c["desc"]),
         "url": url, "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "inLanguage": "en-IN",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strip_tags(q), "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
            for q, a in c["faqs"]]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": CAT_NAME[c["cat"]], "item": f"{DOMAIN}/#{c['cat']}"},
            {"@type": "ListItem", "position": 3, "name": html.unescape(c["name"]) + " calculator", "item": url}]},
    ]
    assert len(c["faqs"]) == 5, c["slug"] + " needs 5 FAQs"
    page(c["slug"], c["title"], c["desc"], body, calc=c["calc"], schemas=schemas, scripts=True, cat=c["cat"])


for c in CALCS:
    calc_page(c)


# ---------------------------------------------------------------- Home
def home_sections():
    out = []
    for key, label in CATEGORIES:
        tiles = "".join(tile(c["slug"]) for c in CALCS if c["cat"] == key)
        soon = "".join(f'<div class="card tile soon" data-cat="{key}"><span class="ico" aria-hidden="true">{CAT_ICON[key]}</span><h3>{n}</h3><p>Coming soon</p></div>' for n in COMING_SOON.get(key, []))
        out.append(f'<section id="{key}" data-cat="{key}">\n<h2 class="cat-h"><span class="ico" aria-hidden="true">{CAT_ICON[key]}</span>{label} calculators</h2>\n<div class="grid">{tiles}{soon}</div>\n</section>')
    return "\n".join(out)


page("index.html",
     f"{SITE_NAME}: Free SIP, EMI, Tax and Trading Calculators for India",
     "Free Indian finance and trading calculators: SIP, PPF, FD, SWP, retirement, EMI, prepayment, income tax, capital gains, option P&L, brokerage, position size and F&O margin.",
     schemas=[{"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": DOMAIN + "/",
               "inLanguage": "en-IN", "description": "Free Indian finance calculators."}], body=f"""
<div class="hero">
<h1>Free Indian finance calculators</h1>
<p class="lead">Quick, accurate calculators for investing, loans, tax and trading, with every result in rupees. Nothing to sign up for, and your numbers never leave your device.</p>
</div>
{home_sections()}
<section class="prose">
<h2>Why use these calculators?</h2>
<p>Each calculator uses the same formulas Indian banks, mutual funds and the Income Tax Department use, shows a chart and a year-by-year table, explains how the number is worked out, and walks through an example you can check by hand. The pages are small and load fast on any phone, even on a slow connection.</p>
<p>All results are estimates for planning. Returns on market-linked investments are not guaranteed, and your actual loan or tax figures may differ slightly depending on your lender's or employer's method.</p>
</section>
""")

# ---------------------------------------------------------------- About
page("about.html", f"About {SITE_NAME}",
     f"About {SITE_NAME}: free, simple finance calculators for Indian savers, borrowers and taxpayers.", body=f"""
<div class="prose">
<h1>About {SITE_NAME}</h1>
<p>{SITE_NAME} is a set of free calculators for everyday money decisions in India: how much a SIP, lumpsum or PPF account could grow to, how long a retirement corpus will last, what a home or car loan will really cost and how much a prepayment saves, which income tax regime leaves you with more, and, for traders, what an option strategy pays at expiry, what a trade really costs and how much to trade.</p>
<p>It is built by an independent developer and trader who wanted calculators that show their working instead of a single number. Every page explains the formula and walks through an example, so you can check the result yourself.</p>
<h2>What we aim for</h2>
<p><strong>Clear.</strong> Every calculator shows the formula it uses, a chart, a year-by-year table and a worked example in rupees.</p>
<p><strong>Fast.</strong> The site is plain HTML, CSS and a small script with no heavy frameworks, so pages open almost instantly, even on a basic phone.</p>
<p><strong>Private.</strong> Calculations happen in your browser. We do not collect or store the numbers you enter.</p>
<h2>Accuracy</h2>
<p>Each formula is checked against known results by automated tests, and tax rates are updated after every Union Budget. Even so, these tools give estimates for planning and learning. They are not financial, investment or tax advice. Please speak to a qualified professional before making a decision.</p>
<p>Found a mistake or want another calculator? <a href="contact.html">Let us know</a>.</p>
</div>
""")

# ---------------------------------------------------------------- Contact
# Only rebuilt when SITE_EMAIL is set; otherwise the existing contact.html is kept.
if EMAIL: page("contact.html", f"Contact {SITE_NAME}",
     f"Get in touch with {SITE_NAME} to report an error, suggest a calculator or ask a question.", body=f"""
<div class="prose">
<h1>Contact us</h1>
<p>We would love to hear from you, whether you have spotted a mistake, want a new calculator, or have a question about how a result is worked out.</p>
<div class="card">
<p style="margin:0"><strong>Email:</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
<p>We usually reply within two working days. Please note that we cannot give personal financial, investment or tax advice.</p>
</div>
""")

# ---------------------------------------------------------------- Privacy
page("privacy.html", f"Privacy Policy | {SITE_NAME}",
     f"Privacy policy for {SITE_NAME}. We do not collect the numbers you enter into our calculators.", body=f"""
<div class="prose">
<h1>Privacy policy</h1>
<p class="note">Last updated: {REVIEWED}</p>
<h2>The short version</h2>
<p>Our calculators run entirely in your browser. The amounts, rates and incomes you type are never sent to us or anyone else, and are gone when you close the page.</p>
<h2>What we collect</h2>
<p>We do not use analytics or tracking scripts of our own, and we do not ask you to create an account. If you switch between light and dark mode, your choice is saved in your own browser's local storage so the site remembers it; it never leaves your device. Like any website, our hosting provider may keep standard server logs (such as IP address, browser type and the page requested) for security and to keep the site running. These logs are not used to identify you.</p>
<h2>Advertising and cookies</h2>
<p>This site shows ads from Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your previous visits to this website or other websites. Google's use of advertising cookies enables it and its partners to serve ads to you based on your visits to this site and other sites on the internet. You can turn off personalised ads in <a href="https://adssettings.google.com/" rel="noopener" target="_blank">Google Ad Settings</a>. Learn more in <a href="https://policies.google.com/technologies/ads" rel="noopener" target="_blank">how Google uses data from sites that show its ads</a>. The numbers you type into our calculators are never shared with advertisers.</p>
<h2>If you email us</h2>
<p>If you contact us by email, we use your email address and message only to reply to you. We do not sell or share it, and we delete correspondence when it is no longer needed.</p>
<h2>Links to other sites</h2>
<p>We may link to other websites, such as official government pages. Their own privacy policies apply once you leave our site.</p>
<h2>Changes</h2>
<p>If we add analytics or any other service that collects data or uses cookies, we will update this page first and say what is collected, why, and how you can opt out.</p>
<h2>Contact</h2>
<p>Questions about privacy? Use our <a href="contact.html">contact page</a>.</p>
</div>
""")

# ---------------------------------------------------------------- Terms
page("terms.html", f"Terms of Use | {SITE_NAME}",
     f"Terms of use for {SITE_NAME}, a free website of Indian finance calculators.", body=f"""
<div class="prose">
<h1>Terms of use</h1>
<p class="note">Last updated: {REVIEWED}</p>
<p>By using {SITE_NAME} (the site) you agree to these terms. If you do not agree, please do not use the site.</p>
<h2>Free to use</h2>
<p>The calculators and articles are free for personal, non-commercial use. You may share links to any page. Please do not copy the site's content or code in bulk, or present it as your own, without our written permission.</p>
<h2>No advice</h2>
<p>Everything on the site is for general information and education. It is not financial, investment, tax or legal advice, and it does not take your personal situation into account. See our <a href="disclaimer.html">disclaimer</a>.</p>
<h2>Accuracy</h2>
<p>We work hard to keep formulas, rates and rules correct and up to date, but we cannot guarantee that every result is complete, accurate or current. Rates and tax rules change, and your bank, fund house or employer may use slightly different methods.</p>
<h2>Limitation of liability</h2>
<p>To the extent the law allows, we are not liable for any loss or damage arising from your use of the site or from decisions you make based on its results. You use the site at your own risk.</p>
<h2>Third-party links and ads</h2>
<p>The site may link to other websites and shows advertising from Google AdSense. We do not control and are not responsible for third-party content, products or services.</p>
<h2>Changes</h2>
<p>We may update these terms from time to time. The date at the top shows the latest version. These terms are governed by the laws of India.</p>
<h2>Contact</h2>
<p>Questions about these terms? Use our <a href="contact.html">contact page</a>.</p>
</div>
""")

# ---------------------------------------------------------------- Disclaimer
page("disclaimer.html", f"Disclaimer | {SITE_NAME}",
     f"{SITE_NAME} is for education only and is not financial, investment or tax advice.", body=f"""
<div class="prose">
<h1>Disclaimer</h1>
<p class="note">Last updated: {REVIEWED}</p>
<h2>For education, not advice</h2>
<p>{SITE_NAME} provides calculators and explanations for learning and general planning only. Nothing on this site is financial, investment, tax, legal or accounting advice, or a recommendation to buy, sell or hold any security, fund, loan or other product.</p>
<h2>Not a registered adviser</h2>
<p>We are not registered with SEBI as an investment adviser or research analyst, and we are not tax practitioners. Please consult a SEBI-registered investment adviser, a chartered accountant or another qualified professional before you make a financial decision.</p>
<h2>Estimates only</h2>
<p>Results are estimates based on the numbers you enter and on simplifying assumptions, such as a constant rate of return. Mutual fund and market-linked investments are subject to market risks, and past returns do not guarantee future returns. Actual loan schedules, maturity values and tax may differ from what the calculators show.</p>
<h2>Rates and rules change</h2>
<p>Interest rates, small savings rates and tax rules change regularly. We date our tax pages and review them after each Union Budget, but always check the latest figures with your bank, fund house, the Income Tax Department or another official source.</p>
<h2>Your responsibility</h2>
<p>Any decision you make using this site is your own, and we are not responsible for any loss that may result. See our <a href="terms.html">terms of use</a> for details.</p>
</div>
""")

# ---------------------------------------------------------------- 404
page("404.html", f"Page not found | {SITE_NAME}", "The page you were looking for could not be found.", ads=False, body="""
<div class="prose"><h1>Page not found</h1><p>Sorry, that page does not exist. Try one of the calculators below.</p></div>
<div class="grid">""" + "".join(tile(c["slug"]) for c in CALCS) + "</div>")

# ---------------------------------------------------------------- sitemap, robots, manifest
urls = [""] + [c["slug"] for c in CALCS] + ["about.html", "contact.html", "privacy.html", "terms.html", "disclaimer.html"]
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{clean(u or 'index.html')}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n")
    f.write("</urlset>\n")
with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
manifest = {
    "name": SITE_NAME + ": Indian Finance Calculators", "short_name": "NiveshCalc",
    "description": "Free Indian finance and trading calculators: SIP, PPF, EMI, income tax, capital gains, option P&L and brokerage.",
    "id": "./", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
    "background_color": "#f7f8fa", "theme_color": THEME_COLOR, "lang": "en-IN", "categories": ["finance", "utilities"],
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
with open(os.path.join(ROOT, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)
    f.write("\n")
print("Built", len(urls), "pages in", ROOT)
