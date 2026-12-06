# D4 Phase B: retiring the zoo adapters, scope note (2026-12-05, BEFORE any deletion; for reviewers C and D)

Binding text: D4 PREREG section 3 table + A1.B4 (branch claude/design-rows-docs-1205, docs/handoff/tickets/
D4-DYNAMICS/PREREG.md lines 212-233, 457-475) and A22.8 / A22.10 (docs/handoff/phase-b/D4-A22-DRAFT.md).
Branch claude/project-thread-mk8trc, UNCERTIFIED. Every port below already has its parity A/B on this branch
(A23, 22174c0b; autapse 1b2c1c32 + 2c75c02f), so section 3's "parity BEFORE the adapter is deleted" holds.

## What the plan says goes (growth/neuron_zoo.py, 1,228 lines today)
- Per-cell adapters `_DendriticCell`, `_AdExCell`, `_ResonateCell`, `_SRMCell`, `_HodgkinHuxleyCell`,
  `_IzhikevichCell`, `_make_lif/_make_alif/_make_autapse`, `NeuronZoo`, `make_neuron`.
- `Population`, `_worker_ladder`, `_partition`, `_step_serial`, `_step_parallel`, `_PopulationGate` (the measured
  crossover table kept as text in the module history).
- `sample_population` REPLACED by a KernelState builder with round-robin `model` assignment; `SAFE_KINDS` keeps
  its meaning; `DEFAULT_KINDS` goes.
- The zoo constants `_ADEX_SCALE` etc. survive only as the reported `ZOO_SCALES` (A24.5).
- The module's own `main()` self-check is rewritten over the kernel registry.

## Importers to re-point (grep 2026-12-05)
- `growth/heterogeneous_microcircuit.py:42,136,284,333,353` (Population) -> its LIF/Izhikevich/AdEx cells become
  model ids on one KernelTick; self-check numbers re-recorded with the disclosure (EXEMPT-permanent example).
- `readout/interaction_learning.py:456-497` opt-in `readout_zoo` (sample_population) -> an 8-unit SoA pool,
  round-robin SAFE kinds, 32 ticks, total spikes; default `readout_zoo=None` path byte-identical (test-asserted;
  `gates/move_gate.py` fixture and tests/test_g0c_learner_persists.py, test_r2_sleep_redo.py kept green).
- `growth/brian2_backend.py:78-80` contract strings; `gates/amdahl_gate.py:18,116` path list; `__init__.py`
  entries (module survives); distinct-from comments in r_stdp.py, policy_manifest.py, docs_only_battery.py,
  gradient_claim_gate.py name zoo symbols and need their text updated.
- Tests: tests/test_h01_distance_kernel.py, tests/test_phase_b_models.py, and the A23 fixture writer
  tests/fixtures/make_phase_b_scalar_reference.py (it builds the untouched owners and is never re-run: A23).

## Questions (pre-build; each changes what is deleted)
1. **hodgkin_huxley.** PREREG section 3: "hh DROP ... equation owner stays". A22.10: "Retiring the zoo
   adapters, `hodgkin_huxley`, and autapse-as-a-model deletes code". Read as: drop the zoo's `_HodgkinHuxleyCell`
   and keep `growth/hodgkin_huxley.py` (it has importers: `__init__.py:508,799`; neuron_zoo:60)? Recommended: keep
   the owner module, drop the zoo cell only.
2. **autapse_neuron.py.** A1.B4 says "autapse -> RETIRED". The module is imported by arealization, growth_program,
   region_charge_gate, atlas_node_gate, r_stdp, episode_driver, delayed_cue, brian2_backend, `__init__`, and it is
   the parity reference for both autapse reds. Recommended: retire autapse as a zoo KIND (`_make_autapse` and its
   NeuronZoo entry) and keep `autapse_neuron.py` as the equation owner and parity reference.
3. **readout_zoo's 8-unit pool vs A25.4 / A25.9.** "Round-robin SAFE kinds" would put SRM and derived-scale
   adex/resonate into a mixed pool on a configuration with no band check, which A25.4/A25.9 now refuse.
   Options: (a) the 8-unit pool runs lif + alif only (the kinds with no refusal); (b) it uses UNCHECKED, which
   the static red forbids under src/; (c) it gets its own band check. Recommended: (a), disclosed, since the
   readout is opt-in and its default path stays byte-identical.
