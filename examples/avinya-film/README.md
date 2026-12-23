# Avinya Labs company film

The source of [the sample video](../../docs/media/avinya.mp4), made with the [website-look route](../../skills/product-video/references/web-route.md). 53 seconds, 1080p, 12 lines.

It will not build from a fresh clone: it captures components, fonts and the background from a local copy of the Avinya Labs website, and the music and effects are downloaded from Pixabay and not stored here. Read it as a worked example.

## Files

| File | What it does |
|---|---|
| `script.json` | The 12 lines, what is said and the source of each claim |
| `brand.py` | Makes the fonts and logo from the website folder |
| `capture.mjs` | Screenshots the case study windows from the live site |
| `ui/components.mjs` | Screenshots website components in each state (`SITE_DIR` sets the site folder) |
| `ui/film.tsx`, `ui/scenes.css` | The scenes |
| `ui/film.mjs` | Renders frames and encodes the video |
| `ui/sfx.py` | Places the sound effects |

## Build order

Run `npm install` in `../cyberchef-demo` (for Playwright) and in `ui/`, then from this folder, with `C=../../skills/product-video/cinematic`:

```bash
uv run brand.py "/path/to/website" && node capture.mjs && (cd ui && npm run components)
uv run $C/scripts/narrate_lines.py --project . --models /path/to/models && python3 $C/scripts/build_narration.py --project .
```

Put `music.mp3`, `click.mp3`, `whoosh.mp3` and `chime.mp3` in `audio/pixabay/`, then:

```bash
uv run ui/sfx.py
ffmpeg -y -i audio/pixabay/music.mp3 -t 52.9 -af afade=t=out:st=50.9:d=2 audio/music_cut.wav
uv run --with-requirements $C/requirements.txt $C/scripts/mix_soundtrack.py --project . --voice audio/narration.m4a --music audio/music_cut.wav --sfx audio/sfx.wav --music-db -9 --sfx-db -3 --fade-out 1.5 --out audio/mix.m4a
(cd ui && npm run film -- --audio ../audio/mix.m4a --out ../out/final.mp4)
```

The names, invoices and people on screen are invented. The narration is text-to-speech.
