# AMENDMENT 2026-12-10: control_no_prune (pre-data, to CI0 PREREG v3 and CI1 PREREG v6)

Status: FROZEN 2026-12-10 (the pre-data condition below holds; confirmed by the step-4 thread).
Applies to: CI0 PREREG v3 (FREEZE-CI0-v3.md, PREREG-DRAFT.md sha dc5a92a8) and CI1 PREREG v6
(FREEZE-CI1-v6.md, PREREG-DRAFT.v6-DRAFT.md sha256 1ee6d48e50df0f22...d408). Lives beside those
records' copies in this folder; the frozen texts themselves are not edited.

Confirmation: reviewers A and B confirmed the draft on 2026-12-10, on the compose range
45a73a1f3 -> bb36e2be0 (branch claude/land-g3-main-1210), with these additions: registration comes
from construction, not a settable attribute (R-P8c); the arm list is derived, not typed; a red for
the births' shape; A4 proved, not asserted.

## Cause

The compose ruling on guard 1 (A+B, 2026-12-10, at 45a73a1f3): an unpruned fit is admitted only as
`scoped_no_prune` (scoped_refit=True and prune=False). Every other unpruned fit is refused by name
("guard 1: adoption before the earn-your-place prune"). CI1 v6 runs EVERY arm with prune=False
(v6 line 209: "the prune key switches :738 off for ALL CI1 arms"), and six arms do so unscoped, so
the frozen table could not run under the ruling.

## Pre-data condition

No CI1 calibration (741_001..004) or counted run has ever run with saved output (confirmed
2026-12-10 by the step-4 thread). Checked four ways:
1. no out_calibration/ or phase1/ under D:\AI-project\lanes, depth 5;
2. no CI1 calibration entry in HEAVY-RUN.audit.log;
3. no calibration output path in any fetched branch's history (scripts and docs only, e.g. 6ce81389);
4. its own record shows calibration queued and never started.
Cloud sessions were not inspectable, but nothing reached the remote, and calibration needs the PC's
lock. (This builder's own on-disk search, 2026-12-10: no out_calibration or phase1 directory under
D:\AI-project at depth 5; BATTERY-OWED.md lists "CI1 full calibration 741_001..741_004" as owed.)
No CI0 or CI1 counted datum was read under a bare prune=False.

## A1. The mode

