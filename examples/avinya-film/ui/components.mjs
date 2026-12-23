// The website's own window components, captured from the local site files: npm run components
import { mkdirSync, readFileSync, existsSync } from 'node:fs';
import { extname } from 'node:path';
import { chromium } from '../../cyberchef-demo/node_modules/playwright-core/index.mjs';
const SITE = process.env.SITE_DIR || `${process.env.HOME}/Documents/Avinya Labs/Avinya Labs - Website Revamp/local-build`;
const out = new URL('../assets/components/', import.meta.url).pathname;
mkdirSync(out, { recursive: true });
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp' };
const b = await chromium.launch({ channel: 'chrome' });

// css = the window's width on the site, px = its width in the 1920x1080 frame
async function shot(name, css, px, build, arg) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 1000 }, deviceScaleFactor: (px / css) * 2, reducedMotion: 'reduce' });
  await ctx.route('http://site.local/**', r => {
    const f = SITE + decodeURIComponent(new URL(r.request().url()).pathname);
    existsSync(f) ? r.fulfill({ body: readFileSync(f), contentType: types[extname(f)] }) : r.fulfill({ status: 404 });
  });
  await ctx.route(/^https:/, r => r.abort());
  const p = await ctx.newPage();
  await p.goto('http://site.local/homepage.html', { waitUntil: 'load' });
  await p.evaluate(build, { css, arg });
  await p.addStyleTag({ content: 'body>*:not(#shot){display:none!important}html,body{background:transparent!important}#shot{padding:60px}#shot *{opacity:1!important;transform:none!important;transition:none!important;animation:none!important}#shot .lx-win{max-width:none!important;box-shadow:0 15px 40px -2px rgba(21,39,90,.14),0 5px 20px -2px rgba(21,39,90,.07),0 0 0 1px rgba(21,23,28,.08)!important}#shot div:has(>.lx-win)::before,#shot div:has(>.lx-win)::after,#shot div:has(.lx-win):not(.lx-win)::before,#shot div:has(.lx-win):not(.lx-win)::after{display:none!important}' });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.locator('#shot').screenshot({ path: out + name + '.png', omitBackground: true });
  console.log(name, JSON.stringify(await p.locator('#shot>*>*').first().boundingBox()));
  await ctx.close();
}

// Keep the component inside copies of its ancestors, so the site's scoped CSS still applies.
const lift = `(el, width) => { let node = el.cloneNode(true); node.style.width = width + 'px'; node.style.margin = '0';
  for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) { const w = a.cloneNode(false); w.removeAttribute('id'); w.style.cssText = 'display:block;margin:0;padding:0;border:0;background:none;width:' + width + 'px;max-width:none;min-height:0;box-shadow:none'; w.appendChild(node); node = w; }
  const s = document.createElement('div'); s.id = 'shot'; s.style.width = (width + 120) + 'px'; s.appendChild(node); document.body.appendChild(s); const it = document.createNodeIterator(s, NodeFilter.SHOW_TEXT); for (let n; (n = it.nextNode());) n.textContent = n.textContent.replaceAll('Northwind', 'Bright Oak'); s.querySelectorAll('div').forEach(d => { if (!d.matches('.lx-win, .lx-win *, .lx-ar-win, .lx-ar-win *')) d.style.setProperty('background', 'none', 'important'); d.style.setProperty('overflow', 'visible', 'important'); d.style.setProperty('clip-path', 'none', 'important'); d.style.setProperty('contain', 'none', 'important'); d.style.setProperty('mask', 'none', 'important'); }); }`;

