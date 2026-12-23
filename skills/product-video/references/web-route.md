# Website-look route

A film that looks like the company's website: its real components, fonts, colours and background, animated in React and screenshotted frame by frame, over the narration and sound. Use it when the company has a website or app with a clear design. Worked example: `examples/avinya-film/` in the skill's repo. It needs that company's site files, so copy the method, not the assets.

## Needs

Node, ffmpeg, Chrome, and `uv` with the Kokoro model files ([setup](generated-route.md#setup-macos)) for the voice. npm packages: `react`, `react-dom`, `motion`, `esbuild`, `playwright-core`. Ask before installing or downloading anything.

## Order of work

The five approval stops in SKILL.md apply.

1. **Script.** One idea per line, in `script.json` (same format as the [cinematic route](cinematic-route.md)). Voice it with `narrate_lines.py` and `build_narration.py`; `audio/timing.json` then drives every scene and effect. Let each number be on screen as its final value: a counter that starts at 0% reads as a wrong claim in a paused frame.
2. **Components.** Capture them from the site at their real proportions: clone the element with its ancestors so scoped styles apply, then screenshot each state as its own image (`ui/components.mjs`). Use invented company and person names, and check no real customer data is in them.
3. **Look.** Copy the site's background, type and colours. One type scale across all scenes: headline about 88px at 1080p, supporting text 34px. Small logo at top left, plain dark captions, nothing overlapping. **Stills stop.**
4. **Animate.** `window.frame(t)` must draw the same picture for the same `t`: no CSS transitions or timers. Use Motion's `spring` as a function of time (`ui/film.tsx`), then `ui/film.mjs` screenshots 30 frames a second and encodes them. `--probe 2,18` renders single frames.
5. **Sound.** Music and effects are optional. Use files whose licence allows the use (for example Pixabay; check each one), keep the files out of the repo, and place few, quiet effects on real events (`ui/sfx.py`). Mix with `cinematic/scripts/mix_soundtrack.py`, and copy the mixed audio into the video without re-encoding it: a second encode can push the peaks past 0 dB.
6. **Check.** Run `final_qa.sh`, look at frames from across the film, and ask the user to listen: you can't.

## Say to the user

Screens made from website components can pass for the product. Unless they are the product's real screens, say that in the video or tell the user that viewers may assume it.
