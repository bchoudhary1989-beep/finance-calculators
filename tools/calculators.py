"""Content of every calculator page. tools/build.py turns each entry into an HTML page.

To add a calculator, add its maths to js/finance.js (with a test in tests/), its wiring to js/app.js,
and one dict to CALCS below. See README.md for the full steps.
"""

R = "&#8377;"

CATEGORIES = [
    ("investment", "Investment"),
    ("loans", "Loans"),
    ("tax", "Tax"),
    ("trading", "Trading"),
]

COMING_SOON = {
    "trading": ["Option profit and loss", "Brokerage and charges (STT, GST, stamp duty)",
                "Position size", "F&amp;O margin", "Capital gains tax"],
}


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
<p>FD interest is fully taxable at your income tax slab rate in the year it accrues, even if you only receive it at maturity. Banks deduct TDS of 10% once your interest from that bank crosses {R}50,000 in a year, or {R}1,00,000 for senior citizens. If your total income is below the taxable limit, you can submit Form 15G, or Form 15H if you are a senior citizen, to avoid TDS.</p>
<h3>Things to keep in mind</h3>
<p>Senior citizens usually get an extra 0.25% to 0.50%. Breaking an FD early typically costs a penalty of around 0.5% to 1% on the rate. Deposits in each bank are insured by DICGC up to {R}5 lakh per depositor, including interest, so consider spreading large sums across banks.</p>""",
    faqs=[
        ("How often do banks compound FD interest?", "Most Indian banks compound FD interest every quarter. Some small finance banks and NBFCs compound monthly or yearly, so check your bank's terms and change the compounding option to match."),
        ("Is FD interest taxable?", "Yes. FD interest is added to your income and taxed at your slab rate every year, even in a cumulative FD where you receive it only at maturity."),
        ("When does the bank deduct TDS on an FD?", "Banks deduct 10% TDS when your FD interest from that bank crosses ₹50,000 in a financial year, or ₹1,00,000 for senior citizens. If your income is below the taxable limit, submit Form 15G or 15H."),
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
<p>Most Indian home loans are floating rate and linked to an external benchmark such as the RBI repo rate. When the rate changes, your lender usually adjusts the tenure and keeps the EMI the same, though you can ask to change the EMI instead. Banks cannot charge a prepayment penalty on floating-rate home loans taken by individuals, so part-prepaying in the early years is one of the most effective ways to cut total interest.</p>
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
