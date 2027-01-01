# Lessons learned

- Anton and JetBrains Mono lack reliable tick/cross glyphs: draw symbols as shapes, and always view stills.
- Render workers must use `spawn`. `fork` after loading TTS/ASR models hung the render and nearly exhausted memory.
- `python3 -m venv` fails here (no ensurepip): use `pip --target`.
- `pkill -f <script name>` also kills the shell running that command.
- Giving Whisper the script as a prompt made it skip words; transcribe without a prompt.
- base.en reported a doubled word that small.en did not: confirm with the bigger model before editing audio.
- A music bed that looked fine in code measured only 6 dB under the voice. QA now requires 12 dB.
- A live-looking distance counter turned a 2024 figure into a false 2026 one. Date every changing number.
- Check verbs literally: "couldn't talk back" was wrong (it transmitted, unreadably).
- Single-source facts are marked in research.md.
- Check the latest mission news before scripting or posting: Voyager 1 had a month-long dropout right after episode 001's final event.
- Scripts under ~165 words render below 61 s at speed 1.08. Add sourced facts, not filler.
- Short 001: a dim still held for 6 s, with no subject name on screen, got 23.9% stayed. Open on a real object, the problem, and 4-6 big words.
- Don't open on the resolution ("they fixed").
- Whisper needs `av` below 17.
- Long renders exceed 10 minutes with QA: run in the background.
