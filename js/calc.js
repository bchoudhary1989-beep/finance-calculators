/* Finance calculators: all maths runs in the browser. No data leaves the page. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var inr = function (n) { return '₹' + Math.round(n).toLocaleString('en-IN'); };
  function words(n) {
    n = Math.round(n);
    if (n >= 1e7) return '≈ ₹' + (n / 1e7).toFixed(2) + ' crore';
    if (n >= 1e5) return '≈ ₹' + (n / 1e5).toFixed(2) + ' lakh';
    return '';
  }
  function num(id) { var v = parseFloat($(id).value); return isFinite(v) && v > 0 ? v : 0; }
  function set(id, v) { var el = $(id); if (el) el.textContent = v; }
  function bar(part, whole) { var b = $('bar-a'); if (b) b.style.width = (whole > 0 ? (part / whole) * 100 : 0) + '%'; }

  // Keeps each number box and its slider in step, then recalculates.
  function bind(ids, fn) {
    ids.forEach(function (id) {
      var n = $(id), r = $(id + '-r');
      if (r) {
        r.addEventListener('input', function () { n.value = r.value; fn(); });
        n.addEventListener('input', function () { r.value = n.value; fn(); });
      } else {
        n.addEventListener('input', fn);
        n.addEventListener('change', fn);
      }
    });
    fn();
  }

  var calcs = {
    sip: function () {
      bind(['amt', 'rate', 'years'], function () {
        var p = num('amt'), i = num('rate') / 1200, n = Math.round(num('years') * 12);
        var fv = i ? p * ((Math.pow(1 + i, n) - 1) / i) * (1 + i) : p * n;
        var inv = p * n;
        set('r-inv', inr(inv)); set('r-gain', inr(fv - inv)); set('r-total', inr(fv)); set('r-words', words(fv));
        bar(inv, fv);
      });
    },

    lumpsum: function () {
      bind(['amt', 'rate', 'years'], function () {
        var p = num('amt'), fv = p * Math.pow(1 + num('rate') / 100, num('years'));
        set('r-inv', inr(p)); set('r-gain', inr(fv - p)); set('r-total', inr(fv)); set('r-words', words(fv));
        bar(p, fv);
      });
    },

    emi: function () {
      bind(['amt', 'rate', 'years'], function () {
        var p = num('amt'), r = num('rate') / 1200, n = Math.round(num('years') * 12);
        if (!n) return;
        var emi = r ? p * r * Math.pow(1 + r, n) / (Math.pow(1 + r, n) - 1) : p / n;
        var total = emi * n;
        set('r-emi', inr(emi)); set('r-int', inr(total - p)); set('r-total', inr(total)); set('r-words', words(total));
        bar(p, total);
        // Year-by-year amortisation
        var bal = p, rows = '', yp = 0, yi = 0;
        for (var m = 1; m <= n; m++) {
          var it = bal * r, pr = Math.min(emi - it, bal);
          bal -= pr; yp += pr; yi += it;
          if (m % 12 === 0 || m === n) {
            rows += '<tr><td>' + Math.ceil(m / 12) + '</td><td>' + inr(yp) + '</td><td>' + inr(yi) + '</td><td>' + inr(Math.max(bal, 0)) + '</td></tr>';
            yp = 0; yi = 0;
          }
        }
        $('sched').innerHTML = rows;
      });
    },

    fd: function () {
      bind(['amt', 'rate', 'years', 'freq'], function () {
        var p = num('amt'), r = num('rate') / 100, t = num('years'), k = num('freq');
        var fv = p * Math.pow(1 + r / k, k * t);
        set('r-inv', inr(p)); set('r-gain', inr(fv - p)); set('r-total', inr(fv)); set('r-words', words(fv));
        set('r-eff', ((Math.pow(1 + r / k, k) - 1) * 100).toFixed(2) + '%');
        bar(p, fv);
      });
    },

    tax: function () {
      var INF = Infinity;
      var NEW = [[4e5, 0], [8e5, .05], [12e5, .10], [16e5, .15], [20e5, .20], [24e5, .25], [INF, .30]];
      function oldSlabs(age) {
        if (age === 2) return [[5e5, 0], [10e5, .20], [INF, .30]];
        return [[age === 1 ? 3e5 : 2.5e5, 0], [5e5, .05], [10e5, .20], [INF, .30]];
      }
      function slabTax(inc, slabs) {
        var t = 0, prev = 0;
        slabs.forEach(function (s) { if (inc > prev) t += (Math.min(inc, s[0]) - prev) * s[1]; prev = s[0]; });
        return t;
      }
      // Tax after rebate and surcharge (before cess), with marginal relief.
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
      function out(prefix, taxable, r) {
        var cess = r.total * 0.04;
        set(prefix + '-taxable', inr(taxable)); set(prefix + '-base', inr(r.base));
        set(prefix + '-rebate', '−' + inr(r.rebate)); set(prefix + '-sc', inr(r.sc));
        set(prefix + '-cess', inr(cess)); set(prefix + '-total', inr(r.total + cess));
        return r.total + cess;
      }
      bind(['salary', 'other', 'age', 'd80c', 'd80d', 'hra', 'hli', 'dother'], function () {
        var sal = num('salary'), oth = num('other'), age = parseInt($('age').value, 10) || 0;
        var newTaxable = Math.max(sal - Math.min(75000, sal) + oth, 0);
        var oldTaxable = Math.max(sal - Math.min(50000, sal) - num('hra') + oth
          - Math.min(num('d80c'), 150000) - num('d80d') - Math.min(num('hli'), 200000) - num('dother'), 0);
        var tn = out('n', newTaxable, taxBeforeCess(newTaxable, { slabs: NEW, rebateLimit: 12e5, rebateMax: 60000, rebateRelief: true, scCap: .25 }));
        var to = out('o', oldTaxable, taxBeforeCess(oldTaxable, { slabs: oldSlabs(age), rebateLimit: 5e5, rebateMax: 12500, rebateRelief: false, scCap: .37 }));
        var d = Math.round(to - tn), v = $('verdict');
        v.textContent = d > 0 ? 'New regime saves you ' + inr(d) + ' a year.'
          : d < 0 ? 'Old regime saves you ' + inr(-d) + ' a year.'
          : 'Both regimes give the same tax.';
      });
    }
  };

  var which = document.body.getAttribute('data-calc');
  if (which && calcs[which]) calcs[which]();
})();
