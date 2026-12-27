#!/usr/bin/env python3
"""Builds the static HTML pages of the site.

The site itself is plain HTML, CSS and JavaScript and needs no build step to run.
This script writes every page from one shared layout, so you never edit the header
and footer by hand. Calculator content lives in tools/calculators.py. Run:

    python3 tools/build.py

It rewrites the .html files, sitemap.xml, robots.txt and manifest.json in the folder above.
Icons are made once by tools/make_icons.py.

Each page shows the date its own text last changed. Those dates live in tools/updated.json, which this script
keeps: a page gets today's date only when its text is different from the last build.

contact.html holds the contact email. It is only rewritten when the SITE_EMAIL
environment variable is set to your address before running the script.
Without it, contact.html is left exactly as it is.
"""
import hashlib
import html
import json
import os
import re
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculators import CALCS, CATEGORIES  # noqa: E402
import guides as G  # noqa: E402
from guides import GUIDES  # noqa: E402

SITE_NAME = "NiveshCalc"
OWNER = "Bhoopendra"   # first name only, by the owner's choice; do not add a surname, location or qualifications
DOMAIN = "https://niveshcalc.com"   # no trailing slash
EMAIL = os.environ.get("SITE_EMAIL", "").strip()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = date.today()


def ver(rel):
    """Short content hash, added as ?v= so browsers fetch a file again whenever it changes."""
    with open(os.path.join(ROOT, rel), "rb") as fh:
        return rel + "?v=" + hashlib.md5(fh.read()).hexdigest()[:8]
DATES_FILE = os.path.join(ROOT, "tools", "updated.json")
DATES = {}
if os.path.exists(DATES_FILE):
    with open(DATES_FILE, encoding="utf-8") as _f:
        DATES = json.load(_f)
BUILT = set()


def long_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


def stamp(path, body):
    """Replaces {{UPDATED}} in a page with the date its text last changed."""
    text = " ".join(strip_tags(body.split("<!-- related -->")[0]).split())
    digest = hashlib.md5(text.encode()).hexdigest()[:12]
    if DATES.get(path, {}).get("hash") != digest:
        DATES[path] = {"hash": digest, "date": TODAY.isoformat()}
    BUILT.add(path)
    return body.replace("{{UPDATED}}", long_date(DATES[path]["date"]))


def stamp_dates(path, body):
    """The same date in ISO form, for structured data."""
    stamp(path, body)
    return DATES[path]["date"]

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
    so canonical, og:url, schema and sitemap use the address without .html.
    page() does the same for the links between pages."""
    if path == "index.html":
        return DOMAIN + "/"
    return DOMAIN + "/" + (path[:-5] if path.endswith(".html") else path)


def page(path, title, desc, body, calc=None, schemas=None, scripts=False, ads=True, cat=None):
    url = clean(path)
    body = stamp(path, body)
    nav = "".join(f'<a href="./#{k}">{v}</a>' for k, v in CATEGORIES) + '<a href="guides.html">Guides</a>'
    foot_guides = "".join(f'<a href="{g["slug"]}">{g["name"]}</a>' for g in GUIDES)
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
<nav class="main" aria-label="Main">{nav}</nav>
<button class="theme" type="button" aria-label="Switch light or dark mode" title="Light or dark mode"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z"/></svg></button>
</div></header>
<main id="main"><div class="wrap">
{body.strip()}
</div></main>
<footer class="site"><div class="wrap">
<nav aria-label="Site"><a href="about.html">About</a><a href="how-we-check.html">How we check</a><a href="contact.html">Contact</a><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="disclaimer.html">Disclaimer</a></nav>
<nav aria-label="All calculators">{foot_calcs}</nav>
<nav aria-label="Guides">{foot_guides}</nav>
<p>Results are estimates for education and planning only, not financial, tax or investment advice. Check with a qualified adviser before you decide. <a href="disclaimer.html">Read the disclaimer</a>.</p>
<p>&copy; {TODAY.year} {SITE_NAME}</p>
</div></footer>{js}
</body>
</html>
"""
    # Content links to files (sip-calculator.html); publish the final address (sip-calculator).
    out = re.sub(r'href="([a-z0-9-]+)\.html(#[^"]*)?"', r'href="\1\2"', out)
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(out)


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
    reviewed = "Page updated {{UPDATED}}. " + c.get("reviewed", "")
    more_guides = [g for g in GUIDES if c["slug"] in g["related"]]
    guides_html = ('<section>\n<h2>Guides on this topic</h2>\n<div class="grid">' + "".join(guide_tile(g) for g in more_guides)
                   + "</div>\n</section>\n") if more_guides else ""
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
<section class="prose">
{c['prose']}
</section>
{c.get("more", "")}<section class="prose faq">
<h2>Common questions</h2>
{faqs}
</section>
{sources_html(SOURCES.get(c["slug"]))}<!-- related -->
{guides_html}<section>
<h2>Related calculators</h2>
<div class="grid">{related}</div>
</section>
<p class="disclaimer">{reviewed} This calculator gives estimates for learning and planning. It is not financial, tax or investment advice. <a href="how-we-check.html">How we check our figures</a> &middot; <a href="disclaimer.html">Disclaimer</a>.</p>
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



