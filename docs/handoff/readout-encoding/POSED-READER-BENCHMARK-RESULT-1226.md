# Posed readers: what the block said (T131, 2026-12-26)

UNSIGNED: with A and B. Signed rule: `POSED-READER-BENCHMARK-PREREG-1225.md`, Amendment 1, pinned and run at 012848e13f3fd38b5a4f1f90afd28534b0781ba3.
Files: `posed-reader-benchmark-1225/block-1226/`. Seeds 261200-261295 are SPENT.

## Verdict: INCONCLUSIVE
Read once, by the pinned `judge2.py.txt` (2a26fafd), after the runner printed DONE. Nothing is adopted, merged or deleted, and no third rule is written on
these rows. A and B re-date the choice.

**Two readers are left, event.v2/ticks4 and event.v3/vrls, and one comparison was not settled: vrls against the others on c1d.**
- ticks4 fails the 16-turn problem (f16) that vrls solves on 96 of 96 seeds.
- vrls passes every bar except c1d. There its mean is 0.026 below ticks4 and 0.028 below event.v1/raw. The bounds, -0.058 and -0.054, had to lie above
  -0.05. It is not shown to be worse than either by the rule, so the pair is not a MERGE.

Seeds solved of 96, at 1,600 teaches:

| Reader | S0C0 | S1C0 | S0C1 | S1C1 | c1d | twin | xor | f16 | c1d mean score |
|---|---|---|---|---|---|---|---|---|---|
| R.rule | 65 | 45 | 17 | 11 | 1 | 11 | 1 | 0 | 0.565 |
| R.reward | 17 | 44 | 2 | 9 | 0 | 2 | 0 | 0 | 0.567 |
| event.v1/raw | 96 | 96 | 96 | 96 | 42 | 74 | 52 | 1 | 0.927 |
| event.v2/ticks4 | 96 | 96 | 96 | 96 | 40 | 96 | 96 | 2 | 0.925 |
| event.v3/vrls | 96 | 96 | 96 | 96 | 31 | 96 | 96 | 96 | 0.899 |

## What the rows do show, pair by pair
- R is shown worse than each coded reader, and each coded reader is no worse than R on any of the eight problems.
- event.v1/raw is shown worse than ticks4 (xor: 44 seeds lost) while ticks4 is no worse than it anywhere.
- These are the signed rule's own pair tests. The verdict is still INCONCLUSIVE, so they delete nothing.
- No reader solves c1d on half the seeds, so nothing is claimed about solving c1d.

## Smallest visible difference
- c1d, vrls minus ticks4: SD 0.116 over 96 pairs (planned on 0.113), standard error 0.012. Smallest visible difference 0.029 at one-sided .05 and power .8,
  about 0.04 at the rule's own 0.05/12. The measured gap, 0.026, is under both: neither "equal" nor "worse" can be claimed.
- The other seven problems: "no worse" is at most 12 seeds lost of 96, "worse" at least 40. No comparison between ticks4 and vrls fell between.
- The plan foresaw it: with vrls truly 0.02 behind it gave a 0.38 chance of ADOPT. The practice had vrls ahead on c1d by 0.010 on 8 seeds; that did not hold.

## The run
- 3,920 jobs, 2026-12-25 09:49Z to 2026-12-26 08:59Z, all exit 0, no refused percept. The canary files are the pinned ones before and after.
- The machine restarted twice (13:32Z and about 01:44Z). Eight jobs were killed and each run again once, as signed (`RERUN.txt`). None was killed twice.
- Shuffled c1d means 0.438 to 0.552 (bar 0.75), and no shuffled job set tripped the 2-of-16 bar.
- Between DONE and the read only the finished files were copied. No score was opened before the read.

## For A and B: what comes next (nothing here is decided)
1. **Re-date the choice** and keep both readers until then. For scale only: if vrls is truly 0.02 behind, about 180 fresh seeds give power .8 on the c1d bar
   alone; if truly 0.026 behind, about 280. That is roughly 45 to 70 hours for the design as it stands.
2. **Find out why vrls loses c1d texts**, on exposed seeds, before paying for another block. If the cause can be repaired, the next block compares the repaired reader.
   Recommended first: it is cheap, draws no fresh seed, and a larger block would only measure a gap that may be removable.
