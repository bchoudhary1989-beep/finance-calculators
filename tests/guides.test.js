'use strict';
// The figures quoted in the guides must match the tested maths in js/finance.js.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const F = require('../js/finance.js');
const fresh = require('../tools/guide_numbers.js');
const saved = JSON.parse(fs.readFileSync(path.join(__dirname, '../tools/guide_numbers.json'), 'utf8'));

test('guide_numbers.json is up to date (run: node tools/guide_numbers.js)', () => {
  assert.deepStrictEqual(saved, JSON.parse(JSON.stringify(fresh)));
});

test('Tax regimes: old and new tax are equal at the break-even, give or take the rounding', () => {
  for (const x of fresh.regimes.table) {
    const old = F.incomeTax({ salary: x.salary, dother: x.deductions }).oldRegime.total;
    assert.ok(old <= x.newTax, `${x.salary}: old regime should win at ${x.deductions}`);
    assert.ok(F.incomeTax({ salary: x.salary, dother: x.deductions - 1000 }).oldRegime.total > x.newTax);
  }
});

test('Repo rate: extra months at the old EMI clear the loan, and one month less does not', () => {
  const { balance, after, byYears } = fresh.repo;
  for (const y of byYears) {
    const left = (n) => { let b = balance; for (let k = 0; k < n; k++) b = b * (1 + after / 1200) - y.emi0; return b; };
    const n = y.years * 12 + y.extraMonths;
    assert.ok(left(n) <= 0 && left(n - 1) > 0, `${y.years} years`);
    // The prepayment brings the EMI at the new rate back to the old EMI.
    assert.ok(Math.abs(F.emiAmount(balance - y.prepay, after, y.years * 12) - y.emi0) < 0.01);
  }
});

test('Prepay or invest: the two choices are level at the break-even return', () => {
  const near = fresh.prepay.rows.filter((x) => x.ret < fresh.prepay.breakEven).every((x) => x.prepay > x.invest);
  const far = fresh.prepay.rows.filter((x) => x.ret > fresh.prepay.breakEven).every((x) => x.invest > x.prepay);
  assert.ok(near && far);
});

test('combined SIP pages redirect to the guide', () => {
  const rules = fs.readFileSync(path.join(__dirname, '../_redirects'), 'utf8');
  for (const a of [500, 1000, 2000, 5000, 10000]) assert.ok(rules.includes(`/sip-${a}-per-month /sip-returns-table#sip-${a} 301`));
});
