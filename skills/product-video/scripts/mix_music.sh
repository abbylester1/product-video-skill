#!/usr/bin/env bash
# Loop a music track under a video's voice, ducking the music while the voice speaks.
#
# Usage: mix_music.sh INPUT.mp4 MUSIC.mp3 OUTPUT.mp4 [VOLUME]
#   VOLUME  music level before ducking, default 0.09
#
# The video stream is copied, so keep INPUT to swap the music without re-rendering.
set -euo pipefail

die() { echo "error: $*" >&2; exit 1; }

[ $# -ge 3 ] && [ $# -le 4 ] || die "usage: $0 INPUT.mp4 MUSIC.mp3 OUTPUT.mp4 [VOLUME]"
input=$1 music=$2 output=$3 volume=${4:-0.09}

command -v ffmpeg >/dev/null || die "ffmpeg not found"
command -v ffprobe >/dev/null || die "ffprobe not found"
[ -f "$input" ] || die "no such file: $input"
[ -f "$music" ] || die "no such file: $music"
if [ -e "$output" ] && { [ "$output" -ef "$input" ] || [ "$output" -ef "$music" ]; }; then
  die "output must not overwrite an input"
fi
[[ $volume =~ ^[0-9]*\.?[0-9]+$ ]] || die "volume must be a number, got: $volume"

has_audio=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$input")
[ -n "$has_audio" ] || die "$input has no audio track, so there is no voice to duck under"

length=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$input")
[[ $length =~ ^[0-9]+(\.[0-9]+)?$ ]] || die "could not read the duration of $input"

# 1.5 s fade in and 3 s fade out, shortened for very short clips.
read -r fade_in fade_out fade_out_start < <(awk -v l="$length" 'BEGIN {
  i = (l/4 < 1.5) ? l/4 : 1.5
  o = (l/4 < 3) ? l/4 : 3
  printf "%.3f %.3f %.3f\n", i, o, l - o
}')

ffmpeg -hide_banner -loglevel error -y -i "$input" -stream_loop -1 -i "$music" -filter_complex \
  "[1:a]aresample=48000,atrim=0:${length},volume=${volume},afade=t=in:d=${fade_in},afade=t=out:st=${fade_out_start}:d=${fade_out}[m];\
   [0:a]aresample=48000,asplit=2[main][key];\
   [m][key]sidechaincompress=threshold=0.015:ratio=6:attack=30:release=500[duck];\
   [main][duck]amix=2:normalize=0:duration=first,alimiter=limit=0.95[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "$output"

echo "wrote $output"
