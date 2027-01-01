# Strategy (decided 31 Dec 2026)

**Update 1 Jan 2027:** length, schedule and the 12-upload rule below are superseded by `../state/DECISIONS.md` and `../state/PROGRESS.md`.

Figures marked **(3rd party)** come from vendors or blogs, not the platform. Re-check anything money-related before relying on it.

## Summary
| Area | Decision |
|---|---|
| Channel | **PATCHED**: true stories of machines repaired when nobody could reach them |
| Niche | Science & engineering storytelling (space first) |
| Audience | English-speaking, US first, 18-44, curious about tech, space and software |
| Language | English |
| Platforms | YouTube Shorts (primary); same file on Instagram Reels and Facebook Reels |
| Length | 61-75 s |
| Format | One real repair per video: impossible problem → clue → clever fix → payoff |
| Visuals | Public-domain-style NASA archive photos + original code-drawn diagrams |
| Voice | Kokoro TTS `am_michael`, speed 1.08 |
| Music / SFX | Original, synthesised by our own code |
| Tools | Python, Pillow, ffmpeg, Kokoro, faster-whisper |
| Schedule | 4 per week: Wed 7 pm, Thu 7 pm, **Fri 4 pm**, Sat 7 pm US Eastern |

## Why, with sources

**Niche.** In a study of 300 channels' Studio data, Education & Science had the highest median **long-form** RPM ($10.22, but the middle half spans $2.31-19.50). Shorts pay only about 3-14% of long-form ($0.02-1.48 RPM across niches). [AIR Media-Tech](https://air.io/en/air-data-findings/which-youtube-niche-makes-the-most-money-in-2026-ranked-by-real-rpm-and-cpm) **(3rd party)**. So Shorts are for reach; long-form is where the money is.

**Why "repairs" and not "space facts".** YouTube will not monetise generic, templated or mass-produced content, or AI personas posing as experts on health, money, law or politics. It accepts tools used to tell a well-researched, original story. [YouTube monetisation policy](https://support.google.com/youtube/answer/1311392?hl=en). A repair is a story with a built-in problem, stakes and payoff; each needs its own research and diagrams. Finance and health were rejected for the persona rule and lower measured RPM.
*Not proven:* that "repairs" as a sub-niche has audience demand. It is my judgement. Episodes 1-10 are the test (see the kill rule below).

**Audience and language.** English reaches the higher-paying ad markets. Narration is synthetic, so no accent or filming skill is needed.

**Platforms** (owner's choice, 31 Dec 2026: YouTube, Instagram, Facebook only).
- YouTube is the primary route to ad income. Check your country on the [availability list](https://support.google.com/youtube/answer/7101720?hl=en).
- Facebook Content Monetization is invite-only. [Summary](https://www.whattoupload.com/blog/facebook-reels-monetization) **(3rd party)**
- Instagram is for reach and brand deals. Reels over 3 minutes are not recommended to new audiences. [PostReadyGo](https://www.postreadygo.com/blog/facebook-reels-vs-instagram-reels) **(3rd party)**

**Length 61-75 s.** A 2023 study of 5,400 Shorts found those holding viewers over 50 s averaged the most views; that requires a video longer than 50 s that people finish. [TubeBuddy summary](https://www.tubebuddy.com/blog/youtube-shorts-length) **(3rd party)**. YouTube publishes no ideal length. Caveat: a weak story at 65 s does worse than a strong one at 35 s.

**Visual style.** Real imagery builds trust and needs no realistic-AI disclosure; custom diagrams are what make the channel not look templated. NASA material is usable with credit, without logos and without implying endorsement. [NASA guidelines](https://www.nasa.gov/nasa-brand-center/)

**Voice, sound, tools.** All free and local, so no accounts, fees or usage caps. Kokoro is Apache-2.0. Own music means no Content ID claims. See `../assets/LICENSES.md`.

**Schedule.** Buffer's 1.8M-video analysis puts Friday 4 pm first for Shorts, then Friday 6-7 pm; evenings are strong and Mon/Tue weakest. [Buffer](https://buffer.com/resources/best-time-to-post-on-youtube/) **(3rd party)**. Replace these times with Studio's "When your viewers are on YouTube" after 2-4 weeks. Four a week is what the quality bar allows.

## Income: realistic expectations
- Shorts route to ad revenue: 1,000 subscribers + 10M Shorts views in 90 days, rising to **20M from 1 Feb 2027**. Long-form route: 4,000 watch hours, rising to 8,000. [darebay](https://darebay.com/en/content-farm/youtube-shorts-automation), [UpTube](https://www.uptube.io/blog/youtube-new-policies-2026) **(3rd party; confirm in Studio → Earn)**. A new channel should not expect ad income soon.
- Order of income: (1) none for months; (2) affiliate links (space/engineering books, kits); (3) sponsors in tech/education; (4) 8-12 min long-form compilations once 3+ related Shorts work; (5) YPP ads.

## Kill / double-down rule
After 12 uploads (about 3 weeks):
- median "stayed to watch" under 60% → rework hooks and first frame;
- good stay rate but average viewed under 60% → tighten scripts, try 45 s;
- both fine and views still flat after 24 uploads → widen from space to engineering disasters-averted (bridges, software, ships).
