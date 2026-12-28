# Is the ext-only twin worse than constant 1.0 at the brain's input spread? Pre-data text, 2026-12-28 (r1)

A asked for this read (T1 of `RETEST-2560-RESULT-1228.md`) with four terms, all below. No seed has run.

**Why.** The 2,560-unit re-test left the twin INCONCLUSIVE against its own fixed threshold. P8 amendment item 4 lets a harm
past its registered line delete a method without another re-test. No harm line was registered in that run.

**Disclosed:** the line and this question were chosen after seeing -1.257 [-1.357, -1.157] on the same question on 32 seeds
(and -0.289 at 256 units). Those seeds do not count here; only the fresh ones do.

**What runs.** `retest2560_twin.py`, with the re-test's own pools (2,560 units), streams, 6,000 ticks and memory score.
- Harm cells: the multi stream with each tick's strength evened out, then varied at W = 0.0423; gain 1; twin, and constant 1.0.
- Control: the plain rank1 stream at gain 1, the same two arms. The twin must win here, as it did by +1.043.

**Seeds:** 54500-54515, board line 265. All 467 distinct remote heads were searched for 54500-54516 as numbers and inside written
ranges (every text file, `.json` too): no use. The only covering range is a G10 sentence saying 53000-54999 was unnamed. One look.

**Rule.** Per seed, twin minus constant 1.0; 95% two-sided t interval.
- VOID if the control's lower bound is at or below 0.
- HARM if the upper bound of the harm cells is below -0.10.
- HARM NOT SHOWN otherwise.

**What follows.**
- HARM: the twin, `reservoir/d3_per_tick.py` and the hook are deleted, by the full list in section 4 of
  `RETEST-2560-PREDATA-1228.md`. The wording is "harmful at the brain's measured spread, gain 1, with its
  calibrated constant 99416", never "harmful": the loss belongs to the threshold's level, since a fixed threshold at the
  twin's mean (5.09) lost as much (1.053 against 2.395) (C). The closing record says in one sentence that the twin is worse
  than constant 1.0 where every tick's strength is nearly even and better where the input's strength carries the answer
  (C4: both streams, all five gains, +0.30 to +2.94) (B). It reopens on real recorded input whose strength carries
  information, or with another constant.
- HARM NOT SHOWN or VOID: the twin stays dormant until 2027-02-28, and this question is not read again.

**Refusals.** The runner refuses seeds not written in it, an unclean src and existing output. The reader refuses anything but
exactly 16 complete files from this checkout's code. A seed stopped from outside starts again and is listed; an error is not
repeated and goes to the reviewers.

**Cost:** under a minute per seed on one thread.
