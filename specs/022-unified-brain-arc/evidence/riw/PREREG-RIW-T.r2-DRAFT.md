# PREREG RIW-T r2 (DRAFT, not frozen) -- does the pool's recurrence carry the recent past? -- 2026-12-14

Supersedes r1 (PREREG-RIW-T.r1-DRAFT.md). Reviewers A and B both returned "not freeze-ready" on r1. The main reason:
the r1 delayed snapshot used silence, and with a spike readout both arms fall silent within a few frames (POOL-FF:
w = 0, v = 0.9 v + 0, threshold 1). That would have made every red trivially true and every A exactly 0.
Fold map: section 8.

## 0. Why this row exists
RIW r2 (RESULT-CONF-RIW-r2.md, 18 seeds) decided P PASS at (64,2048) +0.048 and (700,2048) +0.094, and
A = POOL - POOL-FF INCONCLUSIVE at every cell (bounds inside +-0.01). r2's 4-segment-mean features are only weakly
sensitive to what recurrence carries. This row asks the timing question directly. Authority: owner standing rule
12-11 "I approve of any decision as recommended", applied by the coordinator 12-14 to the recommendation "land neither
shape yet; run a short timing test". The landing rule in section 5 is a NEW rule under that authority, not a
continuation of r2's frozen rule, and it is fixed here before any RIW-T data exists.

## 1. Question and instrument
Q: from the pool's spike state at frame t, can a linear readout recover the INPUT at frames t-1 ... t-8 better with
recurrence than with the leak alone? This is a memory-capacity test with the input kept on throughout.
- SNAPSHOTS: per clip, up to 8 frames t drawn (sub-seed s_snap) from the in-speech frames with t-8 >= the clip's
  first non-zero input frame. "In-speech" means u_t != 0. Clips with fewer than 8 eligible frames contribute what they
  have, and the count is reported. Because the targets are input frames, not the class, utterance length carries no
  label (r1 finding B3 does not apply). Snapshot frames for a clip are the same in every arm.
- FEATURES: the arm's spike vector phi_t (N = 2048 wide, binary, T_in 1), z-scored per column on training rows.
  Constant columns become 0 and are counted.
- TARGETS: u_{t-k} for k = 0..8 (N_IN wide), z-scored on training rows.
- READOUT: ridge per lag k, multi-output, intercept via z-scoring, r2's 9-point lambda grid x (n_features/1024),
  nested 5-fold CV by learner speaker. SCORE: R2_k = 1 - SSE/SST on the validation speakers {6, 9}, averaged over
  target columns with SST > 0.
- MC(arm) = sum over k = 1..8 of max(R2_k, 0). k = 0 is reported as the current-input sanity check and decides nothing.
- Arms: POOL (carried), POOL-FF (front_end, w = 0, leak kept). Pools, W_in, c, splits and seeds as in r2
  (code 043413709, harness riw_r2.py plus the additions in section 7).
- DECIDED CONTRAST per cell: A_MC = LB(MC(POOL) - MC(POOL-FF)) > DELTA_MC = 0.10. That is 0.10 of summed R2, about
  1.25 lags' worth of 8% explained variance. Cells: (64, 2048) and (700, 2048).

## 2. Before freeze, on dev seed 9599 only (each result reported; none tunes a decided threshold)
- ACTIVITY red: in both arms, at least 50% of snapshot rows have a non-zero spike vector, and at least 25% of
  columns are non-constant. If this fails, the row stops; no change of instrument.
