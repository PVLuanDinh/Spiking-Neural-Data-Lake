# PREREG RIW-T r3.4 (FROZEN 2026-12-21) -- does the pool's recurrence carry the recent past? -- 2026-12-14

Supersedes r2 (round-2 folds: section 9) and r1 (PREREG-RIW-T.r1-DRAFT.md). Reviewers A and B both returned "not freeze-ready" on r1. The main reason:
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
- TARGETS: u_{t-k} for k = 0..8 (N_IN wide), z-scored on training rows. DECIDED targets are CONDITIONAL on the
  present: for k >= 1, the target is u_{t-k} minus its ridge prediction from u_t (lambda by the same nested CV, fit on
  training rows only), so input autocorrelation cannot score as memory. Raw-target MC is reported, never decided.
- POOL is r2's pool exactly: PD_POOL_CONFIG = carried_state_campaign.TUNED {k 8, w 0.25, lambda 0.9, g 4, T_in 1}
  (instruments/g5_readout_cells.py, read 2026-12-14; reviewer B's "T_in 8" came from other config rows and does
  not apply). phi_t is the frame's single-tick spike vector.
- Inference unit is the seed. Validation R2 uses every snapshot row from speakers {6, 9}; rows within a clip are
  correlated and are never treated as independent.
- READOUT: ridge per lag k, multi-output, intercept via z-scoring, r2's 9-point lambda grid x (n_features/1024),
  nested 5-fold CV by learner speaker. SCORE: R2_k = 1 - SSE/SST on the validation speakers {6, 9}, averaged over
  target columns with SST > 0.
