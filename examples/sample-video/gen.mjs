// Writes the HyperFrames project from audio/ and logs/. Every terminal line shown is read from logs/.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs'

const { scenes: timing, total_seconds: total } = JSON.parse(readFileSync('audio/durations.json', 'utf8'))
const script = JSON.parse(readFileSync('scenes.json', 'utf8')).scenes
const GSAP = 'https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js'
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;')
const read = (f) => (existsSync(f) ? readFileSync(f, 'utf8').trimEnd().split('\n') : ['(not captured yet)'])

const narrate = read('logs/narrate.txt').filter((l) => /voice|^total/.test(l))
const qa = read('logs/qa.txt').filter((l) => /^(PASS|WARN|FAIL)/.test(l))
const teaser = read('logs/teaser.txt')
const srt = read('audio/captions.srt').slice(0, 7)

const colour = (l) => (l.startsWith('PASS') ? '#5ee0a0' : l.startsWith('WARN') ? '#ffc857' : l.startsWith('FAIL') ? '#ff7b72' : '#ece7e0')
const term = (cmd, lines, style = '', cls = 'a') => `<div class="win ${cls}" style="${style}"><div class="bar"><i></i><i></i><i></i><span>Replay of a real run · paths shortened</span></div>
  <div class="term"><div class="line cmd">$ ${esc(cmd)}</div>${lines.map((l) => `<div class="line" style="color:${colour(l)}">${esc(l) || '&nbsp;'}</div>`).join('')}</div></div>`
const chapter = (n, name) => `<div class="chapter"><b>${n}</b>${name}</div>`

// html: the scene. cam: [fraction of the voice clip, scale, x, y] camera moves.
const scenes = {
  reveal: { cam: [[0, 1.0, 0, 0], [1, 1.09, 0, 0]], html: `<div class="hero"><h1>product-video</h1><p>Product demo videos, from a script</p><div class="chips"><span>Script</span><span>Voice</span><span>Check</span><span>Teaser</span></div></div>` },
  script: { chapter: chapter('01', 'Write it'), cam: [[0, 1.0, 0, 0], [0.4, 1.08, 20, 0], [1, 1.09, -20, 0]], focus: [[0.05, '.a', '.b'], [0.55, '.b', '.a']], html:
    `<div class="win a" style="left:110px;top:220px;width:930px"><div class="bar"><i></i><i></i><i></i><span>scenes.json · this video's script</span></div><div class="term small">${script.slice(0, 4).map((s) => `<div class="line"><em>${s.id}</em>${esc(s.say)}</div>`).join('')}</div></div>
     <div class="card b" style="left:1100px;top:250px;width:710px"><h3>Honesty checklist</h3>${['Anything simulated is said aloud', 'Illustrative numbers are labelled', "No claim you can't back up", 'No keys or personal data on screen'].map((t) => `<div class="line tick">${t}</div>`).join('')}</div>` },
  voice: { chapter: chapter('02', 'Voice it'), cam: [[0, 1.0, 0, 0], [0.4, 1.08, 20, 10], [1, 1.09, -20, 10]], focus: [[0.05, '.a', '.b'], [0.45, '.b', '.a']], html:
    `${term('narrate.py scenes.json --out audio', narrate, 'left:110px;top:240px;width:960px')}
     <div class="win b" style="left:1110px;top:240px;width:700px"><div class="bar"><i></i><i></i><i></i><span>audio/captions.srt</span></div><div class="term small">${srt.map((l) => `<div class="line">${esc(l) || '&nbsp;'}</div>`).join('')}</div></div>` },
  check: { chapter: chapter('03', 'Check it'), cam: [[0, 1.0, 0, 0], [0.4, 1.08, 20, 10], [1, 1.09, -20, 10]], focus: [[0.05, '.a', '.b'], [0.74, '.b', '.a']], html:
    `${term('final_qa.sh draft.mp4 --min 30 --max 60', qa, 'left:100px;top:250px;width:900px')}
     ${existsSync('logs/contact.jpg') ? '<div class="card sheet b" style="left:1050px;top:250px;width:770px"><h3>Contact sheet of the draft</h3><img src="logs/contact.jpg" /></div>' : ''}` },
  teaser: { chapter: chapter('04', 'Cut it'), cam: [[0, 1.0, 0, 0], [0.4, 1.18, 0, 40], [1, 1.22, 0, 40]], html:
    term('slice_teaser.py index.html draft.mp4 teaser.mp4 --scenes reveal,check,end', teaser, 'left:260px;top:280px;width:1400px') +
    `<div class="strip">${timing.map((t) => `<span class="${['reveal', 'check', 'end'].includes(t.id) ? 'pick' : ''}">${t.id}<small>${t.duration.toFixed(1)}s</small></span>`).join('')}</div>` },
  end: { cam: [[0, 1.0, 0, 0], [1, 1.08, 0, 0]], html: `<div class="hero"><h1>Make your own</h1><p class="url">github.com/abbylester1/product-video-skill</p><p class="note">Free · MIT licensed · Voice is text-to-speech</p></div>` },
}

