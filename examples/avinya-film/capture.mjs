// Capture real product windows from the Avinya Labs website: node capture.mjs
import { chromium } from '../cyberchef-demo/node_modules/playwright-core/index.mjs';
const out = new URL('./assets/site/', import.meta.url).pathname;
const b = await chromium.launch({ channel: 'chrome' });
const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 3, reducedMotion: 'reduce' });
async function load(url) {
  await p.goto(url, { waitUntil: 'networkidle' });
  // hide fixed overlays (cookie notice, header, chat) without accepting anything
  await p.evaluate(() => document.querySelectorAll('*').forEach(e => { if (['fixed', 'sticky'].includes(getComputedStyle(e).position)) e.style.visibility = 'hidden'; }));
  for (let y = 0; y < 14000; y += 600) { await p.mouse.wheel(0, 600); await p.waitForTimeout(120); }
  await p.waitForTimeout(1500);
}
// the film uses no violet: give violet, lilac and plum paints the site's blue hue, same saturation and lightness
const noViolet = () => p.evaluate(() => {
  const blue = (str) => str.replace(/rgba?\(([^)]+)\)/g, (all, body) => {
    const [r, g, bl, a = 1] = body.split(/[ ,/]+/).map(Number);
    const max = Math.max(r, g, bl) / 255, min = Math.min(r, g, bl) / 255, d = max - min;
    if (d < 0.02) return all;
    const [x, y, z] = [r / 255, g / 255, bl / 255];
    const h = 60 * (max === x ? ((y - z) / d + 6) % 6 : max === y ? (z - x) / d + 2 : (x - y) / d + 4);
    if (h < 240 || h > 345) return all;                                  // not violet, lilac or plum
    const l = (max + min) / 2, s = d / (1 - Math.abs(2 * l - 1));
    return `hsla(222, ${Math.round(s * 100)}%, ${Math.round(l * 100)}%, ${a})`;
  });
  document.querySelectorAll('.ctile, .ctile *, .lx-win, .lx-win *').forEach(e => {
    const s = getComputedStyle(e);
    for (const k of ['color', 'background-color', 'border-top-color', 'border-bottom-color', 'border-left-color', 'border-right-color', 'fill', 'stroke']) {
      const v = s.getPropertyValue(k);
      if (blue(v) !== v) e.style.setProperty(k, blue(v), 'important');
    }
  });
});
async function shot(selector, name, nth = 0) {
  const el = p.locator(selector).nth(nth);
  await el.evaluate(e => (e.closest('.ctile') || e).scrollIntoView({ block: 'center', inline: 'center' }));
  await p.waitForTimeout(2500);
  await noViolet();
  // for the SVG cards this box is the window itself, without the tile's backdrop
  await p.screenshot({ path: out + name + '.png', clip: await el.boundingBox() });
  console.log(name, JSON.stringify(await el.boundingBox()));
}
await load('https://avinyalabs.co/');
await shot('.lx-win', 'agent-run', 0);
for (const [i, n] of [[0, 'legal'], [1, 'insurance'], [2, 'documents']]) await shot('.ctile > svg:first-child > rect:first-child', 'case-' + n, i);
await b.close();
