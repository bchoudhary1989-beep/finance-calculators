// Unit tests for js/finance.js against known results.  Run:  node --test tests/
// Expected values match standard bank, AMC and India Post calculators, or closed-form formulas.
const test = require('node:test');
const assert = require('node:assert');
const F = require('../js/finance.js');
const r = Math.round;

test('SIP: ₹5,000 a month, 10 years, 12%', () => {
  const s = F.sip(5000, 12, 10);
  assert.strictEqual(r(s.value), 1161695);
  assert.strictEqual(s.invested, 600000);
  assert.strictEqual(s.yearly.length, 10);
});

test('SIP: ₹10,000 a month, 10 years, 12% (worked example)', () => {
  assert.strictEqual(r(F.sip(10000, 12, 10).value), 2323391);
});

test('Lumpsum: ₹1 lakh, 10 years, 12%', () => {
  assert.strictEqual(r(F.lumpsum(100000, 12, 10).value), 310585);
});

test('Home loan EMI: ₹50 lakh, 8.5%, 20 years', () => {
  const l = F.loan(5000000, 8.5, 240);
  assert.strictEqual(r(l.emi), 43391);
  assert.strictEqual(r(l.interest), 5413879);
  assert.strictEqual(l.months, 240);
  assert.ok(l.yearly[l.yearly.length - 1].balance < 1);
});

test('Car loan EMI: ₹8 lakh, 9%, 60 months', () => {
  assert.strictEqual(r(F.emiAmount(800000, 9, 60)), 16607);
});

test('Zero-rate loan splits the principal evenly', () => {
  assert.strictEqual(F.emiAmount(120000, 0, 12), 10000);
});

test('FD: ₹1 lakh, 7%, 5 years, quarterly', () => {
  const f = F.fd(100000, 7, 5, 4);
  assert.strictEqual(r(f.value), 141478);
  assert.strictEqual(f.effective.toFixed(2), '7.19');
});

test('PPF: ₹1.5 lakh a year, 7.1%, 15 years', () => {
  const p = F.ppf(150000, 7.1, 15);
  assert.strictEqual(r(p.value), 4068209);
  assert.strictEqual(p.invested, 2250000);
});

test('SWP matches the closed-form formula', () => {
  const s = F.swp(1000000, 10000, 8, 10), i = 8 / 1200, n = 120;
  const closed = 1000000 * Math.pow(1 + i, n) - 10000 * (Math.pow(1 + i, n) - 1) / i;
  assert.strictEqual(r(s.value), r(closed));
  assert.strictEqual(s.withdrawn, 1200000);
  assert.strictEqual(s.ranOutMonth, 0);
});

test('SWP reports when the money runs out', () => {
  const s = F.swp(1000000, 50000, 8, 10);
  assert.ok(s.ranOutMonth > 0 && s.ranOutMonth < 24);
  assert.strictEqual(s.value, 0);
});

test('Prepayment: ₹5 lakh after year 1 on ₹50 lakh, 8.5%, 20 years', () => {
  const base = F.loan(5000000, 8.5, 240);
  const t = F.loan(5000000, 8.5, 240, { lump: 500000, lumpMonth: 12, mode: 'tenure' });
  assert.strictEqual(t.months, 192);            // four years shorter
  assert.strictEqual(r(base.interest - t.interest), 1603691);
  const e = F.loan(5000000, 8.5, 240, { lump: 500000, lumpMonth: 12, mode: 'emi' });
  assert.strictEqual(e.months, 240);
  // New EMI equals a fresh 228-month loan on the balance left after the prepayment.
  const balAfter = base.yearly[0].balance - 500000;
  assert.strictEqual(r(e.lastEmi), r(F.emiAmount(balAfter, 8.5, 228)));
});

