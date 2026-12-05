# Phase B `models=`: battery-owed log (Luan, 2026-12-05: no batteries until the final full battery)

Branch claude/project-thread-mk8trc, UNCERTIFIED, NOT TO MERGE. One line per commit: part, commit, what the final
battery owes. Nothing below has been run unless the line says so.

| Part | Commit | Owed at the final battery |
|---|---|---|
| K re-replayed onto main (D11 x3, D4 Phase A x2) | 0eb124f4..ae4c0169 | full suite; determinism_gate --assert; replay_gate --assert; K's own tests (test_kernel_recflag*, test_neuron_dynamics_*, test_kernel_fp_widen); D4 A7 tick-cost bar on the pinned host needs a ruling (run4 was the last registered try) |
| groundwork note + this log | 7047c596 | docs-only: doc_budget_gate, docs_only_battery |
| D4 A22 amendment draft (text only) | 92d1843d | docs-only: doc_budget_gate, docs_only_battery |
| D4 A22 round 1-2 fold (text only) | 85107c0c | docs-only |
| Kernel: lazy extra fields + field-list frame v2, registry + grouped dispatch, registry fingerprint, restore compares field set and model ids, probe_gain; ALIF SoA port (alif_neuron.py); Phase A one-LIF test replaced by the registry test | (next) | full suite; determinism_gate --assert (owes a mixed-model arm, R3); replay_gate --assert; run_selfchecks (kernel_state, kernel_tick, alif_neuron self-checks); dormancy/method_dormancy gates (ALIF plug-in has no live caller until the pool takes models=); ruff. Cloud run 2026-12-05: tests/test_phase_b_models.py 14 passed; kernel set (8 files) failure list IDENTICAL to the K base (39, all cloud-environment: missing h01 artifact for F3, snapshot-sha goldens pinned to Luan's numpy). KernelState.save/load still use the v1 slot name (no live caller). |
