---
name: product-video
description: Make a product demo video and a short teaser cut, by recording the screen with a teleprompter, generating it from HTML scenes, drawing a cinematic film in code, or animating the company website's own components, with approval stops and a final QA pass. Use when the user asks for a demo video, product walkthrough, hackathon or grant submission video, launch teaser or promo, a company or brand film, a cinematic explainer, or wants to add narration or background music to one or check it before publishing.
---

# Product video

Make one video for one purpose, and a short teaser if it will help. Scripts are in `${CLAUDE_SKILL_DIR}/scripts/`. All of them need ffmpeg and ffprobe.

## Approval stops

Always start with a plan that says what you will make, in what steps, and what you need. Then stop at each of these and wait for a yes. Changing words or a still is cheap; rendering the wrong video is not.

| Stop | Show | Do not start until approved |
|---|---|---|
| 1. Brief | Purpose, audience, next action, facts with sources | the script |
| 2. Script and storyboard | Every line, with what is on screen | any design |
| 3. Look | 2–3 still frames | any video render |
| 4. Draft | The first 30 seconds, or the whole if shorter | the full render |
| 5. Final | The video and its check results | committing, publishing or sharing |

A yes covers one stop. If a later change alters the words or the look, go back to that stop.

## Workflow

1. **Ask the purpose** and write the brief with [references/direction.md](references/direction.md). It sets the story shape, length and end card. Check the target platform's length limits. **Stop 1.**

2. **Write the script** using [references/script-template.md](references/script-template.md). Plan about 140 spoken words a minute.

3. **Run the honesty checklist** (below) on the script, then show script and storyboard together. **Stop 2.**

4. **Collect assets:** 1920×1080 screens from the real app, real terminal output (keep a saved log as a fallback), logo, fonts, colours, one icon set, and optionally stock B-roll and one quiet music track. Check the licence of every third-party clip and track.

5. **Produce it** by one route. Recommend one and ask.
   - **Recorded:** the user records and narrates. See [references/recorded-route.md](references/recorded-route.md).
   - **Generated:** HTML scenes rendered with HyperFrames, Kokoro narration. Easier to revise. See [references/generated-route.md](references/generated-route.md).
   - **Cinematic:** one camera over a designed board, drawn in Python. For company, launch and explainer films. See [references/cinematic-route.md](references/cinematic-route.md).
   - **Website look:** the company website's own components and style, animated in React. See [references/web-route.md](references/web-route.md).
   - **Founders on camera:** two people who each recorded alone, placed beside the real product screen. See [references/founder-route.md](references/founder-route.md).

   Show stills (**Stop 3**), then a draft (**Stop 4**).

6. **Add music** (generated route; keep the file without music):
   ```bash
   ${CLAUDE_SKILL_DIR}/scripts/mix_music.sh render-nomusic.mp4 music.mp3 final.mp4
   ```

7. **Cut the teaser** if the brief asks for one (generated route). Cut it from the full video's scenes, then add music to it:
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
   Open the contact sheet and look at it. Then ask the user to watch the whole video with sound. **Stop 5.**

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