# Official or well-known pages behind the rules and rates on a calculator page.
SOURCES = {
    "home-loan-emi-calculator.html": [G.RBI_RESET, G.RBI_REPO],
    "loan-prepayment-calculator.html": [G.RBI_RESET],
    "fd-calculator.html": [G.FORM121],
    "rd-calculator.html": [G.SMALL_SAV, G.FORM121],
    "ppf-calculator.html": [G.SMALL_SAV],
    "ssy-calculator.html": [G.SMALL_SAV],
    "option-profit-loss-calculator.html": [G.SEBI_FO, ("Zerodha: physical delivery of stock F&amp;O", "https://zerodha.com/z-connect/general/physical-delivery-of-stock-fo-their-risks")],
    "inflation-calculator.html": [G.CPI_NOW, G.CPI_PAST],
    "goal-planner-calculator.html": [G.CPI_PAST],
    "gratuity-calculator.html": [G.LABOUR_FAQ, ("CSM &amp; Co: gratuity and income tax in 2026-27", "https://csmllp.in/gratuity-rules-formula-and-income-tax-exemption-tax-year-2026-27/")],
}


def sources_html(items):
    if not items:
        return ""
    return ('<section class="prose sources">\n<h2>Sources</h2>\n<ul>'
            + "".join(f'<li><a href="{u}" rel="noopener" target="_blank">{n}</a></li>' for n, u in items) + "</ul>\n</section>\n")


def guide_tile(g):
    return (f'<a class="card tile" data-cat="{g["cat"]}" href="{g["slug"]}"><span class="ico" aria-hidden="true">{g["icon"]}</span>'
            f'<h3>{g["name"]}</h3><p>{g["tile"]}</p></a>')


def guide_page(g):
    url = clean(g["slug"])
    points = "".join(f"<li>{x}</li>" for x in g["points"])
    body = f"""
<article>
<div class="hero">
<p class="crumbs"><a href="./">Home</a> &rsaquo; <a href="guides.html">Guides</a> &rsaquo; {CAT_NAME[g['cat']]}</p>
<h1>{g['h1']}</h1>
<p class="lead">{g['lead']}</p>
<p class="byline">By {OWNER}, who runs {SITE_NAME} &middot; Updated {{{{UPDATED}}}}</p>
</div>
<section class="card points">
<h2>In short</h2>
<ul>{points}</ul>
</section>
<div class="prose guide">
{g['body'].strip()}
</div>
{sources_html(g['sources'])}</article>
<!-- related -->
<section>
<h2>Try it with your own numbers</h2>
<div class="grid">{"".join(tile(x) for x in g['related'])}</div>
</section>
<section>
<h2>More guides</h2>
<div class="grid">{"".join(guide_tile(x) for x in GUIDES if x is not g)}</div>
</section>
<p class="disclaimer">This guide explains general rules with example figures. It is not financial, tax or investment advice for your own case. <a href="how-we-check.html">How we check our figures</a> &middot; <a href="disclaimer.html">Disclaimer</a>.</p>
"""
    dates = stamp_dates(g["slug"], body)
    schemas = [
        {"@context": "https://schema.org", "@type": "Article", "headline": strip_tags(g["h1"]), "description": strip_tags(g["desc"]),
         "url": url, "mainEntityOfPage": url, "inLanguage": "en-IN", "dateModified": dates, "image": f"{DOMAIN}/icons/og-image.png",
         "author": {"@type": "Person", "name": OWNER, "url": clean("about.html")},
         "publisher": {"@type": "Organization", "name": SITE_NAME, "url": DOMAIN + "/"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": clean("guides.html")},
            {"@type": "ListItem", "position": 3, "name": strip_tags(g["h1"]), "item": url}]},
    ]
    page(g["slug"], g["title"], g["desc"], body, schemas=schemas, cat=g["cat"])


