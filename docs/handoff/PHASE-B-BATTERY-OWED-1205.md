# Phase B `models=`: battery-owed log (Luan, 2026-12-05: no batteries until the final full battery)

Branch claude/project-thread-mk8trc, UNCERTIFIED, NOT TO MERGE. One line per commit: part, commit, what the final
battery owes. Nothing below has been run unless the line says so.

| Part | Commit | Owed at the final battery |
|---|---|---|
| K re-replayed onto main (D11 x3, D4 Phase A x2) | 0eb124f4..ae4c0169 | full suite; determinism_gate --assert; replay_gate --assert; K's own tests (test_kernel_recflag*, test_neuron_dynamics_*, test_kernel_fp_widen); D4 A7 tick-cost bar on the pinned host needs a ruling (run4 was the last registered try) |
| groundwork note + this log | 7047c596 | docs-only: doc_budget_gate, docs_only_battery |
| D4 A22 amendment draft (text only) | 92d1843d | docs-only: doc_budget_gate, docs_only_battery |
| D4 A22 round 1-2 fold (text only) | 85107c0c | docs-only |
| Kernel: lazy extra fields + field-list frame v2, registry + grouped dispatch, registry fingerprint, restore compares field set and model ids, probe_gain; ALIF SoA port (alif_neuron.py); Phase A one-LIF test replaced by the registry test | 4c515f0b | full suite; determinism_gate --assert (owes a mixed-model arm, R3); replay_gate --assert; run_selfchecks (kernel_state, kernel_tick, alif_neuron self-checks); dormancy/method_dormancy gates (ALIF plug-in has no live caller until the pool takes models=); ruff. Cloud run 2026-12-05: tests/test_phase_b_models.py 14 passed; kernel set (8 files) failure list IDENTICAL to the K base (39, all cloud-environment: missing h01 artifact for F3, snapshot-sha goldens pinned to Luan's numpy). KernelState.save/load still use the v1 slot name (no live caller). |
| Pool: NeuronSpec + kernel_models registry + assign_models (neuron_zoo.py); KernelLsmPool neuron_models= option, write-once per-unit model ids (rebuilt into every _start, carried by deepcopy), apply_join reads the optional `model` key | (next) | full suite (test_recurrent_pool, test_feed_readout, test_reservoir_default_tick, posed/g5 tests); run_selfchecks (neuron_zoo, recurrent_pool self-checks); dormancy (assign_models / NeuronSpec live caller = KernelLsmPool._start); policy_of/host_policy do not yet name the spec (R-b7, owed with the reservoir binding commit). Cloud 2026-12-05: test_phase_b_models 20 passed; kernel set failure list identical to the K base; feed_readout / reservoir_default_tick / g9_posed_actor failure list identical to the K base (16 F + 5 E, cloud environment). |
