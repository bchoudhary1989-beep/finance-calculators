"""Content of the fixed-amount SIP pages (for example "₹1,000 SIP for 5, 10, 15 and 20 years").

Each page reuses the SIP calculator (js/app.js, calc "sip") with its own starting amount, and adds a
returns table, a chart, a milestone table and its own write-up. tools/build.py turns each entry into a page.

The numbers in the tables are worked out here with the same method as sip() in js/finance.js
(instalment at the start of each month, monthly compounding at rate / 12), and tests/finance.test.js
checks a few of them against the JavaScript. Text that quotes a figure uses fv() too, so it cannot drift.

Add new pages slowly, a few a week, and give each one its own angle and FAQs: near-identical pages
read as spam to search engines.
"""

R = "&#8377;"
YEARS = [5, 10, 15, 20]
RATES = [8, 10, 12, 14]
INFLATION = 6


def fv(monthly, rate, years):
    """Value of a monthly SIP. Same as sip() in js/finance.js."""
    i, bal = rate / 1200, 0.0
    for _ in range(round(years * 12)):
        bal = (bal + monthly) * (1 + i)
    return bal


def months_to(monthly, rate, target):
    i, bal, m = rate / 1200, 0.0, 0
    while bal < target and m < 600:
        bal = (bal + monthly) * (1 + i)
        m += 1
    return m


def step_fv(monthly, step, rate, years):
    """Step-up SIP. Same as stepUpSip() in js/finance.js. Returns (value, invested, last monthly)."""
    i, bal, amt, inv = rate / 1200, 0.0, float(monthly), 0.0
    for m in range(1, years * 12 + 1):
        if m > 1 and (m - 1) % 12 == 0:
            amt *= 1 + step / 100
        bal = (bal + amt) * (1 + i)
        inv += amt
    return bal, inv, amt


def rd_fv(monthly, rate, months):
    """Post office RD, quarterly compounding. Same as rd() in js/finance.js."""
    q = rate / 400
    return sum(monthly * (1 + q) ** ((months - m + 1) / 3) for m in range(1, months + 1))