BY_SLUG["sip-calculator.html"]["more"] = """<section>
<h2>SIP returns for popular amounts</h2>
<p>See what &#8377;500, &#8377;1,000, &#8377;2,000, &#8377;5,000 and &#8377;10,000 a month grow to over 5 to 20 years in our <a href="sip-returns-table.html">SIP returns table</a>.</p>
</section>
"""

for g in GUIDES:
    guide_page(g)
page("guides.html", f"Money Guides for India: Loans, Tax, Saving and Trading | {SITE_NAME}",
     "Plain-language money guides for India with worked figures: repo rate and EMI, old vs new tax regime, prepay or invest, real returns after inflation, and F&O costs.",
     body=f"""
<div class="hero">
<h1>Guides</h1>
<p class="lead">Each guide takes one real money question and works it out in rupees, with the method and sources shown.</p>
</div>
<div class="grid">{"".join(guide_tile(g) for g in GUIDES)}</div>
<section class="prose">
<h2>What you will find here</h2>
<p>A calculator gives you a number. It cannot tell you which question to ask. These guides compare the choices people actually face, such as whether to accept a longer loan when rates rise, and show the point at which one choice becomes better than the other.</p>
<p>The figures come from the same tested code that runs our calculators, so you can check any of them yourself. We update a guide when a rate or rule in it changes, and the date at the top shows when that last happened. <a href="how-we-check.html">Read how we check our figures</a>.</p>
</section>
""")


for c in CALCS:
    calc_page(c)


# ---------------------------------------------------------------- Home
def home_sections():
    out = []
    for key, label in CATEGORIES:
        tiles = "".join(tile(c["slug"]) for c in CALCS if c["cat"] == key)
        out.append(f'<section id="{key}" data-cat="{key}">\n<h2 class="cat-h"><span class="ico" aria-hidden="true">{CAT_ICON[key]}</span>{label} calculators</h2>\n<div class="grid">{tiles}</div>\n</section>')
    return "\n".join(out)