const css = (id) => {
  const s = `[data-composition-id="${id}"]`
  return `
  ${s} .stage { position:absolute; inset:0; overflow:hidden; background:linear-gradient(135deg,#24201c,#2b2520 55%,#1f1c19); color:#f7f3ec; font-family:Inter, sans-serif; }
  ${s} .blob { position:absolute; width:900px; height:900px; border-radius:50%; filter:blur(90px); opacity:.22; }
  ${s} .b1 { background:#e8871e; left:-200px; top:-300px; } ${s} .b2 { background:#a9512b; right:-250px; bottom:-350px; }
  ${s} .cam { position:absolute; inset:0; }
  ${s} .chapter { position:absolute; left:100px; top:80px; font-size:40px; font-weight:700; background:#fff; color:#24201c; border-radius:40px; padding:14px 34px 14px 16px; z-index:3; }
  ${s} .chapter b { background:#b4560f; color:#fff; border-radius:30px; padding:4px 18px; margin-right:18px; }
  ${s} .hero { position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center; padding-bottom:90px; }
  ${s} h1 { font-size:160px; margin:0 0 20px; } ${s} .hero p { font-size:52px; margin:0; }
  ${s} .chips { display:flex; gap:26px; margin-top:56px; } ${s} .chips span { font-size:40px; border:3px solid #ffb454; border-radius:40px; padding:14px 36px; }
  ${s} .url { color:#ffb454; font-weight:700; } ${s} .hero p.note { font-size:32px; color:#d6cec3; margin-top:50px; }
  ${s} .win, ${s} .card { box-sizing:border-box; position:absolute; border-radius:22px; overflow:hidden; box-shadow:0 30px 80px rgba(0,0,0,.45); }
  ${s} .win { background:#14110f; }
  ${s} .bar { background:#2a2521; padding:16px 22px; font-size:28px; color:#cfc6ba; display:flex; gap:10px; align-items:center; }
  ${s} .bar i { width:16px; height:16px; border-radius:50%; background:#6b625a; } ${s} .bar i:first-child { background:#ff6159; } ${s} .bar i:nth-child(2) { background:#ffbd2e; } ${s} .bar i:nth-child(3) { background:#28c941; }
  ${s} .bar span { margin-left:14px; }
  ${s} .term { padding:30px 34px; font:28px/1.75 Menlo, monospace; white-space:pre-wrap; }
  ${s} .term.small { font-size:28px; line-height:1.45; } ${s} .term.small em { display:block; color:#ffb454; font-style:normal; }
  ${s} .cmd { color:#b8aea2; }
  ${s} .card { background:#faf6f0; color:#24201c; padding:36px 44px; } ${s} h3 { font-size:38px; margin:0 0 20px; }
  ${s} .tick { font-size:32px; line-height:2.2; } ${s} .tick::before { content:'✓ '; color:#12976a; font-weight:700; }
  ${s} .strip { position:absolute; left:260px; top:640px; width:1400px; display:flex; gap:14px; }
  ${s} .strip span { flex:1; text-align:center; font-size:32px; padding:28px 0; border-radius:18px; background:rgba(255,255,255,.12); }
  ${s} .strip .pick { background:#ffb454; color:#24201c; font-weight:700; } ${s} .strip small { display:block; font-size:28px; opacity:.8; }
  ${s} .sheet img { width:100%; display:block; border:1px solid #e2d9cc; }`
}