- MC(arm) = sum over k = 1..8 of max(R2_k, 0) on conditional targets. Unclipped sum reported alongside (disclosed: the
  clip biases MC upward for the noisier arm at lags with no signal). k = 0 is reported as the current-input sanity check and decides nothing.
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
- RATE: mean firing rate ratio POOL / POOL-FF. If outside [0.5, 2], the rate-matched POOL-FF (input gain scaled to
  POOL's rate) becomes the reference NOW, and the pilot runs against it. No reference change after the pilot.
- PLANT DOSES: choose a_lo, a_hi = 3 a_lo per cell so that the a_lo gain on 9599 lies in [0.05, 0.15]. If no a in
  {0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3} reaches that window, the row stops (the instrument cannot
  see linear memory at the decision scale). The lower three were added after dev round 1 showed the 64 cell above
  the window at 0.01 (DEV-RIW-T-r1.md).
- ANCHOR: report dev MC(POOL-FF) and MC(POOL) on conditional targets; DELTA_MC = 0.10 absolute stays fixed and is
  restated relative to dev MC(POOL-FF) in the record.
- COST: time one seed's arms and all control fits on 9599; project the pilot and the cap campaign from it.

## 3. Reds on the pilot (seeds 52200-52209; each must fire or the row stops, no instrument swap, no re-pilot)
- PLANTED-MEMORY positive control (dose-response, same snapshot path):
  - PLANT(a) = POOL-FF's phi_t plus a * (u_{t-3} @ R_p^T). R_p is a fixed N x N_IN Gaussian map (sub-seed s_plant).
    a is set so the planted term's mean row norm equals a x POOL-FF's mean row norm, a in {a_lo, a_hi} (section 2).
    The plant goes only into columns that are non-constant on the training rows AND in every CV training fold
    (rows of R_p for other columns are zero). Reason (dev round 2, reviewers A+B round 5): a plant in a train-constant
    spike column gives it a tiny sd, so a validation spike there z-scores to ~1/sd and breaks every lag.
    The decided POOL vs POOL-FF scoring does not use this path.
  - It fires when MC(PLANT(a_hi)) - MC(POOL-FF) >= 0.10 on the pilot mean and the a_hi gain >= the a_lo gain - 0.01.
    Disclosed: the plant tests LINEAR memory only.
  - Named mutant that must FAIL it: PLANT-X(a_hi), whose planted u_{t-3} comes from a different SNAPSHOT ROW (a fixed
    derangement of training and validation rows separately, sub-seed s_derange). Its pilot-mean gain must be <= 0.02.
- FUTURE-LAG bias red: A_MC recomputed on future targets u_{t+k}, k = 1..8 (snapshot rows with t+8 in speech), each
  residualised on the past window u_{t-16} ... u_t (twice the lag range, about 1.7 leak time constants; ridge,
  training rows only; rows need t-16 at or after speech onset). At N_IN = 700 each past frame is first projected onto
  the top 64 principal components of u (fit on training rows), so the window is 17 x 64 wide; at N_IN = 64 it is
  the raw window. What the past predicts LINEARLY about the future is removed. It passes if |pilot mean| <= 0.02.
  - PLANT-FUTURE red (the residualisation removes memory): planted arms at lags 3 and 12 (PLANT(a_hi) as above, and
    PLANT12(a_hi) with u_{t-12}). Each one's future-lag gain over POOL-FF must be <= 0.02 on the pilot mean, or the
    row stops.
  - Disclosed: the conditional lag targets remove only LINEAR prediction from u_t, and both arms encode u_t
    nonlinearly, so some present-driven score can survive in A_MC. This red is its bound. Conversely, nonlinear
    memory, or memory older than 16 frames, can also push FUTURE-LAG red. A FUTURE-LAG red is therefore read as "not
    decidable with this instrument", never as proof of bias.
  - Named mutants that must turn it RED (POOL only): (i) features from frame t+1 instead of t (gross power); (ii)
    features 0.7 phi_t + 0.3 phi_{t+1} (graded power; w = 0.3 picked on dev by the rule fixed before dev round 2:
    the smallest of {0.2, 0.3, 0.5} with dev gain >= 0.04 in both cells; dev gains 0.140 / 0.047, the 700 cell's
    margin is thin and disclosed). Both pilot means must exceed 0.02, or the bias red lacks power and the row stops.
- PERMUTATION check (reported, not a red): A_MC on UNCLIPPED R2 with targets permuted across training snapshots
  (sub-seed s_perm, same permutation for both arms).
- DETERMINISM red: rerun of seed 52200, cell 64_2048 (riw_t.py rerun) must give an equal result digest; the named mutant (--snap-mutant: snapshot sub-seed from os.urandom) must give a different digest, or the red has no power.
- Reported, not reds: firing rate per arm, non-constant column count per arm, R2_k curves per arm and lag, and lambda
  edges per seed, arm and lag. A decided contrast on an edge-pinned arm reads INCONCLUSIVE.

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
  SEEDS.md (C:\Users\vinhl\.claude\projects\D--AI-project\memory\archive\sndl-board-live\SEEDS.md, read 2026-12-14,
  153 lines) finds no overlap (the last block, line 153, is 52000-52100). Claimed on the board at freeze. Sub-seed tags: s_snap,
  s_plant, s_plant12, s_derange, s_perm.

## 5. Outcomes (fixed now; one landing rule for every row)
Per cell: PASS (LB > 0.10); FAIL (UB < 0.10 at a look with mde <= 0.15); NEGATIVE (UB < 0); INCONCLUSIVE otherwise,
split into DECIDED-NULL-SCALE (mde <= 0.15 at the cap) and UNDERPOWERED (mde > 0.15 at the cap).
LANDING RULE: 44b463f9 adds Brain(reservoir_shape=[n, n_in, k_in]); it lands with the shape of the PASSING cell with
the larger r2 P (700, 2048 if both pass; otherwise whichever cell passes). A cell that is NEGATIVE is reported and
never landed; a PASS at the other cell still lands.
| result | what happens |
|---|---|
| PASS at >= 1 cell | Recurrence carries the recent past there; that shape is a full pass and lands by the rule above on the next main push. |
| No PASS, each cell FAIL or DECIDED-NULL-SCALE, all reds fired | NULL-RECORD with mde and scale (N 2048, single-tick spike snapshot, ridge, conditional lags 1-8, SHD validation speakers). The reservoir is an owner-drawn P4d part: nothing is deleted on a null (P8 amendment item 4). Goes to the owner with the recommendation: land width on r2's P, mark recurrence for a scale-retest (20,480 units, quiet night, evidence only). |
| UNDERPOWERED at >= 1 cell, no PASS | Not a null. Reported with mde; the owner decides on a larger seed budget. |
| NEGATIVE at a cell | Reported as "recurrence costs memory at this shape"; the rest per the rows above. |
| Any pre-freeze check or red fails | Row stops and reports. No instrument swap, no re-pilot. |

## 6. Raising ambition (self-apply)
- Rung picked: lagged-input memory capacity (B's rung). It keeps the input on, needs no new data, and maps directly
  onto "recurrence beyond the leak".
- Rung above, ruled out for now: clip vs time-reversed-clip discrimination. It needs a new reference arm and new data
  handling, and runs only after a NULL-RECORD here.
- Outside judges (P8 controls that are not the method): the planted-memory dose-response with its derangement mutant,
  and the FUTURE-LAG bias red with its gross and graded mutants. When section 2's RATE rule swaps the reference,
  PLANT and PLANT-X are built on the rate-matched POOL-FF.

## 7. Code, disk, cost
- riw_r2.py gains a `memcap` subcommand: snapshot selection, conditional lagged targets, per-lag ridge, the PLANT /
  PLANT-X / FUTURE-LAG / mutant / permutation variants. Harness only; no brain change. Pinned by sha256 at freeze.
- Outputs and caches go to C:\Users\vinhl\riw-t\ (D: has 7.4 MB free). Cache = snapshot rows only, bit-packed
  (about 8,156 clips x 8 x 2048 bits = 17 MB per arm-seed-cell; cap campaign 2 arms x 2 cells x 100 seeds about 7 GB).
  The launcher refuses when projected need > free space on C: minus 20 GB (52 GB free at drafting). Hashes cover
  outputs and caches.
- Cost: one pool run per arm per seed (POOL and POOL-FF; about 2 x 233 s at (700, 2048) from r2) plus ridge fits for
  9 lags x (2 arms + 2 plants + PLANT-X + future-lag x 2 + mutant + permutation), timed on 9599 before freeze.

## 8. Fold map (r1 reviewers)
| finding | resolution |
|---|---|
| A1, A2, B1 (silent D25) | No silence. Snapshots are taken in-speech, and the delay is now the lag k. ACTIVITY red pre-freeze. |
| A3 (DECAY red killed by z-scoring) | DECAY removed. Lags replace delays. |
| A4, B2 (TRACE/LAST cannot fail) | Replaced by the planted dose-response plus the derangement mutant. |
| A5 (norm-matching is a no-op under z-scoring) | Norm-matching dropped. Firing-rate check and rate-matched reference rule added. |
| A6 (permutation null has no constructible failure) | Superseded in section 9: FUTURE-LAG red with gross and graded mutants. |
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

## 9. Fold map (r2 reviewers)
| finding | resolution |
|---|---|
| A1, B3 (autocorrelation scored as memory) | Decided MC on targets conditional on u_t; FUTURE-LAG red as finally specified in sections 10-11. |
| A2, B4 (permutation null vacuous) | Permutation demoted to a reported check on unclipped R2; FUTURE-LAG is the bias red. |
| A3, B5 (plant saturates) | Doses chosen on 9599 to put the low-dose gain at 0.05-0.15; tie tolerance 0.01; linear-only disclosed. |
| A4, B7 (reference swap after pilot) | Rate ratio decided on 9599 before freeze; no change after the pilot. |
| A5 (DELTA_MC unanchored) | Dev MC reported; DELTA_MC fixed at 0.10 and restated relatively. |
| A6 (PLANT-X indexing) | Derangement by snapshot row. |
| A7, B2 (landing rule contradiction) | One landing rule for every row (section 5). |
| A8 (correlated rows) | Seed is the inference unit; validation uses all rows. |
| B1 (T_in 8) | Refuted from code: r2's pool is TUNED with T_in 1 (instruments/g5_readout_cells.py PD_POOL_CONFIG). |
| B6 (NULL-RECORD too broad) | FAIL, DECIDED-NULL-SCALE and UNDERPOWERED split; mde recorded. |
| B8 (owner recommendation) | NULL-RECORD row carries it. |
| B9 (total disk) | Bit-packed snapshot cache, projected total and refusal rule. |
| B10 (control cost) | Ridge fits counted and timed pre-freeze. |
| B11 (SEEDS.md path) | Path and line cited. |

## 10. Fold map (r3 reviewers; both flagged the same blocker)
| finding | resolution |
|---|---|
| A1, B1 (FUTURE-LAG fires on real memory) | Future targets residualised on u_{t-8}..u_t; PLANT's future-lag gain reported as the check. |
| A2 (t+1 mutant gross only) | Graded mutant 0.9 phi_t + 0.1 phi_{t+1} added. |
| A3 (nonlinear present encoding survives) | Disclosed; FUTURE-LAG named as its bound. |
| A4, B2 (DECIDED-NULL-SCALE unrouted) | NULL-RECORD row now "no PASS, each cell FAIL or DECIDED-NULL-SCALE"; "A small" deleted. |
| A5, B3, B4 (stale text) | Section 6 and section 8 A6 updated; PLANT on rate-matched reference stated. |

## 11. Fold map (r4 confirm round; A and B both "freeze-ready" subject to these)
| finding | resolution |
|---|---|
| A1 (memory older than the window) | Future residualisation window widened to u_{t-16}..u_t; the rest disclosed. |
| A2, B1 (PLANT future-lag status) | Made a red (PLANT-FUTURE) with plants at lags 3 and 12. |
| B2 (nonlinear memory can redden FUTURE-LAG) | Disclosed: a FUTURE-LAG red reads "not decidable", not "biased". |
| A3 (stale section 9 row) | Points to sections 10-11. |

## 12. Fold map (round 5, on the dev-seed record DEV-RIW-T-r1.md; A and B: not freeze-ready until the plant is fixed)
| finding | resolution |
|---|---|
| A1, B1 (graded mutant) | w = 0.3 pinned in section 3 and in the harness (it hardcoded 0.1); thin 700-cell margin disclosed. |
| A2, A3, B2 (plant breaks at tiny doses) | Plant restricted to columns non-constant on training rows and every CV fold (section 3); dose grid extended down (section 2); dev re-run on both cells before freeze (harness sha 5c7dec03c283). |
| A4, B3 (likely near-null) | DELTA_MC unchanged. Disclosed: dev A_MC 0.063 (64) and 0.015 (700) against 0.10, so a PASS is unlikely; the pilot is about 17 h of machine time. |
| B4 (PC projection unnamed) | Named in section 3. |

## 13. Section-2 outcomes on dev seed 9599 (DEV-RIW-T-r1.md round 3; pinned at freeze)
- ACTIVITY, LAMBDA, R2_0, RATE (0.999 / 1.004, no reference swap): pass.
- PLANT DOSES: 64_2048 a_lo = 0.01, a_hi = 0.03 (a_lo gain 0.0503, at the window's lower edge); 700_2048 a_lo = 0.05,
  a_hi = 0.15 (a_lo gain 0.059).
- ANCHOR: dev MC(POOL) / MC(POOL-FF) = 0.331 / 0.269 (64) and 0.133 / 0.118 (700); DELTA_MC 0.10 = 37% / 85% of dev
  MC(POOL-FF). Dev A_MC 0.063 / 0.015: a PASS is unlikely in either cell (disclosed; DELTA_MC unchanged).
- Graded mutant w = 0.3 (dev 0.140 / 0.047).
- COST: one seed = 23 min (64) + 95 min (700) at 6 BLAS threads; pilot 10 seeds about 6-8 h with 3 seeds in parallel.
- Harness pinned: riw_t.py sha256 prefix 5c7dec03c283.

## 14. Fold map (round 6 freeze confirm; A and B: freeze-ready)
| finding | resolution |
|---|---|
| A1 (rerun may overwrite the decided file) | Checked in code: rerun writes under <out>/rerun/ (mutant adds _snapmut); the pilot file is read, never written. |
| B1 (a crash would score as the mutant firing) | Launcher counts the mutant as firing only if rerun/52200_64_2048_snapmut.json exists and its digest differs; a crash or missing file stops the row. |
| A2, B3 (resume name) | Launcher checks <seed>_<cell>.json, the exact name memcap writes. |
| A3, B2 (thin margins) | A row stop from the 64 cell's edge dose (dev 0.0503) or the 700 cell's graded mutant (dev 0.047) is the instrument working as designed, not a fault; a pilot low-dose gain just under 0.05 is not a red. |