test('Retirement: corpus is exactly used up by life expectancy', () => {
  const o = { age: 30, retireAge: 60, lifeAge: 85, monthlyExpense: 50000, inflation: 6, preRet: 12, postRet: 7, savings: 500000 };
  const res = F.retirement(o);
  assert.strictEqual(r(res.monthlyAtRetire), r(50000 * Math.pow(1.06, 30)));
  // Saving phase lands on the target corpus.
  assert.ok(Math.abs(res.path[29].value - res.corpus) < 1);
  assert.ok(res.path[res.path.length - 1].value < 1);
});

test('Retirement: inflation equal to return means corpus = years × yearly spend', () => {
  const res = F.retirement({ age: 59, retireAge: 60, lifeAge: 80, monthlyExpense: 10000, inflation: 6, preRet: 6, postRet: 6, savings: 0 });
  assert.strictEqual(r(res.corpus), r(120000 * 1.06 * 20));
});

test('Income tax: ₹15 lakh salary with ₹2.25 lakh deductions (worked example)', () => {
  const t = F.incomeTax({ salary: 1500000, d80c: 150000, d80d: 25000, dother: 50000 });
  assert.strictEqual(t.oldRegime.total, 187200);
  assert.strictEqual(t.newRegime.total, 97500);
});

test('Income tax: ₹12.75 lakh salary is tax-free in the new regime', () => {
  assert.strictEqual(F.incomeTax({ salary: 1275000 }).newRegime.total, 0);
});

test('Income tax: marginal relief just above ₹12 lakh taxable', () => {
  // Taxable ₹12,10,000: tax can't exceed the ₹10,000 above the limit, plus cess.
  const t = F.incomeTax({ salary: 1285000 }).newRegime;
  assert.strictEqual(r(t.total), 10400);
});

test('Income tax: old regime rebate up to ₹5 lakh taxable', () => {
  assert.strictEqual(F.incomeTax({ salary: 550000 }).oldRegime.total, 0);
});

// ---------------------------------------------------------------- Trading and capital gains
test('Option P&L: bull call spread, Nifty lot 65', () => {
  const legs = [{ side: 1, type: 'call', strike: 25000, premium: 220, lots: 1 },
                { side: -1, type: 'call', strike: 25300, premium: 100, lots: 1 }];
  const r = F.optionPnl(legs, 65, [24800, 25120, 25500]);
  assert.strictEqual(r.netPremium, -7800);
  assert.strictEqual(r.maxLoss, -7800);
  assert.strictEqual(r.maxProfit, 11700);
  assert.deepStrictEqual(r.breakevens, [25120]);
  assert.deepStrictEqual(r.points.map(p => p.pnl), [-7800, 0, 11700]);
});

test('Option P&L: short straddle has unlimited loss and two breakevens', () => {
  const legs = [{ side: -1, type: 'call', strike: 25000, premium: 200, lots: 1 },
                { side: -1, type: 'put', strike: 25000, premium: 180, lots: 1 }];
  const r = F.optionPnl(legs, 65, [25000]);
  assert.strictEqual(r.maxProfit, 380 * 65);
  assert.strictEqual(r.maxLoss, -Infinity);
  assert.deepStrictEqual(r.breakevens.map(Math.round), [24620, 25380]);
});

test('Option P&L: long put is bounded and loses only the premium', () => {
  const r = F.optionPnl([{ side: 1, type: 'put', strike: 25000, premium: 150, lots: 2 }], 65, [26000]);
  assert.strictEqual(r.maxLoss, -150 * 130);
  assert.strictEqual(r.maxProfit, (25000 - 150) * 130);   // if the index went to zero
});

