#!/usr/bin/env python3
"""Builds the static HTML pages of the site.

The site itself is plain HTML, CSS and JavaScript and needs no build step to run.
This script only saves you from editing the shared header and footer in every
file by hand. Edit the content below, then run:  python3 tools/build.py
It rewrites the .html files and sitemap.xml in the folder above this one.
"""
import json
import os
from datetime import date

SITE_NAME = "FinCalc India"
DOMAIN = "https://bchoudhary1989-beep.github.io/finance-calculators"   # no trailing slash
EMAIL = "hello@example.com"          # <-- replace with your real contact email
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = date.today().isoformat()

NAV = [
    ("sip-calculator.html", "SIP"),
    ("lumpsum-calculator.html", "Lumpsum"),
    ("home-loan-emi-calculator.html", "Home loan EMI"),
    ("fd-calculator.html", "FD"),
    ("income-tax-calculator.html", "Income tax"),
]
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='7' fill='%230f6e56'/%3E%3Ctext x='16' y='23' font-size='20' "
           "text-anchor='middle' fill='white' font-family='Arial'%3E%E2%82%B9%3C/text%3E%3C/svg%3E")


def page(path, title, desc, body, calc=None, schema_type="WebPage"):
    url = DOMAIN + "/" + ("" if path == "index.html" else path)
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == path else ""}>{label}</a>' for href, label in NAV)
    schema = {"@context": "https://schema.org", "@type": schema_type, "name": title, "description": desc, "url": url}
    if schema_type == "WebApplication":
        schema.update({"applicationCategory": "FinanceApplication", "operatingSystem": "Any",
                       "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}})
    script = '\n<script src="js/calc.js" defer></script>' if calc else ""
    html = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#0f6e56">
<link rel="icon" href="{FAVICON}">
<link rel="stylesheet" href="css/style.css">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>
</head>
<body{f' data-calc="{calc}"' if calc else ''}>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="logo" href="./"><span>&#8377;</span>{SITE_NAME}</a>
<nav class="main" aria-label="Calculators">{nav}</nav>
</div></header>
<main id="main"><div class="wrap">
{body.strip()}
</div></main>
<footer class="site"><div class="wrap">
<nav aria-label="Site">{"".join(f'<a href="{h}">{l} calculator</a>' for h, l in NAV)}<a href="about.html">About</a><a href="contact.html">Contact</a><a href="privacy.html">Privacy</a></nav>
<p>Results are estimates for education and planning only, not financial, tax or investment advice. Check with a qualified adviser before you decide.</p>
<p>&copy; {date.today().year} {SITE_NAME}</p>
</div></footer>{script}
</body>
</html>
"""
    with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
        f.write(html)


def field(id, label, value, mn, mx, step, hint="", prefix=""):
    h = f'<span class="hint">{hint}</span>' if hint else ""
    return f"""<div class="field">
<label for="{id}"><span>{label}{h}</span><input type="number" id="{id}" value="{value}" min="{mn}" max="{mx}" step="{step}" inputmode="decimal"></label>
<input type="range" id="{id}-r" value="{value}" min="{mn}" max="{mx}" step="{step}" aria-label="{label}">
</div>"""


def results(rows, bar=("Invested", "Returns")):
    dl = "".join(f'<dt>{l}</dt><dd id="{i}"{" class=big" if big else ""}>&ndash;</dd>' for l, i, big in rows)
    return f"""<div class="card results" aria-live="polite">
<dl>{dl}<dd class="words" id="r-words"></dd></dl>
<div class="bar" aria-hidden="true"><span id="bar-a"></span></div>
<div class="legend"><span><i class="k1"></i>{bar[0]}</span><span><i class="k2"></i>{bar[1]}</span></div>
</div>"""


# ---------------------------------------------------------------- SIP
page("sip-calculator.html",
     "SIP Calculator: Mutual Fund SIP Returns in Rupees",
     "Free SIP calculator for India. Find the future value of a monthly mutual fund SIP, total invested and estimated returns, with a worked example in rupees.",
     calc="sip", schema_type="WebApplication", body=f"""
<h1>SIP Calculator</h1>
<p class="lead">See what a monthly SIP in a mutual fund could grow to, how much you put in, and how much comes from returns.</p>
<section class="calc">
<div class="card">
{field("amt", "Monthly investment (&#8377;)", 10000, 500, 200000, 500)}
{field("rate", "Expected return (% a year)", 12, 1, 30, 0.1)}
{field("years", "Time period (years)", 10, 1, 40, 1)}
</div>
{results([("Total invested", "r-inv", False), ("Estimated returns", "r-gain", False), ("Future value", "r-total", True)])}
</section>

<section class="card example">
<h2>Worked example</h2>
<p>Priya invests &#8377;10,000 every month in an equity mutual fund for 10 years and expects 12% a year.</p>
<div class="scroll"><table>
<tbody>
<tr><td>Monthly rate (i)</td><td>12% &divide; 12 = 1% = 0.01</td></tr>
<tr><td>Number of instalments (n)</td><td>10 &times; 12 = 120</td></tr>
<tr><td>Future value</td><td>10,000 &times; [(1.01<sup>120</sup> &minus; 1) &divide; 0.01] &times; 1.01</td></tr>
<tr><td>Total invested</td><td>&#8377;12,00,000</td></tr>
<tr><td>Estimated returns</td><td>&#8377;11,23,391</td></tr>
<tr><td><strong>Maturity value</strong></td><td><strong>&#8377;23,23,391</strong></td></tr>
</tbody></table></div>
<p>Almost half of Priya's final corpus comes from compounding rather than from her own money.</p>
</section>

<section class="prose">
<h2>How the SIP calculator works</h2>
<p>A Systematic Investment Plan (SIP) lets you invest a fixed amount in a mutual fund at regular intervals, usually every month. Each instalment buys units at that day's net asset value (NAV). Over time you build up units, and their value rises or falls with the market. This calculator estimates what those instalments could be worth at the end of your chosen period if the fund earns a steady annual return.</p>
<h3>The formula</h3>
<p>The calculator uses the standard future value of an annuity due:</p>
<p><strong>FV = P &times; [((1 + i)<sup>n</sup> &minus; 1) &divide; i] &times; (1 + i)</strong></p>
<p>Here P is your monthly instalment, i is the monthly rate of return (the annual rate divided by 12 and by 100) and n is the total number of instalments. The final &times; (1 + i) term assumes you invest at the start of each month, so every instalment earns at least one month of return. That is how most Indian mutual fund SIP calculators work, so your figure should match the ones shown by fund houses.</p>
<h3>Why small SIPs grow large</h3>
<p>The money you invest in the first month compounds for the full period, while the last instalment barely grows. Because of this, the length of time matters more than the size of each instalment. Doubling your period from 10 to 20 years at 12% does not double your corpus; it more than quadruples it. Starting early is the single biggest lever you control.</p>
<h3>Choosing an expected return</h3>
<p>Mutual funds do not pay a fixed rate. Equity funds have historically delivered roughly 10% to 14% a year over long periods in India, with large swings in between. Debt funds usually return less but move less. Use a conservative figure, try a few rates, and treat the result as a range rather than a promise. Real returns also depend on the fund's expense ratio, exit loads and taxes.</p>
<h3>Tax on SIP returns</h3>
<p>Each SIP instalment is treated as a separate purchase with its own holding period. For equity funds, gains on units held over 12 months are long-term capital gains, taxed at 12.5% above &#8377;1.25 lakh of gains a year; shorter holdings are taxed at 20%. Debt fund gains are generally added to your income and taxed at your slab rate. This calculator shows pre-tax values.</p>
<h3>Limitations</h3>
<p>The result assumes the same return every year and the same instalment every month. Actual returns vary, and a step-up SIP, where you raise the instalment each year, will end with a larger corpus. Use the figure to plan, then review your progress at least once a year.</p>
</section>
""")

# ---------------------------------------------------------------- Lumpsum
page("lumpsum-calculator.html",
     "Lumpsum Calculator: One-Time Investment Returns in Rupees",
     "Free lumpsum calculator for India. Estimate how a one-time mutual fund investment grows with compound interest, with a worked example in rupees.",
     calc="lumpsum", schema_type="WebApplication", body=f"""
<h1>Lumpsum Calculator</h1>
<p class="lead">Estimate how a one-time investment grows over time with compounding.</p>
<section class="calc">
<div class="card">
{field("amt", "Investment amount (&#8377;)", 100000, 1000, 10000000, 1000)}
{field("rate", "Expected return (% a year)", 12, 1, 30, 0.1)}
{field("years", "Time period (years)", 10, 1, 40, 1)}
</div>
{results([("Amount invested", "r-inv", False), ("Estimated returns", "r-gain", False), ("Future value", "r-total", True)])}
</section>

<section class="card example">
<h2>Worked example</h2>
<p>Rahul receives a bonus of &#8377;1,00,000 and puts it all into a mutual fund for 10 years, expecting 12% a year.</p>
<div class="scroll"><table>
<tbody>
<tr><td>Growth factor</td><td>(1 + 0.12)<sup>10</sup> = 3.1058</td></tr>
<tr><td>Future value</td><td>1,00,000 &times; 3.1058</td></tr>
<tr><td>Amount invested</td><td>&#8377;1,00,000</td></tr>
<tr><td>Estimated returns</td><td>&#8377;2,10,585</td></tr>
<tr><td><strong>Maturity value</strong></td><td><strong>&#8377;3,10,585</strong></td></tr>
</tbody></table></div>
<p>Rahul's money roughly triples. At the same 12%, leaving it for 20 years would make it about &#8377;9.65 lakh.</p>
</section>

<section class="prose">
<h2>How the lumpsum calculator works</h2>
<p>A lumpsum investment is a single amount you invest at one time, rather than in instalments. Common examples are putting an annual bonus, the proceeds of a property sale or a maturing fixed deposit into a mutual fund. The whole amount starts working on day one, so it benefits from compounding for the full period.</p>
<h3>The formula</h3>
<p>The calculator uses annual compound growth:</p>
<p><strong>FV = P &times; (1 + r)<sup>t</sup></strong></p>
<p>P is the amount you invest, r is the expected annual return written as a decimal (12% becomes 0.12) and t is the number of years. Each year's return is added to the balance, and the next year's return is earned on that larger balance. That is the effect people call compounding, and it is why the growth curve gets steeper the longer you stay invested.</p>
<h3>The rule of 72</h3>
<p>A quick mental check: divide 72 by the annual return to estimate how many years it takes to double your money. At 12% that is about six years; at 8% about nine years. The calculator gives the exact figure, but the rule of 72 is handy when you are comparing options on the go.</p>
<h3>Lumpsum or SIP?</h3>
<p>If you already have the money, a lumpsum has more time in the market and, when markets rise steadily, ends with more than spreading the same amount over a SIP. The trade-off is timing risk: investing everything just before a fall hurts more. Many investors split the difference by parking a large sum in a liquid or arbitrage fund and moving it into equity through a systematic transfer plan (STP) over 6 to 12 months.</p>
<h3>Choosing a return rate</h3>
<p>Use a realistic, slightly cautious rate. Long-term equity mutual fund returns in India have often been in the 10% to 14% range, while debt funds and bank deposits are typically 6% to 8%. The calculator assumes the same return each year, which never happens in practice, so try a range of rates to see the best and worst cases.</p>
<h3>Inflation and tax</h3>
<p>The future value is in tomorrow's rupees. With inflation of around 5% to 6%, &#8377;3 lakh in ten years will buy much less than it does today. Capital gains tax on redemption will also reduce what you take home. Equity fund gains held over a year are taxed at 12.5% above &#8377;1.25 lakh a year. Treat the result as a pre-tax estimate.</p>
""")

# ---------------------------------------------------------------- EMI
page("home-loan-emi-calculator.html",
     "Home Loan EMI Calculator: Monthly EMI, Interest and Schedule",
     "Free home loan EMI calculator for India. Find your monthly EMI, total interest and a year-by-year repayment schedule, with a worked example in rupees.",
     calc="emi", schema_type="WebApplication", body=f"""
<h1>Home Loan EMI Calculator</h1>
<p class="lead">Work out your monthly EMI, the total interest you will pay, and how the balance falls each year.</p>
<section class="calc">
<div class="card">
{field("amt", "Loan amount (&#8377;)", 5000000, 100000, 50000000, 100000)}
{field("rate", "Interest rate (% a year)", 8.5, 5, 15, 0.05)}
{field("years", "Loan tenure (years)", 20, 1, 30, 1)}
</div>
{results([("Monthly EMI", "r-emi", True), ("Total interest", "r-int", False), ("Total amount paid", "r-total", False)], bar=("Principal", "Interest"))}
</section>

<section class="card">
<h2 style="margin-top:0">Year-by-year repayment schedule</h2>
<div class="scroll"><table>
<thead><tr><th>Year</th><th>Principal paid</th><th>Interest paid</th><th>Balance left</th></tr></thead>
<tbody id="sched"></tbody>
</table></div>
</section>

<section class="card example">
<h2>Worked example</h2>
<p>Anil and Meera take a home loan of &#8377;50,00,000 at 8.5% a year for 20 years.</p>
<div class="scroll"><table>
<tbody>
<tr><td>Monthly rate (r)</td><td>8.5% &divide; 12 = 0.7083% = 0.007083</td></tr>
<tr><td>Number of EMIs (n)</td><td>20 &times; 12 = 240</td></tr>
<tr><td>EMI</td><td>50,00,000 &times; r &times; (1 + r)<sup>240</sup> &divide; [(1 + r)<sup>240</sup> &minus; 1]</td></tr>
<tr><td><strong>Monthly EMI</strong></td><td><strong>&#8377;43,391</strong></td></tr>
<tr><td>Total paid over 20 years</td><td>&#8377;1,04,13,879</td></tr>
<tr><td>Total interest</td><td>&#8377;54,13,879</td></tr>
</tbody></table></div>
<p>They repay more than twice what they borrowed. In the first year, about &#8377;4.2 lakh of their &#8377;5.2 lakh in EMIs goes to interest.</p>
</section>

<section class="prose">
<h2>How the home loan EMI calculator works</h2>
<p>An EMI, or equated monthly instalment, is the fixed amount you pay your lender every month until the loan is repaid. Each EMI has two parts: interest on the balance still outstanding, and a repayment of principal. The EMI stays the same, but the mix changes over time. Early on, most of it is interest. Towards the end, most of it reduces the principal.</p>
<h3>The formula</h3>
<p>Indian banks and housing finance companies calculate EMIs on a monthly reducing balance using:</p>
<p><strong>EMI = P &times; r &times; (1 + r)<sup>n</sup> &divide; [(1 + r)<sup>n</sup> &minus; 1]</strong></p>
<p>P is the loan amount, r is the monthly interest rate (the annual rate divided by 12 and by 100) and n is the number of monthly instalments. The year-by-year table above is built by applying each month's interest to the outstanding balance and treating the rest of the EMI as principal repaid.</p>
<h3>What changes your EMI</h3>
<p>Three things drive the EMI: the amount, the rate and the tenure. A longer tenure lowers the EMI but sharply raises total interest. On &#8377;50 lakh at 8.5%, a 30-year loan cuts the EMI to about &#8377;38,446 but pushes total interest above &#8377;88 lakh. A shorter tenure does the opposite. Even a 0.25% lower rate saves a meaningful sum over 20 years, so it is worth negotiating or switching lenders when rates fall.</p>
<h3>Floating rates and prepayment</h3>
<p>Most Indian home loans are floating rate and linked to an external benchmark such as the RBI repo rate. When the rate changes, your lender usually adjusts the tenure and keeps the EMI the same, though you can ask to change the EMI instead. Banks cannot charge a prepayment penalty on floating-rate home loans taken by individuals, so part-prepaying in the early years is one of the most effective ways to cut total interest.</p>
<h3>Tax benefits</h3>
<p>Under the old tax regime, you can claim up to &#8377;2 lakh a year on interest for a self-occupied home under Section 24(b), and principal repayment counts toward the &#8377;1.5 lakh Section 80C limit. The new regime does not allow these deductions for a self-occupied home. Our <a href="income-tax-calculator.html">income tax calculator</a> shows which regime works better for you.</p>
<h3>Before you borrow</h3>
<p>Lenders also charge processing fees, and you will pay stamp duty and registration on the property. Many lenders like your total EMIs to stay under about 40% to 50% of take-home pay. Keep an emergency fund aside before committing.</p>
""")

# ---------------------------------------------------------------- FD
page("fd-calculator.html",
     "FD Calculator: Fixed Deposit Maturity and Interest in Rupees",
     "Free FD calculator for India. Find the maturity value and interest on a bank fixed deposit with quarterly or other compounding, with a worked example.",
     calc="fd", schema_type="WebApplication", body=f"""
<h1>FD Calculator</h1>
<p class="lead">Find out what your fixed deposit will be worth on maturity, and how much interest it earns.</p>
<section class="calc">
<div class="card">
{field("amt", "Deposit amount (&#8377;)", 100000, 1000, 10000000, 1000)}
{field("rate", "Interest rate (% a year)", 7, 1, 12, 0.05)}
{field("years", "Tenure (years)", 5, 0.25, 10, 0.25)}
<div class="field"><label for="freq"><span>Compounding</span><select id="freq">
<option value="12">Monthly</option><option value="4" selected>Quarterly</option><option value="2">Half-yearly</option><option value="1">Yearly</option>
</select></label></div>
</div>
<div class="card results" aria-live="polite">
<dl><dt>Amount deposited</dt><dd id="r-inv">&ndash;</dd><dt>Interest earned</dt><dd id="r-gain">&ndash;</dd>
<dt>Effective annual yield</dt><dd id="r-eff">&ndash;</dd><dt>Maturity value</dt><dd id="r-total" class="big">&ndash;</dd><dd class="words" id="r-words"></dd></dl>
<div class="bar" aria-hidden="true"><span id="bar-a"></span></div>
<div class="legend"><span><i class="k1"></i>Deposit</span><span><i class="k2"></i>Interest</span></div>
</div>
</section>

<section class="card example">
<h2>Worked example</h2>
<p>Sunita puts &#8377;1,00,000 in a 5-year bank FD at 7% a year, compounded quarterly.</p>
<div class="scroll"><table>
<tbody>
<tr><td>Rate per quarter</td><td>7% &divide; 4 = 1.75% = 0.0175</td></tr>
<tr><td>Number of quarters</td><td>5 &times; 4 = 20</td></tr>
<tr><td>Maturity value</td><td>1,00,000 &times; (1.0175)<sup>20</sup></td></tr>
<tr><td>Interest earned</td><td>&#8377;41,478</td></tr>
<tr><td><strong>Maturity value</strong></td><td><strong>&#8377;1,41,478</strong></td></tr>
</tbody></table></div>
<p>Because interest compounds every quarter, Sunita's effective yield is 7.19% a year, a little more than the 7% headline rate.</p>
</section>

<section class="prose">
<h2>How the FD calculator works</h2>
<p>A fixed deposit (FD) lets you lend a lump sum to a bank, small finance bank or NBFC for a fixed period at a rate agreed on the day you invest. The rate does not change for the life of the deposit, which makes FDs one of the most predictable places to keep savings in India. This calculator shows the maturity value of a cumulative FD, where interest is added back to the deposit instead of being paid out.</p>
<h3>The formula</h3>
<p>The calculator uses compound interest:</p>
<p><strong>A = P &times; (1 + r &divide; k)<sup>k &times; t</sup></strong></p>
<p>P is the amount deposited, r is the annual rate as a decimal, k is the number of times interest is compounded a year, and t is the tenure in years. Most Indian banks compound FD interest quarterly, so the calculator uses quarterly compounding by default. You can switch to monthly, half-yearly or yearly to match your bank's terms.</p>
<h3>Effective yield</h3>
<p>The more often interest compounds, the more you earn, because each interest credit starts earning interest itself. The effective annual yield shows the true one-year return after compounding. Use it when you compare deposits that compound at different frequencies.</p>
<h3>Cumulative and payout FDs</h3>
<p>In a non-cumulative FD, interest is paid out monthly or quarterly instead of being reinvested, so there is no compounding. Your total interest is then roughly principal &times; rate &times; years. That suits retirees who need regular income, but it ends with less money than a cumulative FD at the same rate.</p>
<h3>Tax on FD interest</h3>
<p>FD interest is fully taxable at your income tax slab rate in the year it accrues, even if you only receive it at maturity. Banks deduct TDS of 10% once your interest from that bank crosses &#8377;50,000 in a year, or &#8377;1,00,000 for senior citizens. If your total income is below the taxable limit, you can submit Form 15G, or Form 15H if you are a senior citizen, to avoid TDS. The amount this calculator shows is before tax.</p>
<h3>Things to keep in mind</h3>
<p>Senior citizens usually get an extra 0.25% to 0.50%. Breaking an FD early typically costs a penalty of around 0.5% to 1% on the rate. Deposits in each bank are insured by DICGC up to &#8377;5 lakh per depositor, including interest, so consider spreading large sums across banks. Small finance banks may offer higher rates for the same reason they carry slightly more risk.</p>
""")

# ---------------------------------------------------------------- Income tax
def tax_field(id, label, value, hint=""):
    h = f'<span class="hint">{hint}</span>' if hint else ""
    return f"""<div class="field"><label for="{id}"><span>{label}{h}</span><input type="number" id="{id}" value="{value}" min="0" step="1000" inputmode="numeric"></label></div>"""


tax_rows = [("Taxable income", "taxable"), ("Tax on slabs", "base"), ("Rebate (Sec 87A)", "rebate"),
            ("Surcharge", "sc"), ("Health &amp; education cess (4%)", "cess")]
tax_tbody = "".join(f'<tr><td>{l}</td><td id="o-{i}">&ndash;</td><td id="n-{i}">&ndash;</td></tr>' for l, i in tax_rows)

page("income-tax-calculator.html",
     "Income Tax Calculator FY 2026-27: Old vs New Regime",
     "Compare tax under the old and new regime for FY 2025-26 and FY 2026-27. Includes the Rs 12 lakh rebate, Rs 75,000 standard deduction and a worked example.",
     calc="tax", schema_type="WebApplication", body=f"""
<h1>Income Tax Calculator: Old vs New Regime</h1>
<p class="lead">Compare your tax under both regimes for FY 2025-26 and FY 2026-27 (AY 2026-27 and AY 2027-28), and see which one saves you more.</p>
<section class="calc">
<div class="card">
{tax_field("salary", "Gross salary (&#8377; a year)", 1500000, "Before any deductions")}
{tax_field("other", "Other income (&#8377;)", 0, "Interest, rent and similar income taxed at slab rates")}
<div class="field"><label for="age"><span>Your age</span><select id="age"><option value="0">Below 60</option><option value="1">60 to 79</option><option value="2">80 or above</option></select></label></div>
<p class="note"><strong>Old regime deductions</strong> (ignored under the new regime)</p>
{tax_field("d80c", "Section 80C (&#8377;)", 150000, "PPF, ELSS, EPF, life insurance, principal. Max &#8377;1,50,000")}
{tax_field("d80d", "Section 80D (&#8377;)", 25000, "Health insurance premiums")}
{tax_field("hra", "HRA exemption (&#8377;)", 0, "Exempt part of house rent allowance")}
{tax_field("hli", "Home loan interest (&#8377;)", 0, "Self-occupied, Section 24(b). Max &#8377;2,00,000")}
{tax_field("dother", "Other deductions (&#8377;)", 50000, "80CCD(1B) NPS, 80E, 80G, 80TTA and so on")}
</div>
<div class="card results" aria-live="polite">
<div class="scroll"><table>
<thead><tr><th></th><th>Old regime</th><th>New regime</th></tr></thead>
<tbody>{tax_tbody}
<tr><td><strong>Total tax</strong></td><td><strong id="o-total">&ndash;</strong></td><td><strong id="n-total">&ndash;</strong></td></tr>
</tbody></table></div>
<p class="verdict" id="verdict"></p>
<p class="note">Salaried standard deduction is applied automatically: &#8377;75,000 under the new regime and &#8377;50,000 under the old.</p>
</div>
</section>

<section class="card">
<h2 style="margin-top:0">Tax slabs used</h2>
<div class="calc">
<div class="scroll"><table>
<thead><tr><th>New regime income</th><th>Rate</th></tr></thead>
<tbody>
<tr><td>Up to &#8377;4 lakh</td><td>Nil</td></tr>
<tr><td>&#8377;4 lakh to &#8377;8 lakh</td><td>5%</td></tr>
<tr><td>&#8377;8 lakh to &#8377;12 lakh</td><td>10%</td></tr>
<tr><td>&#8377;12 lakh to &#8377;16 lakh</td><td>15%</td></tr>
<tr><td>&#8377;16 lakh to &#8377;20 lakh</td><td>20%</td></tr>
<tr><td>&#8377;20 lakh to &#8377;24 lakh</td><td>25%</td></tr>
<tr><td>Above &#8377;24 lakh</td><td>30%</td></tr>
</tbody></table></div>
<div class="scroll"><table>
<thead><tr><th>Old regime income (below 60)</th><th>Rate</th></tr></thead>
<tbody>
<tr><td>Up to &#8377;2.5 lakh</td><td>Nil</td></tr>
<tr><td>&#8377;2.5 lakh to &#8377;5 lakh</td><td>5%</td></tr>
<tr><td>&#8377;5 lakh to &#8377;10 lakh</td><td>20%</td></tr>
<tr><td>Above &#8377;10 lakh</td><td>30%</td></tr>
</tbody></table>
<p class="note">Old regime nil band is &#8377;3 lakh for ages 60 to 79 and &#8377;5 lakh for 80 and above.</p></div>
</div>
</section>

<section class="card example">
<h2>Worked example</h2>
<p>Vikram, aged 34, earns a salary of &#8377;15,00,000. He invests &#8377;1,50,000 under 80C, pays &#8377;25,000 for health insurance (80D) and puts &#8377;50,000 into NPS under 80CCD(1B).</p>
<div class="scroll"><table>
<thead><tr><th></th><th>Old regime</th><th>New regime</th></tr></thead>
<tbody>
<tr><td>Standard deduction</td><td>&#8377;50,000</td><td>&#8377;75,000</td></tr>
<tr><td>Other deductions</td><td>&#8377;2,25,000</td><td>Not allowed</td></tr>
<tr><td>Taxable income</td><td>&#8377;12,25,000</td><td>&#8377;14,25,000</td></tr>
<tr><td>Tax on slabs</td><td>&#8377;1,80,000</td><td>&#8377;93,750</td></tr>
<tr><td>Cess at 4%</td><td>&#8377;7,200</td><td>&#8377;3,750</td></tr>
<tr><td><strong>Total tax</strong></td><td><strong>&#8377;1,87,200</strong></td><td><strong>&#8377;97,500</strong></td></tr>
</tbody></table></div>
<p>Even after claiming &#8377;2.25 lakh of deductions, Vikram pays &#8377;89,700 more under the old regime. The new regime is the better choice for him.</p>
</section>

<section class="prose">
<h2>How the income tax calculator works</h2>
<p>India has two income tax regimes for individuals. The new regime under Section 115BAC has lower rates but drops most deductions and exemptions. The old regime has higher rates but lets you claim deductions such as 80C, 80D, HRA and home loan interest. The new regime is the default, so if you want the old one you have to choose it when you file your return (salaried people can also tell their employer at the start of the year).</p>
<h3>Step by step</h3>
<p>For each regime the calculator subtracts the salaried standard deduction, adds any other income, and, for the old regime only, subtracts your deductions within their legal limits. It then applies the slab rates in the tables above to work out tax on slabs.</p>
<p>Next comes the Section 87A rebate. Under the new regime, a resident whose taxable income is up to &#8377;12 lakh gets a rebate of up to &#8377;60,000, which wipes out their tax. Add the &#8377;75,000 standard deduction and a salary of up to &#8377;12.75 lakh is tax-free. Just above &#8377;12 lakh, marginal relief makes sure your tax is never more than the income above &#8377;12 lakh. Under the old regime, the rebate is up to &#8377;12,500 for taxable income up to &#8377;5 lakh.</p>
<p>A surcharge applies on high incomes: 10% above &#8377;50 lakh, 15% above &#8377;1 crore, 25% above &#8377;2 crore and, under the old regime only, 37% above &#8377;5 crore. The new regime caps it at 25%. Marginal relief is applied here too. Finally, 4% health and education cess is added on tax plus surcharge.</p>
<h3>Which regime should you pick?</h3>
<p>The old regime only wins if your deductions are large. As a rough guide, at incomes of &#8377;15 to &#8377;20 lakh you typically need well over &#8377;4 lakh of deductions and exemptions (80C, 80D, HRA, home loan interest and NPS combined) before the old regime comes out ahead. Enter your own numbers above to see your break-even.</p>
<h3>Which years this covers</h3>
<p>These are the rates set by Budget 2025 for FY 2025-26. Budget 2026 left personal tax slabs unchanged, so they also apply for FY 2026-27, the first year under the new Income-tax Act, 2025, which renumbers sections but keeps these rates.</p>
<h3>What this calculator leaves out</h3>
<p>Capital gains taxed at special rates (such as on shares and equity mutual funds), lottery winnings and similar income have their own rates, and the 87A rebate does not apply to them. Employer NPS contributions, standard deduction on family pension and other special cases are also not modelled. Use the result as an estimate and confirm with a tax professional or the official Income Tax Department calculator before you file.</p>
""")

# ---------------------------------------------------------------- Home
tiles = [
    ("sip-calculator.html", "SIP calculator", "Future value of a monthly mutual fund SIP."),
    ("lumpsum-calculator.html", "Lumpsum calculator", "How a one-time investment grows with compounding."),
    ("home-loan-emi-calculator.html", "Home loan EMI calculator", "Monthly EMI, total interest and a yearly schedule."),
    ("fd-calculator.html", "FD calculator", "Maturity value and interest on a bank fixed deposit."),
    ("income-tax-calculator.html", "Income tax calculator", "Old vs new regime for FY 2025-26 and FY 2026-27."),
]
page("index.html",
     f"{SITE_NAME}: Free SIP, EMI, FD and Income Tax Calculators",
     "Free, fast Indian finance calculators: SIP, lumpsum, home loan EMI, FD and income tax old vs new regime. Clear results in rupees with worked examples.",
     schema_type="WebSite", body=f"""
<h1>Free Indian finance calculators</h1>
<p class="lead">Quick, accurate calculators for investing, loans and tax, with every result in rupees. Nothing to sign up for, and your numbers never leave your device.</p>
<div class="grid">
{"".join(f'<a class="card tile" href="{h}"><h2>{t}</h2><p>{d}</p></a>' for h, t, d in tiles)}
</div>
<section class="prose">
<h2>Why use these calculators?</h2>
<p>Each calculator uses the same formulas Indian banks, mutual funds and the Income Tax Department use, explains how the number is worked out, and shows a worked example you can check by hand. The pages are small and load fast on any phone, even on a slow connection.</p>
<p>All results are estimates for planning. Returns on market-linked investments are not guaranteed, and your actual loan or tax figures may differ slightly depending on your lender's or employer's method.</p>
</section>
""")

# ---------------------------------------------------------------- About
page("about.html", f"About {SITE_NAME}",
     f"About {SITE_NAME}: free, simple finance calculators for Indian savers, borrowers and taxpayers.", body=f"""
<div class="prose">
<h1>About {SITE_NAME}</h1>
<p>{SITE_NAME} is a set of free calculators for everyday money decisions in India: how much a SIP or lumpsum could grow to, what a home loan will really cost, what a fixed deposit pays, and which income tax regime leaves you with more.</p>
<h2>What we aim for</h2>
<p><strong>Clear.</strong> Every calculator shows the formula it uses and a worked example in rupees, so you can follow the maths yourself.</p>
<p><strong>Fast.</strong> The site is plain HTML, CSS and a small script. There are no ads, trackers or heavy frameworks, so pages open almost instantly, even on a basic phone.</p>
<p><strong>Private.</strong> Calculations happen in your browser. We do not collect or store the numbers you enter.</p>
<h2>Accuracy</h2>
<p>We keep tax rates and rules up to date with the latest Union Budget and check our results against standard formulas. Even so, these tools give estimates for planning and learning. They are not financial, investment or tax advice. Please speak to a qualified professional before making a decision.</p>
<p>Found a mistake or want another calculator? <a href="contact.html">Let us know</a>.</p>
</div>
""")

# ---------------------------------------------------------------- Contact
page("contact.html", f"Contact {SITE_NAME}",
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
<p class="note">Last updated: {date.today().strftime("%d %B %Y")}</p>
<h2>The short version</h2>
<p>Our calculators run entirely in your browser. The amounts, rates and incomes you type are never sent to us or anyone else, and are gone when you close the page.</p>
<h2>What we collect</h2>
<p>We do not use cookies, analytics, advertising or tracking scripts, and we do not ask you to create an account. Like any website, our hosting provider may keep standard server logs (such as IP address, browser type and the page requested) for security and to keep the site running. These logs are not used to identify you.</p>
<h2>If you email us</h2>
<p>If you contact us by email, we use your email address and message only to reply to you. We do not sell or share it, and we delete correspondence when it is no longer needed.</p>
<h2>Links to other sites</h2>
<p>We may link to other websites, such as official government pages. Their own privacy policies apply once you leave our site.</p>
<h2>Changes</h2>
<p>If we add analytics, advertising or any other service that collects data, we will update this page first and say what is collected and why.</p>
<h2>Contact</h2>
<p>Questions about privacy? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div>
""")

# ---------------------------------------------------------------- 404
page("404.html", f"Page not found | {SITE_NAME}", "The page you were looking for could not be found.", body="""
<div class="prose"><h1>Page not found</h1><p>Sorry, that page does not exist. Try one of the calculators below.</p></div>
<div class="grid">""" + "".join(f'<a class="card tile" href="{h}"><h2>{t}</h2><p>{d}</p></a>' for h, t, d in tiles) + "</div>")

# ---------------------------------------------------------------- sitemap + robots
urls = ["", "sip-calculator.html", "lumpsum-calculator.html", "home-loan-emi-calculator.html",
        "fd-calculator.html", "income-tax-calculator.html", "about.html", "contact.html", "privacy.html"]
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>{TODAY}</lastmod></url>\n")
    f.write("</urlset>\n")
with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
print("Built site in", ROOT)
