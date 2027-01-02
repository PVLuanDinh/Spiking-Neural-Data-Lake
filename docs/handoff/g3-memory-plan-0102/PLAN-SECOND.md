# The second look: the same question, with a margin (r2, 2027-01-02, for A and B; r2 adds "How the kind is decided", nothing else)
PLAN-MEMORY.md r2 (48a958e5fa20) holds, except for what this page names. **Nothing has run but checks and times on the trial seeds 9900 and 9901; no score was printed.**
**START DATE: 2027-01-03, or as soon as both have signed and the cost is settled. About 1.6 core-hours, stop at 3.** Used seeds 9354-9378 and 9568-9590, 48, spent by the practice of December 29.

## What changes
1. **Drive 1.1.** Every word drives a unit to 1.1 times its threshold, and the autapse's own link is 1.1, in the search, in the units and in the cut partners (whose cut link stays 0). One number for all kinds.
   Why: at 1.0 a word meets the threshold exactly, and any noise decides. Alif remembers by a raised threshold, so the drive also sets how long it holds: one word about 540 turns at 1.1, 81 at 2 (A).
   At 1.1 about four spreads of the noise are left on both sides at 400 fillers (B). The number comes from this arithmetic and from simulations by A and B, A's on 8 seeds of the first look, not from a score on these 48.
2. **Noise on every voltage:** the pool's, alif's, the autapse's, both parts of the dendritic unit. `check` now shows for every kind that each of these parts moves.
   Alif's raised threshold isn't a voltage and fades so slowly that noise on it adds up to four times as much. It decides nothing: "alif, noisy threshold" is printed, and **stands beside alif as a limit if alif is kept**.
3. **The counted run's problem:** the first of MIXED and "two, xor" on which the kept kind solves at least 44 and its shuffled twin at most 18 of 48, both counted at the lessons that the run will use (480 first, then 1,600). Between
   these and 40 and 24, A and B decide. If it is "two, xor", the kept kind also takes MIXED on the same seeds, without a twin, and must solve at least 23 of 28. **Only a pass on MIXED releases the quarter.**

The problems, arms, reader, order of the kinds, the rule for a job, the rule for the quarter (read again for the kept kind) and VOID are the first look's.

## How the kind is decided, either way
The first of alif, autapse, dendritic that passes both MIXED and "far, noise" stays (passes = solves at least 40 of 48 and is wrong less often than no units, its cut partner and its random twin). Another kind stays only with a job.
**If none passes, no kind is kept on this evidence:** no counted run, and units and quarter go back to A and B by 2027-04-30. There is no third look unless A and B name a new reason (the coordinator, 11:43Z).
The first look and its unfair noise row stay in the record as they are.

## Expected, written before the run
A's try of 1.1 on 8 other seeds, read directly: every kind solves "far, noise" on 8 of 8. So alif is likely to be kept by the fixed order. On "two, xor" alif was wrong in 0.08 in the first look, so a job there for another kind (more than 0.10 better) is doubtful. This is a look on used seeds; it proves nothing.

## Said with the result, whatever it is
- The units of the counted run of December 29 had a drive of 1.0. If the drive changes in the engine, that result speaks of the old units and doesn't carry over.
- If the quarter goes: "not needed beside the units", never "failed"; no feed made for slow neurons was tried; the last commit that holds it is named.
- If alif is kept: its reach (about 540 turns for one word, less under noise) and the line of point 2 stand beside it.
- In the engine the new drive gets new source names (`memory.<kind>.v2`), so that the units of December 29 can still be rebuilt. That build comes after this look, off, reviewed by E and F.

## Pins
look2nd 68763a4b4280, read_2nd e25009c8b452 (self-check: eight planted cases). Checked on 9900: spikes of all six kinds equal the engine's own cells at this drive, the search equals `memory_batch` at this drive, the charge equals the engine's
pool with the feed, on both pools, bit for bit. Time on 9901: 17, 10, 9 and 89 s. Source: main f9fccb6de. The units at 1.1 haven't run through a whole Brain; the engine can't build them yet.
