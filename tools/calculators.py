"""Content of every calculator page. tools/build.py turns each entry into an HTML page.

To add a calculator, add its maths to js/finance.js (with a test in tests/), its wiring to js/app.js,
and one dict to CALCS below. See README.md for the full steps.
"""

R = "&#8377;"

CATEGORIES = [
    ("investment", "Investment"),
    ("loans", "Loans"),
    ("tax", "Tax and salary"),
    ("trading", "Trading"),
]


def field(id, label, value, mn, mx, step, hint="", money=False):
    h = f'<span class="hint">{hint}</span>' if hint else ""
    m = " data-money" if money else ""
    return f"""<div class="field">
<label for="{id}"><span>{label}{h}</span><input type="number" id="{id}" value="{value}" min="{mn}" max="{mx}" step="{step}" inputmode="decimal"{m}></label>
<input type="range" id="{id}-r" value="{value}" min="{mn}" max="{mx}" step="{step}" aria-label="{label}">
</div>"""


def plain(id, label, value, hint="", money=True):
    h = f'<span class="hint">{hint}</span>' if hint else ""
    m = " data-money" if money else ""
    return f"""<div class="field"><label for="{id}"><span>{label}{h}</span><input type="number" id="{id}" value="{value}" min="0" step="1000" inputmode="numeric"{m}></label></div>"""


def select(id, label, options, hint=""):
    h = f'<span class="hint">{hint}</span>' if hint else ""
    opts = "".join(f'<option value="{v}"{" selected" if sel else ""}>{t}</option>' for v, t, sel in options)
    return f'<div class="field"><label for="{id}"><span>{label}{h}</span><select id="{id}">{opts}</select></label></div>'


def results(rows, legend=("Invested", "Returns"), extra=""):
    dl = "".join(
        f'<dt{f" id={chr(34)}{i}-l{chr(34)}" if i == "r-time" else ""}>{l}</dt><dd id="{i}"{" class=big" if big else ""}>&ndash;</dd>'
        for l, i, big in rows)
    return f"""<div class="card results" aria-live="polite">
<dl>{dl}<dd class="words" id="r-words"></dd></dl>
<div class="bar" aria-hidden="true"><span id="bar-a"></span></div>
<div class="legend"><span><i class="k1"></i>{legend[0]}</span><span><i class="k2"></i>{legend[1]}</span></div>{extra}
</div>"""


def example(intro, rows, outro):
    body = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
    return f"<p>{intro}</p>\n<div class=\"scroll\"><table><tbody>{body}</tbody></table></div>\n<p>{outro}</p>"



def _inflation_rows():
    """India's yearly CPI inflation (World Bank) and what Rs 1,000 of goods in 2014 cost each year."""
    out, cost = [], 1000.0
    for year, rate in CPI_INDIA:
        cost *= 1 + rate / 100
        out.append(f"<tr><td>{year}</td><td>{rate:.2f}%</td><td>{R}{cost:,.0f}</td></tr>")
    return "".join(out)


CPI_INDIA = [(2015, 4.91), (2016, 4.95), (2017, 3.33), (2018, 3.94), (2019, 3.73), (2020, 6.62),
             (2021, 5.13), (2022, 6.70), (2023, 5.65), (2024, 4.95), (2025, 2.40)]
INFLATION_ROWS = _inflation_rows()

GROWTH_HEAD = ["Year", "Invested", "Returns", "Value"]

