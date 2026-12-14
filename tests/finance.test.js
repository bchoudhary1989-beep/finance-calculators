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
