"""Content of the guides (articles). tools/build.py turns each entry into a page.

Every figure comes from tools/guide_numbers.json, which tools/guide_numbers.js works out with the same tested
maths as the calculators. Do not type a calculated figure by hand: add it to guide_numbers.js instead.

A guide should answer one real question with something a reader cannot get from the calculator page alone:
a comparison, a break-even, or a rule explained with checked sources. Do not add near-copies of a page
that differ only in an amount or a city.
"""
import json
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guide_numbers.json"), encoding="utf-8") as _f:
    N = json.load(_f)

R = "&#8377;"


def inr(n):
    """Rupees in Indian digit grouping, e.g. 1234567 -> &#8377;12,34,567."""
    s = str(int(abs(n) + 0.5))
    if len(s) > 3:
        head, s = s[:-3], s[-3:]
        while head:
            head, s = head[:-2], head[-2:] + "," + s
    return ("&minus;" if n < 0 else "") + R + s


def short(n):
    """Rough amount in lakh or crore, e.g. &#8377;23.2 lakh."""
    if n >= 1e7:
        return f"{R}{n / 1e7:.2f} crore"
    if n >= 1e5:
        return f"{R}{n / 1e5:.1f} lakh"
    return inr(n)


def cell(n):
    """Short form for wide tables on phones: L is lakh, Cr is crore."""
    return f"{R}{n / 1e7:.2f} Cr" if n >= 1e7 else f"{R}{n / 1e5:.2f} L" if n >= 1e5 else inr(n)


def ym(months):
    y, m = divmod(months, 12)
    parts = ([f"{y} year{'s' if y != 1 else ''}"] if y else []) + ([f"{m} month{'s' if m != 1 else ''}"] if m else [])
    return " ".join(parts)


def pct(v, d=1):
    return ("&minus;" if round(v, d) < 0 else "") + f"{abs(v):.{d}f}%"


