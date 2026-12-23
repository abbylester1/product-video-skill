// Records a real CyberChef session in the installed Chrome, paced to audio/durations.json.
// Writes capture/screen.mp4 and capture/boxes.json (where each panel sits, for the zooms).
import { chromium } from 'playwright-core'
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { gzipSync } from 'node:zlib'

const { scenes } = JSON.parse(readFileSync('audio/durations.json', 'utf8'))
const order = { order: 1042, status: 'shipped', items: [{ sku: 'TEA-01', qty: 2 }, { sku: 'MUG-07', qty: 1 }] } // made-up sample data
const sample = gzipSync(JSON.stringify(order)).toString('base64')
const W = 1440, H = 810

rmSync('capture', { recursive: true, force: true })
mkdirSync('capture/frames', { recursive: true })
const browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--force-device-scale-factor=2', `--window-size=${W},${H}`] })
const page = await (await browser.newContext({ viewport: null })).newPage()
await page.goto('https://gchq.github.io/CyberChef/', { waitUntil: 'load' })
await page.waitForSelector('#search', { state: 'visible' })
await page.waitForTimeout(1500)
// A headless browser draws no pointer, so draw one at the real mouse position.
await page.evaluate(() => {
  const dot = document.createElement('div')
  dot.style.cssText = 'position:fixed;left:700px;top:500px;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;background:rgba(232,135,30,.75);border:2px solid #fff;box-shadow:0 1px 6px rgba(0,0,0,.4);z-index:999999;pointer-events:none;transition:transform .12s'
  document.body.appendChild(dot)
  addEventListener('mousemove', (e) => { dot.style.left = e.clientX + 'px'; dot.style.top = e.clientY + 'px' }, true)
  addEventListener('mousedown', () => (dot.style.transform = 'scale(1.8)'), true)
  addEventListener('mouseup', () => (dot.style.transform = 'scale(1)'), true)
})

const cdp = await page.context().newCDPSession(page)
const frames = []
cdp.on('Page.screencastFrame', async ({ data, metadata, sessionId }) => {
  const file = `capture/frames/${String(frames.length).padStart(5, '0')}.jpg`
  writeFileSync(file, Buffer.from(data, 'base64'))
  frames.push({ file, t: metadata.timestamp })
  await cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {})
})
await page.mouse.move(700, 500)
const begin = Date.now() / 1000
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: W * 2, maxHeight: H * 2 })

const until = async (s) => { const ms = (begin + s) * 1000 - Date.now(); if (ms > 0) await page.waitForTimeout(ms) }
const clickOn = async (locator, opts) => {
  const b = await locator.boundingBox()
  await page.mouse.move(b.x + Math.min(b.width / 2, 120), b.y + Math.min(b.height / 2, 60), { steps: 18 })
  await page.mouse.down(); await page.mouse.up()
  if (opts?.double) { await page.waitForTimeout(90); await locator.dblclick({ position: { x: Math.min(b.width / 2, 120), y: b.height / 2 } }) }
}
const addOp = async (name) => {
  await clickOn(page.locator('#search'))
  await page.locator('#search').fill('')
  await page.locator('#search').pressSequentially(name, { delay: 45 })
  const hit = page.locator('#search-results li.operation').filter({ hasText: new RegExp(`^\\s*${name}\\s*$`) }).first()
  await hit.waitFor()
  await page.waitForTimeout(250)
  await clickOn(hit, { double: true })
}

const at = Object.fromEntries(scenes.map((s) => [s.id, s]))
await until(at.paste.start + 0.5)
await clickOn(page.locator('#input-text .cm-content'))
await page.keyboard.insertText(sample)
for (const [id, name] of [['decode', 'From Base64'], ['unzip', 'Gunzip'], ['tidy', 'JSON Beautify']]) {
  await until(at[id].start + 0.3)
  await addOp(name)
}
const boxes = {}
for (const [k, sel] of Object.entries({ operations: '#operations', recipe: '#recipe', input: '#input', output: '#output' })) boxes[k] = await page.locator(sel).boundingBox()
await until(at.read.start + 0.2)
await page.locator('#search').fill('')
await clickOn(page.locator('#maximise-output'))
await page.waitForTimeout(400)
const bigBox = await page.locator('#output-text .cm-content').boundingBox()
await page.mouse.move(980, 560, { steps: 25 })
const last = scenes.at(-1)
await until(last.start + last.duration)
await cdp.send('Page.stopScreencast')
const end = Date.now() / 1000

const output = await page.locator('#output-text .cm-content').innerText()
if (!/status"?: "shipped"/.test(output)) throw new Error(`unexpected output: ${output.slice(0, 200)}`)
boxes.big = bigBox
const viewport = await page.evaluate(() => ({ width: innerWidth, height: innerHeight }))
writeFileSync('capture/boxes.json', JSON.stringify({ viewport, boxes }, null, 2))
await browser.close()

// Chrome only sends a frame when the screen changes, so each frame is held until the next one.
let list = ''
frames.forEach((f, i) => {
  const from = i === 0 ? begin : f.t
  const to = i + 1 < frames.length ? frames[i + 1].t : end
  list += `file 'frames/${f.file.split('/').pop()}'\nduration ${Math.max(to - from, 0.001).toFixed(4)}\n`
})
list += `file 'frames/${frames.at(-1).file.split('/').pop()}'\n`
writeFileSync('capture/list.txt', list)
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'capture/list.txt', '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '16', '-g', '30', '-t', String(last.start + last.duration), 'capture/screen.mp4'])
console.log(`recorded ${frames.length} frames; output checked: status shipped`)