test('Charges: intraday ₹1,000 to ₹1,010, 100 shares', () => {
  const c = F.tradeCharges({ segment: 'intraday', buy: 1000, sell: 1010, qty: 100, brokerageMax: 20, brokeragePct: 0.03 });
  assert.strictEqual(c.turnover, 201000);
  assert.strictEqual(c.brokerage, 40);
  assert.strictEqual(+c.stt.toFixed(2), 25.25);
  assert.strictEqual(+c.txn.toFixed(4), 6.1707);
  assert.strictEqual(+c.sebi.toFixed(3), 0.201);
  assert.strictEqual(+c.stamp.toFixed(2), 3);
  assert.strictEqual(+c.gst.toFixed(2), 8.35);
  assert.strictEqual(+c.total.toFixed(2), 82.97);
  assert.strictEqual(+c.net.toFixed(2), 917.03);
});

test('Charges: options STT 0.15% on sell premium, stamp 0.003% on buy premium', () => {
  const c = F.tradeCharges({ segment: 'options', buy: 100, sell: 120, qty: 65, brokerageMax: 20 });
  assert.strictEqual(c.brokerage, 40);
  assert.strictEqual(+c.stt.toFixed(2), 11.7);           // 7,800 × 0.15%
  assert.strictEqual(+c.stamp.toFixed(3), 0.195);        // 6,500 × 0.003%
  assert.strictEqual(+c.txn.toFixed(4), 5.0808);         // 14,300 × 0.03553%
});

test('Charges: delivery STT on both sides, DP charge on sale', () => {
  const c = F.tradeCharges({ segment: 'delivery', buy: 500, sell: 550, qty: 100, brokerageMax: 0, dp: 15.34 });
  assert.strictEqual(+c.stt.toFixed(2), 105);
  assert.strictEqual(+c.stamp.toFixed(2), 7.5);
  assert.strictEqual(c.dp, 15.34);
  assert.strictEqual(c.brokerage, 0);
});

test('Position size: ₹5 lakh capital, 1% risk, entry 500, stop 490', () => {
  const p = F.positionSize(500000, 1, 500, 490, 530, 1);
  assert.strictEqual(p.qty, 500);
  assert.strictEqual(p.value, 250000);
  assert.strictEqual(p.rr, 3);
  assert.strictEqual(p.side, 'long');
});

test('Position size rounds down to whole lots', () => {
  const p = F.positionSize(1000000, 1, 25000, 24900, 0, 65);
  assert.strictEqual(p.qty, 65);   // ₹10,000 ÷ 100 = 100 units, which is one lot of 65
  assert.strictEqual(p.lots, 1);
});

test('F&O margin: futures and option buying', () => {
  const f = F.foMargin({ price: 25000, lotSize: 65, lots: 1, position: 'futures', spanPct: 8, exposurePct: 2 });
  assert.strictEqual(f.contractValue, 1625000);
  assert.strictEqual(f.margin, 162500);
  assert.strictEqual(f.leverage, 10);
  const b = F.foMargin({ price: 25000, lotSize: 65, lots: 2, position: 'buy', premium: 150 });
  assert.strictEqual(b.margin, 19500);
});

test('Capital gains: listed equity long term, ₹2 lakh gain', () => {
  const g = F.capitalGains({ asset: 'equity', buy: 300000, sell: 500000, months: 18 });
  assert.strictEqual(g.longTerm, true);
  assert.strictEqual(g.exemption, 125000);
  assert.strictEqual(g.tax, 9375);
  assert.strictEqual(g.total, 9750);
});

test('Capital gains: listed equity short term at 20%', () => {
  const g = F.capitalGains({ asset: 'equity', buy: 400000, sell: 500000, months: 6 });
  assert.strictEqual(g.longTerm, false);
  assert.strictEqual(g.total, 20800);
});

test('Capital gains: exactly 12 months is still short term', () => {
  assert.strictEqual(F.capitalGains({ asset: 'equity', buy: 1, sell: 2, months: 12 }).longTerm, false);
});

test('Capital gains: property long term at 12.5% with expenses', () => {
  const g = F.capitalGains({ asset: 'property', buy: 4000000, sell: 6000000, months: 60, expenses: 100000 });
  assert.strictEqual(g.taxable, 1900000);
  assert.strictEqual(g.total, 247000);
});

