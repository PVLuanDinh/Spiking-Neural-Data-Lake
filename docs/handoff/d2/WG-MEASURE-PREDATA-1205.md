# Reservoir weight scale and gain, measure only: pre-data text r1 (for reviewers C+D, 2026-12-05)

r1 (21:58Z) folds C+D's seven conditions on r0 (f2d6078f): one builder with parity reds, a RATE path red, the
g-lever mapping fix, multiplicity over levers, a scale line, units, and per-seed files with attempt markers.

**Owner approval.** Luan, 2026-12-05 21:44Z, "Yes I approve it". This answers the coordinator's 20:54Z
question, which included "measure the reservoir weight scale and gain on test seeds only". That approval is
option 1 of `D2-OPTION-B-NOTE-1205.md` (D-355 option (b), measure only).

**What this does and does not touch.** Nothing on the live brain changes. TUNED, `PD_POOL_CONFIG`, make_pool's
grid and every saved reservoir record stay as they are.

**What follows from the result.** Adopting any setting needs its own pre-registered campaign and Luan's own yes.

**Scripts:** `wg_measure.py` (band and memory) and `wg_read.py` (part P's rule, with a planted-table red), beside
this file. Rows go to `wg_band/<seed>.jsonl` and `wg_memory/<seed>.jsonl`. Each seed is written as `<seed>.part`
and renamed only when it completes. A seed with a leftover `.part`, or already complete, is refused, so a crashed
seed is never counted. The reader also refuses while any `.part` exists (r1, condition 7). Red rows carry their own
kick-set key. Their shas
are in the commit message.

## 1. The levers and the pools

- **The pool.** Each arm starts from the brain's own reservoir, `make_reservoir(seed)` (TUNED: k 8, w 0.25,
  lambda 0.9, g 4, T_in 1, constant threshold 1.0). Only one thing is changed per arm.
- **Weight scale w.** The pool's own recurrent weights are scaled by w / 0.25. `_lsm_draw` draws its weights
  as uniform(-w, w) from one stream, so a draw at a new w has the same mask, and Red B checks it against
  `make_pool` at w 0.5.
