#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["kokoro-onnx==0.4.9", "soundfile"]
# ///
"""Voice a cinematic project's script.json with Kokoro, one clip per line.

Writes audio/lines/segNN.wav and audio/segments.json, which build_narration.py
turns into the narration track and timing.json.

    uv run narrate_lines.py --project my-film --models ./models
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from narrate import DEFAULT_VOICE, MODEL, VOICES, espeak_config, lang_for  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--models", default="models", help=f"folder with {MODEL} and {VOICES}")
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--gap", type=float, default=0.45, help="silence after a line (s)")
    ap.add_argument("--take-gap", type=float, default=1.0, help="silence after the last line of a section (s)")
    args = ap.parse_args()

    models = Path(args.models)
    missing = [n for n in (MODEL, VOICES) if not (models / n).is_file()]
    if missing:
        sys.exit(f"error: missing {', '.join(missing)} in {models}/")

    import soundfile as sf
    from kokoro_onnx import Kokoro

    config = espeak_config()
    kokoro = Kokoro(str(models / MODEL), str(models / VOICES), **({"espeak_config": config} if config else {}))

    project = Path(args.project)
    script = json.loads((project / "script.json").read_text())
    out = project / "audio" / "lines"
    out.mkdir(parents=True, exist_ok=True)

    segments = []
    for take in script["takes"]:
        for i, line in enumerate(take["lines"]):
            spoken = line["spoken"].strip()
            audio, rate = kokoro.create(spoken, voice=args.voice, speed=args.speed, lang=lang_for(args.voice))
            sf.write(out / f"seg{line['id']:02d}.wav", audio, rate)
            last = i == len(take["lines"]) - 1
            segments.append({"id": line["id"], "scene": take["take"], "caption": line["text"], "vo": spoken,
                             "gap_after": line.get("gap_after", args.take_gap if last else args.gap)})
            print(f"{line['id']:>3} {len(audio) / rate:5.2f}s  {line['text']}")
    (project / "audio" / "segments.json").write_text(json.dumps({"segments": segments}, indent=1))


if __name__ == "__main__":
    main()