CALCS = [
# ============================================================== SIP
dict(
    slug="sip-calculator.html", cat="investment", calc="sip", name="SIP",
    tile="Future value of a monthly mutual fund SIP.",
    title="SIP Calculator: Mutual Fund SIP Returns in Rupees",
    desc="Free SIP calculator for India. Find the future value of a monthly mutual fund SIP, total invested and estimated returns, with a yearly table and worked example.",
    h1="SIP Calculator",
    lead="See what a monthly SIP in a mutual fund could grow to, how much you put in, and how much comes from returns.",
    inputs=field("amt", f"Monthly investment ({R})", 10000, 500, 200000, 500, money=True)
         + field("rate", "Expected return (% a year)", 12, 1, 30, 0.1)
         + field("years", "Time period (years)", 10, 1, 40, 1),
    results=results([("Total invested", "r-inv", False), ("Estimated returns", "r-gain", False), ("Future value", "r-total", True)]),
    chart="How your SIP grows each year", legend=("Invested", "Returns"), head=GROWTH_HEAD,
    formula="""<p class="formula"><strong>FV = P &times; [((1 + i)<sup>n</sup> &minus; 1) &divide; i] &times; (1 + i)</strong></p>
<p>P is your monthly instalment, i is the monthly rate of return (the annual rate divided by 12 and by 100) and n is the number of instalments. The final &times; (1 + i) assumes you invest at the start of each month, so every instalment earns at least one month of return. That is how most Indian mutual fund SIP calculators work, so your figure should match the ones fund houses show.</p>""",
    example=example("Priya invests &#8377;10,000 every month in an equity mutual fund for 10 years and expects 12% a year.", [
        ("Monthly rate (i)", "12% &divide; 12 = 1% = 0.01"),
        ("Number of instalments (n)", "10 &times; 12 = 120"),
        ("Future value", "10,000 &times; [(1.01<sup>120</sup> &minus; 1) &divide; 0.01] &times; 1.01"),
        ("Total invested", "&#8377;12,00,000"),
        ("Estimated returns", "&#8377;11,23,391"),
        ("<strong>Maturity value</strong>", "<strong>&#8377;23,23,391</strong>")],
        "Almost half of Priya's final corpus comes from compounding rather than from her own money. If she kept going for 20 years, the same SIP would grow to about &#8377;99.9 lakh."),
    read="""<p><strong>Total invested</strong> is simply your instalment times the number of months: the money that leaves your bank account. <strong>Estimated returns</strong> is what the market adds on top, and <strong>future value</strong> is the two together, before tax.</p>
<p>Look at the chart: the orange part (returns) stays small for the first few years and then grows faster than the green part. That is compounding at work, and it is why stopping a SIP early costs far more than it seems. If the future value looks short of your goal, try raising the amount by a little or adding a few years; the extra years usually help more.</p>
<p>Treat the result as a middle estimate. Run it again at 2% to 3% lower to see a cautious case.</p>""",
    prose=f"""<h2>How the SIP calculator works</h2>
<p>A Systematic Investment Plan (SIP) lets you invest a fixed amount in a mutual fund at regular intervals, usually every month. Each instalment buys units at that day's net asset value (NAV). Over time you build up units, and their value rises or falls with the market. This calculator estimates what those instalments could be worth at the end of your chosen period if the fund earns a steady annual return.</p>
<h3>Why small SIPs grow large</h3>
<p>The money you invest in the first month compounds for the full period, while the last instalment barely grows. Because of this, the length of time matters more than the size of each instalment. Doubling your period from 10 to 20 years at 12% does not double your corpus; it more than quadruples it. Starting early is the single biggest lever you control.</p>
<h3>Choosing an expected return</h3>
<p>Mutual funds do not pay a fixed rate. Equity funds have historically delivered roughly 10% to 14% a year over long periods in India, with large swings in between. Debt funds usually return less but move less. Use a conservative figure, try a few rates, and treat the result as a range rather than a promise. Real returns also depend on the fund's expense ratio, exit loads and taxes.</p>
<h3>Tax on SIP returns</h3>
<p>Each SIP instalment is treated as a separate purchase with its own holding period. For equity funds, gains on units held over 12 months are long-term capital gains, taxed at 12.5% above {R}1.25 lakh of gains a year; shorter holdings are taxed at 20%. Debt fund gains are generally added to your income and taxed at your slab rate. This calculator shows pre-tax values.</p>
<h3>Limitations</h3>
<p>The result assumes the same return every year and the same instalment every month. Actual returns vary, and a step-up SIP, where you raise the instalment each year, will end with a larger corpus. Use the figure to plan, then review your progress at least once a year.</p>""",
    faqs=[
        ("Is the SIP return guaranteed?", "No. Mutual fund returns depend on the market and change every year. The calculator assumes a steady return so you can plan, but the real value of your investment can be higher or lower, and can fall in some years."),
        ("What return should I use for an equity SIP?", "Many people use 10% to 12% a year for a diversified equity fund held for 10 years or more. Use a lower figure, such as 8%, for a cautious plan, and 6% to 7% for debt funds."),
        ("Why does my fund's app show a different value?", "Your app uses the actual NAV on each SIP date, so returns vary month to month. This calculator uses one fixed rate. Over long periods the two are usually close if you enter your fund's actual annualised return (XIRR)."),
        ("Can I change or stop my SIP later?", "Yes. Most funds let you pause, stop, increase or decrease a SIP at any time without a penalty, though an exit load may apply if you redeem units within a year. ELSS units have a three-year lock-in."),
        ("Which is better, SIP or lumpsum?", "If you earn monthly, a SIP fits your cash flow and spreads your buying across market ups and downs. If you already have a large sum, a lumpsum stays invested longer. Our lumpsum calculator lets you compare the two."),
    ],
    related=["lumpsum-calculator.html", "swp-calculator.html", "retirement-calculator.html", "ppf-calculator.html"],
),
# ============================================================== Lumpsum
dict(
    slug="lumpsum-calculator.html", cat="investment", calc="lumpsum", name="Lumpsum",
    tile="How a one-time investment grows with compounding.",
    title="Lumpsum Calculator: One-Time Investment Returns in Rupees",
    desc="Free lumpsum calculator for India. Estimate how a one-time mutual fund investment grows with compound interest, with a yearly table and worked example.",
    h1="Lumpsum Calculator",
    lead="Estimate how a one-time investment grows over time with compounding.",
    inputs=field("amt", f"Investment amount ({R})", 100000, 1000, 10000000, 1000, money=True)
         + field("rate", "Expected return (% a year)", 12, 1, 30, 0.1)
         + field("years", "Time period (years)", 10, 1, 40, 1),
    results=results([("Amount invested", "r-inv", False), ("Estimated returns", "r-gain", False), ("Future value", "r-total", True)]),
    chart="How your investment grows each year", legend=("Invested", "Returns"), head=GROWTH_HEAD,
    formula="""<p class="formula"><strong>FV = P &times; (1 + r)<sup>t</sup></strong></p>
<p>P is the amount you invest, r is the expected annual return as a decimal (12% becomes 0.12) and t is the number of years. Each year's return is added to the balance, and the next year's return is earned on that larger balance.</p>""",
    example=example("Rahul receives a bonus of &#8377;1,00,000 and puts it all into a mutual fund for 10 years, expecting 12% a year.", [
        ("Growth factor", "(1 + 0.12)<sup>10</sup> = 3.1058"),
        ("Future value", "1,00,000 &times; 3.1058"),
        ("Amount invested", "&#8377;1,00,000"),
        ("Estimated returns", "&#8377;2,10,585"),
        ("<strong>Maturity value</strong>", "<strong>&#8377;3,10,585</strong>")],
        "Rahul's money roughly triples. At the same 12%, leaving it for 20 years would make it about &#8377;9.65 lakh."),
    read="""<p><strong>Future value</strong> is what your money could be worth at the end, before tax. <strong>Estimated returns</strong> is the growth on top of what you put in.</p>
<p>The yearly table shows the value at the end of each year. Notice that the yearly gain keeps getting bigger even though the rate stays the same: in later years you earn returns on your earlier returns. A quick check is the rule of 72: 72 divided by the rate gives roughly the years it takes to double.</p>
<p>Remember that the result is in future rupees. With inflation of 5% to 6%, it will buy less than the same amount does today.</p>""",
    prose=f"""<h2>How the lumpsum calculator works</h2>
<p>A lumpsum investment is a single amount you invest at one time, rather than in instalments. Common examples are putting an annual bonus, the proceeds of a property sale or a maturing fixed deposit into a mutual fund. The whole amount starts working on day one, so it benefits from compounding for the full period.</p>
<h3>Lumpsum or SIP?</h3>
<p>If you already have the money, a lumpsum has more time in the market and, when markets rise steadily, ends with more than spreading the same amount over a SIP. The trade-off is timing risk: investing everything just before a fall hurts more. Many investors split the difference by parking a large sum in a liquid or arbitrage fund and moving it into equity through a systematic transfer plan (STP) over 6 to 12 months.</p>
<h3>Choosing a return rate</h3>
<p>Use a realistic, slightly cautious rate. Long-term equity mutual fund returns in India have often been in the 10% to 14% range, while debt funds and bank deposits are typically 6% to 8%. The calculator assumes the same return each year, which never happens in practice, so try a range of rates to see the best and worst cases.</p>
<h3>Inflation and tax</h3>
<p>Capital gains tax on redemption will reduce what you take home. Equity fund gains held over a year are taxed at 12.5% above {R}1.25 lakh a year; shorter holdings at 20%. Treat the result as a pre-tax estimate.</p>""",
    faqs=[
        ("What is a lumpsum investment?", "It is a single, one-time investment of a large amount, such as a bonus or the money from a maturing FD, instead of smaller monthly instalments."),
        ("How long does it take to double my money?", "Divide 72 by the yearly return. At 12% your money doubles in about 6 years; at 8%, in about 9 years. The calculator gives the exact figure."),
        ("Is it safe to invest a large amount in equity at once?", "Equity can fall sharply in the short term. If you are worried about timing, park the money in a liquid fund and move it into equity in monthly parts through an STP over 6 to 12 months."),
        ("Does the calculator include tax?", "No. It shows pre-tax values. Equity fund gains held over 12 months are taxed at 12.5% above ₹1.25 lakh a year, and gains on shorter holdings at 20%."),
        ("Can I use this for an FD or bond?", "For a bank FD, use our FD calculator, because banks usually compound quarterly. This page compounds once a year, which suits mutual funds and other market investments."),
    ],
    related=["sip-calculator.html", "fd-calculator.html", "swp-calculator.html", "retirement-calculator.html"],
),
# ============================================================== FD
dict(
    slug="fd-calculator.html", cat="investment", calc="fd", name="FD",
    tile="Maturity value and interest on a bank fixed deposit.",
    title="FD Calculator: Fixed Deposit Maturity and Interest in Rupees",
    desc="Free FD calculator for India. Find the maturity value and interest on a bank fixed deposit with quarterly or other compounding, with a yearly table and worked example.",
    h1="FD Calculator",
    lead="Find out what your fixed deposit will be worth on maturity, and how much interest it earns.",
    inputs=field("amt", f"Deposit amount ({R})", 100000, 1000, 10000000, 1000, money=True)
         + field("rate", "Interest rate (% a year)", 7, 1, 12, 0.05)
         + field("years", "Tenure (years)", 5, 0.25, 10, 0.25)
         + select("freq", "Compounding", [("12", "Monthly", False), ("4", "Quarterly", True), ("2", "Half-yearly", False), ("1", "Yearly", False)]),
    results="""<div class="card results" aria-live="polite">
<dl><dt>Amount deposited</dt><dd id="r-inv">&ndash;</dd><dt>Interest earned</dt><dd id="r-gain">&ndash;</dd>
<dt>Effective annual yield</dt><dd id="r-eff">&ndash;</dd><dt>Maturity value</dt><dd id="r-total" class="big">&ndash;</dd><dd class="words" id="r-words"></dd></dl>
<div class="bar" aria-hidden="true"><span id="bar-a"></span></div>
<div class="legend"><span><i class="k1"></i>Deposit</span><span><i class="k2"></i>Interest</span></div>
</div>""",
    chart="How your FD grows each year", legend=("Deposit", "Interest"), head=["Year", "Deposit", "Interest so far", "Value"],
    formula="""<p class="formula"><strong>A = P &times; (1 + r &divide; k)<sup>k &times; t</sup></strong></p>
<p>P is the amount deposited, r is the annual rate as a decimal, k is the number of times interest is compounded a year, and t is the tenure in years. Most Indian banks compound FD interest quarterly, so that is the default. Switch to monthly, half-yearly or yearly to match your bank's terms.</p>""",
    example=example("Sunita puts &#8377;1,00,000 in a 5-year bank FD at 7% a year, compounded quarterly.", [
        ("Rate per quarter", "7% &divide; 4 = 1.75% = 0.0175"),
        ("Number of quarters", "5 &times; 4 = 20"),
        ("Maturity value", "1,00,000 &times; (1.0175)<sup>20</sup>"),
        ("Interest earned", "&#8377;41,478"),
        ("<strong>Maturity value</strong>", "<strong>&#8377;1,41,478</strong>")],
        "Because interest compounds every quarter, Sunita's effective yield is 7.19% a year, a little more than the 7% headline rate."),
    read="""<p><strong>Maturity value</strong> is what the bank pays you at the end of a cumulative FD, before tax. <strong>Interest earned</strong> is the part you will pay income tax on.</p>
<p><strong>Effective annual yield</strong> is the true one-year return after compounding. Use it, not the headline rate, when you compare two deposits that compound differently, or an FD with a debt fund or bond.</p>
<p>If you are in the 20% or 30% tax slab, your take-home return is roughly the rate times 0.8 or 0.7. Compare that with inflation to see whether your money is really growing.</p>""",
    prose=f"""<h2>How the FD calculator works</h2>
<p>A fixed deposit (FD) lets you lend a lump sum to a bank, small finance bank or NBFC for a fixed period at a rate agreed on the day you invest. The rate does not change for the life of the deposit, which makes FDs one of the most predictable places to keep savings in India. This calculator shows the maturity value of a cumulative FD, where interest is added back to the deposit instead of being paid out.</p>
<h3>Cumulative and payout FDs</h3>
<p>In a non-cumulative FD, interest is paid out monthly or quarterly instead of being reinvested, so there is no compounding. Your total interest is then roughly principal &times; rate &times; years. That suits retirees who need regular income, but it ends with less money than a cumulative FD at the same rate.</p>
<h3>Tax on FD interest</h3>
<p>FD interest is fully taxable at your income tax slab rate in the year it accrues, even if you only receive it at maturity. Banks deduct TDS of 10% once your interest from that bank crosses {R}50,000 in a year, or {R}1,00,000 for senior citizens. If your total income is below the taxable limit, you can give the bank Form 121 to stop TDS. It replaced Forms 15G and 15H from 1 April 2026, and one form now covers all ages.</p>
<h3>Things to keep in mind</h3>
<p>Senior citizens usually get an extra 0.25% to 0.50%. Breaking an FD early typically costs a penalty of around 0.5% to 1% on the rate. Deposits in each bank are insured by DICGC up to {R}5 lakh per depositor, including interest, so consider spreading large sums across banks.</p>""",
    faqs=[
        ("How often do banks compound FD interest?", "Most Indian banks compound FD interest every quarter. Some small finance banks and NBFCs compound monthly or yearly, so check your bank's terms and change the compounding option to match."),
        ("Is FD interest taxable?", "Yes. FD interest is added to your income and taxed at your slab rate every year, even in a cumulative FD where you receive it only at maturity."),
        ("When does the bank deduct TDS on an FD?", "Banks deduct 10% TDS when your FD interest from that bank crosses ₹50,000 in a financial year, or ₹1,00,000 for senior citizens. If your income is below the taxable limit, give the bank Form 121, which replaced Forms 15G and 15H from April 2026."),
        ("Is my FD safe if the bank fails?", "DICGC insures deposits up to ₹5 lakh per depositor in each bank, including interest. Amounts above that are not insured, so spread large sums across banks."),
        ("What happens if I break my FD early?", "You usually get the rate for the period the money actually stayed, minus a penalty of around 0.5% to 1%. Tax-saving five-year FDs cannot be broken early."),
    ],
    related=["ppf-calculator.html", "lumpsum-calculator.html", "sip-calculator.html", "income-tax-calculator.html"],
),
# ============================================================== PPF
dict(
    slug="ppf-calculator.html", cat="investment", calc="ppf", name="PPF",
    tile="Maturity value of a Public Provident Fund account.",
    title="PPF Calculator: Public Provident Fund Maturity and Interest",
    desc="Free PPF calculator at the current 7.1% rate. Find your PPF maturity value, total interest and a year-by-year balance for 15 years or more, with a worked example.",
    h1="PPF Calculator",
    lead="See what your Public Provident Fund account will be worth at maturity, and how much tax-free interest it earns.",
    inputs=field("amt", f"Yearly deposit ({R})", 150000, 500, 150000, 500, "Between &#8377;500 and &#8377;1,50,000 a year", money=True)
         + field("rate", "Interest rate (% a year)", 7.1, 5, 10, 0.1, "7.1% for October to December 2026")
         + field("years", "Time period (years)", 15, 15, 50, 5, "15 years, then extend in blocks of 5"),
    results=results([("Total deposited", "r-inv", False), ("Total interest", "r-gain", False), ("Maturity value", "r-total", True)], legend=("Deposits", "Interest")),
    chart="Your PPF balance each year", legend=("Deposits", "Interest"), head=["Year", "Deposit", "Interest earned", "Balance"],
    formula="""<p class="formula"><strong>F = P &times; [((1 + r)<sup>n</sup> &minus; 1) &divide; r] &times; (1 + r)</strong></p>
<p>P is the yearly deposit, r is the yearly interest rate as a decimal and n is the number of years. The calculator assumes you deposit once a year, before 5 April, so the full amount earns interest for the whole year. Interest is credited once a year, at the end of March, and then earns interest itself.</p>""",
    example=example("Neha deposits the maximum &#8377;1,50,000 at the start of every year for 15 years, at 7.1%.", [
        ("Balance after year 1", "1,50,000 &times; 1.071 = &#8377;1,60,650"),
        ("Balance after year 2", "(1,60,650 + 1,50,000) &times; 1.071 = &#8377;3,32,706"),
        ("Total deposited", "1,50,000 &times; 15 = &#8377;22,50,000"),
        ("Total interest", "&#8377;18,18,209"),
        ("<strong>Maturity value</strong>", "<strong>&#8377;40,68,209</strong>")],
        "All of it is tax-free. If Neha extends the account for two more 5-year blocks and keeps depositing, it grows to about &#8377;1.03 crore after 25 years."),
    read="""<p><strong>Maturity value</strong> is your balance when the account matures, and in PPF it is completely tax-free. <strong>Total interest</strong> is what the government adds over the years.</p>
<p>The table shows that interest grows each year as the balance builds up. In the last few years, interest alone is more than your yearly deposit. That is why extending a PPF account beyond 15 years, if you don't need the money, can be worth it.</p>
<p>The rate is reviewed every quarter, so treat the result as an estimate. If the rate changes, change the rate box to see the new figure.</p>""",
    prose=f"""<h2>How the PPF calculator works</h2>
<p>The Public Provident Fund (PPF) is a government-backed savings scheme you can open at a post office or bank. It runs for 15 financial years, accepts {R}500 to {R}1,50,000 a year, and pays a rate set by the Ministry of Finance every quarter. It is one of the few investments that is tax-free at all three stages: what you put in, the interest, and the maturity amount.</p>
<h3>When to deposit</h3>
<p>PPF interest is worked out each month on the lowest balance between the 5th and the end of the month. A deposit made by 5 April earns interest for the whole year; a deposit made on 6 April misses April's interest. If you can, deposit the full year's amount by 5 April, or monthly by the 5th.</p>
<h3>Tax benefits</h3>
<p>Under the old tax regime, deposits up to {R}1.5 lakh a year count towards the Section 80C limit. Under the new regime there is no deduction, but the interest and the maturity amount stay tax-free. Our <a href="income-tax-calculator.html">income tax calculator</a> compares the two regimes.</p>
<h3>Getting money out early</h3>
<p>PPF is meant to be locked in. You can take a loan against the balance from the third to the sixth year, and make one partial withdrawal a year from the seventh year. Closing the account before 15 years is allowed only after five years and only for reasons such as serious illness or higher education, with a 1% interest cut.</p>
<h3>Extending after 15 years</h3>
<p>When the account matures you can withdraw everything, or extend it in blocks of five years, with or without new deposits. An extended account keeps earning tax-free interest, which makes PPF a useful part of a retirement plan.</p>""",
    faqs=[
        ("What is the current PPF interest rate?", "The PPF rate is 7.1% a year for October to December 2026. The government reviews it every quarter; it has stayed at 7.1% since April 2020."),
        ("How much can I deposit in PPF?", "At least ₹500 and at most ₹1,50,000 in a financial year, in one go or in parts. Deposits above ₹1.5 lakh earn no interest."),
        ("Is PPF maturity amount taxable?", "No. PPF is exempt at all three stages: deposits qualify for 80C under the old regime, and the interest and maturity amount are tax-free under both regimes."),
        ("Can I withdraw from PPF before 15 years?", "You can make one partial withdrawal a year from the seventh financial year, up to a set share of your balance. Full early closure is allowed only after five years for specific reasons, with a 1% interest penalty."),
        ("What happens after 15 years?", "You can close the account and take the money, or extend it in blocks of five years, either with or without fresh deposits. Interest continues at the current rate."),
    ],
    related=["fd-calculator.html", "sip-calculator.html", "retirement-calculator.html", "income-tax-calculator.html"],
),
# ============================================================== SWP
dict(
    slug="swp-calculator.html", cat="investment", calc="swp", name="SWP",
    tile="How long a corpus lasts with monthly withdrawals.",
    title="SWP Calculator: Systematic Withdrawal Plan for Monthly Income",
    desc="Free SWP calculator for India. See how long your mutual fund corpus lasts with a fixed monthly withdrawal, what you take out in total and what is left.",
    h1="SWP Calculator",
    lead="Plan a regular monthly income from a mutual fund and see how long your money lasts.",
    inputs=field("amt", f"Total investment ({R})", 5000000, 100000, 50000000, 100000, money=True)
         + field("wd", f"Monthly withdrawal ({R})", 30000, 1000, 500000, 1000, money=True)
         + field("rate", "Expected return (% a year)", 8, 1, 20, 0.1)
         + field("years", "Time period (years)", 20, 1, 40, 1),
    results=results([("Total investment", "r-inv", False), ("Total withdrawn", "r-wd", False), ("Value left at the end", "r-total", True)],
                    legend=("Withdrawn", "Left"), extra='\n<p class="verdict" id="r-status"></p>'),
    chart="Withdrawn so far and balance left", legend=("Withdrawn so far", "Balance left"), head=["Year", "Withdrawn", "Returns earned", "Balance left"],
    formula="""<p class="formula"><strong>Balance after n months = C &times; (1 + i)<sup>n</sup> &minus; W &times; [((1 + i)<sup>n</sup> &minus; 1) &divide; i]</strong></p>
<p>C is the amount you start with, W is the monthly withdrawal, i is the monthly return (annual rate divided by 12 and by 100) and n is the number of months. Each month the balance earns a return and then the withdrawal is paid out. If the balance hits zero, the calculator tells you when.</p>""",
    example=example("Ramesh retires with &#8377;50,00,000 in a balanced fund and withdraws &#8377;30,000 a month for 20 years, expecting 8% a year.", [
        ("Monthly return (i)", "8% &divide; 12 = 0.667%"),
        ("Withdrawals", "30,000 &times; 240 months = &#8377;72,00,000"),
        ("<strong>Balance left after 20 years</strong>", "<strong>&#8377;69,63,401</strong>")],
        "He takes out &#8377;72 lakh and still has about &#8377;69.6 lakh left, because his withdrawals of 7.2% a year are below the 8% his money earns. At &#8377;50,000 a month the same corpus runs out in under 14 years."),
    read="""<p><strong>Total withdrawn</strong> is the income you receive. <strong>Value left at the end</strong> is what stays invested after the last withdrawal. If the line below the results says your money runs out, the withdrawal is too high for that return and period.</p>
<p>A simple rule: if your yearly withdrawal is less than your expected return, the corpus can last indefinitely; above it, the corpus shrinks every year. Remember that your expenses rise with inflation, so a flat withdrawal that feels comfortable today will buy less in 10 years.</p>
<p>Markets don't pay a steady return. A fall in the early years of withdrawals hurts more than one later, so many retirees keep two or three years of withdrawals in a liquid or debt fund.</p>""",
    prose=f"""<h2>How the SWP calculator works</h2>
<p>A Systematic Withdrawal Plan (SWP) is the reverse of a SIP. You invest a lump sum in a mutual fund and instruct the fund house to redeem a fixed amount every month and pay it into your bank account. The rest stays invested and keeps earning returns. Retirees often use an SWP for monthly income instead of a pension.</p>
<h3>SWP or FD interest?</h3>
<p>With a payout FD, all the interest is taxed at your slab rate. With an SWP, each withdrawal is partly your own money coming back and partly gain, and only the gain is taxed. For equity funds held over a year, long-term gains above {R}1.25 lakh a year are taxed at 12.5%. This can make an SWP more tax-efficient, though the return isn't guaranteed.</p>
<h3>Choosing a fund</h3>
<p>Pure equity funds can fall 30% or more in a bad year, which is risky when you are withdrawing. Many retirees use hybrid or balanced advantage funds, or keep a few years of withdrawals in a debt fund and the rest in equity. Pick a return rate that fits the fund you plan to use, not the best year on record.</p>
<h3>Limitations</h3>
<p>The calculator assumes the same return every month and a fixed withdrawal. It ignores exit loads, which usually apply only in the first year, and tax. It is a planning tool, not a forecast.</p>""",
    faqs=[
        ("What is a safe withdrawal rate for an SWP?", "There is no single safe figure. Many planners suggest starting with 4% to 5% of your corpus a year, and raising it gradually with inflation, so the corpus can last 25 to 30 years."),
        ("Is SWP better than a monthly FD payout?", "It can be more tax-efficient, because only the gain part of each withdrawal is taxed. But an FD's return is fixed while an SWP depends on the market, so it carries more risk."),
        ("How is SWP taxed?", "Each withdrawal is treated as a sale of units. Only the gain is taxed: for equity funds, 12.5% on long-term gains above ₹1.25 lakh a year and 20% on short-term gains; for most debt funds, at your slab rate."),
        ("Can I change or stop an SWP?", "Yes. You can change the amount, date or frequency, or stop it, by giving the fund house a few days' notice."),
        ("What happens if the market falls?", "The fund sells more units to pay the same amount, so your corpus falls faster. Keeping one to three years of withdrawals in a low-risk fund helps you avoid selling equity at a low."),
    ],
    related=["retirement-calculator.html", "lumpsum-calculator.html", "sip-calculator.html", "fd-calculator.html"],
),
# ============================================================== Retirement
dict(
    slug="retirement-calculator.html", cat="investment", calc="retire", name="Retirement",
    tile="Corpus you need to retire, and the SIP to get there.",
    title="Retirement Calculator India: Corpus Needed and Monthly SIP",
    desc="Free retirement calculator for India. Find the corpus you need to retire, adjusted for inflation, and the monthly SIP that gets you there, with a year-by-year plan.",
    h1="Retirement Corpus Calculator",
    lead="Find out how much money you need on the day you retire, and how much to invest every month to get there.",
    inputs=field("age", "Your age today", 30, 18, 65, 1)
         + field("retage", "Retirement age", 60, 40, 75, 1)
         + field("life", "Plan until age", 85, 60, 100, 1, "Life expectancy, with a margin")
         + field("exp", f"Monthly expenses today ({R})", 50000, 5000, 500000, 1000, money=True)
         + field("inf", "Inflation (% a year)", 6, 2, 12, 0.5)
         + field("pre", "Return before retirement (% a year)", 12, 4, 18, 0.5)
         + field("post", "Return after retirement (% a year)", 7, 3, 12, 0.5)
         + field("sav", f"Savings already invested ({R})", 500000, 0, 50000000, 10000, "EPF, PPF, NPS and funds you will keep for retirement", money=True),
    results=results([("Monthly expenses at retirement", "r-exp", False), ("Corpus needed", "r-corpus", True),
                     ("Your savings will grow to", "r-sav", False), ("Monthly SIP needed", "r-sip", True)],
                    legend=("From existing savings", "From new SIP"), extra='\n<p class="verdict" id="r-status"></p>'),
    chart="Your retirement corpus by age", legend=("Saving years", "Retired years"), head=["Age", "Phase", "Yearly spend", "Corpus"],
    formula="""<p class="formula"><strong>Corpus = E &times; [1 &minus; ((1 + g) &divide; (1 + r))<sup>n</sup>] &divide; (r &minus; g) &times; (1 + r)</strong></p>
<p>E is your yearly expense in the first year of retirement (today's expenses grown by inflation until then), g is inflation, r is the return on your corpus after retirement and n is the number of years in retirement. This is the amount that, invested at r, pays an expense that rises with inflation every year and runs out exactly at the age you plan until. The monthly SIP is then the amount that grows to whatever your existing savings won't cover.</p>""",
    example=example("Arjun is 30, spends &#8377;50,000 a month and wants to retire at 60 and plan until 85. He assumes 6% inflation, 12% returns while working, 7% after retiring, and already has &#8377;5 lakh invested.", [
        ("Monthly expenses at 60", "50,000 &times; 1.06<sup>30</sup> = &#8377;2,87,175"),
        ("Corpus needed at 60", "&#8377;7,71,48,478 (about &#8377;7.7 crore)"),
        ("&#8377;5 lakh grows to", "5,00,000 &times; 1.12<sup>30</sup> = &#8377;1,49,79,961"),
        ("Gap to fill", "&#8377;6,21,68,517"),
        ("<strong>Monthly SIP needed</strong>", "<strong>&#8377;17,612</strong>")],
        "The corpus looks huge because &#8377;50,000 today will cost almost &#8377;2.9 lakh a month in 30 years. Starting at 40 instead of 30 would need roughly three times the monthly SIP."),
    read="""<p><strong>Monthly expenses at retirement</strong> is your current lifestyle priced in future rupees. <strong>Corpus needed</strong> is the amount you should have on your retirement day. <strong>Monthly SIP needed</strong> is what to invest from now on, on top of your existing savings.</p>
<p>In the chart, the green bars are your saving years and the orange bars your retired years, when the corpus is drawn down to zero by the age you plan until. If the SIP looks too high, try retiring a few years later, planning for lower expenses, or raising the SIP by 10% each year.</p>
<p>Small changes in inflation and returns change the result a lot over 30 years. Run a cautious case too, for example 7% inflation and 10% returns.</p>""",
    prose=f"""<h2>How the retirement calculator works</h2>
<p>The calculator works in three steps. First, it grows your current monthly expenses by inflation until your retirement age. Second, it works out the corpus that can pay those expenses, rising with inflation each year, from retirement until the age you plan until, while the corpus itself earns the post-retirement return. Third, it subtracts what your existing savings will grow to and works out the monthly SIP that fills the gap.</p>
<h3>Choosing your assumptions</h3>
<p>Retail inflation in India has averaged around 5% to 6% over the long run, and many people's own costs, such as healthcare and education, rise faster. A pre-retirement return of 10% to 12% suits a mainly equity portfolio held for decades. After retiring, most people shift to safer, lower-return investments, so 6% to 8% is a common assumption.</p>
<h3>Where the money can come from</h3>
<p>EPF, PPF and NPS build retirement savings with tax benefits, and equity mutual fund SIPs add long-term growth. Include in "savings already invested" only the money you will genuinely keep for retirement. Leave out your emergency fund and money set aside for a house or children's education.</p>
<h3>What this leaves out</h3>
<p>Large one-time costs such as medical emergencies, a pension or rental income you may have, and taxes are not modelled. Add a margin for health costs, and review your plan every few years as your income and expenses change.</p>""",
    faqs=[
        ("How much money do I need to retire in India?", "It depends on your expenses, age and assumptions. As a rough guide, many planners aim for 25 to 35 times your yearly expenses at the time you retire. This calculator gives a figure based on your own numbers."),
        ("What inflation rate should I use?", "6% is a common long-term assumption for India. If you expect high medical or lifestyle costs, use 7%. A higher figure gives a safer plan."),
        ("Why is the corpus so large?", "Inflation. At 6%, prices roughly double every 12 years, so ₹50,000 a month today becomes almost ₹2.9 lakh a month in 30 years. The corpus must pay that, rising every year, for your whole retirement."),
        ("Should I count EPF and PPF in my savings?", "Yes, if you will keep them for retirement. Enter their current balance as savings already invested. The calculator grows them at your pre-retirement return, so lower that rate if most of your savings are in EPF or PPF."),
        ("What if I can't afford the SIP it shows?", "Start with what you can and raise it by 10% every year as your income grows. Retiring a few years later or planning for lower expenses also cuts the SIP sharply."),
    ],
    related=["sip-calculator.html", "swp-calculator.html", "ppf-calculator.html", "lumpsum-calculator.html"],
),
# ============================================================== Home loan EMI
dict(
    slug="home-loan-emi-calculator.html", cat="loans", calc="emi", name="Home loan EMI",
    tile="Monthly EMI, total interest and a yearly schedule.",
    title="Home Loan EMI Calculator: Monthly EMI, Interest and Schedule",
    desc="Free home loan EMI calculator for India. Find your monthly EMI, total interest and a year-by-year repayment schedule, with a chart and worked example in rupees.",
    h1="Home Loan EMI Calculator",
    lead="Work out your monthly EMI, the total interest you will pay, and how the balance falls each year.",
    inputs=field("amt", f"Loan amount ({R})", 5000000, 100000, 50000000, 100000, money=True)
         + field("rate", "Interest rate (% a year)", 8.5, 5, 15, 0.05)
         + field("years", "Loan tenure (years)", 20, 1, 30, 1),
    results=results([("Monthly EMI", "r-emi", True), ("Total interest", "r-int", False), ("Total amount paid", "r-total", False)], legend=("Principal", "Interest")),
    chart="Principal and interest paid each year", legend=("Principal", "Interest"), head=["Year", "Principal paid", "Interest paid", "Balance left"],
    formula="""<p class="formula"><strong>EMI = P &times; r &times; (1 + r)<sup>n</sup> &divide; [(1 + r)<sup>n</sup> &minus; 1]</strong></p>
<p>P is the loan amount, r is the monthly interest rate (the annual rate divided by 12 and by 100) and n is the number of monthly instalments. The yearly table is built by charging each month's interest on the balance still outstanding and treating the rest of the EMI as principal repaid. This is the monthly reducing balance method Indian banks use.</p>""",
    example=example("Anil and Meera take a home loan of &#8377;50,00,000 at 8.5% a year for 20 years.", [
        ("Monthly rate (r)", "8.5% &divide; 12 = 0.7083% = 0.007083"),
        ("Number of EMIs (n)", "20 &times; 12 = 240"),
        ("EMI", "50,00,000 &times; r &times; (1 + r)<sup>240</sup> &divide; [(1 + r)<sup>240</sup> &minus; 1]"),
        ("<strong>Monthly EMI</strong>", "<strong>&#8377;43,391</strong>"),
        ("Total paid over 20 years", "&#8377;1,04,13,879"),
        ("Total interest", "&#8377;54,13,879")],
        "They repay more than twice what they borrowed. In the first year, about &#8377;4.2 lakh of their &#8377;5.2 lakh in EMIs goes to interest."),
    read="""<p><strong>Monthly EMI</strong> is the fixed amount your bank will debit each month. <strong>Total interest</strong> is the cost of borrowing over the full tenure, and <strong>total amount paid</strong> is the loan plus that interest.</p>
<p>The chart shows how each year's EMIs split between principal (green) and interest (orange). In the early years most of your EMI is interest, so the balance falls slowly. That is why a prepayment in the first few years saves the most; try our <a href="loan-prepayment-calculator.html">loan prepayment calculator</a> to see how much.</p>
<p>Check the EMI against your take-home pay. Many lenders like all your EMIs together to stay under about 40% to 50% of it.</p>""",
    prose=f"""<h2>How the home loan EMI calculator works</h2>
<p>An EMI, or equated monthly instalment, is the fixed amount you pay your lender every month until the loan is repaid. Each EMI has two parts: interest on the balance still outstanding, and a repayment of principal. The EMI stays the same, but the mix changes over time. Early on, most of it is interest. Towards the end, most of it reduces the principal.</p>
<h3>What changes your EMI</h3>
<p>Three things drive the EMI: the amount, the rate and the tenure. A longer tenure lowers the EMI but sharply raises total interest. On {R}50 lakh at 8.5%, a 30-year loan cuts the EMI to about {R}38,446 but pushes total interest above {R}88 lakh. A shorter tenure does the opposite. Even a 0.25% lower rate saves a meaningful sum over 20 years, so it is worth negotiating or switching lenders when rates fall.</p>
<h3>Floating rates and prepayment</h3>
<p>Most Indian home loans are floating rate and linked to an external benchmark such as the RBI repo rate. The RBI raised the repo rate from 5.25% to 6% between October and December 2026, so many EMIs are being reset now; our <a href="repo-rate-hike-home-loan-emi.html">guide to the rate rise</a> shows the cost of each choice. When the rate changes, your lender usually adjusts the tenure and keeps the EMI the same, though you can ask to change the EMI instead. Banks cannot charge a prepayment penalty on floating-rate home loans taken by individuals, so part-prepaying in the early years is one of the most effective ways to cut total interest.</p>
<h3>Tax benefits</h3>
<p>Under the old tax regime, you can claim up to {R}2 lakh a year on interest for a self-occupied home under Section 24(b), and principal repayment counts toward the {R}1.5 lakh Section 80C limit. The new regime does not allow these deductions for a self-occupied home. Our <a href="income-tax-calculator.html">income tax calculator</a> shows which regime works better for you.</p>
<h3>Before you borrow</h3>
<p>Lenders also charge processing fees, and you will pay stamp duty and registration on the property. Keep an emergency fund aside before committing.</p>""",
    faqs=[
        ("How is home loan EMI calculated?", "Banks use the formula EMI = P × r × (1 + r)^n ÷ [(1 + r)^n − 1], where P is the loan, r the monthly rate and n the number of months. The interest is charged each month on the balance still outstanding."),
        ("Should I choose a longer tenure for a lower EMI?", "A longer tenure lowers the EMI but raises total interest a lot. A common approach is to take a tenure whose EMI you can afford comfortably, then prepay whenever you have spare money."),
        ("Does my EMI change when the repo rate changes?", "For a floating-rate loan, the rate changes after your bank's reset date. Banks usually keep the EMI the same and change the tenure, but you can ask them to change the EMI instead."),
        ("Is there a penalty for prepaying a home loan?", "No, not on a floating-rate home loan taken by an individual. Fixed-rate loans may carry a prepayment charge; check your loan agreement."),
        ("How much home loan can I get on my salary?", "Lenders usually keep all your EMIs under about 40% to 50% of your monthly take-home pay. Enter the EMI you can afford and adjust the loan amount until the EMI matches."),
    ],
    related=["loan-prepayment-calculator.html", "car-personal-loan-emi-calculator.html", "income-tax-calculator.html", "sip-calculator.html"],
),
# ============================================================== Car / personal loan EMI
dict(
    slug="car-personal-loan-emi-calculator.html", cat="loans", calc="emi", name="Car and personal loan EMI",
    tile="EMI and total interest for car and personal loans.",
    title="Car Loan and Personal Loan EMI Calculator (Monthly EMI)",
    desc="Free car loan and personal loan EMI calculator for India. Find your monthly EMI, total interest and a yearly repayment schedule for loans of 1 to 7 years.",
    h1="Car Loan and Personal Loan EMI Calculator",
    lead="Find the monthly EMI and total interest on a car loan or personal loan, with tenure in months.",
    inputs=field("amt", f"Loan amount ({R})", 800000, 50000, 5000000, 10000, money=True)
         + field("rate", "Interest rate (% a year)", 9, 6, 30, 0.05, "Car loans often 8.5% to 11%, personal loans 10.5% to 24%")
         + field("months", "Tenure (months)", 60, 6, 84, 6),
    results=results([("Monthly EMI", "r-emi", True), ("Total interest", "r-int", False), ("Total amount paid", "r-total", False)], legend=("Principal", "Interest")),
    chart="Principal and interest paid each year", legend=("Principal", "Interest"), head=["Year", "Principal paid", "Interest paid", "Balance left"],
    formula="""<p class="formula"><strong>EMI = P &times; r &times; (1 + r)<sup>n</sup> &divide; [(1 + r)<sup>n</sup> &minus; 1]</strong></p>
<p>P is the loan amount, r is the monthly rate (annual rate &divide; 12 &divide; 100) and n is the tenure in months. Banks in India charge car and personal loan interest on the reducing balance, so this is the same formula as a home loan, only over a shorter period.</p>""",
    example=example("Kavya buys a car with a loan of &#8377;8,00,000 at 9% a year for 5 years (60 months).", [
        ("Monthly rate (r)", "9% &divide; 12 = 0.75% = 0.0075"),
        ("Number of EMIs (n)", "60"),
        ("<strong>Monthly EMI</strong>", "<strong>&#8377;16,607</strong>"),
        ("Total paid", "&#8377;9,96,401"),
        ("Total interest", "&#8377;1,96,401")],
        "In the first year Kavya pays &#8377;66,616 of interest and &#8377;1,32,664 of principal. A personal loan of &#8377;5,00,000 at 12% for 3 years happens to have the same EMI of &#8377;16,607, with &#8377;97,858 of interest."),
    read="""<p><strong>Monthly EMI</strong> is what you pay each month. <strong>Total interest</strong> is the real cost of the loan. Add the processing fee your lender charges to it to see the full cost.</p>
<p>Use the tenure slider to compare options. A longer tenure lowers the EMI but raises the interest; on short loans the difference is smaller than on a home loan, so choose the shortest tenure whose EMI you can comfortably pay.</p>
<p>Beware of "flat rate" offers, sometimes used by dealers. A flat rate of 6% charges interest on the full loan for the whole period and works out to roughly 11% on a reducing balance. Always ask for the reducing-balance rate.</p>""",
    prose="""<h2>How car and personal loans work</h2>
<p>A car loan is secured by the car itself, so it usually carries a lower rate than a personal loan, which is unsecured. Both are repaid in fixed monthly EMIs over one to seven years. Your rate depends on your credit score, income, employer and the lender.</p>
<h3>Flat rate versus reducing balance</h3>
<p>Banks quote reducing-balance rates, where interest is charged only on the amount you still owe. Some dealers and lenders quote a flat rate, where interest is charged on the original amount for the full tenure. A flat rate looks much lower than it really is. This calculator uses the reducing-balance method, which is how the effective cost should be compared.</p>
<h3>Prepaying and closing early</h3>
<p>Car and personal loans are often fixed-rate, and lenders may charge a foreclosure or part-payment fee, commonly 2% to 5% of the amount prepaid, sometimes only after a minimum number of EMIs. Check your loan agreement before you prepay. Our <a href="loan-prepayment-calculator.html">loan prepayment calculator</a> shows how much interest an early payment saves, so you can compare it with the fee.</p>
<h3>Before you borrow</h3>
<p>A personal loan is one of the more expensive ways to borrow. If you have savings, an FD or gold, a loan against them is often cheaper. For a car, a larger down payment cuts both the EMI and the interest.</p>""",
    faqs=[
        ("Is the EMI the same for car and personal loans?", "Yes, both use the same reducing-balance formula. The EMI differs only because personal loans usually carry a higher rate."),
        ("What is a good interest rate for a car loan?", "For a new car, banks commonly charge around 8.5% to 11% a year, depending on your credit score and the lender. Used-car loans cost more."),
        ("Why is my personal loan rate higher?", "A personal loan is unsecured, so the lender takes more risk. Rates commonly range from about 10.5% to 24% a year depending on your credit score, income and employer."),
        ("Can I prepay a car or personal loan?", "Usually yes, but many lenders charge a foreclosure fee of around 2% to 5% on fixed-rate loans. Check your loan agreement before you prepay."),
        ("Does a longer tenure save money?", "No. A longer tenure lowers the monthly EMI but increases the total interest you pay. Pick the shortest tenure you can comfortably afford."),
    ],
    related=["home-loan-emi-calculator.html", "loan-prepayment-calculator.html", "fd-calculator.html", "sip-calculator.html"],
),
# ============================================================== Loan prepayment
dict(
    slug="loan-prepayment-calculator.html", cat="loans", calc="prepay", name="Loan prepayment",
    tile="Interest and time you save by prepaying a loan.",
    title="Loan Prepayment Calculator: Interest Saved and Tenure Reduced",
    desc="Free loan prepayment calculator for India. See how much interest you save with a lump-sum or extra monthly payment on a home loan, and how much earlier it ends.",
    h1="Loan Prepayment Calculator",
    lead="See how much interest you save, and how much sooner your loan ends, by paying extra.",
    inputs=field("amt", f"Loan amount ({R})", 5000000, 100000, 50000000, 100000, money=True)
         + field("rate", "Interest rate (% a year)", 8.5, 5, 20, 0.05)
         + field("years", "Loan tenure (years)", 20, 1, 30, 1)
         + field("lump", f"One-time prepayment ({R})", 500000, 0, 10000000, 10000, money=True)
         + field("lumpyr", "Paid at the end of year", 1, 1, 29, 1)
         + field("extra", f"Extra every month ({R})", 0, 0, 100000, 500, "Paid on top of the EMI", money=True)
         + select("mode", "After prepaying, reduce", [("tenure", "Tenure (keep EMI)", True), ("emi", "EMI (keep end date)", False)]),
    results=results([("Original EMI", "r-emi", False), ("Interest without prepaying", "r-int-old", False),
                     ("Interest with prepaying", "r-int-new", False), ("Interest saved", "r-saved", True), ("Loan ends earlier by", "r-time", False)],
                    legend=("Interest you still pay", "Interest saved")),
    chart="Loan balance with and without prepayment", legend=("With prepayment", "Without prepayment"), head=["Year", "Balance without", "Balance with", "Prepaid that year"],
    formula="""<p>The calculator runs your loan month by month. Each month, interest is charged on the balance (balance &times; annual rate &divide; 12), the EMI pays that interest and reduces the principal, and any prepayment comes straight off the principal.</p>
<p class="formula"><strong>New EMI = B &times; r &times; (1 + r)<sup>m</sup> &divide; [(1 + r)<sup>m</sup> &minus; 1]</strong></p>
<p>If you choose to reduce the EMI, it is recalculated with this formula, where B is the balance after the prepayment and m is the number of months left. If you choose to reduce the tenure, the EMI stays the same and the loan simply ends sooner.</p>""",
    example=example("Anil and Meera have a &#8377;50,00,000 home loan at 8.5% for 20 years (EMI &#8377;43,391). After one year they prepay &#8377;5,00,000.", [
        ("Balance after 12 EMIs", "&#8377;49,00,489"),
        ("Balance after prepayment", "&#8377;44,00,489"),
        ("Interest without prepaying", "&#8377;54,13,879"),
        ("<strong>Keep EMI, cut tenure</strong>", "Loan ends 4 years early; interest saved <strong>&#8377;16,03,691</strong>"),
        ("Keep tenure, cut EMI", "EMI falls to &#8377;38,964; interest saved &#8377;5,09,408")],
        "One payment of &#8377;5 lakh saves &#8377;16 lakh of interest if they keep paying the same EMI. Paying just &#8377;5,000 extra every month instead would save about &#8377;13.9 lakh and end the loan 4 years and 5 months early."),
    read="""<p><strong>Interest saved</strong> is the difference between the interest you would pay on the original schedule and the interest you pay with your prepayments. <strong>Loan ends earlier by</strong> shows how much sooner you become debt-free, or, if you chose to reduce the EMI, your new EMI.</p>
<p>The chart compares the two balances: the solid line is with prepayment, the dashed line without. The gap between them is the principal you have cleared early.</p>
<p>Reducing the tenure almost always saves far more interest than reducing the EMI. Choose a lower EMI only if you need the monthly cash flow.</p>""",
    prose="""<h2>How loan prepayment saves money</h2>
<p>Every rupee you prepay goes straight to reducing the principal. Since interest is charged each month on the principal still outstanding, a lower balance means less interest every month for the rest of the loan. The earlier you prepay, the more months benefit, which is why prepayments in the first third of a loan save the most.</p>
<h3>Reduce tenure or reduce EMI?</h3>
<p>Most banks let you choose. Keeping the EMI the same and shortening the tenure saves the most interest, because you keep paying down principal at the same pace. Lowering the EMI eases your monthly budget but saves less. If you are unsure, keep the EMI and enjoy being debt-free sooner.</p>
<h3>Prepay or invest?</h3>
<p>Prepaying a loan gives a guaranteed return equal to the loan's interest rate. If your home loan costs 8.5%, prepaying is like a risk-free 8.5% return, better than most FDs after tax. Equity investments may earn more over the long run but are not guaranteed. Many people split spare money between the two. Keep an emergency fund before you prepay.</p>
<h3>Charges and tax</h3>
<p>Banks cannot charge prepayment penalties on floating-rate home loans taken by individuals. Fixed-rate loans, car loans and personal loans may carry a fee, so check your agreement. Under the old tax regime, home loan interest up to &#8377;2 lakh a year is deductible, so prepaying reduces that deduction slightly; the interest saved usually far outweighs it.</p>""",
    faqs=[
        ("Is it better to reduce EMI or tenure after a prepayment?", "Reducing the tenure saves much more interest, because you keep paying the same EMI and clear the loan sooner. Reduce the EMI only if you need the extra monthly cash."),
        ("When is the best time to prepay a home loan?", "As early as possible. In the first years most of your EMI goes to interest, so a prepayment then cuts the most future interest."),
        ("Do banks charge for prepaying a home loan?", "Not on floating-rate home loans taken by individuals. Fixed-rate loans, and many car and personal loans, may have a prepayment or foreclosure fee."),
        ("Should I prepay my loan or invest the money?", "Prepaying gives a guaranteed return equal to your loan rate. Investing in equity may earn more but carries risk. Many people do both, and keep an emergency fund first."),
        ("How small can a prepayment be?", "Banks often set a minimum, such as one or a few EMIs. Even regular small extra payments add up: ₹5,000 a month extra on a ₹50 lakh, 20-year loan at 8.5% saves about ₹13.9 lakh."),
    ],
    related=["home-loan-emi-calculator.html", "car-personal-loan-emi-calculator.html", "sip-calculator.html", "income-tax-calculator.html"],
),
]

