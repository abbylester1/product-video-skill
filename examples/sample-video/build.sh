#!/usr/bin/env bash
# Build the sample: a draft, then capture real output from it, then the final render.
set -euo pipefail
cd "$(dirname "$0")"
S=../../skills/product-video/scripts
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_SKIP_SKILLS=1
mkdir -p logs

render() {  # render OUTPUT
  node gen.mjs >/dev/null
  npx --yes hyperframes@0.9.69 render --quality looks -o render.mp4 >render.log 2>&1 || { tail -30 render.log; exit 1; }
  "$S/mix_music.sh" render.mp4 music.wav mixed.mp4 0.12 >/dev/null
  ffmpeg -hide_banner -loglevel error -y -i mixed.mp4 -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k "$1"
}

uv run "$S/narrate.py" scenes.json --models models --out audio | tee logs/narrate.txt
python3 music.py
rm -f logs/qa.txt logs/teaser.txt logs/contact.jpg
render draft.mp4
"$S/final_qa.sh" draft.mp4 --min 30 --max 60 --sheet logs/contact.jpg | tee logs/qa.txt
"$S/slice_teaser.py" index.html draft.mp4 teaser.mp4 --scenes reveal,check,end | tee logs/teaser.txt
render sample.mp4
"$S/final_qa.sh" sample.mp4 --min 30 --max 60 --sheet final-contact.jpg
