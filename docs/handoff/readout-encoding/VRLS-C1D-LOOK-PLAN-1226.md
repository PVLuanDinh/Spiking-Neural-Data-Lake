# Why vrls misses c1d's new texts: plan of a small look (T131, 2026-12-26)

SIGNED by A (09:27Z, at d1840cb9b) and by B (09:29Z, with the change to rho 100 below), and by A again with it (09:29Z, at ba719b953). Ordered by their joint ruling in `POSED-READER-BENCHMARK-RESULT-1226.md`. It is exploratory:
spent seeds only, never evidence for a reader, and it decides nothing about the choice between ticks4 and vrls. Due by 2027-01-31.

## The suspect
vrls starts its solve at P = I, which is a ridge of 1. The ridge never grows, and c1d's 32 taught texts come round about 50 times each in 1,600 lessons,
so by the end the ridge is about 1/1,600 a lesson and the reader fits the taught texts almost exactly. A stronger ridge may answer new texts better.
This fits what is on file: 12,800 lessons gave the same scores as 1,600.

## The method (`vrls-c1d-look-1226/look.py.txt`, sha256
84a36aa438ba8c44fa88de6cb1ab0c410782cd12ce4091141373f5091404fd88)
1. **Record once.** For each seed, the percept of all 52 texts (32 taught, 12 held, 8 validation) through the benchmark's own bind, no lesson given:
   the membrane v that vrls reads and, for a side look, the fired lines that event.v1/raw reads.
2. **Refit offline.** The reader's own running standardisation over the block's own 1,600 lessons in order, then the ridge solve.
3. **The repeat check.** At today's ridge the refit must give vrls's own 48 answers in the block, on every seed of the half. One difference: VOID, stop.
4. **The list, fixed here:** today's ridge of 1, and rho x lessons with rho 0.01, 0.1, 1, 10 and 100. Nothing is added after the first half is seen.
   Rho 100 was added by B after reading the seed 3 line below: the taught texts' average direction holds about 12,800, which rho 10 (16,000) only just
   passes. If the strongest is chosen, the result says that the best may lie higher.
5. **Choose on 261200-261247**, by the share right of the 20 texts that were never taught. A tie goes to the weaker ridge. The choice is written into this
   file and pushed before the other half is refitted. The script does not enforce that, so the order of the commits is the proof; the result names them.
6. **Check once on 261248-261295**, the chosen ridge minus today's, paired by seed, on the 20 texts.

The 8 validation texts are clean here: the driver reads only the teach and future splits, and in `src/` only the growth loops and their instruments
read validation, never for vrls. future_d stays closed. Each text is read once, because the block's four reads of a text always agreed.

## What counts, fixed before the run

| Reading | When (second half, one-sided 95% t bounds of the gain) | Then |
|---|---|---|
| YES, the fixed ridge is a cause | the lower bound is above 0 and the mean gain is at least 0.013 | a repaired vrls may be designed: a new reader, its own plan, fresh seeds |
| NO | today's ridge was chosen, or the upper bound is below 0.013 | stop, back to A and B |
| UNSETTLED | anything else | stop, back to A and B |

A ridge that grows with the lessons is not today's recursion with another start value. A repaired reader needs its own online rule, and that rule is what
gets tested; the refit shows only that the strength matters. If the ridge makes no difference at all, this reads NO only 25 to 55% of the time and mostly
UNSETTLED (A). So UNSETTLED is never written as "the ridge may still be the cause"; the gain and its interval are given.

0.013 is half of the 0.026 that vrls was behind ticks4. YES does not say that the ridge is the whole cause: the text will also give the 12 held texts alone
beside ticks4's and event.v1/raw's answers on file.

**Report only:** event.v1/raw's fired lines under today's ridge. If they do better than the membrane under the same ridge, the percept is a second suspect.

## Sample size (P1)
- One-shot: 48 spent seeds a half is all there is. No fresh seed.
- Measured SD: 0.1155 for two different readers on 12 texts, so about 0.09 on 20. Two ridges on the same percepts should differ less.
- Power for a true gain of 0.026 on 48 seeds: 0.63 at an SD of 0.09, 0.81 at 0.07, 0.97 at 0.05. The first half gives the SD; if it puts the power
  below 0.8, that is written down before the second half is read.

margin: 0.013 (mean share of the 20 texts)

## What was tried first, on seed 3 only (the benchmark's fixture seed, never evidence)
- The refit repeats vrls's 48 answers there, with 0 differences.
- Seen, so that nobody has to find it later: today's ridge got 10 of 12 and 8 of 8; the four stronger ones 11, 11, 12 and 12 of 12, and 8 of 8. The list up to
  rho 10 was written before that.
- `selftest` reaches each reading once, and the other half's seeds are refused.
- The first version of the side look read a silent line as "not a number". It was wrong, seed 3 showed it, and it is repaired.

## Cost
About 5 seconds a recording and under a second a refit: 192 recordings, under 10 minutes at four at a time in the cloud. No battery is owed; no `src/` change.

## Asked of A and B
Your signatures on this text and on the script at the hash above. Then the first half runs.

## The choice (2026-12-26, written and pushed before any seed of 261248-261295 was refitted)
**rho 10.** First half, 261200-261247: the refit repeats vrls's own answers on all 48 seeds, with 0 differences. `choose-stdout.txt` has every strength.
- The SD of the gain is 0.084 there. That puts the power for a true gain of 0.026 at about 0.68, below 0.8, as this text said it would have to disclose.
- All 192 percept files, both halves, were recorded before this line. Recording gives no answer and no score.
