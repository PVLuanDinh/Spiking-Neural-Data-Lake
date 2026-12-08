# Phase B `models=`: groundwork map and build scope (2026-12-05)

Draft branch claude/project-thread-mk8trc, UNCERTIFIED, NOT TO MERGE. Cloud thread "Build the Phase B models part".
Sources read (git only): D4 PREREG and D14 PREREG and ARC8-ROW-ORDER.md on claude/design-rows-docs-1205 (fceb799e,
docs/handoff/tickets/D4-DYNAMICS/PREREG.md, docs/handoff/tickets/D14-RESERVOIR-DEFAULT/PREREG.md,
docs/handoff/design-rows/ARC8-ROW-ORDER.md); row K = claude/arc7-k-rereplay-1110 c0a45dfc (PARKED, D-484).

## 1. What the item is
ARC8-ROW-ORDER item 2, "Phase B `models=` wire": D4's second phase. Row K (D11 recording flag + D4 Phase A) moved the
reservoir's LIF update into a frozen `NeuronModel` plug-in and gave `KernelTick` a `models=` option that accepts only
LIF. Phase B (D4 PREREG s1.2-1.4, s3, s4 Phase B, A1.B1-B5, A1.N, A2) gives each unit its own model, ports the zoo's
non-LIF kinds onto the kernel, and measures whether a mixed reservoir beats pure LIF on the brain's own readout.
If it does (both endpoints cross), the mixed assignment becomes the `make_brain()` default (A1.B2).

## 2. Base
origin/main f37dd1bf + K's five commits cherry-picked (clean, no conflict): D11 066d0448, 2f12145a, 733f2a59; D4
Phase A 01ac0fec, c0a45dfc. K is NOT on main: its tick-cost bar (A7.6, <= 5%) never read PASS (run2 VOID, run3 spent,
run4 registered as the last try), D-470 ruled K out of ARC7, D-484 parked it. So nothing here can land before a ruling
on K and the owner's landing word. A2.N-1's revert clock only starts when K lands.

Indicative cloud reading (4-core cloud box, NOT the pinned host, not the A7 harness): median tick at 256 units,
k = 10, P = 1: main 20.8-21.2 us, K 21.2 us (about +1-2%). At 1e5 and 1e6 units run-to-run noise exceeded any difference.

## 3. Where the kernel assumes one neuron type (main f37dd1bf + K), and what per-unit models change