- **Gain g.** g is the multiplier on the external drive. Mask, weights and encoder are unchanged.
- **One builder for every arm, TUNED included (r1, C+D condition 1).** Each pool is
  `KernelLsmPool(pre, weights, cfg, "carried", w_in(rs), window=0)`, drawn by the brain reservoir's own law
  (`_lsm_draw` on its realization seed at the arm's w; same mask at any w) with the brain's encoder. It is built
  directly because `make_pool` refuses values outside G1(b)'s grid (w 0.25/0.5/1.0, g 1/2/4/8).
- **Parity reds, on every seed before part P and part M (`parity()`):**
  - **Red A:** the builder at (w 0.25, g 4) equals `make_reservoir(seed)` on params_fingerprint, config, host,
    w_in, state fingerprint and a 50-tick rank1 raster, bit for bit.
  - **Red B:** at the grid values w 0.5 and g 8 the builder equals `make_pool` the same way.
  - A smoke on fixture seeds 0 and 7 passed. A planted w of 0.5000001 fails on params_fingerprint, so the red
    is reachable.
- **Disclosed: these settings are off the grid.** That is why this is measurement only. Adopting one would
  also need the grid changed.
- **Disclosed: what TUNED was chosen on.** G1(b) picked TUNED by its D (carried minus settled) and D_task
  ordering, over a manifest of 32 drawn configurations (`specs/022-unified-brain-arc/evidence/
  g1b-pool-selection.md` section 2.5). Nothing there claims TUNED maximizes memory capacity or criticality.

## 2. Smoke disclosure (code checks on brain seed 0, a fixture seed; not data, not recorded)

The smokes saw these numbers, and they are written here so the reviewers know what the author has seen:
- **sigma_damage:** w 0.25 read 0.371, w 0.75 read 0.926, w 0.875 read 0.996, w 1.0 read 1.043.
  g 8 read 0.293 and g 16 read 0.264 (52 pairs, below the floor).
- **E1 memory capacity at w 0.875 against TUNED:**
  - rank1: 1.088 against 0.266, at matched rates 0.208 and 0.205;
  - multi: 1.145 against 0.646.
- **Neuter at w 0.875** (recurrence zeroed): 0.059 on rank1 and 0.425 on multi.

One seed says nothing about the sign across seeds. This is why the design below carries a rate control and an
attribution rule, and why the effect size is fixed before the confirmatory seeds and not from these numbers.

## 3. Part P: the band finder (task-free)

**Grids** (a dated r0 choice, informed by the smoke):
- w at g 4: {0.25, 0.375, 0.5, 0.5625, 0.625, 0.6875, 0.75, 0.8125, 0.875, 0.9375, 1.0};
- g at w 0.25: {4, 6, 8, 12, 16}.

**Instrument.** The D2 re-probe's instrument is used unchanged:
- `d2_sweep.damage_trace`, the bootstrap upper bound, the pairs floor 60, kick sets A and B;
- the band (0.95, 1.02) from `CriticalityRegulator`;
- both reds on the seed (self-loop, k32/w1/g8 witness), which must fire on every seed or part P is VOID;
- an opening check that the TUNED arm's sigma on kick set A equals the D2 sweep's incumbent read bit for bit.

**Rule (`wg_read.py`), per lever.**
- A setting is confirmed on a seed if sigma is in the band on A and on B, with >= 60 pairs on each.
- The lever's value is the setting confirmed on the most seeds; a tie goes to the smaller value.
  - If it is confirmed on >= 6 of 8 seeds, the label is **IN BAND**.
  - Otherwise, if every setting's median A sigma is below 0.95, the label is **NOT REACHED**, and that lever
    goes no further.
  - Otherwise, the setting whose median A sigma is nearest 0.985 is taken, with the label **NEAR-BAND**. It
    goes to part M, and its label carries into every claim.

**Seeds and cost.** 8 fresh brain seeds from the board (part P's line). The cost is about 30 s per seed.

## 4. Part M: the memory read (pool level)

**Streams.** E1's wiring-visible streams rank1 and multi (`e1_run.stream`, 600 ticks, read at gain 1.0, MC
from `e1_run.capacity`). The wake MC is not used: it reads input pass-through, not memory (join pilot 5a).

**Arms per seed and stream:**
- **TUNED:** `make_reservoir(seed)`.
- **CRIT:** w* (or g*) from part P.
- **RATE:** TUNED weights with a constant threshold matched to CRIT's firing rate, using E1's own rule
  (`e1_run.rate_matched`; UNMATCHED is flagged). **RATE path red (r1, condition 2):** on every seed and stream,
  E1's path at threshold 1.0 (`e1_run.run` / `e1_run.cell`) equals the builder's TUNED arm on raster, MC and
  rate exactly. Otherwise the seed stops.
- **NEUTER:** CRIT with recurrence zeroed. Report only.
- If both levers pass part P, each lever is its own CRIT arm, and alpha is split as below.

**Contrasts, one-sided, per stream.**
- **C1 (memory):** d = MC(CRIT) - MC(TUNED).
- **C2 (attribution):** d_rm = MC(CRIT) - MC(RATE).

**Claim.** "The in-band pool holds more memory than TUNED" is made on a stream only if both C1 and C2 cross. If
C1 crosses and C2 does not, the label is "more memory, not shown to be beyond the firing rate".

**Harm.** The cap labels from D3 apply. HARM means a futility stop, or the cap reached with a 97.5% upper bound
below 0. Anything else that does not cross is NO-HARM NOT SHOWN (powered) or INCONCLUSIVE, by the P8
amendment's mde rule.

**Sequential design.** `docs/handoff/d3/seq_design_r3.py` (edb169deba08), power 0.8.
- **Alpha:** 0.025 split by Bonferroni over levers x streams: 0.0125 per stream with one lever, 0.00625 with
  both (r1, condition 4).
- **Delta:** 0.10, E1's margin, in MC units. It is an absolute difference, not relative (r1, condition 6).
  TUNED's rank1 MC was about 0.27 on the smoke seed, so 0.10 is a large relative change there.

**Planning SD.** The planning SD comes from a pilot of part M on part P's 8 seeds. Those rows are dev, report
only, and those seeds are not reused confirmatorily. The cap and looks are then fixed in one dated line here,
checked by `seq_design_r3.guard`, and confirmed by C+D before any confirmatory seed. A reader `wg_mem_read.py`
is committed with that line.

**Seeds.** A confirmatory block from the board, sized by the cap. The cost is under 2 s per seed and stream,
plus the rate bisection.

## 5. What a result does and does not license

- **Scale (r1, condition 5):** every claim binds to N = 256, k = 8. A wider pool (2,048, or larger) needs its
  own band read: w* need not transfer.
- **A positive C1+C2** says only that a pool at w* (or g*) holds more E1 memory than TUNED on these streams. It
  does not say the posed problems improve. The posed-problem read is only on problems the PR 31 census labels
  REACHES ANSWERS, in a later pre-registration.
- **It does not say TUNED should change.** That re-opens G1(b), G1(c), the G5 D1 pins, E1, and D3's
  "constant stays". It also changes `params_crc`, so saved reservoir records refuse restore. Any change goes
  to Luan.
- **A null or harm** is recorded in P8 amendment form, with nothing deleted. The incumbent stays.

## 6. Not done here

- No src change.
- No live brain, no lake, no posed problem.
- No change to TUNED or the grid.
- Nothing about D2's mask selector (it is null at 256 units).

## 7. PART P RESULT (2026-12-05 22:05Z; seeds 49073-49080, board line 101; read once by wg_read.py 3b58b14dde4f)

- **Parity reds A and B and the builder/sweep check** passed on all 8 seeds. Both reds fired on every seed:
  witness 1.060-1.074, self-loop 0.084-0.176.
- **w lever (`wg_band_read.out`): w* = 0.8125, NEAR-BAND.**
  - No setting was confirmed in the band on 6 or more seeds. The best was w 0.75 at 4/8, then w 0.8125 at 3/8.
  - Median sigma on kick set A rises smoothly: 0.426 at w 0.25, 0.753 at 0.5, 0.950 at 0.75, 0.974 at
    0.8125, 1.033 at 0.875, 1.046 at 1.0.
  - The band (width 0.07) is narrower than the seed-to-seed spread, so per-seed confirmation is split across
    w 0.75-0.9375.
  - By the rule, the setting nearest 0.985 by median is 0.8125. Part M runs CRIT at w 0.8125, and every claim
    carries "NEAR-BAND".
- **g lever: NOT REACHED.** Raising the gain lowers sigma: median 0.426 at g 4, 0.24-0.31 at g 6-16. Input
  drive dominates the recurrence. No CRIT-G arm runs, so part M has one lever and alpha is 0.0125 per stream.
- **Pairs:** 11 pools, all at g 12 or g 16, had 47-59 pairs, below the floor. They count as not confirmed, and
  none sits near the band.

## 8. DEV PILOT (report only) and the CAP LINE (2026-12-05 22:15Z; for C+D before any confirmatory seed)

**Pilot** (`wg_pilot.out`): part M at w* 0.8125, g 4, on part P's seeds 49073-49080. These rows are dev and are
never reused confirmatorily.
- Both parity reds and the RATE path red passed on every seed and stream.
- rank1:
  - MC: TUNED 0.301, CRIT 1.090, RATE 0.261, NEUTER 0.084.
  - C1 mean +0.789 (sd 0.125). C2 mean +0.829 (sd 0.093).
- multi:
  - MC: TUNED 0.387, CRIT 0.898, RATE 0.396, NEUTER 0.290.
  - C1 mean +0.511 (sd 0.188). C2 mean +0.501 (sd 0.215).
- Rates: CRIT 0.265 against TUNED 0.247 on rank1, and 0.419 against 0.418 on multi. No RATE match was flagged
  UNMATCHED.
- These are dev numbers and decide nothing.

**CAP LINE (dated, fixed before the confirmatory block)** (`wg_guard.out`):
- `seq_design_r3.guard(delta 0.10, sigma_plan 0.215, alpha 0.0125, m 2)`. sigma_plan is the largest pilot SD of
  the four contrasts (C2 multi). m = 2 because C1 and C2 must both cross on a stream.
- Result: n_fixed 60, **cap 62, looks 16 / 31 / 47 / 62**, t boundaries 7.544 / 3.739 / 2.777 / 2.350.
- Guard checks: null reject 0.0131 (t5: 0.0124), power 0.908 (t5: 0.908). **GUARD PASS.**
- Reader: `wg_mem_read.py`, committed with this line. Its ORDER is filled from the board in its own commit
  before any run. It reads `wg_conf/` in board order. The outcomes are CLAIM; MORE MEMORY, NOT SHOWN BEYOND
  RATE; HARM (futility, or cap with upper bound < 0); and NO-HARM NOT SHOWN (powered). It was checked on
  synthetic rows: pilot rows repeated gave CLAIM at look 1, and a planted -0.3 gave HARM (futility).
- Runner: `wg_measure.py confirm 0.8125 4 <seeds>` writes `wg_conf/<seed>.jsonl`.
- **Seed ask:** a 62-seed confirmatory block from the board, in consumption order. The cost is under 1 minute
  for all 62 seeds on 4 workers.

## 9. C+D rulings on b5c361cf (2026-12-05 22:11Z) and the reader folds

**Part P reading.** Both C and D confirmed it. D recomputed the confirmed-in-band counts as 0, 4, 3 and 1 of 8 at
w 0.25, 0.75, 0.8125 and 0.875. **Result line (C):** the criticality band (width 0.07) is narrower than the
seed-to-seed spread of sigma_damage at a given w, so no single w is confirmed in band on 6 or more of 8 seeds.

**Claim wording (C+D), fixed now.** "A pool at w 0.8125 (3.25 times TUNED's weight scale; near the criticality
band: median sigma_damage 0.97, confirmed in band on 3 of 8 dev seeds, not confirmed in band) holds more E1
memory than TUNED on <stream>, beyond what its firing rate explains; N 256, k 8, fixture streams."
- Never "at criticality", "critical pool" or "because critical". Stronger recurrence is an equally open
  explanation, and NEUTER is reported beside the claim.
