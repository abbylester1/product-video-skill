# Prior art

Checked on 2026-12-10 with `gh api` (read-only). This was a targeted look at repo metadata, file listings and selected files, not a full code review. "Not found" means not found in what was checked.

## Comparison

| Repo | Licence | Last push | Ships a Claude skill? | Narration |
|---|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 | 2026-12-10 | Yes: a plugin plus several skills in `skills/` | Built in: local Kokoro (`hyperframes tts`) or HeyGen voices |
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | Remotion License (source-available; companies over 3 employees need a paid licence) | 2026-12-09 | Yes, mostly for its own contributors; user skills live in `remotion-dev/skills` | An ElevenLabs package that turns transcripts into captions |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | No licence file | 2026-12-07 | Yes, this is the repo's purpose | No voiceover guidance found |
| [haidrrrry/claude-remotion-skill](https://github.com/haidrrrry/claude-remotion-skill) | MIT | 2026-12-08 | Yes, one (motion graphics with Remotion) | No TTS found; design rules say to duck music under voiceover |
| [digitalsamba/claude-code-video-toolkit](https://github.com/digitalsamba/claude-code-video-toolkit) (now `agent-video-toolkit`) | MIT | 2026-12-09 | Yes, many skills and slash commands | ElevenLabs, Qwen3-TTS or 60db; cloud GPU for the open models |
| [redotvideo/revideo](https://github.com/redotvideo/revideo) (now `midrender/revideo`) | MIT | 2026-07-15 | No | Audio components only; no TTS found |
| [motion-canvas/motion-canvas](https://github.com/motion-canvas/motion-canvas) | MIT | 2026-07-02 | No | Animations can be synced to a voiceover you supply |
| [Zulko/moviepy](https://github.com/Zulko/moviepy) | MIT | 2026-08-26 | No | None; general audio editing |

## What this workflow adds

Be precise here: most of the mechanics already exist somewhere.

| Piece of our workflow | Already available elsewhere? | What is different here |
|---|---|---|
| Honesty rules for demos (say what is simulated, label illustrative numbers, only real figures) | Not found. The closest is Digital Samba's `copy_lint.py`, which lints wording and can flag claims to verify | **The clearest addition.** A checklist tied to the script and repeated at final QA |
| Ducked music mix | Yes: Digital Samba's `addmusic.py --duck` uses sidechain compression; HyperFrames has a "carve" that dips the music in the voice's frequency bands | One plain ffmpeg command with tested settings, usable on any MP4, including a screen recording |
| Final QA checks | Yes: Digital Samba's `qc.py` is more thorough (loudness, black gaps, static stretches, layout); `hyperframes check` covers layout and contrast before rendering | A small script with no project format to adopt: length limits, black frames, voice level, contact sheet |
| Teaser cut from the full video's scenes | Partly: Digital Samba's `cutdown.py` joins time ranges you give it | Picks scenes **by ID** from the HyperFrames `index.html`, so timings are never typed by hand |
| Recorded route with a teleprompter, sharing one script with the generated route | Not found | Plan and script once, then record it or generate it |
| Scene length derived from the narration clip | Common practice in code-video tools | Written down as a rule |

## Recommendation

1. **Build on HyperFrames for rendering, and don't reimplement it.** It is Apache-2.0, actively maintained, and already runs Kokoro. Call it as an external tool; copy none of its code. The skill pins v0.9.69, the version the workflow was proven with. The latest release on the check date was v0.10.30, so say in the README that newer versions are untested.
2. **Keep this skill small and opinionated.** Its value is the process (plan, script, honesty check, QA) and a few short scripts, not a toolkit.
3. **Link to Digital Samba's toolkit** as the bigger option for people who want templates, cloud voices, captions or vertical cut-downs.
4. **Mention Remotion** as the React alternative and note its licence. Don't copy from `remotion-dev/skills`, which has no licence file.
5. Revideo, Motion Canvas and MoviePy need no dependency or credit: this workflow uses none of them.

**Licence for this repo: MIT.** Nothing is vendored from the projects above. Added 2026-12-23: the cinematic route vendors the engine from [Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill) (MIT), with its licence in `skills/product-video/cinematic/`. The tools it calls keep their own (HyperFrames Apache-2.0; ffmpeg, espeak-ng and the Kokoro model have their own terms, which the README should link).
