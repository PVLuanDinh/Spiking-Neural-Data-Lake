# Posed readers: what the practice said (T131, 2026-12-25)

For A and B. Development rows on exposed seeds 261003-261010 (board line 243), never evidence. No fresh seed is claimed or drawn.
Signed text: `POSED-READER-BENCHMARK-PREREG-1225.md`, run at e382310e1e4d1c2ac5ee161dd10cd5488e3bb0d5. Files: `posed-reader-benchmark-1225/practice-1225/`.

## The run
320 jobs, all exit 0, none rerun, no refused percept; the canary files are the pinned ones before and after. 03:24Z to 08:51Z, four at a time.

## The signed check says no
`judge.py.txt --practice`: every problem stays at 1,600 teaches, and the block would read **INCONCLUSIVE 98.75%** of the time, ADOPT vrls 1.25%.
The bar is 0.80, so no block may be claimed and the plan comes back to A and B, as signed.

Seeds solved of 8, at 1,600 teaches:

| Reader | S0C0 | S1C0 | S0C1 | S1C1 | c1d | twin | xor | f16 |
|---|---|---|---|---|---|---|---|---|
| R.rule | 6 | 4 | 1 | 0 | 0 | 0 | 0 | 0 |
| R.reward | 1 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| event.v1/raw | 8 | 8 | 8 | 8 | 2 | 7 | 4 | 0 |
| event.v2/ticks4 | 8 | 8 | 8 | 8 | 3 | 8 | 8 | 0 |
| event.v3/vrls | 8 | 8 | 8 | 8 | 4 | 8 | 8 | 8 |

## Why: one problem, c1d
- vrls solves every seed of the other seven problems. All of the doubt is c1d.
- On c1d the three coded readers get 9 to 12 of the 12 untaught texts right (means 0.917, 0.927, 0.938). "Solved" asks for all 12, so
  one wrong text fails the seed. Which reader has a clean seed then looks like chance: ticks4 solves 2 of 8 seeds that vrls does not.
- That puts the true rate of lost seeds near the 0.25 bar, so more seeds do not rescue the rule: 0.24 for ADOPT at 192 seeds.
- More teaches do not help either: all three score the same at 1,600 and at 12,800 on every seed.

## What could change (`whatif.py.txt`, 4,000 made-up blocks a line, rates from these 8 seeds)

| Change | Chance of ADOPT vrls |
|---|---|
| none, 48 seeds | 0.01 |
| 1. c1d judged by its mean held score, margin 0.05, paired; the other seven as signed; 48 seeds | 0.80 as measured, 0.60 if vrls and ticks4 are truly equal on c1d |
| the same, **64 seeds** | 0.95 as measured, 0.79 if truly equal, 0.27 if vrls is 0.02 worse, 0.002 if 0.05 worse |
| 2. c1d reported but not decisive, 48 seeds | 0.91 |

**Proposed: change 1 at 64 seeds.** The 0.05 margin on the held score is the old skeleton's own, written before these rows, and the signed text
called its replacement a looser departure. It keeps c1d, one of only two problems that ask new texts. Change 2 is cheaper but drops that.

Against it, so that nobody has to find it later:
- It is chosen after seeing the practice, in which vrls has the best c1d mean. Only a block on fresh seeds can carry the claim.
- The spread on c1d comes from 8 seeds, so every power above is rough. A paired t bound on scores of 12 texts also needs its own false-pass check.
- It is a new decision rule: a new judge file with its own planted cases, read by C and D, and both signatures again.
- Whatever the rule, vrls solves c1d on half the seeds here, so a verdict may still have to say "no claim" about solving c1d.

## Cost, measured
A block at 1,600 teaches: about 14 hours for 48 seeds (2,000 jobs) or 18 hours for 64 (2,640 jobs), four at a time in the cloud. The practice's jobs read
at both budgets, so this scales the longer read down in proportion.

## Asked of A and B
Change 1, change 2, or leave the rule and re-date the choice. No seed is claimed until both have signed the text that follows.