def table(head, rows, cls="", hi=None):
    th = "".join(f"<th>{h}</th>" for h in head)
    body = "".join("<tr>" + "".join(f'<td{" class=hi" if hi == k else ""}>{c}</td>' for k, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="scroll"><table{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def bars(title, labels, series, fmt, legend=None):
    """Static grouped bar chart. series is a list of lists; fmt turns a value into a label."""
    W, H, T, B, L = 640, 280, 26, 30, 10
    top = max(max(s) for s in series) * 1.05
    step = (W - 2 * L) / len(labels)
    bw = step * (.6 if len(series) == 1 else .4)
    out = [f'<g class="grid"><line x1="{L}" x2="{W - L}" y1="{H - B}" y2="{H - B}"/></g>']
    for k, lab in enumerate(labels):
        x0 = L + step * k + (step - bw * len(series)) / 2
        for j, s in enumerate(series):
            h = (H - T - B) * s[k] / top
            x = x0 + bw * j
            out.append(f'<rect class="s{j + 1}" x="{x:.1f}" y="{H - B - h:.1f}" width="{bw - 3:.1f}" height="{h:.1f}"/>'
                       f'<text class="v" x="{x + bw / 2:.1f}" y="{H - B - h - 7:.1f}" text-anchor="middle">{fmt(s[k])}</text>')
        out.append(f'<text x="{L + step * (k + .5):.1f}" y="{H - 8}" text-anchor="middle">{lab}</text>')
    leg = "".join(f'<span><i class="k{j}"></i>{name}</span>' for j, name in enumerate(legend or [], 1))
    return (f'<figure class="card chart"><figcaption><strong>{title}</strong></figcaption>'
            f'{f"<div class={chr(34)}legend{chr(34)}>{leg}</div>" if leg else ""}'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{title}">{"".join(out)}</svg></figure>')


# Sources used in more than one place
RBI_REPO = ("RBI policy of 4 December 2026, repo rate raised to 6% (report by TaxGuru)", "https://taxguru.in/rbi/rbi-raises-repo-rate-6-percent-december-2026-mpc-meeting.html")
RBI_RESET = ("RBI: Reset of floating interest rate on EMI-based personal loans", "https://www.rbi.org.in/scripts/NotificationUser.aspx?Id=12529&amp;Mode=0")
CPI_NOW = ("Press Information Bureau: Consumer Price Index for November 2026", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2349348&amp;reg=48&amp;lang=2")
CPI_PAST = ("World Bank yearly inflation for India, on FRED", "https://fred.stlouisfed.org/data/FPCPITOTLZGIND")
SEBI_FO = ("SEBI study of individual traders in equity derivatives, July 2025 (PDF)", "https://www.sebi.gov.in/sebi_data/attachdocs/jul-2025/1751900271726.pdf")
SMALL_SAV = ("Business Today: small savings rates for October to December 2026", "https://www.businesstoday.in/personal-finance/story/small-savings-scheme-interest-rates-unchanged-for-q3-fy27-check-ppf-scss-ssy-rates-558892-2026-09-30")
LABOUR_FAQ = ("Ministry of Labour: FAQs on the labour codes (PDF)", "https://www.labour.gov.in/static/uploads/2026/11/da640b1558a315e81e22ce5ac12f463f.pdf")
FORM121 = ("Simple Tax India: who can file Form 121 in 2026-27", "https://www.simpletaxindia.net/2026/12/form-121-replaces-form-15g-and-15h-who.html")


# ================================================================ 1. Repo rate and EMI
def _repo():
    d = N["repo"]
    y = {r["years"]: r for r in d["byYears"]}
    a, b = y[20], y[5]
    return dict(
        slug="repo-rate-hike-home-loan-emi.html", cat="loans", icon="&#127968;",
        name="Repo rate at 6%: what it does to your EMI",
        tile="Higher EMI or longer loan? What the 2026 rate rise costs, by years left.",
        title="Repo Rate Hike to 6%: What Happens to Your Home Loan EMI",
        desc="The RBI raised the repo rate from 5.25% to 6% in late 2026. See how much a home loan EMI goes up, how many years a loan can stretch, and how to choose.",
        h1="Repo rate at 6%: what happens to your home loan EMI",
        lead="The RBI raised the repo rate twice in the last quarter of 2026. If your home loan is on a floating rate, you now have a choice to make, and doing nothing is usually the costly one.",
        points=[
            "The repo rate went from 5.25% to 5.50% in October 2026 and to 6.00% on 4 December 2026, a rise of 0.75 percentage points.",
            f"On {R}50 lakh with 20 years left, going from {d['before']}% to {d['after']}% adds about {inr(a['rise'])} to the EMI.",
            f"If the bank keeps your EMI the same instead, the loan runs {ym(a['extraMonths'])} longer and costs far more interest.",
            "The more years you have left, the more a rate rise hurts. With five years left it barely matters."],
        body=f"""
<h2>What changed</h2>
<p>The repo rate is the rate at which the RBI lends to banks. Most floating-rate home loans given by banks since October 2019 are tied to an outside benchmark, usually the repo rate itself. Your rate is that benchmark plus a margin fixed by the bank. When the repo rate moves, the bank must pass the change on at your next reset date, and resets have to happen at least once every three months.</p>
<p>So the December rise may not show in your loan yet. Look for a message from your bank between December and March. Loans from housing finance companies, and older bank loans linked to MCLR or base rate, follow the lender's own benchmark and can move later or by a different amount.</p>

<h2>What 0.75 points does to a {R}50 lakh balance</h2>
<p>The table takes a balance of {R}50 lakh and moves the rate from {d['before']}% to {d['after']}%. Find the row closest to the years left on your loan. For a {R}25 lakh balance, halve the rupee figures; the extra months stay the same.</p>
{table(["Years left", "Old EMI", "New EMI", "Rise a month", "Or: same EMI, loan longer by"],
       [[r["years"], inr(r["emi0"]), inr(r["emi1"]), inr(r["rise"]), ym(r["extraMonths"])] for r in d["byYears"]])}
<p>Look at the last column. A person with 5 years left would finish {ym(b['extraMonths'])} late. A person with 25 years left would be paying for {ym(y[25]['extraMonths'])} more. The reason is that early in a long loan nearly all of the EMI is interest. When interest goes up and the EMI does not, there is very little left to reduce the loan.</p>

<h2>Higher EMI or longer loan?</h2>
<p>RBI rules say the bank must tell you about the change and let you choose: a higher EMI, a longer loan, or a mix of both. You can also prepay part of the loan at any time. Many banks simply extend the loan unless you ask, because the monthly debit does not change and few people complain.</p>
<p>Here is the total interest from today under each choice, on the same {R}50 lakh:</p>
{bars("Total interest still to pay, by years left (₹ lakh)", [f"{r['years']} years" for r in d["byYears"]],
      [[r["interestEmi"] / 1e5 for r in d["byYears"]], [r["interestTenure"] / 1e5 for r in d["byYears"]]], lambda v: f"{v:.0f}", ["Raise the EMI", "Extend the loan"])}
<p>With 20 years left, raising the EMI by {inr(a['rise'])} a month saves about {short(a['interestTenure'] - a['interestEmi'])} of interest compared with extending the loan. <strong>If you can afford the higher EMI, ask for it.</strong> Extending makes sense when the monthly budget is truly tight, and even then you can go back to a higher EMI later.</p>
<p>There is also a limit on extending. The bank must make sure the longer loan does not lead to a balance that grows instead of shrinking, and most lenders will not run a loan past your retirement age. If either limit is near, the EMI has to go up.</p>

<h2>A third choice: prepay to cancel the rise</h2>
<p>If you have some savings, a one-time prepayment can bring the EMI back to the old figure without a longer loan. On our example this is the amount that cancels the full 0.75-point rise:</p>
{table(["Years left", "Prepayment that keeps the old EMI and the old end date"], [[r["years"], inr(r["prepay"])] for r in d["byYears"]])}
<p>Banks and housing finance companies cannot charge individuals for prepaying a floating-rate home loan. Keep your emergency fund out of this; a lower EMI is no help if you have to take a personal loan for a hospital bill. To see the effect of your own amount, use the <a href="loan-prepayment-calculator.html">loan prepayment calculator</a>.</p>

<h2>Should you move to a fixed rate?</h2>
<p>Banks may offer a switch to a fixed rate at a reset, but they do not have to. Before you take it, check three things: the fee for switching, how long the rate is really fixed (often only two to five years), and the charge for prepaying a fixed-rate loan, which is allowed. A fixed rate is usually higher than the floating rate on the day you switch. You gain only if rates keep rising by more than that gap.</p>

<h2>What to do this month</h2>
<ol>
<li>Open your latest loan statement. Banks must give one every quarter showing the rate, EMI, and the number of EMIs left.</li>
<li>Compare the number of EMIs left with the previous statement. If it went up, your loan has been extended.</li>
<li>Check the rate your bank offers new customers. If yours is higher by 0.25 points or more, ask for a rate conversion. There is usually a small fee.</li>
<li>Put your balance and years left into the <a href="home-loan-emi-calculator.html">home loan EMI calculator</a> with the new rate, then ask the bank in writing to raise the EMI to that figure.</li>
</ol>
<h2>How we worked this out</h2>
<p>All EMIs use the standard reducing-balance formula. The {d['before']}% and {d['after']}% rates are examples, chosen because they are {d['after'] - d['before']} points apart, the same as the rise in the repo rate. Your own rate depends on your lender and credit score. "Loan longer by" is rounded up to the next full month.</p>
""",
        sources=[RBI_REPO, RBI_RESET, ("The Fixed Income: how the repo rate moved between October and December 2026", "https://www.thefixedincome.com/blog/rbi-monetary-policy-repo-rate-rises-to-6-what-changed-between-october-and-december-2026/")],
        related=["home-loan-emi-calculator.html", "loan-prepayment-calculator.html", "car-personal-loan-emi-calculator.html"])


# ================================================================ 2. Old vs new regime break-even
def _regime():
    d = N["regimes"]
    t = {r["salary"]: r for r in d["table"]}
    p = d["people"]
    lakh = lambda v: f"{R}{v / 1e5:g} lakh"  # noqa: E731
    return dict(
        slug="old-vs-new-tax-regime-break-even.html", cat="tax", icon="&#129534;",
        name="Old or new tax regime: the break-even",
        tile="How much you must claim, at each salary, before the old regime wins.",
        title="Old vs New Tax Regime FY 2026-27: Break-even Deductions by Salary",
        desc="How much must you claim in 80C, HRA and home loan interest before the old tax regime beats the new one? A break-even table for salaries from ₹10 lakh to ₹50 lakh.",
        h1="Old or new tax regime: how much must you claim before the old one wins?",
        lead="Forget long lists of pros and cons. At any salary there is one number that settles it: the total deductions at which both regimes cost the same.",
        points=[
            f"At a {R}15 lakh salary the old regime wins only if you claim more than about {lakh(t[1500000]['deductions'])}.",
            f"At {R}20 lakh the figure is about {lakh(t[2000000]['deductions'])}, and from {R}25 lakh upward it stays at {lakh(t[2500000]['deductions'])}.",
            f"80C and health insurance together come to about {R}1.75 lakh. On their own they are never enough at these salaries.",
            "In practice the old regime needs a large HRA claim, a home loan, or both."],
        body=f"""
<h2>The break-even table</h2>
<p>This is for a salaried person below 60 in FY 2026-27, with no other income. "Deductions needed" means everything you claim under the old regime <em>apart from</em> the standard deduction, which is already counted: {R}75,000 in the new regime and {R}50,000 in the old.</p>
{table(["Salary", "Tax in new regime", "Old regime with no claims", "Deductions needed to break even"],
       [[lakh(r["salary"]), inr(r["newTax"]), inr(r["oldNoDeductions"]), f"<strong>{lakh(r['deductions'])}</strong>"] for r in d["table"]], hi=3)}
<p>If your claims are above the last column, the old regime saves you money. If they are below, take the new one.</p>
{bars("Deductions needed for the old regime to win (₹ lakh)", [f"₹{r['salary'] / 1e5:g}L" for r in d["table"]], [[r["deductions"] / 1e5 for r in d["table"]]], lambda v: f"{v:.1f}")}

<h2>Why the number jumps around</h2>
<p><strong>Up to {R}12.75 lakh</strong> the new regime tax is zero. The old regime can only match that if your taxable income comes down to {R}5 lakh, so the target rises rupee for rupee with your salary. At {R}12.75 lakh you would need {lakh(t[1275000]['deductions'])} of claims just to draw level at zero.</p>
<p><strong>Just above that</strong> the target drops, because the new regime starts charging tax. At {R}15 lakh it is {lakh(t[1500000]['deductions'])}.</p>
<p><strong>From about {R}25 lakh</strong> both regimes tax each extra rupee at 30%, so the gap stops changing and the target stays at {lakh(t[2500000]['deductions'])}. A salary of {R}50 lakh needs no more deductions than one of {R}25 lakh.</p>

<h2>Three people on the same {R}20 lakh salary</h2>
<ul>
<li><strong>Asha</strong> owns her house and has no loan. She claims {R}1.5 lakh under 80C and {R}25,000 for health cover.</li>
<li><strong>Imran</strong> pays rent. He claims the same, plus a {R}3 lakh HRA exemption.</li>
<li><strong>Divya</strong> rents in one city and has a home loan in another. She claims all that Imran does, plus {R}2 lakh of loan interest and {R}50,000 for NPS.</li>
</ul>
{table(["Person", "Claims", "Old regime tax", "New regime tax", "Better"], [
    ["Asha", lakh(p["basic"]["total"]), inr(p["basic"]["old"]), inr(p["basic"]["new"]), "New"],
    ["Imran", lakh(p["renter"]["total"]), inr(p["renter"]["old"]), inr(p["renter"]["new"]), "New"],
    ["Divya", lakh(p["owner"]["total"]), inr(p["owner"]["old"]), inr(p["owner"]["new"]), "Old, just"]])}
<p>Imran does many things "right" and is still {inr(p['renter']['old'] - p['renter']['new'])} worse off in the old regime. Divya claims almost everything available and saves only {inr(p['owner']['new'] - p['owner']['old'])}. That is a small reward for the paperwork, and it disappears if one claim is refused.</p>

<h2>What counts towards your total</h2>
{table(["Claim (old regime)", "Most you can claim"], [
    ["80C: EPF, PPF, ELSS, life insurance, home loan principal, tuition fees", f"{R}1,50,000 in all"],
    ["80D: health insurance", f"{R}25,000 for your family, {R}50,000 if the insured are senior citizens; the same again for parents"],
    ["HRA exemption", 'No fixed limit; see the <a href="hra-calculator.html">HRA calculator</a>'],
    ["Home loan interest on a house you live in", f"{R}2,00,000"],
    ["Your own NPS contribution, on top of 80C", f"{R}50,000"]])}
<p>These are the familiar section names. The Income-tax Act, 2025, which applies from 1 April 2026, gives them new numbers, but the limits have not changed. Your employer's NPS contribution is deductible in <em>both</em> regimes, so leave it out of this comparison.</p>

<h2>Two mistakes to avoid</h2>
<p><strong>Buying things to save tax.</strong> If you are {R}2 lakh short of the break-even, a new insurance policy or a five-year deposit will not close the gap. You lock up money and still pay more tax. In the new regime you are free to choose investments on their merits.</p>
<p><strong>Forgetting money you already claim.</strong> EPF is cut from your salary and counts towards 80C. So does the principal part of a home loan EMI. Add these first, before you decide you need to invest more.</p>

<h2>Changing your mind</h2>
<p>The new regime is the default. If you earn a salary and have no business income, you can choose again every year when you file your return, whatever you told your employer in April. That choice must be made in a return filed on time. With business or F&amp;O income, you can leave the new regime but may return to it only once.</p>
<p>Your own figures may include other income, or an age above 60. Put them in the <a href="income-tax-calculator.html">income tax calculator</a>, which shows every step for both regimes.</p>
<h2>How we worked this out</h2>
<p>We ran our tested income tax calculator for each salary and raised the old-regime deductions until the two tax bills matched, including rebate and 4% cess. Results are rounded up to the next {R}1,000. Slabs are those of Budget 2025, which Budget 2026 left unchanged.</p>
""",
        sources=[("Income Tax Department", "https://www.incometax.gov.in/")],
        related=["income-tax-calculator.html", "hra-calculator.html", "nps-calculator.html"])


# ================================================================ 3. Prepay or invest
def _prepay():
    d = N["prepay"]
    r = {x["ret"]: x for x in d["rows"]}
    fd = {x["slab"]: x["need"] for x in d["fd"]}
    return dict(
        slug="prepay-home-loan-or-invest.html", cat="loans", icon="&#9878;&#65039;",
        name="Prepay the home loan or invest?",
        tile="The return your investment must beat, after tax, before investing wins.",
        title="Prepay Home Loan or Invest? The Return You Need to Beat",
        desc="Should spare money go to your home loan or a mutual fund? We compare both to the end of a ₹50 lakh loan, after tax, and find the return at which investing wins.",
        h1="Prepay the home loan or invest the money?",
        lead=f"You have {R}5 lakh to spare and a home loan at 8.5%. We followed both choices to the last month of the loan, after tax, to find where they cross.",
        points=[
            f"For an 8.5% loan, an equity investment must earn about <strong>{d['breakEven']:.1f}% a year</strong> before tax to match prepaying.",
            f"A fixed deposit cannot win. In the 30% slab it would need to pay {fd[30]:.1f}%.",
            f"Prepaying {R}5 lakh after year 1 saves {short(d['saved'])} of interest. The same {R}5 lakh after year 15 saves {short(d['timing'][4]['saved'])}.",
            "The prepayment return is certain. The investment return is not."],
        body=f"""
<h2>The usual comparison is wrong</h2>
<p>Most articles set the interest saved ({short(d['saved'])} in this case) against the growth of the investment, and declare that investing wins. That leaves out half the story. If you prepay, your loan ends early, and from that month the whole EMI is yours to invest. A fair test gives both people the same money in every month and looks at who has more at the end.</p>

<h2>The test</h2>
<p>Both people have a {R}50 lakh loan at 8.5% for 20 years, with an EMI of {inr(d['emi'])}. Both have {R}5 lakh to spare after the first year.</p>
<ul>
<li><strong>Prepay:</strong> Sana puts {R}5 lakh into the loan and keeps the EMI the same. Her loan ends after {ym(d['months'])}, which is {ym(d['free'])} early. She then invests {inr(d['emi'])} every month until year 20.</li>
<li><strong>Invest:</strong> Vikram puts {R}5 lakh into an equity fund and leaves it for 19 years. He pays his loan to the end.</li>
</ul>
<p>At the end of year 20 neither owes anything. This is what each has, after 12.5% long-term capital gains tax plus cess:</p>
{table(["Return on investments", "Sana, who prepaid", "Vikram, who invested", "Ahead"],
       [[f"{x['ret']}%", inr(x["prepay"]), inr(x["invest"]), "Prepay" if x["prepay"] > x["invest"] else "Invest"] for x in d["rows"]])}
<p>They cross at <strong>{d['breakEven']:.1f}% a year</strong>. Below that, prepaying wins. Above it, investing wins, and the gap widens quickly: at 12%, Vikram ends with {short(r[12]['invest'] - r[12]['prepay'])} more.</p>
{bars("Wealth at the end of year 20 (₹ lakh)", [f"{x['ret']}%" for x in d["rows"]], [[x["prepay"] / 1e5 for x in d["rows"]], [x["invest"] / 1e5 for x in d["rows"]]], lambda v: f"{v:.0f}", ["Prepay, then invest the EMI", "Invest the ₹5 lakh"])}

<h2>What the number does not show</h2>
<p>An equity fund may well earn more than {d['breakEven']:.1f}% over 19 years. But Vikram takes the risk that it does not, and he has to hold on through the bad years with a loan still running. Sana's interest saving is certain; only the EMIs she invests in the last four years depend on the market. A sensible person can choose either one. What does not make sense is taking equity risk for an expected gain of 1% or so.</p>

<h2>Why a fixed deposit never wins</h2>
<p>An 8.5% loan, charged monthly, really costs {d['effective']:.2f}% a year. FD interest is taxed at your slab rate, so to match that the deposit would have to pay:</p>
{table(["Your tax slab", "FD rate needed to match an 8.5% loan"], [[f"{x['slab']}%", f"{x['need']:.1f}%"] for x in d["fd"]])}
<p>No large bank pays rates like these on an ordinary deposit. If you hold a big FD <em>and</em> a home loan, beyond the emergency fund you need, you are paying the bank for the privilege. The same holds for a savings account balance.</p>

<h2>When you prepay matters more than how much</h2>
<p>The same {R}5 lakh, paid at different times into the same loan with the EMI unchanged:</p>
{table(["Paid after", "Interest saved", "Loan ends early by"], [[f"Year {x['year']}", inr(x["saved"]), ym(x["months"])] for x in d["timing"]])}
<p>Later in the loan, investing becomes the stronger choice only if you have many years to leave the money alone. With five years of the loan left, the investment also has just five years, which is short for equity.</p>

<h2>A simple order to follow</h2>
<ol>
<li>Clear credit card dues and personal loans first. They cost far more than a home loan.</li>
<li>Keep six months of expenses, including the EMI, where you can reach it.</li>
<li>Take any employer match on NPS or EPF. That is free money.</li>
<li>Then split what is left between the loan and a long-term equity SIP. Half and half is a fair start if you are unsure.</li>
<li>If your loan rate goes above 9%, lean towards the loan. If it falls below 8%, lean towards investing.</li>
</ol>
<p><strong>Old tax regime:</strong> home loan interest up to {R}2 lakh a year is deductible there, which makes the loan cheaper than it looks and lowers the break-even. In the first years of a {R}50 lakh loan your interest is far above {R}2 lakh, so a prepayment usually does not reduce the deduction until later.</p>
<p>Try your own loan in the <a href="loan-prepayment-calculator.html">loan prepayment calculator</a>.</p>
<h2>How we worked this out</h2>
<p>The loan runs month by month with interest on the reducing balance. Investments grow at a steady yearly return, and all gains are taxed at 12.5% plus 4% cess at the end. We left out the {R}1.25 lakh yearly exemption on equity gains, which would help both people a little, and the old-regime deduction.</p>
""",
        sources=[RBI_RESET, RBI_REPO],
        related=["loan-prepayment-calculator.html", "home-loan-emi-calculator.html", "lumpsum-calculator.html"])


# ================================================================ 4. Real return after tax and inflation
def _real():
    d = N["real"]
    names = {"savings": "Savings account", "fd": "Bank FD", "scss": "Senior Citizens Savings Scheme", "nsc": "National Savings Certificate", "ppf": "PPF", "ssy": "Sukanya Samriddhi"}
    need = {x["slab"]: x for x in d["need"]}
    t = d["tenYears"]
    fd = [x for x in d["table"] if x["key"] == "fd"][0]["cells"]
    return dict(
        slug="real-return-after-tax-and-inflation.html", cat="investment", icon="&#128200;",
        name="Is your FD beating inflation?",
        tile="What FDs, PPF and small savings really earn after tax and rising prices.",
        title="Real Return on FD, PPF and Small Savings After Tax and Inflation",
        desc="With inflation at 6.17%, does a 7% FD still grow your money? See the real return on FDs, PPF, SCSS, NSC and SSY after tax, for each income tax slab.",
        h1="Is your FD beating inflation? Real returns after tax",
        lead="A deposit that pays 7% does not make you 7% richer. Tax takes a share, and rising prices take another. This is what is left.",
        points=[
            f"Retail inflation was {d['nowInf']}% in November 2026. Over 2015 to 2025 it averaged {d['avg']:.2f}% a year.",
            f"A 7% FD in the 30% slab earns {fd[3]['net']:.2f}% after tax. At today's inflation that is a real loss of about {abs(fd[3]['realNow']):.1f}% a year.",
            f"To stand still at today's inflation, someone in the 30% slab needs a taxable return of {need[30]['now']:.1f}%.",
            "PPF and Sukanya Samriddhi are tax-free, so they stay ahead of inflation in every slab."],
        body=f"""
<h2>Two things eat your interest</h2>
<p><strong>Tax.</strong> Interest on FDs, recurring deposits, NSC and the Senior Citizens Savings Scheme is added to your income and taxed at your slab rate. In the 30% slab, with cess, you lose 31.2% of it.</p>
<p><strong>Inflation.</strong> If prices rise 6% and your money grows 6%, you can buy exactly what you could buy before. Only the growth above inflation makes you better off. That part is called the real return.</p>
<p>The real return is close to the after-tax rate minus inflation. The exact formula is:</p>
<p class="formula"><strong>Real return = (1 + after-tax rate) &divide; (1 + inflation) &minus; 1</strong></p>

<h2>At today's inflation of {d['nowInf']}%</h2>
{table(["Where the money is", "Rate", "No tax", "5% slab", "20% slab", "30% slab"],
       [[names[x["key"]], f"{x['rate']}%"] + [f'<span class="{"neg" if c["realNow"] < 0 else "pos"}">{pct(c["realNow"])}</span>' for c in x["cells"]] for x in d["table"]])}
<p>Small savings rates are for October to December 2026. The 7% FD and 2.5% savings account are typical examples; put your own bank's rate in the formula. A minus sign means your money buys less each year even though the balance goes up.</p>

<h2>At the average inflation of the last 11 years</h2>
<p>One month's inflation is a poor guide to a ten-year deposit. Yearly inflation in India was as low as 2.4% in 2025 and as high as 6.7% in 2022. Here is the same table at the 2015 to 2025 average of {d['avg']:.2f}%:</p>
{table(["Where the money is", "Rate", "No tax", "5% slab", "20% slab", "30% slab"],
       [[names[x["key"]], f"{x['rate']}%"] + [f'<span class="{"neg" if c["realAvg"] < 0 else "pos"}">{pct(c["realAvg"])}</span>' for c in x["cells"]] for x in d["table"]])}
<p>This is a fairer long-term view. Even so, an FD in the 30% slab only just keeps pace. Put {R}10 lakh in at 7% for ten years and you would have {short(t['value'])} after tax. In today's money that is about {short(t['realAvg'])}: you waited ten years to stay where you were.</p>

<h2>The rate you need just to stand still</h2>
{table(["Tax slab", f"At {d['nowInf']}% inflation", f"At {d['avg']:.2f}% inflation"], [["No tax" if x["slab"] == 0 else f"{x['slab']}%", f"{x['now']:.2f}%", f"{x['avg']:.2f}%"] for x in d["need"]])}
<p>Any taxable deposit paying less than this is losing buying power.</p>

<h2>What to do with this</h2>
<p><strong>Do not dump your FDs.</strong> The job of an emergency fund, or of money you need in two years, is to be there. Losing 1% a year to inflation is a fair price for that. The trouble starts when money meant for 10 or 20 years sits in deposits.</p>
<p><strong>Use the tax-free schemes first for long-term safe money.</strong> PPF takes up to {R}1.5 lakh a year and Sukanya Samriddhi the same for a daughter under 10. Interest on both is tax-free in the old and new regimes, which makes 7.1% from PPF worth as much as a {7.1 / (1 - .312):.1f}% FD to someone in the 30% slab. Compare them with our <a href="ppf-calculator.html">PPF</a> and <a href="ssy-calculator.html">SSY</a> calculators.</p>
<p><strong>Senior citizens in low slabs do better than it seems.</strong> Under the new regime a person with taxable income up to {R}12 lakh pays no tax after the rebate. For them the "No tax" column applies, and the 8.2% Senior Citizens Savings Scheme beats today's inflation by a good margin. To stop the bank deducting tax, eligible people can file Form 121, which replaced Forms 15G and 15H in April 2026.</p>
<p><strong>For goals more than seven years away, own some equity.</strong> It can fall sharply in any one year, but over long periods it has been the main way ordinary savers have grown money faster than prices.</p>

<h2>Your own inflation may be higher</h2>
<p>The official figure is an average basket. Food prices rose {9.04}% in the year to November 2026, while health costs rose about 2.5% and education about 3.9%. A family that spends half its income on food is living with much higher inflation than the headline. Our <a href="inflation-calculator.html">inflation calculator</a> lets you try your own rate.</p>
<h2>How we worked this out</h2>
<p>Tax is taken every year at the slab rate plus 4% cess, and what is left compounds yearly. Surcharge is not included. The average is the compound average of the World Bank's yearly consumer price inflation for India for the 11 years from 2015 to 2025.</p>
""",
        sources=[CPI_NOW, CPI_PAST, SMALL_SAV, FORM121],
        related=["fd-calculator.html", "ppf-calculator.html", "inflation-calculator.html"])


# ================================================================ 5. What F&O trading costs
def _fo():
    d = N["fo"]
    t = {x["name"]: x for x in d["trades"]}
    f = {x["perDay"]: x for x in d["freq"]}
    w = {x["pts"]: x for x in d["win"]}
    names = {"opt50": f"Nifty option, premium {R}50, 1 lot", "opt100": f"Nifty option, premium {R}100, 1 lot", "opt200": f"Nifty option, premium {R}200, 1 lot",
             "opt200x5": f"Nifty option, premium {R}200, 5 lots", "fut": "Nifty futures at 25,800, 1 lot"}
    return dict(
        slug="what-fo-trading-really-costs.html", cat="trading", icon="&#128202;",
        name="What F&amp;O trading really costs",
        tile="Charges in points per trade, and the win rate you need to cover them.",
        title="What F&O Trading Really Costs: Charges per Trade in Points",
        desc="Brokerage, STT and GST on Nifty options and futures after the 2026 STT rise, worked out in points per trade, with the win rate a small trader needs to break even.",
        h1="What F&amp;O trading really costs, in points",
        lead="Traders think in points, but charges come in rupees and paise on a contract note. We turned one into the other, using the rates in force since April 2026.",
        points=[
            f"One lot of a {R}100 Nifty option costs about {inr(d['one'])} to buy and sell, or {t['opt100']['points']:.2f} points.",
            f"One lot of Nifty futures costs about {t['fut']['points']:.0f} points, because STT is charged on the full contract value.",
            f"Five one-lot option trades a day come to about {inr(f[5]['year'])} a year in charges.",
            "SEBI found that 91% of individual F&amp;O traders lost money in FY25."],
        body=f"""
<h2>The cost of one round trip</h2>
<p>Each row is one buy and one sell on NSE at the same price, with a broker that charges {R}20 an order (or 0.03% if lower, on futures). The price does not move, so the whole cost is charges. Nifty's lot size is 65.</p>
{table(["Trade", "Total charges", "In points", "Of which brokerage", "Of which STT"],
       [[names[x["name"]], inr(x["total"]), f"<strong>{x['points']:.2f}</strong>", inr(x["brokerage"]), inr(x["stt"])] for x in d["trades"]], hi=2)}
<p>Three things stand out.</p>
<p><strong>Small option trades pay mostly brokerage.</strong> On one lot at {R}100, {inr(t['opt100']['brokerage'])} of the {inr(t['opt100']['total'])} goes to the broker, plus GST on it. With five lots in one order, the brokerage is shared and the cost falls from {t['opt200']['points']:.2f} to {t['opt200x5']['points']:.2f} points. That is not a reason to trade five lots. It is a reason to take fewer, better trades.</p>
<p><strong>Futures pay mostly STT.</strong> Budget 2026 raised it from 0.02% to 0.05% of the sale value from 1 April 2026. On a contract of about {R}16.8 lakh that alone is {inr(t['fut']['stt'])}. A futures scalper who aims for 10 points a trade now loses money even when right.</p>
<p><strong>These are the costs you can see.</strong> The gap between the buying and selling price is another. In a quiet strike it can be larger than all the charges together.</p>

<h2>Charges by how often you trade</h2>
<p>One lot of a {R}100 option each time, 20 trading days a month and 245 a year:</p>
{table(["Round trips a day", "Charges a month", "Charges a year"], [[x["perDay"], inr(x["month"]), inr(x["year"])] for x in d["freq"]])}
<p>On trading capital of {R}1 lakh, five trades a day means you must earn about {f[5]['year'] / 1000:.0f}% a year just to end where you started. No fund manager would accept that hurdle.</p>
{bars("Yearly charges, one lot a trade (₹ thousand)", [f"{x['perDay']} a day" for x in d["freq"]], [[x["year"] / 1000 for x in d["freq"]]], lambda v: f"{v:.0f}")}

<h2>The win rate you really need</h2>
<p>With an equal target and stop-loss, you would expect to break even by winning half the time. Charges move that line. For one lot bought at {R}100:</p>
{table(["Target and stop", "Net gain if right", "Net loss if wrong", "Wins needed to break even"], [[f"{x['pts']} points", inr(x["gain"]), inr(x["loss"]), f"<strong>{x['need']:.0f}%</strong>"] for x in d["win"]])}
<p>The smaller the target, the heavier the charges. A 5-point scalper must be right {w[5]['need']:.0f}% of the time, before any slippage. Doubling the target to 10 points lowers that to {w[10]['need']:.0f}%.</p>

<h2>What SEBI found</h2>
<p>SEBI studied individual traders in equity derivatives, using data from the largest brokers. All figures are after transaction costs:</p>
{table(["Year", "Traders (lakh)", "Lost money", "Average result per person", "Total loss (₹ crore)"], [
    ["FY22", "42.7", "90.2%", "&minus;&#8377;95,517", "40,824"], ["FY23", "58.4", "91.7%", "&minus;&#8377;1,12,677", "65,747"],
    ["FY24", "86.3", "91.1%", "&minus;&#8377;86,728", "74,812"], ["FY25", "96.0", "91.0%", "&minus;&#8377;1,10,069", "1,05,603"]])}
<p>The share of losing traders hardly moved in four years, through rising and falling markets. Those years came before the April 2026 rise in STT.</p>

<h2>How to lower the cost</h2>
<ol>
<li><strong>Count charges in the plan.</strong> Before a trade, work out the points it costs. If the target is less than ten times that, skip it.</li>
<li><strong>Trade less often.</strong> It is the only saving fully in your hands.</li>
<li><strong>Do not carry in-the-money options to expiry by accident.</strong> Exercised options pay STT of 0.15% on their intrinsic value. Stock options are also settled in shares, so you may have to pay for, or deliver, the full lot.</li>
<li><strong>Use limit orders</strong> in thinly traded strikes, so that the spread does not cost more than the charges.</li>
<li><strong>Keep your contract notes.</strong> F&amp;O income is business income, and brokerage, GST and STT can be deducted from it as expenses.</li>
</ol>
<p>The <a href="brokerage-charges-calculator.html">brokerage and charges calculator</a> gives the exact cost for your own trade and broker, and the <a href="position-size-calculator.html">position size calculator</a> shows how much to risk. If you find that you cannot beat these numbers on paper, that is a cheap way to learn it.</p>
<h2>How we worked this out</h2>
<p>STT: options 0.15% of premium on the sell side, futures 0.05%. NSE transaction charge: 0.03553% of option premium, 0.00183% of futures value. SEBI fee {R}10 a crore, stamp duty 0.003% (options) and 0.002% (futures) on the buy side, and 18% GST on brokerage, exchange and SEBI charges. We last checked these rates on 14 December 2026.</p>
""",
        sources=[SEBI_FO, ("Zerodha: physical delivery of stock F&amp;O", "https://zerodha.com/z-connect/general/physical-delivery-of-stock-fo-their-risks")],
        related=["brokerage-charges-calculator.html", "position-size-calculator.html", "option-profit-loss-calculator.html"])


# ================================================================ 6. SIP returns table
def _sip():
    d = N["sip"]
    blocks = []
    for g in d["grid"]:
        a = g["amount"]
        blocks.append(f'<h3 id="sip-{a}">{inr(a)} a month</h3>\n' + table(
            ["Period", "You put in"] + [f"{q}%" for q in d["rates"]],
            [[f"{r['years']} yrs", cell(r["invested"])] + [cell(v) for v in r["values"]] for r in g["rows"]], cls="matrix", hi=4))
    g = {x["amount"]: {r["years"]: r for r in x["rows"]} for x in d["grid"]}
    step = {x["amount"]: x for x in d["stepUp"]}
    ms = {x["target"]: x["months"] for x in d["milestones"]}
    late = d["late"]
    rd = d["rd"]
    tax = d["tax10"]
    v12 = lambda a, y: g[a][y]["values"][2]  # noqa: E731
    return dict(
        slug="sip-returns-table.html", cat="investment", icon="&#128176;",
        name="SIP returns table: ₹500 to ₹10,000",
        tile="What five common SIP amounts grow to in 5 to 20 years, and what changes the result.",
        title="SIP Returns Table: ₹500 to ₹10,000 a Month for 5 to 20 Years",
        desc="What does a SIP of ₹500, ₹1,000, ₹2,000, ₹5,000 or ₹10,000 a month grow to in 5, 10, 15 and 20 years? Returns at 8% to 14%, time to ₹1 crore, step-up and tax.",
        h1="SIP returns table: &#8377;500 to &#8377;10,000 a month",
        lead="What five common SIP amounts could grow to in 5, 10, 15 and 20 years, and the four things that change the answer more than the choice of fund.",
        points=[
            f"At 12% a year, {R}1,000 a month becomes about {short(v12(1000, 10))} in 10 years and {short(v12(1000, 20))} in 20 years.",
            "The result moves in step with the amount: ten times the SIP gives ten times the value.",
            f"{R}10,000 a month reaches {R}1 crore in {ym(ms[10000000][4])} at 12%. {R}5,000 takes {ym(ms[10000000][3])}.",
            "Raising the SIP by 10% every year roughly doubles the 20-year value."],
        body=f"""
<h2>The tables</h2>
<p>Each table shows the value before tax for a SIP paid at the start of every month. The four percentages are steady yearly returns. Real funds never earn a steady rate, so read the 8% column as a cautious case, 12% as a middle case for equity funds over long periods, and 14% as a good one. L is lakh and Cr is crore.</p>
<div class="chips" aria-label="Jump to an amount">{"".join(f'<a href="#sip-{a}">{inr(a)}</a>' for a in d["amounts"])}</div>
{"".join(blocks)}
<p>For any other amount, rate or period use the <a href="sip-calculator.html">SIP calculator</a>.</p>

<h2>How long to reach a target</h2>
<p>Time needed at 12% a year, if the SIP amount never changes:</p>
{table(["Target"] + [inr(a) for a in d["amounts"]], [[short(x["target"]).replace(".0 lakh", " lakh").replace("1.00 crore", "1 crore")] + [(f"{m // 12}y {m % 12}m") for m in x["months"]] for x in d["milestones"]], cls="matrix")}
<p>Read along the bottom row. Doubling the SIP from {R}5,000 to {R}10,000 does not halve the time to {R}1 crore; it cuts it by about {ym(ms[10000000][3] - ms[10000000][4])}. Starting early does more than starting big.</p>

<h2>1. When you start</h2>
<p>Three people invest {R}10,000 a month at 12% until they turn 50:</p>
{table(["Starts at", "Total invested", "Value at 50"], [[x["age"], inr(x["invested"]), inr(x["value"])] for x in late])}
<p>The person who starts at 35 invests a quarter less than the one who starts at 30, and ends with half as much.</p>

<h2>2. Whether you raise it</h2>
<p>A step-up SIP rises once a year, in line with your salary. With a 10% rise each year for 20 years at 12%:</p>
{table(["Starting SIP", "Never raised", "Raised 10% a year", "SIP in year 20"], [[inr(x["amount"]), inr(x["flat"]), inr(x["step"]), inr(x["last"])] for x in d["stepUp"]])}
<p>The step-up also means you invest more, {short(step[5000]['invested'])} instead of {R}12 lakh on a {R}5,000 start, so this is not free money. But the increase in any one year is small. Try other rates in the <a href="step-up-sip-calculator.html">step-up SIP calculator</a>.</p>

<h2>3. How much is left after inflation</h2>
<p>{R}50 lakh in 20 years will not buy what {R}50 lakh buys now. For a {R}5,000 SIP at 12%, with prices rising 6% a year:</p>
{table(["Period", "Value", "In today's money"], [[f"{x['years']} years", inr(x["value"]), inr(x["today"])] for x in d["real"]])}
<p>When you plan for a goal, start from what it costs today and let the <a href="goal-planner-calculator.html">goal planner</a> add the price rise.</p>

<h2>4. What you compare it with</h2>
<p>For {R}1,000 a month, here is a SIP next to a post office recurring deposit at 6.7%:</p>
{table(["Period", "You put in", "RD at 6.7%", "SIP at 8%", "SIP at 12%"], [[f"{x['years']} years", inr(x["invested"]), inr(x["rd"]), inr(x["sip8"]), inr(x["sip12"])] for x in rd])}
<p>Over five years the middle-case SIP earns about {inr(rd[0]['sip12'] - rd[0]['rd'])} more than the RD. That is a thin reward for the risk of a fall just before you need the money. For goals less than five years away, a deposit is usually the better home. The SIP earns its place over 10 years and more.</p>

<h2>Tax when you sell</h2>
<p>Each instalment has its own holding period. In an equity fund, gains on units held more than 12 months are tax-free up to {R}1.25 lakh a year across all your equity sales, then taxed at 12.5% plus cess. Units sold within 12 months are taxed at 20%.</p>
<p>A {R}5,000 SIP for 10 years at 12% has gains of about {inr(tax['gain'])}. Selling everything in one year would cost roughly {inr(tax['tax'])}. Selling over two or three financial years lets you use the {R}1.25 lakh limit each time. The <a href="capital-gains-tax-calculator.html">capital gains tax calculator</a> has the exact rules.</p>

<h2>Starting small</h2>
<p>A {R}500 SIP will not make you rich: {short(v12(500, 20))} after 20 years at 12%. Its value is the habit, and that you learn how you react when the balance falls while little is at stake. Many funds accept {R}500 a month and some accept less. At this size choose one simple fund rather than several, prefer the direct plan because its yearly cost is lower, and raise the amount each time your income goes up.</p>
<h2>How we worked this out</h2>
<p class="formula"><strong>FV = P &times; [((1 + i)<sup>n</sup> &minus; 1) &divide; i] &times; (1 + i)</strong></p>
<p>P is the monthly amount, i is the yearly return divided by 12 and by 100, and n is the number of months. This is the method most Indian fund houses use in their own calculators. Mutual fund investments are subject to market risks, and none of these returns is guaranteed.</p>
""",
        sources=[SMALL_SAV],
        related=["sip-calculator.html", "step-up-sip-calculator.html", "goal-planner-calculator.html"])


GUIDES = [_repo(), _regime(), _prepay(), _real(), _fo(), _sip()]
