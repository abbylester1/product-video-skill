#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["kokoro-onnx==0.4.9", "soundfile"]
# ///
"""Generate narration with Kokoro TTS and report how long each scene should be.

Input is a JSON file:

    {
      "voice": "af_heart",
      "pronounce": {"Acme.io": "Acme dot I O"},
      "scenes": [{"id": "problem", "say": "Narration...", "pad": 0.6}]
    }

Writes <out>/<id>.wav for each scene, <out>/durations.json and
<out>/captions.srt. A scene should last as long as its voice clip plus its pad.
Captions show the text as written, not the "pronounce" spellings.

Examples:
    uv run narrate.py scenes.json --models ./models --out audio
    uv run narrate.py --compare "One sample sentence." --models ./models --out samples
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

DEFAULT_VOICE = "af_heart"
COMPARE_VOICES = ["af_heart", "am_michael", "am_fenrir", "bf_emma"]
CAPTION_CHARS = 84  # about two subtitle lines
MODEL = "kokoro-v1.0.onnx"
VOICES = "voices-v1.0.bin"
RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0"

# Homebrew locations (Apple Silicon, then Intel). The loader bundled with
# kokoro-onnx can fail on macOS, so point it at the system espeak-ng.
ESPEAK_PREFIXES = ["/opt/homebrew", "/usr/local"]


def espeak_config():
    from kokoro_onnx import EspeakConfig

    lib = os.environ.get("ESPEAK_LIB")
    data = os.environ.get("ESPEAK_DATA")
    if lib and data:
        return EspeakConfig(lib_path=lib, data_path=data)
    for prefix in ESPEAK_PREFIXES:
        lib_path = Path(prefix, "lib/libespeak-ng.dylib")
        data_path = Path(prefix, "share/espeak-ng-data")
        if lib_path.exists() and data_path.exists():
            return EspeakConfig(lib_path=str(lib_path), data_path=str(data_path))
    return None  # let kokoro-onnx find it


def apply_pronunciation(text, table):
    """Replace words for the voice only. On-screen text is never touched."""
    for written, spoken in table.items():
        pattern = r"(?<!\w)" + re.escape(written) + r"(?!\w)"
        text = re.sub(pattern, lambda _: spoken, text)
    return text


def lang_for(voice):
    return "en-gb" if voice.startswith("b") else "en-us"


def caption_chunks(text, limit=CAPTION_CHARS):
    """Split narration into subtitle-sized pieces of similar length, preferring punctuation."""
    chunks = []
    for rest in re.split(r"(?<=[.!?])\s+", " ".join(text.split())):
        while len(rest) > limit:
            target = len(rest) / -(-len(rest) // limit)
            spaces = [i for i, c in enumerate(rest[:limit + 1]) if c == " "]
            if not spaces:
                break  # one very long word: leave it whole
            cut = min(spaces, key=lambda i: abs(i - target) - (15 if rest[i - 1] in ",;:" else 0))
            chunks.append(rest[:cut])
            rest = rest[cut + 1:]
        if rest:
            chunks.append(rest)
    return chunks


def srt_time(seconds):
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def build_srt(scenes):
    """scenes: (start, voice_seconds, text). Time inside a scene is shared by text length."""
    cues = []
    for start, seconds, text in scenes:
        chunks = caption_chunks(text)
        total = sum(len(c) for c in chunks)
        done = 0
        for chunk in chunks:
            begin = start + seconds * done / total
            done += len(chunk)
            end = start + seconds * done / total
            cues.append(f"{len(cues) + 1}\n{srt_time(begin)} --> {srt_time(end)}\n{chunk}\n")
    return "\n".join(cues)


def load_script(path):
    try:
        data = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        sys.exit(f"error: cannot read {path}: {e}")
    scenes = data.get("scenes")
    if not scenes:
        sys.exit(f"error: {path} has no 'scenes' list")
    seen = set()
    for i, scene in enumerate(scenes):
        sid = scene.get("id", "")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", sid):
            sys.exit(f"error: scene {i} needs an 'id' made of letters, digits, - or _")
        if sid in seen:
            sys.exit(f"error: duplicate scene id '{sid}'")
        seen.add(sid)
        if not scene.get("say", "").strip():
            sys.exit(f"error: scene '{sid}' has no 'say' text")
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?", help="scenes JSON file")
    ap.add_argument("--models", default="models", help=f"folder with {MODEL} and {VOICES}")
    ap.add_argument("--out", default="audio", help="output folder")
    ap.add_argument("--voice", help=f"voice name (default: the file's, else {DEFAULT_VOICE})")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--pad", type=float, default=0.6, help="default seconds added after each clip")
    ap.add_argument("--compare", metavar="SENTENCE", help="render one sentence in several voices")
    args = ap.parse_args()

    if bool(args.script) == bool(args.compare):
        ap.error("give either a scenes file or --compare SENTENCE")

    models = Path(args.models)
    missing = [n for n in (MODEL, VOICES) if not (models / n).is_file()]
    if missing:
        sys.exit(f"error: missing {', '.join(missing)} in {models}/\nDownload from {RELEASE}")

    data = load_script(args.script) if args.script else None

    import soundfile as sf
    from kokoro_onnx import Kokoro

    config = espeak_config()
    extra = {"espeak_config": config} if config else {}
    kokoro = Kokoro(str(models / MODEL), str(models / VOICES), **extra)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    def render(text, voice, path):
        audio, rate = kokoro.create(text, voice=voice, speed=args.speed, lang=lang_for(voice))
        sf.write(path, audio, rate)
        return len(audio) / rate

    if args.compare:
        voices = [args.voice] if args.voice else COMPARE_VOICES
        for voice in voices:
            path = out / f"{voice}.wav"
            print(f"{voice:12s} {render(args.compare, voice, path):6.2f}s  {path}")
        return

    voice = args.voice or data.get("voice", DEFAULT_VOICE)
    table = data.get("pronounce", {})
    results, spoken, total = [], [], 0.0
    for scene in data["scenes"]:
        path = out / f"{scene['id']}.wav"
        seconds = render(apply_pronunciation(scene["say"], table), voice, path)
        pad = float(scene.get("pad", args.pad))
        length = round(seconds + pad, 3)
        results.append({"id": scene["id"], "file": path.name, "voice_seconds": round(seconds, 3),
                        "pad": pad, "start": round(total, 3), "duration": length})
        spoken.append((total, seconds, scene["say"]))
        total += length
        print(f"{scene['id']:20s} voice {seconds:6.2f}s  scene {length:6.2f}s")

    summary = {"voice": voice, "total_seconds": round(total, 3), "scenes": results}
    (out / "durations.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out / "captions.srt").write_text(build_srt(spoken), encoding="utf-8")
    print(f"total {int(total // 60)}:{total % 60:04.1f}  ->  {out / 'durations.json'}, {out / 'captions.srt'}")


if __name__ == "__main__":
    main()
