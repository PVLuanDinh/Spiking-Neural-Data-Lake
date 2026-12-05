# G10 engine generation driver: battery owed (branch claude/g10-engine-generation-1205, UNCERTIFIED)

Luan (Dec 5): no batteries until a final full battery. Each part below is logged for that battery.

| part | commit | checks to run in the final battery |
|---|---|---|
| run_stream between/bind hooks (default byte-identical red); engine_generation driver: carried/amnesic homes, sleep+close, fresh-process re-read (learner + posed digests), in-process reboot, tick budget B counted by the driver incl. sleep replay steps, censoring, CPU seconds, units admitted; test-only posed-door smoke (expires T6 / 2026-12-31); registration (REGIONS, run_selfchecks, dormancy EXEMPT, move-gate pin 346) | 9190f871 | tests/test_engine_generation.py, tests/test_generation_twin.py, tests/test_g8_move_gate.py, `python -m snn_data_lake.instruments.engine_generation`, dormancy gate, ruff |

| unit_key -> R-KEY-UNIQUE stream key g9:candidate:<seed>:<problem_id>:<ordinal> | 413fc802 | tests/test_engine_generation.py, engine_generation self-check |

| PR 40 review folds: generation allowance G (red: planted high ratio cut off at generation sleep), meter faults refused (moved signature, replay outside a metered step), metered sites in receipts, fresh-process read on a discarded copy | 5bccc020 | tests/test_engine_generation.py (14 pass, cloud) |

| exam side: examinee_session/examinee_argv (copy boot, settings, no child, teach charged to B), exam_copy (red: arm home unchanged), keep (before/after from one state), apply_settings hook at every boot | f3daf00b | tests/test_engine_generation.py (18 pass, cloud) |

| G reserves the fixed wake+sleep ticks first; only replay refusable (red: G below wake+sleep refused; planted ratio still runs all sleep ticks) | 438be0df | tests/test_engine_generation.py (19 pass, cloud) |

| exam-side folds: keep forks a mini-generation per copy (counted), scorer_homes = root, in-process growth guard (NORD_SELFMOD refused, brian2 reference child refused), module-note lines | a8e7bfc4 | tests/test_engine_generation.py (20 pass, cloud) |

| confirm folds: red that a fork does not move the arm (in-process fork kept: receipts and digest identical), totals() training vs selection ticks and CPU, each KEEP problem on its own copy of the forked state, selector hook between close and reboot, NORD_SELFMOD checked before make_brain, fork receipts marked fork + source_generation, home= ctor arg | 212a2e75 | tests/test_engine_generation.py (21 pass, cloud) |

## Owed beyond the battery

- Re-run the tick counter and its reds against the one-grower T6 binding before any pilot. "T6" means T6b or later:
  T6a (2880e43c) does not remove the blocker. The refusal is brain.py's "admission/effect before actual posed owner
  binding" on the _g9 context path (measured here as PosedRefused "live context lacks its real owner actor"); no
  design row names the step that removes it yet; the G3 author's reading (PR 23 13aac8c0, T6 record section 6) is
  T6b's own owner-binding line at the earliest.
- The exam side (examinee entry, exam_copy, keep) calls sealed_exam.take (PR 28) lazily; PR 28 sits on main, this
  stack on PR 35/23, so the real-take integration test is owed when the stacks meet (tests use a fake take).
- When the binding arrives the driver must take the grower's ledger: Grower.pose checks ledger identity by object,
  so a loop built from make_ledger (a new Ledger each generation) would be refused.
