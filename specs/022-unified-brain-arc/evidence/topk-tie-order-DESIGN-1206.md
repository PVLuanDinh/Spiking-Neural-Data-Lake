# Top-k tie order in the one grower's admission: determinism defect and fix (DESIGN r0, 2026-12-06)

Owner: G3 thread (PR 23). For A+B before any build. Status: a measured finding plus a proposed fix. Nothing is
built and nothing is re-pinned.

## 1. Finding (measured in the cloud on PR 23 4f3bafaf; P8 record)

`candidate_lifecycle.select_block` ranks the candidate pool by `pool.score + pool.passes.float() * 1e12` in float32, then takes
`torch.topk(rank, k)`. The float32 spacing at 1e12 is 65,536. Every passing candidate's score in these runs is at most 5.06,
so every passing candidate gets the SAME rank, exactly 1e12. With more passing candidates than places, `torch.topk` picks
among exact ties. PyTorch leaves the order of exact ties unspecified.

| fixture | blocks with passing > k | all passing ranks equal | pick = top by score | pick = lowest pool index |
|---|---|---|---|---|
| online[1-delta_open] (600 ticks) | 6 of 1,123 | 6 | 1 | 6 |
| percept 9000-9003, 600 ticks | 9 | 9 | 2 | 9 |

Every k here was 1. Largest passing score seen: 3.58 (online), 5.06 (percept).

- **The grower does not choose among passing candidates by score, on any machine.** On this torch build the pick is
  the lowest pool index, which in practice is the first scale drawn. Score breaks the tie in only 3 of 15 cases, and
  only because the best-scoring candidate also had the lowest index.
- **Determinism (P4b risk), B's pre-data class:** if the tie order differs, the unit picked differs, with margin 0.
  That can happen across torch builds, versions, thread counts or devices, even on one machine. This is a determinism
  defect, not a boundary flip.
- This is the O5 question (g3-growth-loop.md 2.5 / line 645): the bonus tie was kept byte for byte, with its fix left
  to "its own stacked commit with its own before/after fingerprint". This note is that commit's design.
- The cloud-vs-Windows unit-count difference on online[1-delta_open] (9 vs 7) is NOT yet attributed to this. That
  waits for the Windows decision trace (tests/decision_trace.py). The defect stands on its own whatever that shows.

## 2. Fix (proposed)

- `select_block` ranks LEXICOGRAPHICALLY by (passes desc, score desc in float64, pool index asc), with no additive
  bonus. It is one stable sort, `sorted(range(n), key=lambda j: (-passes[j], -score64[j], j))[:k]`, or the same with
  torch on (passes, score) keys plus an explicit index tie-break. After that, the existing "contributes" filter and the
  L3 zero-variance rule stay as they are.