page("index.html",
     f"{SITE_NAME}: Free SIP, EMI, Tax and Trading Calculators for India",
     "Free Indian finance calculators and guides: SIP, goal planner, PPF, FD, retirement, EMI, prepayment, income tax, gratuity, HRA, capital gains and F&O charges.",
     schemas=[{"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": DOMAIN + "/",
               "inLanguage": "en-IN", "description": "Free Indian finance calculators."}], body=f"""
<div class="hero">
<h1>Free Indian finance calculators</h1>
<p class="lead">Quick, accurate calculators for investing, loans, tax and trading, with every result in rupees. Nothing to sign up for, and your numbers never leave your device.</p>
</div>
{home_sections()}
<section>
<h2 class="cat-h"><span class="ico" aria-hidden="true">&#128214;</span>Guides</h2>
<div class="grid">{"".join(guide_tile(g) for g in GUIDES)}</div>
</section>
<section class="prose">
<h2>What is new</h2>
<ul>
<li>The repo rate went up to 6% on 4 December 2026. See <a href="repo-rate-hike-home-loan-emi.html">what it does to your home loan</a>.</li>
<li>Gratuity now counts part of your allowances if they are more than half of your pay. The <a href="gratuity-calculator.html">gratuity calculator</a> applies the rule.</li>
<li>Forms 15G and 15H have been replaced by Form 121. The <a href="fd-calculator.html">FD page</a> explains who can use it.</li>
</ul>
<h2>Which calculator do I need?</h2>
<p><strong>Saving for something with a date</strong>, such as a wedding or college: start with the <a href="goal-planner-calculator.html">goal planner</a>. It adds the price rise and gives you a monthly amount. <strong>Already running a SIP:</strong> the <a href="sip-calculator.html">SIP calculator</a> shows where it is heading. <strong>Want no risk:</strong> compare <a href="fd-calculator.html">FD</a>, <a href="rd-calculator.html">RD</a> and <a href="ppf-calculator.html">PPF</a>.</p>
<p><strong>Taking or holding a loan:</strong> check the <a href="home-loan-emi-calculator.html">EMI</a> first, then see what a <a href="loan-prepayment-calculator.html">prepayment</a> would save. <strong>Salaried:</strong> the <a href="income-tax-calculator.html">income tax calculator</a> compares both regimes, and the <a href="hra-calculator.html">HRA calculator</a> gives you one of the figures it asks for.</p>
<h2>How the results are worked out</h2>
<p>Each page shows its formula, a chart, a table and an example you can check by hand. The maths is covered by automatic tests, described in <a href="how-we-check.html">how we check our figures</a>.</p>
<p>All results are estimates for planning. Returns on market-linked investments are not guaranteed, and your actual loan or tax figures may differ slightly depending on your lender's or employer's method.</p>
</section>
""")

# ---------------------------------------------------------------- About
page("about.html", f"About {SITE_NAME}",
     f"Who runs {SITE_NAME}, why it exists, how it makes money and how to report a mistake in a calculator or guide.", body=f"""
<div class="prose">
<h1>About {SITE_NAME}</h1>
<p>{SITE_NAME} is a free site of calculators and guides for everyday money decisions in India. It is run by {OWNER}, an independent developer and trader.</p>
<h2>Why it exists</h2>
<p>Most calculators give you one number and stop. You cannot see how it was worked out, whether the tax rule behind it is still in force, or what would change the answer. This site was built to show the working: the formula, a year-by-year table and an example you can follow with a pencil.</p>
<h2>What is on the site</h2>
<p>There are {len(CALCS)} calculators in four groups: investment, loans, tax and salary, and trading. The <a href="guides.html">guides</a> use the same maths to answer questions a single calculator cannot, such as <a href="prepay-home-loan-or-invest.html">whether to prepay a home loan or invest</a>.</p>
<h2>What we will not do</h2>
<ul>
<li>We do not tell you which fund, share or policy to buy.</li>
<li>We do not take payment to mention or rank a bank, broker or fund. If that ever changes on any page, the page will say so.</li>
<li>We do not collect the numbers you type. All calculations run in your own browser.</li>
<li>We do not claim qualifications we do not have. {OWNER} is not a SEBI-registered adviser or a chartered accountant. For a decision that matters, please speak to one.</li>
</ul>
<h2>How the site is paid for</h2>
<p>The site is free and is meant to be supported by advertising from Google AdSense. Advertisers have no say in the calculators or guides. See the <a href="privacy.html">privacy policy</a> for how advertising cookies work.</p>
<h2>Accuracy and corrections</h2>
<p>Rates and rules change, and we make mistakes. <a href="how-we-check.html">How we check our figures</a> explains the tests and sources we use and lists recent corrections. If something looks wrong, <a href="contact.html">please write to us</a> with the page and the numbers you entered.</p>
</div>
""")

