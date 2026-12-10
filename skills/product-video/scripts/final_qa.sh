#!/usr/bin/env bash
# Final checks for a finished video: length, black frames, voice level, contact sheet.
#
# Usage: final_qa.sh VIDEO [--min SECONDS] [--max SECONDS] [--voice-at START] [--sheet FILE.jpg]
#   --min/--max  length limits (set them to the target's rules, e.g. 120 and 240)
#   --voice-at   where to sample an 8 s window of speech (default: 20, or earlier for short clips)
#   --sheet      contact sheet path (default: VIDEO name + -contact.jpg)
#
# Exits 1 if any check FAILs. WARN lines need a human look but do not fail.
set -euo pipefail

die() { echo "error: $*" >&2; exit 2; }
usage="usage: $0 VIDEO [--min S] [--max S] [--voice-at S] [--sheet FILE.jpg]"

video="" min="" max="" voice_at="" sheet=""
while [ $# -gt 0 ]; do
  case $1 in
    --min|--max|--voice-at|--sheet)
      [ $# -ge 2 ] || die "$1 needs a value"
      case $1 in
        --min) min=$2 ;;
        --max) max=$2 ;;
        --voice-at) voice_at=$2 ;;
        --sheet) sheet=$2 ;;
      esac
      shift 2 ;;
    -h|--help) echo "$usage"; exit 0 ;;
    -*) die "unknown option $1" ;;
    *) [ -z "$video" ] || die "$usage"; video=$1; shift ;;
  esac
done
[ -n "$video" ] || die "$usage"
[ -f "$video" ] || die "no such file: $video"
command -v ffmpeg >/dev/null || die "ffmpeg not found"
command -v ffprobe >/dev/null || die "ffprobe not found"
for n in "$min" "$max" "$voice_at"; do
  [ -z "$n" ] || [[ $n =~ ^[0-9]+(\.[0-9]+)?$ ]] || die "not a number: $n"
done
[ -n "$sheet" ] || sheet="${video%.*}-contact.jpg"

failed=0
pass() { echo "PASS  $*"; }
warn() { echo "WARN  $*"; }
fail() { echo "FAIL  $*"; failed=1; }

length=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video")
[[ $length =~ ^[0-9]+(\.[0-9]+)?$ ]] || die "could not read the duration of $video"
less() { awk -v a="$1" -v b="$2" 'BEGIN { exit !(a < b) }'; }

# 1. Length
if [ -n "$min" ] && less "$length" "$min"; then
  fail "length ${length}s is under the ${min}s minimum"
elif [ -n "$max" ] && less "$max" "$length"; then
  fail "length ${length}s is over the ${max}s maximum"
elif [ -z "$min$max" ]; then
  warn "length ${length}s (no --min/--max given, so limits not checked)"
else
  pass "length ${length}s is within limits"
fi

# 2. Black frames
log=$(ffmpeg -hide_banner -nostats -i "$video" -vf "blackdetect=d=0.03:pix_th=0.06" -an -f null - 2>&1) \
  || die "ffmpeg could not decode the video"
black=$(printf '%s\n' "$log" | grep -o 'black_start:[0-9.]* black_end:[0-9.]*' || true)
if [ -n "$black" ]; then
  fail "black frames found:"
  printf '%s\n' "$black" | sed 's/^/        /'
else
  pass "no black frames"
fi

# 3. Voice level
has_audio=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$video")
if [ -z "$has_audio" ]; then
  fail "no audio track"
else
  if [ -z "$voice_at" ]; then
    voice_at=$(awk -v l="$length" 'BEGIN { s = l/4; if (s > 20) s = 20; printf "%.2f", s }')
  fi
  mean=$(ffmpeg -hide_banner -nostats -ss "$voice_at" -t 8 -i "$video" -vn -af volumedetect -f null - 2>&1 \
    | sed -n 's/.*mean_volume: \(-*[0-9.]*\) dB.*/\1/p')
  if [ -z "$mean" ]; then
    fail "could not measure volume at ${voice_at}s"
  elif less "$mean" -50; then
    fail "audio at ${voice_at}s is nearly silent (mean ${mean} dB)"
  elif less "$mean" -20 || less -16 "$mean"; then
    warn "voice level at ${voice_at}s is ${mean} dB mean (aim for -20 to -16)"
  else
    pass "voice level at ${voice_at}s is ${mean} dB mean"
  fi
fi

# 4. Contact sheet: 15 frames spread evenly across the video
rate=$(awk -v l="$length" 'BEGIN { printf "%.6f", 15 / l }')
if ffmpeg -hide_banner -loglevel error -y -i "$video" \
    -vf "fps=${rate},scale=480:-2,tile=5x3:padding=6:color=white" -frames:v 1 -update 1 "$sheet"; then
  echo "LOOK  contact sheet: $sheet (check for typos, clipped text, leftover URLs)"
else
  fail "could not write the contact sheet"
fi

echo "LOOK  watch it once with sound and check every claim against the honesty checklist"
exit $failed