- `reverse=True` (C6's red) keeps its meaning: the pool order is reversed before ranking, so with the explicit index
  tie-break the red still moves the pick wherever ties exist.
- Draw order and RNG consumption do not change.
- **Reds:**
  - R-TIE-ORDER (r1, A+B 09:39Z; replaces r0's self-contradictory form): (a) under exact ties the pick is the
    lowest index in the given order; reversed, it is the reversed order's lowest index; both deterministic (A).
    (b) The pick equals the explicit reference `sorted(range(n), key=lambda j: (-passes[j], -score64[j], j))[:k]`
    on planted pools, with exact ties and with gaps under 65,536, also through a differently ordered internal
    path (a permuted torch call mapped back) and with torch threads 1 and n (A, B). (c) Gaps under 65,536 pick
    the highest score; fails on today's code (both).
  - R-PASS-FIRST: a failing candidate with a huge score never outranks a passing one.
  - C6 (existing): reversing the pool still changes a fingerprint.
- **Commits:** (1) the fix alone, dated, with the reds; (2) a re-pin with the cause named. Every percept and online
  fingerprint moves, because picks change wherever passing ties existed. The re-pin covers the keyed cloud pins, and
  the Windows values are re-recorded on Luan's machine (the owed TRAJ crcs come in the same run).

## 3. What it blocks and what it means

- It blocks PR 23 going to main. It does not block the fork merge or other PR 23 work.
- Measured G3/G10 results stand, disclosed as "picks among tied passing units were arbitrary (lowest pool index on
  the measuring build)". Frozen plans that have not run yet get a dated note naming the fix sha.
- The first live restart on the fixed build is Luan's call. It changes which percept units the live brain admits
  from then on. No stored unit moves, because restore never recomputes a growth decision (P4b check, BATTERY-OWED-PR23
  09:40Z).
- Scale: one sort of the pool per block (P = t_cand x scales), the same order as today's topk.

## 4. Questions for A+B

1. Is the pool index the right final key? Today's "first scale wins" is what the measured runs did. The alternative
   is a candidate-content key, such as a crc of the (W, b) bytes, which is independent of draw order but adds a hash
   per candidate.
2. Order: build the fix before or after the Windows decision trace? Proposed: after it lands, so the trace still
   reads the build that produced the 9-vs-7 finding.

## 5. r1 (A+B CONFIRMED FOR BUILD, relay 09:39Z)

Q1: the final key is the pool index (both). Q2: order = Windows decision trace lands, then the fix commit, then
the re-pin with the cause named. R-TIE-ORDER replaced by the union above; R-PASS-FIRST and C6 as written.

## 6. Windows decision trace verdict and the second cause (2026-12-06 ~10:12Z, A+B confirmed 10:13Z)

- Compare of cloud vs Windows at 4f3bafaf for online[1-delta_open]: first differing decision = index 59, block 10 of
  a fit, k = 1, NO passing candidate (the 1e12 bonus is not involved). Cloud picks 90, Windows 55. Cloud float32
  scores: 90 = 96 = 19.285717010498047 (identical rate columns, exact tie, broken by position), 55 =
  19.285707473754883; Windows: 55 = 19.28571891784668, one float32 ulp above 90. Float64 Eq. 6 on the same rates:
  90/96 = 19.28571426052923, 55 = 19.28571417006859, true gap 9.0e-8 (relative 4.7e-9), below float32 resolution
  (~1e-7). Float terms before it differ only at float32 rounding (max relative drift 4.8e-6, pool margins).
- Classification: relative margin 4.7e-9 > 1e-12, so a PATH DIFFERENCE by the 09:32Z rule; under B's restated rule
  (a flip is "rounding" when its margin is within a few steps of the dtype that computed it) a float32-resolution
  flip, i.e. a defect that blocks main. SECOND CAUSE of the same fix: float32 precision of the ranking score.
- Fix extension (in the same fix commit): the RANKING score is Eq. 6 in float64 on the same float32 rates; the
  consistency test (passes) stays float32. Cost: one extra float64 Eq. 6 per scale batch (disclosed).
- A's limit (dated line): float64 narrows the class but does not remove it. A log/exp ulp difference in the rates,
  or a summation-order difference in float64, could still swap a pair closer than about 1e-15 relative. The trace's
  per-kind smallest non-zero margin with its dtype ((b) below) keeps any such pair visible.
- Extra red: test_r_tie_order_draw_ranks_on_a_float64_score_and_float32_passes, plus a planted 9e-8 pair.

## 7. Closing evidence owed before the re-pin (A+B union, relay 10:13Z)

- (a) After the fix commit, decision_trace on BOTH machines for online[1-delta_open] and the percept fixtures
  (stream:200 / stream:600, seeds 9000-9003): `compare` shows zero differing decisions and equal unit counts. The
  pair of traces is recorded as closing evidence, not a standing red.
- (b) The trace reports, per decision kind, the smallest non-zero relative margin at the boundaries and the dtype
  it was computed in (exact ties counted separately: identical terms, broken by position, deterministic).
- (c) `compare` MEASURES that the float32 rates and residual feeding Eq. 6 are byte-equal across machines (crc32 per
  pool decision), at decision 59 and throughout.
- Then ONE Windows T0 re-capture for five_arm, only after (a) agrees; its dated line names both causes (tie order,
  float32 resolution) and the environment.

## 8. Closing pair result and re-pin (2026-12-06 ~10:40Z)

- Compare, cloud vs Windows at a786ff6b, 9 cases: ZERO differing decisions in all nine; unit counts equal (online
  [1-delta_open] 7/7; stream-200 9/7/6/6; stream-600 10/16/24/19); decision counts equal.
- (c) measured: the float32 RATES feeding Eq. 6 are byte-equal on every pool decision of every case. The RESIDUAL
  differs from an early pool on (first at pool 10-17): it comes from the readout solve, whose BLAS differs. So the
  pre-fix decision-59 flip came through the residual-weighted score, not the rates. Largest term drift outside
  margins: 1.1e-4 relative (a closest_c near 1.6e-6).
- (b) smallest non-zero relative margins, identical on both machines: stop 4.9e-5 (float32), pool consistency 8.5e-3
  (float32), block 1.2e-14 (float64; stream 9001, k-th 0.6093939858895584 vs 0.609393985889551, the same bits on both
  machines), prune 6.6e-7 (float32 rate matrix). The 1.2e-14 block pair is inside A's ~1e-15-class (about 50 float64
  steps): it agreed here and stays visible in every trace; a residual difference at that decision could swap it.
