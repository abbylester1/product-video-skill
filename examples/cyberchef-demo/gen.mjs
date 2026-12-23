// Writes index.html: the recording in a window, zoomed to whatever the narration is about.
import { readFileSync, writeFileSync } from 'node:fs'

const { scenes, total_seconds: total } = JSON.parse(readFileSync('audio/durations.json', 'utf8'))
const { viewport: vp, boxes } = JSON.parse(readFileSync('capture/boxes.json', 'utf8'))
const at = Object.fromEntries(scenes.map((s) => [s.id, s]))
const W = 1680, k = W / vp.width, H = Math.round(vp.height * k)
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;')

// A camera position that centres the point (x, y) of the page at this scale, without showing past an edge.
const view = (s, x, y) => ({
  scale: s,
  x: Math.round(Math.min(0, Math.max(W - W * s, W / 2 - x * k * s))),
  y: Math.round(Math.min(0, Math.max(H - H * s, H / 2 - y * k * s))),
})
const full = view(1, 0, 0)
const steps = view(1.55, 0, 200)
const result = view(1.5, vp.width, boxes.output.y + 100)
const moves = [
  [at.paste.start + 1.0, view(1.6, vp.width, 120)],
  [at.decode.start, steps],
  [at.decode.start + 2.9, result],
  [at.unzip.start, steps],
  [at.unzip.start + 2.3, result],
  [at.tidy.start, steps],
  [at.tidy.start + 2.3, result],
  [at.read.start, full],
  [at.read.start + 1.4, view(1.7, boxes.big.x + 200, boxes.big.y + 190)],
  [at.private.start, view(1.25, boxes.big.x + 300, boxes.big.y + 200)],
]

const chapters = [['decode', '01', 'Decode'], ['unzip', '02', 'Unzip'], ['tidy', '03', 'Tidy'], ['read', '04', 'Read']]
const seconds = (s) => s.split(/[:,]/).reduce((a, v, i) => a + Number(v) * [3600, 60, 1, 0.001][i], 0)
const cues = readFileSync('audio/captions.srt', 'utf8').trim().split('\n\n').map((b) => {
  const [, times, ...text] = b.split('\n')
  const [start, end] = times.split(' --> ').map(seconds)
  return { start, end, text: text.join(' ') }
})
const clip = (id, cls, start, dur, track, inner) => `<div id="${id}" class="clip ${cls}" data-start="${start.toFixed(3)}" data-duration="${dur.toFixed(3)}" data-track-index="${track}">${inner}</div>`
const end = at.end

writeFileSync('index.html', `<!doctype html>
<html lang="en"><head><meta charset="UTF-8" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
html, body { margin:0; width:1920px; height:1080px; overflow:hidden; background:#24201c; font-family:Inter, sans-serif; }
#root { position:relative; width:1920px; height:1080px; background:linear-gradient(135deg,#2b2520,#201c19); }
.win { position:absolute; left:120px; top:66px; width:${W}px; border-radius:20px; overflow:hidden; box-shadow:0 30px 90px rgba(0,0,0,.55); background:#fff; }
.bar { height:60px; background:#2a2521; color:#cfc6ba; font-size:28px; display:flex; align-items:center; gap:10px; padding:0 22px; }
.bar i { width:16px; height:16px; border-radius:50%; background:#6b625a; } .bar span { margin-left:14px; }
.screen { width:${W}px; height:${H}px; overflow:hidden; position:relative; }
.cam { position:absolute; left:0; top:0; width:${W}px; height:${H}px; transform-origin:0 0; }
.cam video { width:100%; height:100%; display:block; }
.chapter { position:absolute; right:140px; top:73px; font-size:28px; font-weight:700; color:#24201c; background:#ffb454; border-radius:30px; padding:5px 24px; z-index:5; }
.cap { position:absolute; left:0; right:0; bottom:28px; text-align:center; z-index:20; font:600 40px/1.4 Inter, sans-serif; }
.cap span { display:inline-block; max-width:1500px; background:#faf6f0; color:#24201c; border-radius:18px; padding:12px 30px; box-shadow:0 10px 30px rgba(0,0,0,.45); }
.card { position:absolute; inset:0; z-index:10; background:linear-gradient(135deg,#2b2520,#201c19); color:#f7f3ec; display:flex; flex-direction:column; align-items:center; justify-content:center; padding-bottom:110px; }
.card h1 { font-size:150px; margin:0 0 16px; } .card p { font-size:44px; margin:10px 0; } .card .url { color:#ffb454; font-weight:700; } .card .note { font-size:32px; color:#d6cec3; margin-top:44px; }
</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-width="1920" data-height="1080">
  <div class="win"><div class="bar"><i></i><i></i><i></i><span>Screen recording of gchq.github.io/CyberChef · made-up sample data</span></div>
    <div class="screen"><div class="cam" id="cam"><video id="screen" src="capture/screen.mp4" muted playsinline data-start="0" data-duration="${total}" data-track-index="0"></video></div></div></div>
  ${chapters.map(([id, n, name], i) => clip(`ch-${id}`, 'chapter', at[id].start, at[id].duration - 0.01, 4, `${n} ${name}`)).join('\n  ')}
  ${clip('card', 'card', end.start, end.duration, 5, `<h1 id="t1">CyberChef</h1><p class="url" id="t2">gchq.github.io/CyberChef</p><p id="t3">Free and open source</p><p class="note" id="t4">Unofficial demo, not made or endorsed by GCHQ · Voice is text-to-speech</p>`)}
  ${scenes.map((t) => `<audio id="vo-${t.id}" src="audio/${t.file}" data-start="${t.start}" data-duration="${t.voice_seconds}" data-track-index="2" data-volume="1"></audio>`).join('\n  ')}
  ${cues.map((c, i) => clip(`cap-${i}`, 'cap', c.start, c.end - c.start - 0.01, 3, `<span>${esc(c.text)}</span>`)).join('\n  ')}
</div>
<script>
  const tl = gsap.timeline({ paused: true })
  for (const [at, v] of ${JSON.stringify(moves)}) tl.to('#cam', { ...v, duration: 0.7, ease: 'power2.inOut' }, at)
  tl.from(['#t1', '#t2', '#t3', '#t4'], { y: 50, duration: 0.6, stagger: 0.15, ease: 'back.out(1.6)' }, ${end.start})
  window.__timelines = window.__timelines || {}
  window.__timelines.main = tl
</script>
</body></html>
`)
console.log(`wrote index.html (${total}s)`)
