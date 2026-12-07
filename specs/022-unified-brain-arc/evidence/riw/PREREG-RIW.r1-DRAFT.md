# PREREG-RIW r1 (FROZEN, see FREEZE-RIW.md): reservoir input widening and pool growth (the R4 fix row)

Status: DRAFT a6, not frozen (a6: leak-amp selection rule + floor control, cost rule applied, sample-size branches; a5 folded REVIEW-A/B-RIW-r1-a4.md). History: DRAFT a1, a0 (79714942a0ce, kept beside this file) drew FIX FIRST from both reviewers
(REVIEW-A-RIW-r1.md: 5 blocking; REVIEW-B-RIW-r1.md: 5 blocking); every blocking item is folded below and tagged
[A1..A5], [B1..B5]. Owes: both reviewers confirm the changed lines, then a FREEZE BY SHA BEFORE THE PILOT [A4]. No
registered seed and no pilot seed runs before the freeze. Supersedes ROW-PROPOSAL.r1.md (written 2026-12-01 at
cefb75a6 against the now-retired 700 -> 64 projection). Thread "Finish SNDL Engine", 2026-12-03.

Owner record. 2026-12-01 Luan: "Go with that" (open the input-widening row as the scale step). Standing goal (Luan,
2026-12-01): the brain grows to millions, possibly billions, of neurons. 2026-12-03: the shape question (hold N at 256,
or grow N with the input) went to Luan as a card, option 1 (this 2 x 2) recommended; this text is rewritten if Luan
picks otherwise. The D14 fix row CI-IN r5 R4 names was CLOSED by the owner on 2026-11-22 (D-616, incumbent ZEROTAIL
kept); this row carries R4's consequence and re-opens nothing of D-616 (no seed, arm, bar or harness of D14-DIAG or
the fix row is reused).

## 0. Why (measured)
- CI-IN r5 confirmatory (RESULT-CI-IN-PROJ-1202.md, n 15, SHD test split): R4 RED. RS(PROJ) - RS(PROJ-ONLY) +0.008,
  upper bound +0.017 < DELTA_POOL 0.02 at N_IN 64, N 256: the pool adds less than 0.02 over its own input, and the
  CI1 engine claim on this route is blocked until it does. R2' RED: RAW - PROJ-ONLY +0.082 (64 wide loses class info).
- Structure (a7b52b6e): `recurrent_pool.py` fixes N 256 and N_IN 64; `make_pool` takes neither; `engine/brain.py`
  refuses a percept or encoder not N_IN wide. A pool narrower than its input can mostly compress, so width alone is not
  expected to fix R4; N grows with it here.

## 1. Question
On the RS instrument, does a wider input, a larger pool, or both, make the pool add at least DELTA_POOL over its own
input; and is any gain due to the pool's recurrence rather than to a larger random nonlinear expansion?

