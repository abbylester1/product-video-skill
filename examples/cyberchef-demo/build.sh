#!/usr/bin/env bash
# Narrate, record the real product, compose, render, check.
# Needs: npm install, and Kokoro model files (MODELS=path, default ../sample-video/models).
set -euo pipefail
cd "$(dirname "$0")"
S=../../skills/product-video/scripts
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1
uv run "$S/narrate.py" scenes.json --models "${MODELS:-../sample-video/models}" --out audio
python3 music.py
node record.mjs
node gen.mjs
npx --yes hyperframes@0.9.69 render --quality looks -o render.mp4 >render.log 2>&1 || { tail -30 render.log; exit 1; }
"$S/mix_music.sh" render.mp4 music.wav mixed.mp4 0.12 >/dev/null
ffmpeg -hide_banner -loglevel error -y -i mixed.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k cyberchef-demo.mp4
"$S/final_qa.sh" cyberchef-demo.mp4 --min 20 --max 60 --sheet final-contact.jpg
