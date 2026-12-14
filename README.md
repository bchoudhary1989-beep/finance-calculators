# FinCalc India

Fast static website of Indian finance calculators. Plain HTML, CSS and JavaScript: no framework, no backend, no build step needed to run it.

Live at https://niveshcalc.com/ (Cloudflare Pages, deployed from the `main` branch; every push to `main` redeploys it).

## Calculators

| Category | Calculators |
| --- | --- |
| Investment | SIP, Lumpsum, FD, PPF, SWP, Retirement corpus |
| Loans | Home loan EMI, Car and personal loan EMI, Loan prepayment |
| Tax | Income tax, old vs new regime (FY 2025-26 and FY 2026-27) |
| Trading | Coming next: option P&L, brokerage and charges, position size, F&O margin, capital gains tax |

Every calculator page has sliders and number boxes, instant results in Indian number format, a chart, a year-by-year table, a "how to read the result" section, a worked example, the formula, 5 FAQs with FAQ schema, Open Graph tags, light and dark mode, and two empty ad slots.

## Files

- `js/finance.js`: all the maths, as pure functions with no page code. Works in the browser and in Node.
- `js/app.js`: reads the inputs, calls `finance.js`, draws the results, chart and table, and runs the dark mode switch.
- `tests/finance.test.js`: unit tests that compare every calculator with known results.
- `tools/calculators.py`: the content of every calculator page (inputs, example, formula, FAQs and so on).
- `tools/build.py`: the shared layout. Writes every `.html` page, `sitemap.xml`, `robots.txt` and `manifest.json`.
- `tools/make_icons.py`: makes the app icons and the social sharing image in `icons/` (needs Pillow).
- `css/style.css`: shared styles, with light and dark colours.
- `google3c001c587efbcab5.html`: Google Search Console verification. Keep it.

## Commands

```
node --test tests/          # run the unit tests (Node 18 or newer)
python3 tools/build.py      # rebuild all pages after changing content
python3 tools/make_icons.py # only if you change the icons
```

`contact.html` holds the contact email and is left alone by the build unless you set the `SITE_EMAIL` environment variable to your address before running `build.py`.

## Adding a new calculator

1. **Maths.** Add a function to `js/finance.js` and export it in the `return { ... }` at the bottom. Keep it pure: numbers in, a plain object out, with a `yearly` list for the table and chart.
2. **Test.** Add a test to `tests/finance.test.js` that checks the result against a value from a bank, AMC or government calculator, or a closed-form formula. Run `node --test tests/`.
3. **Wiring.** Add an entry to `calcs` in `js/app.js` with the same key you will use as `calc` below. It lists the input ids, calls your function, and fills the results (`set`), chart (`chart`) and table (`rows`).
4. **Page.** Add a dict to `CALCS` in `tools/calculators.py`: `slug`, `cat` (investment, loans, tax or trading), `calc`, `name`, `tile`, `title`, `desc`, `h1`, `lead`, `inputs`, `results`, `chart`, `legend`, `head`, `formula`, `example`, `read`, `prose`, exactly 5 `faqs`, and 4 `related` slugs. Copy an existing entry as a start.
5. **Build and check.** Run `python3 tools/build.py`, open the page, and compare the result with your test. The page is added to the home page, footer and sitemap automatically.

## Ads

Each calculator page has two empty slots: `<div class="ad-slot" data-slot="below-result">` and `data-slot="in-content"`. They take no space while empty. After AdSense approval, paste the ad unit code inside them (in `ad_slot()` in `tools/build.py`), add the AdSense script to the page head, add `ads.txt` at the site root, and update `privacy.html`.

## Domain

The site address is set by `DOMAIN` at the top of `tools/build.py` (now `https://niveshcalc.com`). Changing it and rebuilding updates canonical links, Open Graph URLs, the sitemap and robots.txt. `contact.html` is not rebuilt without `SITE_EMAIL`, so update its URLs by hand if the domain changes again.

## Rates used

- PPF: 7.1% (October to December 2026). Reviewed by the government every quarter.
- Income tax, new regime: nil to ₹4L, 5% to ₹8L, 10% to ₹12L, 15% to ₹16L, 20% to ₹20L, 25% to ₹24L, 30% above. ₹75,000 standard deduction, 87A rebate up to ₹60,000 for taxable income up to ₹12L with marginal relief. Old regime: nil to ₹2.5L (₹3L at 60+, ₹5L at 80+), 5% to ₹5L, 20% to ₹10L, 30% above, ₹50,000 standard deduction, 87A rebate up to ₹12,500 to ₹5L. Surcharge 10/15/25/37% (new regime capped at 25%) with marginal relief, 4% cess. Unchanged by Budget 2026. Recheck after each Union Budget, every February.
