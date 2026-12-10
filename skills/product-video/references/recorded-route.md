# Recorded route

The user records the screen and narrates it.

## Teleprompter

`assets/teleprompter.html` in this skill shows the current clip, what to have on screen, the line to read, and a countdown.

1. Write the segments file from the approved script:
   ```json
   [
     { "clip": "1. Problem", "screen": "Home page, signed out", "say": "Today, …", "seconds": 20 },
     { "clip": "2. First task", "screen": "Dashboard", "say": "Here I'm going to …", "seconds": 30 }
   ]
   ```
2. Open `teleprompter.html` in a browser, ideally on a second screen, and load the file with the button at the top.
3. Keys: **Space** starts or pauses the countdown, **→** next, **←** previous, **R** restarts the segment.

## Before recording

- Sign in to every account the demo touches.
- Load test data and any balances the flow needs.
- Open the tabs you'll switch to, and start local services.
- Turn off notifications. Hide bookmarks, other tabs and anything private.
- Do one dry run end to end.

## Recording

Record each clip separately at 1080p with a desktop screen recorder. Keep a backup take of each.

## Editing

- Never speed footage up. Cut the waits instead.
- Voice only: no music under on-screen text.
- Check the total length against the limits.

Find the pauses to cut:

```bash
ffmpeg -i input.mp4 -af silencedetect=noise=-40dB:d=0.5 -f null - 2>&1 | grep silence_
```

Then run the final QA in [qa.md](qa.md).

The teaser helper reads scene timings from a HyperFrames `index.html`, so it doesn't apply to a recording. Cut the teaser in your editor, reusing whole clips from the full video.