# ============================================================== Income tax
_tax_rows = [("Taxable income", "taxable"), ("Tax on slabs", "base"), ("Rebate (Sec 87A)", "rebate"),
             ("Surcharge", "sc"), ("Health &amp; education cess (4%)", "cess")]
_tax_tbody = "".join(f'<tr><td>{l}</td><td id="o-{i}">&ndash;</td><td id="n-{i}">&ndash;</td></tr>' for l, i in _tax_rows)

CALCS.append(dict(
    slug="income-tax-calculator.html", cat="tax", calc="tax", name="Income tax",
    tile="Old vs new regime for FY 2025-26 and FY 2026-27.",
    reviewed="Rates checked on 14 December 2026 for FY 2025-26 and FY 2026-27. We recheck after every Union Budget, each February.",
    title="Income Tax Calculator FY 2026-27: Old vs New Regime",
    desc="Compare tax under the old and new regime for FY 2025-26 and FY 2026-27. Includes the Rs 12 lakh rebate, Rs 75,000 standard deduction and a worked example.",
    h1="Income Tax Calculator: Old vs New Regime",
    lead="Compare your tax under both regimes for FY 2025-26 and FY 2026-27 (AY 2026-27 and AY 2027-28), and see which one saves you more.",
    inputs=plain("salary", f"Gross salary ({R} a year)", 1500000, "Before any deductions")
         + plain("other", f"Other income ({R})", 0, "Interest, rent and similar income taxed at slab rates")
         + select("age", "Your age", [("0", "Below 60", True), ("1", "60 to 79", False), ("2", "80 or above", False)])
         + '<p class="note"><strong>Old regime deductions</strong> (ignored under the new regime)</p>'
         + plain("d80c", f"Section 80C ({R})", 150000, "PPF, ELSS, EPF, life insurance, principal. Max &#8377;1,50,000")
         + plain("d80d", f"Section 80D ({R})", 25000, "Health insurance premiums")
         + plain("hra", f"HRA exemption ({R})", 0, "Exempt part of house rent allowance")
         + plain("hli", f"Home loan interest ({R})", 0, "Self-occupied, Section 24(b). Max &#8377;2,00,000")
         + plain("dother", f"Other deductions ({R})", 50000, "80CCD(1B) NPS, 80E, 80G, 80TTA and so on"),
    results=f"""<div class="card results" aria-live="polite">
<div class="scroll"><table>
<thead><tr><th></th><th>Old regime</th><th>New regime</th></tr></thead>
<tbody>{_tax_tbody}
<tr><td><strong>Total tax</strong></td><td><strong id="o-total">&ndash;</strong></td><td><strong id="n-total">&ndash;</strong></td></tr>
</tbody></table></div>
<p class="verdict" id="verdict"></p>
<p class="note">Salaried standard deduction is applied automatically: &#8377;75,000 under the new regime and &#8377;50,000 under the old.</p>
</div>""",
    chart="Total tax under each regime", legend=("New regime", "Old regime"), head=None,
    table_html="""<h2>Tax slabs used</h2>
<div class="calc" style="margin-bottom:0">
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
</div>""",
    formula="""<p class="formula"><strong>Tax = (slab tax &minus; 87A rebate + surcharge) &times; 1.04</strong></p>
<p>For each regime the calculator subtracts the salaried standard deduction, adds other income, and, for the old regime only, subtracts your deductions within their legal limits. It applies the slab rates above, then the Section 87A rebate, then any surcharge, and finally 4% health and education cess.</p>
<p>Under the new regime, a resident whose taxable income is up to &#8377;12 lakh gets a rebate of up to &#8377;60,000, which wipes out their tax. Just above &#8377;12 lakh, marginal relief makes sure your tax is never more than the income above &#8377;12 lakh. Under the old regime, the rebate is up to &#8377;12,500 for taxable income up to &#8377;5 lakh. Surcharge is 10% above &#8377;50 lakh, 15% above &#8377;1 crore, 25% above &#8377;2 crore and, under the old regime only, 37% above &#8377;5 crore, with marginal relief at each step.</p>""",
    example="""<p>Vikram, aged 34, earns a salary of &#8377;15,00,000. He invests &#8377;1,50,000 under 80C, pays &#8377;25,000 for health insurance (80D) and puts &#8377;50,000 into NPS under 80CCD(1B).</p>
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
<p>Even after claiming &#8377;2.25 lakh of deductions, Vikram pays &#8377;89,700 more under the old regime. The new regime is the better choice for him.</p>""",
    read="""<p>The results table shows each step for both regimes side by side, and the line below it tells you which regime leaves you with more money and by how much. <strong>Total tax</strong> is your yearly tax including cess; divide it by 12 to estimate monthly TDS on salary.</p>
<p>If the old regime wins, it is because your deductions are large. Check that each one is real and within its limit. If the new regime wins, you don't need to invest just to save tax, so you can choose investments on their merits.</p>
<p>The result is an estimate. Your employer's TDS and your final return may differ slightly because of perquisites, arrears or income this calculator does not cover.</p>""",
    prose="""<h2>How the income tax calculator works</h2>
<p>India has two income tax regimes for individuals. The new regime under Section 115BAC has lower rates but drops most deductions and exemptions. The old regime has higher rates but lets you claim deductions such as 80C, 80D, HRA and home loan interest. The new regime is the default, so if you want the old one you have to choose it when you file your return (salaried people can also tell their employer at the start of the year).</p>
<h3>Which regime should you pick?</h3>
<p>The old regime only wins if your deductions are large. As a rough guide, at incomes of &#8377;15 to &#8377;20 lakh you typically need well over &#8377;4 lakh of deductions and exemptions (80C, 80D, HRA, home loan interest and NPS combined) before the old regime comes out ahead. Enter your own numbers above to see your break-even.</p>
<h3>Which years this covers</h3>
<p>These are the rates set by Budget 2025 for FY 2025-26. Budget 2026 left personal tax slabs unchanged, so they also apply for FY 2026-27, the first year under the new Income-tax Act, 2025, which renumbers sections but keeps these rates.</p>
<h3>What this calculator leaves out</h3>
<p>Capital gains taxed at special rates (such as on shares and equity mutual funds), lottery winnings and similar income have their own rates, and the 87A rebate does not apply to them. Employer NPS contributions, standard deduction on family pension and other special cases are also not modelled. Confirm with a tax professional or the official Income Tax Department calculator before you file.</p>""",
    faqs=[
        ("Is income up to ₹12 lakh tax-free in the new regime?", "Yes, for residents. Taxable income up to ₹12 lakh gets a full rebate under Section 87A. With the ₹75,000 standard deduction, a salary of up to ₹12.75 lakh pays no tax. The rebate does not cover special-rate income such as capital gains."),
        ("Which regime is better for me?", "The new regime is better for most people unless their deductions and exemptions are large. Enter your salary and deductions above to compare the two directly."),
        ("Can salaried people switch regimes every year?", "Yes. Salaried individuals without business income can choose the old or new regime each year when filing the return. People with business income can switch back to the old regime only once."),
        ("Are HRA and 80C allowed under the new regime?", "No. The new regime does not allow HRA exemption, 80C, 80D or home loan interest on a self-occupied house. It does allow the ₹75,000 standard deduction and the employer's NPS contribution."),
        ("Did Budget 2026 change the tax slabs?", "No. Budget 2026 kept the personal income tax slabs and rebate the same, so the FY 2025-26 rates also apply for FY 2026-27."),
    ],
    related=["home-loan-emi-calculator.html", "ppf-calculator.html", "fd-calculator.html", "sip-calculator.html"],
))


