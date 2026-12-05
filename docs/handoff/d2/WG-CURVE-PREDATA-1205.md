# Rows (a) and (b) after the weight-scale claim: pre-data text r0 (for reviewers C+D, 2026-12-05)

Background: part M signed CLAIM (WG-MEASURE-PREDATA-1205.md, sections 10 and 10a). Its wording leaves one
question open: is the memory gain a criticality effect, or simply the effect of stronger recurrence? Rows (a) and
(b) are the next reads C+D named. Row (c), the posed problems, waits on the census.

## Row (a): memory against sigma along the w grid (report only, no test, no claim)

**What it reads.**
- E1 memory capacity (MC) on rank1 and multi, at every w of part P's grid at g 4:
  {0.25, 0.375, 0.5, 0.5625, 0.625, 0.6875, 0.75, 0.8125, 0.875, 0.9375, 1.0}.
- Seeds: the 8 spent dev seeds 49073-49080 (board line 101, SPENT). They are re-used report only, with no
  fresh claim.
- sigma at each w is part P's median on kick set A, already recorded in `wg_band/`.

**Runner.** `wg_curve.py run`, built on the same builder, `parity()` reds and `run_mc` as part M. It writes
per-seed `.part` files renamed on completion. A crashed seed refuses, and the reader refuses an incomplete set.
The cost is about 1 minute per seed, and it runs detached (setsid), never inside a harness job.

**Reading rule** (`wg_curve.py read`, printed once), per stream:
1. peak = the w with the largest median MC across seeds.
2. drop = MC(peak) - MC(w 1.0), paired over seeds.
3. If peak is not 1.0 and the mean drop exceeds 2 standard errors, the label is **PEAKS THEN FALLS (criticality
   reading)**, and the median sigma at the peak is printed beside it.
4. Otherwise the label is **STILL RISING OR FLAT AT THE TOP (stronger-recurrence reading)**.

Both labels are descriptive. Neither changes section 10's claim or its wording.

**Disclosed limits.**
- The grid's top is w 1.0, where median sigma is 1.046, just above the band. A fall that sets in beyond 1.0
  would be missed, so the "still rising" label cannot rule a criticality peak out.
- 8 seeds only.
- The smoke on fixture seed 0 is code-only: 22 rows, numbers not looked at for the reading.

## Row (b): does w* transfer to a wider pool? Width proposal

**What it would do.** Run part P (band finder) and then part M (memory) again at a wider N, with w* re-found
there. Each would have its own pre-data text, seeds, cap line and reviewers' confirm. That text is not written
until the width is ruled.

**Proposal: N = 2,048.**
1. **2,048 is the width the live brain would run.** Widening keeps N 2,048 (prereg a7, PR 17), so if TUNED ever
   moves, 2,048 is where the decision would apply.
2. **This is a positive result, so P8's 10x re-test rule does not bind it.** That rule (2,560 here) is for
   re-testing nulls. The D3/D2 nulls keep their own 2,560 campaign.
3. **A report-only 2,560 point can still ride inside that campaign.** That campaign builds 2,560-unit pools
   anyway, so the weight-scale read can add one point there, with no extra pre-registration beyond a line.
   D's unit is then covered too.

**The case for 2,560 (D's position), recorded.** One campaign, one width, one pre-registration covers D3, D2 and
this read. The P8 axis is units at 10x.

**Dependency, either width.** This branch's pool and encoder are fixed at 256 units: `rp.N = 256` and `w_in`
draws 256 rows. A wider pool needs the widening branch's wide pool and encoder code (PR 17). So row (b) is built
on top of that code, or after it lands. Its pre-data text names the code sha it runs on.
