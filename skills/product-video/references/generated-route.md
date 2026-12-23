# Generated route

Everything is built from code: scenes are HTML, narration is text-to-speech, the render is an MP4. Changing a line means editing the script and rendering again.

Below, `$SKILL_DIR` is this skill's folder (the one containing `SKILL.md`).

## Tools

| Tool | Purpose |
|---|---|
| [HyperFrames](https://github.com/heygen-com/hyperframes), pinned to 0.9.69 | Turns HTML compositions animated with GSAP into MP4. Needs Node 22+ |
| Kokoro TTS ([kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) 0.4.9) and espeak-ng | Narration voice |
| ffmpeg and ffprobe | Cutting, mixing, QA |
| [uv](https://github.com/astral-sh/uv) | Runs the narration script with its Python dependencies |

Ask the user before installing anything or downloading the model.

## Setup (macOS)

```bash
brew install ffmpeg espeak-ng uv
```

Download the two model files (about 354 MB) into a `models/` folder:

```bash
mkdir -p models && curl -L --fail -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
```

```bash
curl -L --fail -o models/voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

Turn HyperFrames telemetry off in every shell that runs it:

```bash
export HYPERFRAMES_NO_TELEMETRY=1
```

On Linux, install ffmpeg and espeak-ng with your package manager. If Kokoro can't find espeak-ng, set `ESPEAK_LIB` and `ESPEAK_DATA`. Only macOS has been tested.

## 1. Choose a voice

Render one sentence in several voices and let the user listen:

```bash
uv run "$SKILL_DIR/scripts/narrate.py" --compare "One sentence from the script." --models models --out samples
```

`af_heart` is a good default.

## 2. Generate the narration first

Write `scenes.json` (format in [script-template.md](script-template.md)), then:

```bash
uv run "$SKILL_DIR/scripts/narrate.py" scenes.json --models models --out audio
```

This writes one WAV per scene, `audio/durations.json` with each scene's `start` and `duration`, and `audio/captions.srt`. **A scene lasts as long as its voice clip plus its pad**, so animations are timed to the speech, never to guesses. Check the printed total against the length limit before building anything. Fix mispronounced words with `pronounce`.

## 3. Write a scene generator

Write one script in the project (`gen.mjs`) that reads `durations.json` and writes the HyperFrames project: `index.html` plus `compositions/<id>.html`. Define each scene as data:

```js
scene({
  id: 'problem',
  bg: '#101828',
  build: (d) => ({ html, js, sfx: [['whoosh', 0.2]] }),   // d = scene duration
})
```

In `index.html`, each scene is mounted like this, with its narration beside it:

```html
<div id="root" data-composition-id="main" data-start="0" data-duration="165" data-width="1920" data-height="1080">
  <div data-composition-id="problem" data-composition-src="compositions/problem.html"
       data-start="10.2" data-duration="24.6" data-track-index="1"></div>
  <audio id="vo-problem" src="audio/problem.wav" data-start="10.2" data-duration="24" data-volume="1"></audio>
</div>
```

Use the scene's ID as `data-composition-id`: the teaser helper finds scenes by it.

Read the format reference for your HyperFrames version before writing the generator (`npx hyperframes@0.9.69 docs compositions`).

- One GSAP timeline per scene, using the brand fonts, colours and icons.
- Text at least 26–28 px at 1920×1080. Smaller only for long terminal output.
- Every scene is complete on its first frame, so there's no empty or black flash between scenes.
- Regenerate after every edit (`node gen.mjs`). Never hand-edit the generated HTML.

## 4. Check before rendering

```bash
npx hyperframes@0.9.69 lint
```

```bash
npx hyperframes@0.9.69 check --json
```

```bash
npx hyperframes@0.9.69 snapshot --at 9.2,21.6,46.8,61
```

Look at the stills for overlapping or clipped text and anything off-brand, and fix it in `gen.mjs`.

## 5. Render

```bash
npx hyperframes@0.9.69 render --quality looks -o render-nomusic.mp4 > render.log 2>&1
```

A full render takes several minutes. Run it in the background and read `render.log` when it finishes.

## 6. Add music

```bash
"$SKILL_DIR/scripts/mix_music.sh" render-nomusic.mp4 music.mp3 final.mp4
```

The track loops under the voice, and sidechain compression lowers it whenever the voice is speaking. The optional fourth argument is the music volume (default `0.09`). One quiet track is enough; check its licence.

Kokoro narration is quiet (about −25 dB mean), so normalise the loudness after mixing:

```bash
ffmpeg -i final.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k final-loud.mp4
```

Do the same for the teaser, and run QA on the normalised files.

## Captions

Upload `audio/captions.srt` with the full video, where the platform accepts subtitle files. Its timings come from `durations.json`, so it matches the render only if scenes start where that file says. Lines within a scene are timed by text length, so play it through once. It doesn't match the teaser, whose timings differ.

## 7. Cut the teaser

```bash
"$SKILL_DIR/scripts/slice_teaser.py" index.html --list
```

```bash
"$SKILL_DIR/scripts/slice_teaser.py" index.html render-nomusic.mp4 teaser-nomusic.mp4 --scenes reveal,problem,product,end
```

```bash
"$SKILL_DIR/scripts/mix_music.sh" teaser-nomusic.mp4 music.mp3 teaser.mp4
```

Slice the music-free render, so the music isn't chopped at each cut.

Then run the final QA in [qa.md](qa.md).
