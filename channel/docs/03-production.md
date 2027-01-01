# Production system (about one session per episode)

## Setup (once per machine)
    bash channel/pipeline/setup.sh
    export PYTHONPATH=/tmp/pylib MODELS_DIR=/tmp/models

## Steps
1. **Pick** one topic after reading the last results. New videos use `pipeline/story.py` with a `story.json`.
2. **Research** into `episodes/NNN-slug/research.md` (copy `episodes/_template`). Two sources per key fact, at least one primary.
3. **Script** in `episode.json` following `02-playbook.md`.
4. **Images** into `episodes/NNN-slug/images/`. Search: `https://images-api.nasa.gov/search?q=...&media_type=image`; files: `https://images-api.nasa.gov/asset/<id>`. Read each credit line; skip anything marked copyright. Log every file in `assets/LICENSES.md`.
5. **Visuals**: add scene functions to `pipeline/visuals.py` and register them in `SCENES`. Keep old ones working (episode 1 must still build). At least half of each episode's visuals should be new.
6. **Narration check**: `python3 channel/pipeline/make.py <ep> --audio-only` and read the "heard:" lines. Respell words the voice gets wrong.
7. **Frame check**: add `--stills`, open `<ep>/build/stills.jpg`.
8. **Build**: `python3 channel/pipeline/make.py <ep>` (about 4 minutes on 4 cores).
9. **QA**: `python3 channel/pipeline/qa.py <ep>`; open `<ep>/build/final_sheet.jpg`. Fix every FAIL.
10. **Package** `publish.md`, update `state/`, commit, push.

## QA checklist (human judgement)
- [ ] Every claim is in research.md and still true today
- [ ] Frame 1 readable with sound off
- [ ] No missing glyphs, overlaps or text under platform UI
- [ ] Diagrams and artist art labelled; credits visible
- [ ] Listened once on a phone speaker (a person must do this)

## Files per episode
`episode.json` (input) · `research.md` · `publish.md` · `images/` · `timing.json`, `captions.srt`, `final.mp4`, `cover.jpg`, `qa.md` (outputs) · `build/` (scratch, not committed)

## Repo size
Each video is about 11 MB. Past about 50 episodes, move MP4s to GitHub Releases.
