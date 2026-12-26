# Posed readers: what the block said (T131, 2026-12-26)

SIGNED by B at b62693d61 (09:17Z) and by A (09:17Z, once the lines A asked for are in: they are, in this commit). Both recounted the 3,920 rows with
their own code and got the same verdict. Signed rule: `POSED-READER-BENCHMARK-PREREG-1225.md`, Amendment 1, pinned and run at 012848e13f3fd38b5a4f1f90afd28534b0781ba3.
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
- The plain 95% intervals for vrls on c1d are -0.0495 to -0.0026 (minus ticks4) and -0.0469 to -0.0087 (minus event.v1/raw). So vrls is probably a little
  behind; how far is not settled, and the signed rule asks for more, so the verdict does not change.
- Nearly all the spread comes from asking only 12 texts a seed: that alone gives an SD of 0.1155 at these scores, and 0.1155 was measured (reviewer B).
- The other seven problems: "no worse" is at most 12 seeds lost of 96, "worse" at least 40. No comparison between ticks4 and vrls fell between.
- The plan foresaw it: with vrls truly 0.02 behind it gave a 0.38 chance of ADOPT. The practice had vrls ahead on c1d by 0.010 on 8 seeds; that did not hold.

## The run
- 3,920 jobs, 2026-12-25 09:49Z to 2026-12-26 08:59Z, all exit 0, no refused percept. The canary files are the pinned ones before and after.
- The machine restarted twice (13:32Z and about 01:44Z). Eight jobs were killed and each run again once, as signed (`RERUN.txt`). None was killed twice.
- Shuffled c1d means 0.438 to 0.552 (bar 0.75), and no shuffled job set tripped the 2-of-16 bar.
- Between DONE and the read only the finished files were copied. No score was opened before the read. A slow comparison of the copy on the network drive was
  stopped by hand before the judge started; the judge read the original folder, and the archive given to A and B equals the committed rows (B).

## What comes next (A and B, joint ruling, 2026-12-26 09:17Z)
1. **The choice between ticks4 and vrls moves to 2027-02-28.** Both stay, nothing is deleted, and there is no silent renewal. The dated line in
   `src/snn_data_lake/readout/online_ridge.py` (`VrlsLearner`) says so.
2. **First a look at why vrls loses c1d texts; no new block yet.** It reports by 2027-01-31.
   - Too few lessons is not the cause: in the practice vrls scored the same at 1,600 and at 12,800 teaches on every seed.
   - All three coded readers miss new texts (of 1,152 answers: event.v1/raw 84, ticks4 86, vrls 116). That count is exploratory.
   - Spent seeds only: choose on 261200-261247, check once on 261248-261295. The percepts are recorded once and refitted offline. The refit must first
     repeat vrls's own answers; then a short list of ridge strengths that grow with the lessons, fixed beforehand.
   - The refit scores 20 texts a seed: the 12 held ones and the 8 validation texts, once it is checked that no reader uses those 8. The 12 are also given apart.
   - The plan names beforehand what counts as "the ridge is the cause", and says it stops if nothing on the list helps.
   - Its plan and reading lines go to A and B before it runs. At most 10 core-hours, then it comes back to them.
   - It decides nothing about the choice. A repaired vrls is a new reader: its own plan, fresh seeds, against ticks4 and today's vrls, and it must keep f16
     and the other six problems.
3. **If a new block is needed later, it asks more texts per seed, not only more seeds.** The 8 validation texts may join the 12 if nothing has used them to
   choose anything (to be checked first). B estimates 110 to 170 seeds that way. With 12 texts it would be about 180 seeds if vrls is truly 0.02
   behind and 280 if 0.026, for power .8 on the c1d bar alone. future_d stays closed.
