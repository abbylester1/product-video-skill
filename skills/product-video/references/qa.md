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
| Loudness | Integrated loudness of the whole video; warns outside −18 to −14 LUFS | Normalise (below) |
| True peak | Highest peak of the whole video; warns above −1 dBFS | Normalise (below) |
| Contact sheet | 15 frames in one image | Look for typos, clipped text, leftover URLs, private data |

To raise or lower the overall loudness without re-encoding the picture:

```bash
ffmpeg -i final.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k final-loud.mp4
```

## Privacy check

The script can't read what's on screen, and the contact sheet is too small to read a key. Export a full-size frame every 3 seconds and look through them:

```bash
mkdir -p qa-frames && ffmpeg -i final.mp4 -vf fps=1/3 qa-frames/%03d.png
```

Look for:

- API keys, tokens, passwords and `.env` contents
- Wallet addresses, private keys and seed phrases
- Real names, emails, phone numbers and customer data
- Home-folder paths and usernames in terminal prompts
- Notifications, bookmarks and other tabs

Anything that shows for under 3 seconds can slip between frames, so also check those moments while watching. If something leaked, re-record or re-render that scene, and rotate any exposed key.

## What a script can't check

Watch the whole video once with sound. Then go through the [honesty checklist](script-template.md#honesty-checklist) against what's actually on screen and said.
