"""Place the downloaded effects on the film's timeline: uv run -q ui/sfx.py  ->  audio/sfx.wav"""
import json
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parent.parent
seg = {s["id"]: s for s in json.loads((root / "audio/timing.json").read_text())["segments"]}
total = json.loads((root / "audio/timing.json").read_text())["total_duration"]
at = lambda line, s=0.0: (seg[line]["start"] - 0.15 if line > 1 else 0) + s  # same scene starts as film.tsx

cues = [("whoosh", at(i), -17) for i in range(2, 13)]
cues += [("click", at(2, s), -14) for s in (1.4, 2.2)]                    # values typed again
cues += [("click", at(3, s), -18) for s in (0.4, 0.6, 0.8, 1.0, 1.2)]     # rows arrive
cues += [("click", at(3, 2.2), -10)]                                      # the mismatch
cues += [("click", at(4, s), -14) for s in (0.45, 0.65, 0.85)]            # fields read
cues += [("chime", at(4, 2.3), -17), ("click", at(8, 2.2), -7), ("chime", at(8, 2.35), -14), ("chime", at(12, 0.45), -16)]

inputs, chains = [], []
for n, (name, t, db) in enumerate(cues):
    inputs += ["-i", str(root / f"audio/pixabay/{name}.mp3")]
    chains.append(f"[{n}:a]silenceremove=start_periods=1:start_threshold=-45dB,aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"volume={db}dB,adelay={int(t * 1000)}:all=1[a{n}]")
mix = "".join(f"[a{n}]" for n in range(len(cues))) + f"amix=inputs={len(cues)}:normalize=0,apad,atrim=0:{total}[out]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(chains + [mix]), "-map", "[out]", str(root / "audio/sfx.wav")], check=True)
(root / "sfx_cues.json").write_text(json.dumps({"duration": total, "cues": [{"type": n, "t": round(t, 3), "db": d} for n, t, d in cues]}, indent=1))
print(f"sfx: {len(cues)} cues")
