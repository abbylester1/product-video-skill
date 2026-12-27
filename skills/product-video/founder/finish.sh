#!/usr/bin/env bash
# Join the opening and the film, with a quiet music bed ducked under the voices.
# usage: finish.sh <opening.mp4> <film.mp4> <music.wav> <out-base>   writes <out-base>.mp4 and <out-base>-no-music.mp4
# Run it in the project folder: it reads audio.wav, which render.py made.
set -euo pipefail
[ $# -eq 4 ] || { echo "usage: $0 OPENING.mp4 FILM.mp4 MUSIC.wav OUT-BASE" >&2; exit 1; }
opening=$1 film=$2 music=$3 out=$4
dur() { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"; }
# ffmpeg's own AAC encoder can overshoot by several dB on a soft bed plus speech; Apple's does not
if ffmpeg -v error -encoders 2>/dev/null | grep -q aac_at; then aac=aac_at; else aac=aac; fi
ffmpeg -v error -y -i "$opening" -i "$film" -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0[v]" -map "[v]" -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p joined.mp4
length=$(dur joined.mp4); delay=$(awk -v d="$(dur "$opening")" 'BEGIN{printf "%d",d*1000}'); fade=$(awk -v l="$length" 'BEGIN{printf "%.3f",l-3}')
ffmpeg -v error -y -i audio.wav -af "adelay=$delay:all=1,apad=whole_dur=$length" voice.wav
ffmpeg -v error -y -i voice.wav -stream_loop -1 -i "$music" -filter_complex "[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:$length,volume=0.35,lowpass=f=5000,afade=t=in:d=1.2,afade=t=out:st=$fade:d=3[m];[0:a]asplit=2[v][k];[m][k]sidechaincompress=threshold=0.015:ratio=1.7:attack=40:release=700[d];[v][d]amix=2:normalize=0,alimiter=limit=0.84:level=disabled[a]" -map "[a]" mix.wav
ffmpeg -v error -y -i joined.mp4 -i voice.wav -map 0:v -map 1:a -c:v copy -c:a $aac -b:a 192k -shortest -movflags +faststart "$out-no-music.mp4"
ffmpeg -v error -y -i joined.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a $aac -b:a 192k -shortest -movflags +faststart "$out.mp4"
ffmpeg -i "$out.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E " I:| Peak:" | tail -2
echo "check: the peak above must be below 0 dBFS"