| Site | One-type assumption today | Phase B change |
|---|---|---|
| `kernel_state.FIELDS` / frame `kernel_state.v1` | fixed S0 field set v, thr, refrac, last_spike, sign | lazy extra fields (`model` u1, ALIF `a`, AdEx `w`, Izhikevich `u`, resonate `y`), allocated only when a non-LIF unit exists; such a state saves under `kernel_state.v2` naming its fields; a v1 blob restores as all-LIF (R5) |
| `KernelTick.__init__` (`models=None`, `_phase_a_model`) | exactly one plug-in, named lif, no fields | a registry subset; `self._groups[p] = [(model, idx)]` derived from `_members[p]` and the `model` field; with one model the group IS `_members[p]` (same object) |
| `KernelTick._propagate` | one integrate/fire/reset call over all members | one call per (partition, model); `cur`, the accumulator drain, refraction and refrac/last_spike writes stay at the call site |
| `KernelTick` scalars `decay`, `v_reset`, `refrac_ticks` | one value per kernel | unchanged: shared call-site values; model-specific constants go in each model's frozen `params` |
| `replay_gate.capture/restore` (K: top-level `model_fp`, LIF writes none) | fingerprint of one plug-in | fingerprint over the models in use AND the `model` field travels in the state blob; LIF-only snapshot stays byte-identical |
| `behaviour_fingerprint` probe | refrac 0 only (A2.N-4) | a model owning refraction must add a refrac > 0 probe tick |
| `recurrent_pool.KernelLsmPool._start` (the pool's ONE `KernelTick(` site) | passes no `models=`; `thr` set once to `THR` | builds the `model` field from the spec's assignment rule (pool's realization seed), passes `models=` |
| `KernelLsmPool.policy_of` / `host_policy` / `lineage_policy` | `thr`, `decay`, `v_reset`, `refrac_ticks` scalars | adds the spec (names + model fingerprints); R-b7 compares it |
| `KernelLsmPool.fingerprint()` | crc over every state array | covers new fields automatically (it walks `state.arrays`) |
| `KernelLsmPool.apply_join` / `draw_join` record | joined unit is implicitly LIF | optional `model` key (absent = lif); the joined unit's extra fields start at the model's rest values; the record is the never-forget (P4b) carrier of the unit's type |
| `engine/brain.py` `make_reservoir`, `_reservoir_binding`, `reservoir_carrier`, `restore_reservoir` (schema d14.reservoir.v2) | binding names config, params crc, input crc, host only | binding gains the spec; a v2 record restores as pure LIF; ALIF's `a` is a long-time-constant field, which D14 A1.1/A3.4(iii) says re-binds P4b on the pool: the carrier (kernel capture inside the record) already carries all state arrays, so the owed part is the binding + a restart test |
| `make_brain` / `Brain.__init__` | no model option | `neuron_models` spec, default `("lif",)` (byte-identical) |
| `gates/determinism_gate`, `growth/h01_ingest` KernelTick sites | LIF only | determinism gate: per-model and mixed arms through TickTrace (R3); h01 stays LIF |
| `growth/neuron_zoo.py` + equation owners | per-object Python cells, own population stepper | SoA functions in each equation-owner module (A1.B4), zoo = the one registry; autapse = LIF + self-edge; HH retired; dendritic exempt to D10; srm iff exponential eta |

## 4. Cost at scale (indicative, numpy, 4-core cloud box, membrane step only, no synapses)
| units | LIF only | per-unit kind code + param gather | per-unit param arrays | LIF + ALIF index group (10% ALIF) |
|---|---|---|---|---|
| 1e6 | 20.8 ms | 46.1 ms | 34.1 ms | 25.0 ms |
| 1e7 | 326 ms | 594 ms | 509 ms | 403 ms |

Grouped dispatch (the PREREG's design, the simulator-author practice of NEST/GeNN) costs roughly the extra work of the
non-LIF fraction; per-unit gathers cost 1.6-2.2x on every unit. Memory per unit: +1 B (`model`) +4 B per extra field,
allocated only when used.

Outside this row, recorded because it binds sooner at scale: `Synapses` keeps one Python dict entry plus two numpy
arrays per (pre, partition, delay) bundle. Measured: 1e6 units x 10 inputs = 999,940 bundles, ~1.35 GB RSS, 6.2 s compile.
At 1e8+ units that table, not the models field, is the limit.

## 5. Build scope on this branch (in order) and what is not here
1. D4 Phase B amendment text (A22): endpoint re-cut onto THE reservoir (the posed-problem path Phase B was frozen on
   retires under the 2026-12-05 reservoir ruling), D14 A3.4 decision (the brain's pool takes `models=`), the P4b
   carrier for long-time-constant fields, arms PURE / MIXED-R / SHUF. Sent for reviewer debate; frozen before data.
2. Code, pre-data: lazy fields + frame v2, grouped dispatch, snapshot fingerprint over the model set, ALIF / AdEx /
   Izhikevich / resonate SoA ports in their owner modules with R4 parity, the ONE assignment function (incl.
   autapse self-edges), the join row's `model` key, the reservoir binding, `make_brain(neuron_models=)`.
3. Last: zoo adapter retirement and its importer re-points (they land with the verdict, A1.B4).
Not here: the pilot and campaign (Luan's machine, after the freeze); posed_problem / g5 cells (being retired by the
steps 6-8 thread); K's landing.
