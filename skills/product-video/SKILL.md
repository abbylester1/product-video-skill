---
name: product-video
description: Make a product demo video and a short teaser cut, either by recording the screen with a teleprompter or by generating it from code (HTML scenes, text-to-speech narration, ducked music) with a final QA pass. Use when the user asks for a demo video, product walkthrough, hackathon or grant submission video, launch teaser or promo, or wants to add narration or background music to one or check it before publishing.
---

# Product video

Make two cuts from one script: a full demo (about 2:45) and a teaser (about 35 s).

Scripts are in `${CLAUDE_SKILL_DIR}/scripts/`. All of them need ffmpeg and ffprobe.

## Workflow

1. **Plan the cuts.** Ask where the video will be used and check that target's length limits.

   | Cut | Length | Words | Use |
   |---|---|---|---|
   | Full demo | 2:00–4:00, aim ~2:45 | ~400 | Submissions, investors, README |
   | Teaser | ~35 s | ~75 | Landing page, social posts |

2. **Write the script** using [references/script-template.md](references/script-template.md). Plan about 140 spoken words a minute. Get the user's approval before producing anything.

3. **Run the honesty checklist** (below) on the script.

4. **Collect assets:** 1920×1080 screens from the real app, real terminal output (keep a saved log as a fallback), logo, fonts, colours, one icon set, and optionally stock B-roll and one quiet music track. Check the licence of every third-party clip and track.

5. **Produce it** by one route. Ask the user which.
   - **Recorded:** the user records and narrates. See [references/recorded-route.md](references/recorded-route.md).
   - **Generated:** HTML scenes rendered with HyperFrames, Kokoro narration. Easier to revise. See [references/generated-route.md](references/generated-route.md).

6. **Add music** (generated route; keep the file without music):
   ```bash
   ${CLAUDE_SKILL_DIR}/scripts/mix_music.sh render-nomusic.mp4 music.mp3 final.mp4
   ```

7. **Cut the teaser** from the full video's scenes, then add music to it:
   ```bash
   ${CLAUDE_SKILL_DIR}/scripts/slice_teaser.py index.html --list
   ```
   ```bash
   ${CLAUDE_SKILL_DIR}/scripts/slice_teaser.py index.html render-nomusic.mp4 teaser-nomusic.mp4 --scenes reveal,problem,product,end
   ```

8. **Final QA** on every output. Text-to-speech narration usually needs its loudness raised first; the command is in [references/qa.md](references/qa.md).
   ```bash
   ${CLAUDE_SKILL_DIR}/scripts/final_qa.sh final.mp4 --min 120 --max 240
   ```
   Open the contact sheet and look at it. Then ask the user to watch the whole video with sound.

## Honesty checklist

A demo is a set of claims. Check each one before producing, and again on the finished video.

- [ ] Anything simulated, mocked, sandboxed or test-network-only is **said aloud**.
- [ ] Illustrative numbers are labelled on screen ("Illustrative", "Demo").
- [ ] Every figure presented as real comes from a real run, with evidence the viewer can check.
- [ ] No claim you can't back up ("instant", "open source", "secure", a feature that doesn't exist).
- [ ] Terminal output and app screens are real, not typed up or mocked to look real.
- [ ] No keys, tokens, wallet addresses, personal data or home-folder paths on any frame.

If something fails, change the script or the label. Don't drop the check to fit the time limit.

## Rules that save re-work

- Never speed footage up. Cut the waits or trim the script.
- Keep URLs off the frames unless the end card needs one. They go stale.
- Keep every render and its music-free version.
- Don't publish or upload the video. Hand the files to the user.
