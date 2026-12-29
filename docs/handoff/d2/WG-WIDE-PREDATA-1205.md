# Row (b) pre-data text: weight scale, memory and stability at N = 2,048 (r1, 2026-12-05)

r0 at 1a2218c6 was confirmed by C+D for the 8-seed dev run with seven folds (23:37Z); r1 folds them. The 2,560
point stays in the D3/D2 re-test campaign (both accepted).

Measure only. Nothing live changes. TUNED stays, and changing it is Luan's decision after the posed-problem read.
Scope is the re-scoped row (b) signed by C+D at 23:21Z (`WG-CURVE-PREDATA-1205.md`, "Row (b), re-scoped").

## 1. Code and branch

- **Branch** `claude/wg-wide-1205`: PR 34 at `d0dbd7ee` plus an ordinary merge of **PR 17's pushed head
  `83a424b8164dbe075c5bf770480a9711fa12ecf9`** (branch `claude/project-thread-gbg03i`), merge commit `5eb786c5`.
  Draft only; the widening worktree and its running pilot were not touched.
- **One conflict, disclosed:** `tools/policy_certification.json` differed only in timing seconds and the commit
  field. PR 17's side was taken. No code conflicted.
- **What PR 17 brings that this row needs:** `recurrent_pool.w_in(recording_seed, n, n_in, k_in)` (prefix-stable)
  and `make_pool(..., n=, n_in=, k_in=)`.
- **Runner** `docs/handoff/d2/wg_wide.py` (sha in the cover message). It reuses `wg_measure` (parity, per-seed
  files), `d2_sweep` (sigma), `wg_curve` (the w grid) and `d3/e1_run` (streams, MC, rate matching).

## 2. Pool law

- **Width:** widening's 64_2048 cell: n 2,048, n_in 64, k_in 64 (riw.py K_IN). Recurrence k 8 as at 256.
- **Arms:** TUNED config with only w changed, all built by one builder: `_lsm_draw(realization_seed("lsm", rs),
  2048, 8, w)` and `w_in(rs, 2048, 64, 64)`. Weights are uniform(-w, w) on the same mask at every w.