test('Capital gains: debt fund bought after April 2023 is always at slab rate', () => {
  const g = F.capitalGains({ asset: 'debt', buy: 100000, sell: 150000, months: 60, slab: 30 });
  assert.strictEqual(g.longTerm, false);
  assert.strictEqual(g.total, 15600);
});

// ---------------------------------------------------------------- Batch 4
test('RD: ₹5,000 a month, 6.7%, 60 months matches India Post (₹3,56,830)', () => {
  const d = F.rd(5000, 6.7, 60);
  assert.strictEqual(r(d.value), 356829);
  assert.strictEqual(d.invested, 300000);
  assert.strictEqual(d.yearly.length, 5);
  assert.strictEqual(r(d.yearly[4].value), r(d.value));
});

test('RD: ₹10,000 a month, 7%, 12 months (bank calculator)', () => {
  assert.strictEqual(r(F.rd(10000, 7, 12).value), 124621);
});

test('Step-up SIP: 0% step-up equals a plain SIP', () => {
  assert.strictEqual(r(F.stepUpSip(10000, 0, 12, 10).value), r(F.sip(10000, 12, 10).value));
});

test('Step-up SIP: ₹10,000, 10% step-up, 12%, 10 years (worked example)', () => {
  const s = F.stepUpSip(10000, 10, 12, 10);
  assert.strictEqual(r(s.invested), 1912491);
  assert.strictEqual(r(s.value), 3374326);
  assert.strictEqual(r(s.lastMonthly), 23579);
});

test('SSY: ₹1.5 lakh a year at 8.2% (worked example)', () => {
  const s = F.ssy(150000, 8.2, 0, 2026);
  assert.strictEqual(s.invested, 2250000);
  assert.strictEqual(r(s.value), 7182119);
  assert.strictEqual(s.maturityYear, 2047);
  assert.strictEqual(s.yearly[15].deposit, 0);   // no deposits after year 15
});

test('NPS: ₹10,000 a month from 30 to 60 at 10%', () => {
  const n = F.nps({ age: 30, retireAge: 60, monthly: 10000, ratePct: 10, stepPct: 0, lumpPct: 80, annuityPct: 6 });
  assert.strictEqual(n.invested, 3600000);
  assert.strictEqual(r(n.value), r(F.sip(10000, 10, 30).value));
  assert.strictEqual(r(n.lump), r(n.value * 0.8));
  assert.strictEqual(r(n.taxFreeLump), r(n.value * 0.6));
  assert.strictEqual(r(n.pension), r(n.value * 0.2 * 0.06 / 12));
});

test('NPS: lump sum capped at 80%, but a corpus up to ₹8 lakh can be taken in full', () => {
  assert.strictEqual(F.nps({ age: 30, retireAge: 60, monthly: 10000, ratePct: 10, lumpPct: 100, annuityPct: 6 }).lumpPct, 80);
  assert.strictEqual(F.nps({ age: 55, retireAge: 60, monthly: 5000, ratePct: 8, lumpPct: 100, annuityPct: 6 }).lumpPct, 100);
});

test('HRA: least of the three limits (worked example)', () => {
  const h = F.hra({ basic: 600000, da: 0, hraReceived: 300000, rent: 240000, metro: true });
  assert.strictEqual(h.exempt, 180000);   // rent − 10% of salary
  assert.strictEqual(h.taxable, 120000);
  assert.strictEqual(h.limit, 'rent');
  const n = F.hra({ basic: 600000, da: 0, hraReceived: 300000, rent: 400000, metro: false });
  assert.strictEqual(n.exempt, 240000);   // 40% of salary
  assert.strictEqual(n.limit, 'salary');
});