- LAMBDA: no arm or lag picks a grid edge. If one does, the grid is extended x10 at that edge and the check re-run
  (r2's rule).
- R2_0 > 0.05 in both arms (the snapshot encodes the current input at all). If not, the row stops.

## 3. Reds on the pilot (seeds 52200-52209; each must fire or the row stops, no instrument swap, no re-pilot)
- PLANTED-MEMORY positive control (dose-response, same snapshot path):
  - PLANT(a) = POOL-FF's phi_t plus a * (u_{t-3} @ R_p^T). R_p is a fixed N x N_IN Gaussian map (sub-seed s_plant).
    a is set so the planted term's mean row norm equals a x POOL-FF's mean row norm, for a in {0.1, 0.3}.
  - It fires when MC(PLANT(0.3)) - MC(POOL-FF) >= 0.10 on the pilot mean and the gain at 0.3 exceeds the gain at 0.1.
  - Named mutant that must FAIL it: PLANT-X(0.3), with u_{t-3} taken from a different clip (a fixed derangement,
    sub-seed s_derange). Its pilot-mean gain must be <= 0.02.
- PERMUTATION null: A_MC recomputed with target rows permuted across training snapshots (sub-seed s_perm, the same
  permutation for both arms). It must have |pilot mean| <= 0.02.
  - Named mutant that must turn it RED: permute targets for POOL only. That mutant's |mean| must exceed 0.02. If it
    does not, the null has no power and the row stops.
- DETERMINISM red: unchanged from r2 (byte-equal rerun on 52200; the online-probe mutant must fail it).
- Reported, not reds: firing rate per arm, non-constant column count per arm, R2_k curves per arm and lag, and lambda
  edges per seed, arm and lag. A decided contrast on an edge-pinned arm reads INCONCLUSIVE.
  - If POOL's and POOL-FF's mean firing rates differ by more than 2x on the pilot, a rate-matched POOL-FF (input gain
    scaled on dev seed 9599 to match POOL's rate) is added before the confirmatory run and becomes the reference. This
    is pre-stated, not chosen after the data.

## 4. Sample size and sequence
- If the pilot SD of MC(POOL) - MC(POOL-FF) is below 0.005 at a cell, stop: the contrast is degenerate and is not
  simulated.
- Otherwise n0 comes from the r1 s6 simulation: 20,000 draws, numpy seed 52300, power 0.8 at effect DELTA_MC + 0.05.
  alpha is 0.05 / 2 / 5 = 0.005 per cell-look, one-sided, so the bound uses t(0.995, n - 1).
- Looks at n0 x {1, 1.5, 2, 2.5, 3}, rounded up.
- PASS at a cell: LB > 0.10. FAIL: UB < 0.10, counted only at a look whose mde <= 0.15. STOP at the first look where
  both cells are decided. Anything undecided at 3 n0 is INCONCLUSIVE.
- If n0 > 10, the cap 3 n0 exceeds 30 and the owner decides before the confirmatory run.
- Seeds: dev 9599; pilot 52200-52209; confirmatory 52210-52299; 52300 is the sim numpy seed only. The census against
  SEEDS.md finds no overlap (the last block is 52000-52100). Claimed on the board at freeze. Sub-seed tags: s_snap,
  s_plant, s_derange, s_perm.

## 5. Outcomes (fixed now)
| result | what happens |
|---|---|
| PASS at both cells | Recurrence carries the recent past at N = 2048. With r2's P PASS, the widened shape (44b463f9) at (700, 2048) is a full pass and lands on the next main push. (64, 2048) is reported. |
| PASS at one cell, the other INCONCLUSIVE or FAIL | The shape lands only at the passing cell. The other cell is reported. |
| FAIL or INCONCLUSIVE at both, all reds fired | NULL-RECORD: recurrence not shown, at this scale (N 2048, single-tick spike snapshot, ridge, lags 1-8, SHD validation speakers). The reservoir is an owner-drawn P4d part, so nothing is deleted on a null (P8 amendment item 4). The width question goes to the owner with both results. A 20,480-unit re-test runs on a quiet night as evidence only. |
| Significantly negative (UB < 0) at a cell | Reported as "recurrence costs memory at this shape". Otherwise handled as NULL-RECORD. |
| Any red or pre-freeze check fails | The row stops and reports. No instrument swap. |

## 6. Raising ambition (self-apply)
- Rung picked: lagged-input memory capacity (B's rung). It keeps the input on, needs no new data, and maps directly
  onto "recurrence beyond the leak".
- Rung above, ruled out for now: clip vs time-reversed-clip discrimination. It needs a new reference arm and new data
  handling, and runs only after a NULL-RECORD here.
- Outside judges (P8 controls that are not the method): the planted-memory dose-response with its derangement mutant,
  and the permutation null with its one-arm mutant.

## 7. Code, disk, cost
- riw_r2.py gains a `memcap` subcommand: snapshot selection, lagged targets, per-lag ridge regression, and the PLANT /
  PLANT-X / permutation arms. Harness only; no brain change. Pinned by sha256 at freeze.
- Outputs go to C:\Users\vinhl\riw-t\out (D: has 7.4 MB free). The launcher refuses to start with less than 20 GB
  free on C: (52 GB free at drafting). Hashes cover the outputs and the feature caches.
- Cost: one pool run per arm per seed (the spike trace is cached once and reused for every lag and control). That is
  about r2's POOL + POOL-FF arm time per seed, roughly 2 x 233 s at (700, 2048), across 2 cells and 10 pilot seeds.

## 8. Fold map (r1 reviewers)
| finding | resolution |
|---|---|
| A1, A2, B1 (silent D25) | No silence. Snapshots are taken in-speech, and the delay is now the lag k. ACTIVITY red pre-freeze. |
| A3 (DECAY red killed by z-scoring) | DECAY removed. Lags replace delays. |
| A4, B2 (TRACE/LAST cannot fail) | Replaced by the planted dose-response plus the derangement mutant. |
| A5 (norm-matching is a no-op under z-scoring) | Norm-matching dropped. Firing-rate check and rate-matched reference rule added. |
| A6 (permutation null has no constructible failure) | One-arm permutation mutant added. |
| A7 (DECAY re-picked D on the same data) | Moot; no re-pilot allowed. |
| A8 (degenerate SD) | Degenerate-SD stop added. |
| A9 (inherited bounds) | Bounds restated in section 4. |
| A10 (single-tick features are noisy) | Disclosed in section 5's null scale. |
| B3 (utterance length) | Targets are inputs, not the class. |
| B4 (stronger test exists) | Adopted. |
| B5 (rule changed after r2's data) | Authority stated in section 0. |
| B6 (deletion on a null) | NULL-RECORD, no deletion. |
| B7 (outcome table gaps) | Rows added. |
| B8 (ridge on all-zero features) | Intercept via z-scoring; lambda edge check pre-freeze. |
| B9 (disk) | C: path and free-space refusal. |
| B10 (seed census) | Census done; sub-seed tags named. |
| B11 (cost) | Cost corrected. |
| B12 (overclaim) | Section 0 wording softened. |
