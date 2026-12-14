# FinCalc India

Fast static website of Indian finance calculators: SIP, lumpsum, home loan EMI, FD, and income tax (old vs new regime, FY 2025-26 and FY 2026-27).

Plain HTML, CSS and JavaScript. No backend, no frameworks, no build step needed to run it. Open `index.html` or upload the folder to any static host (GitHub Pages, Netlify, Cloudflare Pages, shared hosting).

## Before you go live

1. The site URL is set to `https://bchoudhary1989-beep.github.io/finance-calculators`. If you move to your own domain, change `DOMAIN` in `tools/build.py` and rebuild. (Search engines only read `robots.txt` at a domain root, so it takes effect once you use your own domain; submit `sitemap.xml` in Google Search Console meanwhile.)
2. Replace the placeholder email `hello@example.com` on the Contact and Privacy pages.
3. Optionally rename the site (`FinCalc India`).

The easiest way is to change `DOMAIN`, `EMAIL` and `SITE_NAME` at the top of `tools/build.py` and run `python3 tools/build.py`. That regenerates every page, `sitemap.xml` and `robots.txt`. You can also edit the HTML files directly.

## Files

- `index.html`, `about.html`, `contact.html`, `privacy.html`, `404.html`
- `sip-calculator.html`, `lumpsum-calculator.html`, `home-loan-emi-calculator.html`, `fd-calculator.html`, `income-tax-calculator.html`
- `css/style.css` (shared styles), `js/calc.js` (all calculator maths, runs in the browser)
- `sitemap.xml`, `robots.txt`
- `tools/build.py` (optional page generator holding all page content)

## Tax rules used

New regime: nil to ₹4L, 5% to ₹8L, 10% to ₹12L, 15% to ₹16L, 20% to ₹20L, 25% to ₹24L, 30% above. ₹75,000 standard deduction, 87A rebate up to ₹60,000 for taxable income up to ₹12L with marginal relief. Old regime: nil to ₹2.5L (₹3L at 60+, ₹5L at 80+), 5% to ₹5L, 20% to ₹10L, 30% above, ₹50,000 standard deduction, 87A rebate up to ₹12,500 to ₹5L. Surcharge 10/15/25/37% (new regime capped at 25%) with marginal relief, 4% cess. Review after each Union Budget.
