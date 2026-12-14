/* FinCalc maths: pure functions with no DOM access, so they can be unit tested in Node.
 * Every function takes plain numbers (rates in % a year) and returns plain objects.
 * Run the tests with:  node --test tests/
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.FinCalc = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // Monthly SIP, paid at the start of each month (annuity due), monthly compounding at rate/12.
  function sip(monthly, ratePct, years) {
    var i = ratePct / 1200, n = Math.round(years * 12), bal = 0, yearly = [];
    for (var m = 1; m <= n; m++) {
      bal = (bal + monthly) * (1 + i);
      if (m % 12 === 0 || m === n) yearly.push({ year: Math.ceil(m / 12), invested: monthly * m, value: bal });
    }
    var invested = monthly * n;
    return { invested: invested, value: bal, gain: bal - invested, yearly: yearly };
  }

  // One-time investment, compounded once a year.
  function lumpsum(amount, ratePct, years) {
    var r = ratePct / 100, yearly = [];
    for (var y = 1; y <= Math.ceil(years); y++) {
      yearly.push({ year: y, invested: amount, value: amount * Math.pow(1 + r, Math.min(y, years)) });
    }
    var value = amount * Math.pow(1 + r, years);
    return { invested: amount, value: value, gain: value - amount, yearly: yearly };
  }

  function emiAmount(principal, ratePct, months) {
    var r = ratePct / 1200;
    if (!months) return 0;
    if (!r) return principal / months;
    var f = Math.pow(1 + r, months);
    return principal * r * f / (f - 1);
  }

  // Reducing-balance loan. Optional prepayments: { extraMonthly, lump, lumpMonth, mode: 'tenure'|'emi' }.
  function loan(principal, ratePct, months, pre) {
    pre = pre || {};
    var r = ratePct / 1200, emi = emiAmount(principal, ratePct, months);
    var bal = principal, totalInt = 0, totalPrin = 0, yearly = [], yp = 0, yi = 0, ypre = 0, m = 0;
    var curEmi = emi;
    while (bal > 0.005 && m < months) {
      m++;
      var it = bal * r, pr = Math.min(curEmi - it, bal);
      bal -= pr; totalInt += it; yp += pr; yi += it;
      var extra = 0;
      if (pre.extraMonthly) extra += pre.extraMonthly;
      if (pre.lump && m === pre.lumpMonth) extra += pre.lump;
      extra = Math.min(extra, bal);
      if (extra > 0) {
        bal -= extra; ypre += extra;
        // Lower the EMI for the months left, keeping the original end date.
        if (pre.mode === 'emi' && bal > 0.005) curEmi = emiAmount(bal, ratePct, months - m);
      }
      if (m % 12 === 0 || bal <= 0.005 || m === months) {
        yearly.push({ year: Math.ceil(m / 12), principal: yp, interest: yi, prepaid: ypre, balance: Math.max(bal, 0) });
        yp = 0; yi = 0; ypre = 0;
      }
    }
    totalPrin = principal;
    return { emi: emi, lastEmi: curEmi, months: m, interest: totalInt, total: totalPrin + totalInt, yearly: yearly };
  }

  // Fixed deposit, compounded k times a year.
  function fd(amount, ratePct, years, k) {
    var r = ratePct / 100, yearly = [];
    for (var y = 1; y <= Math.ceil(years); y++) {
      yearly.push({ year: y, invested: amount, value: amount * Math.pow(1 + r / k, k * Math.min(y, years)) });
    }
    var value = amount * Math.pow(1 + r / k, k * years);
    return { invested: amount, value: value, gain: value - amount, effective: (Math.pow(1 + r / k, k) - 1) * 100, yearly: yearly };
  }

  // PPF: yearly deposit made by 5 April, interest compounded yearly.
  function ppf(yearlyDeposit, ratePct, years) {
    var r = ratePct / 100, bal = 0, yearly = [];
    for (var y = 1; y <= years; y++) {
      var interest = (bal + yearlyDeposit) * r;
      bal = bal + yearlyDeposit + interest;
      yearly.push({ year: y, deposit: yearlyDeposit, interest: interest, invested: yearlyDeposit * y, value: bal });
    }
    var invested = yearlyDeposit * years;
    return { invested: invested, value: bal, gain: bal - invested, yearly: yearly };
  }

  // SWP: corpus earns rate/12 each month, withdrawal at the end of each month.
  function swp(corpus, monthlyWithdrawal, ratePct, years) {
    var i = ratePct / 1200, n = Math.round(years * 12), bal = corpus, withdrawn = 0, ranOut = 0, yearly = [], yw = 0, yr = 0;
    for (var m = 1; m <= n; m++) {
      var growth = bal * i;
      bal += growth; yr += growth;
      var w = Math.min(monthlyWithdrawal, bal);
      bal -= w; withdrawn += w; yw += w;
      if (bal <= 0.005 && !ranOut) { ranOut = m; bal = 0; }
      if (m % 12 === 0 || m === n) {
        yearly.push({ year: Math.ceil(m / 12), withdrawn: yw, returns: yr, value: bal });
        yw = 0; yr = 0;
      }
    }
    return { withdrawn: withdrawn, value: bal, ranOutMonth: ranOut, yearly: yearly };
  }

  // Retirement corpus needed, and the monthly SIP that gets you there.
  // Expenses grow with inflation; in retirement they are paid at the start of each year from a corpus
  // that earns postRet %. Existing savings grow at preRet % until retirement.
  function retirement(o) {
    var yrsTo = Math.max(o.retireAge - o.age, 0), yrsIn = Math.max(o.lifeAge - o.retireAge, 0);
    var inf = o.inflation / 100, rPost = o.postRet / 100, rPre = o.preRet / 100;
    var annualAtRetire = o.monthlyExpense * 12 * Math.pow(1 + inf, yrsTo);
    var corpus;
    if (Math.abs(rPost - inf) < 1e-9) corpus = annualAtRetire * yrsIn;
    else corpus = annualAtRetire * (1 - Math.pow((1 + inf) / (1 + rPost), yrsIn)) / (rPost - inf) * (1 + rPost);
    var savingsFV = (o.savings || 0) * Math.pow(1 + rPre, yrsTo);
    var gap = Math.max(corpus - savingsFV, 0);
    var i = o.preRet / 1200, n = yrsTo * 12, sipNeeded = 0;
    if (gap > 0 && n > 0) sipNeeded = i ? gap * i / ((Math.pow(1 + i, n) - 1) * (1 + i)) : gap / n;
    // Year-by-year path: build-up with the SIP, then drawdown.
    // Saving years: existing savings compound yearly, the SIP compounds monthly.
    var path = [], sipBal = 0, exp = annualAtRetire, y, mm;
    for (y = 1; y <= yrsTo; y++) {
      for (mm = 0; mm < 12; mm++) sipBal = (sipBal + sipNeeded) * (1 + i);
      path.push({ age: o.age + y, phase: 'Saving', spend: 0, value: sipBal + (o.savings || 0) * Math.pow(1 + rPre, y) });
    }
    var bal = yrsTo ? path[yrsTo - 1].value : (o.savings || 0);
    for (y = 1; y <= yrsIn; y++) {
      bal = (bal - exp) * (1 + rPost);
      path.push({ age: o.retireAge + y, phase: 'Retired', spend: exp, value: Math.max(bal, 0) });
      exp *= 1 + inf;
    }
    return {
      monthlyAtRetire: annualAtRetire / 12, corpus: corpus, savingsFV: savingsFV,
      gap: gap, sip: sipNeeded, yearsToRetire: yrsTo, yearsInRetirement: yrsIn, path: path
    };
  }

  // ---------------------------------------------------------------- Income tax (FY 2025-26 and FY 2026-27)
  var INF = Infinity;
  var NEW_SLABS = [[4e5, 0], [8e5, .05], [12e5, .10], [16e5, .15], [20e5, .20], [24e5, .25], [INF, .30]];
  function oldSlabs(age) {
    if (age === 2) return [[5e5, 0], [10e5, .20], [INF, .30]];
    return [[age === 1 ? 3e5 : 2.5e5, 0], [5e5, .05], [10e5, .20], [INF, .30]];
  }
  function slabTax(inc, slabs) {
    var t = 0, prev = 0;
    slabs.forEach(function (s) { if (inc > prev) t += (Math.min(inc, s[0]) - prev) * s[1]; prev = s[0]; });
    return t;
  }
  // Tax after rebate and surcharge (before cess), with marginal relief on both.
  function taxBeforeCess(inc, R) {
    var base = slabTax(inc, R.slabs), rebate = 0;
    if (inc <= R.rebateLimit) rebate = Math.min(base, R.rebateMax);
    else if (R.rebateRelief && base > inc - R.rebateLimit) rebate = base - (inc - R.rebateLimit);
    var tax = base - rebate;
    var bands = [[5e7, .37], [2e7, .25], [1e7, .15], [5e6, .10]], sc = 0;
    for (var b = 0; b < bands.length; b++) {
      var T = bands[b][0];
      if (inc > T) {
        sc = tax * Math.min(bands[b][1], R.scCap);
        var cap = taxBeforeCess(T, R).total + (inc - T);
        if (tax + sc > cap) sc = Math.max(cap - tax, 0);
        break;
      }
    }
    return { base: base, rebate: rebate, sc: sc, total: tax + sc };
  }
  function regime(taxable, R) {
    var r = taxBeforeCess(taxable, R), cess = r.total * 0.04;
    return { taxable: taxable, base: r.base, rebate: r.rebate, sc: r.sc, cess: cess, total: r.total + cess };
  }
  // i: { salary, other, age (0 below 60, 1 = 60-79, 2 = 80+), d80c, d80d, hra, hli, dother }
  function incomeTax(i) {
    var sal = i.salary || 0, oth = i.other || 0;
    var newTaxable = Math.max(sal - Math.min(75000, sal) + oth, 0);
    var oldTaxable = Math.max(sal - Math.min(50000, sal) - (i.hra || 0) + oth
      - Math.min(i.d80c || 0, 150000) - (i.d80d || 0) - Math.min(i.hli || 0, 200000) - (i.dother || 0), 0);
    return {
      newRegime: regime(newTaxable, { slabs: NEW_SLABS, rebateLimit: 12e5, rebateMax: 60000, rebateRelief: true, scCap: .25 }),
      oldRegime: regime(oldTaxable, { slabs: oldSlabs(i.age || 0), rebateLimit: 5e5, rebateMax: 12500, rebateRelief: false, scCap: .37 })
    };
  }

  return { sip: sip, lumpsum: lumpsum, emiAmount: emiAmount, loan: loan, fd: fd, ppf: ppf, swp: swp,
           retirement: retirement, incomeTax: incomeTax };
});
