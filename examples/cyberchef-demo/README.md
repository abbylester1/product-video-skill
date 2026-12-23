# CyberChef demo (unofficial)

A 28-second demo of [CyberChef](https://gchq.github.io/CyberChef/), made to show the skill on a real product. It is not made or endorsed by GCHQ.

```bash
npm install && ./build.sh
```

- `record.mjs` drives the real site in your installed Chrome and records it. The sample data is made up.
- The orange pointer is drawn by the script, because a headless browser has none.
- The voice is Kokoro text-to-speech. The music is synthesised by `music.py`, so there is no third-party track.
- Model files are read from `../sample-video/models`, or set `MODELS=path`.