- Nothing about posed problems follows from it.
- Changing TUNED stays Luan's decision.

**Cap line.** Both confirmed it.

**Reader folds** in `wg_mem_read.py`:
- **(a, C)** At a cap with no crossing, the label is "NO-HARM NOT SHOWN (powered)" only if the mde computed from
  C1's observed SD at the cap is <= 0.10. Otherwise the label is INCONCLUSIVE. The observed mde is printed.
- **(b, C)** A seed whose RATE arm is UNMATCHED still counts in C1. The count is reported at every look. If more
  than 5% of the seeds read for C2 are UNMATCHED, C2 reads NOT READ and no claim is made. The outcome is then
  "MORE MEMORY, C2 NOT READ".
- **(c, D)** Rows must carry the pinned hashes: recurrent_pool 7ab6619ba555, d2_sweep 245dab3010e8, e1_run
  5ef8c05c1b73, wg_measure 71c6e8000749. Rows from a changed runner are refused.

**Checked on synthetic rows:**
- pilot rows repeated gave CLAIM;
- 2 of 16 UNMATCHED gave C2 NOT READ;
- a wide null (sd 0.5) gave INCONCLUSIVE, with observed mde 0.243;
- a tight null (sd 0.15) gave NO-HARM NOT SHOWN (powered), with observed mde 0.073.

