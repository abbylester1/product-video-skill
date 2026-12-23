# Cinematic engine: origin and changes

The engine in `scripts/` and the starter project in `assets/template/` come from
[Moh4696/cinematic-skill](https://github.com/Moh4696/cinematic-skill) at commit
`bf435561c6203f90f971300efe952b68b5ec3417`, MIT License, Copyright (c) 2026 exploraX.
Their licence is in [LICENSE](LICENSE).

Changes here:

- `narrate_lines.py` is new. It voices each line with Kokoro, replacing their
  `tts_say.py` and `split_takes.py`, which are not included.
- `new_project.py` no longer offers `--example`, and its next-step message names `narrate_lines.py`.
- Not included: the map, photo-archive and font download tools, and the
  documentary example.

Where a script's message mentions `tts_say.py` or `split_takes.py`, run
`narrate_lines.py` instead.
