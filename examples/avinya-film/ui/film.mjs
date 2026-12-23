// Render the film: npm run film [-- --probe 2,18] [-- --audio ../audio/mix.m4a --out ../out/draft.mp4]
import { readFileSync, writeFileSync, mkdirSync, rmSync, readdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { chromium } from '../../cyberchef-demo/node_modules/playwright-core/index.mjs';
const here = new URL('.', import.meta.url).pathname;
const args = process.argv.slice(2), opt = n => args.includes(n) ? args[args.indexOf(n) + 1] : null;
const json = f => JSON.parse(readFileSync(here + f, 'utf8'));
const b64 = f => readFileSync(f).toString('base64');
const words = Object.fromEntries(json('../script.json').takes.flatMap(t => t.lines.map(l => [l.id, l.text])));
const timing = json('../audio/timing.json');
const img = {};
for (const f of readdirSync(here + '../assets/components')) img[f.replace('.png', '')] = `file://${here}../assets/components/${f}`;
for (const n of ['case-documents', 'case-insurance', 'case-legal']) img[n] = `file://${here}../assets/site/${n}.png`;
const DATA = { total: timing.total_duration, logo: `data:image/png;base64,${b64(here + '../brand/logo.png')}`, img,
  lines: timing.segments.map(s => ({ id: s.id, text: words[s.id], start: s.start, end: s.end })) };

const SITE = process.env.SITE_DIR || `${process.env.HOME}/Documents/Avinya Labs/Avinya Labs - Website Revamp/local-build`;
execFileSync('npx', ['esbuild', 'film.tsx', '--bundle', '--jsx=automatic', '--define:process.env.NODE_ENV="production"', '--outfile=bundle-film.js', '--log-level=warning'], { cwd: here, stdio: 'inherit' });
const face = (file, weight) => `@font-face{font-family:M;font-weight:${weight};src:url(data:font/ttf;base64,${b64(here + `../fonts/${file}.ttf`)})}`;
const mono = `@font-face{font-family:Mono;src:url(data:font/woff2;base64,${b64(`${SITE}/assets/fonts/jetbrains-mono-latin-500.woff2`)})}`;
writeFileSync(here + 'film.html', `<!doctype html><meta charset="utf-8"><style>${face('labelm', '100 500')}${face('cond', 600)}${face('label', '700 900')}${mono}${readFileSync(here + 'scenes.css', 'utf8')}</style><div id="root"></div><script>window.DATA=${JSON.stringify(DATA)}</script><script src="bundle-film.js"></script>`);

const browser = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] });
async function open() {
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', e => { console.error(e.message); process.exit(1); });
  await p.goto(`file://${here}film.html`);
  await p.evaluate(() => window.ready());
  return p;
}
async function shot(p, t, path) {
  await p.evaluate(t => window.frame(t), t);
  await p.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
  await p.screenshot({ path, ...(path.endsWith('.jpg') ? { quality: 95 } : {}) });
}

if (opt('--probe')) {
  const dir = here + '../out/probe2/'; rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
  const p = await open();
  for (const t of opt('--probe').split(',').map(Number)) await shot(p, t, `${dir}t${t.toFixed(2).padStart(5, '0')}.png`);
} else {
  const dir = here + '../out/frames/'; rmSync(dir, { recursive: true, force: true }); mkdirSync(dir, { recursive: true });
  const n = Math.ceil(DATA.total * 30), workers = 4;
  await Promise.all(Array.from({ length: workers }, async (_, w) => {
    const p = await open();
    for (let f = w; f < n; f += workers) await shot(p, f / 30, `${dir}${String(f).padStart(5, '0')}.jpg`);
  }));
  const audio = opt('--audio');
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-framerate', '30', '-i', `${dir}%05d.jpg`, ...(audio ? ['-i', audio] : []), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', ...(audio ? ['-c:a', 'copy', '-shortest'] : []), '-movflags', '+faststart', opt('--out') || here + '../out/film.mp4'], { stdio: 'inherit' });
  console.log(`${n} frames`);
}
await browser.close();
