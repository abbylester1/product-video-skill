# Founder route

Two founders on camera beside the product screen. Each records alone, on a phone or a laptop; the edit puts them in one frame.

Layout, 2560×1440: screen panel on the left (2000×1125), two portrait tiles on the right (428×550), captions under the panel. Scripts are in `${CLAUDE_SKILL_DIR}/founder/`. They need ffmpeg, Python with numpy and Pillow, and Playwright with Chrome. `person_mask.swift` needs macOS.

## What to ask each speaker for

- Face only, camera at eye level, the script directly under the lens.
- Light in front of the face, nothing bright behind.
- One second of silence between lines, so lines can be cut apart.
- Five seconds looking at the camera, silent, mouth closed. This is what plays while the other person talks.
- If a line goes wrong: pause and say the whole line again. Do not restart the recording.

## Steps

1. **Transcribe** each recording with timestamps (Whisper is enough). Captions are your reading of it: ask the speaker to check them.
2. **Clean the audio** to one WAV per speaker. Do not use an automatic leveller on a noisy room: it lifts the noise to speech level. Use a fixed gain, a denoiser and a gate, then normalise.
3. **Capture the screens from a real run.** Hide site navigation and footer, take full-page screenshots at 3× device scale in a 960-wide window, and save the page boxes of everything you will point at (tabs, buttons, rows, stat cards) to `screens/boxes.json`: `{ "<screen>": { "<name>": [x, y, w, h] }, "_shared": { "tab:Rules": [...] } }`, in CSS pixels.
4. **Make each tile** (428×550, raw rgb24, 30 fps).
   - Same backdrop for both: cut the second speaker out and place them on the first speaker's backdrop.
     ```bash
     swiftc -O ${CLAUDE_SKILL_DIR}/founder/person_mask.swift -o person_mask
     ```
     ```bash
     python3 ${CLAUDE_SKILL_DIR}/founder/person_tile.py frames masks backdrop.png b_tile.raw
     ```
   - Match the light by eye on stills from both tiles, side by side, before rendering.
5. **Write `edit.json`** from `founder/edit.example.json`. Times are seconds in each speaker's own recording, so a retake only changes that speaker's numbers.
   - `segments`: who speaks, from when to when, in film order.
   - `events`, per segment: `scr` switches screen, `cam` moves the view (`full`, a `box`, or `fit` around named boxes), `click` draws the cursor onto a named box, `term` shows a terminal card.
   - `loops`: the silent stretch of each speaker that plays while they listen.
6. **Render the layers, then the film.** Render 20 seconds first and look at it.
   ```bash
   python3 ${CLAUDE_SKILL_DIR}/founder/layers.py edit.json
   ```
   ```bash
   python3 ${CLAUDE_SKILL_DIR}/founder/render.py edit.json draft.mp4 20
   ```
7. **Final QA** as in [qa.md](qa.md).

## Opening, music and a faster render

- Render the full film in parallel sections. The picture is the same as a single run.
  ```bash
  ${CLAUDE_SKILL_DIR}/founder/render_all.sh edit.json film.mp4 4
  ```
- **Opening:** five seconds, full screen, from `brand` and `opening` in the edit file. Keep it calm: headline, one line, three figures at most. Label the figures and be able to source each one.
  ```bash
  python3 ${CLAUDE_SKILL_DIR}/founder/opening.py edit.json opening.mp4
  ```
- **Music:** a synthesised pad, so there is nothing to license. Any other track needs its licence checked.
  ```bash
  python3 ${CLAUDE_SKILL_DIR}/founder/music.py music.wav
  ```
- **Join:** the bed sits about 16 dB under the voices. You get one file with music and one without. Send the user the music alone first: they have to judge it by ear.
  ```bash
  ${CLAUDE_SKILL_DIR}/founder/finish.sh opening.mp4 film.mp4 music.wav final
  ```

## What the renderer does for you

- The listener keeps moving: their silent stretch plays forward and back, eased at both ends.
- Hand-overs cross-fade between that loop and the live take. Cuts inside one speaker's take are softened over four frames.
- For a speaker with `trim_pauses`, pauses longer than half a second are shortened.
- The screen view glides between positions and cross-fades between screens. The cursor is drawn; say so if anyone asks.

## Optional: a speaker who read from the screen

`founder/gaze.py` lifts the head and eyes toward the camera with [LivePortrait](https://github.com/KlingAIResearch/LivePortrait). A retake with the script under the lens looks better.

- It runs at about one frame a second on an Apple laptop. Pass only the frame ranges the film uses; repeated webcam frames are reused.
- The lift follows the gaze: full while the speaker reads, none when they already look at the camera. A fixed lift pushes their eyes to the ceiling.
- Eye opening is capped and smoothed, or the eyes pop wide on some frames. Blinks are left alone.
- Before the full run, test about 14 frames spread over the whole take, including ones where the speaker looks up. Five seconds from one place will miss this.
- LivePortrait's code is MIT. The InsightFace detection models it downloads are for non-commercial research only. Tell the user before using the result in anything commercial.

## Honesty

- Screens and terminal output come from a real run. The terminal card re-sets real output in the film's type; it is not a filmed terminal.
- Tell the viewer or the user about any changed backdrop, gaze correction or skin smoothing if they ask how it was made. Do not use a cloned voice.