## 2. Arms
Cells (N_IN, N): (64, 256) reference; (64, 2048); (700, 256); (700, 2048).
- Input law, the SAME in every cell [A1, B3]: u = clip(c * relu(M xn), 0, 1), xn the learner-speaker-normalised frame.
  N_IN 64: M = P, r5's `proj_matrix` Gaussian 700 -> 64 (one draw per seed, the same P in every arm of the seed).
  N_IN 700: M = identity. c is solved per seed and per width by r5's bisection so that the mean of ||u||^2 / N_IN over
  LEARNER-speaker frames equals (1.73^2) / 64, i.e. every input element has the same mean square in every cell (the
  64-wide target is r5's 1.73 mean norm, unchanged). Every constant is solved on learner speakers only [A-leak].
- Fixed fan-in k_in = 64: each pool unit reads 64 inputs (N_IN 64: all; N_IN 700: 64 columns drawn per row from
  `w_in`'s FANIN stream), entries N(0, 1) / 8. With the matched input law, per-unit drive has the same mean square
  in every cell; this is now true by construction, not asserted [B3].
- Recurrence: TUNED pool (k 8, w 0.25, g 4, T_in 1) at both N, recurrent in-degree 8. Disclosed [B-adv]: `_lsm_draw`
  is not prefix-stable in n, so the 2048 pool is a fresh draw, not a grown 256 pool.
Per seed, per cell: POOL (RS on phi, carriers reset per recording, r5 rule); POOL-FF (control: the same pool built
through the existing `make_pool(..., "front_end", window=0, n, n_in, k_in)` lesion form, recurrence removed, membrane
leak kept; it isolates RECURRENCE, not "dynamics" [A-adv, B-adv]). Per seed, per width: INPUT-ONLY (RS on u).
Descriptive only, per N 2048 cell: LIN-EXP, RS on relu(R u), R a fixed Gaussian N x N_IN (a probe-capacity check: a
null at N 2048 could be the probe's 2,800-unit random layer squeezing 8,192 features) [A-adv].
Per seed, per cell with N >= N_IN [a4, a5]: WIDTH-COPY, RS on s x (u tiled to width N; each input repeated, cut at
N; non-negative like a pool state; no new information, same feature width as POOL). s is one scalar per seed and
cell, solved on 100 seeded LEARNER recordings so the mean row norm of WIDTH-COPY equals POOL's mean phi row norm [B-a4]. It is
the primary reference (s4). Disclosed [A-a4 adv]: at (700, 2048) the tile is uneven (648 inputs three times, 52
twice).
Runs per seed: 4 POOL + 4 POOL-FF + 2 INPUT-ONLY + 2 LIN-EXP + 3 WIDTH-COPY = 15.
a4 FINDING (dev seed 9599 only, cell (64, 256), stub gains, no registered datum): a lossless widened copy of u scored
below u itself on this probe in every form tried: tiled -0.067, orthonormal rotation -0.057, rotation x sqrt(N/N_IN)
-0.112 (pilot/out_idcal, out_s1_a3_stubs). The CAUSE IS NOT ESTABLISHED; two readings, both from the reviewers:
(A) probe-draw variance: the probe's first random layer is redrawn whenever the input width changes, and r5's noise
floor (AA, same width) never measured that; (B) a form/norm-dependent penalty. Either way POOL minus INPUT-ONLY
compares two widths (two probe draws, two norms), so it is not the primary here; WIDTH-COPY shares POOL's width
(the same probe draw) and, after s, its norm. Before the freeze, on seed 9599 only: the RS of INPUT-ONLY under 4
probe sub-seeds (the spread reading A predicts), and the tile-vs-rotation spread after norm matching (reading B
predicts it shrinks); both recorded in the freeze and disclosed only: they change no bar, arm or REF in r1 [A-a5 adv].
CI-IN r5's R4 is not re-read.

## 3. Instrument
RS = r5's whole-recording probe (K 4 segment means, E 30, argmax, ties to the lowest class), fit on LEARNER speakers
{0,1,2,3,7,8}, scored on VALIDATION speakers {6,9}, train split only; split-1 rows refused (`agn.py splits`).
Normaliser `norm_agn.npz` (sha bd03c186...) read-only. Feature width differs per arm (4 N or 4 N_IN); the probe recipe
is identical in every arm; this asymmetry is disclosed and is what LIN-EXP reads.
Disclosure [A-adv]: AGN r1 is scoring the same validation speakers now; its results are visible to this row's author.
A RIW pass is a choice-level result for the pool's input path, not engine credit.

## 4. Decisions (fixed now; nothing changes after any data, pilot included)
- DELTA_POOL = 0.02 (CI-IN's number). DELTA_ATTR = 0.02.
- Family [A-adv]: the three NEW cells (64, 2048), (700, 256), (700, 2048). (64, 256) re-measures R4 and is reported,
  not decided. Bonferroni over 3.
- PRIMARY per cell c [a4]: P_c = LB(RS(POOL_c) - RS(REF_c)) > DELTA_POOL, where REF_c = WIDTH-COPY_c when
  N >= N_IN (same feature width, so the probe's width penalty cancels) and REF_c = INPUT-ONLY_c at (700, 256), where
  no lossless width-matched copy exists (the wider input is the conservative reference there).
- SECONDARY, reported with its bound, decides nothing: RS(POOL_c) - RS(INPUT-ONLY_c) (R4's literal contrast).
- ATTRIBUTION per cell c, own power [A3]: A_c = LB(RS(POOL_c) - RS(POOL-FF_c)) > 0; INCONCLUSIVE (P8 amendment 4)
  if its mde at the stopping n exceeds DELTA_ATTR.
- Stated before data [A-adv]: (700, 256) is tilted against the pool (1,024 pool features vs 2,800 input features);
  a pass there is strong evidence, a fail there says nothing about the reservoir. It is EXPECTED to read
  INCONCLUSIVE (unpaired REF, s6), and that outcome is never read as a reservoir null [a7].
- SENSITIVITY [a7]: each cell's calibrated leak amp (s5) and its floor are reported beside that cell's result and in
  any NULL-RECORD; a null in a cell whose leak needed a large amp is weak evidence and is labelled so.
- OUTCOMES [A2]:
  | P_c | A_c | built | claimed | record |
  |---|---|---|---|---|
  | pass | pass | brain-side widening at the chosen cell (below) | R4 fixed at that cell; engine route unblocked | result |
  | pass | INCONCLUSIVE | nothing in the brain | a scale-named gain, cause unknown | result + "attribution owed" |
  | pass | fail | nothing in the brain | gain credited to random expansion, not the reservoir; engine stays blocked | result |
  | fail | any | nothing | nothing | NULL-RECORD (below) |
  Chosen cell when several fully pass: the smallest N, then the smallest N_IN (cost). A cell whose POOL-FF is VOID
  has A_c INCONCLUSIVE.
- NULL (no cell passes P): NULL-RECORD with N <= 2048, N_IN <= 700, k_in 64, 100 frames per recording, the seeds
  reached, mde. 10x re-test axis: N. The reservoir is an owner-drawn P4d part, never deleted on this null; the widened
  code stays on this row's branch and is not merged [B-adv].
- A VOID POOL makes that cell's P_c VOID (WIDTH-COPY's scale comes from POOL's phi) [A-a5 adv].
- Operating range: a cell is VOID if its mean spike rate over scoring recordings is 0 or > 0.9 of the maximum (rates
  recorded per run). Scale pair [A1]: at the two 700 cells, POOL at c x 0.1 and c x 10 on pilot seeds only, reported.

## 5. Planted reds, numeric [A5]
Run on the pilot seeds before any registered seed; each must fire as stated, or the row stops.
- IDENTITY (per cell with N >= N_IN) [a5, A-a4 blocking]: a SECOND lossless copy of u at width N, u through a
  fixed random orthonormal N x N_IN map, rescaled to the same mean row norm as WIDTH-COPY (so it is not handicapped
  at the probe's first layer), scored paired against WIDTH-COPY. Fire: the pilot MEAN of RS(IDENTITY) -
  RS(WIDTH-COPY) < DELTA_POOL / 2 (another re-embedding that adds nothing must not pass the bar). No IDENTITY red at
  (700, 256): any copy narrower than its input is lossy, so a red there would fire by construction [A-a4 adv].
- GRADED LEAK (per cell): WIDTH-COPY plus a one-hot of the label at amplitude a (INPUT-ONLY's width at (700, 256)),
  scored against its own base [a4, B-h1 advisory]; a set per cell on the development seed 9599 and recorded in the
  freeze. Fire: the pilot mean gain >= DELTA_POOL.
  a6 SELECTION RULE (written before the extension sweep; the a5 sweep 0.01-0.05 sat below where the leak registers
  at the wider cells, DEVCHECKS-9599.md): per cell, the doubling grid {0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8} on seed
  9599 (amps already run are kept, not rerun); only grid amps are candidates (the already-run 0.03 is reported only)
  [a7]; a = the smallest amp whose gain AND the next larger amp's gain are both >= DELTA_POOL + 0.02, both from one
  harness sha (all stub runs to date are 32b3d3df448a) [a7]. FLOOR control: amp 1e-6 in EVERY cell [a7]; a cell's
  pick must also exceed its own floor by DELTA_POOL, else that cell counts as "no amp qualifies". If no grid amp qualifies at a cell, the leak red cannot be calibrated there: the row stops
  before the pilot and reports; no amp is picked by judgment.
- FAN-IN: every row of W_in at N_IN 700 has exactly 64 nonzeros, equal to the dense draw's own entries (unit test).
- DEFAULT IDENTITY [B1]: crc32 literals taken on the PARENT sha a7b52b6e (W_in, pre, w, a 20-percept phi trajectory)
  pinned in tests/test_pool_width.py; the harness asserts its default pool equals `engine.brain.make_reservoir`'s.

## 6. Sample size, mechanical [A4]
Freeze first. Pilot seeds 9600-9604, all 15 runs each, report SDs per cell and planted-red outcomes only (means are not read
for any decision). n0 = the smallest n in {6, 8, ..., 30} at which a simulation (20,000 draws, seed 9605, normal
differences at each cell's pilot SD, per-contrast SD = the max over the two PAIRED cells (64, 2048) and (700, 2048)
[a6]; (700, 256) shares no probe draw with its REF, so it does not set n0: it is decided at the same looks and its mde
at each look is reported, INCONCLUSIVE (P8 amendment 4) where that mde exceeds the claimed effect) reaches power 0.8 for both
P (effect DELTA_POOL + 0.02) and A (effect DELTA_ATTR) at alpha 0.05 / 3 / 5 per look, and keeps the planted-null
false-positive rate <= 0.05 (P1 guard). Effect DELTA_POOL + 0.02: the smallest gain that clears the bar by one
noise-floor-sized margin (r5's SD(PROJ - AA) 0.0196). Looks at n0, 1.5 n0, 2 n0, 2.5 n0, 3 n0. STOP for decision
[A4-a1, a7: the two PAIRED cells only; (700, 256) is read at the look where the campaign stops] at the first look where every paired family cell is decided on P (bound above DELTA_POOL, or upper bound below it)
and, where P passes, on A; futility counts only at a look whose mde is at or below the claimed effect; anything
undecided at 3 n0 is INCONCLUSIVE. Seeds from 9610, hard upper bound 9699. UNREACHABLE n [a6, P1 amendment items
1-2]: if no n <= 30 reaches power 0.8 for the paired cells, the confirmatory campaign does not start; the row reports
the fixed-sample n the pilot SDs require and the owner decides (a larger seed budget or a lower-variance instrument). Cross-check [A-adv]: the
(64, 256) pilot SD against r5's 15 per-seed values (disclosed, no rule).

## 7. Code (on branch claude/project-thread-gbg03i only; merged only after a full pass) [B2, B5]
- Done, commit 9df8384d on claude/project-thread-gbg03i: `w_in(seed, n, n_in, k_in)`, `make_pool(..., n, n_in, k_in)`; `_encoder_shaped`,
  `replace_encoder` and `apply_join` check the pool's own width (apply_join
  before any write). `transported_encoder` and `fresh_encoder` stay 64-only (G1(c) transport, unused here) [B-N1].
  `set_w_in` does not exist (a0's mention was wrong). brain.py untouched by this row.
- Owed before the freeze: the full gate on 9df8384d (waits for CPU), and the harness, which refuses a dirty tree
  and records sha, numpy version and crc32(W_in) in every output.
- Done for cost [B4]: the pool's `_drive` sums only each row's kept columns in ascending column order (bit-identical: the
  skipped terms are exact zeros; tested against `drive`), so input cost is O(N x k_in).
- Ceilings named [B-adv]: dense W_in (5.6 GB at 10^6 x 700); the probe's 4N x 2,800 matrix (about 9 GB at N 10^5,
  the first wall); drive temporaries; `apply_join`'s `tolist()` regrow. Sparse stores are later rows.

## 8. Raising-ambition record
Axis: pool size relative to input. Pick: N 2048 (8x) with N_IN 700. Rung above: N 10^5+; ruled out by the probe
ceiling above and the cost in 10; it is this row's 10x re-test if null. Outside judge: POOL-FF, INPUT-ONLY, LIN-EXP.

## 9. Disclosures
- The 64-input cells use a projection retired from the brain (P2, 2026-12-02): instrument arm only.
- The 700 cells bypass the adopted encoder; step 4's encoder pick is re-checked at a passing width before any claim.
- The test split was used once by CI-IN r5; this row does not read it.

## 10. Compute budget [B4]
Reviewer B's estimate (from recorded run seconds): about 5 h per N 2048 run on CPU, dominated by the probe;
about 26 CPU-h per seed. Rule, fixed now: before the pilot, one timing run per arm on seed 9599 (development, never
scored for any decision) on ONE device fixed for the whole row: the GPU if the probe runs there for every arm (P5), else CPU. If the projected pilot
exceeds 24 wall-hours or the projected cap (3 n0 seeds) exceeds 10 wall-days, N 2048 becomes N 1024 in every cell
before the freeze (LIN-EXP, the NULL-RECORD's N and the 10x re-test base move with it), and the a-text is re-frozen
with only that change. Seed 9599's outputs are limited to run seconds and the graded-leak stub's gain; no arm's RS
is written for it [A-adv-a1]. Every run records `seconds` and the device.
a6 APPLIED (seed 9599, 12-way concurrency, CPU; logs_s1/stage1_meta.log): the 15 arms sum to about 111,030 CPU-s per
seed; the pilot's planted reds add about 5,450 (64, 256) + 27,000 (64, 2048) + 10,800 (700, 256) + 27,000 (700,
2048, extrapolated from (64, 2048); unmeasured) CPU-s. Pilot = 5 x ~181,280 / 12 workers = about 21 wall-hours < 24:
N 2048 stays. Cap = 3 n0 x 111,030 / 12 = about 7.7 n0 wall-hours (n0 10: about 3.2 days; n0 30: about 9.6 days,
both <= 10). Timings are contended (12-way), so they overstate cost; mixed harness versions in out_s1 (30852e1aac03
for the first timing runs, later versions for WIDTH-COPY and stubs) are recorded in the freeze.
Heavy runs wait for the AGN look in progress and take the heavy-run lock.

## 11. Harness as built (pilot/riw.py, sha256 32b3d3df448a...; a3 fold, binding where it differs from the text above)
- c: one mean-square bisection in every cell, target mean ||u||^2 / N_IN = 1.73^2 / 64; at N_IN 64 this differs
  slightly from r5's mean-norm c (disclosed; the 64 cells are not compared with r5's numbers for any decision).
  Solved on 800 seeded learner-speaker recordings (C_RECS, recorded), not all learner frames (memory at N_IN 700).
- Scale pair: --scale multiplies c (before the clip).
- GRADED LEAK: built on WIDTH-COPY (a4; INPUT-ONLY at (700, 256)), never on POOL [B-h1], scored against that base: adds amp to
  coordinate y (the label) before the segment means, fit and score rows alike; amp is calibrated PER CELL and
  chosen on seed 9599 (--dev) from a recorded sweep before the freeze and written into the freeze record.
- IDENTITY (a5): N >= N_IN only: an orthonormal-column N x N_IN map, rescaled by id_scale to WIDTH-COPY's mean feature-row norm;
  none at N < N_IN. Fire rules aggregate per-seed JSON over the pilot seeds (mean), as section 5.
- LIN-EXP: R ~ N(0, 1/N_IN), features relu(R u).
- WIDTH-COPY (a5, B-a5): s x np.tile(u) cut at N; s = mean row norm of seg_mean(POOL phi) / that of seg_mean(tiled u)
  (the features the probe sees; the per-frame ratio is recorded beside it), both over 100 seeded
  learner recordings (the pool run inside the arm on those 100 only; s recorded); refused at N < N_IN. IDENTITY is
  rescaled to that same mean row norm. Selfcheck reports identity_gain and
  graded_leak_gain against REF (WIDTH-COPY, or INPUT-ONLY at (700, 256)) and records which REF.
- Dev-seed disclosure [B-a5 adv]: --probe-sub runs write `probe_calibration_rs` (INPUT-ONLY RS under another probe draw)
  on seed 9599 only; they read no arm contrast and feed only the a4-finding check.
- VOID: mean spike rate per tick 0 or > 0.9 (pool arms). Outputs carry full sha, numpy version, crc32 of W_in (pool
  arms) or of M (64-wide projection), device, seconds. Refuses a dirty src tree or a HEAD other than --sha.
- Measured at --limit (seed 9599, shared CPU): about 0.17 s per recording at (64, 256), about 1.96 s at (700, 2048),
  i.e. about 18 min and 3.5 h per full run. CPU only (no GPU path in pool or probe), so section 10's device is CPU.
a7 (both cloud and both local reviewers' a6 notes): the (700, 2048) red cost above is extrapolated; the freeze record
replaces it with the cost the upward sweep measures and re-applies the 24-hour rule mechanically (crossing 24 h moves
N 2048 to 1024 as written). Disclosed exception to "no RS on 9599": DEVCHECKS item 1 wrote INPUT-ONLY's RS under four
probe sub-seeds (the outside-judge calibration; it moved no bar, arm or REF). The selfcheck JSONs hold gains only
(checked 2026-12-05: no RS field in any out_s1/amp_* file).
Readout clarification (2026-12-05, reviewers C+D's question): every arm is read by r5's probe, a LaminarLocalReadout
(local learning, fixed random credit, N4 2,800 hidden) over ALL features (in_dim = 4 N for pool arms, 4 N_IN for
INPUT-ONLY), fed GRADED segment-mean features; it is not the rank-coded learner (t_post / binary inputs) of PR 33.
