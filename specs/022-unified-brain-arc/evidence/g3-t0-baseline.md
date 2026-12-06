# G3 T0: baseline capture for the one-grower merge -- PRE-REGISTRATION

Status: FROZEN before any brain ran (lane g3-t0, 2026-10-23). Base commit: `20e1e742` (origin/main, the P8 arc landed).
Harness: `tests/test_g3_t0_baseline.py` (`capture()` is invoked explicitly; its fast tests recompute the verdicts below from the
committed `g3-t0-baseline.json`). Design: research-1016 DESIGN.md section 4, row T0. A results section is appended in a LATER commit;
this section is not edited after the freeze.

## 1. Question

The G3 merge (T1) must move no value on the percept path. "No difference" is worth only as much as the differencer's power, so T0 fixes
(a) what two identical runs already disagree on (the nondeterminism baseline) and (b) that the instrument sees a change made in the
SAME stage the merge touches (`_refit`). T1 and later rows diff against this capture, never against a fresh run.

Deciding statement: the harness is usable as T1's control iff, at EVERY seed in section 3, all of:

- H0a. the two `live` arms differ on NO key outside `{snap.t}` (the wall clock).
- H0b. `growth_off` moves `state.grown_units`, and the fit leaves `grown_units == 0`.
- H0c. `engine_seed_shift` moves the placement record AND moves at least one of {`growth_fingerprint`, `state.grown_units`,
  `state.predict_accuracy`} at at least one seed.
- H0d. `engine_admission_shift` (`_eps_tol = 0.05`) moves `state.predict_accuracy` or `state.grown_units`.
- H0e. `reverse_tiebreak` (`candidate_lifecycle.select_block` patched to `reverse=True`) moves `growth_fingerprint` at at least one seed.

Failure handling, fixed now:
- H0a fails: the baseline is more than the wall clock; T0 records the extra keys by name and T1's "0 keys beyond baseline" becomes
  "0 keys beyond this named set". Reported, not widened silently.
- H0c fails at every seed: the seed shift is not a usable same-stage control; the same-stage control becomes
  `engine_admission_shift` + `reverse_tiebreak`, and the evidence says so.
- H0d AND H0e both fail: the harness is BLIND to `_refit`; T1 must not start (report to the integrator).
- A control that does not fire is reported as a FAILED CONTROL with the arm's actual diff list, never reworded.
- Fire-first rule: the red arms are read before any T1 diff is accepted.

## 2. Perception tier

Every arm records `state()["perception_tier"]` and `state()["perceiving_audio"]` at construction and after the last tick. Expected
`eprop-snn`. Any arm reporting `stdlib` STOPS the capture (a launch fault, not a result). A tier change between the two `live` arms of
one seed is an H0a failure. The tier is printed in every table row; no number is quoted without it. T0 claims nothing about the
brain's competence: it measures the harness.

## 3. Seeds, ticks, arms

- Brain seeds 0, 1, 2. Ticks 300 per arm (`TICKS` of `tests/test_placement_charge_null.py`).
- Arms per seed (7 brains, 21 total): `live_a`, `live_b`, `growth_off` (`b.neuro.tick = lambda: None`), `engine_seed_shift`
  (`b.neuro.seed` 0->1, 1->2, 2->0, never a no-op), `engine_admission_shift` (`b.neuro._eps_tol = 0.05`), `neuter_place` (constant
  tuple `(0.5, "Layer 2", 1)`; captured as the existing pinned null, NOT a pass criterion), `reverse_tiebreak` (`select_block`
  patched to `reverse=True`).
- Per arm: `make_brain(seed=s, persist=False)` inside `throwaway_home()`; one Brain at a time; the live lake and daemon untouched.
- Bare-engine pins: the 8 `STREAM`/`TRAJ` and 6 `ONLINE` values of `tests/test_candidate_lifecycle.py` are re-captured on this commit
  and compared to the committed values. If any differs, T1's byte-identity target is the NEW value, recorded here.

## 4. Recorded per arm

(1) the flattened `state()` + `brain_telemetry.snapshot(b)` view (`_flatten` of the existing test; all keys, JSON-safe);
(2) `growth_fingerprint(b.neuro)`, `crc32(json.dumps(b.neuro.trajectory))`, `grown_units`, `predict_accuracy`;
(3) `list(b.neuro.placement)`; (4) perception tier, audio flag, `neuro.device`, `neuro.seed`, ticks, wall seconds;
(5) `b.neuro.state()`. Run-wide: base commit, interpreter, `torch.__version__`, host.
Reuse (no new mechanism): `_flatten`/`_diff` imported from `tests/test_placement_charge_null.py`, `growth_fingerprint` from
`growth/neurogenesis_engine.py`. New code: a driver `capture()` and the verdict recomputation, in the test module, none under `src/`.

