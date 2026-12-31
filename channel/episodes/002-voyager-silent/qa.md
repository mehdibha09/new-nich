# QA report: 002-voyager-silent

| Check | Result | Value |
|---|---|---|
| Resolution 1080x1920 | PASS | 1080x1920 |
| 30 fps, H.264, AAC | PASS | ok |
| Duration 61-90 s | PASS | 65.5 s |
| Loudness -14 LUFS (±1.5) | PASS | -14.5 LUFS |
| True peak <= -1 dBTP | PASS | -1.3 dBFS |
| No black frames | PASS | 0 |
| No frozen picture over 2.5 s | PASS | none |
| No silent gaps over 0.8 s | PASS | 0 |
| Speech matches script (>= 90%) | PASS | 96% |
| Captions 0.3-2.6 s each | PASS | 0.36-2.26 s |
| First caption at 0 s | PASS | 0.00 s |
| Voice at least 12 dB above music/SFX | PASS | 15.0 dB |
| File under 100 MB (GitHub limit) | PASS | 10.6 MB |

## Transcript of the final mix (whisper small.en)

Voyager 1 went silent, 16 billion miles away. A clue was sitting in records from 1981. On November 14, its data stopped, but its radio signal kept coming, like a phone line with no words on it. Four days later, it passed one light day from Earth. Now every command takes a full day to get there. The reply takes another day. One question, two days. This had happened twice before, in 1981 and in 2023, each time for a different reason. So the team went back to both sets of old records. The 1981 notes described bad state vectors, a list of computer settings, get them wrong and the data stops. So they reset the data computer and set that list right again. On December 8th, health reports came back. The team made sure it was safe. Then, on December 19, the science returned too. It also sent home copies of its memory so engineers can check its health. But what scrambled those settings? At last report, NASA was still looking.

## Differences from script (usually number formatting)

- insert: script=[] heard=['sitting']
- replace: script=['14th'] heard=['14']
- insert: script=[] heard=['on', 'it']
- insert: script=[] heard=['for']
- replace: script=['cause'] heard=['reason']
- insert: script=[] heard=['then']
- replace: script=['19th'] heard=['19']
- insert: script=[] heard=['also']
- insert: script=[] heard=['home']
