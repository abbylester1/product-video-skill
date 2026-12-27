#!/usr/bin/env bash
# Render the film in parallel sections and join them. usage: render_all.sh <edit.json> <film.mp4> [sections, default 4]
# Each section holds the screens in memory: about 1 GB each, so do not use one per core on a small machine.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); edit=$1 out=$2 n=${3:-4}
[[ $n =~ ^[1-9][0-9]*$ ]] || { echo "error: sections must be a whole number" >&2; exit 1; }
python3 "$here/render.py" "$edit" - 0/0
pids=()
for ((k=0;k<n;k++)); do OMP_NUM_THREADS=1 python3 "$here/render.py" "$edit" "section$k.mp4" "$k/$n" > "section$k.log" 2>&1 & pids+=($!); done
for k in "${!pids[@]}"; do wait "${pids[$k]}" || { echo "error: section $k failed" >&2; tail -5 "section$k.log" >&2; exit 1; }; done
for ((k=0;k<n;k++)); do echo "file 'section$k.mp4'"; done > sections.txt
ffmpeg -v error -y -f concat -i sections.txt -i audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "$out"
echo "wrote $out"
