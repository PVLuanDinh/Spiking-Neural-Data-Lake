# D2 line 1, a look on spent seeds: w 0.8125 makes the pool worse at problems that need earlier turns (2026-12-29)
**Exploratory. Awaits A and B.** Plan committed before the run at b0f59b918 (`wg_line1_look_1229/PLAN.md`). Spent seeds 261300-261395 (T131's block); nothing fresh was used. About 2 core-hours in the cloud; no brain was built.

## What was found
**One-turn problems: no difference at all.** On ii.xor, ii.twin and aii, w 0.25 -> 0.8125 moved 0 of 9,216 fired lines and 0 of 9,216 membranes (seeds 0 and 100-107; a gain-8 control moved 8,112 to 8,157 membranes). The posed read resets the pool
and reads after one tick, so a link inside the pool has no earlier spike to carry. The other one-turn problems weren't run; they are read the same way.

**Problems that need earlier turns: harm**, 96 paired seeds, the solve of today's reader (`event.v3/vrls160`):

| Problem | Lessons | Seeds solved, w 0.25 -> 0.8125 | Held score | Paired difference [95%] |
|---|---|---|---|---|
| f16 (16 turns between cue and question), main | 200 | 46 -> 0 | 0.940 -> 0.782 | **-0.159 [-0.177, -0.141]** |
| f16 | 400 | 79 -> 14 | 0.980 -> 0.864 | -0.117 [-0.131, -0.102] |
| f16 | 1,600 | 96 -> 74 | 0.999 -> 0.969 | -0.030 [-0.037, -0.022] |
| f64, main | 1,600 | 8 -> 0 | 0.624 -> 0.518 (chance 0.5) | **-0.106 [-0.144, -0.068]** |

f64 after 200 and 400 lessons is in `read.out`: also worse, both intervals below 0.

## Why the numbers can be trusted
- The pool alone was read, not a brain. For w 0.25 every percept of seeds 261300 and 261301 equals the real brain's, bit for bit, and all 288 f16 scores (96 seeds, three reads) equal the signed block's rows.
- No real brain was ever run at w 0.8125: that arm rests on the same code with one changed number.

## What it doesn't say
- It is not a registered harm: the seeds were spent, and other work had already looked at them at w 0.25.
- One value (0.8125), 256 neurons, one reader. Nothing about smaller w, about a wider pool, or about why. A likely cause, not tested: stronger links mix the filler turns into the trace of the cue.
- Read 1b stands: w 0.8125 is stable. Stable is not useful.

## Proposed (A and B rule)
1. One small registered harm read on 24 fresh seeds, f16 only, about 0.1 core-hour: `WG-LINE1-HARM-PREDATA-1229.md`.
2. If HARM: the raise of w is closed, and with it lines 5 and 6 and the heavy-drive read as far as they serve it. TUNED stays (w 0.25). If not: parked, review 2027-02-28.
