# Final QA

Run on every output, from either route. `$SKILL_DIR` is this skill's folder.

```bash
"$SKILL_DIR/scripts/final_qa.sh" final.mp4 --min 120 --max 240
```

Use the target's real limits. For a 35 s teaser, something like `--min 25 --max 45`.

| Check | What it does | If it fails |
|---|---|---|
| Length | Compares duration with `--min` and `--max` | Trim the script, don't speed up |
| Black frames | `blackdetect` for gaps of 0.03 s or more | Make each scene complete on its first frame. A very dark slide with little on it can also trigger this: look at the timestamp |
| Voice level | Mean volume of an 8 s window; warns outside −20 to −16 dB | Point `--voice-at` at a spot with speech first. If it's still quiet, normalise (below) |
| Contact sheet | 15 frames in one image | Look for typos, clipped text, leftover URLs, private data |

To raise or lower the overall loudness without re-encoding the picture:

```bash
ffmpeg -i final.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k final-loud.mp4
```

## What a script can't check

Watch the whole video once with sound. Then go through the [honesty checklist](script-template.md#honesty-checklist) against what's actually on screen and said.
