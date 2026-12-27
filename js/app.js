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

  // ---------------------------------------------------------------- coloured slider fill
  // Sets --p (0-100%) on each slider so CSS can colour the part left of the thumb.
  function fillRanges() {
    var rs = document.querySelectorAll('input[type=range]');
    for (var i = 0; i < rs.length; i++) {
      var r = rs[i], lo = +r.min || 0, hi = +r.max || 100, v = +r.value;
      r.style.setProperty('--p', (hi > lo ? Math.max(0, Math.min(100, (v - lo) / (hi - lo) * 100)) : 0) + '%');
    }
  }
  document.addEventListener('input', fillRanges);
  document.addEventListener('change', fillRanges);
  window.addEventListener('load', fillRanges);
  fillRanges();

  // ---------------------------------------------------------------- phone result bar
  // On small screens the result card sits below the inputs. While it is out of view below,
  // a bar at the bottom shows the main result; tapping it scrolls to the full result.
  (function () {
    var card = document.querySelector('.calc .results'), big = card && (card.querySelector('.big') || card.querySelector('.verdict'));
    if (!big || !('IntersectionObserver' in window)) return;
    var dt = big.previousElementSibling, peek = document.createElement('button');
    peek.type = 'button'; peek.className = 'peek'; peek.setAttribute('aria-hidden', 'true'); peek.tabIndex = -1;
    peek.innerHTML = '<span></span><strong></strong>';
    if (dt && dt.tagName === 'DT') peek.firstChild.textContent = dt.textContent;
    else { peek.removeChild(peek.firstChild); peek.classList.add('text'); }
    function sync() { peek.lastChild.textContent = big.textContent; }
    new MutationObserver(sync).observe(big, { childList: true, characterData: true, subtree: true });
    sync();
    peek.addEventListener('click', function () { card.scrollIntoView({ behavior: 'smooth', block: 'center' }); });
    document.body.appendChild(peek);
    new IntersectionObserver(function (es) {
      var e = es[0];
      peek.classList.toggle('on', !e.isIntersecting && e.boundingClientRect.top > 0);
    }, { threshold: 0.35 }).observe(card);
  })();

  // ---------------------------------------------------------------- chart (plain SVG, no library)
  // series: [{ cls: 's1', values: [...] }]. Bars are stacked. opts.lines draws lines instead.
  function chart(labels, series, opts) {
    var el = $('chart'); if (!el) return;
    opts = opts || {};
    var W = 640, H = 300, L = 72, R = 10, T = 10, B = 30, n = labels.length;
    if (!n) { el.innerHTML = ''; return; }
    var max = 0, min = 0;
    for (var i = 0; i < n; i++) {
      var s = 0;
      series.forEach(function (se) {
        var v = se.values[i] || 0;
        if (opts.lines) { max = Math.max(max, v); min = Math.min(min, v); } else s += v;
      });
      if (!opts.lines) max = Math.max(max, s);
    }
    if (max - min <= 0) max = min + 1;
    var pw = W - L - R, ph = H - T - B, step = pw / n, span = max - min;
    var Y = function (v) { return T + ph - ph * (v - min) / span; };
    var fmt = function (v) { return (v < 0 ? '−' : '') + short(Math.abs(v)); };
    var svg = '<g class="grid">';
    for (var g = 0; g <= 4; g++) {
      var gv = min + span * g / 4, y = Y(gv);
      svg += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y + '" y2="' + y + '"/>';
      svg += '<text x="' + (L - 6) + '" y="' + (y + 4) + '" text-anchor="end">' + fmt(gv) + '</text>';
    }
    if (min < 0) svg += '<line class="zero" x1="' + L + '" x2="' + (W - R) + '" y1="' + Y(0) + '" y2="' + Y(0) + '"/>';
    svg += '</g>';
    var every = Math.ceil(n / (opts.lines && n > 12 ? 6 : 12));
    if (opts.lines) {
      series.forEach(function (se) {
        var d = se.values.map(function (v, k) {
          return (k ? 'L' : 'M') + (L + step * (k + .5)).toFixed(1) + ' ' + Y(v || 0).toFixed(1);
        }).join(' ');
        svg += '<path class="' + se.cls + '" d="' + d + '"/>';
      });
    } else {
      var bw = Math.max(step * .7, 1);
      for (i = 0; i < n; i++) {
        var base = 0;
        series.forEach(function (se) {
          var v = se.values[i] || 0, h = ph * v / span, cls = se.clsAt ? se.clsAt(i) : se.cls;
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
    optpnl: function () {
      var ids = ['spot', 'lot'];
      for (var k = 1; k <= 4; k++) ids.push('a' + k, 't' + k, 'k' + k, 'p' + k, 'n' + k);
      bind(ids, function () {
        var legs = [];
        for (var k = 1; k <= 4; k++) {
          var a = $('a' + k).value;
          if (a === '0') continue;
          legs.push({ side: a === 'buy' ? 1 : -1, type: $('t' + k).value, strike: num('k' + k), premium: num('p' + k), lots: num('n' + k) });
        }
        var spot = num('spot'), lot = num('lot') || 1, prices = [], stp = Math.max(Math.round(spot * .004 / 50) * 50, 1);
        for (var x = spot - stp * 20; x <= spot + stp * 20; x += stp) if (x >= 0) prices.push(x);
        var r = F.optionPnl(legs, lot, prices);
        var money = function (v) { return v === Infinity ? 'Unlimited' : v === -Infinity ? 'Unlimited' : (v < 0 ? '−' : '') + inr(Math.abs(v)); };
        set('r-net', (r.netPremium >= 0 ? 'Credit ' : 'Debit ') + inr(Math.abs(r.netPremium)));
        set('r-maxp', money(r.maxProfit)); set('r-maxl', money(r.maxLoss));
        set('r-be', r.breakevens.length ? r.breakevens.map(function (b) { return Math.round(b).toLocaleString('en-IN'); }).join(' and ') : 'None');
        set('r-words', legs.length ? '' : 'Choose Buy or Sell on at least one leg.');
        chart(r.points.map(function (p) { return p.price; }), [{ cls: 'l1', values: r.points.map(function (p) { return p.pnl; }) }],
          { lines: true, label: 'Profit or loss at expiry' });
        rows(r.points.filter(function (p, i) { return i % 2 === 0; }).map(function (p) {
          return [p.price.toLocaleString('en-IN'), '<span class="' + (p.pnl < 0 ? 'neg' : 'pos') + '">' + money(p.pnl) + '</span>', ((p.price / spot - 1) * 100).toFixed(1) + '%'];
        }));
      });
    },
    charges: function () {
      bind(['seg', 'buy', 'sell', 'qty', 'bmax', 'bpct', 'dp'], function () {
        var seg = $('seg').value;
        var c = F.tradeCharges({ segment: seg, buy: num('buy'), sell: num('sell'), qty: num('qty'),
          brokerageMax: num('bmax'), brokeragePct: seg === 'options' ? 0 : num('bpct'), dp: num('dp') });
        var two = function (v) { return '₹' + v.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
        set('r-turn', inr(c.turnover)); set('r-gross', (c.gross < 0 ? '−' : '') + two(Math.abs(c.gross)));
        set('r-total', two(c.total)); set('r-net', (c.net < 0 ? '−' : '') + two(Math.abs(c.net)));
        set('r-be', c.breakevenPoints.toFixed(2));
        set('r-words', c.gross > 0 ? 'Charges take ' + (c.total / c.gross * 100).toFixed(1) + '% of your gross profit.' : '');
        bar(c.total, Math.max(Math.abs(c.gross), c.total));
        var R = F.CHARGE_RATES[seg], pct = function (x) { return +(x * 100).toFixed(5) + '%'; };
        var list = [['Brokerage', c.brokerage, 'Your broker'], ['STT', c.stt, (R.sttBuy ? pct(R.sttBuy) + ' buy, ' : '') + pct(R.sttSell) + ' sell'],
          ['Exchange transaction charge', c.txn, pct(R.txn) + ' of turnover (NSE)'], ['SEBI fee', c.sebi, '₹10 a crore'],
          ['GST', c.gst, '18% of brokerage, exchange and SEBI charges'], ['Stamp duty', c.stamp, pct(R.stamp) + ' of buy value']];
        if (seg === 'delivery') list.push(['DP charge', c.dp, 'Per stock sold, set by your broker']);
        chart(list.map(function (x) { return x[0].split(' ')[0]; }), [{ cls: 's2', values: list.map(function (x) { return x[1]; }) }], { label: 'Charges by type' });
        rows(list.map(function (x) { return [x[0], two(x[1]), x[2]]; }).concat([['<strong>Total</strong>', '<strong>' + two(c.total) + '</strong>', '']]));
      });
    },
    possize: function () {
      bind(['cap', 'risk', 'entry', 'stop', 'target', 'lot'], function () {
        var cap = num('cap'), e = num('entry'), s = num('stop'), t = num('target'), lot = num('lot') || 1;
        var p = F.positionSize(cap, num('risk'), e, s, t, lot);
        set('r-risk', inr(p.riskAmount)); set('r-qty', p.qty.toLocaleString('en-IN') + (lot > 1 ? ' (' + p.lots + ' lots)' : ''));
        set('r-val', inr(p.value)); set('r-words', p.pctOfCapital.toFixed(1) + '% of your capital');
        set('r-rr', t ? '1 : ' + p.rr.toFixed(2) : '–'); set('r-tp', t ? inr(p.profitAtTarget) : '–');
        var st = $('r-status');
        if (st) st.textContent = !p.riskPerUnit ? 'Stop-loss must differ from the entry price.'
          : p.qty === 0 ? 'Your risk budget is smaller than one ' + (lot > 1 ? 'lot' : 'share') + ' at this stop-loss. Widen your risk or tighten the stop.'
          : p.pctOfCapital > 100 ? 'This position is larger than your capital, so it needs leverage. Consider a smaller risk %.'
          : 'This is a ' + p.side + ' trade. If the stop-loss is hit you lose about ' + inr(p.actualRisk) + '.';
        bar(p.actualRisk, p.riskAmount || 1);
        var levels = [0.25, 0.5, 1, 1.5, 2, 3], res = levels.map(function (r) { return F.positionSize(cap, r, e, s, t, lot); });
        chart(levels.map(function (r) { return r + '%'; }), [{ cls: 's1', values: res.map(function (x) { return x.value; }) }], { label: 'Position value by risk per trade' });
        rows(levels.map(function (r, i) { return [r + '%', inr(res[i].riskAmount), res[i].qty.toLocaleString('en-IN'), inr(res[i].value)]; }));
      });
    },
    margin: function () {
      bind(['pos', 'price', 'lot', 'lots', 'span', 'expo', 'prem'], function () {
        var pos = $('pos').value, buy = pos === 'buy';
        ['span', 'expo'].forEach(function (id) { $(id).closest('.field').style.display = buy ? 'none' : ''; });
        $('prem').closest('.field').style.display = buy ? '' : 'none';
        var o = { position: pos, price: num('price'), lotSize: num('lot'), lots: num('lots'), spanPct: num('span'), exposurePct: num('expo'), premium: num('prem') };
        var m = F.foMargin(o);
        set('r-cv', inr(m.contractValue)); set('r-span', buy ? '–' : inr(m.span)); set('r-expo', buy ? '–' : inr(m.exposure));
        set('r-total', inr(m.margin)); set('r-words', buy ? 'Option buyers pay only the premium.' : 'Leverage about ' + m.leverage.toFixed(1) + ' times');
        bar(m.span || m.margin, m.margin);
        var ns = [1, 2, 3, 4, 5, 10], res = ns.map(function (n) { o.lots = n; return F.foMargin(o); });
        chart(ns.map(function (n) { return n + (n > 1 ? ' lots' : ' lot'); }), [{ cls: 's1', values: res.map(function (x) { return x.margin; }) }], { label: 'Margin by number of lots' });
        rows(ns.map(function (n, i) { return [n, (n * o.lotSize).toLocaleString('en-IN'), inr(res[i].contractValue), inr(res[i].margin)]; }));
      });
    },
    cgt: function () {
      bind(['asset', 'buy', 'sell', 'months', 'exp', 'slab', 'used'], function () {
        var asset = $('asset').value, rule = F.CG_RULES[asset];
        $('used').closest('.field').style.display = asset === 'equity' ? '' : 'none';
        var o = { asset: asset, buy: num('buy'), sell: num('sell'), months: num('months'), expenses: num('exp'), slab: num('slab'), exemptUsed: num('used') };
        var g = F.capitalGains(o);
        set('r-gain', (g.gain < 0 ? '−' : '') + inr(Math.abs(g.gain)));
        set('r-type', g.gain <= 0 ? 'Loss, no tax' : (g.longTerm ? 'Long-term' : 'Short-term') + ' at ' + +g.rate.toFixed(2) + '%');
        set('r-ex', inr(g.exemption)); set('r-tax', inr(g.total)); set('r-words', 'Includes 4% cess of ' + inr(g.cess));
        set('r-kept', inr(g.kept));
        var st = $('r-status');
        if (st) st.textContent = g.gain <= 0 ? 'You made a loss. It can be set off against other gains and carried forward for 8 years if you file your return on time.'
          : !rule.months ? 'Gains on debt funds bought on or after 1 April 2023 are always taxed at your slab rate.'
          : g.longTerm ? 'Held more than ' + rule.months + ' months, so this is a long-term gain.'
          : 'Hold for more than ' + rule.months + ' months to make this a long-term gain.';
        bar(g.total, Math.max(g.gain, 1));
        // Compare the tax if sold short term vs long term
        var st0 = F.capitalGains(Object.assign({}, o, { months: 1 })), lt0 = F.capitalGains(Object.assign({}, o, { months: 999 }));
        chart(['Short-term', 'Long-term'], [{ cls: 's2', values: [st0.total, lt0.total], clsAt: function (i) { return i ? 's1' : 's2'; } }], { label: 'Tax if short-term or long-term' });
        rows([['Gain', inr(st0.gain), inr(lt0.gain)], ['Exemption', inr(st0.exemption), inr(lt0.exemption)], ['Taxable gain', inr(st0.taxable), inr(lt0.taxable)],
          ['Rate', +st0.rate.toFixed(2) + '%', +lt0.rate.toFixed(2) + '%'], ['Tax + cess', inr(st0.total), inr(lt0.total)]]);
      });
    },
    rd: function () {
      bind(['amt', 'rate', 'months'], function () {
        var res = F.rd(num('amt'), num('rate'), Math.round(num('months'))); growthOut(res); growthChart(res.yearly);
      });
    },
    stepsip: function () {
      bind(['amt', 'step', 'rate', 'years'], function () {
        var res = F.stepUpSip(num('amt'), num('step'), num('rate'), num('years'));
        growthOut(res); set('r-last', inr(res.lastMonthly));
        var extra = res.value - res.flat.value;
        set('r-status', 'A regular SIP of ' + inr(num('amt')) + ' would grow to ' + inr(res.flat.value) +
          '. Stepping up adds ' + inr(extra) + ' more.');
        growthChart(res.yearly);
        rows(res.yearly.map(function (y) { return [y.year, inr(y.monthly), inr(y.invested), inr(y.value)]; }));
      });
    },
    ssy: function () {
      bind(['amt', 'rate', 'age', 'start'], function () {
        var age = Math.round(num('age')), st = $('r-status');
        var res = F.ssy(Math.min(num('amt'), 150000), num('rate'), age, Math.round(num('start')));
        growthOut(res);
        set('r-mat', res.maturityYear ? 'In ' + res.maturityYear + ', when she is ' + res.maturityAge : 'When she is ' + res.maturityAge);
        if (st) st.textContent = age > 10 ? 'An SSY account can only be opened before a girl turns 10.'
          : 'You deposit for 15 years. The account then keeps earning interest for 6 more years until it matures.';
        chart(res.yearly.map(function (y) { return 'Y' + y.year; }), [
          { cls: 's1', values: res.yearly.map(function (y) { return y.invested; }) },
          { cls: 's2', values: res.yearly.map(function (y) { return y.value - y.invested; }) }
        ], { label: 'SSY balance by year' });
        rows(res.yearly.map(function (y) { return [y.fy ? y.fy + '-' + String(y.fy + 1).slice(2) : y.year, y.age, inr(y.deposit), inr(y.interest), inr(y.value)]; }));
      });
    },
    nps: function () {
      bind(['age', 'retage', 'amt', 'step', 'rate', 'lump', 'ann'], function () {
        var o = { age: num('age'), retireAge: num('retage'), monthly: num('amt'), stepPct: num('step'), ratePct: num('rate'),
                  lumpPct: num('lump'), annuityPct: num('ann') };
        var st = $('r-status');
        if (o.retireAge <= o.age) { if (st) st.textContent = 'Retirement age must be above your current age.'; return; }
        var res = F.nps(o);
        set('r-inv', inr(res.invested)); set('r-total', inr(res.value));
        set('r-lump', inr(res.lump)); set('r-annuity', inr(res.annuity)); set('r-pension', inr(res.pension));
        if (st) st.textContent = res.lumpPct < o.lumpPct
          ? 'Non-government subscribers can take at most ' + res.lumpPct + '% as a lump sum when the corpus is above ₹8 lakh.'
          : res.taxableLump > 0 ? inr(res.taxFreeLump) + ' of the lump sum (60% of the corpus) is tax-free; the other ' + inr(res.taxableLump) + ' is taxed at your slab rate.'
          : 'The whole lump sum is tax-free.';
        bar(res.invested, res.value);
        chart(res.yearly.map(function (y) { return y.age; }), [
          { cls: 's1', values: res.yearly.map(function (y) { return y.invested; }) },
          { cls: 's2', values: res.yearly.map(function (y) { return Math.max(y.value - y.invested, 0); }) }
        ], { label: 'NPS corpus by age' });
        rows(res.yearly.map(function (y) { return [y.age, inr(y.invested), inr(y.value - y.invested), inr(y.value)]; }));
      });
    },
    hra: function () {
      bind(['basic', 'da', 'hrarec', 'rent', 'metro'], function () {
        var res = F.hra({ basic: num('basic') * 12, da: num('da') * 12, hraReceived: num('hrarec') * 12, rent: num('rent') * 12, metro: $('metro').value === '1' });
        set('r-rec', inr(res.received)); set('r-ex', inr(res.exempt)); set('r-words', 'Tax-free part: ' + inr(res.exempt / 12) + ' a month');
        set('r-tax', inr(res.taxable));
        var st = $('r-status');
        if (st) st.textContent = !res.received ? 'Enter the HRA in your salary slip.'
          : res.limit === 'received' ? 'All your HRA is exempt.'
          : res.limit === 'rent' ? 'Your rent sets the limit. Rent of ' + inr(res.rentForFull / 12) + ' a month would make all your HRA exempt.'
          : 'The ' + ($('metro').value === '1' ? '50%' : '40%') + ' of salary limit applies. Paying more rent will not raise the exemption.';
        bar(res.exempt, res.received || 1);
        var list = [['HRA received', res.received], ['Rent paid − 10% of salary', res.rentLess10],
                    [($('metro').value === '1' ? '50%' : '40%') + ' of basic + DA', res.pctOfSalary]];
        chart(['HRA received', 'Rent − 10%', '% of salary'], [{ cls: 's1', values: list.map(function (x) { return x[1]; }),
          clsAt: function (i) { return list[i][1] === res.exempt ? 's2' : 's1'; } }], { label: 'The three HRA limits; the lowest is exempt' });
        rows(list.map(function (x) {
          return [x[0], inr(x[1]), inr(x[1] / 12), x[1] === res.exempt ? '<strong>Lowest: this is your exemption</strong>' : ''];
        }));
      });
    },
    gratuity: function () {
      bind(['type', 'basic', 'allow', 'yrs', 'mon'], function () {
        var o = { type: $('type').value, basic: num('basic'), allowances: num('allow'), years: Math.round(num('yrs')), months: Math.min(Math.round(num('mon')), 11) };
        var g = F.gratuity(o), st = $('r-status');
        set('r-wages', inr(g.wages)); set('r-years', g.counted + (g.counted === 1 ? ' year' : ' years'));
        set('r-per', inr(g.perYear)); set('r-total', inr(g.payable)); set('r-words', words(g.payable));
        if (st) st.textContent = !g.eligible ? 'Not payable yet: this kind of job needs at least ' + g.minYears + (g.minYears === 1 ? ' year' : ' years') + ' of service.'
          : g.capped ? 'The formula gives ' + inr(g.formula) + ', but the law caps gratuity at ₹20 lakh. Your employer may choose to pay more.'
          : g.addBack > 0 ? 'Your allowances are more than half of your pay, so ' + inr(g.addBack) + ' of them is added to your wages.'
          : 'Your basic pay and DA are at least half of your pay, so nothing is added to your wages.';
        bar(g.payable, F.GRATUITY_CAP);
        var ys = [1, 3, 5, 7, 10, 15, 20, 25, 30, 35], res = ys.map(function (y) {
          return F.gratuity({ type: o.type, basic: o.basic, allowances: o.allowances, years: y, months: 0 });
        });
        chart(ys.map(function (y) { return y + 'y'; }), [{ cls: 's1', values: res.map(function (x) { return x.payable; }) }], { label: 'Gratuity by years of service' });
        rows(ys.map(function (y, i) { return [y, res[i].eligible ? inr(res[i].payable) : 'Not payable', res[i].eligible ? inr(Math.max(res[i].formula - res[i].payable, 0)) : '–']; }));
      });
    },
    cagr: function () {
      bind(['start', 'end', 'yrs', 'mon'], function () {
        var a = num('start'), b = num('end'), t = Math.round(num('yrs')) + Math.min(Math.round(num('mon')), 11) / 12;
        var c = F.cagr(a, b, t), st = $('r-status');
        if (!c) { if (st) st.textContent = 'Enter a start value, an end value and a period above zero.'; return; }
        var sign = function (v, d) { return (v < 0 ? '−' : '') + Math.abs(v).toFixed(d) + '%'; };
        set('r-gain', (c.gain < 0 ? '−' : '') + inr(Math.abs(c.gain))); set('r-abs', sign(c.absolute, 1));
        set('r-mult', c.multiple.toFixed(2) + ' times'); set('r-total', sign(c.cagr, 2)); set('r-words', 'a year, compounded');
        if (st) st.textContent = t < 1 ? 'The period is under a year, so the CAGR stretches a short result to a full year. Use the total return instead.'
          : c.cagr > 0 ? 'At this rate money doubles in about ' + c.doubling.toFixed(1) + ' years.'
          : c.cagr < 0 ? 'The investment lost value, so the yearly rate is negative.' : 'The value did not change.';
        bar(a, Math.max(a, b));
        chart(c.yearly.map(function (y) { return 'Y' + +y.year.toFixed(1); }), [
          { cls: 's1', values: c.yearly.map(function (y) { return Math.min(a, y.value); }) },
          { cls: 's2', values: c.yearly.map(function (y) { return Math.max(y.value - a, 0); }) }
        ], { label: 'Value each year at the steady CAGR' });
        rows(c.yearly.map(function (y) { return [+y.year.toFixed(2), inr(y.value), (y.value < a ? '−' : '') + inr(Math.abs(y.value - a))]; }));
      });
    },
    inflation: function () {
      bind(['amt', 'rate', 'years'], function () {
        var a = num('amt'), v = F.inflation(a, num('rate'), Math.round(num('years')));
        set('r-now', inr(a)); set('r-extra', inr(v.extra)); set('r-total', inr(v.cost)); set('r-words', words(v.cost));
        set('r-buys', inr(v.buys));
        set('r-status', inr(a) + ' kept as cash would lose ' + v.lostPct.toFixed(0) + '% of its buying power.');
        bar(a, v.cost);
        chart(v.yearly.map(function (y) { return 'Y' + y.year; }), [
          { cls: 'l1', values: v.yearly.map(function (y) { return y.cost; }) }, { cls: 'l2', values: v.yearly.map(function (y) { return y.buys; }) }
        ], { lines: true, label: 'Rising cost and falling buying power by year' });
        rows(v.yearly.map(function (y) { return [y.year, inr(y.cost), inr(y.buys)]; }));
      });
    },
    goal: function () {
      bind(['cost', 'inf', 'years', 'rate', 'sav', 'step'], function () {
        var o = { costToday: num('cost'), inflationPct: num('inf'), years: Math.round(num('years')), ratePct: num('rate'), savings: num('sav'), stepPct: num('step') };
        if (!o.years || !o.ratePct) return;
        var g = F.goal(o), st = $('r-status');
        set('r-target', inr(g.target)); set('r-sav', inr(g.savingsFV)); set('r-lump', inr(g.lumpsum));
        set('r-total', inr(g.sip)); set('r-words', o.stepPct ? 'in year 1, rising ' + o.stepPct + '% a year' : 'every month for ' + o.years + ' years');
        if (st) st.textContent = !g.gap ? 'Your savings are on track to cover this goal on their own.'
          : o.stepPct ? 'Without the yearly increase you would need ' + inr(g.flatSip) + ' a month from the start.'
          : 'Raising the SIP by 10% a year would let you start at ' + inr(F.goal(Object.assign({}, o, { stepPct: 10 })).sip) + ' a month.';
        bar(g.invested, Math.max(g.target, g.invested));
        chart(g.yearly.map(function (y) { return 'Y' + y.year; }), [
          { cls: 's1', values: g.yearly.map(function (y) { return y.invested; }) },
          { cls: 's2', values: g.yearly.map(function (y) { return Math.max(y.value - y.invested, 0); }) }
        ], { label: 'Progress towards the goal by year' });
        rows(g.yearly.map(function (y) { return [y.year, inr(y.monthly), inr(y.invested), inr(y.value)]; }));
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
