# NiveshCalc

Fast static website of Indian finance calculators. Plain HTML, CSS and JavaScript: no framework, no backend, no build step needed to run it.

Live at https://niveshcalc.com/ (Cloudflare Pages, deployed from the `main` branch; every push to `main` redeploys it).

## Calculators

| Category | Calculators |
| --- | --- |
| Investment | SIP, Lumpsum, FD, PPF, SWP, Retirement corpus |
| Loans | Home loan EMI, Car and personal loan EMI, Loan prepayment |
| Tax | Income tax, old vs new regime (FY 2025-26 and FY 2026-27); Capital gains tax |
| Trading | Option P&L, Brokerage and charges, Position size, F&O margin (estimate) |

Every calculator page has sliders and number boxes, instant results in Indian number format, a chart, a year-by-year table, a "how to read the result" section, a worked example, the formula, 5 FAQs with FAQ schema, Open Graph tags, light and dark mode, and two empty ad slots.

## Files

- `js/finance.js`: all the maths, as pure functions with no page code. Works in the browser and in Node.
- `js/app.js`: reads the inputs, calls `finance.js`, draws the results, chart and table, and runs the dark mode switch.
- `tests/finance.test.js`: unit tests that compare every calculator with known results.
- `tests/links.test.js`: checks that links between pages use the final address and lead to a page that exists.
- `tools/calculators.py`: the content of every calculator page (inputs, example, formula, FAQs and so on).
- `tools/sip_pages.py`: the fixed-amount SIP pages (₹500, ₹1,000, ₹2,000, ₹5,000 and ₹10,000 a month). Each has its own write-up and FAQs; the tables are worked out with the same maths as `sip()`. Add new ones a few a week, each with its own angle, never in bulk.
- `tools/build.py`: the shared layout. Writes every `.html` page, `sitemap.xml`, `robots.txt` and `manifest.json`.
- `tools/make_icons.py`: makes the app icons and the social sharing image in `icons/` (needs Pillow).
- `css/style.css`: shared styles, with light and dark colours.
- `google3c001c587efbcab5.html`: Google Search Console verification. Keep it.
- `ads.txt`: Google AdSense publisher record (pub-5225937731498824). Keep it.

## Commands

```
node --test tests/          # run the unit tests (Node 18 or newer)
python3 tools/build.py      # rebuild all pages after changing content
python3 tools/make_icons.py # only if you change the icons
```

`contact.html` holds the contact email and is left alone by the build unless you set the `SITE_EMAIL` environment variable to your address before running `build.py`.

## Page addresses

Cloudflare Pages serves `sip-calculator.html` at `/sip-calculator` and redirects the `.html` address there. In `tools/` keep writing links as `sip-calculator.html`; `build.py` publishes them without `.html`, so visitors and search engines go straight to the final address. In `contact.html`, which is edited by hand, leave `.html` out of links. `tests/links.test.js` checks this.

Because of this, links between pages do not work if you open the files by double-clicking them or use a basic web server. To browse the site on your own computer run `npx serve` in this folder.

## Adding a new calculator

1. **Maths.** Add a function to `js/finance.js` and export it in the `return { ... }` at the bottom. Keep it pure: numbers in, a plain object out, with a `yearly` list for the table and chart.
2. **Test.** Add a test to `tests/finance.test.js` that checks the result against a value from a bank, AMC or government calculator, or a closed-form formula. Run `node --test tests/`.
3. **Wiring.** Add an entry to `calcs` in `js/app.js` with the same key you will use as `calc` below. It lists the input ids, calls your function, and fills the results (`set`), chart (`chart`) and table (`rows`).
4. **Page.** Add a dict to `CALCS` in `tools/calculators.py`: `slug`, `cat` (investment, loans, tax or trading), `calc`, `name`, `tile`, `title`, `desc`, `h1`, `lead`, `inputs`, `results`, `chart`, `legend`, `head`, `formula`, `example`, `read`, `prose`, exactly 5 `faqs`, and 4 `related` slugs. Copy an existing entry as a start.
5. **Build and check.** Run `python3 tools/build.py`, open the page, and compare the result with your test. The page is added to the home page, footer and sitemap automatically.

## Ads

AdSense auto ads are on (publisher `ca-pub-5225937731498824`). The script is `ADSENSE` in `tools/build.py` and goes in the head of every built page except `404.html`; `contact.html` has it added by hand because the build skips that page without `SITE_EMAIL`. `ads.txt` is at the site root and `privacy.html` explains the ad cookies. Each calculator page also has two empty manual slots (`data-slot="below-result"` and `"in-content"`, see `ad_slot()`), not used while auto ads are on.

## Domain

The site address is set by `DOMAIN` at the top of `tools/build.py` (now `https://niveshcalc.com`). Changing it and rebuilding updates canonical links, Open Graph URLs, the sitemap and robots.txt. `contact.html` is not rebuilt without `SITE_EMAIL`, so update its URLs by hand if the domain changes again.

## Rates used

- Trading charges (NSE), checked 14 Dec 2026: STT delivery 0.1% both sides, intraday 0.025% sell, futures 0.05% sell, options 0.15% of premium sold (Budget 2026, from 1 April 2026). NSE transaction charges from 1 March 2026: 0.00307% equity, 0.00183% futures, 0.03553% options premium. SEBI ₹10/crore. Stamp duty on buy: 0.015% delivery, 0.003% intraday and options, 0.002% futures. GST 18% on brokerage + exchange + SEBI. Rates live in `CHARGE_RATES` in `js/finance.js`.
- Capital gains (`CG_RULES` in `js/finance.js`): listed equity STCG 20%, LTCG 12.5% above ₹1.25 lakh after 12 months; property, unlisted shares, physical gold 12.5% after 24 months; debt MF bought from 1 April 2023 at slab. Unchanged by Budget 2026.
- Lot sizes in defaults: Nifty 65, Bank Nifty 30 (from January 2026).

- PPF: 7.1% (October to December 2026). Reviewed by the government every quarter.
- Income tax, new regime: nil to ₹4L, 5% to ₹8L, 10% to ₹12L, 15% to ₹16L, 20% to ₹20L, 25% to ₹24L, 30% above. ₹75,000 standard deduction, 87A rebate up to ₹60,000 for taxable income up to ₹12L with marginal relief. Old regime: nil to ₹2.5L (₹3L at 60+, ₹5L at 80+), 5% to ₹5L, 20% to ₹10L, 30% above, ₹50,000 standard deduction, 87A rebate up to ₹12,500 to ₹5L. Surcharge 10/15/25/37% (new regime capped at 25%) with marginal relief, 4% cess. Unchanged by Budget 2026. Recheck after each Union Budget, every February.