# ---------------------------------------------------------------- How we check
page("how-we-check.html", f"How We Check Our Figures | {SITE_NAME}",
     f"How {SITE_NAME} tests its calculators, chooses sources, dates its pages and corrects mistakes, with a list of recent changes.", body=f"""
<div class="prose">
<h1>How we check our figures</h1>
<p class="note">Updated {{{{UPDATED}}}}</p>
<p>A money calculator is only useful if you can trust it. This page explains what we do to earn that, and where the limits are.</p>
<h2>The maths</h2>
<p>All the calculations are in one file, separate from the design of the pages. Automatic tests run against it and compare its answers with results worked out in another way: the maturity value of a post office recurring deposit, for example, or a formula solved by hand. The tests also cover the awkward cases, such as a salary just above the {G.R}12 lakh rebate limit, or a loan with no interest.</p>
<p>The figures in our guides are produced by the same file. If a formula changes, a test fails until the guide is updated too.</p>
<h2>Rates and rules</h2>
<p>We prefer the body that makes the rule, such as the RBI, SEBI or a ministry. When we rely on a news report, a broker or a tax site instead, we list it under Sources so that you can judge it. These are the times when each group of figures is due for a check:</p>
<ul>
<li><strong>Income tax and capital gains:</strong> after each Union Budget, in February.</li>
<li><strong>PPF, Sukanya Samriddhi and post office rates:</strong> every quarter, when the government announces them.</li>
<li><strong>STT, exchange charges and lot sizes:</strong> when a new circular takes effect.</li>
<li><strong>Repo rate:</strong> after each RBI policy meeting.</li>
</ul>
<h2>What the dates mean</h2>
<p>The date on a page changes only when its text changes. We do not refresh dates to make old pages look new. Where a page depends on a rate, it also says when that rate was last checked.</p>
<h2>What our numbers cannot do</h2>
<p>Most calculators assume a steady return or a rate that stays the same. Real life does neither. Banks round in different ways, so an EMI may differ by a rupee or two. Special cases in tax law are left out, and each page says which ones.</p>
<h2>Recent changes</h2>
<ul>
<li><strong>27 December 2026:</strong> Corrected the option P&amp;L page, which said stock options are settled in cash. They have been settled in shares since October 2019.</li>
<li><strong>27 December 2026:</strong> Replaced Forms 15G and 15H with Form 121 on the FD and RD pages.</li>
<li><strong>27 December 2026:</strong> Updated the NPS joining age to 85.</li>
<li><strong>27 December 2026:</strong> Added the repo rate rise to 6% to the home loan page.</li>
<li><strong>27 December 2026:</strong> Added gratuity, CAGR, inflation and goal planner calculators, and our first guides.</li>
<li><strong>14 December 2026:</strong> Checked STT and exchange charges against the rates in force since April 2026.</li>
</ul>
<h2>Found a mistake?</h2>
<p>Tell us through the <a href="contact.html">contact page</a>. Include the page, the numbers you entered and the result you expected. We fix confirmed errors and add them to the list above.</p>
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
<p class="note">Last updated: {{{{UPDATED}}}}</p>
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
<p class="note">Last updated: {{{{UPDATED}}}}</p>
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
<p class="note">Last updated: {{{{UPDATED}}}}</p>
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
urls = [""] + [c["slug"] for c in CALCS] + ["guides.html"] + [g["slug"] for g in GUIDES] + ["about.html", "how-we-check.html", "contact.html", "privacy.html", "terms.html", "disclaimer.html"]
if "contact.html" not in BUILT:   # kept as it is; still needs a date for the sitemap
    with open(os.path.join(ROOT, "contact.html"), encoding="utf-8") as f:
        stamp("contact.html", re.search(r"<main.*?</main>", f.read(), re.S).group(0))
DATES = {k: v for k, v in sorted(DATES.items()) if k in BUILT}
with open(DATES_FILE, "w", encoding="utf-8") as f:
    json.dump(DATES, f, indent=1)
    f.write("\n")
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{clean(u or 'index.html')}</loc><lastmod>{DATES[u or "index.html"]["date"]}</lastmod></url>\n")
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