- **Parity reds (run first on every seed; a red stops the seed):**
  - A: the builder at TUNED equals `make_pool(n 2048, n_in 64, k_in 64)` (fingerprint, config, weights, w_in).
  - B: the same at grid w 0.5.
  - C: the 256-unit builder equals the brain's `make_reservoir` (wg_measure's red, unchanged).
  - D: the stream law at 256 units equals `e1_run.stream` on its first 50 ticks.
  - E (D, P2, r1): at n = 256 on E1's own 600-tick multi stream, `wg_wide.rate_matched` picks the same level and
    rate as `e1_run.rate_matched`, bit for bit (target = the W1 pool's rate). Checked on fixture seed 0: same level
    1.0905; a planted target shift of +0.02 changes the level, so the red can fire.
  - RATE path (confirm runner): threshold 1.0 reproduces TUNED's raster exactly.
  - Code and text use the same names: `parity()` runs A, B, C (`wg_measure.parity`), D, E in that order.

## 3. Streams and read length

- E1's rank1 and multi laws (rng seed*1000+17, same draw order) through the wide encoder.
- **TICKS = 6,000 (not E1's 600).** At 2,048 units the readout has 2,049 features. E1's 600 ticks give 300
  training rows, fewer than the features, so the ridge readout would be fitting noise. 6,000 ticks give 3,000
  training rows. This is a change from the 256-unit reads, so **no number here is compared across widths**; each
  width's claim stands on its own.
- Wake stream (stability only): 2,400 percepts from a throwaway 256-unit brain in a temp NORD_HOME (e1_run's
  recorder), never the live brain or the real lake.

## 4. Part 1: curve (dev seeds, report only)

- Per seed, for every w in `wg_curve.CURVE_W` (0.25 to 2.0, 15 values): sigma_damage on kick set A with its
  bootstrap upper bound (part P's rule re-read at this width, as the 23:18Z ruling asks), and MC plus firing rate
  on both streams.
- Read with `wg_curve`'s peak rule (paired drop above 2 SE and a two-point fall; NEITHER if sigma < 0.9), and
  the band position (median sigma per w, in-band count against (0.95, 1.02)). Report only. **w* at 2,048 is
  reported, not used**: the confirmatory w values below are fixed now.
- The same 8 dev seeds also run part 2's runner once, as the pilot that sets the planning SD (section 6).

## 5. Part 2: confirmatory test (fresh board block)

**w values named before data:** W1 = 0.8125 (as tested at 256) and W2 = 1.5 (the 256-unit rank1 curve peak, and
where multi was still rising). Never "whichever scores best".

**Arms per seed and stream:** TUNED, W1, W2, RATE_1 and RATE_2 (constant-threshold TUNED pools rate-matched to
W1 and W2 by E1's bisection; UNMATCHED above E1's residual cut).

**Contrasts, one-sided, per w and stream:**
- C1 (memory): MC(Wi) - MC(TUNED).
- C2 (attribution): MC(Wi) - MC(RATE_i).

**Claim per (w, stream):** made only if C1 and C2 both cross. C1 alone gives "more memory, not shown beyond the
firing rate". UNMATCHED on more than 5% of seeds gives "C2 NOT READ" for that (w, stream).

**Sequential design:** `docs/handoff/d3/seq_design_r3.py` (edb169deba08), power 0.8, delta 0.10 (absolute MC).
- Alpha: 0.025 one-sided, Bonferroni over 2 w x 2 streams = **0.00625 per (w, stream)**, m = 2 (C1 and C2 must
  both cross).
- Labels as in part M: CLAIM; MORE MEMORY, NOT SHOWN BEYOND RATE; HARM (futility, or cap with 97.5% UB < 0);
  NO-HARM NOT SHOWN (powered) only if the observed mde at the cap is <= 0.10, else INCONCLUSIVE.

## 6. Stability read (beside memory, every confirmatory seed, arms TUNED, W1, W2)

Measured on the multi stream at 6,000 ticks, and on the wake stream:
- (C) block firing rates over 6 blocks and their spread (block_drift); share of units firing on more than 90% of
  ticks (saturated) and on fewer than 1% (silent); Hamming drift between two presentations of the first 600 ticks
  with state carried (repeat_hamming).
- (D) wake firing rate, wake saturated share, and mean per-tick drive magnitude.
- (C, r1) zero-input decay: after the multi stream and after the wake stream, 200 ticks of zero input with
  state carried; the firing rate at tick 200 and the first tick below 1% are recorded.
- (C, r1) absolute saturated and silent shares are reported for every arm, not only differences from TUNED.

**Usability rule, relative to TUNED on the same seed:** an arm is **UNUSABLE** if, on its seed-median of the
paired difference from TUNED, any of
- saturated share (multi) > TUNED's + 0.05,
- wake saturated share > TUNED's + 0.05,
- block_drift > TUNED's + 0.02,
- wake rate > 2 x TUNED's wake rate.

Relative, not absolute, because the multi stream drives about a third of units past 90% even under TUNED
(smoke seed 0: saturated 0.32, silent 0.47 at TUNED), so an absolute 0.10 cut would fail TUNED itself. C and D
accepted it as forced by the comparator, not tuned.

**FROZEN 2026-12-05 23:37Z (C+D r1):** the four relative thresholds above are set before the dev pilot and are
never revised after the dev rows. Any later change is its own round with both reviewers and a disclosure.

**Two absolute lines beside the relative rule (r1):**
- (C) Runaway: an arm is UNUSABLE if its firing rate at zero-input tick 200 is not below 1% (after multi or after
  wake) on more than 5% of seeds while TUNED's is below 1% on those seeds.
- (D) Wake: an arm is UNUSABLE if its wake saturated share is above 0.10 (seed-median). If TUNED itself is above
  0.10 on a seed, that is reported on the seed's line, never hidden.

**Reading multi (r1, both):** at 2,048 TUNED leaves about 0.32 of units saturated and 0.47 silent on multi, so
multi's MC is read on a pool where about four in five units carry little information. The result line says this
beside every multi number. Report line for the widening thread (C): the wide encoder (n_in 64, k_in 64) appears to
drive multi hard.

A CLAIM on an arm UNUSABLE by any line above is reported as "more memory, not a usable pool" and does not count as a usable-pool
result. These thresholds are my proposal; the numbers are open.

## 7. Planning SD and cap

The cap and looks are fixed in one dated line here, from the part 1 pilot on the 8 dev seeds (largest SD of the
eight contrasts), checked by `seq_design_r3.guard(delta 0.10, sigma_plan, alpha 0.00625, m 2)`, and confirmed by
C+D before any confirmatory seed. A reader `wg_wide_read.py` is committed with that line, with planted
selfchecks (pilot rows repeated -> CLAIM; planted -0.3 -> HARM), its ORDER filled from the board in its own
commit before any run.

## 8. Sizing and where it runs

Measured on fixture seed 0 in this cloud container (4 cores, 15 GB; single-threaded BLAS), smoke only, not
recorded and not a board seed:
- **Part 1 curve: 242 s per seed, peak RSS about 1.0 GB.**
- **Part 2 confirm: 219 s per seed (incl. the wake recording and rate bisection), peak RSS about 1.5 GB.**
- So 8 dev seeds (both parts) take about 16 min on 4 workers, and a 62-seed confirmatory block about 1 h on 4
  workers.
- Step cost: 0.37 ms per tick at 2,048 (0.05 ms at 256).

**Where:** this cloud container, as detached `setsid` workers (never inside a harness background job, which dies
at 30 minutes), 4 workers, one file per seed (`.part` until complete, a leftover refuses). Memory about 1.2 GB
per worker, about 6 GB for 4 workers of 15 GB.
**Not on Luan's machine, and it does not take HEAVY-RUN.lock**, so it cannot get ahead of the queued runs there.

## 9. Seeds asked of the board

- Part 1 + pilot: 8 fresh dev seeds. **Board line (2026-12-05 23:40Z): SEEDS.md L104 = 49387-49394, DEV,
  PENDING-REVIEW, owner this thread, PR 49; board 104 lines, sha256
  e99914dad1143488d0670eaa8dc6b4f1c263821e8b20ff8e010a13a746c1f2dd.** Each seed runs `wg_wide.py curve` and
  `wg_wide.py confirm` once (outputs `wg_wide_curve/`, `wg_wide_confirm/`); all rows dev, report only, and these
  seeds are never reused confirmatorily.
- Part 2: one confirmatory block sized by the cap line (likely 40 to 70 seeds at part M's SDs), asked after the
  cap line is confirmed.

## 10. What a result does and does not license

- Every claim binds to N 2,048, n_in 64, k_in 64, k 8, fixture streams at 6,000 ticks, constant threshold.
- Nothing about TUNED or the live brain follows. The report-only 2,560 point stays in the D3/D2 re-test campaign.
- "Critical" is never used for W1 or W2 in a claim; sigma is reported beside them.

## 11. Disclosed

- Fixture seed 0's smoke rows (r1 re-smoke of TUNED's stability row: zero-input rate 0 by tick 1 after multi
  and tick 2 after wake) were seen while sizing: MC rises with w on both streams up to 2.0 (multi at a flat
  rate), sigma 0.99 at w 0.8125; W1 and W2 beat TUNED and their RATE arms by about 1 MC or more; stability rows
  show TUNED itself at saturated 0.32 on multi, block_drift 0.003, repeat_hamming under 0.001 for all three
  arms, and wake rate 0.18 / 0.19 / 0.23 (TUNED / W1 / W2). W1 and W2 were fixed by C+D before it ran. The
  usability rule above was changed from absolute to relative after seeing TUNED's saturation (disclosed so C+D
  can judge it).

## 12. DEV RESULT (report only) and the CAP LINE (2026-12-06 ~00:00Z; seeds 49387-49394, board L104)

Run once on the 8 dev seeds with the runner at 5cb86f70 (4 detached workers, all 16 files complete, no crash).
Read with `wg_wide_dev.py` (committed at 478b2740 before the rows existed, checked on made-up rows); output
`wg_wide_dev.out`. After the rows, the reader was changed only so its stability step returns the verdicts and
takes the seed list (needed by the block reader); the printed numbers are unchanged, the "(dev)" suffix dropped.

**Curve at 2,048 (part 1).**
- sigma: median 0.954 at w 0.75 (6/8 in band), 1.026 at w 0.8125 (2/8 in band), 1.307 at w 2.0. The band sits at
  about w 0.75 here, a little below 256's 0.8125.
- rank1 MC rises at every step, 1.035 (w 0.25) to 3.269 (w 1.5) and 3.302 (w 2.0); rate creeps 0.245 to 0.303.
- multi MC rises at every step, 1.604 to 4.902 (w 2.0), at a flat rate (0.415 to 0.410). Multi is read on a pool
  with about 0.32 of units saturated and 0.48 silent at TUNED.
- Both streams: STILL RISING OR FLAT AT THE TOP (stronger-recurrence reading), as at 256.

**Part 2 pilot (8 seeds; every contrast positive on 8/8 seeds; 0 of 32 rate arms UNMATCHED):**

| stream | w | C1 mean (sd) | C2 mean (sd) |
|---|---|---|---|
| rank1 | 0.8125 | +1.512 (0.076) | +1.482 (0.063) |
| rank1 | 1.5 | +2.235 (0.076) | +2.078 (0.065) |
| multi | 0.8125 | +1.270 (0.118) | +1.260 (0.125) |
| multi | 1.5 | +2.572 (0.268) | +2.594 (0.262) |

**Stability (frozen lines), dev:**
- **W2 = 1.5 is UNUSABLE (runaway) on 8 of 8 seeds:** after the inputs stop it keeps firing by itself, 11-18% of
  units at zero-input tick 200 after wake on all 8 seeds, and after multi on 7 of 8. TUNED and W1 fall below 1%
  within 1-5 ticks on every seed.
- W1 = 0.8125 passes every line: saturated 0.315 vs TUNED 0.317, wake saturated 0.008 vs 0.006, block drift
  0.0024 vs 0.0027, wake rate x1.09.
- No arm crosses the wake 0.10 line (TUNED's median 0.006).

**CAP LINE (proposed, for C+D before any confirmatory seed)** (`wg_wide_dev.out`):
- `seq_design_r3.guard(delta 0.10, sigma_plan 0.268, alpha 0.00625, m 2)`; sigma_plan = the largest pilot SD of the
  eight contrasts (C1 multi at W2).
- Result: n_fixed 106, **cap 107, looks 27 / 54 / 81 / 107**, t bounds 7.257 / 3.927 / 3.027 / 2.580; null reject
  0.00645 (t5 0.00645), power 0.902 (t5 0.898). **GUARD PASS.**
- Disclosed: with sigma_plan 0.268 the futility stop is armed at no look before the cap (mde 0.183 / 0.126 / 0.101
  at looks 1-3, above delta 0.10), so HARM can only be read at the cap.
- Reader `wg_wide_read.py`: part M's rule (`wg_mem_read.read_stream`) per (w, stream) at this line, then the frozen
  stability lines on the read prefix. A CLAIM on an UNUSABLE arm reads "MORE MEMORY, NOT A USABLE POOL". ORDER and
  PINNED are empty until the board line, filled in their own commit. Selfcheck (`--selfcheck`, under -O): dev rows
  replayed as a 112-seed block give CLAIM at W1 and "not a usable pool" at W2 on both streams; a planted C1 of
  about -0.3 on W1 gives HARM (cap, upper bound < 0).
- Runner: `wg_wide.py block <seeds>` writes `wg_wide_block/` (same function as the dev confirm; own directory). This
  mode name is the only runner change since the dev rows, so block rows carry a new wg_wide hash (pinned in the ORDER
  commit).
- Sizing: the 8 dev seeds took about 16 min for both parts on 4 workers; the block (confirm only) is about 2.8 min
  per seed per worker, so 107 seeds take about 75 min on 4 workers. Same place: this cloud container, no lock.

**Question for C+D (W2).** W2 already fails the frozen runaway line on 8/8 dev seeds, so its confirmatory outcome
can be at most "more memory, not a usable pool". Recommended: keep W2 in the block as registered (no change after
dev rows; its memory and stability are reported). The other option, dropping W2 by a dated amendment, would put
alpha back to 0.0125 per stream for W1 and shrink the cap, but it is a design change made after seeing dev rows.

## 13. Signed (C+D, 2026-12-06 00:01Z) and folds

Dev result and cap line SIGNED by both; both recomputed the dev rows and match. Cap 107, looks 27/54/81/107,
`guard(0.10, 0.268, 0.00625, m 2)`; futility armed only at the cap is accepted. **W2 KEPT as registered** (both:
dropping it would be a design change on dev rows); its expected block reading "MORE MEMORY, NOT A USABLE POOL" is
worth having.

Lines added before the block:
- **Band at 2,048 (finding, not used).** The band sits near w 0.75 (6 of 8 in band, median sigma 0.954). W1 0.8125
  reads median 1.026 (2 of 8 in band), just past the band at this width.
- **W1's tail (D).** After the input stops, W1 falls below 1% in 3-5 ticks against TUNED's 1-2. That longer tail is
  consistent with its memory gain and is to be watched on real input before any live use.
- **W2's memory (D).** Part of W2's extra MC may be self-sustained activity rather than usable memory.
- **256-unit curve (C).** A line was added to the row (a) result on PR 34: stability was not read at 256.

## 14. CONFIRMATORY RESULT (2026-12-06 ~02:15Z; board L105 49395-49501; `wg_wide_read.out`; author's label)

Block complete, 107 of 107 seeds, read once with `wg_wide_read.py` at the pinned hashes. One interruption, handled
as `wg_wide_block_interrupted/INTERRUPTED-NOTE-1206.md` records: the container restarted at 00:46Z; 49399-49402
were re-run once (their moved `.part` files were empty); the pre-reboot files 49395-49398 were checked unchanged by
sha256 at read. No second interruption; no crashed seed.

**Outcomes (decided at look 1, n 27, bound t 7.257; 0 of 27 rate arms UNMATCHED):**

| stream | w | C1 (t) | C2 (t) | outcome |
|---|---|---|---|---|
| rank1 | 0.8125 | +1.486 (115.9) | +1.442 (119.1) | **CLAIM** |
| rank1 | 1.5 | +2.258 (167.2) | +2.066 (105.6) | **MORE MEMORY, NOT A USABLE POOL** |
| multi | 0.8125 | +1.347 (51.1) | +1.345 (47.1) | **CLAIM** |
| multi | 1.5 | +2.649 (57.4) | +2.674 (63.7) | **MORE MEMORY, NOT A USABLE POOL** |

Multi is read on a pool where TUNED leaves about 0.31 of units saturated and 0.48 silent, so about four in five
units carry little information.

**Stability (frozen lines, on all 107 seeds; the look-1 prefix of 27 gives the same verdicts):**
- **W2 = 1.5 UNUSABLE (runaway) on 107 of 107 seeds.** After the inputs stop it keeps 8-20% of units firing at
  zero-input tick 200 after wake. It never drops below 1% in 202 of the 214 quiet reads; the rest fall below 1% only
  at ticks 13-26.
- W1 = 0.8125 usable on every line. It falls below 1% at ticks 3-5 (TUNED: 1-2). Saturated share 0.311 vs 0.315,
  wake saturated 0.009 vs 0.007, wake rate x1.08.
- No arm crosses the wake 0.10 line.

**Report only, all 107 seeds:** C1/C2 means are rank1 W1 +1.497/+1.454, W2 +2.245/+2.069; multi W1 +1.299/+1.308,
W2 +2.596/+2.621. No seed has a negative contrast. TUNED's MC is 1.035 (rank1) and 1.672 (multi).

**Claim (SIGNED by C+D 2026-12-06 02:16Z at 57dd97bf, with their amendments folded):** "At N 2,048 (n_in 64,
k_in 64, k 8; constant threshold), on synthetic E1 fixture streams at 6,000 ticks, read by E1's memory measure, not
on the brain's input or on posed problems: a pool at w 0.8125 holds more memory than TUNED on rank1 and on multi
(where TUNED leaves about 0.31 of units saturated and 0.48 silent), beyond a rate-matched TUNED pool, and passes
every frozen stability line, with stability judged on these fixture and wake streams only. Decided at look 1 of 4
(27 seeds); the remaining 80 seeds, report only, point the same way. A pool at w 1.5 holds still more memory but
sustains its own activity after input stops (runaway on 107 of 107 seeds), so it is not a usable pool; part of its
extra memory may be self-sustained activity."

**Which line failed W2 (D).** W2 passes all four relative lines (saturated, wake saturated and block drift within
their margins; wake rate x1.30 against the 2x line). Only the absolute runaway line makes it unusable.

**Interrupted seeds (D).** The four moved `.part` files for 49399-49402 held zero rows, so there was nothing to
compare with the re-runs.

**C+D recomputed** the result from the 107 raw seed files: every look-1 contrast and t matches, no rate arm is
UNMATCHED, no seed is negative (smallest +0.774, multi W1), and the stability verdicts match.

**OWED before any TUNED recommendation goes to Luan (C+D 02:16Z; recorded, nothing live is built):**
1. Posed-problem read at W1 vs TUNED (row (c)), with a no-harm margin fixed first, on problems the census labels
   REACHES ANSWERS. None does yet. With no such problem, w changes nothing a posed problem sees, and the row must say
   so.
2. The same stability read at 256 units, the live width; the 256 curve never read stability (C). Pre-data text:
   `WG-STAB256-PREDATA-1206.md`.
3. A read on the brain's own input; W1's 3-5 tick tail and 9% higher wake rate need watching there (D).
4. Stability over a much longer run (hours of wake), since slow drift would not show here (C).
5. Widening adopted first: a recommendation is made at the N and encoder the widening lands, and under the reader
   T131 adopts.
6. The re-opened rows are named: G1(b), G1(c), the G5 D1 pins, E1, D3's constant. The params_crc change makes
   every saved reservoir record refuse restore, which is a migration and Luan's call.
7. Then Luan's own yes. Changing TUNED is always asked.

**What does not follow:** nothing about TUNED or the live brain. W1's longer tail (3-5 ticks) needs watching on
real input before any live use. Changing TUNED is Luan's decision after the posed-problem read. The 2,560-unit point
stays in the D3/D2 re-test campaign.
