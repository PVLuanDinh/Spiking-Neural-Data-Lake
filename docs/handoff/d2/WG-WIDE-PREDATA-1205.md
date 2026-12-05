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