// Line 8: "How an agent works", layer four, before and after the click
for (const done of [0, 1]) await shot('approval_' + done, 640, 960, new Function('{css}', `
  const w = document.querySelector('.lx-ar-win');
  w.querySelectorAll('.lx-ar-pane').forEach(e => { const on = e.dataset.i === '3'; e.style.display = on ? 'block' : 'none'; e.style.visibility = on ? 'visible' : 'hidden'; e.classList.toggle('on', on); });
  w.querySelectorAll('.lx-ar-steps i').forEach(e => { e.className = e.dataset.i === '3' && !${done} ? 'on' : 'done'; });
  w.querySelectorAll('.lx-ar-ctl [data-i]').forEach(e => { e.style.display = e.dataset.i === '3' ? '' : 'none'; });
  if (${done}) {
    const go = w.querySelector('.lx-ar-act .go'); go.textContent = 'Approved \u2713'; go.style.background = '#1A7A42';
    w.querySelector('.lx-ar-ask small').textContent = 'Approved by Amina M., Finance';
    const li = w.querySelectorAll('.lx-ar-pane[data-i="3"] .lx-ar-log li'); li[0].innerHTML = '<time>09:42:10</time>Approved'; li[1].innerHTML = '<time>09:42:11</time>Payment released';
  }
  (${lift})(w, css);`));

// Lines 2, 3 and 4: the "What we build" agent run window, with each scene's rows
const mini = new Function('{css,arg}', `
  const w = [...document.querySelectorAll('.lx-win')].find(e => e.textContent.includes('Draft the response'));
  w.querySelector('.lx-wbar span').textContent = arg.title; w.querySelector('.lx-wbar em').textContent = arg.meta;
  w.querySelector('.lx-wbody').innerHTML = arg.body;
  [...w.children].slice(2).forEach(e => e.remove());
  (${lift})(w, css);`);
const hide = on => on ? '' : 'visibility:hidden;';
const field = (k, v, chip) => `<div class="lx-field"><span>${k}</span><b>${v}</b>${chip ? `<span class="lx-chip">${chip}</span>` : ''}</div>`;
const row = (t, end, cls = '', style = '') => `<div class="lx-row ${cls}" style="margin-top:8px;${style}"><span class="lx-ck">&#10003;</span>${t}<em>${end}</em></div>`;
const doc = (head, small, fields) => `<div class="lx-doc"><div class="lx-doc-h">${head} <small>${small}</small></div>${fields}</div>`;
const val = (on, v) => `<u style="text-decoration:none;${hide(on)}">${v}</u>`;
for (const n of [0, 1, 2]) await shot('read_' + n, 440, 760, mini, { title: 'Agent run', meta: 'invoice-0418.pdf', body: doc('Bright Oak Packaging', 'Invoice 0418', field('Total', '$12,480.00', '99% match') + field('Matched to', 'PO-7731', 'Found')) + row('Draft the payment', 'Done', '', hide(n > 0)) + row('Payment approval', 'For you', 'hold', hide(n > 1)) });
await shot('inbox', 320, 540, mini, { title: 'Inbox', meta: '1 new', body: doc('Bright Oak Packaging', 'Today', field('Invoice', '0418') + field('Total', '$12,480.00')) });
for (const n of [0, 1]) await shot('sheet_' + n, 320, 540, mini, { title: 'Spreadsheet', meta: 'April', body: doc('Payables', 'Row 4', field('Supplier', val(n, 'Bright Oak')) + field('Total', val(n, '$12,480.00'))) });
for (const n of [0, 1]) await shot('books_' + n, 320, 540, mini, { title: 'Accounting', meta: 'New bill', body: doc('New bill', 'Draft', field('Supplier', val(n, 'Bright Oak')) + field('Amount', val(n, '$12,480.00'))) });
const amber = 'background:#FDF1E5;color:#8F4A10;font-weight:600;';
const list = [['0415 · Cedar Print Works · $2,310.00', 'Matches'], ['0416 · Bluepeak Electricals · $980.00', 'Matches'], ['0417 · Marigold Foods · $6,405.00', 'Matches'], ['0418 · Bright Oak · $12,480.00', 'Matches'], ['0419 · Sunrise Stationers · $1,275.00', 'Matches']];
for (const n of [0, 1, 2, 3, 4, 5, 6]) await shot('payables_' + n, 560, 940, mini, { title: 'Payables', meta: '5 to check', body:
  list.map(([t, e], i) => n === 6 && i === 2 ? row(t, '$360 over order', '', amber) : row(t, e, '', hide(i < n))).join('') });
await b.close();
