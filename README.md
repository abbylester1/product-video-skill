# product-video

A [Claude Code](https://claude.com/claude-code) skill for making a product demo video (about 2:45) and a 35-second teaser.

It covers planning, the script, production and a final check, with two ways to produce:

- **Recorded:** you record the screen and narrate it, with a small teleprompter.
- **Generated:** scenes are HTML rendered with HyperFrames, narration is Kokoro text-to-speech, and music ducks under the voice.

Both routes use the same **honesty checklist**: say aloud what's simulated, label illustrative numbers, show only real figures, and claim nothing you can't back up.

## Sample

[![Sample video made with this skill](docs/media/sample.gif)](docs/media/sample.mp4)

A 28-second unofficial demo of [CyberChef](https://gchq.github.io/CyberChef/), made from a real screen recording. [Watch with sound](docs/media/sample.mp4) or see [its source](examples/cyberchef-demo). An [earlier sample](examples/sample-video) replays this skill's own terminal output.

## Install

```bash
git clone https://github.com/abbylester1/product-video-skill.git
```

```bash
mkdir -p ~/.claude/skills && cp -R product-video-skill/skills/product-video ~/.claude/skills/
```

Start a new Claude Code session so it picks up the skill.

### Requirements

| For | You need |
|---|---|
| All scripts | ffmpeg, ffprobe, Python 3 |
| Narration (generated route) | [uv](https://github.com/astral-sh/uv), espeak-ng, and the Kokoro model files (about 354 MB) |
| Rendering (generated route) | Node 22+ (HyperFrames runs through `npx`) |

On macOS:

```bash
brew install ffmpeg espeak-ng uv
```

Model download steps are in [generated-route.md](skills/product-video/references/generated-route.md#setup-macos).

## Use

In your project, ask Claude Code for what you want:

> Make a demo video for this product, under 3 minutes, plus a teaser.

Or run `/product-video`. Claude drafts the script for your approval, then walks through whichever route you pick.

The scripts also work on their own:

| Script | What it does |
|---|---|
| `narrate.py` | Turns a JSON script into narration clips and `.srt` captions, and tells you how long each scene should be |
| `mix_music.sh` | Loops music under a video and ducks it while the voice speaks |
| `slice_teaser.py` | Cuts a teaser out of the full render by scene ID |
| `final_qa.sh` | Checks length, black frames, loudness and peaks, and makes a contact sheet |

## What's been tested

On macOS (Apple Silicon) with ffmpeg 9: all four scripts, on short sample clips, and the teleprompter's controls.

The [sample video](examples/sample-video) was rendered on the same machine with HyperFrames 0.9.69 and real Kokoro narration, and its teaser cut worked from that project's `index.html`.

Not tested: Linux, Windows, the music mix on a full render, and newer HyperFrames releases. The workflow pins 0.9.69, the version it was developed with.

## Credits

This skill calls these tools and includes none of their code. Each has its own licence.

- [HyperFrames](https://github.com/heygen-com/hyperframes) by HeyGen: HTML to video
- [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) text-to-speech model, through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx)
- [espeak-ng](https://github.com/espeak-ng/espeak-ng): phonemes for Kokoro
- [FFmpeg](https://ffmpeg.org): cutting, mixing and checks
- [uv](https://github.com/astral-sh/uv): runs the Python script with its dependencies
- [GSAP](https://gsap.com): animation inside HyperFrames scenes

Stock footage and music aren't included. If you use a source such as [Pixabay](https://pixabay.com), check the licence of each file.

## Alternatives

For templates, cloud voices, captions or vertical cuts, look at [Digital Samba's video toolkit](https://github.com/digitalsamba/claude-code-video-toolkit). If you'd rather write videos in React, look at [Remotion](https://www.remotion.dev) (check its licence). More in [docs/prior-art.md](docs/prior-art.md).

## AI disclosure

This skill, its scripts and its documentation were written with AI assistance (Claude), based on a workflow used to make real demo videos.

## Licence

[MIT](LICENSE)
