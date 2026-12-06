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

## r1 folds (C+D, 2026-12-05 23:18Z) for row (a). Row (b) was ruled at the same time.

**Row (a) changes.**
- **Grid past w 1.0.** The grid now adds 1.125, 1.25, 1.5 and 2.0, the union of C's and D's lists. Each new w
  gets a report-only part P band read (kick sets A and B) on the same 8 spent dev seeds, written in the same
  per-seed file.
- **sigma source.** `sigma_medians` reads `wg_band/` for the original grid and this run's sigma rows for the new
  points (D). The reading rule uses the new top, w 2.0.
- **Peak rule (C).**
  - The peak is taken on the 8-seed mean curve.
  - PEAKS THEN FALLS needs both:
    1. MC(peak) - MC(w 2.0), paired over seeds, above 2 SE;
    2. the next two grid points past the peak each below the peak.
  - Anything else is STILL RISING OR FLAT.
- **Low peak (C).** A peak whose median sigma is below 0.9 is named "NEITHER (peak well below the band)".
  It is not forced into either reading.
- **Firing rate (D).** The rate is printed beside MC and sigma at every w. This is descriptive only: a peak that
  follows the rate is not a criticality reading.
- **Checked on planted curves:**
  - a rising curve reads STILL RISING;
  - a curve peaking at w 0.9375 and falling reads PEAKS THEN FALLS;
  - the same curve with sigma 0.8 at its peak reads NEITHER.

**Row (b), ruled.** The read is at N = 2,048, with a report-only 2,560 point inside the D3/D2 campaign. D's
losing position (2,560 only: one campaign, one pre-registration) is recorded. The read gets its own pre-data
text once PR 17's wide pool and encoder code is on this branch. That text names the code sha and re-reads part
P's band rule at that width, because w* at 2,048 need not be 0.8125.

## ROW (a) RESULT (2026-12-05 23:40Z; spent dev seeds 49073-49080; read once; `wg_curve_read.out`; report only)

**Both streams read STILL RISING OR FLAT AT THE TOP (stronger-recurrence reading).**

- **rank1.**
  - Mean MC rises from 0.301 at w 0.25 to 1.196 at w 1.0, then to 1.314 at 1.125 and 1.394 at 1.5.
  - It is flat between w 1.5 and w 2.0 (1.383). The peak is at w 1.5, but its drop to w 2.0 is +0.011
    against 2 SE of 0.097, so it does not count as a fall.
- **multi.** Mean MC rises at every step, from 0.387 to 1.520 at w 2.0, the top of the grid.
- **Band position.** Memory keeps growing well past the criticality band: median sigma is 1.087 to 1.176 at
  w 1.125 to 2.0. Neither stream peaks near sigma 1.
- **Firing rate.**
  - multi is flat at 0.417-0.419 at every w, so its rise does not follow the rate.
  - rank1's rate creeps up from 0.247 to 0.315.
- **Reading.** Within this grid, the memory gain at w 0.8125 is better read as stronger recurrence than as a
  criticality effect. Section 10's claim wording, which never says "critical", stands as signed.
- **Disclosed: sigma near the top.** Above about 1.05, sigma_damage rises slowly (1.15 at w 1.5, 1.18 at w 2.0,
  with the witness at 1.06), so the estimator's scale is compressed there. "Well past the band" is a direction,
  not a calibrated distance.
- **Stability not read (C, added 2026-12-06 00:01Z).** Stability was not read at 256, so "memory keeps rising to
  w 2.0" here says nothing about whether those pools are usable. At 2,048 (row (b) dev, PR 49), w 1.5 runs away:
  it keeps 11-18% of units firing 200 ticks after its input stops, on 8 of 8 seeds.
- **CORRECTION (dated 2026-12-06 02:55Z, C+D; owed read 2 on PR 49, WG-STAB256-PREDATA-1206.md):**
  "Above W1, the 256 curve's memory is read on pools the frozen runaway line makes unusable: 1.5 on 56 of 62 seeds,
  2.0 on 61 of 62 (WG-STAB256), read on part M's claim seeds, not the curve's own seeds. Part of the rising memory
  there may be self-sustained activity. 'Stronger recurrence holds more memory' is shown only up to W1 = 0.8125, where
  the pool is usable. Between 0.8125 and 1.5 nothing is read; the highest usable w in that range is not known."
  Part M's claim at W1 stands unchanged.
- **What follows.** Nothing about TUNED follows from this read. That remains Luan's decision, after the
  posed-problem read.

## Signed (C+D, 2026-12-05 23:21Z) and folds

**Recomputed.** C and D both recomputed the result from the 8 seed files, and their numbers match.

**C's check.** w 2.0 beats w 0.8125 on 8 of 8 seeds on both streams, by a mean of +0.29 on rank1 and +0.62 on
multi. This was re-checked here (+0.293, +0.622).

**D's check.** rank1's firing rate creeps from 0.25 to 0.32, so rank1 alone could not separate the two readings.
multi, at a constant rate, is the stream that does.

**D2 option (b).** This read weakens the premise of D2 option (b), which was to tune toward the criticality band.
Memory does not peak at the band, so the band is not a memory target for this pool.

**Row (b), re-scoped (both agree).** It is no longer "re-find the band w* at 2,048". It becomes a memory read on
the weight scale at N = 2,048, with a report-only 2,560 point. It has three parts:
1. The MC-against-w curve.
2. A confirmatory C1+C2 test at w values named before data: 0.8125, as tested, plus one higher value such as
   1.5. Never "whichever scores best".
3. A cost and stability read beside memory:
   - (C) firing rate over a long stream, the share of saturated units, and drift across repeated presentations;
   - (D) wake-stream rate, saturation and per-tick drive at the chosen w.
   Higher memory with runaway activity is not a usable pool.

Row (b) gets its own pre-data text once PR 17's wide-pool code is on this branch.

**Posed problems.** Unchanged: the posed read runs only on problems the census labels REACHES ANSWERS, after the
read-length row. TUNED stays, and changing it is Luan's decision.
