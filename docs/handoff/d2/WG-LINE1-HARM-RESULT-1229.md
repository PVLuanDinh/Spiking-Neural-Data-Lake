# D2 line 1: w 0.8125 HARMS holding a cue word over 16 filler turns, on fresh seeds (2026-12-29)
**HARM. Awaits A and B.** Plan `WG-LINE1-HARM-PREDATA-1229.md`, frozen at 0d0253888; A and B both said yes to the run there (08:43Z, 08:41Z). Seeds 54516-54539 (board line 296) are SPENT.

The program's lines, read once:
```
w 0.25 solves 24 of 24 after 1,600 lessons
200 lessons: solved 16 -> 0; mean -0.1849, upper bound -0.1574; worse 23, better 0, equal 1
400 lessons: solved 22 -> 2; mean -0.1315, upper bound -0.1065; worse 22, better 0, equal 2
1600 lessons: solved 24 -> 15; mean -0.0365, upper bound -0.0250; worse 17, better 0, equal 7
HARM
```
Both bars hold: the one-sided 95% upper bound is below 0 after 200 and after 1,600 lessons. **With the reader's start 1 (no bar, printed beside it) only the early loss stays:** 23 -> 1 solved after 200 lessons (-0.219, upper bound -0.180), 24 -> 13 after 400 (-0.038, -0.026), and 24 -> 24 after 1,600 (-0.001, +0.001). So a pool at w 0.8125 is learned from more slowly with both starts; the loss that remains after 1,600 lessons belongs to today's reader (start 160).

## What it closes, as planned
- **The raise of w from 0.25 to 0.8125** for the 256-unit pool with today's reader (P8). TUNED stays. It reopens only by a new signed plan for another reader, an adopted wider pool, or a problem that combines words from different turns. Another value needs its own reason and text.
- **Line 5** (widening adopted first) ends as a condition of this raise; a wider pool's width is read at w 0.25. **Line 6** (re-opened rows, `params_crc` migration) ends: nothing to re-open or migrate. **The long heavy-drive read** ends: it was owed only before a recommendation.

## What it doesn't say
- One problem (hold one cue word over fillers), one value, 256 units, the pool alone. No real brain was run at 0.8125. Nothing about smaller w, wider pools or the cause.
- Read 1b (stable on a long wake) and the claim of Dec 6 (more memory on synthetic streams at 2,048 units) stand.

## Smallest visible difference
At power 0.8: 0.021 planned after 1,600 lessons (SD 0.039). Found: 0.037.

## The run
24 seeds, 08:43:28Z to 08:44:43Z on 4 cores in the cloud, all exit 0, none stopped or repeated (`wg_line1_look_1229/harm_run/`: rows, `rc.out`, `read.out`, `start1.out`). Pinned files and the `src` tree checked just before. Files that exist only on the PC were not searched for these seeds.
