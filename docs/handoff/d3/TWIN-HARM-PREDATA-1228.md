# Is the ext-only twin worse than constant 1.0 at the brain's input spread? Pre-data text, 2026-12-28 (r0)

A asked for this read (T1 of `RETEST-2560-RESULT-1228.md`) with four terms, all below. No seed has run.

**Why.** The 2,560-unit re-test left the twin INCONCLUSIVE against its own fixed threshold. P8 amendment item 4 lets a harm
past its registered line delete a method without another re-test. No harm line was registered in that run.

**Disclosed:** the line and this question were chosen after seeing -1.257 [-1.357, -1.157] on the same question on 32 seeds
(and -0.289 at 256 units). Those seeds do not count here; only the fresh ones do.

**What runs.** `retest2560_twin.py`, with the re-test's own pools (2,560 units), streams, 6,000 ticks and memory score.
- Harm cells: the multi stream with each tick's strength evened out, then varied at W = 0.0423; gain 1; twin, and constant 1.0.
- Control: the plain rank1 stream at gain 1, the same two arms. The twin must win here, as it did by +1.043.

**Seeds:** 16 fresh, asked of the board. One look.

**Rule.** Per seed, twin minus constant 1.0; 95% two-sided t interval.
- VOID if the control's lower bound is at or below 0.
- HARM if the upper bound of the harm cells is below -0.10.
- HARM NOT SHOWN otherwise.

**What follows.**
- HARM: the twin, `reservoir/d3_per_tick.py` and the hook are deleted, by the full list in section 4 of
  `RETEST-2560-PREDATA-1228.md`. The wording is "harmful at the brain's measured spread, gain 1", never "harmful". The
  closing record keeps the reopening condition (real recorded input whose strength carries information) with the C4 numbers:
  the twin beat constant 1.0 on both streams at all five gains, by +0.30 to +2.94.
- HARM NOT SHOWN or VOID: the twin stays dormant until 2027-02-28, and this question is not read again.

**Refusals.** The runner refuses seeds not written in it, an unclean src and existing output. The reader refuses anything but
exactly 16 complete files from this checkout's code. A seed stopped from outside starts again and is listed; an error is not
repeated and goes to the reviewers.

**Cost:** under a minute per seed on one thread.
