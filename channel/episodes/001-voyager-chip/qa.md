# QA report: 001-voyager-chip

| Check | Result | Value |
|---|---|---|
| Resolution 1080x1920 | PASS | 1080x1920 |
| 30 fps, H.264, AAC | PASS | ok |
| Duration 61-90 s | PASS | 65.3 s |
| Loudness -14 LUFS (±1.5) | PASS | -14.6 LUFS |
| True peak <= -1 dBTP | PASS | -1.4 dBFS |
| No black frames | PASS | 0 |
| No frozen picture over 2.5 s | PASS | none |
| No silent gaps over 0.8 s | PASS | 0 |
| Speech matches script (>= 90%) | PASS | 98% |
| Captions 0.3-2.6 s each | PASS | 0.30-2.36 s |
| First caption at 0 s | PASS | 0.00 s |
| Voice at least 12 dB above music/SFX | PASS | 13.9 dB |
| File under 100 MB (GitHub limit) | PASS | 11.2 MB |

## Transcript of the final mix (whisper small.en)

They fixed a dying computer 15 billion miles away, and they couldn't test the fix first. Voyager 1 launched in 1977. In November, 2023, it started sending home gibberish. It could still hear Earth, but it had stopped making sense. In March, engineers sent it a poke and got back a copy of its own memory. One chip had failed, 3 % of that computer's memory with part of its program stuck inside. nobody can swap a chip out there and the spare memory died back in 1981 so they cut the code into pieces hid them in free space and rewired the references by hand no simulator no test rig they checked it by reading it on April 18th they hit send 22 and a half hours to get there 22 and a half hours to hear back on April 20th Voyager answered in data they could read by June all four science instruments were working again, and in November, 2026, it got a full light day from home. So the next fix is even harder.

## Differences from script (usually number formatting)

- insert: script=[] heard=['first']
- insert: script=[] heard=['memory']
- insert: script=[] heard=['back']
- replace: script=['4'] heard=['four']
- insert: script=[] heard=['again']

## Manual review and fixes (first build)

Found by looking at frames and checking the script against sources; all fixed before the final render:

1. Tick and cross symbols rendered as empty boxes (font had no glyph). Now drawn as lines.
2. Frame 1 showed "0" on the hook counter. Frame 1 now shows the full number and first caption.
3. A ticking distance counter implied a live 15 billion miles; Voyager is now past 16 billion. Now static, "when it broke".
4. Script said Voyager "couldn't talk back". It was still transmitting, but the data was unreadable. Rewritten.

## Not checked by machine or by me
- Nobody has *listened* to the audio. Levels, transcript and loudness are measured; voice feel, music taste and SFX need a human ear once.
- Not previewed inside the YouTube/TikTok apps on a phone.

