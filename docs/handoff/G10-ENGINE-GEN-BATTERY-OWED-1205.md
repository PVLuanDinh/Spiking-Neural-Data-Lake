# G10 engine generation driver: battery owed (branch claude/g10-engine-generation-1205, UNCERTIFIED)

Luan (Dec 5): no batteries until a final full battery. Each part below is logged for that battery.

| part | commit | checks to run in the final battery |
|---|---|---|
| run_stream between/bind hooks (default byte-identical red); engine_generation driver: carried/amnesic homes, sleep+close, fresh-process re-read (learner + posed digests), in-process reboot, tick budget B counted by the driver incl. sleep replay steps, censoring, CPU seconds, units admitted; test-only posed-door smoke (expires T6 / 2026-12-31); registration (REGIONS, run_selfchecks, dormancy EXEMPT, move-gate pin 346) | 9190f871 | tests/test_engine_generation.py, tests/test_generation_twin.py, tests/test_g8_move_gate.py, `python -m snn_data_lake.instruments.engine_generation`, dormancy gate, ruff |

| unit_key -> R-KEY-UNIQUE stream key g9:candidate:<seed>:<problem_id>:<ordinal> | 413fc802 | tests/test_engine_generation.py, engine_generation self-check |

| PR 40 review folds: generation allowance G (red: planted high ratio cut off at generation sleep), meter faults refused (moved signature, replay outside a metered step), metered sites in receipts, fresh-process read on a discarded copy | 5bccc020 | tests/test_engine_generation.py (14 pass, cloud) |

## Owed beyond the battery

- Re-run the tick counter and its reds against the one-grower T6 binding before any pilot.
- Swap the fixture binder for the T6 binding; delete the posed-door smoke at T6.
- Move-gate pin 346 collides with PR 25 (+1) and PR 27 (+1): each later landing re-pins.
- unit_key follows R-KEY-UNIQUE once PR 18's ids land on this stack.
