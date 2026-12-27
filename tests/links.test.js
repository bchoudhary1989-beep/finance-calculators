'use strict';
// Links between pages must use the final address (sip-calculator, not sip-calculator.html,
// which Cloudflare Pages redirects) and must lead to a page that exists.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const root = path.join(__dirname, '..');
const pages = fs.readdirSync(root).filter((f) => f.endsWith('.html') && !f.startsWith('google'));
const exists = (p) => fs.existsSync(path.join(root, p));

for (const file of pages) {
  test(`links in ${file}`, () => {
    const src = fs.readFileSync(path.join(root, file), 'utf8');
    const own = file === 'index.html' ? '' : file.replace(/\.html$/, '');
    assert.ok(src.includes(`<link rel="canonical" href="https://niveshcalc.com/${own}">`), 'canonical is the final address');
    for (const [, href] of src.matchAll(/href="([^"]*)"/g)) {
      if (/^(https?:|mailto:|#)/.test(href)) continue;
      const target = href.replace(/[?#].*$/, '').replace(/^\.?\//, '');
      assert.ok(!target.endsWith('.html'), `${href} would be redirected`);
      assert.ok(target === '' || exists(target) || exists(`${target}.html`), `${href} has no page`);
    }
  });
}