# ============================================================== Batch 3: trading and capital gains
RATES_DATE = "14 December 2026"


def legs_html():
    defaults = [("buy", "call", 25000, 220, 1), ("sell", "call", 25300, 100, 1), ("0", "put", 24700, 90, 1), ("0", "put", 24500, 60, 1)]
    out = []
    for k, (a, t, strike, prem, lots) in enumerate(defaults, 1):
        act = "".join(f'<option value="{v}"{" selected" if v == a else ""}>{n}</option>' for v, n in (("0", "Off"), ("buy", "Buy"), ("sell", "Sell")))
        typ = "".join(f'<option value="{v}"{" selected" if v == t else ""}>{n}</option>' for v, n in (("call", "Call (CE)"), ("put", "Put (PE)")))
        out.append(f"""<div class="leg"><strong>Leg {k}</strong>
<label>Action<select id="a{k}">{act}</select></label>
<label>Type<select id="t{k}">{typ}</select></label>
<label>Strike<input type="number" id="k{k}" value="{strike}" min="0" step="50" inputmode="decimal"></label>
<label>Premium (&#8377;)<input type="number" id="p{k}" value="{prem}" min="0" step="0.05" inputmode="decimal"></label>
<label>Lots<input type="number" id="n{k}" value="{lots}" min="1" step="1" inputmode="numeric"></label>
</div>""")
    return '<div class="legs">' + "".join(out) + "</div>"


def status_results(rows, legend):
    return results(rows, legend=legend, extra='\n<p class="verdict" id="r-status"></p>')


