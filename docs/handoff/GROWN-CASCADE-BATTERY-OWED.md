# Grown cascade (option A): battery owed, 2026-12-05

Branch `claude/grown-cascade-design-1205`, stacked on PR 23 (`claude/project-thread-sc86l2`). Luan's rule (Dec 5
08:22Z): no battery runs between pieces; one final full battery. Nothing below has been run as a battery.

## What was run in the cloud (development only, not a battery)
- `tests/test_grown_cascade.py`: 21 pass. `tests/test_grown_code.py`, `test_growth_loop.py`, `test_grown_feed.py`,
  `test_batch_reconciler.py`, `test_one_grower_admission.py`, `test_one_grower_t4_sign.py`,
  `test_one_grower_t5_commit.py`, `test_one_grower_t6_pose.py`: same result as the base (39b0e1e8); the one failure,
  `test_the_refit_prune_protects_pending_candidates` (spy lacks `signs=`), fails on the base too.
- `gradient_claim_gate --assert` OK (fit_linked declared LOCAL). `dormancy_gate` OK. Module self-check OK.
- Red 8: `specs/022-unified-brain-arc/evidence/grown-cascade-cost-1205.json` (fixture population, cloud box).

## Owed to the final battery
| Item | Why |
|---|---|
| `python run_selfchecks.py` (new registration `growth.grown_cascade`) | not run in the cloud |
| full `pytest` + coverage | not run |
| `unit_label_gate` lock 3 with the new reviewed reader row `grown_cascade.py::check_wiring` | reviewers to confirm the row |
| `manifest_gate` / census | no port declared by this build; confirm no drift |
| Red 8 re-measured on Luan's machine | cloud timings are not the pinned machine |

## Owed elsewhere (not this build)
- Serialization on the posed/chat paths: `readout/posed_problem.unit_rows` / `units_from_rows` must accept optional
  `pre` / `depth` (restore requires exactly seven keys today, so a linked unit is REFUSED there, fail closed). That
  file is in the steps 6-8 thread's F32 work; asked through the coordinator.
- "Kept" binding: `GrowthLoop(kept=...)` takes a reader from its caller; binding it to the sleep verdict that keeps a
  unit goes with PR 31 (join at first survival) and T6.
- Silencing rule on other silencers (condition 7): `candidate_lifecycle.silence_units` (measurement copies),
  `instruments/growth_campaign.py` MASKED cell, `instruments/joint_mask_search._masked` + `save_winner` (G6, durable),
  and the percept commit / signed prune if percept units ever become link sources (today they cannot: sources are
  grown segment ids). Named to the coordinator.
- Journal fetch by unit id: owed on PRs 20/22 (piece 2), so restoring one unit's links does not read the whole journal.
- First live admission of a linked unit, first live restart on this build, the one-way door (older builds refuse rows
  carrying `pre`): Luan's own yes, one later ask.
