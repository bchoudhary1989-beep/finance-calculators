/* Works out every figure quoted in the guides, using the same tested maths as the calculators.
 * Writes tools/guide_numbers.json, which tools/guides.py reads. Run after changing js/finance.js:
 *     node tools/guide_numbers.js
 * tests/guides.test.js fails if the JSON is out of date.
 */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const F = require('../js/finance.js');

const CESS = 1.04;

// ---------------------------------------------------------------- Repo rate and home loans
// Months to repay a balance when the EMI is held fixed. Infinity if the EMI does not cover the interest.
function monthsAtEmi(balance, ratePct, emi) {
  const r = ratePct / 1200;
  return emi <= balance * r ? Infinity : -Math.log(1 - balance * r / emi) / Math.log(1 + r);
}
function repo() {
  const P = 5000000, before = 7.75, after = 8.5;
  const byYears = [5, 10, 15, 20, 25].map((y) => {
    const n = y * 12, e0 = F.emiAmount(P, before, n), e1 = F.emiAmount(P, after, n), m = monthsAtEmi(P, after, e0);
    // Balance the old EMI can clear in the same time at the new rate; the rest is the prepayment that cancels the rise.
    const r = after / 1200, canCarry = e0 * (1 - Math.pow(1 + r, -n)) / r;
    const int0 = e0 * n - P;
    return { years: y, emi0: e0, emi1: e1, rise: e1 - e0, risePct: (e1 / e0 - 1) * 100, extraMonths: Math.ceil(m) - n,
             interest0: int0, interestEmi: e1 * n - P, interestTenure: e0 * m - P, prepay: P - canCarry };
  });
  return { balance: P, before, after, byYears };
}

// ---------------------------------------------------------------- Deductions at which the old regime wins
function breakEven(salary) {
  const nw = F.incomeTax({ salary }).newRegime.total;
  const old = (d) => F.incomeTax({ salary, dother: d }).oldRegime.total;
  let lo = 0, hi = salary;
  if (old(0) <= nw) return { salary, newTax: nw, oldNoDeductions: old(0), deductions: 0 };
  for (let k = 0; k < 60; k++) { const mid = (lo + hi) / 2; if (old(mid) > nw) lo = mid; else hi = mid; }
  return { salary, newTax: nw, oldNoDeductions: old(0), deductions: Math.ceil(hi / 1000) * 1000 };
}
function regimes() {
  const table = [10, 12.75, 15, 18, 20, 24, 25, 30, 40, 50].map((l) => breakEven(l * 1e5));
  // Three households on the same ₹20 lakh salary.
  const S = 2000000;
  const cases = {
    basic: { d80c: 150000, d80d: 25000 },
    renter: { d80c: 150000, d80d: 25000, hra: 300000 },
    owner: { d80c: 150000, d80d: 25000, hra: 300000, hli: 200000, dother: 50000 }
  };
  const people = {};
  Object.keys(cases).forEach((k) => {
    const t = F.incomeTax(Object.assign({ salary: S }, cases[k]));
    people[k] = { total: Object.values(cases[k]).reduce((a, b) => a + b, 0), old: t.oldRegime.total, new: t.newRegime.total };
  });
  return { table, people };
}

// ---------------------------------------------------------------- Prepay the loan or invest
// ₹50 lakh at 8.5% for 20 years, with ₹5 lakh spare after year 1. Compare wealth at the end of year 20:
//   prepay: loan ends early, then the EMI is invested for the months left
//   invest: ₹5 lakh is invested for the 19 years left and the loan runs its full course
function prepayVsInvest() {
  const P = 5000000, rate = 8.5, n = 240, lump = 500000, at = 12;
  const base = F.loan(P, rate, n), pre = F.loan(P, rate, n, { lump, lumpMonth: at, mode: 'tenure' });
  const free = n - pre.months;
  // The last EMI after a prepayment is a part EMI. What is left of it is invested too, for the free months.
  const lastPaid = pre.total - lump - base.emi * (pre.months - 1);
  const spare = base.emi - lastPaid;
  const ltcg = 0.125 * CESS;
  const run = (ret) => {
    const i = Math.pow(1 + ret / 100, 1 / 12) - 1;
    const a = spare * Math.pow(1 + i, free) + base.emi * (Math.pow(1 + i, free) - 1) / i, aIn = spare + base.emi * free;
    const b = lump * Math.pow(1 + i, n - at);
    const tax = (v, c) => v - Math.max(v - c, 0) * ltcg;
    return { ret, prepay: tax(a, aIn), invest: tax(b, lump) };
  };
  const rows = [6, 8, 9, 10, 11, 12].map(run);
  let lo = 5, hi = 15;
  for (let k = 0; k < 60; k++) { const mid = (lo + hi) / 2, x = run(mid); if (x.invest < x.prepay) lo = mid; else hi = mid; }
  // FD return, before tax, that equals an 8.5% loan (monthly rests) at each slab.
  const eff = (Math.pow(1 + rate / 1200, 12) - 1) * 100;
  const fd = [5, 20, 30].map((s) => ({ slab: s, need: eff / (1 - s / 100 * CESS) }));
  // The same ₹5 lakh paid at different points of the loan.
  const timing = [1, 3, 5, 10, 15].map((y) => {
    const p = F.loan(P, rate, n, { lump, lumpMonth: y * 12, mode: 'tenure' });
    return { year: y, saved: base.interest - p.interest, months: n - p.months };
  });
  return { emi: base.emi, months: pre.months, free, saved: base.interest - pre.interest, rows, breakEven: hi, effective: eff, fd, timing };
}