- Prune margins did not flip (largest prune margin drift: 5.66e-7 vs 5.96e-7 at stream 9001-600 decision 1260, same
  outcome). Prune RMSE stays float32 (not in this fix; reported).
- Re-pin: cloud keyed PINS at a786ff6b (14 values); Windows keyed values OWED, taken from the bare_pins of the ONE
  Windows T0 re-capture at the re-pin sha.

## 9. Windows T0 re-capture at d7448c3a (2026-12-06 ~11:10Z)

- Run: Luan's machine, win32|native:918dabe93a8c|blas:scipy-openblas 0.3.33.112.0, .venv-lake (CPython 3.14.6t, torch
  2.11.0+cu128), throwaway worktree + fresh NORD_HOME, threads 1; 21 arms all eprop-snn (no STDLIB). Run twice (path
  mistake on the first save), identical units and tiers on every arm; the second json is committed as
  evidence/g3-t0-recapture-windows-d7448c3a.json. Causes of the move from the committed T0: c2418a74 (per-refit seed)
  and the tie-order fix bf9ca458 (tie order + float32 resolution).
- Its bare_pins fill the Windows keyed PINS (all 14). Cloud vs Windows: units and TRAJ equal on all 14; fingerprints
  differ on 4 (online 0/1 batch, stream 9002-600, 9003-200).
- H0a-H0e on the re-capture: H0a, H0b, H0c, H0e PASS; H0d FAILS at seed 2 = FAILED CONTROL (pre-registration wording):
  `engine_admission_shift` (eps_tol 0.05) drew more candidates but admitted none extra -- grown 2 vs live 2,
  fingerprint 273817705 on both, predict_accuracy 0.590909 on both; its diff list is exactly
  {snap.cognition,state}.neurogenesis.admission.candidates_drawn and .readout_charge. Seeds 0 and 1 fire (grown 14 vs
  1, 13 vs 2). H0e passes, so the harness is not BLIND (that needs H0d AND H0e to fail).
- NOT done, with A+B: the in-place replacement of evidence/g3-t0-baseline.json (convention since D-140). It would
  turn test_harness_verdicts_hold_on_the_committed_capture[H0d] red, so the committed T0 stays as it is, and the T0-era
  STREAM/TRAJ/ONLINE constants stay, until A+B rule. test_brain_five_arm_matches_t0 stays red on Windows until then.
