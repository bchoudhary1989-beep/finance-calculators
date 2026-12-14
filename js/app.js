/* Page wiring: reads the inputs, calls the maths in finance.js, and draws results, chart and table.
 * Nothing you type leaves the page. */
(function () {
  'use strict';
  var F = window.FinCalc;
  var $ = function (id) { return document.getElementById(id); };
  var inr = function (n) { return '₹' + Math.round(n).toLocaleString('en-IN'); };
  function words(n) {
    n = Math.round(n);
    if (n >= 1e7) return '≈ ₹' + (n / 1e7).toFixed(2) + ' crore';
    if (n >= 1e5) return '≈ ₹' + (n / 1e5).toFixed(2) + ' lakh';
    return '';
  }
  function short(n) {
    if (n >= 1e7) return '₹' + +(n / 1e7).toFixed(1) + ' Cr';
    if (n >= 1e5) return '₹' + +(n / 1e5).toFixed(1) + ' L';
    if (n >= 1e3) return '₹' + +(n / 1e3).toFixed(0) + 'K';
    return '₹' + Math.round(n);
  }
  function num(id) { var el = $(id); if (!el) return 0; var v = parseFloat(el.value); return isFinite(v) && v > 0 ? v : 0; }
  function set(id, v) { var el = $(id); if (el) el.textContent = v; }
  function bar(part, whole) { var b = $('bar-a'); if (b) b.style.width = (whole > 0 ? Math.min(part / whole, 1) * 100 : 0) + '%'; }
  function rows(list) { var t = $('tbl'); if (t) t.innerHTML = list.map(function (r) { return '<tr><td>' + r.join('</td><td>') + '</td></tr>'; }).join(''); }

  // ---------------------------------------------------------------- theme toggle
  var tbtn = document.querySelector('.theme');
  if (tbtn) tbtn.addEventListener('click', function () {
    var root = document.documentElement, cur = root.getAttribute('data-theme');
    if (!cur) cur = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    var next = cur === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    try { localStorage.setItem('theme', next); } catch (e) {}
  });

  // ---------------------------------------------------------------- chart (plain SVG, no library)
  // series: [{ cls: 's1', values: [...] }]. Bars are stacked. opts.lines draws lines instead.
  function chart(labels, series, opts) {
    var el = $('chart'); if (!el) return;
    opts = opts || {};
    var W = 640, H = 300, L = 72, R = 10, T = 10, B = 30, n = labels.length;
    if (!n) { el.innerHTML = ''; return; }
    var max = 0;
    for (var i = 0; i < n; i++) {
      var s = 0;
      series.forEach(function (se) { s = opts.lines ? Math.max(s, se.values[i] || 0) : s + (se.values[i] || 0); });
      max = Math.max(max, s);
    }
    if (max <= 0) max = 1;
    var pw = W - L - R, ph = H - T - B, step = pw / n, svg = '<g class="grid">';
    for (var g = 0; g <= 4; g++) {
      var y = T + ph - ph * g / 4;
      svg += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y + '" y2="' + y + '"/>';
      svg += '<text x="' + (L - 6) + '" y="' + (y + 4) + '" text-anchor="end">' + short(max * g / 4) + '</text>';
    }
    svg += '</g>';
    var every = Math.ceil(n / 12);
    if (opts.lines) {
      series.forEach(function (se) {
        var d = se.values.map(function (v, k) {
          return (k ? 'L' : 'M') + (L + step * (k + .5)).toFixed(1) + ' ' + (T + ph - ph * (v || 0) / max).toFixed(1);
        }).join(' ');
        svg += '<path class="' + se.cls + '" d="' + d + '"/>';
      });
    } else {
      var bw = Math.max(step * .7, 1);
      for (i = 0; i < n; i++) {
        var base = 0;
        series.forEach(function (se) {
          var v = se.values[i] || 0, h = ph * v / max, cls = se.clsAt ? se.clsAt(i) : se.cls;
          svg += '<rect class="' + cls + '" x="' + (L + step * i + (step - bw) / 2).toFixed(1) + '" y="' + (T + ph - base - h).toFixed(1) +
            '" width="' + bw.toFixed(1) + '" height="' + Math.max(h, 0).toFixed(1) + '"><title>' + labels[i] + ': ' + inr(v) + '</title></rect>';
          base += h;
        });
      }
    }
    for (i = 0; i < n; i++) {
      if (i % every === 0 || i === n - 1 && n <= 12) {
        svg += '<text x="' + (L + step * (i + .5)).toFixed(1) + '" y="' + (H - 8) + '" text-anchor="middle">' + labels[i] + '</text>';
      }
    }
    el.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + (opts.label || 'Chart') + '">' + svg + '</svg>';
  }

  // ---------------------------------------------------------------- inputs
  function moneyHint(id) {
    var n = $(id); if (!n || !n.hasAttribute('data-money')) return function () {};
    var s = document.createElement('span'); s.className = 'money';
    var f = n.closest('.field'); f.appendChild(s);
    return function () { var v = num(id); s.textContent = v ? inr(v) + ' ' + words(v).replace('≈ ', '(') + (words(v) ? ')' : '') : ''; };
  }
  // Keeps each number box and its slider in step, then recalculates.
  function bind(ids, fn) {
    var hints = [];
    ids.forEach(function (id) {
      var n = $(id), r = $(id + '-r'); if (!n) return;
      var h = moneyHint(id); hints.push(h);
      var run = function () { h(); fn(); };
      if (r) {
        r.addEventListener('input', function () { n.value = r.value; run(); });
        n.addEventListener('input', function () { r.value = n.value; run(); });
      } else {
        n.addEventListener('input', run);
        n.addEventListener('change', run);
      }
    });
    hints.forEach(function (h) { h(); });
    fn();
  }

  function growthOut(res) {
    set('r-inv', inr(res.invested)); set('r-gain', inr(res.value - res.invested));
    set('r-total', inr(res.value)); set('r-words', words(res.value)); bar(res.invested, res.value);
  }
  function growthChart(yearly) {
    chart(yearly.map(function (y) { return 'Y' + y.year; }), [
      { cls: 's1', values: yearly.map(function (y) { return y.invested; }) },
      { cls: 's2', values: yearly.map(function (y) { return Math.max(y.value - y.invested, 0); }) }
    ], { label: 'Growth by year' });
    rows(yearly.map(function (y) { return [y.year, inr(y.invested), inr(y.value - y.invested), inr(y.value)]; }));
  }
  function loanOut(p, res) {
    set('r-emi', inr(res.emi)); set('r-int', inr(res.interest)); set('r-total', inr(res.total));
    set('r-words', words(res.total)); bar(p, res.total);
    chart(res.yearly.map(function (y) { return 'Y' + y.year; }), [
      { cls: 's1', values: res.yearly.map(function (y) { return y.principal; }) },
      { cls: 's2', values: res.yearly.map(function (y) { return y.interest; }) }
    ], { label: 'Principal and interest paid each year' });
    rows(res.yearly.map(function (y) { return [y.year, inr(y.principal), inr(y.interest), inr(y.balance)]; }));
  }

  var calcs = {
    sip: function () {
      bind(['amt', 'rate', 'years'], function () {
        var res = F.sip(num('amt'), num('rate'), num('years')); growthOut(res); growthChart(res.yearly);
      });
    },
    lumpsum: function () {
      bind(['amt', 'rate', 'years'], function () {
        var res = F.lumpsum(num('amt'), num('rate'), num('years')); growthOut(res); growthChart(res.yearly);
      });
    },
    emi: function () {
      var monthsMode = !!$('months');
      bind(monthsMode ? ['amt', 'rate', 'months'] : ['amt', 'rate', 'years'], function () {
        var p = num('amt'), n = monthsMode ? Math.round(num('months')) : Math.round(num('years') * 12);
        if (!n) return;
        loanOut(p, F.loan(p, num('rate'), n));
      });
    },
    fd: function () {
      bind(['amt', 'rate', 'years', 'freq'], function () {
        var res = F.fd(num('amt'), num('rate'), num('years'), num('freq') || 4);
        growthOut(res); set('r-eff', res.effective.toFixed(2) + '%'); growthChart(res.yearly);
      });
    },
    ppf: function () {
      bind(['amt', 'rate', 'years'], function () {
        var res = F.ppf(Math.min(num('amt'), 150000), num('rate'), Math.round(num('years')));
        growthOut(res);
        chart(res.yearly.map(function (y) { return 'Y' + y.year; }), [
          { cls: 's1', values: res.yearly.map(function (y) { return y.invested; }) },
          { cls: 's2', values: res.yearly.map(function (y) { return y.value - y.invested; }) }
        ], { label: 'PPF balance by year' });
        rows(res.yearly.map(function (y) { return [y.year, inr(y.deposit), inr(y.interest), inr(y.value)]; }));
      });
    },
    prepay: function () {
      bind(['amt', 'rate', 'years', 'lump', 'lumpyr', 'extra', 'mode'], function () {
        var p = num('amt'), rate = num('rate'), n = Math.round(num('years') * 12);
        if (!n) return;
        var mode = $('mode').value;
        var base = F.loan(p, rate, n);
        var lumpMonth = Math.max(Math.round(num('lumpyr') * 12), 1);
        var pre = F.loan(p, rate, n, { lump: num('lump'), lumpMonth: lumpMonth, extraMonthly: num('extra'), mode: mode });
        var saved = base.interest - pre.interest;
        set('r-emi', inr(base.emi)); set('r-int-old', inr(base.interest)); set('r-int-new', inr(pre.interest));
        set('r-saved', inr(saved)); set('r-words', words(saved));
        if (mode === 'emi') {
          set('r-time-l', 'EMI after prepayment'); set('r-time', inr(pre.lastEmi));
        } else {
          var ms = n - pre.months;
          set('r-time-l', 'Loan ends earlier by'); set('r-time', Math.floor(ms / 12) + ' yr ' + (ms % 12) + ' mo');
        }
        bar(pre.interest, base.interest);
        var years = base.yearly.length;
        var labels = [], a = [], b = [], list = [];
        for (var y = 0; y < years; y++) {
          var bb = base.yearly[y].balance, pb = pre.yearly[y] ? pre.yearly[y].balance : 0;
          labels.push('Y' + (y + 1)); a.push(bb); b.push(pb);
          list.push([y + 1, inr(bb), inr(pb), inr(pre.yearly[y] ? pre.yearly[y].prepaid : 0)]);
        }
        chart(labels, [{ cls: 'l1', values: b }, { cls: 'l2', values: a }], { lines: true, label: 'Loan balance with and without prepayment' });
        rows(list);
      });
    },
    swp: function () {
      bind(['amt', 'wd', 'rate', 'years'], function () {
        var c = num('amt'), res = F.swp(c, num('wd'), num('rate'), num('years'));
        set('r-inv', inr(c)); set('r-wd', inr(res.withdrawn)); set('r-total', inr(res.value)); set('r-words', words(res.value));
        var st = $('r-status');
        if (st) st.textContent = res.ranOutMonth
          ? 'Your money runs out after ' + Math.floor(res.ranOutMonth / 12) + ' years ' + (res.ranOutMonth % 12) + ' months. Lower the withdrawal or the period.'
          : res.value >= c ? 'Your corpus lasts the full period and ends larger than it started.'
          : 'Your corpus lasts the full period.';
        bar(res.withdrawn, res.withdrawn + res.value);
        var cum = 0;
        chart(res.yearly.map(function (y) { return 'Y' + y.year; }), [
          { cls: 's1', values: res.yearly.map(function (y) { cum += y.withdrawn; return cum; }) },
          { cls: 's2', values: res.yearly.map(function (y) { return y.value; }) }
        ], { label: 'Withdrawn so far and balance left' });
        rows(res.yearly.map(function (y) { return [y.year, inr(y.withdrawn), inr(y.returns), inr(y.value)]; }));
      });
    },
    retire: function () {
      bind(['age', 'retage', 'life', 'exp', 'inf', 'pre', 'post', 'sav'], function () {
        var o = { age: num('age'), retireAge: num('retage'), lifeAge: num('life'), monthlyExpense: num('exp'),
                  inflation: num('inf'), preRet: num('pre'), postRet: num('post'), savings: num('sav') };
        var st = $('r-status');
        if (o.retireAge <= o.age || o.lifeAge <= o.retireAge) {
          if (st) st.textContent = 'Retirement age must be above your age, and life expectancy above retirement age.';
          return;
        }
        var res = F.retirement(o);
        set('r-exp', inr(res.monthlyAtRetire)); set('r-corpus', inr(res.corpus)); set('r-words', words(res.corpus));
        set('r-sav', inr(res.savingsFV)); set('r-sip', inr(res.sip));
        if (st) st.textContent = res.gap > 0
          ? 'Invest ' + inr(res.sip) + ' a month for ' + res.yearsToRetire + ' years to build the rest.'
          : 'Your current savings are on track to cover this on their own.';
        bar(res.savingsFV, res.corpus);
        chart(res.path.map(function (p) { return p.age; }), [
          { cls: 's1', values: res.path.map(function (p) { return p.value; }), clsAt: function (i) { return res.path[i].phase === 'Saving' ? 's1' : 's2'; } }
        ], { label: 'Corpus by age' });
        rows(res.path.map(function (p) { return [p.age, p.phase, p.spend ? inr(p.spend) : '–', inr(p.value)]; }));
      });
    },
    tax: function () {
      bind(['salary', 'other', 'age', 'd80c', 'd80d', 'hra', 'hli', 'dother'], function () {
        var t = F.incomeTax({ salary: num('salary'), other: num('other'), age: parseInt($('age').value, 10) || 0,
          d80c: num('d80c'), d80d: num('d80d'), hra: num('hra'), hli: num('hli'), dother: num('dother') });
        [['o', t.oldRegime], ['n', t.newRegime]].forEach(function (x) {
          var p = x[0], r = x[1];
          set(p + '-taxable', inr(r.taxable)); set(p + '-base', inr(r.base)); set(p + '-rebate', '−' + inr(r.rebate));
          set(p + '-sc', inr(r.sc)); set(p + '-cess', inr(r.cess)); set(p + '-total', inr(r.total));
        });
        var d = Math.round(t.oldRegime.total - t.newRegime.total);
        set('verdict', d > 0 ? 'New regime saves you ' + inr(d) + ' a year.'
          : d < 0 ? 'Old regime saves you ' + inr(-d) + ' a year.' : 'Both regimes give the same tax.');
        chart(['Old regime', 'New regime'], [
          { cls: 's2', values: [t.oldRegime.total, t.newRegime.total], clsAt: function (i) { return i ? 's1' : 's2'; } }
        ], { label: 'Total tax under each regime' });
      });
    }
  };

  var which = document.body.getAttribute('data-calc');
  if (which && calcs[which]) calcs[which]();
})();