## 10. PART M RESULT (2026-12-05 23:20Z; seeds 49081-49142, board line 102; read once by wg_mem_read.py efb911868c34)

**Both streams read CLAIM at look 1 (n 16, boundary 7.544).**

| stream | C1 (CRIT - TUNED) | C2 (CRIT - RATE) | RATE UNMATCHED |
|---|---|---|---|
| rank1 | mean +0.876, t 23.24 | mean +0.876, t 23.68 | 0/16 |
| multi | mean +0.422, t 8.44 | mean +0.419, t 9.28 | 0/16 |

- **Claim, in the wording C+D fixed.** "A pool at w 0.8125 (3.25 times TUNED's weight scale; near the
  criticality band: median sigma_damage 0.97, confirmed in band on 3 of 8 dev seeds, not confirmed in band)
  holds more E1 memory than TUNED on rank1 and on multi, beyond what its firing rate explains; N 256, k 8,
  fixture streams."
  - It does not say "at criticality" or "because critical". Stronger recurrence is an equally open explanation.
  - Nothing follows about posed problems, and changing TUNED stays Luan's decision.
- **Report only.**
  - All 62 seeds were computed. The decision read only the first 16, and the other 46 are reported here without
    re-testing (`wg_conf_summary.out`).
  - Mean MC across all 62 seeds (TUNED / CRIT / RATE / NEUTER):
    - rank1: 0.292 / 1.130 / 0.304 / 0.065;
    - multi: 0.400 / 0.893 / 0.396 / 0.322.
  - Firing rates CRIT/TUNED: 0.247/0.232 on rank1 and 0.405/0.406 on multi. No RATE match was flagged UNMATCHED.
  - NEUTER, with recurrence zeroed, sits below TUNED on both streams, so the gain comes through the recurrence.