A named mode `control_no_prune`, recorded on every birth row as `prune: "control_no_prune"`.
- AS BUILT (differs in form from the draft's `prune_mode=` key; same substance): the frozen table
  is kept verbatim as `ci1_arms.frozen_kwargs`; `ci1_arms.grower_kwargs` returns it with an
  unscoped arm's `prune` replaced by a `ci1_arms.ControlNoPrune(arm)` token. The token is falsy, so
  every "prune off" reading (the driver's R-PRUNE, brain's checks) is unchanged. The engine that
  RECEIVES the token at construction takes a seal from it; guard 1 accepts the mode only for an
  engine holding a seal that its token issued (`grower._control_sealed`). Python attributes stay
  writable: forging the mode needs the token's private record AND the engine's seal, which is a
  deliberate act, not a slip (disclosed).
- The token is refused for any arm outside `CONTROL_NO_PRUNE_ARMS`, and on an engine built with
  scoped_refit=True (that arm has its own mode).
- `CONTROL_NO_PRUNE_ARMS` is DERIVED from the frozen table: every arm whose frozen kwargs set
  prune=False without scoped_refit in any task 1..10. Derived value: E_DEFAULT, E_REFIT, J,
  P_DEFAULT, P_NAIVE, R (matches the draft's list; P_DEFAULT and E_DEFAULT checked by name).
- Units admitted under the mode are FINAL (as scoped_no_prune): no birth_sleep, never a T5
  candidate, a later prune of them refused; a home holding one is tagged ngsnn.growth.v2-final.

## A2. Wording and new reds

CI0 R-P8 and R-8a/R-8b read "with prune: False (scoped arms) or the declared control_no_prune mode
(unscoped control arms)". Each planted red plants what it planted before. New reds (all in
tests/test_amendment_control_no_prune_1210.py):
- R-P8b: a bare prune=False on an unscoped engine is refused by name.
- R-P8c: the mode planted on an engine built outside ci1_arms (a flag set after construction, a
  real token handed over late, a forged seal) is refused by name; the token is refused for a
  scoped arm name and on a scoped_refit engine.
- R-ARMS: the declared set == the frozen unscoped prune=False set == CONTROL_NO_PRUNE_ARMS; every
  other arm's kwargs are byte-equal to the frozen table.
- R-BIRTH: control_no_prune births carry no birth_sleep, are never pending, a planted T5 candidate
  is refused, the home is v2-final, and a restart restores the final set.
- tests/test_ci1_arms.py: a brain built from ci1_arms holds a sealed engine iff its arm is a
  control arm.

## A3. r6b / r6e (each red read before its edit)

- R-6b (test_ci0_refit_scope::test_r6b_planted_unscoped_refit_moves_past_columns): the planted
  fault is "an UNSCOPED refit moves past columns", not "an unpruned fit admitted". RE-PLANTED
  through control_no_prune (E_REFIT's token).
- R-6e (test_ci0_online_mask::test_r6e_planted_unmasked_rule_moves_past_columns): the planted
  fault is "an UNMASKED online rule moves past columns". RE-PLANTED through control_no_prune
  (E_REFIT's token).
- Under A2's wording, R-8a (test_ci0_prune_switch) and the presize rows (test_ci0_presize) run
  their unscoped engines under E_DEFAULT's / P_DEFAULT's token; planted controls unchanged.

## A4. Nothing else changes

Endpoints, seeds, sizes, the arms' growth and size keys, and stop rules are unchanged. The frozen
texts already say no prune=False arm ever prunes a unit in any task: CI1 v6 PREREG-DRAFT.v6-DRAFT.md
line 209 ("the prune key switches :738 off for ALL CI1 arms; prune ON is CI2's study") and line 207
(the controls "all with growth and prune OFF ... through the ONE grower_kwargs dict"); CI0 v3 R-8a
(no refit drops a unit with the switch off). So marking those units final forbids only what the
frozen design already never does.
Proved per arm: test_a4_each_control_arm_fits_byte_identically_to_the_frozen_bare_kwargs runs each
of the six control arms over two tasks (the second reopening on the first's substrate) with the
amended kwargs, and with the frozen bare kwargs admitted under the pre-compose reading (guard 1
told to accept the bare engine), and asserts W, b, beta, trajectory and unit ids byte-equal, and 0
prunes in every task. A dry run on synthetic streams, not the CI0 fixture: no CI0/CI1 datum read.

## Dated corrections (2026-12-10, same day, after the freeze; nothing above is rewritten)

1. NOT A PRE-REGISTRATION. This file amends two registrations and changes no sample size: the sizes
   stay those of CI0 v3 and CI1 v6. Listed by name in sample_size_gate NOT_PREREGISTRATIONS.
2. A1's binding, hardened (the "forging needs the private record AND the seal" sentence is
   withdrawn). Guard 1 accepts only an instance of the real `ci1_arms.ControlNoPrune` class (a
   look-alike with the same fields is refused), and the token issues a seal only to an engine whose
   own keys are its arm's frozen keys: the scope token present iff the arm is scoped, presize and
   l_max present iff the arm sets them, presize == l_max where it sets both. Reds:
   test_r_p8c_a_look_alike_token_or_another_arms_keys_is_refused. What stays possible: building
   the real token by hand for a matching engine; the token is a declaration, not a capability.
3. A4 PRE- vs POST-COMPOSE: MEASURED, NOT EQUAL. A two-task dry run (one control arm, synthetic
   stream, seed 750_090) at 6380fd807 (pre-compose, bare prune=False) and at this tree (the
   declared mode) differs for every control arm from task 1 on: E_REFIT/E_DEFAULT 3 units vs 25;
   P_NAIVE/P_DEFAULT/R same W and b, different beta; J different W. The amendment itself changes
   no byte (amended vs frozen kwargs on this tree: the per-arm red). The difference comes from the
   compose of G3 onto main (one-grower T4's Dale-signed readout, the per-refit candidate seed
   c2418a74, and the rest of that range), not from this amendment. So A4 ("nothing else changes")
   holds for the amendment and NOT for the compose: returned to A and B before any CI1 run.