CALCS.extend([
# ============================================================== Option P&L
dict(
    slug="option-profit-loss-calculator.html", cat="trading", calc="optpnl", name="Option P&amp;L",
    tile="Payoff, max profit, max loss and breakeven for up to 4 legs.",
    title="Option Profit and Loss Calculator: Payoff at Expiry for Nifty and Stocks",
    desc="Free option P&L calculator for Indian F&O. Build up to 4 legs, see the payoff chart at expiry, maximum profit, maximum loss and breakeven points in rupees.",
    h1="Option Profit and Loss Calculator",
    lead="Build a strategy of up to four option legs and see what it makes or loses at expiry, at every price.",
    inputs=field("spot", "Current price of the underlying", 25000, 100, 100000, 50, "Nifty, Bank Nifty or a stock")
         + field("lot", "Lot size", 65, 1, 5000, 1, "Nifty 65, Bank Nifty 30 since January 2026")
         + legs_html(),
    results="""<div class="card results" aria-live="polite">
<dl><dt>Net premium</dt><dd id="r-net">&ndash;</dd><dt>Maximum profit</dt><dd id="r-maxp" class="big">&ndash;</dd>
<dt>Maximum loss</dt><dd id="r-maxl">&ndash;</dd><dt>Breakeven at expiry</dt><dd id="r-be">&ndash;</dd><dd class="words" id="r-words"></dd></dl>
<p class="note">Before brokerage, STT and other charges. Use our <a href="brokerage-charges-calculator.html">brokerage calculator</a> for those.</p>
</div>""",
    chart="Profit or loss at expiry", legend=("Your strategy",), head=["Price at expiry", "Profit or loss", "Change from today"],
    table_title="Profit or loss at different expiry prices",
    formula="""<p class="formula"><strong>Call payoff = max(S &minus; K, 0) &minus; premium &nbsp;&nbsp; Put payoff = max(K &minus; S, 0) &minus; premium</strong></p>
<p>S is the price at expiry and K the strike. For a leg you sell, the sign flips: you keep the premium and pay the payoff. Each leg is multiplied by its lots and the lot size, and all legs are added. Because every leg is a straight line with one bend at its strike, the calculator finds the exact maximum profit, maximum loss and breakevens by checking each strike, and marks a side as unlimited when you are net short calls.</p>""",
    example=example("Sameer expects Nifty, now at 25,000, to rise a little. He buys a 25,000 call at &#8377;220 and sells a 25,300 call at &#8377;100 (a bull call spread), one lot of 65.", [
        ("Net premium paid", "(220 &minus; 100) &times; 65 = &#8377;7,800"),
        ("Maximum loss (Nifty at or below 25,000)", "&#8377;7,800"),
        ("Maximum profit (Nifty at or above 25,300)", "(300 &minus; 120) &times; 65 = &#8377;11,700"),
        ("<strong>Breakeven</strong>", "<strong>25,000 + 120 = 25,120</strong>")],
        "Selling the 25,300 call cuts his cost from &#8377;14,300 to &#8377;7,800, in exchange for capping his profit. He risks &#8377;7,800 to make up to &#8377;11,700."),
    read="""<p>The chart shows your profit (above the line) or loss (below it) at every price at expiry. Where the line crosses zero is your <strong>breakeven</strong>. <strong>Maximum profit</strong> and <strong>maximum loss</strong> are the best and worst cases at expiry; "Unlimited" means the loss or profit keeps growing as the price moves.</p>
<p><strong>Net premium</strong> tells you whether you pay to enter (debit) or receive money (credit). Credit strategies such as short straddles look attractive because you collect premium up front, but check the maximum loss before you trade.</p>
<p>This is the payoff on expiry day only. Before expiry the option's price also depends on time left and volatility, so your actual profit or loss when you exit early will differ.</p>""",
    prose="""<h2>How the option P&amp;L calculator works</h2>
<p>An option gives the buyer the right, but not the obligation, to buy (call) or sell (put) the underlying at the strike price on expiry. All options on NSE are European style, so they can be exercised only at expiry. Index options such as Nifty are settled in cash: you receive or pay the difference between the settlement price and the strike. That makes the payoff at expiry easy to draw, which is exactly what this calculator does.</p>
<p><strong>Stock options are different.</strong> Since October 2019 they are settled in shares. If you hold an in-the-money stock option to expiry, you must take or give delivery of the full lot, which needs far more money than the premium. Most traders close stock options before expiry for this reason. The payoff shown here is still the right profit or loss at the expiry price.</p>
<h3>Common strategies to try</h3>
<p><strong>Long call or put:</strong> one leg, limited loss, large possible profit. <strong>Bull call or bear put spread:</strong> buy one strike and sell another to cut the cost. <strong>Short straddle or strangle:</strong> sell a call and a put to collect premium when you expect little movement; the loss is unlimited. <strong>Iron condor:</strong> a short strangle with bought wings to cap the loss. Set Action to Off for legs you don't need.</p>
<h3>Costs and tax</h3>
<p>Since 1 April 2026, STT on options is 0.15% of the premium when you sell, and 0.15% of the intrinsic value if a bought option is exercised. Add brokerage, exchange charges, GST and stamp duty, and small trades lose a noticeable share to costs. F&amp;O profits are taxed as non-speculative business income at your slab rate, and you may need a tax audit at high turnover.</p>
<h3>A word on risk</h3>
<p>SEBI studies have found that most individual F&amp;O traders lose money. Know your maximum loss before every trade, size positions with our <a href="position-size-calculator.html">position size calculator</a>, and never sell options without understanding the margin and the unlimited risk.</p>""",
    faqs=[
        ("What is the breakeven of a long call?", "Strike plus the premium paid. A 25,000 call bought for ₹220 breaks even at 25,220 on expiry, before charges."),
        ("Why does the calculator say unlimited loss?", "If you are net short calls, your loss keeps growing as the price rises with no ceiling. Selling puts also carries a large loss if the price falls sharply, down to zero."),
        ("What is the Nifty lot size now?", "Nifty's lot size is 65 and Bank Nifty's is 30, from the January 2026 contracts. NSE reviews lot sizes twice a year, so check the current size on NSE's website."),
        ("Does this include brokerage and STT?", "No. It shows the payoff before costs. Use our brokerage and charges calculator to add brokerage, STT, exchange charges, GST and stamp duty."),
        ("Can I see profit before expiry?", "This calculator shows the payoff at expiry. Before expiry, option prices also depend on time and volatility, which needs an option pricing model such as Black-Scholes."),
    ],
    related=["brokerage-charges-calculator.html", "fo-margin-calculator.html", "position-size-calculator.html", "capital-gains-tax-calculator.html"],
),
# ============================================================== Brokerage and charges
dict(
    slug="brokerage-charges-calculator.html", cat="trading", calc="charges", name="Brokerage and charges",
    tile="STT, exchange fees, SEBI fee, GST and stamp duty on a trade.",
    reviewed=f"Rates checked on {RATES_DATE}: STT as revised from 1 April 2026, NSE transaction charges from 1 March 2026. We recheck after each Budget and exchange circular.",
    title="Brokerage Calculator: STT, GST, Stamp Duty and Charges on Trades",
    desc="Free brokerage and charges calculator for NSE equity, intraday, futures and options. See STT, exchange fees, SEBI fee, GST, stamp duty and your net profit.",
    h1="Brokerage and Charges Calculator",
    lead="See every charge on a trade, from brokerage to STT and stamp duty, and what you really keep.",
    inputs=select("seg", "Segment", [("intraday", "Equity intraday", True), ("delivery", "Equity delivery", False), ("futures", "Futures", False), ("options", "Options (enter premiums)", False)])
         + field("buy", "Buy price (&#8377;)", 1000, 0.05, 100000, 0.05)
         + field("sell", "Sell price (&#8377;)", 1010, 0.05, 100000, 0.05)
         + field("qty", "Quantity", 100, 1, 100000, 1, "For F&amp;O, lots &times; lot size")
         + field("bmax", "Brokerage per order, at most (&#8377;)", 20, 0, 100, 1, "Many discount brokers charge &#8377;20; 0 for free delivery")
         + field("bpct", "Or % of order value, if lower", 0.03, 0, 1, 0.01, "Ignored for options")
         + field("dp", "DP charge per stock sold (&#8377;)", 15.34, 0, 50, 0.01, "Delivery sales only; varies by broker"),
    results="""<div class="card results" aria-live="polite">
<dl><dt>Turnover</dt><dd id="r-turn">&ndash;</dd><dt>Gross profit or loss</dt><dd id="r-gross">&ndash;</dd>
<dt>Total charges</dt><dd id="r-total">&ndash;</dd><dt>Net profit or loss</dt><dd id="r-net" class="big">&ndash;</dd>
<dt>Points to break even</dt><dd id="r-be">&ndash;</dd><dd class="words" id="r-words"></dd></dl>
<div class="bar" aria-hidden="true"><span id="bar-a"></span></div>
<div class="legend"><span><i class="k1"></i>Charges</span><span><i class="k2"></i>Gross profit</span></div>
</div>""",
    chart="Where the charges go", legend=("", "Charge"), head=["Charge", "Amount", "How it is worked out"], table_title="Charges breakdown",
    formula="""<div class="scroll"><table>
<thead><tr><th>Charge (NSE)</th><th>Delivery</th><th>Intraday</th><th>Futures</th><th>Options</th></tr></thead>
<tbody>
<tr><td>STT</td><td>0.1% buy and sell</td><td>0.025% sell</td><td>0.05% sell</td><td>0.15% of premium, sell</td></tr>
<tr><td>Exchange charge</td><td>0.00307%</td><td>0.00307%</td><td>0.00183%</td><td>0.03553% of premium</td></tr>
<tr><td>SEBI fee</td><td colspan="4">&#8377;10 per crore of turnover</td></tr>
<tr><td>Stamp duty (buy side)</td><td>0.015%</td><td>0.003%</td><td>0.002%</td><td>0.003%</td></tr>
<tr><td>GST</td><td colspan="4">18% of brokerage + exchange charge + SEBI fee</td></tr>
</tbody></table></div>
<p>Turnover is buy value plus sell value. Brokerage is charged per executed order, as the lower of the flat amount and the percentage you enter. Points to break even is total charges divided by quantity: how far the price must move in your favour just to cover costs.</p>""",
    example=example("Ritu buys 100 shares at &#8377;1,000 and sells them the same day at &#8377;1,010, with a broker charging &#8377;20 or 0.03% per order, whichever is lower.", [
        ("Turnover", "1,00,000 + 1,01,000 = &#8377;2,01,000"),
        ("Brokerage", "&#8377;20 + &#8377;20 = &#8377;40"),
        ("STT (0.025% of sell)", "&#8377;25.25"),
        ("Exchange charge + SEBI fee", "&#8377;6.17 + &#8377;0.20"),
        ("GST (18%)", "&#8377;8.35"),
        ("Stamp duty (0.003% of buy)", "&#8377;3.00"),
        ("<strong>Total charges</strong>", "<strong>&#8377;82.97</strong>"),
        ("Net profit", "&#8377;1,000 &minus; &#8377;82.97 = &#8377;917.03")],
        "Charges take about 8% of Ritu's profit. She needs the price to move 0.83 points just to break even."),
    read="""<p><strong>Total charges</strong> is everything you pay besides the price of the shares. <strong>Net profit or loss</strong> is what actually reaches your account. <strong>Points to break even</strong> is how far the price must move in your favour before you make any money.</p>
<p>The breakdown table shows which charge matters most for your trade. On intraday equity it is usually brokerage; on options selling it is often STT and the exchange charge; on delivery it is STT on both sides.</p>
<p>If charges eat a large share of your expected profit, trade less often or in larger moves, since most charges are a percentage of turnover.</p>""",
    prose="""<h2>The charges on every trade in India</h2>
<p>Besides brokerage, every trade on an Indian exchange carries statutory charges set by the government, SEBI, the exchange and the states. Your contract note lists them all. This calculator uses the NSE rates in force today, so you can see the real cost of a trade before you place it.</p>
<h3>What changed in 2026</h3>
<p>Budget 2026 raised STT on derivatives from 1 April 2026: on futures from 0.02% to 0.05% of the sell value, on options from 0.1% to 0.15% of the premium sold, and on exercised options from 0.125% to 0.15% of the intrinsic value. NSE also revised its transaction charges from 1 March 2026. STT on equity delivery and intraday did not change.</p>
<h3>Charges you can and can't reduce</h3>
<p>STT, exchange charges, SEBI fees, stamp duty and GST are the same at every broker on the same exchange. Brokerage and DP charges vary, so they are worth comparing. BSE's exchange charges differ slightly from NSE's.</p>
<h3>Tax</h3>
<p>For F&amp;O and intraday traders, charges other than STT can be deducted as business expenses, and STT is also allowed as a deduction from business income. For delivery-based investors, brokerage reduces your capital gain, but STT does not.</p>""",
    faqs=[
        ("What is STT on options now?", "From 1 April 2026, STT on options is 0.15% of the premium on the sell side, and 0.15% of the intrinsic value when a bought option is exercised. Budget 2026 raised it from 0.1% and 0.125%."),
        ("What is STT on futures?", "0.05% of the sell value, from 1 April 2026. It was 0.02% before."),
        ("Is stamp duty charged on both buy and sell?", "No. Stamp duty is charged only on the buy side: 0.015% for delivery, 0.003% for intraday and options, and 0.002% for futures."),
        ("Why is GST charged on a trade?", "GST of 18% applies to services: brokerage, the exchange's transaction charge and the SEBI fee. It is not charged on STT or stamp duty."),
        ("What is a DP charge?", "Your depository participant charges a flat fee, often around ₹13 to ₹20 per stock, each time you sell shares from your demat account on delivery. It doesn't apply to intraday or F&O."),
    ],
    related=["option-profit-loss-calculator.html", "position-size-calculator.html", "capital-gains-tax-calculator.html", "fo-margin-calculator.html"],
),
# ============================================================== Position size
dict(
    slug="position-size-calculator.html", cat="trading", calc="possize", name="Position size",
    tile="How many shares or lots to buy for a fixed risk.",
    title="Position Size Calculator: Shares or Lots for Your Risk per Trade",
    desc="Free position size calculator for Indian traders. Enter capital, risk per trade, entry and stop-loss to get the quantity or lots to trade and your risk-reward ratio.",
    h1="Position Size Calculator",
    lead="Work out how many shares or lots to trade so that a stop-loss costs you only what you planned.",
    inputs=field("cap", "Trading capital (&#8377;)", 500000, 10000, 50000000, 10000, money=True)
         + field("risk", "Risk per trade (% of capital)", 1, 0.1, 5, 0.1, "Many traders use 0.5% to 2%")
         + field("entry", "Entry price (&#8377;)", 500, 1, 100000, 0.05)
         + field("stop", "Stop-loss price (&#8377;)", 490, 1, 100000, 0.05, "Below entry for a long, above for a short")
         + field("target", "Target price (&#8377;, optional)", 530, 0, 100000, 0.05)
         + field("lot", "Lot size", 1, 1, 5000, 1, "1 for shares; the contract lot size for F&amp;O"),
    results=status_results([("Amount at risk", "r-risk", False), ("Quantity to trade", "r-qty", True), ("Position value", "r-val", False),
                            ("Risk-reward", "r-rr", False), ("Profit at target", "r-tp", False)], ("Risk used", "Risk budget")),
    chart="Position value at different risk levels", legend=("Position value",), head=["Risk per trade", "Amount at risk", "Quantity", "Position value"],
    table_title="Position size at different risk levels",
    formula="""<p class="formula"><strong>Quantity = (Capital &times; Risk %) &divide; |Entry &minus; Stop-loss|</strong></p>
<p>The top line is the most you are willing to lose on this trade. The bottom line is what you lose per share if the stop-loss is hit. The result is rounded down to whole shares, or whole lots if you enter a lot size, so you never risk more than planned. Risk-reward is the distance to your target divided by the distance to your stop-loss.</p>""",
    example=example("Arvind has &#8377;5,00,000 of trading capital and risks 1% per trade. He wants to buy a stock at &#8377;500 with a stop-loss at &#8377;490 and a target of &#8377;530.", [
        ("Amount at risk", "5,00,000 &times; 1% = &#8377;5,000"),
        ("Risk per share", "500 &minus; 490 = &#8377;10"),
        ("<strong>Quantity</strong>", "<strong>5,000 &divide; 10 = 500 shares</strong>"),
        ("Position value", "500 &times; 500 = &#8377;2,50,000 (50% of capital)"),
        ("Risk-reward", "(530 &minus; 500) &divide; 10 = 1 : 3")],
        "If the stop is hit, Arvind loses &#8377;5,000; if the target is hit, he makes &#8377;15,000. With a 1 : 3 ratio he can be wrong on most trades and still come out ahead."),
    read="""<p><strong>Quantity to trade</strong> is the number of shares, or lots, that keeps your loss at the stop-loss within your risk budget. <strong>Amount at risk</strong> is that budget, and <strong>position value</strong> is how much capital the trade ties up.</p>
<p>The bar shows how much of your risk budget is actually used after rounding down to whole shares or lots. With F&amp;O lots, a wide stop can mean even one lot is too much; the message below the results tells you when.</p>
<p><strong>Risk-reward</strong> compares what you can win with what you can lose. A ratio of 1 : 2 or better lets you be right less than half the time and still profit.</p>""",
    prose="""<h2>Why position sizing matters</h2>
<p>Most traders focus on where to enter. Professionals spend as much effort on how much to trade. If you risk a fixed, small share of capital on each trade, a run of losses hurts but doesn't end your trading. Risking 1% per trade, ten losses in a row cost about 10% of capital; risking 10% per trade, they cost about two-thirds.</p>
<h3>Choosing your risk per trade</h3>
<p>Many traders risk 0.5% to 2% of capital per trade. Lower is safer while you are learning or when markets are volatile. Keep the percentage fixed and let the stop-loss distance decide the quantity, rather than buying a round number of shares.</p>
<h3>Placing the stop-loss</h3>
<p>Set the stop where your trade idea is proven wrong, such as below a support level, not at a convenient rupee amount. A tighter stop gives a bigger quantity but gets hit more often. Remember gaps: a stock can open below your stop, so actual losses can be larger.</p>
<h3>Using it for F&amp;O</h3>
<p>Enter the futures price as entry and stop, and the contract's lot size. The calculator rounds down to whole lots. For options, enter the option premium as entry and your premium stop-loss. Add charges with our <a href="brokerage-charges-calculator.html">brokerage calculator</a>.</p>""",
    faqs=[
        ("How much should I risk per trade?", "Many traders risk 0.5% to 2% of their trading capital on each trade. Beginners often start at 0.5% to 1%."),
        ("What is a good risk-reward ratio?", "1 : 2 or better is common. At 1 : 2 you break even if you are right on about one trade in three, before charges."),
        ("Why does it say zero quantity?", "Your stop-loss is so far from the entry that even one share or one lot would risk more than your budget. Tighten the stop, raise the risk % or skip the trade."),
        ("Does this work for short trades?", "Yes. Put the stop-loss above the entry price. The calculator detects a short trade and sizes it the same way."),
        ("Does the risk include charges and slippage?", "No. Real losses can be a little higher because of brokerage, STT and the price gapping past your stop. Leave some margin in your risk %."),
    ],
    related=["option-profit-loss-calculator.html", "brokerage-charges-calculator.html", "fo-margin-calculator.html", "capital-gains-tax-calculator.html"],
),
# ============================================================== F&O margin
dict(
    slug="fo-margin-calculator.html", cat="trading", calc="margin", name="F&amp;O margin",
    tile="Rough margin needed for futures and option selling.",
    title="F&amp;O Margin Calculator: Estimate Futures and Option Selling Margin",
    desc="Estimate the margin for Nifty, Bank Nifty and stock futures or option selling from contract value, SPAN and exposure margin. Check exact figures in your broker's SPAN calculator.",
    h1="F&amp;O Margin Calculator (Estimate)",
    lead="Get a quick estimate of the margin a futures or option-selling position needs, and the leverage it gives you.",
    inputs=select("pos", "Position", [("futures", "Futures (buy or sell)", True), ("sell", "Option selling", False), ("buy", "Option buying", False)])
         + field("price", "Price of the underlying (&#8377;)", 25000, 10, 100000, 10)
         + field("lot", "Lot size", 65, 1, 5000, 1, "Nifty 65, Bank Nifty 30 since January 2026")
         + field("lots", "Number of lots", 1, 1, 100, 1)
         + field("span", "SPAN margin (% of contract value)", 8, 1, 40, 0.5, "Changes daily; stocks are usually much higher than indices")
         + field("expo", "Exposure margin (%)", 2, 0, 20, 0.5, "2% for index derivatives; at least 3.5% for stocks")
         + field("prem", "Option premium (&#8377;)", 150, 0.05, 5000, 0.05),
    results="""<div class="card results" aria-live="polite">
<dl><dt>Contract value</dt><dd id="r-cv">&ndash;</dd><dt>SPAN margin</dt><dd id="r-span">&ndash;</dd>
<dt>Exposure margin</dt><dd id="r-expo">&ndash;</dd><dt>Estimated margin</dt><dd id="r-total" class="big">&ndash;</dd><dd class="words" id="r-words"></dd></dl>
<div class="bar" aria-hidden="true"><span id="bar-a"></span></div>
<div class="legend"><span><i class="k1"></i>SPAN</span><span><i class="k2"></i>Exposure</span></div>
<p class="note"><strong>This is an estimate.</strong> Exact margins change every day. Check your broker's SPAN calculator or the NSE margin files before you trade.</p>
</div>""",
    chart="Margin needed by number of lots", legend=("Estimated margin",), head=["Lots", "Quantity", "Contract value", "Margin"],
    table_title="Margin by number of lots",
    formula="""<p class="formula"><strong>Margin &asymp; Contract value &times; (SPAN % + Exposure %) &nbsp;&nbsp; Contract value = Price &times; Lot size &times; Lots</strong></p>
<p>The clearing corporation sets SPAN margin each day from a risk model of how far the contract could move in a day. Exposure margin is an extra buffer: 2% of contract value for index derivatives and higher for stocks. Option buyers pay only the premium (premium &times; quantity). Option sellers pay a margin close to that of futures, which is lower for far out-of-the-money options and much lower when the position is hedged.</p>""",
    example=example("Pooja wants to buy one lot of Nifty futures with Nifty at 25,000. She assumes SPAN of 8% and exposure of 2%.", [
        ("Contract value", "25,000 &times; 65 = &#8377;16,25,000"),
        ("SPAN margin (8%)", "&#8377;1,30,000"),
        ("Exposure margin (2%)", "&#8377;32,500"),
        ("<strong>Estimated margin</strong>", "<strong>&#8377;1,62,500</strong>"),
        ("Leverage", "16,25,000 &divide; 1,62,500 = 10 times")],
        "A 1% move in Nifty (250 points) changes her position by &#8377;16,250, which is 10% of the margin she put up. That is the double edge of leverage."),
    read="""<p><strong>Contract value</strong> is the full size of your position. <strong>Estimated margin</strong> is roughly what your broker will block from your account to open it. <strong>Leverage</strong> is how many rupees of exposure you get for each rupee of margin.</p>
<p>Treat the figure as a rough guide. SPAN margins change every day with volatility, so the real number can be noticeably higher or lower, and brokers may ask for more than the exchange minimum. Your broker's margin calculator gives the exact figure for a specific contract and strike.</p>
<p>Keep extra cash in your account. If the market moves against you, losses are taken daily (mark-to-market) and a margin shortfall can lead to a penalty or your position being closed.</p>""",
    prose="""<h2>How F&amp;O margin works</h2>
<p>When you buy or sell futures, or sell options, you don't pay the full contract value. Instead, the exchange's clearing corporation asks for an initial margin: SPAN margin, which covers a large one-day move, plus exposure (extreme loss) margin as an extra buffer. Your broker collects it upfront, as SEBI's peak margin rules require.</p>
<h3>Why the calculator asks for SPAN %</h3>
<p>SPAN margins are published by NSE Clearing for every contract every day and depend on volatility, so no fixed formula can give the exact figure. Index futures usually need far less margin, as a share of contract value, than individual stock futures. The default of 8% plus 2% is only a starting point for an index future; look up today's numbers for your contract.</p>
<h3>Option selling and hedges</h3>
<p>Selling an option needs margin close to a future's, because the potential loss is large. Buying a protective option further out (a hedge) can cut the margin sharply, since the worst case is limited. Exchanges also charge an extra 2% exposure margin on short index options on expiry day. Brokers' SPAN calculators take all of this into account.</p>
<h3>Lot sizes</h3>
<p>From January 2026, Nifty's lot size is 65 and Bank Nifty's is 30. NSE reviews lot sizes regularly so that each contract stays within SEBI's minimum contract value, so confirm the current size before you trade.</p>""",
    faqs=[
        ("Is the margin shown exact?", "No. It is an estimate from the percentages you enter. Exact SPAN margins change daily. Use your broker's SPAN calculator or the NSE Clearing margin files for the real figure."),
        ("How much margin does Nifty futures need?", "It depends on the day's SPAN, but index futures typically need around a tenth of the contract value. With Nifty at 25,000 and a lot of 65, that is roughly ₹1.5 to ₹2 lakh per lot."),
        ("Why do option buyers not pay margin?", "A buyer's maximum loss is the premium, which is paid in full upfront. A seller's loss can be much larger, so the exchange asks sellers for margin."),
        ("What is exposure margin?", "An extra buffer over SPAN margin to cover extreme moves: 2% of contract value for index derivatives and at least 3.5% for stock derivatives."),
        ("What happens if my margin falls short?", "Your broker will ask you to add funds. Exchanges levy a penalty on margin shortfalls, and the broker may close your position."),
    ],
    related=["option-profit-loss-calculator.html", "position-size-calculator.html", "brokerage-charges-calculator.html", "capital-gains-tax-calculator.html"],
),
# ============================================================== Capital gains tax
dict(
    slug="capital-gains-tax-calculator.html", cat="tax", calc="cgt", name="Capital gains tax",
    tile="STCG and LTCG tax on shares, mutual funds, property and gold.",
    reviewed=f"Rates checked on {RATES_DATE} for FY 2025-26 and FY 2026-27 (unchanged by Budget 2026). We recheck after every Union Budget, each February.",
    title="Capital Gains Tax Calculator FY 2026-27: STCG and LTCG on Shares, MF, Property",
    desc="Free capital gains tax calculator for FY 2026-27. Find STCG and LTCG tax on shares, equity and debt mutual funds, property and gold, with the ₹1.25 lakh exemption.",
    h1="Capital Gains Tax Calculator",
    lead="Find the tax on a sale of shares, mutual funds, property or gold, and whether it is short-term or long-term.",
    inputs=select("asset", "What you sold", [("equity", "Listed shares or equity mutual fund", True), ("goldetf", "Gold ETF or other listed security", False),
                  ("debt", "Debt mutual fund (bought on or after 1 April 2023)", False), ("property", "House, flat or land", False),
                  ("gold", "Physical gold or jewellery", False), ("unlisted", "Unlisted shares", False)])
         + plain("buy", "Purchase cost (&#8377;)", 300000)
         + plain("sell", "Sale value (&#8377;)", 500000)
         + field("months", "Holding period (months)", 18, 1, 240, 1)
         + plain("exp", "Transfer expenses (&#8377;)", 0, "Brokerage, registration or other selling costs; not STT")
         + select("slab", "Your income tax slab rate", [("0", "0%", False), ("5", "5%", False), ("10", "10%", False), ("15", "15%", False), ("20", "20%", False), ("25", "25%", False), ("30", "30%", True)],
                  "Used for gains taxed at slab rates")
         + plain("used", "LTCG exemption already used this year (&#8377;)", 0, "Out of &#8377;1,25,000 on listed equity"),
    results=status_results([("Capital gain", "r-gain", False), ("Type and rate", "r-type", False), ("Exemption used", "r-ex", False),
                            ("Tax payable", "r-tax", True), ("Money you keep", "r-kept", False)], ("Tax", "Gain")),
    chart="Tax if short-term vs long-term", legend=("Long-term", "Short-term"), head=["", "If short-term", "If long-term"],
    table_title="Short-term vs long-term on this sale",
    formula="""<div class="scroll"><table>
<thead><tr><th>Asset</th><th>Long-term after</th><th>Short-term rate</th><th>Long-term rate</th></tr></thead>
<tbody>
<tr><td>Listed shares, equity mutual funds (STT paid)</td><td>12 months</td><td>20%</td><td>12.5% above &#8377;1.25 lakh a year</td></tr>
<tr><td>Gold ETFs, other listed securities</td><td>12 months</td><td>Slab rate</td><td>12.5%</td></tr>
<tr><td>Property, unlisted shares, physical gold</td><td>24 months</td><td>Slab rate</td><td>12.5%, no indexation</td></tr>
<tr><td>Debt mutual funds bought from 1 April 2023</td><td>Never</td><td colspan="2">Always slab rate</td></tr>
</tbody></table></div>
<p class="formula"><strong>Tax = (Sale value &minus; Purchase cost &minus; Expenses &minus; Exemption) &times; Rate &times; 1.04</strong></p>
<p>The 1.04 adds 4% health and education cess. "Long-term after 12 months" means held for more than 12 months. Surcharge, which applies above &#8377;50 lakh of income and is capped at 15% on these gains, is not included.</p>""",
    example=example("Meena bought equity mutual fund units for &#8377;3,00,000 and sells them 18 months later for &#8377;5,00,000. She has no other equity gains this year.", [
        ("Capital gain", "5,00,000 &minus; 3,00,000 = &#8377;2,00,000"),
        ("Type", "Long-term (held more than 12 months)"),
        ("Exemption", "&#8377;1,25,000"),
        ("Taxable gain", "&#8377;75,000"),
        ("Tax at 12.5% + 4% cess", "9,375 + 375 = <strong>&#8377;9,750</strong>")],
        "Had she sold within 12 months, the whole &#8377;2 lakh would be taxed at 20%, about &#8377;41,600 with cess. Waiting past a year saves her &#8377;31,850."),
    read="""<p><strong>Capital gain</strong> is your profit after selling costs. <strong>Type and rate</strong> shows whether it counts as short-term or long-term and the tax rate that applies. <strong>Tax payable</strong> includes 4% cess, and <strong>money you keep</strong> is the sale value minus expenses and tax.</p>
<p>The chart and table compare the tax if this same sale were short-term or long-term. If you are close to the long-term line, waiting a few more weeks can cut the tax sharply.</p>
<p>For listed equity, the &#8377;1.25 lakh exemption is per year across all your sales. If you have already used some of it, enter that amount so the calculator applies only what is left.</p>""",
    prose="""<h2>How capital gains are taxed in India</h2>
<p>A capital gain is the profit on selling a capital asset such as shares, mutual fund units, property or gold. How it is taxed depends on two things: the kind of asset and how long you held it. Short-term gains on most assets are added to your income and taxed at your slab rate, while listed equity has its own 20% rate. Long-term gains are taxed at a flat 12.5% on most assets, without indexation, since 23 July 2024.</p>
<h3>Things that can lower your tax</h3>
<p><strong>Harvesting the exemption:</strong> long-term gains on listed equity up to &#8377;1.25 lakh a year are tax-free, so some investors book gains each year to use it. <strong>Set-off:</strong> capital losses can be set off against gains, and carried forward for 8 years if you file on time; long-term losses can be set off only against long-term gains. <strong>Reinvestment:</strong> sections 54 and 54F let you save tax on long-term gains from property and other assets by buying a house, and 54EC by buying specified bonds.</p>
<h3>Special cases</h3>
<p>For land or a building bought before 23 July 2024, resident individuals can choose between 12.5% without indexation and 20% with indexation, whichever is lower. Shares bought before 1 February 2018 get grandfathering of their cost. From Budget 2026, buyback proceeds are taxed as capital gains. These cases are not modelled, so check with a tax professional.</p>
<h3>Rebate and basic exemption</h3>
<p>The Section 87A rebate does not apply to tax on special-rate capital gains. Residents whose other income is below the basic exemption limit can use the unused part against short-term and long-term gains.</p>""",
    faqs=[
        ("What is the LTCG tax on shares in 2026?", "12.5% on long-term gains above ₹1.25 lakh a year, for listed shares and equity mutual funds held more than 12 months. Budget 2026 left this unchanged for FY 2026-27."),
        ("What is the STCG tax rate on shares?", "20% plus 4% cess on listed shares and equity mutual funds sold within 12 months, when STT is paid."),
        ("How are debt mutual funds taxed?", "Units bought on or after 1 April 2023 are taxed at your slab rate however long you hold them. There is no long-term benefit."),
        ("Is indexation still available on property?", "Not in general. Long-term gains on property are taxed at 12.5% without indexation. For property bought before 23 July 2024, resident individuals can choose 20% with indexation if that gives lower tax."),
        ("Can I use the 87A rebate against capital gains?", "No. The Section 87A rebate does not cover tax on special-rate capital gains such as STCG under 111A or LTCG under 112A."),
    ],
    related=["income-tax-calculator.html", "brokerage-charges-calculator.html", "sip-calculator.html", "lumpsum-calculator.html"],
),
])