const page = (t) => {
  const { html, cam, chapter: ch = '' } = scenes[t.id]
  return `<template id="${t.id}-template">
<div data-composition-id="${t.id}" data-width="1920" data-height="1080" data-duration="${t.duration}">
  <div class="stage"><div class="blob b1"></div><div class="blob b2"></div><div class="cam">${html}</div>${ch}</div>
  <style>${css(t.id)}</style>
  <script src="${GSAP}"></script>
  <script>
    (function () {
      const q = (s) => '[data-composition-id="${t.id}"] ' + s
      const tl = gsap.timeline({ paused: true })
      const cam = ${JSON.stringify(cam)}
      cam.slice(1).forEach((k, i) => {
        const from = cam[i][0] * ${t.voice_seconds}
        tl.to(q('.cam'), { scale: k[1], x: k[2], y: k[3], duration: k[0] * ${t.voice_seconds} - from, ease: 'power1.inOut' }, from)
      })
      for (const [at, on, off] of ${JSON.stringify(scenes[t.id].focus || [])}) {
        tl.to(q(on), { opacity: 1, duration: 0.3 }, at * ${t.voice_seconds})
        tl.to(q(off), { opacity: 0.6, duration: 0.3 }, at * ${t.voice_seconds})
      }
      if (document.querySelector(q('.strip'))) tl.from(q('.strip span'), { y: 40, duration: 0.35, stagger: 0.12, ease: 'back.out(2)' }, 0.5)
      tl.to(q('.b1'), { x: 500, y: 260, duration: ${t.duration}, ease: 'none' }, 0)
      tl.to(q('.b2'), { x: -520, y: -240, duration: ${t.duration}, ease: 'none' }, 0)
      // Move only, never fade from zero: windows are complete on the first frame.
      if (document.querySelector(q('.win, .card'))) tl.from(q('.win, .card'), { y: 60, duration: 0.45, ease: 'power3.out' }, 0)
      if (document.querySelector(q('.hero'))) tl.from(q('.hero > *'), { y: 50, duration: 0.6, stagger: 0.18, ease: 'back.out(1.6)' }, 0)
      const lines = document.querySelectorAll(q('.line'))
      if (lines.length) tl.from(lines, { opacity: 0, x: -18, duration: 0.2, stagger: ${(t.voice_seconds * 0.55).toFixed(2)} / lines.length }, 0.35)
      window.__timelines = window.__timelines || {}
      window.__timelines['${t.id}'] = tl
    })()
  </script>
</div>
</template>
`
}

mkdirSync('compositions', { recursive: true })
for (const t of timing) writeFileSync(`compositions/${t.id}.html`, page(t))

const seconds = (s) => s.split(/[:,]/).reduce((a, v, i) => a + Number(v) * [3600, 60, 1, 0.001][i], 0)
const cues = readFileSync('audio/captions.srt', 'utf8').trim().split('\n\n').map((b) => {
  const [, times, ...text] = b.split('\n')
  const [start, end] = times.split(' --> ').map(seconds)
  return { start, end, text: text.join(' ') }
})

const hosts = timing.map((t) => `  <div id="s-${t.id}" data-composition-id="${t.id}" data-composition-src="compositions/${t.id}.html" data-start="${t.start}" data-duration="${t.duration}" data-track-index="1"></div>
  <audio id="vo-${t.id}" src="audio/${t.file}" data-start="${t.start}" data-duration="${t.voice_seconds}" data-track-index="2" data-volume="1"></audio>`).join('\n')
const captions = cues.map((c, i) => `  <div id="cap-${i}" class="clip cap" data-start="${c.start.toFixed(3)}" data-duration="${(c.end - c.start - 0.01).toFixed(3)}" data-track-index="3"><span>${esc(c.text)}</span></div>`).join('\n')

writeFileSync('index.html', `<!doctype html>
<html lang="en"><head><meta charset="UTF-8" /><script src="${GSAP}"></script>
<style>html, body { margin:0; width:1920px; height:1080px; overflow:hidden; background:#24201c; }
.cap { position:absolute; left:0; right:0; bottom:44px; text-align:center; z-index:10; font:600 40px/1.4 Inter, sans-serif; }
.cap span { display:inline-block; max-width:1500px; background:#fff; color:#24201c; border-radius:18px; padding:14px 30px; box-shadow:0 10px 30px rgba(0,0,0,.35); }</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-width="1920" data-height="1080">
${hosts}
${captions}
</div>
<script>window.__timelines = window.__timelines || {}; window.__timelines.main = gsap.timeline({ paused: true })</script>
</body></html>
`)
console.log(`wrote index.html (${timing.length} scenes, ${total}s)`)