## 5. Controls that must fire

| red | how | must |
|---|---|---|
| R-T0-1 growth_off | `b.neuro.tick = lambda: None` | `grown_units == 0` and `state.grown_units` in the diff vs `live_a` |
| R-T0-2 seed shift | `b.neuro.seed` shifted | placement record differs from live's AND fingerprint/`grown_units`/`predict_accuracy` moved at >= 1 seed |
| R-T0-3 admission shift | `_eps_tol = 0.05` | `state.predict_accuracy` or `state.grown_units` in the diff |
| R-T0-4 reversed tie-break | patch `select_block` | `growth_fingerprint` differs at >= 1 seed |
| R-T0-5 baseline | `live_a` vs `live_b` | diff `== {snap.t}` |
| R-T0-6 blind-harness plant | the differencer fed two identical views, one value edited by +1 ulp | the diff names that key |

R-T0-6 is a fast test that needs no brain. The verdict tests recompute H0a-H0e from the committed JSON.

## 6. Cost and scope

Estimate (not a measurement): ~10 min on a quiet host, ceiling 2 h loaded. Runs under `resource:timing` (claimed `--ttl 3h`, released
after). No GPU; refits route to CPU at this width.

P8: T0 asserts no null. If the harness is declared BLIND (H0d and H0e fail) that concerns THIS width (<= 2 refits per arm at 300
ticks); the named scale axis is `ticks` (re-test at 3000, ten times) before T1 is declared un-gateable. Underpowered = inconclusive.
P5b: Python (no kernel added).
*Integrator note, 2026-10-24 (engine-arc panel B-m10: name the criterion that fails):* stated the way P5b asks,
criterion 1 (hot, measured) fails by structure: the harness is a test that runs outside the brain's tick path, so no
neuter of it can move the tick. (Criterion 3 holds: one call is one arm's whole brain run. Re-panel B-N5 corrected the
first version of this note, which named criterion 3.)

## 7. Does NOT establish

- No claim the merged grower is identical: T0 only makes the claim testable; T1 is the claim.
- No claim about competence or the value of growth. Held-out accuracy appears only as a differencer key.
- Seeds 0-2 at 300 ticks reach one or two grown units; a fingerprint over so few catches a changed tie-break only if it changes which
  of a few candidates is admitted. The bare-engine pins carry the strong half of T1's gate.
- Nondeterminism across processes, GPU or a differently loaded host is not sampled.

---

# RESULTS (appended after the freeze; section above unchanged)

Capture: 2026-10-23, `tests/test_g3_t0_baseline.py::capture()` on the tree at `78af459c` (parent: base `20e1e742`), torch 2.11.0+cu128,
`resource:timing` held by g3-t0 for the run (~8 min, 21 brains at ~21 s each). **Perception tier: `eprop-snn` and
`perceiving_audio` read at construction and after the last tick for all 21 arms; no `stdlib`.**

| verdict | result | detail |
|---|---|---|
| H0a baseline = wall clock only | PASS, seeds 0-2 | extra baseline keys: none; tier stable between live_a/live_b (eprop-snn) |
| H0b growth_off | PASS, seeds 0-2 | grown_units 0, `state.grown_units` moved |
| H0c seed shift (same stage) | PASS | placement record moved at 0,1,2; fingerprint/grown/accuracy moved at 0,1,2 |
| H0d admission shift | PASS, seeds 0-2 | grown 20 / 3 / 17 vs live 2 / 2 / 4 |
| H0e reversed tie-break | PASS | fingerprint moved at 0,1,2 |
| R-T0-6 one-ulp plant | PASS | differ names `state.b` |
| bare-engine pins (8 STREAM/TRAJ, 6 ONLINE) | EQUAL | all 14 re-captured equal to `tests/test_candidate_lifecycle.py` |

Per arm (tier `eprop-snn` throughout), `grown_units` / `growth_fingerprint`:

| arm | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| live_a = live_b | 2 / 2972569911 | 2 / 591512334 | 4 / 3187185308 |
| growth_off | 0 / None | 0 / None | 0 / None |
| engine_seed_shift | 1 / 3685142944 | 2 / 3871622976 | 5 / 663085608 |
| engine_admission_shift | 20 / 1839442027 | 3 / 1624306126 | 17 / 2402822048 |
| neuter_place | 2 / 2972569911 | 2 / 591512334 | 4 / 3187185308 |
| reverse_tiebreak | 3 / 2934012809 | 2 / 1178296799 | 4 / 138808646 |

`neuter_place` equals live on every fingerprint (the pinned placement null, not a criterion). The harness is SEEING `_refit`: T1 may
use it as its control. All values are in `g3-t0-baseline.json`; the harness's fast tests recompute the verdicts from that file.

## Does NOT establish (results)
- Nothing about competence: accuracies are differencer keys on a 300-tick, 1-4 unit stream.
- Single process, CPU refits, one host load; cross-process nondeterminism is unsampled. No null asserted (P8 clause not engaged).

# RE-CAPTURE 2026-10-25 (engine arc 2; appended, every section above unchanged)

**Why.** Engine arc 2's P4b commits changed the brain's telemetry SCHEMA, not its behaviour. `state.prototypes_refused_kept`,
`snap.cognition.prototypes_refused_kept` and `snap.provenance.prototypes_refused_kept` were added (rv-arc2-r3 m4, the
P4b round-3 fold), and the provenance text of `snap.provenance.prototypes_restore` was rewritten to name the stores P4b now
restores (the restart-amnesia fix and its folds). `tests/test_grower.py::test_brain_five_arm_matches_t0` treats any view-key
change as drift, so engine arc 2's battery 1 (`battery-20261025-090945` on `8e662a6b`) was red on it. The per-commit check
runs `-m "not slow"` and never ran this guard (obs 2698).

**Measured before re-capturing** (`lanes/engine-1024/arc2-b1-attrib/t0_drift.txt`, full and untruncated, all 21 arms, on
`8e662a6b`): the drift is exactly those four keys on every arm. The new values are `0` (state), `0.0` (cognition) and two
description strings (provenance). No other view key, no non-view field (`grown_units`, `growth_fingerprint`, the trajectory
crc, `placement`, the perception tier, `neuro.state()`) and no verdict H0a-H0e moved.