# ============================================================== Batch 4: RD, step-up SIP, SSY, NPS, HRA
SMALL_SAVINGS_QTR = "October to December 2026"

CALCS.extend([
# ============================================================== RD
dict(
    slug="rd-calculator.html", cat="investment", calc="rd", name="RD",
    tile="Maturity value of a bank or post office recurring deposit.",
    reviewed=f"Rates checked on {RATES_DATE}. Post office rates are set every quarter; we update them when they change.",
    title="RD Calculator: Recurring Deposit Maturity and Interest (Bank and Post Office)",
    desc="Free RD calculator for India. Find the maturity value and interest on a monthly recurring deposit with quarterly compounding, as banks and India Post work it out.",
    h1="RD Calculator",
    lead="See what a monthly recurring deposit at a bank or post office will be worth at maturity, and how much interest it earns.",
    inputs=field("amt", f"Monthly deposit ({R})", 5000, 100, 200000, 100, money=True)
         + field("rate", "Interest rate (% a year)", 6.7, 3, 10, 0.05, f"Post office 5-year RD: 6.7% for {SMALL_SAVINGS_QTR}")
         + field("months", "Time period (months)", 60, 6, 120, 1, "Post office RD runs for 60 months"),
    results=results([("Total deposited", "r-inv", False), ("Total interest", "r-gain", False), ("Maturity value", "r-total", True)], legend=("Deposits", "Interest")),
    chart="Your RD balance each year", legend=("Deposits", "Interest"), head=GROWTH_HEAD,
    formula="""<p class="formula"><strong>M = &Sigma; P &times; (1 + r/4)<sup>4 &times; t</sup></strong></p>
<p>P is the monthly instalment, r is the yearly interest rate as a decimal, and t is the time in years that each instalment stays in the account. The first instalment stays for the full term, the last for one month. Interest is compounded every quarter, which is how Indian banks and India Post calculate RD maturity. The calculator adds up the grown value of every instalment.</p>""",
    example=example("Arjun opens a 5-year post office RD of &#8377;5,000 a month at 6.7%.", [
        ("Quarterly rate", "6.7% &divide; 4 = 1.675%"),
        ("First instalment after 60 months (20 quarters)", "5,000 &times; 1.01675<sup>20</sup> = &#8377;6,970"),
        ("Last instalment after 1 month", "5,000 &times; 1.01675<sup>1/3</sup> = &#8377;5,028"),
        ("Total deposited", "5,000 &times; 60 = &#8377;3,00,000"),
        ("<strong>Maturity value (all 60 added up)</strong>", "<strong>&#8377;3,56,829</strong>")],
        "Arjun earns &#8377;56,829 in interest. India Post's own table shows the same figure, rounded to &#8377;3,56,830."),
    read="""<p><strong>Maturity value</strong> is what you get back at the end of the term. <strong>Total interest</strong> is the part the bank or post office adds. Interest on an RD is taxable at your slab rate, so the amount you keep after tax is a little lower.</p>
<p>The table shows the balance at the end of each year. Interest grows faster in later years because more instalments are in the account and earlier interest earns interest too.</p>
<p>Banks set their own RD rates, usually the same as their FD rate for that term. Change the rate box to compare banks.</p>""",
    prose=f"""<h2>How a recurring deposit works</h2>
<p>A recurring deposit (RD) lets you save a fixed amount every month and earn a fixed interest rate on it, like a fixed deposit (FD) paid in instalments. It suits people who want a guaranteed return and the habit of saving from each month's salary. You choose the amount and term when you open it, and both stay fixed.</p>
<h3>Post office RD</h3>
<p>The India Post RD runs for 5 years, starts at {R}100 a month with no upper limit, and pays 6.7% for {SMALL_SAVINGS_QTR}, compounded quarterly. The government reviews the rate every quarter, but your account keeps the rate it was opened at. You can extend it for another 5 years, and take a loan of up to half the balance after a year.</p>
<h3>Bank RD</h3>
<p>Bank RDs run from 6 months to 10 years. Rates are usually the same as the bank's FD rate for that term, and senior citizens often get about 0.5% more. Missing an instalment usually costs a small penalty, and breaking the RD early means a lower rate.</p>
<h3>Tax on RD interest</h3>
<p>RD interest is added to your income and taxed at your slab rate, under both regimes. Banks deduct 10% TDS when your total interest from the bank crosses {R}50,000 in a year ({R}1 lakh for senior citizens). You can give the bank Form 121 (which replaced Forms 15G and 15H in April 2026) if your income is below the taxable limit. For a tax-free option with a similar idea, see our <a href="ppf-calculator.html">PPF calculator</a>.</p>
<h3>RD or SIP?</h3>
<p>An RD gives a fixed, guaranteed return. A <a href="sip-calculator.html">mutual fund SIP</a> can earn more over long periods, but returns go up and down. Many people use an RD for goals within 1 to 3 years and a SIP for longer goals.</p>""",
    faqs=[
        ("What is the post office RD interest rate now?", "6.7% a year, compounded quarterly, for October to December 2026. The rate is reviewed every quarter, and your account keeps the rate it was opened at."),
        ("How is RD interest calculated?", "Each monthly instalment earns interest compounded quarterly for the time it stays in the account. The calculator adds up the grown value of every instalment, the same method banks and India Post use."),
        ("Is RD interest taxable?", "Yes. RD interest is taxed at your slab rate under both the old and new regimes. Banks deduct 10% TDS if your interest from the bank crosses ₹50,000 in a year, or ₹1 lakh for senior citizens."),
        ("What if I miss an RD instalment?", "Banks usually charge a small penalty for each missed month. At the post office, a default fee applies, and after four missed instalments in a row the account is stopped, though it can be revived within two months."),
        ("Can I close an RD early?", "Yes, but you get a lower rate. Banks usually cut 0.5% to 1%. A post office RD can be closed after three years, and earns the post office savings rate if closed before maturity."),
    ],
    related=["fd-calculator.html", "sip-calculator.html", "ppf-calculator.html", "ssy-calculator.html"],
),
# ============================================================== Step-up SIP
dict(
    slug="step-up-sip-calculator.html", cat="investment", calc="stepsip", name="Step-up SIP",
    tile="SIP that rises every year with your salary.",
    title="Step-up SIP Calculator: Top-up SIP Returns with Yearly Increase",
    desc="Free step-up SIP calculator for India. See how raising your monthly SIP by a set % every year grows your money, compared with a regular SIP, with a yearly table.",
    h1="Step-up SIP Calculator",
    lead="See what your SIP could grow to if you raise it a little every year, and how much more that gives you than a regular SIP.",
    inputs=field("amt", f"Starting monthly SIP ({R})", 10000, 500, 200000, 500, money=True)
         + field("step", "Yearly step-up (%)", 10, 0, 50, 1, "How much you raise the SIP each year")
         + field("rate", "Expected return (% a year)", 12, 1, 30, 0.1)
         + field("years", "Time period (years)", 10, 1, 40, 1),
    results=status_results([("Total invested", "r-inv", False), ("Estimated returns", "r-gain", False),
                            ("SIP in the last year", "r-last", False), ("Future value", "r-total", True)], ("Invested", "Returns")),
    chart="How your step-up SIP grows each year", legend=("Invested", "Returns"), head=["Year", "Monthly SIP", "Invested so far", "Value"],
    formula="""<p class="formula"><strong>Value = &Sigma; P<sub>y</sub> &times; [((1 + i)<sup>12</sup> &minus; 1) &divide; i] &times; (1 + i) &times; (1 + i)<sup>12 &times; (N &minus; y)</sup></strong></p>
<p>P<sub>y</sub> is the monthly SIP in year y, which is the starting SIP &times; (1 + step-up)<sup>y &minus; 1</sup>. i is the monthly return (annual rate &divide; 12 &divide; 100) and N is the number of years. Each year's twelve instalments are worked out like a normal SIP, paid at the start of each month, and then grow until the end of the period.</p>""",
    example=example("Rohan starts a SIP of &#8377;10,000 a month, raises it by 10% every year, and invests for 10 years at an expected 12%.", [
        ("SIP in year 1 and year 2", "&#8377;10,000, then &#8377;11,000"),
        ("SIP in year 10", "10,000 &times; 1.1<sup>9</sup> = &#8377;23,579"),
        ("Total invested", "&#8377;19,12,491"),
        ("Future value", "<strong>&#8377;33,74,326</strong>"),
        ("Regular &#8377;10,000 SIP for comparison", "&#8377;23,23,391")],
        "The step-up adds about &#8377;10.5 lakh to Rohan's final value. He invests &#8377;7.1 lakh more than with a regular SIP, and his money grows by &#8377;3.4 lakh more on top of that."),
    read="""<p><strong>Future value</strong> is what your SIP could be worth at the end. <strong>SIP in the last year</strong> is how large your monthly instalment will have become. The line below compares it with a regular SIP that never rises.</p>
<p>The table shows your monthly SIP each year, the total you have put in so far, and the value. A step-up adds most in the later years, so the longer you invest, the bigger the gap over a regular SIP.</p>
<p>Returns from equity funds go up and down; the expected return is an average, not a promise.</p>""",
    prose="""<h2>What a step-up SIP is</h2>
<p>A step-up SIP, also called a top-up SIP, is a SIP whose instalment goes up by a fixed percentage or amount once a year. Most mutual funds and apps let you set this when you start the SIP. The idea is simple: your salary usually rises every year, so your investment can rise with it, without you having to remember to increase it.</p>
<h3>Why it makes such a difference</h3>
<p>A regular SIP stays the same while your income and prices go up, so in real terms it shrinks each year. A step-up keeps your saving in line with your income. Because the extra money compounds for years, a modest 10% step-up can add 40% to 50% to the final value over 10 years, and far more over 20 or 25 years.</p>
<h3>How much to step up</h3>
<p>Many people choose 5% to 10%, close to their expected pay rise. If your pay rises faster, a higher step-up gets you to big goals sooner. You can also pause or lower the step-up later if money is tight. To work out the SIP you need for a goal, try our <a href="retirement-calculator.html">retirement calculator</a>; to see a plain SIP, use the <a href="sip-calculator.html">SIP calculator</a>.</p>
<h3>Tax</h3>
<p>A step-up SIP is taxed like any SIP. For equity funds, gains on units held more than 12 months are taxed at 12.5% above &#8377;1.25 lakh a year, and at 20% if sold sooner. Each instalment has its own holding period. See our <a href="capital-gains-tax-calculator.html">capital gains tax calculator</a>.</p>""",
    faqs=[
        ("What is a step-up SIP?", "A SIP whose monthly amount rises by a set percentage or amount every year, usually to keep pace with your salary. It is also called a top-up SIP."),
        ("How much should I step up my SIP each year?", "Many investors use 5% to 10%, close to their yearly pay rise. A higher step-up builds a bigger corpus, as long as you can afford it."),
        ("Can I stop the step-up later?", "Yes. Most fund houses and apps let you change or stop the top-up, or the SIP itself, at any time without a penalty."),
        ("Is a step-up SIP better than a regular SIP?", "It builds a larger corpus because you invest more as your income grows. The returns on each rupee are the same; the gain comes from investing more over time."),
        ("How are step-up SIP returns calculated?", "Each year's instalments are worked out like a normal SIP, paid at the start of each month and compounded monthly, then left to grow until the end. The calculator adds up every year."),
    ],
    related=["sip-calculator.html", "lumpsum-calculator.html", "retirement-calculator.html", "nps-calculator.html"],
),
# ============================================================== SSY
dict(
    slug="ssy-calculator.html", cat="investment", calc="ssy", name="Sukanya Samriddhi (SSY)",
    tile="Maturity value of a Sukanya Samriddhi account for a girl child.",
    reviewed=f"Rate checked on {RATES_DATE}: 8.2% for {SMALL_SAVINGS_QTR}. We update it each quarter when the government announces new rates.",
    title="Sukanya Samriddhi Yojana Calculator: SSY Maturity at 8.2%",
    desc="Free Sukanya Samriddhi Yojana (SSY) calculator at the current 8.2% rate. Find your daughter's SSY maturity amount, interest and year-by-year balance.",
    h1="Sukanya Samriddhi Yojana (SSY) Calculator",
    lead="See what a Sukanya Samriddhi account for your daughter will be worth when it matures, and how much tax-free interest it earns.",
    inputs=field("amt", f"Yearly deposit ({R})", 150000, 250, 150000, 250, "Between &#8377;250 and &#8377;1,50,000 a year", money=True)
         + field("rate", "Interest rate (% a year)", 8.2, 5, 10, 0.1, f"8.2% for {SMALL_SAVINGS_QTR}")
         + field("age", "Girl's age when the account is opened", 1, 0, 10, 1, "Must be below 10")
         + field("start", "Year of opening", 2026, 2015, 2040, 1),
    results=status_results([("Total deposited", "r-inv", False), ("Total interest", "r-gain", False),
                            ("Matures", "r-mat", False), ("Maturity value", "r-total", True)], ("Deposits", "Interest")),
    chart="Your SSY balance each year", legend=("Deposits", "Interest"), head=["Financial year", "Girl's age", "Deposit", "Interest", "Balance"],
    formula="""<p class="formula"><strong>Balance<sub>y</sub> = (Balance<sub>y&minus;1</sub> + D<sub>y</sub>) &times; (1 + r)</strong></p>
<p>D<sub>y</sub> is the deposit in year y: your yearly deposit for the first 15 years, and nothing after that. r is the yearly interest rate as a decimal. The account matures 21 years after opening, so for the last 6 years it keeps earning interest without new deposits. The calculator assumes you deposit by 5 April each year, so the full amount earns interest for the year, and that the rate stays the same throughout.</p>""",
    example=example("Kavita opens an SSY account for her 1-year-old daughter in 2026 and deposits &#8377;1,50,000 every year at 8.2%.", [
        ("Balance after year 1", "1,50,000 &times; 1.082 = &#8377;1,62,300"),
        ("Balance after year 2", "(1,62,300 + 1,50,000) &times; 1.082 = &#8377;3,37,909"),
        ("Balance after year 15, the last deposit", "&#8377;44,75,989"),
        ("Total deposited", "1,50,000 &times; 15 = &#8377;22,50,000"),
        ("<strong>Maturity value in 2047</strong>", "<strong>&#8377;71,82,119</strong>")],
        "Her daughter gets about &#8377;71.8 lakh at age 22, all of it tax-free. Nearly &#8377;49.3 lakh of that is interest, and &#8377;27 lakh of the interest comes in the last 6 years with no new deposits."),
    read="""<p><strong>Maturity value</strong> is what the account pays out 21 years after you open it. <strong>Total interest</strong> is what the government adds. Both are tax-free.</p>
<p>The table shows each financial year, your daughter's age, the deposit, the interest earned and the balance. Deposits stop after 15 years, but the balance keeps growing for 6 more years, and those last years add the most interest.</p>
<p>The rate is reviewed every quarter and applies to the whole balance, so the real amount will differ if the rate changes. Treat the result as an estimate.</p>""",
    prose=f"""<h2>How Sukanya Samriddhi Yojana works</h2>
<p>Sukanya Samriddhi Yojana (SSY) is a government savings scheme for a girl child, part of the Beti Bachao Beti Padhao campaign. A parent or guardian can open it at a post office or bank before the girl turns 10, with one account per girl and up to two girls per family (three with twins or triplets). It pays one of the highest rates of any small savings scheme: 8.2% for {SMALL_SAVINGS_QTR}.</p>
<h3>Deposits</h3>
<p>You must deposit at least {R}250 and at most {R}1,50,000 in each financial year, for 15 years from opening. If you miss the minimum, the account becomes inactive and you can revive it with a {R}50 penalty a year. Interest is worked out on the lowest balance between the 5th and the end of each month, so depositing by the 5th, ideally by 5 April, earns the most.</p>
<h3>Withdrawal and maturity</h3>
<p>Once your daughter turns 18 or passes class 10, you can withdraw up to half of the previous year's balance for her higher education. The account matures 21 years after opening. It can also be closed early for her marriage after she turns 18, or on compassionate grounds such as serious illness.</p>
<h3>Tax benefits</h3>
<p>SSY is tax-free at all three stages. Deposits count towards the {R}1.5 lakh deduction under the old tax regime, and the interest and maturity amount are tax-free under both regimes. Compare it with the <a href="ppf-calculator.html">PPF calculator</a>, which works in a similar way at 7.1%.</p>""",
    faqs=[
        ("What is the current Sukanya Samriddhi interest rate?", "8.2% a year, compounded yearly, for October to December 2026. The government reviews it every quarter, and the new rate applies to the whole balance."),
        ("How much can I deposit in SSY?", "At least ₹250 and at most ₹1,50,000 in a financial year, for 15 years from the date the account is opened."),
        ("When does an SSY account mature?", "21 years after it is opened. Deposits are needed only for the first 15 years; the balance keeps earning interest until maturity."),
        ("Is the SSY maturity amount tax-free?", "Yes. The interest and maturity amount are fully tax-free. Deposits also qualify for the ₹1.5 lakh deduction under the old tax regime."),
        ("Can I withdraw from SSY before maturity?", "You can withdraw up to 50% of the previous year's balance once the girl turns 18 or passes class 10, for her education. The account can be closed early for her marriage after 18."),
    ],
    related=["ppf-calculator.html", "rd-calculator.html", "sip-calculator.html", "fd-calculator.html"],
),
# ============================================================== NPS
dict(
    slug="nps-calculator.html", cat="investment", calc="nps", name="NPS",
    tile="NPS corpus, lump sum and monthly pension at 60.",
    reviewed=f"Rules checked on {RATES_DATE}: 80% lump sum for non-government subscribers (PFRDA, December 2025), 60% tax-free.",
    title="NPS Calculator: National Pension System Corpus, Lump Sum and Pension",
    desc="Free NPS calculator for India. Find your NPS corpus at 60, the lump sum you can take (up to 80%), the tax-free part, and your monthly pension from the annuity.",
    h1="NPS Calculator",
    lead="See what your National Pension System account could be worth at 60, how much you can take as a lump sum, and the monthly pension from the rest.",
    inputs=field("age", "Your age now", 30, 18, 69, 1)
         + field("retage", "Age at exit", 60, 40, 75, 1, "Normal exit is at 60; you can stay invested until 85")
         + field("amt", f"Monthly contribution ({R})", 10000, 500, 200000, 500, "Yours plus your employer's", money=True)
         + field("step", "Yearly increase in contribution (%)", 0, 0, 20, 1)
         + field("rate", "Expected return (% a year)", 10, 5, 14, 0.1, "A mix of equity and bonds; 9% to 11% is a common estimate")
         + field("lump", "Lump sum at exit (% of corpus)", 60, 0, 80, 5, "Up to 80%; 60% is tax-free")
         + field("ann", "Annuity rate (% a year)", 6, 4, 9, 0.1, "Pension rate from the insurer you buy the annuity from"),
    results=status_results([("Total contributed", "r-inv", False), ("Corpus at exit", "r-total", True),
                            ("Lump sum you take", "r-lump", False), ("Put into annuity", "r-annuity", False),
                            ("Monthly pension", "r-pension", True)], ("Contributed", "Returns")),
    chart="Your NPS corpus by age", legend=("Contributed", "Returns"), head=["Age", "Contributed", "Returns", "Corpus"],
    formula="""<p class="formula"><strong>Corpus = P &times; [((1 + i)<sup>n</sup> &minus; 1) &divide; i] &times; (1 + i)</strong></p>
<p class="formula"><strong>Monthly pension = Corpus &times; (100% &minus; lump sum %) &times; annuity rate &divide; 12</strong></p>
<p>P is the monthly contribution, i is the monthly return (annual rate &divide; 12 &divide; 100) and n is the number of months to exit. If you add a yearly increase, each year's contributions are worked out the same way and added up. At exit, non-government subscribers can take up to 80% of the corpus as a lump sum; the rest buys an annuity, a pension plan from an insurance company, which pays a fixed rate for life.</p>""",
    example=example("Sanjay is 30 and puts &#8377;10,000 a month into NPS until 60. He expects 10% a year, takes 60% as a lump sum, and buys an annuity at 6%.", [
        ("Total contributed", "10,000 &times; 360 = &#8377;36,00,000"),
        ("Corpus at 60", "&#8377;2,27,93,253"),
        ("Lump sum (60%), all tax-free", "&#8377;1,36,75,952"),
        ("Annuity (40%)", "&#8377;91,17,301"),
        ("<strong>Monthly pension</strong>", "<strong>91,17,301 &times; 6% &divide; 12 = &#8377;45,587</strong>")],
        "If Sanjay took the full 80% instead, he would get &#8377;1.82 crore as a lump sum, of which &#8377;45.6 lakh above the 60% tax-free limit is taxed at his slab rate, and a pension of about &#8377;22,793 a month."),
    read="""<p><strong>Corpus at exit</strong> is your estimated NPS balance when you leave. <strong>Lump sum you take</strong> is paid out at once; <strong>put into annuity</strong> buys a pension, and <strong>monthly pension</strong> is what that annuity pays. Pension is taxed as income each year.</p>
<p>The line below the results says how much of the lump sum is tax-free. Up to 60% of the corpus is tax-free; anything you take above that is taxed at your slab rate.</p>
<p>NPS returns depend on how your money is split between equity, corporate bonds and government bonds, and on your fund manager. Annuity rates change with interest rates. Treat the result as an estimate.</p>""",
    prose="""<h2>How the National Pension System works</h2>
<p>The National Pension System (NPS) is a retirement scheme regulated by the Pension Fund Regulatory and Development Authority (PFRDA). Any Indian citizen aged 18 to 85 can open an account (the upper limit was 70 before December 2025) and contribute until they exit. Your money is invested by a pension fund manager you choose, in equity, corporate bonds and government bonds, in a mix you pick or one that shifts towards safety as you age.</p>
<h3>Exit rules from December 2025</h3>
<p>PFRDA changed the exit rules for non-government subscribers in December 2025. At 60, or after 15 years in the scheme, you can take up to 80% of the corpus as a lump sum and must use at least 20% to buy an annuity. If the corpus is &#8377;8 lakh or less, you can take all of it. Between &#8377;8 lakh and &#8377;12 lakh, extra options let you take &#8377;6 lakh at once and the rest in instalments. Leaving before 60 and before 15 years still needs 80% to go into an annuity, unless the corpus is &#8377;5 lakh or less. Government employees follow different rules.</p>
<h3>Tax</h3>
<p>Up to 60% of the corpus taken as a lump sum is tax-free. Anything above 60% is added to your income in that year and taxed at your slab rate, so taking the full 80% can push you into a higher slab. The annuity pension is taxed each year as income. While you contribute, your employer's contribution of up to 14% of basic plus DA is deductible under the new regime (10% under the old regime), and under the old regime you can deduct up to &#8377;50,000 more of your own contribution on top of the &#8377;1.5 lakh limit.</p>
<h3>NPS or other options?</h3>
<p>NPS has very low costs and forces you to stay invested until retirement, which suits long-term saving. Its drawback is that part of the money must buy an annuity, whose income is taxable. Compare it with our <a href="retirement-calculator.html">retirement calculator</a>, <a href="ppf-calculator.html">PPF</a> or a <a href="step-up-sip-calculator.html">step-up SIP</a>.</p>""",
    faqs=[
        ("How much NPS can I withdraw at 60?", "Non-government subscribers can take up to 80% of the corpus as a lump sum and must buy an annuity with at least 20%. If the corpus is ₹8 lakh or less, you can withdraw all of it."),
        ("Is the NPS lump sum tax-free?", "Up to 60% of the corpus is tax-free. If you take more, the amount above 60% is taxed at your slab rate in the year you receive it."),
        ("How is NPS pension calculated?", "The part of your corpus that buys an annuity is multiplied by the annuity rate the insurer offers. For example, ₹50 lakh at 6% pays ₹3 lakh a year, or ₹25,000 a month, which is taxed as income."),
        ("What return does NPS give?", "It depends on how much you put in equity and on your fund manager. Over long periods, equity schemes have usually earned more than bond schemes, and a mixed portfolio is often estimated at 9% to 11% a year. Past returns are no guarantee."),
        ("Can I continue NPS after 60?", "Yes. You can defer your exit and keep contributing or stay invested until 85, and take the lump sum in instalments."),
    ],
    related=["retirement-calculator.html", "ppf-calculator.html", "step-up-sip-calculator.html", "income-tax-calculator.html"],
),
# ============================================================== HRA
dict(
    slug="hra-calculator.html", cat="tax", calc="hra", name="HRA exemption",
    tile="How much of your house rent allowance is tax-free.",
    reviewed=f"Rules checked on {RATES_DATE}, including the 8 cities that get the 50% limit from 1 April 2026 under the Income-tax Rules, 2026.",
    title="HRA Exemption Calculator FY 2026-27: Tax-free House Rent Allowance",
    desc="Free HRA calculator for FY 2026-27. Find how much of your house rent allowance is tax-free, with the new 50% list of 8 cities, including Bengaluru, Hyderabad and Pune.",
    h1="HRA Exemption Calculator",
    lead="Find how much of the house rent allowance in your salary is tax-free, and how much is taxed.",
    inputs=plain("basic", "Basic salary a month (&#8377;)", 50000)
         + plain("da", "Dearness allowance a month (&#8377;)", 0, "Only the part that counts for retirement benefits")
         + plain("hrarec", "HRA received a month (&#8377;)", 25000)
         + plain("rent", "Rent paid a month (&#8377;)", 20000)
         + select("metro", "City you live in", [("1", "Listed city (50%)", True), ("0", "Other city (40%)", False)],
                  "Listed: Mumbai, Delhi, Kolkata, Chennai, Bengaluru, Hyderabad, Pune, Ahmedabad"),
    results=status_results([("HRA received in the year", "r-rec", False), ("Tax-free HRA", "r-ex", True), ("Taxable HRA", "r-tax", False)], ("Exempt", "Taxable")),
    chart="The three limits: the lowest is tax-free", legend=("Limit", "Your exemption"), head=["Rule", "For the year", "A month", ""],
    table_title="How your exemption is worked out",
    formula="""<p class="formula"><strong>Tax-free HRA = the lowest of:</strong></p>
<ol><li>The HRA you actually received</li>
<li>Rent paid &minus; 10% of salary</li>
<li>50% of salary if you live in Mumbai, Delhi, Kolkata, Chennai, Bengaluru, Hyderabad, Pune or Ahmedabad; 40% anywhere else</li></ol>
<p>Here <em>salary</em> means basic pay plus the dearness allowance that counts for retirement benefits, plus any commission fixed as a share of sales. It does not include HRA or other allowances. The rule is applied month by month, so if your salary or rent changed during the year, work out each part separately.</p>""",
    example=example("Ananya lives in Bengaluru. Her basic salary is &#8377;50,000 a month, she gets &#8377;25,000 HRA and pays &#8377;20,000 rent.", [
        ("Salary for the year", "50,000 &times; 12 = &#8377;6,00,000"),
        ("1. HRA received", "&#8377;3,00,000"),
        ("2. Rent &minus; 10% of salary", "2,40,000 &minus; 60,000 = &#8377;1,80,000"),
        ("3. 50% of salary (Bengaluru)", "&#8377;3,00,000"),
        ("<strong>Tax-free HRA</strong>", "<strong>&#8377;1,80,000</strong>, the lowest")],
        "The remaining &#8377;1,20,000 of her HRA is taxed. Before April 2026, Bengaluru counted at 40%, but here the rent limit is lower anyway. If she paid &#8377;30,000 rent a month, all &#8377;3 lakh of her HRA would be tax-free."),
    read="""<p><strong>Tax-free HRA</strong> is the amount you can leave out of your taxable salary under the old tax regime. <strong>Taxable HRA</strong> is added to your income like the rest of your salary.</p>
<p>The table and chart show all three limits; the lowest one is your exemption. The line below the results tells you which limit applies and, if it is your rent, how much rent would make all your HRA tax-free.</p>
<p>You can put the tax-free HRA into our <a href="income-tax-calculator.html">income tax calculator</a> to compare the old and new regimes.</p>""",
    prose="""<h2>How HRA exemption works</h2>
<p>House rent allowance (HRA) is part of many salaries, meant to cover the rent you pay. If you live in a rented home and choose the old tax regime, part or all of it can be tax-free. The new tax regime, which is the default, does not allow any HRA exemption, so this calculation matters only if you file under the old regime.</p>
<h3>The 8 cities with the 50% limit</h3>
<p>Under the Income-tax Rules, 2026, which came into force with the Income-tax Act, 2025 on 1 April 2026, the 50% limit applies to Mumbai, Delhi, Kolkata, Chennai, Bengaluru, Hyderabad, Pune and Ahmedabad. Before that, only the first four counted. The higher limit helps people with high rent compared with their salary in the four newly added cities.</p>
<h3>Proof you need</h3>
<p>Keep rent receipts and a rent agreement. If your rent is more than &#8377;1 lakh a year, your employer needs your landlord's PAN. Rent paid to a parent is allowed if they really own the house and show the rent as income, but rent paid to your spouse is usually not accepted. The new rules also ask you to disclose your relationship with the landlord.</p>
<h3>If you don't get HRA</h3>
<p>Self-employed people and employees without HRA in their salary may claim a separate deduction for rent under the old regime, up to &#8377;5,000 a month, if neither they nor their spouse or children own a house in the city where they live or work.</p>
<h3>Old or new regime?</h3>
<p>The new regime has lower slab rates but no HRA, 80C or home loan interest deductions. If your HRA exemption and other deductions are large, the old regime may still save tax. Our <a href="income-tax-calculator.html">income tax calculator</a> shows both.</p>""",
    faqs=[
        ("How is HRA exemption calculated?", "It is the lowest of three amounts: the HRA you received, rent paid minus 10% of salary, and 50% of salary in the 8 listed cities or 40% elsewhere. Salary means basic pay plus DA that counts for retirement."),
        ("Which cities get 50% HRA exemption from 2026?", "From 1 April 2026, Mumbai, Delhi, Kolkata, Chennai, Bengaluru, Hyderabad, Pune and Ahmedabad. All other cities get 40%."),
        ("Can I claim HRA in the new tax regime?", "No. HRA exemption is available only under the old tax regime. Under the new regime, all your HRA is taxable."),
        ("Can I claim HRA if I pay rent to my parents?", "Yes, if they own the house, you really pay the rent, and they show it as income in their tax return. Rent to a spouse is usually not accepted."),
        ("Do I need my landlord's PAN for HRA?", "Yes, if the rent is more than ₹1 lakh in a year. Below that, rent receipts and the rental agreement are enough for most employers."),
    ],
    related=["income-tax-calculator.html", "home-loan-emi-calculator.html", "nps-calculator.html", "capital-gains-tax-calculator.html"],
),
])