- Once settings are bound: show the replay setting's binding site is a metered call.
- The pre-registration must pin the authored exchange rates: teach_ticks, one replay step = one tick, and G.
- The exam driver (sealed scorer on a discarded copy of the arm's home) is not built here; owed with the red that
  the arm is unchanged after a sitting.
- Swap the fixture binder for the T6 binding; delete the posed-door smoke at T6.
- Move-gate pin 346 collides with PR 25 (+1) and PR 27 (+1): each later landing re-pins.
- unit_key follows R-KEY-UNIQUE once PR 18's ids land on this stack.

## Engine binder (branch claude/g10-engine-binder-1205, stacked on PR 40 at 19f2c196 + PR 28 at dbdb8f5)

No battery was run. Owed to the final battery:
- `tests/test_g10_engine_binder.py` (3 tests, about 55 s: real three-process sittings on a throwaway brain) and
  the self-check `python -m snn_data_lake.instruments.g10_engine_binder`.
- The merge of PR 28 into this stack: `sealed_exam.py` and its test import `readout.taught_problems` here
  (`instruments.taught_problems` on main); re-run `tests/test_sealed_exam.py`, `tests/test_g10_arms.py`,
  `tests/test_selfbuild_setting_kind.py`, `tests/test_p4b_sidecar_migration.py`, `tests/test_engine_generation.py`.
- EXPECTED RED carried from PR 28: `native_ratchet` numpy 88 > 87 (`g10_design.py`), until e16e6fbe is composed.
- NOT built, so not tested: the forked mini-generation before KEEP sittings (engine driver), the sites where
  the brain reads each setting (the fixture hook applies nothing), the settings fold cache.
- Binder moved onto the driver at c1ef62ab and the plan at 24b5aa9 (merge 859127d): a generation now teaches its
  TRAIN problems; KEEP forks a mini-generation per side on the next generation's TRAIN problems; each sitting
  has its own copy of the forked state. Same three tests (about 2 min). Keep margin is zero, a placeholder.
- Binder at the reviewers' final rules (plan r12, merge eebe7c1): keep margin + A/A read, exam sat at the start
  of the generation before its decision, settings record inside the arm's home with the examinee's record
  check. `tests/test_g10_engine_binder.py` is now 4 tests (about 3 min); re-run `tests/test_g10_arms.py` (17).

- (A+B condition on 56e6b091) KEEP/EXAM sittings now counted: `sit` returns the sitting's "ticks" and "cpu_s" (the examinee prints them on stderr after RECEIPT_PREFIX), `keep` adds them to selection and refuses a row without them; red in test_keep_forks_a_mini_generation_then_sits_from_the_same_state. totals() docstring says exactly what is in (forks, sittings, copies) and what is not (scorer CPU, copy I/O wait). Price line owed in the pilot: each KEEP problem copies the forked home once per side, so KEEP's disk and copy time grow with the lake (problems x 2 x home size); state it beside the "about three times" figure. Fork red re-run on the real binding at T6b (unchanged).
- Setting read site (prereg 2b): `engine/brain.py` gained the `_harness_settings` field, `adopt_harness_settings`
  and one conditional line in `state()`. Owed to the final battery: `tests/test_g10_read_sites.py` (3 tests),
  `tests/test_g10_engine_binder.py` (4), and EVERY suite that pins `Brain.state()` or the brain's fingerprints
  (none was run here; the claim "byte-identical with no source" rests on the field being None and one test).
- Stage 0 instrument `instruments/g10_stage0.py`: owed `tests/test_g10_stage0.py` (2 tests, about 1 min) and its
  self-check; with the read-site conditions: `tests/test_g10_read_sites.py` (3), `tests/test_g10_engine_binder.py` (4).
- (T6b, PR 23 6f99bcd0 / PR 35 6cffcdc) Real binding built: `TaughtPose(pose)` poses each sitting through `brain.grower.pose_taught` on the grower's own ledger (`make_ledger` hands it out); taught sittings charged per taught episode before teaching (counted at Brain.learn_part_d_episode); the loop ticks no brain outside step; forks use their OWN bind and ledger (the re-run fork red caught the parent's bind). Ran: test_engine_generation (incl. 3 taught tests), test_generation_twin, test_g8_move_gate, dormancy gate. Owed: pose values (factory, schedule, projections, admission) from the G10 prereg; with beta unset only the first spending taught problem per home grows (growth-free after, until G3's dev amendment); full battery.
- (PR 44, 2026-12-05) Generator on this stack: PR 28 merged in (9a6d2ed) and the generator's pure half moved to
  `readout/problem_generator.py` (9ccdb2e; stack owner reviewed it as sound). REGISTRY EDIT for the integrator: a
  new dormancy EXEMPT row, "permanent", for `instruments/problem_generator.py` (the checks half: witness, digest,
  self-check); also the rows `g10_generator_dev` and `g10_shared_weights` from PR 28. Owed to the final battery:
  `tests/test_problem_generator.py` (incl. the pin of the engine-side MIN_BUCKET / N_IN / LABELS / bucket),
  `tests/test_g10_shared_weights.py`, `tests/test_g10_generator_dev.py`, `tests/test_sealed_exam.py`, the three
  self-checks, and the full suite (not run here).
- (PR 44, 2026-12-05) Binder: TRAIN ids resolve through `problem_generator.resolve`; `begin` refuses a seed the
  engine marked VOID (taught_refusal not rolled back); planted red that a sitting handed the arm's own home is
  refused by the engine's exam-copy guard (prereg red 13's dated row). Owed: `tests/test_g10_engine_binder.py` (7).
