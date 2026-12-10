#!/usr/bin/env python3
"""Cut a teaser out of a rendered video by scene ID.

Reads each scene's data-start and data-duration from a HyperFrames index.html,
then joins the scenes you name, in the order you name them. Use the render
without music, then add music to the result with mix_music.sh.

Examples:
    slice_teaser.py index.html --list
    slice_teaser.py index.html render-nomusic.mp4 teaser-nomusic.mp4 --scenes reveal,problem,end
"""
import argparse
import os
import re
import subprocess
import sys
from html.parser import HTMLParser

FADE = 0.03  # seconds of audio fade at each cut, so joins don't click


class Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []

    def handle_starttag(self, tag, attrs):
        a = {k: v for k, v in attrs if v is not None}
        if "data-start" in a:
            self.elements.append((tag, a))


def scene_id(attrs):
    if attrs.get("data-composition-id") or attrs.get("id"):
        return attrs.get("data-composition-id") or attrs.get("id")
    src = attrs.get("data-composition-src", "")
    return os.path.splitext(os.path.basename(src))[0]


def read_scenes(path):
    """Return {id: (start, duration)} for the scene hosts in index.html."""
    parser = Collector()
    with open(path, encoding="utf-8") as f:
        parser.feed(f.read())

    hosts = [a for _, a in parser.elements if "data-composition-src" in a]
    if not hosts:  # single-file project: use the timed visual elements
        hosts = [a for tag, a in parser.elements
                 if tag != "audio" and "data-width" not in a and "data-duration" in a]

    raw = {}
    for a in hosts:
        sid = scene_id(a)
        if not sid or "data-duration" not in a:
            continue
        if sid in raw:
            sys.exit(f"error: two scenes share the id '{sid}' in {path}")
        raw[sid] = a

    scenes = {}

    def resolve(sid, seen):
        if sid in scenes:
            return scenes[sid]
        if sid in seen:
            sys.exit(f"error: circular data-start reference at '{sid}'")
        a = raw[sid]
        try:
            duration = float(a["data-duration"])
        except ValueError:
            sys.exit(f"error: scene '{sid}' has a non-numeric data-duration")
        text = a["data-start"].strip()
        try:
            start = float(text)
        except ValueError:
            # HyperFrames relative form: "intro" or "intro + 0.5"
            m = re.fullmatch(r"(\S+)(?:\s+([+-])\s+(\d+(?:\.\d+)?))?", text)
            if not m or m.group(1) not in raw:
                sys.exit(f"error: cannot resolve data-start=\"{text}\" on scene '{sid}'")
            ref_start, ref_duration = resolve(m.group(1), seen | {sid})
            offset = float(m.group(3) or 0) * (-1 if m.group(2) == "-" else 1)
            start = ref_start + ref_duration + offset
        scenes[sid] = (start, duration)
        return scenes[sid]

    for sid in raw:
        resolve(sid, set())
    return scenes


def probe(path, *args):
    return subprocess.run(["ffprobe", "-v", "error", *args, "-of", "csv=p=0", path],
                          capture_output=True, text=True, check=True).stdout.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("index", help="HyperFrames index.html")
    ap.add_argument("video", nargs="?", help="rendered video without music")
    ap.add_argument("output", nargs="?", help="teaser to write")
    ap.add_argument("--scenes", help="comma-separated scene IDs, in teaser order")
    ap.add_argument("--list", action="store_true", help="show the scenes and exit")
    args = ap.parse_args()

    if not os.path.isfile(args.index):
        sys.exit(f"error: no such file: {args.index}")
    scenes = read_scenes(args.index)
    if not scenes:
        sys.exit(f"error: no timed scenes found in {args.index}")

    if args.list:
        for sid, (start, duration) in sorted(scenes.items(), key=lambda s: s[1]):
            print(f"{sid:20s} start {start:8.2f}s  duration {duration:7.2f}s")
        return

    if not (args.video and args.output and args.scenes):
        ap.error("need VIDEO, OUTPUT and --scenes (or use --list)")
    if not os.path.isfile(args.video):
        sys.exit(f"error: no such file: {args.video}")
    if os.path.exists(args.output) and os.path.samefile(args.output, args.video):
        sys.exit("error: output must not overwrite the input")

    wanted = [s.strip() for s in args.scenes.split(",") if s.strip()]
    unknown = [s for s in wanted if s not in scenes]
    if unknown or not wanted:
        sys.exit(f"error: unknown scene(s): {', '.join(unknown) or '(none given)'}\n"
                 f"available: {', '.join(scenes)}")

    length = float(probe(args.video, "-show_entries", "format=duration"))
    has_audio = bool(probe(args.video, "-select_streams", "a", "-show_entries", "stream=index"))

    filters, labels, total = [], "", 0.0
    for i, sid in enumerate(wanted):
        start, duration = scenes[sid]
        if start >= length:
            sys.exit(f"error: scene '{sid}' starts at {start:.2f}s but the video is {length:.2f}s long. "
                     "Is this the render that matches index.html?")
        end = min(start + duration, length)
        span = end - start
        total += span
        filters.append(f"[0:v]trim=start={start:.3f}:end={end:.3f},setpts=PTS-STARTPTS[v{i}]")
        labels += f"[v{i}]"
        if has_audio:
            fade = min(FADE, span / 2)
            filters.append(f"[0:a]atrim=start={start:.3f}:end={end:.3f},asetpts=PTS-STARTPTS,"
                           f"afade=t=in:d={fade:.3f},afade=t=out:st={span - fade:.3f}:d={fade:.3f}[a{i}]")
            labels += f"[a{i}]"

    filters.append(f"{labels}concat=n={len(wanted)}:v=1:a={int(has_audio)}[v]" + ("[a]" if has_audio else ""))
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", args.video,
           "-filter_complex", ";".join(filters), "-map", "[v]",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p"]
    if has_audio:
        cmd += ["-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    cmd.append(args.output)
    if subprocess.run(cmd).returncode != 0:
        sys.exit("error: ffmpeg failed")
    print(f"wrote {args.output}  ({total:.1f}s from {len(wanted)} scenes)")


if __name__ == "__main__":
    main()