# ============================================================== Batch 5: gratuity, CAGR, inflation, goal planner
CALCS.extend([
# ============================================================== Goal planner
dict(
    slug="goal-planner-calculator.html", cat="investment", calc="goal", name="Goal planner",
    tile="The monthly SIP you need for a house, college or any goal.",
    title="Goal Planner Calculator: Monthly SIP Needed for Any Goal",
    desc="Free goal planner for India. Enter what a goal costs today and see its future price after inflation, and the monthly SIP or one-time amount you need to reach it.",
    h1="Goal Planner Calculator",
    lead="Enter what your goal costs today. See what it will cost when you need it, and how much to invest each month to get there.",
    inputs=field("cost", "Cost of the goal today (&#8377;)", 2500000, 50000, 50000000, 50000, money=True)
         + field("inf", "Price rise for this goal (% a year)", 8, 0, 15, 0.5, "College fees often rise faster than general prices")
         + field("years", "Years until you need the money", 15, 1, 40, 1)
         + field("rate", "Expected return (% a year)", 11, 1, 20, 0.1)
         + plain("sav", "Already saved for this goal (&#8377;)", 300000)
         + field("step", "Yearly increase in SIP (%)", 0, 0, 20, 1),
    results=status_results([("Cost when you need it", "r-target", False), ("Your savings will grow to", "r-sav", False),
                            ("Or invest once today", "r-lump", False), ("Monthly SIP needed", "r-total", True)], ("You put in", "Returns")),
    chart="How the goal fund builds up", legend=("You put in", "Returns"), head=["Year", "SIP a month", "Put in so far", "Value"],
    formula="""<p class="formula"><strong>Future cost = Cost today &times; (1 + g)<sup>t</sup></strong></p>
<p class="formula"><strong>SIP = Gap &times; i &divide; [((1 + i)<sup>n</sup> &minus; 1) &times; (1 + i)]</strong></p>
<p>g is the yearly price rise and t the number of years. The gap is the future cost minus what your present savings will grow to. i is the monthly return (yearly rate &divide; 12 &divide; 100) and n is the number of months. If you add a yearly increase, the calculator finds the first-year SIP that fills the same gap when it rises once every 12 months.</p>""",
    example=example("Farah's son is 3. An engineering degree of the kind she has in mind costs &#8377;25 lakh today, and she expects fees to rise 8% a year. She has &#8377;3 lakh saved and assumes an 11% return.", [
        ("Cost in 15 years", "25,00,000 &times; 1.08<sup>15</sup> = &#8377;79,30,423"),
        ("Her &#8377;3 lakh grows to", "&#8377;15,50,396"),
        ("Gap to fill", "&#8377;63,80,026"),
        ("<strong>Monthly SIP</strong>", "<strong>&#8377;13,904</strong>"),
        ("Or, rising 10% a year", "&#8377;7,946 in the first year")],
        "If Farah had planned for &#8377;25 lakh, the price today, she would have been short by more than &#8377;54 lakh. The price rise is the largest part of the plan."),
    read="""<p><strong>Cost when you need it</strong> is the real target, in future rupees. <strong>Monthly SIP needed</strong> fills the gap left after your present savings grow. <strong>Or invest once today</strong> is the single amount that would do the same job.</p>
<p>If the SIP is too high, change one thing at a time. Two more years usually helps more than one extra point of return, and it is a change you control. A yearly increase of 5% to 10% lowers the starting figure sharply.</p>
<p>Then test a bad case: lower the return by 2 points. If the plan falls apart, save a little more now.</p>""",
    prose="""<h2>How to plan for a goal</h2>
<p>A goal plan has three parts: what the thing costs today, how fast that price is rising, and how long you have. People are usually careful with the first and forget the second. This calculator puts the price rise in front, because over 10 years or more it often matters more than the return you earn.</p>
<h3>Which price rise to use</h3>
<p>General retail prices in India rose about 4.75% a year on average between 2015 and 2025. Your goal may move differently. College and school fees at private institutions have often risen faster, so many planners use 8% to 10%. Weddings and travel are commonly planned at 6% to 7%. For a house, look at prices in that area rather than a national figure.</p>
<h3>Match the investment to the time</h3>
<p><strong>Under 3 years:</strong> use a recurring deposit or a liquid fund and enter 6% to 7%. Shares can fall 30% in a year, and you would have no time to recover. <strong>3 to 7 years:</strong> a hybrid fund, at 8% to 9%. <strong>Over 7 years:</strong> mostly equity funds, at 10% to 12%.</p>
<h3>Move to safety before the date</h3>
<p>From about three years before the goal, shift the money in steps from equity to deposits or debt funds. You give up some return so that one bad market does not decide whether the fees are paid. The calculator uses one steady return, so choose a figure slightly below your equity estimate to allow for this.</p>
<h3>One goal, one fund</h3>
<p>Keep a separate SIP for each goal. When a goal has a name, you are less likely to spend it on something else, and you can see at a glance which one is behind. For retirement, use the <a href="retirement-calculator.html">retirement calculator</a> instead, because that money is spent over many years and not in one go.</p>
<h3>What is left out</h3>
<p>Tax on gains is not included. For an equity fund it can take up to 12.5% of the gains above &#8377;1.25 lakh a year, so add a margin of 5% to 8% to the target for a large goal.</p>""",
    faqs=[
        ("How do I calculate the SIP needed for a goal?", "Raise today's cost by the yearly price rise to get the future cost, subtract what your present savings will grow to, and find the monthly amount that grows to the difference. The calculator does all three steps."),
        ("What inflation rate should I use for education?", "Many planners use 8% to 10% for private college fees, which have often risen faster than general prices. If you know what the course cost five years ago, our CAGR calculator gives the actual rate for that college."),
        ("What return should I expect?", "For goals more than 7 years away in equity funds, 10% to 12% is a common assumption. For 3 to 7 years use 8% to 9%, and for shorter goals use a deposit rate."),
        ("Is it better to invest once or monthly?", "If you already have the one-time amount shown, investing it early gives it the most time. Most people do not, and a monthly SIP suits a salary. You can also do both: enter the one-time part as money already saved."),
        ("What if I miss the target?", "Check the plan once a year. If you are behind, raise the SIP, push the date by a year, or plan to pay a part from income or an education loan. Taking more risk to catch up in the last few years is the worst fix."),
    ],
    related=["sip-calculator.html", "step-up-sip-calculator.html", "inflation-calculator.html", "ssy-calculator.html"],
),
# ============================================================== CAGR
dict(
    slug="cagr-calculator.html", cat="investment", calc="cagr", name="CAGR",
    tile="The yearly growth rate between any two values.",
    title="CAGR Calculator: Yearly Return on Shares, Funds, Gold or Property",
    desc="Free CAGR calculator. Turn a start value, an end value and a period into a yearly growth rate, so you can compare shares, mutual funds, gold, property and FDs fairly.",
    h1="CAGR Calculator",
    lead="Find the yearly growth rate of any investment, so that you can compare a flat held for 9 years with a share held for 3.",
    inputs=plain("start", "Value at the start (&#8377;)", 200000)
         + plain("end", "Value at the end (&#8377;)", 350000)
         + field("yrs", "Years held", 5, 0, 50, 1)
         + field("mon", "Extra months", 0, 0, 11, 1),
    results=status_results([("Gain or loss", "r-gain", False), ("Total return", "r-abs", False), ("Money grew", "r-mult", False),
                            ("CAGR", "r-total", True)], ("Start value", "Growth")),
    chart="The steady path between the two values", legend=("Start value", "Growth"), head=["Year", "Value at this CAGR", "Gain so far"],
    formula="""<p class="formula"><strong>CAGR = (End value &divide; Start value)<sup>1 &divide; t</sup> &minus; 1</strong></p>
<p>t is the time in years; 5 years and 6 months is 5.5. CAGR stands for compound annual growth rate. It answers one question: if the investment had grown by the same percentage every year, what would that percentage be?</p>""",
    example=example("Joseph bought shares for &#8377;2,00,000. Five years later they are worth &#8377;3,50,000.", [
        ("End &divide; start", "3,50,000 &divide; 2,00,000 = 1.75"),
        ("Total return", "75%"),
        ("CAGR", "1.75<sup>1/5</sup> &minus; 1"),
        ("<strong>Yearly growth</strong>", "<strong>11.84%</strong>")],
        "Dividing 75% by 5 gives 15% a year, which is wrong. At a true 15% a year, &#8377;2 lakh would have become about &#8377;4.02 lakh. The simple average ignores compounding and makes every long holding look better than it was."),
    read="""<p><strong>Total return</strong> is the growth over the whole period. <strong>CAGR</strong> turns it into a yearly rate. Use CAGR, not total return, to compare two things held for different lengths of time.</p>
<p>The table and chart show the smooth path that joins your two values. The real path was almost certainly bumpier. Two funds can have the same CAGR while one of them fell 40% on the way.</p>
<p>To judge whether the result is good, compare it with what an FD paid in those years, and with inflation.</p>""",
    prose="""<h2>When to use CAGR, and when not to</h2>
<p>CAGR works when money went in once and came out once: a lump sum in a fund, a plot of land, a gold chain, or a company's sales between two years. It needs only two values and a period.</p>
<h3>Do not use it for a SIP</h3>
<p>In a SIP each instalment is invested for a different length of time, so there is no single start value. If you put &#8377;10,000 a month for 5 years, total &#8377;6 lakh, and have &#8377;8.2 lakh, the CAGR formula gives about 6.4%. The true yearly return is about 12%, because on average each rupee was invested for only about half the period. For a SIP, use XIRR, which your fund statement shows and any spreadsheet can work out.</p>
<h3>Count all the costs</h3>
<p>For property, add stamp duty, registration, brokerage and major repairs to the start value. Subtract selling costs from the end value. If you earned rent, or dividends that you did not reinvest, CAGR on price alone understates your return. A flat bought for &#8377;60 lakh and sold for &#8377;1 crore after 9 years looks like 5.8% a year. With 8% of buying costs added, it is 4.9%.</p>
<h3>Watch the start and end dates</h3>
<p>CAGR depends heavily on the two dates chosen. A fund measured from the bottom of a crash looks brilliant, and the same fund measured from a peak looks poor. When you see a high CAGR in an advertisement, check the dates. Rolling returns, which average many different start dates, are a fairer test.</p>
<h3>Short periods mislead</h3>
<p>A share that rises 10% in two months has a CAGR of about 77%. Nobody should expect that to continue. For periods under a year, look at the total return only.</p>
<h3>Compare after inflation</h3>
<p>A CAGR of 7% when prices rose 5% a year means you became about 2% richer each year. Our <a href="real-return-after-tax-and-inflation.html">guide to real returns</a> shows how tax and inflation change the picture.</p>""",
    faqs=[
        ("What is a good CAGR?", "It depends on the risk. Compare it with what a bank FD paid over the same years, and with an index fund if you took share-market risk. Beating inflation by a few points a year over a long period is a good result."),
        ("What is the difference between CAGR and absolute return?", "Absolute or total return is the growth over the whole period, such as 75%. CAGR is the yearly rate that gives the same result, such as 11.84% a year for 5 years."),
        ("What is the difference between CAGR and XIRR?", "CAGR handles one amount in and one amount out. XIRR handles many payments on different dates, such as a SIP. For a single investment with one sale they give the same answer."),
        ("Can CAGR be negative?", "Yes. If the end value is below the start value, the CAGR is negative. For example, ₹1 lakh falling to ₹80,000 in 2 years is a CAGR of about −10.6%."),
        ("How do I calculate CAGR in Excel?", "Type =(end/start)^(1/years)-1 with your own numbers or cell names, and format the cell as a percentage. For example, =(350000/200000)^(1/5)-1 gives 11.84%."),
    ],
    related=["lumpsum-calculator.html", "sip-calculator.html", "inflation-calculator.html", "capital-gains-tax-calculator.html"],
),
# ============================================================== Inflation
dict(
    slug="inflation-calculator.html", cat="investment", calc="inflation", name="Inflation",
    tile="What today's money will buy, and what things will cost.",
    title="Inflation Calculator India: Future Cost and Value of Money",
    desc="Free inflation calculator for India. See what something will cost in 5 to 40 years, how much buying power your cash loses, and India's yearly inflation since 2015.",
    h1="Inflation Calculator",
    lead="See what something that costs a certain amount today will cost later, and how much your idle cash will lose.",
    inputs=field("amt", "Amount today (&#8377;)", 100000, 100, 10000000, 100, money=True)
         + field("rate", "Inflation (% a year)", 6, 1, 15, 0.1, "6.17% in November 2026; about 4.75% a year from 2015 to 2025")
         + field("years", "Number of years", 15, 1, 40, 1),
    results=status_results([("Cost today", "r-now", False), ("Price rise", "r-extra", False), ("What the same cash will buy", "r-buys", False),
                            ("Cost in the future", "r-total", True)], ("Cost today", "Price rise")),
    chart="Rising cost and shrinking cash", legend=("What it will cost", "What the same cash will buy"), head=["Year", "Cost", "Buying power of the cash"],
    formula="""<p class="formula"><strong>Future cost = Amount &times; (1 + r)<sup>t</sup></strong></p>
<p class="formula"><strong>Buying power = Amount &divide; (1 + r)<sup>t</sup></strong></p>
<p>r is the yearly inflation rate as a decimal and t is the number of years. The first line tells you how much you will need. The second tells you what an amount kept in cash will be worth, in today's prices.</p>""",
    example=example("Lakshmi's family spends &#8377;1,00,000 a month. She wants to know what the same life will cost in 15 years if prices rise 6% a year.", [
        ("Growth in prices", "1.06<sup>15</sup> = 2.397"),
        ("<strong>Same monthly expenses in 15 years</strong>", "<strong>&#8377;2,39,656</strong>"),
        ("What &#8377;1,00,000 in cash will buy then", "&#8377;41,727 worth of today's goods"),
        ("Buying power lost", "58%")],
        "At 5% instead of 6% the monthly figure would be &#8377;2,07,893. One point of inflation, over 15 years, changes her plan by more than &#8377;31,000 a month."),
    read="""<p><strong>Cost in the future</strong> is what you will pay for the same thing. <strong>What the same cash will buy</strong> is the other side: the value, in today's prices, of money you simply keep.</p>
<p>In the chart one line rises and the other falls. The space between them is what your savings have to earn just to keep up.</p>
<p>A quick check is the rule of 72: divide 72 by the inflation rate to find how many years prices take to double. At 6% it is 12 years.</p>""",
    prose="""<h2>Inflation in India, year by year</h2>
<p>These are the World Bank's yearly averages of consumer price inflation for India:</p>
<div class="scroll"><table><thead><tr><th>Year</th><th>Inflation</th><th>Cost of what was &#8377;1,000 in 2014</th></tr></thead><tbody>""" + INFLATION_ROWS + """</tbody></table></div>
<p>Over these 11 years prices rose by about two-thirds, which is 4.75% a year. The rate is not steady. It was only 2.4% in 2025, then climbed through 2026 to 6.17% in November, with food prices up 9.04%.</p>
<h3>Which rate should you enter?</h3>
<p>For a general long-term plan, 5% to 6% is reasonable. The Reserve Bank of India aims to keep inflation near 4%, within a band of 2% to 6%, but actual inflation has often been above 4%. Use a higher rate for things that rise faster. Do not enter the latest month's figure for a 20-year plan; use an average.</p>
<h3>Your inflation is not the official number</h3>
<p>The Consumer Price Index follows a fixed basket for an average household. In November 2026 it rose 6.74% in villages and 5.46% in cities, because rural families spend more of their income on food. To find your own rate, compare this year's bank and card statements with last year's for the same kind of spending, and use the <a href="cagr-calculator.html">CAGR calculator</a> for longer gaps.</p>
<h3>What inflation does to savings</h3>
<p>Money in a savings account at 2.5% loses ground every year. Even a 7% FD can fall behind after tax. Our <a href="real-return-after-tax-and-inflation.html">guide to real returns</a> has the figures for each tax slab. Loans work the other way: with a fixed EMI, inflation slowly makes each payment easier as your income rises.</p>
<h3>Where to use the result</h3>
<p>Use the future cost as the target for a goal in the <a href="goal-planner-calculator.html">goal planner</a>. For income after you stop working, the <a href="retirement-calculator.html">retirement calculator</a> applies inflation to every year of retirement.</p>""",
    faqs=[
        ("What is the current inflation rate in India?", "Retail (CPI) inflation was 6.17% in November 2026, up from 6.09% in October. The figure for December is due on 12 January 2027."),
        ("What will ₹1 lakh be worth in 20 years?", "At 6% inflation, ₹1 lakh kept as cash will buy what about ₹31,180 buys today. Put another way, you would need about ₹3.21 lakh to buy what ₹1 lakh buys now."),
        ("What average inflation rate should I use for planning?", "Between 5% and 6% suits most long-term plans in India. The average from 2015 to 2025 was about 4.75% a year, but the years 2008 to 2013 were much higher, at 8% to 12%."),
        ("How is inflation measured in India?", "The Ministry of Statistics tracks the prices of a basket of goods and services every month in the Consumer Price Index. The present series uses 2024 as the base year. Inflation is the change from the same month a year earlier."),
        ("How can I protect my savings from inflation?", "Keep only short-term money in cash and savings accounts. For long-term money, tax-free schemes such as PPF have stayed a little ahead of average inflation, and equity has done better over long periods, with more ups and downs."),
    ],
    related=["goal-planner-calculator.html", "retirement-calculator.html", "cagr-calculator.html", "fd-calculator.html"],
),
# ============================================================== Gratuity
dict(
    slug="gratuity-calculator.html", cat="tax", calc="gratuity", name="Gratuity",
    tile="Gratuity under the new labour code, with the 50% wage rule.",
    reviewed="Rules checked on 27 December 2026: Code on Social Security, 2020, in force from 21 November 2025, and the Labour Ministry's FAQs.",
    title="Gratuity Calculator 2026: New Labour Code Rules and 50% Wage Rule",
    desc="Free gratuity calculator for 2026. Works out gratuity under the Code on Social Security, including the 50% wage rule, fixed-term jobs after one year and the ₹20 lakh cap.",
    h1="Gratuity Calculator",
    lead="Find the gratuity your employer owes you when you leave, under the rules in force since 21 November 2025.",
    inputs=select("type", "Why the job is ending", [("regular", "Resignation or retirement", True), ("fixed", "Fixed-term contract ended", False), ("death", "Death or disablement", False)])
         + plain("basic", "Last basic pay and DA, a month (&#8377;)", 50000)
         + plain("allow", "All other allowances, a month (&#8377;)", 70000, "HRA, conveyance, special allowance and employer PF; not gratuity itself")
         + field("yrs", "Completed years of service", 12, 0, 45, 1)
         + field("mon", "Extra months", 7, 0, 11, 1, "More than 6 months counts as a full year"),
    results=status_results([("Wages used", "r-wages", False), ("Service counted", "r-years", False), ("For each year of service", "r-per", False),
                            ("Gratuity", "r-total", True)], ("Gratuity", "Room left under &#8377;20 lakh")),
    chart="Gratuity by years of service", legend=("Gratuity at your present wages",), head=["Years of service", "Gratuity", "Above the &#8377;20 lakh cap"],
    table_title="If you left after this many years",
    formula="""<p class="formula"><strong>Gratuity = Wages &times; 15 &divide; 26 &times; Years of service</strong></p>
<p>15 stands for 15 days' pay and 26 for the working days in a month. A last part year counts as a full year only if it is longer than six months. The result is capped at &#8377;20 lakh.</p>
<p class="formula"><strong>Wages = Basic + DA + (Allowances &minus; 50% of total pay, if above zero)</strong></p>
<p>This second line is the big change made by the labour codes. If your allowances are more than half of your total pay, the extra part is counted as wages.</p>""",
    example=example("Arvind leaves his company after 12 years and 7 months. His pay is &#8377;1,20,000 a month: &#8377;50,000 basic and &#8377;70,000 in allowances.", [
        ("Half of total pay", "1,20,000 &times; 50% = &#8377;60,000"),
        ("Allowances above that", "70,000 &minus; 60,000 = &#8377;10,000"),
        ("Wages used", "50,000 + 10,000 = &#8377;60,000"),
        ("Service counted", "12 years 7 months = 13 years"),
        ("<strong>Gratuity</strong>", "<strong>60,000 &times; 15 &divide; 26 &times; 13 = &#8377;4,50,000</strong>")],
        "Under the old rule only his basic pay counted, and he would have got &#8377;3,75,000. The 50% rule is worth &#8377;75,000 to him."),
    read="""<p><strong>Wages used</strong> is the monthly figure the law applies, which may be higher than your basic pay. <strong>Service counted</strong> is your service after rounding. <strong>Gratuity</strong> is what the employer must pay, at most &#8377;20 lakh.</p>
<p>If you are a few months short of a rounding point, look at the figure for one more year of service. Leaving at 9 years 5 months instead of 9 years 7 months costs a full year's gratuity.</p>
<p>The table uses your present wages for every row. As gratuity is based on your <em>last</em> pay, each increment raises the amount for all past years too.</p>""",
    prose="""<h2>Gratuity rules after the labour codes</h2>
<p>Gratuity is a one-time payment an employer makes to thank an employee for long service. The Code on Social Security, 2020 replaced the Payment of Gratuity Act, 1972 on 21 November 2025. The formula is the same. Two things around it changed: what counts as wages, and how fixed-term staff are treated.</p>
<h3>The 50% wage rule</h3>
<p>Many companies kept basic pay low and paid the rest as allowances, which kept gratuity low. Now allowances that go above half of total pay are added back to wages. The Labour Ministry's own example is an employee paid &#8377;60,000 with &#8377;20,000 as basic and DA. Half of the pay is &#8377;30,000, so &#8377;10,000 of the &#8377;40,000 allowances is added back and wages become &#8377;30,000. The ministry says this applies to your whole period of service if you leave on or after 21 November 2025, not only to the years after that date.</p>
<h3>Who gets it</h3>
<p><strong>Regular employees</strong> need five years of continuous service. <strong>Fixed-term employees</strong> qualify after one year, when the contract ends. There is no minimum if an employee dies or is disabled; the money goes to the nominee or the employee. Contract workers hired through a contractor are not fixed-term employees, and the contractor pays them after five years.</p>
<h3>Is 4 years and 8 months enough?</h3>
<p>It may be. A year of continuous service can be met by working 240 days in it, and some courts have allowed gratuity on that basis to people who left in their fifth year. Other employers insist on the full five years. This calculator uses the plain five-year test. If you are close, stay until the date or get legal advice first.</p>
<h3>Tax</h3>
<p>Gratuity of government employees is fully tax-free. For others it is tax-free up to the lowest of the amount received, the amount by formula, and &#8377;20 lakh over your whole working life. This holds in both tax regimes. The income tax law still refers to the old gratuity Act, and we have not found an official note on how the 50% wage rule affects the exemption, so ask your employer or a tax adviser if your allowances are large. Gratuity paid above the limit is taxed as salary.</p>
<h3>When it must be paid</h3>
<p>The employer has 30 days from the date it becomes payable, and owes interest after that. An employer can hold it back only for damage or loss you caused, or if you were dismissed for violence or a serious offence. States may have their own rules on procedure, so forms can differ.</p>""",
    faqs=[
        ("How is gratuity calculated in 2026?", "Multiply your last monthly wages by 15, divide by 26, and multiply by your years of service. Wages are basic pay plus DA, plus any allowances above half of your total pay."),
        ("Can I get gratuity after one year?", "Only if you were on a fixed-term contract that has run for at least one year and has ended. Regular employees still need five years of service, except in case of death or disablement."),
        ("What is the maximum gratuity?", "₹20 lakh under the law. An employer may pay more by its own policy or agreement, but the part above ₹20 lakh is taxable. Government employees follow separate rules."),
        ("Do 5 years and 7 months count as 6 years?", "Yes. A last part of more than six months counts as a full year. Exactly six months or less is dropped, so 5 years and 6 months counts as 5."),
        ("Does gratuity come out of my salary?", "It should not be deducted from the pay you receive. Many companies show a gratuity amount, about 4.81% of basic pay, inside the CTC. That is the employer's cost, and you receive it only if you qualify."),
    ],
    related=["income-tax-calculator.html", "hra-calculator.html", "nps-calculator.html", "retirement-calculator.html"],
),
])