- Base reds on this stack NOT from PR 44 (from PR 23's one-grower T5 commits via PR 40; passed to the G3 thread):
  `tests/test_import_direction.py` allowlist (growth.grower -> instruments.sleep_mask_apply); gradient_claim_gate
  UNDETERMINABLE 2 (cleared at PR 40 f3bb90c, merged here).
- (2026-12-05, gradient_claim_gate) The 2 governed UNDETERMINABLE rows were this module's own (`CarriedLakeEngine.make_learner`, `learner_digest`, both from 9190f871): declared NOT_A_RULE; `--assert` green.
- (2026-12-05, reviewers C+D finding, PR 33 RESULT-1205.md) Instrument limit (P8): the taught binding (TaughtPose -> pose_taught -> the posed reader) reads through `cells._learner(labels, PD_H=256)` fed `pool_features` at T_in=1, i.e. BINARY features (measured: values {0, 1}, 30-62 of 256 active), so its rank code is mostly index-broken ties. Any G10 number on the taught binding carries this limit line until the readout-encoding row ("Redesign how posed problems read the reservoir") decides. The TeachArm fixture and generation_twin's ArmLearner read text features through the canonical incumbent, not the reservoir.
- (2026-12-05 18:03Z, from draft PR 23 head ecd5588e, `BATTERY-OWED-PR23-SORTED.md` group 3; nothing built) Owed by G10 before any engine-path run: name the `accept_values` red; G10's sources must learn the "retire" op; the next re-merge of PR 23 into the engine binder (draft PR 44) meets eight new ledger row kinds, a changed `trace_train` signature (`masked=`, `negatives=`), `FAMILIES` now eight, and new spend-row fields.
- (2026-12-05 20:45Z, P2 row, reviewer B; G10 protected-certificate criteria r1, PR 28 929c173) `growth/capacity_certificate.py` now reads protection through ONE accessor, `effective_held`, over two fields: the existing `_g9_neuron_mask` (per label neuron) and the new harness-set `_g9_line_mask` (per input line). OWED: fold `_g9_neuron_mask` into the line field later, leaving one field (its writer is `readout/posed_problem.py` 695-707; `interaction_learning._deposit` also reads it). Until then both are read only through `effective_held` in the certificate. Battery owed over: `capacity_certificate.py` (protected witness, `protected_proof` Farkas check in floats at tol 1e-9 x scale, grown reader's zeroed eligibility columns), `tests/test_certificate_line_mask.py`, and the testbed's `protected_row`/`protected_reading`/`held_margins`/`margin_walk`/screen and look functions in `instruments/g10_shared_weights.py`. Nothing in the live brain sets `_g9_line_mask`; any live growth-trigger change is the owner's own yes.
