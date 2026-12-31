# Research: Voyager 1 memory repair

## Sources
- A. [JPL, 22 Apr 2024: Voyager 1 resumes engineering updates](https://www.jpl.nasa.gov/news/nasas-voyager-1-resumes-sending-engineering-updates-to-earth/) (primary)
- B. [NASA blog, 4 Apr 2024: cause pinpointed](https://science.nasa.gov/blogs/voyager/2024/04/04/engineers-pinpoint-cause-of-voyager-1-issue-are-working-on-solution/) (primary)
- C. [EE Journal, 3 May 2024, quoting JPL chief engineer Jeff Mellstrom](https://www.eejournal.com/article/jpl-software-update-rescues-failing-voyager-1-spacecraft/)
- D. [JPL, 13 Jun 2024: science data from all four instruments](https://www.jpl.nasa.gov/news/voyager-1-returning-science-data-from-all-four-instruments/) (primary; read through a search excerpt)
- E. [NASA: what is a light-day](https://science.nasa.gov/mission/voyager/voyager-1/voyager-1-what-is-a-light-day/) (primary; search excerpt)

## Claim → source
| Script claim | Source |
|---|---|
| 15 billion miles when it broke | A |
| Couldn't test the fix first: no tools, testbeds or emulators; checked by inspection | C (single source) |
| Launched 1977 (5 Sep) | A, C |
| Unreadable data from 14 Nov 2023; still received commands | A, C |
| Poke 1 Mar 2024, memory readout returned | B, C |
| One chip failed, about 3% of FDS memory, holding code | A, B |
| Backup FDS memory failed in 1981 | C (single source) |
| Code split, relocated, references updated | A; "by hand" from C |
| Sent 18 Apr, confirmed 20 Apr; 22½ h each way | A |
| All four science instruments working by June 2024 | D |
| One light-day from Earth, 18 Nov 2026 | E |
| "48 hours per question + answer" | follows from E |

## Deliberately left out
- The October 2026 thruster fault and the current instrument count: still changing.
- Chip part number and cosmic-ray theory: cause is unknown.

## Simplifications
- The memory grid and relocation animation are illustrative (labelled "simplified"); part count and positions are not real addresses.
- The April patch restored engineering data; science data followed in May-June with further patches. The script keeps them as separate beats.
