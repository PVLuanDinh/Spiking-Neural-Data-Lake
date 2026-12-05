# CI-IN BUILD PLAN v7-proj (text only; nothing built; supersedes v6q's INPUT ROUTE only)

2026-11-30. Base origin/main f15bc8bd. Owner ruling 2026-11-30 (projection first; see PREREG header). v6q (BUILD-PLAN.md) is kept unchanged;
everything in it not named here stands. Pre-registration: PREREG-CI-IN-PROJ.r3.1.md, frozen by sha256 in FREEZE-CI-IN-PROJ.md [B3.N7].

## 0. What changed since v6q (measured at f15bc8bd)
- Paths moved: engine/{brain,live_brain,autonomous_loop}.py, growth/{growing_learner,neurogenesis_engine}.py,
  gates/method_dormancy_gate.py, substrate/learner_events.py. Re-derive every line cite at the build base.
- D14 landed WITHOUT the projection v6q assumed ("D14's P drawn at d = 700"): `Brain._drive_reservoir` refuses any
  width != N_IN (64), counted, no projection or pad. The projection is now CI-IN's own mechanism.
- `_context_pattern` has THREE callers (:1769, :1946, :2004); v6q listed two. R-IN-5 covers all three.
- `Brain.__init__` hard-codes `attention=True` at :448 (v6q's :341).
- The grower observes the percept only (brain.py:2713); the reservoir output feeds nothing (P3, carried to the D14 fix row).

## 1. Commits (one change each, full per-commit gate, reds first on the parent)
1. `NeurogenesisSelfImprove.break_chain` + R-IN-K1 test + EXEMPT row (v6q commit 1, unchanged).
2. CI-IN PROJECTION (new): a fixed 700 x 64 projection drawn from a recorded seed, built only when the brain is
   constructed with a non-64 percept source; stored in the lake beside the reservoir binding so a restart rebuilds it
   exactly (P4b). Reds: (a) a 700-wide percept reaching `_drive_reservoir` unprojected is refused and counted;
   (b) restart rebuilds P byte-identically, a planted different seed reds; (c) the default brain constructs no P and
   stays byte-identical (R-IN-0). distinct-from: reservoir/recurrent_pool.w_in (the reservoir's own 64-wide input
   weights; P sits in front of it), sensorimotor/multimodal_encoder (averages bands, loses channel identity).
3. `percept_source` + `learner_dim` + the `_context_pattern` hook (v6q commit 2), the hook feeding P(frame) to the
   reservoir and the frame to the learner as v6q specified; R-IN-5 over all three callers.
4. Pass-through LiveBrain/Brain incl. `attention` (v6q commit 3).
5. Class target + Brain.break_chain (v6q files 6, 7, 9).
6. Journal codec (D-450 / D-453), unchanged; measured on 1,000 real percepts, >= 10x or STOP to the owner.
7. Harness arms of the PREREG (SHUF, RAW, NEUTER-*) as instrument code, no src behaviour change.

## 2. Not in this plan
The trained encoder (ENC arm) is built only after PROJ's pilot and only as the PREREG's challenger row. No 700-unit
reservoir, no ridge/RLS readout, no Procrustes compensation.

## 3. Gate and push
Per-commit gate as v6q s4 (d6_gate shape on a detached worktree, + the new tests, dormancy, method_dormancy,
replication_guard). Nothing is pushed or merged without the owner's word.

## 4. Self-review notes (thread session, 2026-11-30; NOT an independent review; two independent reviews still owed)
- S1 ASSET SWITCHES (verified at f15bc8bd, engine/brain.py): five model assets load by env var through `_model_asset`:
  SNN_EPROP_CKPT (:885, eprop_nmnist.pt), SNN_PERCEPTION_PACK (:902), SNN_EPROP_AUDIO_CKPT (:921, eprop_shd.pt = the
  D-358-contaminated ear), SNN_SHD_PACK (:930), SNN_PC_CKPT (:1422). The CI1 harness sets ALL FIVE to nonexistent
  paths; test_ear_never_constructed extends to a count of 0 loads for each, with a planted load counted 1.
- S2 RECORD BINDING: `_reservoir_binding` (:136) binds schema, seeds, config/params crc and `input_crc` of the pool's
  own `w_in` only. The projection needs its OWN record (seed + crc of P) beside it, written only when P exists, so the
  default brain's reservoir record bytes stay identical (R-IN-0). Do NOT add a field to `_reservoir_binding` (that
  would change every brain's record and bump RESERVOIR_SCHEMA d14.reservoir.v2).

## 5. v7.1 amendments from REVIEW-B-1130.md (pure append; implements PREREG r2)
- Base is cefb75a6 [B11].
- R-IN-5 covers all FOUR live `_context_pattern` callers: engine/autonomous_loop.py :1769, :1946, :2004 and
  engine/live_brain.py :176; the self-check callers (autonomous_loop :2886, :2919-2920, :3471, :3549) run unchanged [B13a].
- Commit 2 red (b) compares P by sha256 of its full bytes, not a CRC; a planted P with equal CRC but different bytes
  must red [B13c]. P per seed from s_P, Gaussian N(0, 1/64), input normalization per PREREG r2 sec. 2 [B6, B13d].
- NEW commit 7a: the RS readout (LaminarLocalReadout(256, 20) over reservoir state, local observe, no backprop),
  read-only off the pool; the default brain constructs none (R-IN-0) [B1, B13b].
- NEW commit 7b: harness instrumentation: seed derivation (PREREG r2 sec. 10), per-recording majority vote for RS and
  M1, M2 per the frozen CI1 text, AA arm, SHUF before both paths, RAW, NEUTER-*, the planted scale arm (R0), and the
  ENC leakage check (R5) [B2, B3, B10, B13b, B14].
- Commit 7 (v7) is replaced by 7a + 7b.
- ADDENDUM to the caller list (found while folding B13a, verified at cefb75a6): live_brain.py :384 and :385 also call
  `_context_pattern` (goal-directed planning over JEPA: context and goal_context dicts). With a percept_source set,
  these return the SOURCE frame, not the passed context, which would silently ignore the goal. RULE: on a brain with a
  percept_source, this planning method REFUSES (counted, named reason) rather than plan on the wrong input; red = a
  planted call on the CI1 brain refuses, the default brain is unchanged. :1257 and :1321 are self-check callers.

## 7. v7.2 amendments for PREREG r3 (review A)
- Commit 7a is now the RS PROBE HARNESS (instrument, not brain): record frozen per-frame features (phi, u, x_n) once
  per arm over the training split, train a fresh LaminarLocalReadout post hoc (E = 3 shuffled passes), score per
  recording; the default brain constructs nothing [A2].
- Commit 2 adds the frozen normaliser N and the input map g (rectify, rescale to mean norm 1.73, constant c frozen),
  both recorded beside P in P's own lake record [A7, A9].
- Commit 7b adds PROJ-ONLY, the SCALE arms (factor applied after g), the one-seed R3 byte-equality record with its
  planted phi->grower stub, and drops SHUF and the drift monitor [A1, A3, A4, A8].
- The harness commit builds `shd_frames.stretch_frame` (E2 formula, 100 bins) and pins it before the pilot.
