# Cinematic route

One camera move over one designed board: large type, cards, your photos and screenshots, counters and routes, each landing on the spoken word. Frames are drawn in Python (Skia). No generated video. Engine origin and licence: [cinematic/NOTICE.md](../cinematic/NOTICE.md).

Use it for company films, launches and explainers. To show software being used, record the real product instead.

## Setup

Needs `uv` and ffmpeg, plus the Kokoro model files ([setup](generated-route.md#setup-macos)). The first run downloads the Python packages in `cinematic/requirements.txt`; ask before doing that.

```bash
C=${CLAUDE_SKILL_DIR}/cinematic
run() { uv run -q --python 3.12 --with-requirements "$C/requirements.txt" python "$@"; }
run "$C/scripts/check_setup.py"
run "$C/scripts/new_project.py" my-film --title "Title"
```

## Project files

- `script.json`: sections (`takes`) of lines. Each line has `id`, `text` (shown), `spoken` (numbers as words), `hero` (what the camera is on) and `typed` (words drawn on screen). `fact_notes` holds one source per claim.
- `scene.py`: `build_film(doc)` places items and camera keys. `doc.L(i)` and `doc.E(i)` are a line's start and end; `doc.W(i, "word")` is when a word is spoken.
- `photos.json` and `assets/photos/`: your screenshots and photos.

Items: `BigText`, `Card`, `Counter`, `Print` (a photo or screenshot), `Route`, `PenMark`, `Stamp`. Looks: `studio`, `charcoal`, `paper`, `wall`, `slate`, `blueprint`, `night`. Use the brand's colour as the accent.

## Order of work

File paths given to the engine's scripts are relative to the project folder.

Stop for approval where marked (see the five stops in SKILL.md).

1. Write `script.json`. One idea per line, 4–18 words, about 150 words a minute of film.
2. `run "$C/scripts/make_beats.py" --project my-film` and fix its warnings. **Storyboard stop:** show `beats.md`.
3. Voice it and build the timing. It is free and local, so redo it whenever the words change:
   ```bash
   uv run "$C/scripts/narrate_lines.py" --project my-film --models ./models
   run "$C/scripts/build_narration.py" --project my-film
   run "$C/scripts/prep_assets.py" --project my-film
   ```
4. Write `scene.py`, then render single frames at the times that matter:
   ```bash
   run "$C/scripts/render.py" --project my-film --size 1280x720 --probe 2,8,14
   ```
   **Look stop:** show 2–3 stills. Don't render video before this is approved.
5. Effects and mix, then the first 30 seconds:
   ```bash
   run "$C/scripts/render.py" --project my-film --cues
   run "$C/scripts/build_sfx.py" --project my-film
   run "$C/scripts/mix_soundtrack.py" --project my-film
   run "$C/scripts/render.py" --project my-film --size 1280x720 --t1 30 --out out/draft.mp4 --audio audio/mix.m4a
   ```
   Add `--music track.mp3` to `mix_soundtrack.py` for a score, with a licence you can name. **Draft stop.**
6. Full render and captions:
   ```bash
   run "$C/scripts/render.py" --project my-film --out out/final.mp4 --audio audio/mix.m4a
   run "$C/scripts/burn_captions.py" --project my-film --video out/final.mp4 --audio audio/mix.m4a --style clean --out out/captioned.mp4
   ${CLAUDE_SKILL_DIR}/scripts/final_qa.sh my-film/out/captioned.mp4 --min 20 --max 100
   ```

## Product windows

Use the company's own screens, captured from their website or app. For a film that looks like the website itself, use the [website-look route](web-route.md).

## Check on the stills and the final

- Keep the bottom quarter of the frame clear; captions go there.
- Read the captions: a long line can leave one word on its own. Shorten the line.
- The film fades from and to black, so `final_qa.sh` reports black frames in the first and last quarter second. Any other black frame is a real fault.
- A card or document drawn by code must not pass for a real screenshot or record.
