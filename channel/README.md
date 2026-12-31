# PATCHED: channel operating system

True stories of machines repaired when nobody could reach them.

## Future session: start here, in this order
1. `state/PROGRESS.md`: where we are and what to do next
2. `state/LESSONS.md`: mistakes not to repeat
3. `docs/01-strategy.md`, `docs/02-playbook.md`
4. `docs/03-production.md`: how to build a video
5. `state/BACKLOG.md`: next topics

Before finishing a session: update PROGRESS, DECISIONS, LESSONS and `assets/LICENSES.md`, then commit and push.
Never commit tokens, passwords or `.env` (this repository is public).

## Layout
    docs/      strategy, rules, production, publishing
    state/     progress, decisions, lessons, backlog, metrics
    launch/    channel artwork, setup text, calendar
    assets/    fonts and licences
    pipeline/  make.py, brand.py, audio.py, visuals.py, qa.py, setup.sh
    episodes/  one folder per video (_template to copy)