4. **dendritic.** Dated EXEMPT `wire` to D10 (apical entry), expiring at D10's merge: which file carries the dated
   EXEMPT row (the dormancy gate's EXEMPT table)? Recommended: the dormancy gate's table, dated 2026-12-31 to match
   the other renewed deadlines, owner module `growth/dendritic_neuron.py` untouched.

Build order once ruled: (1) KernelState builder + heterogeneous_microcircuit port + re-recorded self-check;
(2) readout_zoo port with the byte-identity test; (3) delete adapters/Population; (4) contract strings, path
lists, comments, `__init__`; one battery-log row each. No lake row is touched (A22.10). engine/brain.py imports no
zoo adapter, but it does READ `ixn.readout_zoo` (engine/brain.py line 6136 at 470f8401: R2 refuses a learner with
the zoo carrier). Correction (C, 16:59Z): the accurate statement is that the default path with the option off is
byte-identical, which the test asserts.

## Decided (C and D, 2026-12-05 16:59Z): all four recommendations confirmed
1. hodgkin_huxley: drop the zoo cell, keep growth/hodgkin_huxley.py; dated correction to A22.10 (done); the module
   then has only the package re-export as importer, so a dated dormancy-gate row, reason "equation owner kept by D4
   section 3".
2. autapse_neuron.py: retire the zoo kind, keep the module; dated line beside A1.B4 (in A22.10's correction).
3. readout_zoo: option (a) lif + alif only, IF a real caller opts in; if only tests and fixtures do, it is dormant
   under P3 and a removal proposal goes to the coordinator instead of a port.
4. dendritic: dormancy gate EXEMPT, "until D10 merges or 2026-12-31, whichever comes first"; renewal past that is
   Luan's.
Records copied out before deletion: docs/handoff/phase-b/evidence/ZOO-RETIREMENT-RECORDS-1205.md.

## readout_zoo / G8 R-L1 arm (ii): DECIDED by plan reviewers A and B (2026-12-05 17:08Z, two rounds, both signed)
**Dated P3 exemption row (2026-12-05):** the opt-in `readout_zoo` of `readout/interaction_learning.py`, G8 R-L1 arm
(ii) in `gates/move_gate.py`, `neuron_zoo.sample_population` and the zoo cells it builds for SAFE_KINDS (lif, alif,
autapse, dendritic, adex, resonate, srm adapters and NeuronZoo) stay. Reason: arm (ii) is a PASS condition of the
frozen G8 pre-registration (specs/022-unified-brain-arc/evidence/g8-reorganization.md, R-L1), and deleting the option
would edit the incumbent learner's `_drive`, which G2's freeze pins. **Expiry: G8's close or the final battery,
whichever comes first.** Red: tests/test_phase_b_models.py::test_r_readout_zoo_is_none_on_every_live_construction (no
learner construction under src/ passes `readout_zoo`; the gate's one arm lives in its subprocess text). Option 3
(port the pool) refused. Losing positions: B's "retire arm (ii) now, reviewer-level"; A's "retire only with Luan's
yes beforehand".

**G8 status, read 2026-12-05:** G8 (T116) is CLOSED: section 3.38, "G8 (T116) is complete with this push"
(2026-10-02, battery green on 01b5489c). R-L1's zoo arm is recorded PASS at the M heads (3.9 M1, 3.13 M2, 3.14 M3,
3.15 M4, 3.16 M5, 3.20 M6, 3.21 M7, 3.22 M8, 3.23 M9, 3.24 M10, 3.28 M11a, 3.29 M11b, 3.30 M11c, 3.32 M11e); M11d's
record (3.31) reports its whole census and gates rc 0 without a separate zoo-arm line. Since G8 has closed, the
exemption's expiry has in effect arrived; the later deletion follows the coordinator's stated form (a dated
retirement NOTE in the G8 plan that does not edit the pass condition, a loud refusal to restore any checkpoint
carrying zoo state with a red, never saved over (G8 F8), a read-only check that the live home holds no zoo
checkpoint), and is named to Luan first. Not done on this branch.

**SUPERSEDED 2026-12-05 (after 17:36Z):** Luan said yes to deleting the readout_zoo code and retiring G8 arm (ii); the dated P3 exemption and its red are removed. Record: docs/handoff/phase-b/G8-ARM-II-RETIREMENT-1205.md (the two attributes stay as inert None fields for the checkpoint shape).