def inr(n):
    """Rupees in Indian digit grouping, e.g. 1234567 -> &#8377;12,34,567."""
    s = str(round(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        s = ",".join(groups) + "," + tail
    return R + s


def short(n):
    """Rough amount in lakh or crore, e.g. &#8377;23.2 lakh."""
    if n >= 1e7:
        return f"{R}{n / 1e7:.2f} crore"
    if n >= 1e5:
        return f"{R}{n / 1e5:.1f} lakh"
    return inr(n)


def ym(months):
    y, m = divmod(months, 12)
    parts = ([f"{y} year{'s' if y != 1 else ''}"] if y else []) + ([f"{m} month{'s' if m != 1 else ''}"] if m else [])
    return " ".join(parts)


def gain(p, rate, years):
    return fv(p, rate, years) - p * 12 * years


# ------------------------------------------------------------------ the pages
# Each page has its own reader, angle, sections and FAQs. Shared parts (returns table, chart,
# milestone table, formula) are added by build.py.

def _p500():
    p = 500
    return dict(
        amount=p, slug="sip-500-per-month.html", tile="What &#8377;500 a month grows to over 5 to 20 years.",
        title="&#8377;500 SIP for 5, 10, 15 and 20 Years: Returns Table and Calculator",
        desc=f"What does a {R}500 monthly SIP grow to? See returns for 5, 10, 15 and 20 years at 8% to 14%, how long it takes to reach {R}1 lakh, and why a small SIP is worth starting.",
        h1="&#8377;500 SIP: what it grows to in 5, 10, 15 and 20 years",
        lead=f"{R}500 a month is about {R}17 a day. Here is what it could become, and why the habit matters more than the amount.",
        intro=f"""<p>A {R}500 SIP is where many people start: a student with a first stipend, someone in their first job, or a homemaker setting aside a little each month. At 12% a year, {R}500 a month grows to about <strong>{short(fv(p, 12, 10))}</strong> in 10 years and <strong>{short(fv(p, 12, 20))}</strong> in 20 years, from {inr(p * 240)} of your own money.</p>
<p>Those numbers are not life-changing on their own. What a {R}500 SIP really buys you is the habit: money that leaves your account on the same date every month, without you deciding each time. Once the habit is in place, raising the amount later is easy.</p>""",
        sections=[
            ("Small amount, very long runway", f"""<p>Time does most of the work in a SIP. Look at how the same {R}500 does when you simply leave it running longer, at 12% a year:</p>
<div class="scroll"><table><thead><tr><th>Years</th><th>You put in</th><th>Value at 12%</th></tr></thead><tbody>
{''.join(f'<tr><td>{y}</td><td>{inr(p * 12 * y)}</td><td>{inr(fv(p, 12, y))}</td></tr>' for y in (10, 20, 30, 40))}
</tbody></table></div>
<p>Going from 20 to 40 years doubles what you put in but makes the final value about {fv(p, 12, 40) / fv(p, 12, 20):.0f} times larger. A 22-year-old who keeps a {R}500 SIP until 62 could end with about {short(fv(p, 12, 40))}, more than someone who invests {R}5,000 a month for only the last {next(y for y in range(1, 41) if fv(5000, 12, y) >= fv(p, 12, 40)) - 1} years.</p>"""),
            ("Can you actually start a SIP with &#8377;500?", f"""<p>Yes. Most equity and index funds accept a monthly SIP of {R}500, and many go lower: since 2025 several fund houses offer a {R}250 "Chhoti SIP" under a SEBI initiative for first-time investors, and some funds start at {R}100. ELSS (tax-saving) funds usually accept {R}500 a month.</p>
<p>At this size, costs matter. Choose the <strong>direct plan</strong> of a fund, which has a lower expense ratio than the regular plan, and a simple index fund or flexi-cap fund rather than several small SIPs in different funds.</p>"""),
            ("When to raise it", f"""<p>The best time to raise a small SIP is the month your income rises: a new job, an increment or a bonus. Moving from {R}500 to {R}1,000 doubles every figure in the table above. Raising it by 10% every year (a step-up) takes the 20-year value at 12% from {short(fv(p, 12, 20))} to about {short(step_fv(p, 10, 12, 20)[0])}; our <a href="step-up-sip-calculator.html">step-up SIP calculator</a> shows any other increase.</p>"""),
        ],
        example=(f"Neha, 21, starts a {R}500 SIP in an index fund in her final year of college and keeps it going for 10 years at an assumed 12%.", [
            ("Monthly rate (i)", "12% &divide; 12 = 1% = 0.01"),
            ("Instalments (n)", "10 &times; 12 = 120"),
            ("Value", f"500 &times; [(1.01<sup>120</sup> &minus; 1) &divide; 0.01] &times; 1.01"),
            ("Total invested", inr(p * 120)),
            ("Estimated returns", inr(gain(p, 12, 10))),
            ("<strong>Value after 10 years</strong>", f"<strong>{inr(fv(p, 12, 10))}</strong>")],
            f"Her money almost doubles. She crosses {R}1 lakh after {ym(months_to(p, 12, 1e5))}, by which time she has put in only {inr(p * months_to(p, 12, 1e5))}."),
        faqs=[
            (f"How much will a {R}500 SIP give in 10 years?", f"At 12% a year, about {inr(fv(p, 12, 10))} from {inr(p * 120)} invested. At a more cautious 10% it is about {inr(fv(p, 10, 10))}, and at 8% about {inr(fv(p, 8, 10))}. Returns are not guaranteed."),
            (f"Is a {R}500 SIP worth it?", f"Yes, mainly as a start. It builds the habit, teaches you how markets move with little at stake, and grows to about {short(fv(p, 12, 20))} in 20 years at 12%. Raise it whenever your income goes up."),
            (f"How long does a {R}500 SIP take to reach {R}1 lakh?", f"About {ym(months_to(p, 12, 1e5))} at 12% a year, and about {ym(months_to(p, 10, 1e5))} at 10%."),
            (f"Which fund is best for a {R}500 SIP?", "We do not recommend specific funds. For a first SIP many people choose a low-cost Nifty 50 index fund or a flexi-cap fund in its direct plan. Check the fund's minimum SIP amount, expense ratio and exit load before you start."),
            (f"Can I start a {R}500 SIP without a demat account?", "Yes. Mutual fund SIPs do not need a demat account. You can start one on the fund house's website or app, or through a registered platform, after a one-time KYC with your PAN and Aadhaar."),
        ],
        related=["sip-calculator.html", "sip-1000-per-month.html", "step-up-sip-calculator.html", "rd-calculator.html"],
    )


def _p1000():
    p = 1000
    rd = rd_fv(p, 6.7, 60)
    return dict(
        amount=p, slug="sip-1000-per-month.html", tile="&#8377;1,000 a month over 5 to 20 years, and SIP vs RD.",
        title="&#8377;1,000 SIP for 5, 10, 15 and 20 Years: Returns Table and Calculator",
        desc=f"What does a {R}1,000 monthly SIP give in 5 years? See returns for 5, 10, 15 and 20 years at 8% to 14%, a comparison with a post office RD, and a calculator.",
        h1="&#8377;1,000 SIP: returns in 5, 10, 15 and 20 years",
        lead=f"Put {R}1,000 a month into a mutual fund and see what it could grow to, and how it compares with a recurring deposit.",
        intro=f"""<p>A {R}1,000 SIP invested for <strong>5 years</strong> at 12% a year grows to about <strong>{inr(fv(p, 12, 5))}</strong>, from {inr(p * 60)} of your own money. Keep it going for 10 years and it is about {short(fv(p, 12, 10))}; for 20 years, about {short(fv(p, 12, 20))}.</p>
<p>The 5-year figure is the one most people ask about, and it is also the least certain. Over 5 years an equity fund can have one or two bad years that it has not yet recovered from, so the real result could be well below or above the table. Over 15 to 20 years the ups and downs tend to even out.</p>""",
        sections=[
            (f"{R}1,000 SIP or {R}1,000 RD for 5 years?", f"""<p>A recurring deposit is the other common way to save {R}1,000 a month. Here is the same 5 years side by side:</p>
<div class="scroll"><table><thead><tr><th>Option</th><th>Rate</th><th>Value after 5 years</th><th>Guaranteed?</th></tr></thead><tbody>
<tr><td>Post office RD</td><td>6.7%</td><td>{inr(rd)}</td><td>Yes</td></tr>
<tr><td>SIP, cautious case</td><td>8%</td><td>{inr(fv(p, 8, 5))}</td><td>No</td></tr>
<tr><td>SIP, middle case</td><td>12%</td><td>{inr(fv(p, 12, 5))}</td><td>No</td></tr>
</tbody></table></div>
<p>Over 5 years the gap between a safe RD and a middle-case SIP is about {inr(fv(p, 12, 5) - rd)}. That is real money, but not much for the extra risk if you need the money on a fixed date. Over 20 years the gap becomes far larger: the SIP at 12% ends near {short(fv(p, 12, 20))}, against about {short(rd_fv(p, 6.7, 240))} if an RD paid 6.7% for the whole time. RD interest is also taxed every year at your slab rate, while equity fund gains are taxed only when you sell. See our <a href="rd-calculator.html">RD calculator</a> for the deposit side.</p>"""),
            ("Which fund suits a 5-year SIP?", f"""<p>For money you need in about 5 years, many investors use a balanced advantage or hybrid fund, which mixes shares and bonds and falls less in a bad year. For goals 7 years or more away, a diversified equity or index fund is the usual choice. If the date cannot move, such as a fee payment, move the money into a liquid fund or deposit about a year before you need it.</p>"""),
        ],
        example=(f"Rohit starts a {R}1,000 SIP when he gets his first salary and plans to use it as a down payment for a bike in 5 years. He assumes 12% a year.", [
            ("Monthly rate (i)", "12% &divide; 12 = 1% = 0.01"),
            ("Instalments (n)", "5 &times; 12 = 60"),
            ("Value", "1,000 &times; [(1.01<sup>60</sup> &minus; 1) &divide; 0.01] &times; 1.01"),
            ("Total invested", inr(p * 60)),
            ("Estimated returns", inr(gain(p, 12, 5))),
            ("<strong>Value after 5 years</strong>", f"<strong>{inr(fv(p, 12, 5))}</strong>")],
            f"At a cautious 8% he would have {inr(fv(p, 8, 5))}, still more than the {inr(p * 60)} he put in. If markets fall in year 5, it could be less, which is why he plans to move the money to a safer fund a few months early."),
        faqs=[
            (f"How much will I get from a {R}1,000 SIP for 5 years?", f"About {inr(fv(p, 12, 5))} at 12% a year, from {inr(p * 60)} invested. At 10% it is about {inr(fv(p, 10, 5))} and at 8% about {inr(fv(p, 8, 5))}. Over just 5 years the real figure can be lower if markets fall near the end."),
            (f"How much will a {R}1,000 SIP be worth in 20 years?", f"About {inr(fv(p, 12, 20))} at 12% a year, from {inr(p * 240)} invested. At 10% it is about {inr(fv(p, 10, 20))}."),
            (f"Can a {R}1,000 SIP make me a crorepati?", f"Only over a very long time. At 12% a year a {R}1,000 SIP takes about {ym(months_to(p, 12, 1e7))} to reach {R}1 crore. Raising the SIP each year gets you there much sooner."),
            (f"Is a {R}1,000 SIP better than a {R}1,000 RD?", "Over long periods a SIP in an equity fund has usually returned more than an RD, but it is not guaranteed and can fall in value. An RD pays a fixed rate. For goals under 3 to 5 years, an RD or a debt fund is often the safer choice."),
            (f"Is there tax on a {R}1,000 SIP?", f"Only when you sell. In an equity fund, gains on units held over a year are tax-free up to {R}1.25 lakh a year in total, and taxed at 12.5% above that. Even after 10 years at 12%, a {R}1,000 SIP has only about {inr(gain(p, 12, 10))} of gains, under that limit. Units held a year or less are taxed at 20%."),
        ],
        related=["sip-calculator.html", "rd-calculator.html", "sip-2000-per-month.html", "lumpsum-calculator.html"],
    )


def _p2000():
    p = 2000
    real20 = fv(p, 12, 20) / (1 + INFLATION / 100) ** 20
    real10 = fv(p, 12, 10) / (1 + INFLATION / 100) ** 10
    return dict(
        amount=p, slug="sip-2000-per-month.html", tile="&#8377;2,000 a month, and what it is worth after inflation.",
        title="&#8377;2,000 SIP for 5, 10, 15 and 20 Years: Returns Table and Calculator",
        desc=f"What does a {R}2,000 monthly SIP grow to? See returns for 5, 10, 15 and 20 years at 8% to 14%, what the result is worth after inflation, and a calculator.",
        h1="&#8377;2,000 SIP: returns in 5, 10, 15 and 20 years",
        lead=f"See what {R}2,000 a month could grow to, and what that amount will really buy once you allow for inflation.",
        intro=f"""<p>A {R}2,000 SIP at 12% a year grows to about <strong>{short(fv(p, 12, 10))}</strong> in 10 years and close to <strong>{short(fv(p, 12, 20))}</strong> in 20 years. You put in {inr(p * 120)} and {inr(p * 240)}. That puts a 20-year {R}2,000 SIP within touching distance of {R}20 lakh.</p>
<p>Big future numbers can mislead, though. Prices rise every year, so {R}20 lakh in 20 years will not buy what {R}20 lakh buys today. This page shows both.</p>""",
        sections=[
            ("What the result is worth in today's rupees", f"""<p>If prices rise by {INFLATION}% a year, here is what the 12% values would buy in today's money:</p>
<div class="scroll"><table><thead><tr><th>Years</th><th>Value at 12%</th><th>In today's rupees ({INFLATION}% inflation)</th></tr></thead><tbody>
{''.join(f'<tr><td>{y}</td><td>{inr(fv(p, 12, y))}</td><td>{inr(fv(p, 12, y) / (1 + INFLATION / 100) ** y)}</td></tr>' for y in YEARS)}
</tbody></table></div>
<p>So the 20-year corpus of {short(fv(p, 12, 20))} has the buying power of about {short(real20)} today, and the 10-year one about {short(real10)}. That is still far more than the {inr(p * 240)} you invest, which is the point: a SIP in equity funds has historically been one of the few ordinary ways to stay ahead of inflation. A savings account at 3% to 4% falls behind it.</p>
<p>To keep pace in real terms, raise your SIP as your income rises. Increasing {R}2,000 by 10% each year takes the 20-year value at 12% to about {short(step_fv(p, 10, 12, 20)[0])}.</p>"""),
            ("Two ways to use &#8377;2,000", f"""<p>{R}2,000 is enough to split. A common approach is {R}1,000 in a Nifty 50 index fund and {R}1,000 in a flexi-cap or mid-cap fund, so one part simply follows the market and the other aims a little higher. The total result is the same as the table if both funds average the same return; splitting mainly spreads the risk.</p>
<p>The other use is a goal SIP: one {R}2,000 SIP tagged to one goal, such as a child's school fees or a holiday fund, which makes it easier not to stop it when markets dip.</p>"""),
        ],
        example=(f"Meera and Sunil start a {R}2,000 SIP when their daughter is born, for her college costs in 15 years. They assume 12% a year.", [
            ("Monthly rate (i)", "12% &divide; 12 = 1% = 0.01"),
            ("Instalments (n)", "15 &times; 12 = 180"),
            ("Value", "2,000 &times; [(1.01<sup>180</sup> &minus; 1) &divide; 0.01] &times; 1.01"),
            ("Total invested", inr(p * 180)),
            ("Estimated returns", inr(gain(p, 12, 15))),
            ("<strong>Value after 15 years</strong>", f"<strong>{inr(fv(p, 12, 15))}</strong>")],
            f"In today's money that is about {short(fv(p, 12, 15) / (1 + INFLATION / 100) ** 15)}. College costs in India have often risen faster than general inflation, so they plan to raise the SIP by 10% each year."),
        faqs=[
            (f"What is the return on a {R}2,000 SIP for 10 years?", f"About {inr(fv(p, 12, 10))} at 12% a year, from {inr(p * 120)} invested, so about {inr(gain(p, 12, 10))} of returns. At 10% it is about {inr(fv(p, 10, 10))}."),
            (f"How much will a {R}2,000 SIP give in 20 years?", f"About {inr(fv(p, 12, 20))} at 12% a year, or about {inr(fv(p, 10, 20))} at 10%. Allowing for {INFLATION}% inflation, the 12% figure is worth about {short(real20)} in today's rupees."),
            (f"How long does a {R}2,000 SIP take to reach {R}10 lakh?", f"About {ym(months_to(p, 12, 1e6))} at 12% a year."),
            (f"Should I split {R}2,000 across two funds?", "You can, for example an index fund and a flexi-cap fund. Splitting spreads risk; it does not raise returns by itself. More than two or three funds at this amount usually adds overlap rather than diversity."),
            (f"What if I miss a {R}2,000 SIP instalment?", "Nothing serious. The fund skips that month, and after a few missed instalments in a row (usually three) it may cancel the SIP. Your existing units stay invested. Your bank may charge a fee for the failed auto-debit."),
        ],
        related=["sip-calculator.html", "sip-1000-per-month.html", "sip-5000-per-month.html", "step-up-sip-calculator.html"],
    )


def _p5000():
    p = 5000
    st, st_inv, st_last = step_fv(p, 10, 12, 20)
    g10 = gain(p, 12, 10)
    return dict(
        amount=p, slug="sip-5000-per-month.html", tile="&#8377;5,000 a month, with step-up and tax.",
        title="&#8377;5,000 SIP for 5, 10, 15 and 20 Years: Returns Table and Calculator",
        desc=f"What does a {R}5,000 monthly SIP grow to? Returns for 5, 10, 15 and 20 years at 8% to 14%, the effect of a yearly step-up, and the tax on your gains.",
        h1="&#8377;5,000 SIP: returns in 5, 10, 15 and 20 years",
        lead=f"See what {R}5,000 a month could grow to, how much more a yearly step-up adds, and how the gains are taxed.",
        intro=f"""<p>{R}5,000 is one of the most common SIP amounts for salaried investors. At 12% a year it grows to about <strong>{short(fv(p, 12, 10))}</strong> in 10 years and about <strong>{short(fv(p, 12, 20))}</strong> in 20 years, from {short(p * 120)} and {short(p * 240)} invested.</p>
<p>At this size two things start to matter that hardly matter for smaller SIPs: raising the amount with your salary, and the tax when you finally sell.</p>""",
        sections=[
            ("Flat SIP or step-up SIP?", f"""<p>If you raise the {R}5,000 by 10% every year, in line with a typical increment, the result changes a lot:</p>
<div class="scroll"><table><thead><tr><th>20 years at 12%</th><th>Flat {R}5,000</th><th>10% step-up</th></tr></thead><tbody>
<tr><td>Monthly SIP in year 20</td><td>{inr(p)}</td><td>{inr(st_last)}</td></tr>
<tr><td>Total invested</td><td>{inr(p * 240)}</td><td>{inr(st_inv)}</td></tr>
<tr><td><strong>Final value</strong></td><td><strong>{inr(fv(p, 12, 20))}</strong></td><td><strong>{inr(st)}</strong></td></tr>
</tbody></table></div>
<p>The step-up roughly doubles the final value, close to {R}1 crore, while each year's increase stays small. Most fund houses let you set a yearly top-up when you start the SIP. Try other increases in our <a href="step-up-sip-calculator.html">step-up SIP calculator</a>.</p>"""),
            ("Tax when you sell", f"""<p>Each instalment is a separate purchase. When you sell equity fund units held for more than 12 months, the gain is long-term capital gain: the first {R}1.25 lakh of such gains in a financial year is tax-free, and the rest is taxed at 12.5% plus cess. Units held 12 months or less are short-term, taxed at 20%.</p>
<p>A {R}5,000 SIP at 12% has about {inr(g10)} of gains after 10 years. If you sold everything at once, you would pay roughly {inr((g10 - 125000) * 0.125)} plus cess if all of it were long-term, and a little more in practice because the last year's units are short-term. Selling in parts across two or three financial years, or booking up to {R}1.25 lakh of long-term gains each year and reinvesting, can bring that down. Our <a href="capital-gains-tax-calculator.html">capital gains tax calculator</a> works out the exact figure.</p>"""),
        ],
        example=(f"Anil, 30, invests {R}5,000 a month in a flexi-cap fund for 10 years and assumes 12% a year.", [
            ("Monthly rate (i)", "12% &divide; 12 = 1% = 0.01"),
            ("Instalments (n)", "10 &times; 12 = 120"),
            ("Value", "5,000 &times; [(1.01<sup>120</sup> &minus; 1) &divide; 0.01] &times; 1.01"),
            ("Total invested", inr(p * 120)),
            ("Estimated returns", inr(g10)),
            ("<strong>Value after 10 years</strong>", f"<strong>{inr(fv(p, 12, 10))}</strong>")],
            f"If Anil keeps going to 20 years without changing anything, the value grows to about {short(fv(p, 12, 20))}: the second 10 years add more than three times what the first 10 did."),
        faqs=[
            (f"What will a {R}5,000 SIP give in 10 years?", f"About {inr(fv(p, 12, 10))} at 12% a year, from {inr(p * 120)} invested. At 10% it is about {inr(fv(p, 10, 10))} and at 14% about {inr(fv(p, 14, 10))}."),
            (f"How much will a {R}5,000 SIP be worth in 20 years?", f"About {inr(fv(p, 12, 20))} at 12% a year, from {inr(p * 240)} invested. With a 10% yearly step-up it is about {inr(st)}."),
            (f"How long does a {R}5,000 SIP take to reach {R}1 crore?", f"About {ym(months_to(p, 12, 1e7))} at 12% a year without any increase. With a 10% yearly step-up it takes just over 20 years: about {inr(st)} after 20."),
            (f"Do I pay tax every year on a {R}5,000 SIP?", f"No. Mutual fund gains are taxed only when you sell units. In an equity fund, long-term gains up to {R}1.25 lakh a year are tax-free; dividends, if you choose that option, are taxed at your slab rate in the year you receive them."),
            (f"Is {R}5,000 a month enough for retirement?", f"It depends on your age and expenses. A {R}5,000 SIP for 30 years at 12% could reach about {short(fv(p, 12, 30))}, but your expenses will also be much higher by then. Our <a href=\"retirement-calculator.html\">retirement calculator</a> works out the SIP your own plan needs."),
        ],
        related=["sip-calculator.html", "step-up-sip-calculator.html", "capital-gains-tax-calculator.html", "sip-10000-per-month.html"],
    )


def _p10000():
    p = 10000
    late = fv(p, 12, 15)
    return dict(
        amount=p, slug="sip-10000-per-month.html", tile="&#8377;10,000 a month, the road to &#8377;1 crore.",
        title="&#8377;10,000 SIP for 5, 10, 15 and 20 Years: Returns Table and Calculator",
        desc=f"What does a {R}10,000 monthly SIP grow to? Returns for 5, 10, 15 and 20 years at 8% to 14%, how long it takes to reach {R}1 crore, and the cost of starting late.",
        h1="&#8377;10,000 SIP: returns in 5, 10, 15 and 20 years",
        lead=f"See what {R}10,000 a month could grow to, how long it takes to reach {R}1 crore, and what waiting five years costs.",
        intro=f"""<p>A {R}10,000 SIP at 12% a year grows to about <strong>{short(fv(p, 12, 10))}</strong> in 10 years and about <strong>{short(fv(p, 12, 20))}</strong> in 20 years. In other words, {R}10,000 a month for 20 years at 12% is the classic route to roughly {R}1 crore: you put in {short(p * 240)}, and compounding adds the other {short(gain(p, 12, 20))}.</p>
<p>The 12% is an assumption, not a promise. At 10% the same SIP ends near {short(fv(p, 10, 20))}; at 14%, near {short(fv(p, 14, 20))}. The table below shows the full range.</p>""",
        sections=[
            ("The cost of starting five years late", f"""<p>The single biggest factor in the result is when you start. Compare two people who both invest {R}10,000 a month at 12% and both stop at age 50:</p>
<div class="scroll"><table><thead><tr><th>Starts at</th><th>Years</th><th>Invested</th><th>Value at 50</th></tr></thead><tbody>
<tr><td>30</td><td>20</td><td>{inr(p * 240)}</td><td>{inr(fv(p, 12, 20))}</td></tr>
<tr><td>35</td><td>15</td><td>{inr(p * 180)}</td><td>{inr(late)}</td></tr>
</tbody></table></div>
<p>Waiting five years cuts the investment by a quarter but the final value roughly in half, a loss of about {short(fv(p, 12, 20) - late)}. Going the other way, keeping the SIP for 25 years instead of 20 takes it to about {short(fv(p, 12, 25))}, and 30 years to about {short(fv(p, 12, 30))}.</p>"""),
            ("&#8377;1 crore in 20 years is not what it sounds like", f"""<p>With prices rising {INFLATION}% a year, {R}1 crore in 20 years will buy roughly what {short(1e7 / (1 + INFLATION / 100) ** 20)} buys today. It is a good corpus, but for retirement it may not be enough on its own. Raising the SIP with your income, even by 5% to 10% a year, is the simplest fix.</p>"""),
            ("Splitting &#8377;10,000 across funds", f"""<p>At {R}10,000 it makes sense to spread across two or three funds with different jobs, for example a large-cap or Nifty 50 index fund as the core, a flexi-cap fund, and a smaller amount in a mid-cap or small-cap fund if you can stay invested for 10 years or more. Avoid five or six funds: they tend to hold the same shares and are harder to review. Rebalance once a year if one part has grown well beyond its share.</p>"""),
        ],
        example=(f"Kiran, 30, starts a {R}10,000 SIP in an index fund and plans to keep it until 50, assuming 12% a year.", [
            ("Monthly rate (i)", "12% &divide; 12 = 1% = 0.01"),
            ("Instalments (n)", "20 &times; 12 = 240"),
            ("Value", "10,000 &times; [(1.01<sup>240</sup> &minus; 1) &divide; 0.01] &times; 1.01"),
            ("Total invested", inr(p * 240)),
            ("Estimated returns", inr(gain(p, 12, 20))),
            ("<strong>Value after 20 years</strong>", f"<strong>{inr(fv(p, 12, 20))}</strong>")],
            f"Kiran crosses {R}1 crore one month later, after {ym(months_to(p, 12, 1e7))}. Of the final amount, only about {p * 240 / fv(p, 12, 20) * 100:.0f}% is his own money; the rest is compounding."),
        faqs=[
            (f"How much will a {R}10,000 SIP give in 10 years?", f"About {inr(fv(p, 12, 10))} at 12% a year, from {inr(p * 120)} invested. At 10% it is about {inr(fv(p, 10, 10))} and at 8% about {inr(fv(p, 8, 10))}."),
            (f"How long does a {R}10,000 SIP take to reach {R}1 crore?", f"About {ym(months_to(p, 12, 1e7))} at 12% a year, about {ym(months_to(p, 10, 1e7))} at 10%, and about {ym(months_to(p, 14, 1e7))} at 14%."),
            (f"How much will a {R}10,000 SIP be worth in 15 years?", f"About {inr(fv(p, 12, 15))} at 12% a year, from {inr(p * 180)} invested."),
            (f"Is a {R}10,000 SIP for 5 years a good idea?", f"It can grow to about {inr(fv(p, 12, 5))} at 12%, but 5 years is short for an equity fund: a fall near the end can leave you with less. For a fixed 5-year goal, consider a hybrid fund, or move the money to a safer fund in the last year."),
            (f"Should I invest {R}10,000 as a SIP or as a lumpsum?", f"If the money comes from your monthly salary, a SIP is the natural fit. If you already have a large amount, investing it at once usually ends higher when markets rise, while spreading it out lowers the risk of buying just before a fall. Compare both with our <a href=\"lumpsum-calculator.html\">lumpsum calculator</a>."),
        ],
        related=["sip-calculator.html", "sip-5000-per-month.html", "retirement-calculator.html", "lumpsum-calculator.html"],
    )


SIP_PAGES = [_p500(), _p1000(), _p2000(), _p5000(), _p10000()]