// ---------------------------------------------------------------- What F&O trading costs
function fo() {
  const C = (segment, buy, sell, qty) => F.tradeCharges({ segment, buy, sell, qty, brokerageMax: 20, brokeragePct: segment === 'options' ? 0 : 0.03 });
  const trades = [
    { name: 'opt50', c: C('options', 50, 50, 65), qty: 65 },
    { name: 'opt100', c: C('options', 100, 100, 65), qty: 65 },
    { name: 'opt200', c: C('options', 200, 200, 65), qty: 65 },
    { name: 'opt200x5', c: C('options', 200, 200, 325), qty: 325 },
    { name: 'fut', c: C('futures', 25800, 25800, 65), qty: 65 }
  ].map((t) => ({ name: t.name, total: t.c.total, points: t.c.total / t.qty, brokerage: t.c.brokerage, stt: t.c.stt,
                  txn: t.c.txn, gst: t.c.gst, sebi: t.c.sebi, stamp: t.c.stamp }));
  const one = C('options', 100, 100, 65).total;
  const freq = [1, 3, 5, 10].map((d) => ({ perDay: d, month: one * d * 20, year: one * d * 245 }));
  // Win rate needed for a 10-point target and 10-point stop on a ₹100 premium, one lot.
  const win = [5, 10, 20].map((pts) => {
    const g = C('options', 100, 100 + pts, 65).net, l = -C('options', 100, 100 - pts, 65).net;
    return { pts, gain: g, loss: l, need: l / (l + g) * 100 };
  });
  return { trades, one, freq, win };
}

// ---------------------------------------------------------------- Real return after tax and inflation
function real() {
  const nowInf = 6.17, avgInf = [4.91, 4.95, 3.33, 3.94, 3.73, 6.62, 5.13, 6.70, 5.65, 4.95, 2.40];
  const idx = avgInf.reduce((a, b) => a * (1 + b / 100), 1), avg = (Math.pow(idx, 1 / avgInf.length) - 1) * 100;
  const items = [['savings', 2.5, 1], ['fd', 7, 1], ['scss', 8.2, 1], ['nsc', 7.7, 1], ['ppf', 7.1, 0], ['ssy', 8.2, 0]];
  const table = items.map(([key, rate, taxed]) => ({
    key, rate, cells: [0, 5, 20, 30].map((s) => {
      const net = rate * (1 - (taxed ? s / 100 * CESS : 0));
      return { slab: s, net, realNow: ((1 + net / 100) / (1 + nowInf / 100) - 1) * 100, realAvg: ((1 + net / 100) / (1 + avg / 100) - 1) * 100 };
    })
  }));
  const need = [0, 5, 20, 30].map((s) => ({ slab: s, now: nowInf / (1 - s / 100 * CESS), avg: avg / (1 - s / 100 * CESS) }));
  // ₹10 lakh FD at 7% for 10 years in the 30% slab, in today's rupees.
  const net = 7 * (1 - 0.3 * CESS), v = 1000000 * Math.pow(1 + net / 100, 10);
  return { nowInf, avg, index: idx, table, need, tenYears: { value: v, realAvg: v / Math.pow(1 + avg / 100, 10), realNow: v / Math.pow(1 + nowInf / 100, 10) } };
}

// ---------------------------------------------------------------- SIP returns by amount
function sipTable() {
  const amounts = [500, 1000, 2000, 5000, 10000], years = [5, 10, 15, 20], rates = [8, 10, 12, 14];
  const months = (p, rate, target) => { let b = 0, m = 0; const i = rate / 1200; while (b < target) { b = (b + p) * (1 + i); m++; } return m; };
  return {
    amounts, years, rates,
    grid: amounts.map((a) => ({ amount: a, rows: years.map((y) => ({ years: y, invested: a * 12 * y, values: rates.map((q) => F.sip(a, q, y).value) })) })),
    milestones: [1e5, 5e5, 1e6, 2.5e6, 5e6, 1e7].map((t) => ({ target: t, months: amounts.map((a) => months(a, 12, t)) })),
    stepUp: amounts.map((a) => { const s = F.stepUpSip(a, 10, 12, 20); return { amount: a, flat: s.flat.value, step: s.value, invested: s.invested, last: s.lastMonthly }; }),
    rd: [5, 10].map((y) => ({ years: y, invested: 12000 * y, rd: F.rd(1000, 6.7, y * 12).value, sip8: F.sip(1000, 8, y).value, sip12: F.sip(1000, 12, y).value })),
    late: [30, 35, 40].map((age) => ({ age, years: 50 - age, invested: 120000 * (50 - age), value: F.sip(10000, 12, 50 - age).value })),
    real: years.map((y) => ({ years: y, value: F.sip(5000, 12, y).value, today: F.sip(5000, 12, y).value / Math.pow(1.06, y) })),
    tax10: (() => { const s = F.sip(5000, 12, 10); return { gain: s.gain, tax: (s.gain - 125000) * 0.125 * CESS }; })()
  };
}

const numbers = { repo: repo(), regimes: regimes(), prepay: prepayVsInvest(), fo: fo(), real: real(), sip: sipTable() };
module.exports = numbers;
if (require.main === module) {
  fs.writeFileSync(path.join(__dirname, 'guide_numbers.json'), JSON.stringify(numbers, null, 1) + '\n');
  console.log('Wrote tools/guide_numbers.json');
}
