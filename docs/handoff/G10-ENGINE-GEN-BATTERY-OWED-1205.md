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
- Swap the fixture binder for the T6 binding; delete the posed-door smoke at T6 (deleted 2026-12-23).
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
- (2026-12-05, C+D ruling on the post-merge smoke failure) Cause: da17959f (PR 23) has the checkpoint writer assign the LIVE `ixn._g9_carriers` with bind=True, so the in-memory learner carries `_g9_carriers[pid].reader.behaviour` and a fresh restore does not. C+D ruled (a): the writer stamps a copy (PR 23 owner's fix). learner_digest stays as it is. `test_posed_door_smoke_save_and_fresh_process_restore_test_only` is NOT retired: it found the defect, stays beside the T6b red, and FAILS on this branch until the PR 23 fix sha is merged. Evidence: docs/handoff/g10-engine-gen-evidence/.
- (2026-12-05, C+D row 1) T6b save + fresh-process restore with an ADMITTED unit: BUILT, `test_taught_binding_save_and_fresh_process_restore_with_admitted_units` (two generations, ii.xor then ii.twin, B=60; 45 units admitted in each; closed == child and posed == child for both). It PASSES before the stamp fix, because the taught path's last carrier sync before the digest is unbound. Owed: re-run it after the PR 23 fix merges.
- (2026-12-05, C+D row 2, CONFIG_DRIFT) CLOSED as a fixture fault. Re-posing a held problem after a restart with the fixture's FRESH factory was refused (`G9_ENGINE_CONFIG_DRIFT: restored factory differs`). The restored actor's factory carries the admitted units (units, birth_rows, w_feed columns, attachments, out_eligible: 45 each in the measured run) plus engine_binding. Re-posed with the factory as restored, the grower accepts. `_taught_pose` now takes the restored factory when the brain already holds the actor. Red: `test_taught_re_pose_after_restart_takes_the_restored_factory` (the fresh factory is still refused, the restored one is accepted). Note for the G10 prereg: the pose values after a restart are the restored factory, not the prereg's day-0 factory.
- (2026-12-06, rule D, C+D reading 1) This driver is a reader of numbers compared across reboots, so it calls `growth_campaign.void_on_crossing`:
  - The harness sha is recorded once, under the run's root (`run-harness.json`), before generation 0's first boot. A fork or a resumed run reads that same file.
  - The guard runs right after each restore, before any number of that generation is read: at `_boot`, in the fresh-process child (`crossing_facts` sent to the parent, which applies `void_on_crossing_facts`), and in the examinee (the harness travels in argv).
  - A VOID sets `self.void`, closes the brain, raises "VOID seed ...: generation g: ..." and writes no generation row.
  - Reds: a planted harness change and a planted carrier `crossings` count each VOID at generation 1's boot, with only generation 0's row written. A planted crossing in the child's report VOIDs at generation 0's close, with no row. The examinee refuses a wrong harness.
  - Census line ("true", True) in tests/test_g9_posed_actor.py. Dormancy row retired in BATTERY-OWED-f32.md.
  - Owed: the full battery; a run that resumes in a NEW driver process re-reads `run-harness.json` (not yet exercised beyond forks).
- (2026-12-06, C+D ruled N on a real resume) `resume=True` on a run root that already holds any generation's output (a `carried` or `amnesic-*` home) refuses with "resume past generation 0 is not built". It never restarts the numbering at 0 under the same run. Red: test_resume_never_restarts_the_numbering_under_the_same_run.
- (2026-12-06, owed, reviewer D) Build the real resume when the first G10 prereg names its run length. If that length exceeds what one container can be counted on to survive (about an hour, given today's reclaims), the resume is part of that prereg's build. Its red: kill the run after generation 0, resume it, and get the same receipts as an unbroken run. The build covers the per-generation receipt file and the torn-last-row rule. Until then, a run that dies starts again from generation 0 on a fresh run root.
- (2026-12-06, A+B ruling on G3 finding PR 23 9df4b061 / 0295aebf: `CanonicalGrowthAdapter.for_brain` binds the capacity certificate to `brain._ixn`, the chat learner, not the posed actor's taught learner) Scan of this line:
  - No test, smoke or recorded reading here reads the certificate.
  - The taught binding's fixture pose sets `diagnosis=False`, so `GrowthLoop` never calls `learner.diagnose()` (growth_loop.py lines 798 and 813). Its "CAPACITY" kind is the hard-coded ungated default, not a certificate outcome.
  - The posed-door smoke builds its adapter through `for_brain` (test_g9_growth_adapter._bind), but it calls `adapter.admit` directly and never diagnoses.
  - No test asserts or records refused / LEARNING_RULE_DEFICIT / SEPARABLE / CAPACITY from the certificate. The evidence scripts record only state, ticks, admitted and digests.
  - The G5 line (PR 25) does not use `for_brain`, `pose_taught` or the certificate.
  - Standing label: any certificate-gated reading on the taught binding (`diagnosis=True` through `pose_taught`) carries "certificate on the chat learner (not the taught learner); gate 10" until gate 10 is closed.
- (2026-12-06, reviewer C lows on 2ef39944)
  - (1) `home()` creates the `carried` / `amnesic-0` directory at boot, so a run that VOIDed at generation 0 also refuses `resume=True` with "resume past generation 0 is not built". Refusing is right, but the message is misleading: it means "the root holds generation output (possibly from a VOIDed boot)". Such a run starts again on a fresh run root.
  - (2) The dormancy row retired is a doc row, not a code registry entry: reviewer D's follow-up (1) in docs/handoff/BATTERY-OWED-f32.md, "Dated dormancy row (expiry 2026-12-31): `growth_campaign.void_on_crossing` has no caller in src". It is retired there by the dated line "(2026-12-06, P3, reviewers C+D reading 1) RETIRED", which names this module as the caller. `gates/dormancy_gate.py` has no void_on_crossing row (its `growth_campaign` row is the permanent module row, unchanged).
- (2026-12-06, A+B 19:45Z, fold (i) of the PR 23 merge a5237fcc) The merge had narrowed STACK_HELD_WHY to `_g9_line_mask` holds only. G3 objected from code: a `_g9_neuron_mask` hold zeroes only c, and b_kj stays free in [0, 1], so a held neuron can move inside its cascade cone and give a false SEPARABLE. Restored: any `effective_held` hold with the stack-ON basis is refused closed, in `grown_separator` and in diagnose branch 4. Reds: `test_a_stacked_learner_with_a_neuron_mask_hold_is_refused_closed`, `test_the_grown_separator_refuses_a_neuron_mask_hold_with_the_stack_on_basis` (both red on a5237fcc). Consequence: 8 of PR 23's band_margin reds in `tests/test_grown_output_band.py` hold every label neuron on a stacked learner, so on PR 44 they read the refusal; they are marked `HELD_REFUSED` (xfail strict).
  - OWED ROW (ii), its own commit, before the neuron-mask refusal may be dropped: pin b_k0 = 1, other b = 0, c = 0 for held neurons, and the band LP inherits it. Reds first: the pinned w is byte-equal to the neuron's current weight vector (basis row 0 really is the current weights), and on a stacked fixture the held neuron's LP solution weight equals its current weight. Then remove `HELD_REFUSED`. Line-mask holds stay refused either way.
- (2026-12-06, merge of PR 23 750a04c1) OWED ROW (ii) LANDED from G3 (4c23eca5 + 6f2fe35d, A+B confirmed; margin_labels_held deleted 750a04c1). Fold (i)'s neuron-mask refusal dropped in this merge (A+B 20:07Z conditions): `HELD_REFUSED` removed; the held cases now run as plain tests in PR 44's own suite (5 re-planted reds + their b-free mutant reds, `no_band`, row (ii) single- and multi-row reds); the 2 off_identical held params were retired by G3 in 6f2fe35d, not flipped. Line-mask holds stay refused (STACK_HELD_WHY). Fold (i)'s two reds re-pointed: a neuron hold is carried, a line mask is refused.
