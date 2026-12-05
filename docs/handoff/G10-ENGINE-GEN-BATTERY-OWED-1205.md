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
- (A+B condition on 56e6b091) KEEP/EXAM sittings now counted: `sit` returns the sitting's "ticks" and "cpu_s" (the examinee prints them on stderr after RECEIPT_PREFIX), `keep` adds them to selection and refuses a row without them; red in test_keep_forks_a_mini_generation_then_sits_from_the_same_state. totals() docstring says exactly what is in (forks, sittings, copies) and what is not (scorer CPU, copy I/O wait). Price line owed in the pilot: each KEEP problem copies the forked home once per side, so KEEP's disk and copy time grow with the lake (problems x 2 x home size); state it beside the "about three times" figure. Fork red re-run on the real binding at T6b (unchanged).
- (T6b, PR 23 6f99bcd0 / PR 35 6cffcdc) Real binding built: `TaughtPose(pose)` poses each sitting through `brain.grower.pose_taught` on the grower's own ledger (`make_ledger` hands it out); taught sittings charged per taught episode before teaching (counted at Brain.learn_part_d_episode); the loop ticks no brain outside step; forks use their OWN bind and ledger (the re-run fork red caught the parent's bind). Ran: test_engine_generation (incl. 3 taught tests), test_generation_twin, test_g8_move_gate, dormancy gate. Owed: pose values (factory, schedule, projections, admission) from the G10 prereg; with beta unset only the first spending taught problem per home grows (growth-free after, until G3's dev amendment); full battery.
- (2026-12-05, gradient_claim_gate) The 2 governed UNDETERMINABLE rows were this module's own (`CarriedLakeEngine.make_learner`, `learner_digest`, both from 9190f871): declared NOT_A_RULE; `--assert` green.
- (2026-12-05, reviewers C+D finding, PR 33 RESULT-1205.md) Instrument limit (P8): the taught binding (TaughtPose -> pose_taught -> the posed reader) reads through `cells._learner(labels, PD_H=256)` fed `pool_features` at T_in=1, i.e. BINARY features (measured: values {0, 1}, 30-62 of 256 active), so its rank code is mostly index-broken ties. Any G10 number on the taught binding carries this limit line until the readout-encoding row ("Redesign how posed problems read the reservoir") decides. The TeachArm fixture and generation_twin's ArmLearner read text features through the canonical incumbent, not the reservoir.
