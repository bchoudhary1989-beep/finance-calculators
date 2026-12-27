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

  // ---------------------------------------------------------------- Trading
  // Option strategy P&L at expiry. legs: [{ side: 1 buy | -1 sell, type: 'call'|'put', strike, premium, lots }]
  function legPayoff(l, S) {
    var intrinsic = l.type === 'call' ? Math.max(S - l.strike, 0) : Math.max(l.strike - S, 0);
    return l.side * (intrinsic - l.premium);
  }
  function optionPnl(legs, lotSize, prices) {
    legs = legs.filter(function (l) { return l.side && l.lots > 0; });
    var pnlAt = function (S) {
      return legs.reduce(function (t, l) { return t + legPayoff(l, S) * l.lots * lotSize; }, 0);
    };
    var points = prices.map(function (S) { return { price: S, pnl: pnlAt(S) }; });
    // Exact extremes: payoff is piecewise linear, so check every strike, zero, and the slope above the top strike.
    var strikes = legs.map(function (l) { return l.strike; });
    var cands = [0].concat(strikes);
    var vals = cands.map(pnlAt);
    var upSlope = legs.reduce(function (t, l) { return t + (l.type === 'call' ? l.side * l.lots * lotSize : 0); }, 0);
    var top = strikes.length ? Math.max.apply(null, strikes) : 0;
    var maxProfit = upSlope > 0 ? Infinity : Math.max.apply(null, vals.concat([pnlAt(top)]));
    var maxLoss = upSlope < 0 ? -Infinity : Math.min.apply(null, vals.concat([pnlAt(top)]));
    // Breakevens: sign changes between sorted kink points, plus beyond the top strike.
    var kinks = cands.slice().sort(function (a, b) { return a - b; }), be = [];
    kinks.push(top + Math.max(top, 1));
    for (var k = 0; k < kinks.length - 1; k++) {
      var a = kinks[k], b = kinks[k + 1], fa = pnlAt(a), fb = pnlAt(b);
      if (fa === 0 && (k === 0 || pnlAt(kinks[k - 1]) !== 0)) { if (be.indexOf(a) < 0) be.push(a); }
      else if (fa * fb < 0) be.push(a + (b - a) * (-fa) / (fb - fa));
    }
    var net = legs.reduce(function (t, l) { return t - l.side * l.premium * l.lots * lotSize; }, 0);
    return { points: points, maxProfit: maxProfit, maxLoss: maxLoss, breakevens: be, netPremium: net };
  }

  // Statutory rates on NSE. STT from 1 April 2026 (Budget 2026); NSE transaction charges from 1 March 2026.
  var CHARGE_RATES = {
    delivery: { sttBuy: .001, sttSell: .001, txn: .0000307, stamp: .00015 },
    intraday: { sttBuy: 0, sttSell: .00025, txn: .0000307, stamp: .00003 },
    futures:  { sttBuy: 0, sttSell: .0005, txn: .0000183, stamp: .00002 },
    options:  { sttBuy: 0, sttSell: .0015, txn: .0003553, stamp: .00003 }
  };
  // o: { segment, buy, sell, qty, brokerageMax (₹ per order), brokeragePct (% per order), dp (₹ on delivery sale) }
  // For options, buy and sell are premiums.
  function tradeCharges(o) {
    var R = CHARGE_RATES[o.segment], bv = o.buy * o.qty, sv = o.sell * o.qty, turnover = bv + sv;
    var perOrder = function (v) {
      var pct = o.brokeragePct ? v * o.brokeragePct / 100 : Infinity;
      return Math.min(o.brokerageMax || 0, pct);
    };
    var brokerage = (bv ? perOrder(bv) : 0) + (sv ? perOrder(sv) : 0);
    var stt = bv * R.sttBuy + sv * R.sttSell;
    var txn = turnover * R.txn, sebi = turnover * 10 / 1e7, stamp = bv * R.stamp;
    var gst = 0.18 * (brokerage + txn + sebi);
    var dp = o.segment === 'delivery' && sv ? (o.dp || 0) : 0;
    var total = brokerage + stt + txn + sebi + stamp + gst + dp, gross = sv - bv;
    return { turnover: turnover, brokerage: brokerage, stt: stt, txn: txn, sebi: sebi, stamp: stamp, gst: gst, dp: dp,
             total: total, gross: gross, net: gross - total, breakevenPoints: o.qty ? total / o.qty : 0 };
  }

  // Position size from the amount you are willing to lose if the stop-loss is hit.
  function positionSize(capital, riskPct, entry, stop, target, lot) {
    lot = lot || 1;
    var riskAmt = capital * riskPct / 100, perUnit = Math.abs(entry - stop);
    var qty = perUnit ? Math.floor(riskAmt / perUnit / lot) * lot : 0;
    var reward = target ? Math.abs(target - entry) : 0;
    return { riskAmount: riskAmt, riskPerUnit: perUnit, qty: qty, lots: qty / lot, value: qty * entry,
             pctOfCapital: capital ? qty * entry / capital * 100 : 0, actualRisk: qty * perUnit,
             rr: perUnit ? reward / perUnit : 0, profitAtTarget: qty * reward, side: stop < entry ? 'long' : 'short' };
  }

  // Rough F&O margin: (SPAN % + exposure %) of contract value for futures and option selling; premium for option buying.
  function foMargin(o) {
    var qty = o.lotSize * o.lots, value = o.price * qty;
    if (o.position === 'buy') return { contractValue: value, span: 0, exposure: 0, margin: o.premium * qty, leverage: 0, qty: qty };
    var span = value * o.spanPct / 100, exposure = value * o.exposurePct / 100, margin = span + exposure;
    return { contractValue: value, span: span, exposure: exposure, margin: margin, leverage: margin ? value / margin : 0, qty: qty };
  }

  // Capital gains tax on a sale, for FY 2025-26 and FY 2026-27 (rates unchanged by Budget 2026).
  var CG_RULES = {
    equity:   { months: 12, st: .20, lt: .125, exempt: 125000 },  // listed shares, equity MF (STT paid)
    goldetf:  { months: 12, st: 'slab', lt: .125, exempt: 0 },     // gold ETFs, other listed securities
    unlisted: { months: 24, st: 'slab', lt: .125, exempt: 0 },
    property: { months: 24, st: 'slab', lt: .125, exempt: 0 },
    gold:     { months: 24, st: 'slab', lt: .125, exempt: 0 },     // physical gold, jewellery
    debt:     { months: 0, st: 'slab', lt: 'slab', exempt: 0 }     // debt MF bought on or after 1 April 2023
  };
  // o: { asset, buy, sell, months, expenses, slab (%), exemptUsed }
  function capitalGains(o) {
    var r = CG_RULES[o.asset];
    var gain = o.sell - o.buy - (o.expenses || 0);
    var longTerm = r.months > 0 && o.months > r.months;
    var rate = longTerm ? r.lt : r.st;
    if (rate === 'slab') rate = (o.slab || 0) / 100;
    var exemption = longTerm ? Math.min(Math.max(r.exempt - (o.exemptUsed || 0), 0), Math.max(gain, 0)) : 0;
    var taxable = Math.max(gain - exemption, 0), tax = taxable * rate, cess = tax * .04;
    return { gain: gain, longTerm: longTerm, rate: rate * 100, exemption: exemption, taxable: taxable,
             tax: tax, cess: cess, total: tax + cess, kept: o.sell - (o.expenses || 0) - (tax + cess) };
  }


  // ---------------------------------------------------------------- Batch 4: savings schemes, NPS, HRA
  // Recurring deposit, the way Indian banks and India Post work it out: each instalment, paid at the start
  // of its month, earns interest compounded quarterly for the months it stays in the account.
  function rd(monthly, ratePct, months) {
    var q = ratePct / 400, n = Math.round(months), value = 0, yearly = [];
    var grow = function (m) { return monthly * Math.pow(1 + q, m / 3); };
    for (var m = 1; m <= n; m++) value += grow(n - m + 1);
    // Value at the end of each year: instalments paid so far, grown to that date.
    for (var y = 12; y < n + 12; y += 12) {
      var end = Math.min(y, n), v = 0;
      for (var k = 1; k <= end; k++) v += grow(end - k + 1);
      yearly.push({ year: Math.ceil(end / 12), invested: monthly * end, value: v });
    }
    var invested = monthly * n;
    return { invested: invested, value: value, gain: value - invested, yearly: yearly };
  }

  // Step-up SIP: the monthly amount rises by stepPct once a year. Same timing as sip().
  function stepUpSip(monthly, stepPct, ratePct, years) {
    var i = ratePct / 1200, n = Math.round(years * 12), bal = 0, invested = 0, amt = monthly, yearly = [];
    for (var m = 1; m <= n; m++) {
      if (m > 1 && (m - 1) % 12 === 0) amt *= 1 + stepPct / 100;
      bal = (bal + amt) * (1 + i); invested += amt;
      if (m % 12 === 0 || m === n) yearly.push({ year: Math.ceil(m / 12), monthly: amt, invested: invested, value: bal });
    }
    var flat = sip(monthly, ratePct, years);
    return { invested: invested, value: bal, gain: bal - invested, lastMonthly: amt, flat: flat, yearly: yearly };
  }

  // Sukanya Samriddhi Yojana: yearly deposit at the start of each financial year for 15 years,
  // interest compounded yearly, account matures 21 years after opening.
  function ssy(yearlyDeposit, ratePct, girlAge, startYear) {
    var r = ratePct / 100, bal = 0, yearly = [], invested = 0;
    for (var y = 1; y <= 21; y++) {
      var dep = y <= 15 ? yearlyDeposit : 0, interest = (bal + dep) * r;
      bal += dep + interest; invested += dep;
      yearly.push({ year: y, fy: startYear ? startYear + y - 1 : 0, age: girlAge + y, deposit: dep, interest: interest, invested: invested, value: bal });
    }
    return { invested: invested, value: bal, gain: bal - invested, maturityYear: startYear ? startYear + 21 : 0,
             maturityAge: girlAge + 21, yearly: yearly };
  }

  // NPS: monthly contributions (rising stepPct a year) until retirement, then the corpus is split into a
  // lump sum (up to 80% for non-government subscribers) and an annuity that pays annuityPct a year.
  var NPS_RULES = { maxLump: 80, taxFreeLump: 60, smallCorpus: 800000 };
  function nps(o) {
    var yrs = Math.max(o.retireAge - o.age, 0), i = o.ratePct / 1200, bal = 0, invested = 0, amt = o.monthly, yearly = [];
    for (var y = 1; y <= yrs; y++) {
      if (y > 1) amt *= 1 + (o.stepPct || 0) / 100;
      for (var m = 0; m < 12; m++) { bal = (bal + amt) * (1 + i); invested += amt; }
      yearly.push({ year: y, age: o.age + y, invested: invested, value: bal });
    }
    var lumpPct = bal <= NPS_RULES.smallCorpus ? Math.min(o.lumpPct, 100) : Math.min(o.lumpPct, NPS_RULES.maxLump);
    var lump = bal * lumpPct / 100, annuity = bal - lump;
    var taxFree = Math.min(lump, bal * NPS_RULES.taxFreeLump / 100);
    return { years: yrs, invested: invested, value: bal, gain: bal - invested, lumpPct: lumpPct, lump: lump,
             taxFreeLump: taxFree, taxableLump: lump - taxFree, annuity: annuity,
             pension: annuity * (o.annuityPct || 0) / 1200, yearly: yearly };
  }

  // HRA exemption (old regime only). All figures for the year. salary = basic + DA that counts for retirement.
  // From 1 April 2026 the 50% cities are Mumbai, Delhi, Kolkata, Chennai, Bengaluru, Hyderabad, Pune, Ahmedabad.
  function hra(o) {
    var salary = (o.basic || 0) + (o.da || 0);
    var a = o.hraReceived || 0, b = Math.max((o.rent || 0) - salary * 0.1, 0), c = salary * (o.metro ? 0.5 : 0.4);
    var exempt = Math.min(a, b, c);
    var limit = exempt === a ? 'received' : exempt === b ? 'rent' : 'salary';
    return { salary: salary, received: a, rentLess10: b, pctOfSalary: c, exempt: exempt, taxable: a - exempt, limit: limit,
             rentForFull: a + salary * 0.1 };
  }

  // ---------------------------------------------------------------- Batch 5: gratuity, CAGR, inflation, goal planner
  // Gratuity under the Code on Social Security, 2020 (in force from 21 November 2025).
  // wages = basic + DA, plus the part of the other allowances that is above half of total pay (section 2(88)).
  // A part year counts as a full year only if it is more than six months.
  var GRATUITY_CAP = 2000000;
  // o: { basic, allowances (both a month), years, months, type: 'regular' | 'fixed' | 'death' }
  function gratuity(o) {
    var basic = o.basic || 0, allow = o.allowances || 0, months = o.months || 0, yrs = o.years || 0;
    var addBack = Math.max(allow - (basic + allow) / 2, 0), wages = basic + addBack;
    var minYears = { regular: 5, fixed: 1, death: 0 }[o.type || 'regular'];
    var counted = yrs + (months > 6 ? 1 : 0), eligible = yrs + months / 12 >= minYears;
    var formula = wages * 15 / 26 * counted;
    var payable = eligible ? Math.min(formula, GRATUITY_CAP) : 0;
    return { wages: wages, addBack: addBack, counted: counted, eligible: eligible, minYears: minYears,
             formula: formula, payable: payable, capped: eligible && formula > GRATUITY_CAP, perYear: wages * 15 / 26 };
  }

  // Compound annual growth rate between two values. years can be a fraction.
  function cagr(start, end, years) {
    if (!(start > 0) || !(end > 0) || !(years > 0)) return null;
    var g = Math.pow(end / start, 1 / years) - 1, yearly = [];
    for (var y = 1; y <= Math.ceil(years); y++) yearly.push({ year: Math.min(y, years), value: start * Math.pow(1 + g, Math.min(y, years)) });
    return { cagr: g * 100, absolute: (end / start - 1) * 100, multiple: end / start, gain: end - start,
             doubling: g > 0 ? Math.log(2) / Math.log(1 + g) : Infinity, yearly: yearly };
  }

  // What today's amount will cost later, and what the same cash will still buy.
  function inflation(amount, ratePct, years) {
    var f = 1 + ratePct / 100, yearly = [];
    for (var y = 1; y <= years; y++) yearly.push({ year: y, cost: amount * Math.pow(f, y), buys: amount / Math.pow(f, y) });
    var k = Math.pow(f, years);
    return { cost: amount * k, extra: amount * k - amount, buys: amount / k, lostPct: (1 - 1 / k) * 100, yearly: yearly };
  }

  // Monthly SIP needed for a goal priced in today's rupees. Savings already set aside grow at the same monthly
  // rate as the SIP. stepPct raises the SIP once a year.
  // o: { costToday, inflationPct, years, ratePct, savings, stepPct }
  function goal(o) {
    var target = o.costToday * Math.pow(1 + (o.inflationPct || 0) / 100, o.years), i = o.ratePct / 1200;
    var grow = Math.pow(1 + i, o.years * 12), saved = (o.savings || 0) * grow, gap = Math.max(target - saved, 0);
    var per = stepUpSip(1, o.stepPct || 0, o.ratePct, o.years), first = gap / per.value, flat = gap / sip(1, o.ratePct, o.years).value;
    var plan = stepUpSip(first, o.stepPct || 0, o.ratePct, o.years);
    var yearly = plan.yearly.map(function (y) {
      return { year: y.year, monthly: y.monthly, invested: (o.savings || 0) + y.invested,
               value: y.value + (o.savings || 0) * Math.pow(1 + i, y.year * 12) };
    });
    return { target: target, savingsFV: saved, gap: gap, sip: first, flatSip: flat, lumpsum: gap / grow,
             invested: (o.savings || 0) + plan.invested, yearly: yearly };
  }

  return { sip: sip, lumpsum: lumpsum, emiAmount: emiAmount, loan: loan, fd: fd, ppf: ppf, swp: swp,
           retirement: retirement, incomeTax: incomeTax, optionPnl: optionPnl, tradeCharges: tradeCharges,
           CHARGE_RATES: CHARGE_RATES, positionSize: positionSize, foMargin: foMargin, capitalGains: capitalGains,
           CG_RULES: CG_RULES, rd: rd, stepUpSip: stepUpSip, ssy: ssy, nps: nps, NPS_RULES: NPS_RULES, hra: hra,
           gratuity: gratuity, GRATUITY_CAP: GRATUITY_CAP, cagr: cagr, inflation: inflation, goal: goal };
});