**Rule applied (a DISCLOSED SESSION CALL by the integrator after the red, not pre-registered text; policy-enforcer #5438 m1).** Section 3's re-capture rule ("T1's byte-identity target is the NEW value, recorded here"), carried from the
bare-engine pins to the view, for a schema-only change: the capture below is re-taken on `8e662a6b` and is the byte-identity
target for T2-T6. A future re-capture owes the same measured, full drift list first. A re-capture that moves any behavioural
key is not this rule; it is a G3 red.

**The measured drift, key by key** (all 21 arms identical; source `lanes/engine-1024/arc2-b1-attrib/t0_drift.txt`, re-derived by the policy-enforcer #5438; policy-enforcer m2 asks that it sit beside the capture):

| key | 2026-10-23 | 2026-10-25 | kind |
|---|---|---|---|
| `state.prototypes_refused_kept` | absent | `0` | added counter |
| `snap.cognition.prototypes_refused_kept` | absent | `0.0` | added counter |
| `snap.provenance.prototypes_refused_kept` | absent | a description string | added provenance text |
| `snap.provenance.prototypes_restore` | names 3 percept learners | names every store of `growing_learners.json` | rewritten provenance text |
| `snap.derived.coverage_total` / `_reachable` / `_exempt` | 338 / 269 / 69 | 342 / 270 / 72 | module census (grower, organoid_ingest, p5b_gate, rpe_charge), read against the derived census delta |
| `snap.t`, `wall_s` | wall clock | wall clock | excluded by the guard |

Unmoved: every other view key, every non-view field, the bare-engine pins, host, python, torch; verdicts H0a-H0e equal.

**Capture:** 2026-10-25, `tests/test_g3_t0_baseline.py::capture()` on the tree at `8e662a6b` (int3, the `.pyd` rebuilt from that tree's Rust source), torch 2.11.0+cu128, `resource:timing` held by claude-engine-1024 (~4 min, 21 brains at ~11 s each). Checked against the 2026-10-23 file before committing: every non-view field equal (`grown_units`, fingerprints, trajectory crc, placement, tier: the per-arm table above stands), bare-engine pins equal, host/python/torch equal; the view moved only in the four schema keys and the three module-census keys (`snap.derived.coverage_*`), which the test reads against its derived census delta, never as drift.

## Amendment 2026-11-29: re-capture for D14's schema-only change

**Why.** D14 (README deciding path step 1) builds the brain's liquid reservoir and drives it on every wake percept. Its
output is consumed by nothing yet, so it should move no behavioural key, but it adds telemetry keys, and
`tests/test_grower.py::test_brain_five_arm_matches_t0` treats any view-key change as drift.

**Measured before re-capturing** (all 21 arms, on the D14 tree at `599a34d5`, with `PYTHONPATH` pinned to that tree): the
drift is exactly ten added keys on every arm, and no other view key moved. No non-view field moved (`grown_units`,
`growth_fingerprint`, the trajectory crc, `placement`, the perception tier). The bare-engine pins, host, python and torch
are equal, and verdicts H0a-H0e are equal.

| key | before | after | kind |
|---|---|---|---|
| `state.reservoir_ticks` / `snap.cognition.reservoir_ticks` | absent | the arm's wake-percept count (146-147) | added counter |
| `state.reservoir_fingerprint` / `snap.cognition.reservoir_fingerprint` | absent | crc32 of the pool's continuation | added reading |
| `state.reservoir_refusals` / `snap.cognition.reservoir_refusals` | absent | `0` | added counter |
| `state.reservoir_flush_failed` / `snap.cognition.reservoir_flush_failed` | absent | `0` | added counter |
| `state.reservoir_restore` / `snap.cognition.reservoir_restore` | absent | `not persisted: fresh pool` | added restore note |
| `snap.derived.coverage_total` / `_exempt` | 349 / 79 | 354 / 84 | module census (`gates.reservoir_rebuild_gate` plus the modules registered since the last capture), read against the derived census delta |
| `snap.t`, `wall_s` | wall clock | wall clock | excluded by the guard |

**Rule applied:** the 2026-10-25 amendment's schema-only re-capture rule, unchanged. A re-capture that moves any behavioural
key is not this rule; it is a G3 red. That no behavioural key moved is also the measured statement that the reservoir does
not perturb the brain it ticks inside. That is expected while nothing reads its output; it is not a result about the reservoir.

**Capture:** 2026-11-29, `tests/test_g3_t0_baseline.py::capture()` on `599a34d5` (the D14 branch, local; a later fixup rebase changed that hash and added one census `Excluded` row, no brain code), torch 2.11.0+cu128.

**Second re-capture, 2026-11-29, same rule** (on `382e43b8`, the D14 branch after the two ports from `claude/d14-build`:
recording seed `1_000_003 + brain seed`, and a named width refusal). Measured first on all 21 arms: `state.reservoir_fingerprint`
and `snap.cognition.reservoir_fingerprint` changed value (a different recording seed draws a different pool), and
`state.reservoir_width_refusals` / `snap.cognition.reservoir_width_refusals` were added (`0`). No other view key moved and no
non-view field moved. The bare-engine pins, host, python and torch are equal, and verdicts H0a-H0e are equal.

**Third re-capture, 2026-11-30, re-anchor only** (on `9133d11c`, the merge of origin/main `64fe17cb` into the D14 branch).
origin/main added `sensorimotor.allen_drift` and retired `ophys_layout` (P4c, 2026-11-15). The census totals did not
move (354 / 84), but the derived delta counts only ADDED modules (+1) and not the deletion. So the anchored census reds by
the guard's own design ("a deleted module ... reds the comparison"). Measured first on all 21 arms: NO view key moved,
no non-view field moved, and the bare-engine pins, host/python/torch and verdicts H0a-H0e are equal. The capture's
`base_commit` moves to the merge commit; nothing else in the capture changed but wall-clock fields.

## DATED AMENDMENT 2026-12-05: the neuter constant's depth 0.5 -> 0.2 (one-grower T3)

From one-grower T3 on, every adopted percept unit passes the label gate, which refuses a layer that
disagrees with its depth: 0.5 is Layer 3's band, so `(0.5, "Layer 2", 1)` grows nothing. The neuter
constant becomes `(0.2, "Layer 2", 1)` (0.2 is Layer 2's band). Reviewer-level (cloud reviewers A
and B, 2026-12-05, no owner ruling needed): it stays a real null, a constant that ignores labels and
data, and nothing reads depth except the gate. The recorded result at 0.5 stands on its own code and
is not re-run. Condition: on the operator's machine the T0 `neuter_place` arm must reproduce its
recorded growth fingerprint exactly, label fields aside. Record: specs/022-unified-brain-arc/evidence/
one-grower-t2t3-admission-1205.md section 9.

## FOURTH RE-CAPTURE 2026-12-06, in place under D-140 (A+B ruled option 1, relay 11:09Z)

- Replaced: the capture at blob `97f465370db3ed6366eba3b6e59704019612844e` (last written by 9e232082, base `9133d11c`).
  New capture: Luan's machine at PR 23 `d7448c3a`, win32 | native 918dabe93a8c | scipy-openblas 0.3.33.112.0, .venv-lake
  (CPython 3.14.6 free-threading, torch 2.11.0+cu128), throwaway worktree, fresh NORD_HOME, torch threads 1; all 21 arms
  `eprop-snn` (no `stdlib`); run twice (a save-path slip), identical units and tiers on every arm.
- Causes of the move, all three: (1) c2418a74 (per-refit NGSNN seed crc32("ngsnn-refit:{seed}:{batch}")); (2) the
  tie-order fix bf9ca458 (admission ranked by passes, score, pool index instead of the float32 `score + passes*1e12`);
  (3) the same commit's float64 Eq. 6 ranking score (float32 could not separate a 9e-8 gap; topk-tie-order-DESIGN-1206.md
  sections 6-9). The T0-era STREAM/TRAJ/ONLINE constants in tests/test_candidate_lifecycle.py are re-taken from this
  capture's bare_pins.
- Verdicts: H0a, H0b, H0c, H0e PASS. **H0d: FAILED CONTROL at seed 2** (stays a named red:
  test_harness_verdicts_hold_on_the_committed_capture[H0d]). `engine_admission_shift` grew 2 vs live 2, fingerprint
  273817705 on both, predict_accuracy 0.590909 on both; its whole diff list is `{snap.cognition,state}.neurogenesis.
  admission.candidates_drawn` and `.readout_charge`. Seeds 0 and 1 fire (14 vs 1, 13 vs 2). H0e passes, so the harness is
  not BLIND. Until a re-test, anything that leans on admission-shift sensitivity is VOID, or reads INCONCLUSIVE for seed 2;
  it never reads "passed on 2 of 3".
- Can the plant move a pick under score ranking? From the code (ng_snn.py fit, lines ~696-765): `_eps_tol` enters only
  the train-RMSE stop (`_stop_reached`, checked before each block). It changes HOW MANY blocks a fit draws, never the
  order inside a block, and the generator stream before the stop is identical. A lower bar continues past the point where
  0.28 stops; the extra blocks are admitted to W, then the earn-your-place roll-back ships the held-out-best width
  (`best_L`, improvement > 1e-4, `patience`). So the plant moves the shipped units whenever held-out RMSE keeps improving
  past the 0.28 bar (seeds 0 and 1), and moves nothing when it does not (seed 2: extra blocks drawn, all rolled back). It
  never acted through tie order, under the old rule or the new one. Consequence: the pre-registered ticks-3000 re-test
  (P8 line above) applies as written.
- FINDING (not a T0 criterion, reported): `neuter_place` no longer equals live. readout_charge differs at all three seeds,
  and grown units differ at seeds 0 (2 vs 1) and 2 (3 vs 2); in the replaced capture neuter_place equalled live on every
  key. The 2026-12-05 T3 amendment's condition ("neuter_place must reproduce its recorded growth fingerprint") is NOT met
  on this build. Cause not traced (placement now reaches readout charge and growth somewhere on PR 23).

### neuter_place trace (2026-12-06 ~11:45Z, G3 thread; A's step 1 + B's compare, relays 11:15Z)

- Not the tie fix: at 4f3bafaf (the build before it) neuter_place already differs from live at seed 1 (cloud run of
  `_run_arm`, stdlib tier, used for mechanism only). First-parent bisect from c2418a74 (equal) to 4f3bafaf: the first
  build where they differ is **10bd17fc** (one-grower T4: Dale sign on the live readout); its parent 0a121553 is equal.
- Mechanism (code): T4 takes each unit's sign from the third field of its placement tuple (neurogenesis_engine.py
  `signs = [int(p[2]) for p in self._placement]`, and `model.signs` at refit), and NGSNN._solve_beta bounds row j of beta
  >= 0 for +1 and <= 0 for -1. The neuter constant `(0.2, "Layer 2", 1)` makes every unit +1. Real placement draws
  -1 units (place(6) signs: seed 0 [1,1,1,1,1,-1], seed 1 [-1,1,1,-1,1,1], seed 2 [1,-1,1,1,-1,1]). So the bounded
  readout differs whenever a grown unit would be inhibitory: seed 1 at once, and in the cloud seed 0's first 3 units
  are all +1, which is why seed 0 still matched there.
- decision_trace compare, live_a vs neuter_place, seed 1, HEAD build (tests/decision_trace.py `t0:ARM` case): candidate
  rates byte-equal on every pool; the first differing decision is index 16, the train-RMSE stop: live RMSE 0.3285 vs bar
  0.28 (continue), neuter 0.2278 (stop); margins +0.0485 / -0.0522 (relative 0.15 / 0.19, float32). A REAL margin on a
  placement-dependent term, not a near-zero flip: by B's pre-stated reading, the neuter is not neutral and the T3
  condition fails on substance.
- The 2026-12-05 ruling "neuter 0.5 -> 0.2 reviewer-level if the fingerprint matches" NO LONGER HOLDS (its condition is
  false); the neuter value goes back to A+B with this trace. Note: the T2/T3 provisional-placement lock 3 ("no consumer
  while provisional") lists position, x_um, y_um, site, region and membership, NOT sign, so T4's sign read was inside the
  confirmed design; the neuter arm, built before T4, fixes the sign as well as the position.
- INTERIM RULE (A, relay 11:15Z, dated 2026-12-06): percept placement is treated as CONSUMED until the trace is ruled on:
  no live use and no growth claim that leans on percept placement (including its sign).

## NEUTER AMENDMENT 2026-12-06 (PRE-DATA; A+B union, relay 11:21Z; written before any run of the new arm)

- Construction (tests/test_g3_t0_baseline.py `_neuter_place`, `_neuter_place_labeled`, `NEUTER_DEPTH_LAYER`): depth
  and layer go to the constant (0.2, "Layer 2"); the tangential position (x_um, y_um) goes to the site centre
  (`centre_um`); site, region ("cortex") and problem ("percept") are already constants of the percept path, and no
  "membership" field exists on a percept label (disclosed). Each unit KEEPS the sign drawn by the same `place` call, and
  `place_labeled`'s offset stream is still drawn, so every RNG stream is consumed as in live.
- Red (B): test_neuter_keeps_each_drawn_sign_and_every_rng_stream -- per-unit signs equal to live's (through `place` and
  `place_labeled`), module `random` and torch RNG states equal after placement, neuter labels all at the constant.
- PREDICTION (A), stated now: on the replaced T0's seeds 0, 1, 2 the amended neuter_place arm equals live_a on EVERY
  view key and non-view field (wall clock aside, as in T0). If equal, the claim reads "placement's position fields
  (depth, layer, x/y) have no consumer; sign is consumed by T4". If it differs, that is a lock-3 breach, traced the same
  way (bisect + decision_trace compare, margins and dtypes kept).
- Where it runs: Luan's machine (the perception tier T0 needs; the cloud runs the stdlib tier), after the ticks-3000
  lock frees, as one `capture()` at this amendment's sha to a separate file; T0 is not touched. A cloud stdlib-tier run
  may be used only to catch a crash, and is not read for the prediction.
- Sign source, from the code (corrects a premise in the relay): the sign is NOT drawn from the provisional G7 D6
  fixture. `placement.assign_sign` draws it from H01's measured per-layer excitatory fraction
  (`cortical_prior.LAYER_E_FRACTION`, a registered entry with provenance and accuracy bounds), conditioned on the layer
  drawn from H01's `LAYER_OCCUPANCY`. The fixture (site, centre_um, assumed density) sets only x_um/y_um, from a separate
  RNG stream. What is provisional about a percept unit's sign is that the cell is placed in cortex at the fixture site
  at all.
- INTERIM RULE (B's wording, adjusted only for the source): no claim about placement or E/I share rests on percept
  placement; growth results carry the disclosure "E/I signs drawn from H01 per-layer fractions at a provisional cortical
  site"; no live use. It narrows as A describes once the amended neuter passes.
- The neuter (0.5 -> 0.2) value of 2026-12-05 is superseded by this construction (its condition was false).

- DATED 2026-12-06 (A+B relay 11:25Z, objection-only): the layer probabilities behind the sign are H01's measured
  `cortical_prior.LAYER_OCCUPANCY` (registered), so the sign has no expiry. The interim disclosure for growth results
  now reads "E/I signs drawn from H01's measured per-layer fractions"; "provisional" stays only on percept position
  (x_um/y_um from the G7 D6 fixture site and assumed density). The rest of the interim rule stands until the amended
  neuter passes.