- **Interruption.** The 4 interrupted seeds were re-run once, as ruled
  (`wg_conf_interrupted/INTERRUPTED-NOTE-1205.md`).
  - Their moved .part files were empty, so condition 4's byte comparison has no rows to compare.
  - No seed was interrupted twice, and the parity and RATE path reds passed on every seed.

### 10a. Result folds (C+D signature, 2026-12-05 23:15Z)

- **Which lever.** The claim concerns the weight-scale lever only. The gain lever read NOT REACHED in part P,
  because raising g lowers sigma_damage, so it has no CRIT arm and no claim.
- **Decision estimate** (look 1, n 16; the test's own numbers):
  - rank1: C1 +0.876, C2 +0.876;
  - multi: C1 +0.422, C2 +0.419.
  An early stop can bias these. rank1's look-1 figure sits above its all-62 figure, and multi's sits below.
- **Effect size across all 62 seeds** (report only: computed past the stop, no test). This is the better
  description of the effect size:
  - rank1: C1 +0.839, C2 +0.826;
  - multi: C1 +0.494, C2 +0.497.
- **The 46 later seeds, as a count:** of the 62 seeds, none had CRIT below TUNED and none had CRIT below RATE,
  on either stream.
- **Per-arm MC means.** The values in section 10 (rank1 1.130 / 0.292 / 0.304 / 0.065, multi 0.893 / 0.400 /
  0.396 / 0.322, for CRIT / TUNED / RATE / NEUTER) are means over all 62 seeds.
- **Parity.** Rows carry no parity field. A row exists only if the parity reds A and B and the RATE path red
  passed for that seed and stream, because the runner raises before it writes a row.

### 10b. After the curve read (C+D signed 6cd9484d, 2026-12-05 23:21Z)

Section 10's claim stands as signed. One sentence is added under it:

"Report-only curve read (8 spent dev seeds, w 0.25-2.0): memory keeps rising or stays flat past the band up to
w 2.0 (median sigma about 1.18) at a constant firing rate on multi, with no peak near sigma 1; the gain is better
read as stronger recurrence than as criticality. w 0.8125 is not the memory maximum."

Details are in `WG-CURVE-PREDATA-1205.md` and `wg_curve_read.out`.

**Section 10 note: correction to the 256 curve reading (dated 2026-12-06 02:55Z, C+D; owed read 2 on PR 49,
WG-STAB256-PREDATA-1206.md).** "Above W1, the 256 curve's memory is read on pools the frozen runaway line makes unusable: 1.5 on 56 of 62 seeds,
2.0 on 61 of 62 (WG-STAB256), read on part M's claim seeds, not the curve's own seeds. Part of the rising memory
there may be self-sustained activity. 'Stronger recurrence holds more memory' is shown only up to W1 = 0.8125, where
the pool is usable. Between 0.8125 and 1.5 nothing is read; the highest usable w in that range is not known." Part M's claim at W1 stands unchanged: at 256, W1 itself passes every
frozen stability line on these 62 seeds (W1 USABLE AT 256 ON THESE STREAMS, signed 02:55Z).