test('SIP returns table guide: known values', () => {
  assert.strictEqual(r(F.sip(500, 12, 20).value), 499574);
  assert.strictEqual(r(F.sip(1000, 12, 5).value), 82486);
  assert.strictEqual(r(F.sip(1000, 8, 5).value), 73967);
  assert.strictEqual(r(F.sip(2000, 10, 15).value), 835849);
  assert.strictEqual(r(F.sip(5000, 14, 20).value), 6581731);
  assert.strictEqual(r(F.sip(10000, 12, 20).value), 9991479);
  assert.strictEqual(r(F.rd(1000, 6.7, 60).value), 71366);
  assert.strictEqual(r(F.stepUpSip(5000, 10, 12, 20).value), 9944358);
});

// ---------------------------------------------------------------- Batch 5
test('Gratuity: 50% wage rule and rounding of service (worked example)', () => {
  const g = F.gratuity({ basic: 50000, allowances: 70000, years: 12, months: 7 });
  assert.strictEqual(g.wages, 60000);
  assert.strictEqual(g.counted, 13);
  assert.strictEqual(r(g.payable), 450000);
});

test('Gratuity: wages match the Labour Ministry example (₹60,000 pay, ₹20,000 basic + DA)', () => {
  const g = F.gratuity({ basic: 20000, allowances: 40000, years: 5, months: 0 });
  assert.strictEqual(g.addBack, 10000);
  assert.strictEqual(g.wages, 30000);
});

test('Gratuity: exactly six months is dropped, seven rounds up', () => {
  assert.strictEqual(F.gratuity({ basic: 26000, years: 5, months: 6 }).counted, 5);
  assert.strictEqual(F.gratuity({ basic: 26000, years: 5, months: 7 }).counted, 6);
});

test('Gratuity: who qualifies, and the ₹20 lakh cap', () => {
  const g = (type, years, months) => F.gratuity({ type, basic: 26000, years, months: months || 0 });
  assert.strictEqual(g('regular', 4, 11).payable, 0);
  assert.strictEqual(g('regular', 5).payable, 75000);
  assert.strictEqual(g('fixed', 0, 11).payable, 0);
  assert.strictEqual(g('fixed', 1).payable, 15000);
  assert.strictEqual(g('death', 2).payable, 30000);
  const big = F.gratuity({ basic: 300000, years: 30 });
  assert.strictEqual(big.payable, 2000000);
  assert.ok(big.capped);
});

test('CAGR: ₹2 lakh to ₹3.5 lakh in 5 years, and the inverse of lumpsum()', () => {
  assert.strictEqual(F.cagr(200000, 350000, 5).cagr.toFixed(2), '11.84');
  assert.strictEqual(F.cagr(100000, F.lumpsum(100000, 9, 7).value, 7).cagr.toFixed(6), '9.000000');
  assert.strictEqual(F.cagr(100000, 80000, 2).cagr.toFixed(1), '-10.6');
  assert.strictEqual(F.cagr(0, 5, 1), null);
});

test('Inflation: ₹1 lakh at 6% for 15 years', () => {
  const v = F.inflation(100000, 6, 15);
  assert.strictEqual(r(v.cost), 239656);
  assert.strictEqual(r(v.buys), 41727);
});

test('Goal: the SIP and the one-time amount both land on the target', () => {
  const o = { costToday: 2500000, inflationPct: 8, years: 15, ratePct: 11, savings: 300000 };
  const g = F.goal(o);
  assert.strictEqual(r(g.target), 7930423);
  assert.strictEqual(r(g.sip), 13904);
  assert.strictEqual(r(F.sip(g.sip, 11, 15).value + g.savingsFV), r(g.target));
  assert.strictEqual(r((g.lumpsum + 300000) * Math.pow(1 + 11 / 1200, 180)), r(g.target));
  const s = F.goal(Object.assign({ stepPct: 10 }, o));
  assert.strictEqual(r(s.sip), 7946);
  assert.strictEqual(r(s.yearly[14].value), r(s.target));
});
