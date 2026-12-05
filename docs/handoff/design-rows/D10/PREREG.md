# D10 PREREG: apical-compartment entry for the readout's return signal

Row D10 (D-352, design-study idea 10), owner lane g5-builder-2. Worktree `D:\AI-project\lanes\b2-d10-1106`
(branch `claude/b2-d10-1106`, off int3 `2f5a9c22`). PHASE 1 only: no source edited, nothing run. sha owed.
Provenance of the idea: BrainCog `ThreeCompNode` (basal/apical/soma), **inferred, not tested in BrainCog**; cited as
provenance only. The mechanism stands on this tree's own `growth/dendritic_neuron.py` asserts (lines 171-185:
apical isolation, supralinear coincidence) plus the reds below. Orchestrator: "idea 10 is inferred and its red decides it".

## 0. Engine part served (D-353: "SNDL engine is the entire project")

1. **Engine part:** the engine's RETURN PATH (P4d: "READOUT NEURONS ... return to the brain"; "named brain neurons
   consume the readout's return, and their own output changes when it is neutered"), i.e. G5 connection 6, the
   `GrownReturnPort` projection from the Part D readout into the admitted born units of the posing problem.
2. **How the engine's outcome changes if D10 succeeds:** today the return is ADDED to a grown unit's drive, so a return
   arrival alone can fire a unit the brain's own feed-forward evidence left silent (it can overwrite the brain). With
   apical entry the return only GAINS units that already carry feed-forward (basal) evidence for the current stimulus:
   the return sharpens the brain's answer where the brain has evidence and cannot inject an answer where it has none.
   **Engine-level quantities:** (E2) the P4d primary endpoint already registered at
   `specs/022-unified-brain-arc/evidence/g5-readout-variants.md:656` -- held-out accuracy of the brain's own next answer
   on the posed problem, as the intact-minus-return-neutered gap (the return path's charge); (E1) the off-target flip
   rate -- fraction of held-out queries NOT of the posed problem whose brain answer changes intact vs return-neutered.
   D10 succeeds at engine level only if E1 drops at matched return weights while E2's gap is non-inferior.

## 1. Injection site replaced, existence, P2 plan

**Known positive first.** Grep for `def make_brain` fired (`engine/brain.py:6455`, `sensorimotor/trained_brain.py:96`);
grep for `class GrownReturnPort` fired (`growth/grown_code.py:236`). The detector works.

**The return path today (traced, file:function:line):**
- `readout/posed_problem.py:PosedActor._effect` 639-654 asks `GrownReturnPort.context` for afferents and passes them
  to `grown_code.latencies` and `grown_code.segment_psp`; `PosedActor._effect` 711-723 writes new arrivals via
  `GrownReturnPort.apply` (canonical R-STDP, `GRADIENT_CLAIM` LOCAL).
- `readout/posed_problem.py:actor_context` 854-867 publishes the same afferents to the Brain chat52 learner
  (`engine/brain.py:_g9_publish_context` 5521), consumed by `posed_problem.py:_chat_context` 895+.
- `growth/grown_code.py:GrownReturnPort.context` 353-366 builds `{unit_id: [(arrival - start, weight)]}` from the
  persisted `pending` queue and `weights`; neutered -> empty lists.
- **THE injection site (single, all consumers converge on it): `growth/grown_code.py:_drive` line 78**
  `return base + sum(w * _psp(t - arrival, tau) for arrival, w in afferents.get(unit.unit_id, ()))`
  -- additive. Called by `latency` (84) and `column_latencies` (110).
- Entry points: `engine/brain.py:learn_part_d_episode` 5722, `read_part_d_episode` 5737, `bind_part_d_reader` 5716;
  `growth/growth_loop.py` 830/1028/1040.

**Existing port-charge check to reuse (P2, no second checker):**
`tests/test_g9_posed_actor.py::test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not` (437)
-- neuter the return -> the brain's own `route_text` answer changes; untrained-weight and random-routing controls.
Also `instruments/port_charge_probe.py` (`replay_twice`, `record_attribution`) for attribution records.
**DISCLOSED CONSEQUENCE (load-bearing):** that test's fixture has ZERO basal drive inside the window (window =
`ranks[index]+1`, query rank `future[index] > ranks[index]`, `_psp(dt<=0)=0`), so its positive is the return ALONE
firing a silent unit. Apical isolation forbids exactly that. Under D10 its intact answer must equal baseline. The test
is therefore not a regression floor for D10; it becomes red R1's real-brain instance (expected flip), and a sibling
(R2) carries the port-charge positive with sub-threshold basal drive. Changing a passing test's expectation is a
reviewer decision (open question Q1), never done silently.

**Existing compartment models (graph-exists + grep):**
- `node graph-exists.js "apical dendrite compartment receives top-down feedback"` -> NO LEXICAL MATCH (UNKNOWN, not
  absence); paraphrase "two-compartment neuron apical basal soma coupling" -> `growth/dendritic_neuron.py`
  (`DendriticNeuron`) and `growth/neuron_zoo.py:94` (`_DendriticCell`, apical held at 0). Grep `apical|dendrit|compartment`
  over src confirms these two plus doc mentions only (`readout/predictive_coding.py:49`, `faculties/microcircuit.py`
  granule dendrites = a different job). Paraphrase "readout return injected into grown brain neurons" returned
  `brain.py:_update_access` and `readout/growable_readout.py`: lexical false hits (the instrument MISSED
  `GrownReturnPort`; source inspection settles it).
- `DendriticNeuron` is reachable only via `neuron_zoo` (its sole importer), which D-351 measured NOT IMPORTED in the
  live brain. Zero live callers.

**P2 plan: MERGE, porting the unique capability first.**
- `DendriticNeuron`'s unique capabilities: (i) apical isolation (apical alone never fires the soma), (ii) coincidence
  amplification (apical + basal beats basal alone). Both are ported into the ONE live apical entry in `grown_code`.
- Not portable, disclosed: its STATEFUL BAC plateau (`bp_bump`, `plateau_dur`, `plateau_boost`, V_a carried across
  steps). A grown unit is a STATELESS single first-crossing (module docstring lines 9, 23-27, pre-registered so the
  certificate's lift recomputes it); a backpropagated bump after the first spike has no downstream effect. Adopting
  `DendriticNeuron` wholesale (option b) is EXCLUDED: it changes the unit kind of every grown unit, adds membrane
  state outside the persisted port state, and breaks the pure-function lift contract.
- After D10 lands: the additive term at `_drive:78` is retired (replaced, not kept beside); `DendriticNeuron` and
  `_DendriticCell` are retired (zero live callers, capability ported). `_DendriticCell` lives in `neuron_zoo`, which
  D4 (builder-1) is retiring: who deletes it is open question Q2. Exactly one apical mechanism survives.
- **"Deleted" means precisely:** if D10's red does not fire, the APICAL IMPLEMENTATION is deleted (R1 at once; R2/E1
  after the one 10x re-test, section 4) and `_drive:78` stays additive exactly as today. The return path itself is owner-drawn (P4d 599) and is never deleted on a null.

## 2. Mechanism

Option (a), stateless apical term. For grown unit j at integer step t, stimulus ranks r:
- Basal drive (unchanged): `B_j(t) = sum_i w_in[i] * psp(t - r_i, tau)` (existing `base`).
- Apical potential: `A_j(t) = sum_k w_k * psp(t - arrival_k, tau)` over the return afferents of j, in the persisted
  `pending` order. This is the SAME quantity line 78 adds today, now held in a separate compartment.
- Soma coupling (gating, multiplicative): `D_j(t) = B_j(t) * (1 + tanh(A_j(t) / theta_j))`; the unit fires at the
  first t in 1..window with `D_j(t) >= theta_j` (unchanged crossing rule). `column_latencies` uses the same `_drive`.
- **What makes it different from additive:** `B_j = 0 => D_j = 0` for every A (isolation: the return cannot fire a
  unit the brain's own evidence left silent; additive can). Excitatory return gains basal drive up to 2x
  (amplification); inhibitory return (A<0) shunts it toward 0 (divisive), whereas additive subtracts.
  `A = 0 => D = B`, byte-identical to today for every unit with no pending return (neutered, empty port, pre-growth).
- **Constants and P1 basis (no new constant):**
  - `theta_j`: the unit's own born threshold (immutable birth row), so `A/theta` is dimensionless.
  - `tau`: the learner's existing kernel tau already used by line 78 (no `tau_a`; DendriticNeuron's `tau_a=15` is NOT
    borrowed).
  - `1 + tanh(.)` in [0, 2]: P1 case (a), a fixed point on a normalized output (identity at 0, bounded gain). No
    `ca_thresh`, `bp_bump`, `plateau_boost`, `plateau_dur` borrowed.
- **Determinism and state:** no new state. A is a pure function of persisted `GrownReturnPort` state (`pending`,
  `weights`) plus the immutable unit; `state_dict`, `grown_version` crc, snapshot/restore and replay are unchanged.
  Summation is an ordered Python sum over a persisted list (no scatter-add, no sparse float accumulation, same as the
  current line 78). `math.tanh` joins the already-used `math.exp` (same libm determinism standing).
- Learning untouched: `GrownReturnPort.apply` still sees context-aware first crossings; `GRADIENT_CLAIM` unchanged
  (LOCAL, canonical R-STDP); no weight transport.
- **Disclosed mechanism consequence (P8 item 4):** `GrownReturnPort.apply` sets `post[k]` only when the target fires
  (`grown_code.py:449-450`) and eligibility needs a post. Under isolation the return therefore LEARNS only onto targets
  the brain's own drive fires on that episode (the return cannot bootstrap a silent target). This bounds what E1/E2
  can show and is why R2 teaches with supra-threshold basal.
- **Disclosed gain-scale caveat:** in test 437's fixtures `theta ~ 5e-18` and the first R-STDP update ~1e-17, so
  `A/theta ~ 2`, `tanh ~ 0.96`: the gate acts as a ~2x step, not graded. Before claiming graded amplification, read
  the range of `theta` from actual birth rows in the P3 throwaway run and report it.

## 3. P3 runtime-use check (D-351 method, adapted to an EVENT path)

The return path runs on posed teach/read events, not on `tick()`; a tick-only profile reads zero on a live path.
- Throwaway `NORD_HOME` scratch dir, `.venv-lake`, PYTHONPATH = worktree src with `print(pkg.__file__)` checked;
  `make_brain(seed=0)`; 800 `tick()` calls; then bind one posed problem and run one `learn_part_d_episode` (5722) and
  one `read_part_d_episode` (5737) through the brain (fixture from `tests/test_g9_posed_actor.py::_bind/_teach`).
- sys/threading profiler counts calls into `grown_code._drive`, the new apical helper, and `GrownReturnPort.context`.
- **Known positives:** `reservoir/criticality_regulator.py` calls counted (D-351's), AND `GrownReturnPort.context`
  counted after the teach. Zero on `_drive`/apical after a teach = instrument fault, not a finding.
- Charge (not reachability): R2's neuter-A/B on the live brain is the charge evidence.

## 4. P8

**Reds (deterministic, constructed, one-shot):**
- **R1 isolation red (the discriminating red, decides the row):** unit with `B_j(t)=0` over its whole window, one
  return arrival whose weight makes the CURRENT additive code cross. Additive: latency not None. Apical: latency None,
  and the brain's own answer equals baseline (real-brain instance: test 437's fixture, Q1). **If the apical
  implementation lets the return alone fire the unit, the apical implementation is deleted.**
- **R2 port-charge positive under apical (P4d, reuses test 437's harness):** unit with sub-threshold basal
  (`theta/2 <= max_t B_j < theta` inside the window), learned positive return -> intact crosses, neutered does not;
  the brain's own `route_text` answer changes intact vs neutered; untrained-weight and random-routing controls do not
  change it. **Fixture, explicit:** TEACH episodes carry SUPRA-threshold basal (the unit fires at `r+1`, the return
  arrives, anticausal eligibility, reward moves weights -- exactly as in test 437); only the PROBE query has
  `theta/2 <= max_t B_j < theta`. **Disposition if R2 does not fire** (neutering changes no brain-neuron output under
  apical): not weakened. The apical implementation leaves the live path at once (`_drive:78` additive restored),
  NULL-RECORD written, `scale-retest` exemption dated, ONE re-test at >= 10x return targets; a second null deletes it
  (P8 amendment items 2-3; DESIGN-ROWS-1106.md:24 "deleted, not weakened. A null names its scale"). R1 is different
  and stronger: an implementation whose return alone fires a unit fails its own defining property, so it is deleted
  without re-test (P8 item 1 / F11; R4 is the check that argument owes).
- **R3 planted disconnected apical path:** monkeypatch so A is computed but `D = B` (gain forced to 1), and a second
  plant where afferents reach the apical helper but `_drive` reads an empty dict. R2 must go red on both. If R2 stays
  green on a plant, the instrument is blind and no verdict counts.
- **R4 additive-ignores-isolation control:** the same R1 fixture on the unmodified additive code must fire (proves R1
  can discriminate; a fixture where neither fires is void).

**Non-method control:** the current additive injection (`_drive:78` as at `2f5a9c22`) with the IDENTICAL learned
`GrownReturnPort` state (same `weights`, same `pending` arrivals) -- matched return magnitude by construction. A second
arm scales additive weights so mean |Delta drive| at crossing equals apical's (matched effect), reported beside.
**How the control runs once `_drive:78` is retired:** a build at base `2f5a9c22` in its own throwaway worktree, same
seeds, same problems, same home recipe (two builds). No additive helper is kept in `src/` (no flag-parked path).

**"Better", not merely "different" (pre-registered endpoints, dev split only, throwaway homes):**
- E1 primary: off-target flip rate (section 0). Claim: apical lower than additive by >= 0.05 absolute (rate in [0,1],
  P1 case (a)).
- E2 co-primary non-inferiority: held-out posed accuracy gap (intact minus neutered); apical >= additive - 0.02.
- Holm across E1/E2. Apical is "better" only if both pass; E1 passes but E2 fails = "different, not better" -> revert.
- Measured harm (E2 past its margin in the harm direction) -> deleted without re-test (P8 amendment item 4).

**Null scale:** NULL-RECORD on every null (units acted on, ticks, seeds, mde, re-test state). Axis = **units** (return
targets carrying sub-threshold basal drive): a capacity-shaped mechanism. A comparative null (E1) is not a deletion:
apical leaves the live path (additive restored), `scale-retest` exemption dated, ONE re-test at >= 10x targets; a
second null deletes. R2 takes the same route; R1 deletes without re-test (above).

## 5. Sample size (P1)

- R1-R4: deterministic constructed fixtures; no seeds, no SD. One-shot reason: pure functions of fixed inputs.
- E1/E2: **no measured SD exists** for either. Named pilot: 8 seeds on dev problems from `instruments/taught_problems`,
  paired apical vs additive, used ONLY to measure the paired SD (pilot data excluded from the confirmatory reading).
  Then fixed-sample n for power .8, one-sided alpha .05 Holm-split (.025 first), effect 0.05 (E1) / margin 0.02 (E2).
- Sequential: 3 looks at n/3, 2n/3, cap; Lan-DeMets O'Brien-Fleming spending; non-binding futility only at a look
  whose mde <= claimed effect; cap = n x the design's inflation factor (from the simulation). Simulation guard before
  the campaign: planted null keeps FPR, planted 0.05 effect crosses with power .8. Underpowered = INCONCLUSIVE.

## 6. TDD, tests first (each must be seen RED before the implementation)

1. `tests/test_grown_code_apical.py::test_apical_alone_never_fires` -- R1; red on current additive code.
2. `::test_additive_fires_on_isolation_fixture` -- R4 (green on current code; becomes the archived control arm).
3. `::test_zero_apical_is_byte_identical` -- A=0 => latencies/segment_psp equal to the pre-change values on recorded
   fixtures; red if the gate perturbs the no-return path.
4. `::test_apical_gains_subthreshold_basal` -- R2 at unit level; red on a gate that never amplifies.
5. `::test_inhibitory_return_shunts` -- fixture `B > 0` crossing alone; A<0 delays/blocks it; red on additive-sign
   bugs. (`B < 0` proves nothing: no crossing either way.)
6. `::test_planted_disconnected_apical_is_caught` -- R3 (both plants); red means the instrument is blind.
7. `::test_column_latencies_uses_apical` -- `column_latencies` path also isolated; red if only `latency` changed.
8. `tests/test_g9_posed_actor.py` sibling `test_apical_return_changes_brains_own_next_answer...` -- R2 in the real
   brain with the existing untrained/random controls; and the 437 expectation change (Q1).
9. Restart/replay: existing `test_posed_checkpoint_and_pending_event_survive_real_restart` must stay green unchanged.

## 7. Raising-ambition record (self-applied)

- Axis: Depth (the task is a mechanism the user wants done excellently).
- Rungs: (1) implement the gated entry and its port-charge red; (2) adversarially reproduce the belief "apical entry
  beats additive" on the brain's own posed problems against the matched additive control with a selectivity endpoint
  (E1/E2); (3) new knowledge: show apical gating predicts lower interference on problems never posed during growth
  and at 10x return targets.
- **Pick: rung 2.** Rung above (3) excluded by P1 amendment item 1 (no confirmatory campaign before a measured SD)
  and P8 amendment item 2 (a scale claim is one pre-registered re-test, not a first-run design); it becomes the 10x
  re-test if E1 nulls.
- Outside judge: R1-R4 pytest reds (deterministic), the live-brain neuter-A/B (R2), and the E1/E2 campaign on
  held-out dev queries; reviewer GO + enforcer AGREE.

## 8. Expected files and blockers

- Edit: `src/snn_data_lake/growth/grown_code.py` (`_drive` + one pure apical helper; docstring contract updated).
- New: `tests/test_grown_code_apical.py`. Edit: `tests/test_g9_posed_actor.py` (sibling R2; 437 per Q1).
- Retire (after port): `src/snn_data_lake/growth/dendritic_neuron.py`, `neuron_zoo._DendriticCell` + registry key
  `"dendritic"`, `__init__.py` entries 483/795 (Q2).
- Evidence: `specs/022-unified-brain-arc/evidence/d10-apical-return.md` (NULL-/RETEST-RECORD home).
- **No kernel files:** nothing in `reservoir/kernel_state.py` or `kernel_tick.py`; no conflict with builder-1's
  kernel group. **Conflicts:** D9 (same builder-2) also edits `grown_code.py` (provenance/init) -> serial stack;
  D4 (builder-1) retires `neuron_zoo` -> `_DendriticCell` ownership (Q2). No brainstem envelope file on the path.

## Open questions (orchestrator / reviewer)

- Q1: Approve re-classifying test 437 (return-alone positive) as R1's real-brain instance under D10, with R2 as the new
  port-charge positive? Without it D10 cannot land without a red test.
- Q2: Who retires `_DendriticCell`: D4 (with neuron_zoo) or D10?
- Q3 (confirm only): R1 failure deletes without re-test (F11); R2 or E1 null -> off live path + ONE 10x re-test, second
  null deletes (P8 amendment items 2-3).
- Q4: E1 claim 0.05 and E2 margin 0.02 are stated, not derived from a prior SD; accept, or set after the pilot?

## Amendment A1 (2026-11-06, g5-builder-2 D10 agent; reviewer-4 #8611 + D-362; before any code or data)

Append-only. The prefix above is byte-for-byte the reviewed file (19,026 B, sha256 6911299310b2...). Where A1
conflicts with the prefix, A1 governs. Sources read verbatim: board msg 00008611 body; DELEGATED-DECISIONS-1028.md
D-362. No code edited, nothing run.

### A1.B1 theta > 0 (reviewer-4 B1): CANNOT be proven from the birth code -> refusal + red test
- Read-only trace: every `GrownUnit` construction takes its threshold from a caller or a row with no sign check
  (`growth/growth_loop.py:392` `trace_train` threshold argument; `growth/batch_reconciler.py:56-63` `row["threshold"]`;
  `readout/posed_problem.py:430-440` `units_from_rows` `r["threshold"]`), and `grown_code.py:_check_unit:181` requires
  only FINITE. Constructed arms (`population_origin != "born"`) pass caller thresholds. So `theta > 0` is not an
  invariant of the tree today.
- **Refusal:** `GrownReturnPort.__init__` and `validate_population` refuse any return TARGET with `threshold <= 0`
  (`_return_need(..., "apical entry requires a positive target threshold")`), and the pure apical helper refuses
  `theta <= 0` itself (defence in depth: the chat52 path `_chat_context` builds units from rows without the port).
  Scope is return targets only; `_check_unit` (all admissions) is NOT changed (smaller blast radius; a global change
  would be its own row).
- **Red test (written first, seen red on the unrefused code):**
  `test_grown_code_apical.py::test_nonpositive_target_threshold_refused` -- theta in {0.0, -1e-18, -1.0}: port
  construction raises and the helper raises; a demonstration arm shows that without the refusal theta < 0 with B = 0
  would fire (D = 0 >= theta), so the red is reachable.
- With theta > 0 enforced, `B = 0 => D = 0 < theta` holds for every return target: isolation is a property of the
  code, not of the fixtures.

### A1.B2 matched-state control (reviewer-4 B2): TRANSPLANT; the prefix's two claims are separated
- The prefix (section 4) claimed both "IDENTICAL learned state by construction" and "a 2f5a9c22 build, same seeds".
  They contradict: each arm's `apply()` learns from its own first crossings. Corrected design:
  - **C-matched (THE non-method control for E1/E2):** the apical arm trains. At each look its actor state
    (`GrownReturnPort.state_dict()`: weights, eligibility, pre, post, pending, clock; plus reader state, units, feed,
    factory) is serialized and loaded via `load_state_dict` into the same actor on the 2f5a9c22 additive build (same
    schema: D10 adds no state). Both arms are then evaluated READ-ONLY (read episodes, `learn=False`) on identical
    held-out queries; only the drive coupling differs. A byte-equality assert on both `state_dict()`s precedes each
    eval; a mismatch voids the look.
  - **C-own (secondary, reported beside, NO matched claim):** the additive build trained on its own trajectory, same
    seeds/problems. It answers "does the training trajectory differ", not "does the coupling differ".
- The prefix's matched-effect arm (scaled additive weights) stays secondary.

### A1.B3 assay sensitivity (reviewer-4 B3): an E2 floor AND the gain=1 plant as a campaign arm that must fail
- **E2 floor (co-primary, tested):** apical intact-minus-neutered held-out posed accuracy gap > 0, one-sided. Apical is
  "better" only if E1 passes, E2 non-inferiority passes, AND the E2 floor passes.
- **Plant arm P0 (assay positive control, run in the campaign):** the R3 plant (A computed, gain forced to 1, the
  return does nothing) runs as a third arm on the same transplanted states. **It must FAIL the E2 floor** (intact ==
  neutered, gap 0 by construction). If P0 passes the composite criterion the assay is blind: the campaign is VOID,
  not a null, and no apical verdict is read.
- **Off-target ACCURACY delta reported beside the flip rate** for every arm (off-target held-out accuracy intact minus
  neutered; a flip is not an error, a flip can fix a wrong answer). Pre-registered secondary with a harm bar: apical's
  off-target accuracy delta below C-matched's by more than 0.02 is a measured harm.

### A1.B4 null disposition vs P4d :599 (reviewer-4 B4): the owner decides; no auto-delete
- `docs/POLICIES.md:599`, verbatim: "A measured null never deletes an owner-drawn part (the two networks, the
  reservoir, the return path): its implementation is reverted, it is not claimed, and the owner decides on the
  evidence;". P8 amendment item 4 (:974), verbatim: "Owner-drawn P4d parts are never deleted on a null; they still get
  a NULL-RECORD."
- **Corrected disposition (supersedes every prefix line saying "a second null deletes it" / "deleted"):**
  - **R1 failing** (the return alone fires a unit under the apical build) is a TDD red: the apical change **does not
    land**. Nothing is deleted because nothing merged; `_drive:78` stays additive.
  - **R2 not firing, or an E1/E2 null after landing:** the apical implementation is **reverted** (additive `_drive:78`
    restored in its own commit, gate green), **not claimed**, a NULL-RECORD is written (units = return targets with
    max basal in [theta/2, theta), ticks, seeds, mde), and **the owner decides on the evidence**, including whether
    the one 10x re-test (axis: return targets) runs. No automatic deletion at any count.
  - A measured harm (E2 non-inferiority or the off-target accuracy bar crossed) is likewise reverted and reported to
    the owner, not auto-deleted, because it rides the owner-drawn return path.
- This section answers the prefix's Q3.

### A1.T Test 437 plan (D-362: "NO to flipping test 437 as-is")
- **Can the apical design keep 437 passing as written? NO -- impossible.** 437's query has zero basal drive inside
  the window (`tests/test_g9_posed_actor.py:454-459`: `window = ranks[index]+1`, query `future[index] > ranks[index]`,
  `_psp(dt<=0) = 0`) and its assert (`:488`) needs `intact == target`, i.e. the return alone firing a silent unit.
  Apical isolation (`B = 0 => D = 0 < theta`, theta > 0 by A1.B1) forbids exactly that. A design that keeps 437 green
  is not apical entry.
- **Therefore: replace in the SAME commit, and only after g5-reviewer-4 AND the enforcer accept the replacement first:**
  1. New live-brain positive `test_apical_return_changes_brains_own_next_answer_untrained_and_random_do_not` through
     the real Brain (`_private_brain`, `_bind`, `_teach`, `brain._g9_publish_context`, `route_text`): teach episodes
     at supra-threshold basal (the unit fires, the return learns; `max(actor.port.weights) > 0` asserted); probe query
     at `theta/2 <= max_t B < theta`; asserts `intact == target and neutered == baseline`.
  2. **Equal-or-stronger:** keeps BOTH of 437's controls in the same form -- untrained (zero-weight arrivals,
     `:508-513`) and equal-count random routing to the inhibitory zero-output unit (`:516-528`), each must leave the
     answer at baseline -- and ADDS (a) the isolation probe (the same learned state on 437's zero-basal query leaves
     the answer at baseline) and (b) the gain=1 plant red.
  3. **Seen RED on the gain=1 plant first** (intact == neutered == baseline), recorded in the evidence file before the
     green run.
  4. 437's old expectation (return alone flips the answer) is **archived as R4**, pinned to the 2f5a9c22 additive
     build (run in the control worktree) and recorded with its result, so the additive path's live positive stays
     on record.
- If reviewer-4 or the enforcer does not accept the replacement, D10 does not land and 437 stays as written.

### A1.Q4 Effect sizes fixed now, sample-size rule, multiplicity
- **E1 claim 0.05 (absolute off-target flip-rate reduction), fixed now.** Engine reason: the return path exists for
  the posed problem; 1 in 20 of the brain's answers on unposed problems changed by it is the smallest interference cut
  worth replacing the mechanism of an owner-drawn port.
- **E2 non-inferiority margin 0.02, fixed now.** Engine reason: the return path's job is the posed answer (P4d port
  charge); apical may cost at most 1 in 50 held-out posed answers, well under the 0.05 interference it must remove.
- **E2 floor:** gap > 0 (A1.B3).
- **n:** fixed-sample n per endpoint from the pilot's paired SD taken at its **upper one-sided 80% confidence bound**,
  `sd_u = sd * sqrt((k-1) / chi2_{0.20; k-1})` (k = pilot seeds; chi2 lower 20% quantile), power .8; n = max over
  endpoints; cap = n x the O'Brien-Fleming 3-look inflation factor from the simulation. Pilot data excluded.
- **Holm x Lan-DeMets rule:** E1 (superiority) and E2 (non-inferiority) each start at one-sided alpha .025 with
  their own Lan-DeMets O'Brien-Fleming spending function over 3 looks (n/3, 2n/3, cap). If one rejects at any look,
  its .025 is recycled to the other (graphical Holm, Maurer & Bretz 2013): the other's remaining boundaries are
  recomputed from the full .05 spending function, crediting alpha already spent. The E2 floor is asserted at E2's
  boundary inside E2's family (no extra alpha; it binds only when additive's own gap <= 0.02). Simulated before the
  campaign: planted null keeps family-wise .05; planted claimed effects cross with power .8.

### A1.N Non-blocking notes
- **Retire / distinct-from list extended (P2):** `growth/brian2_backend.py:67-73` `CUSTOM_KERNELS` names
  `"snn_data_lake.growth.dendritic_neuron::DendriticNeuron"` (iterated :698, counted :713), read by
  `gates/move_gate.py:579/701`; retiring DendriticNeuron must drop that entry and re-point move_gate in the same
  commit. Distinct-from notes naming dendritic_neuron to update: `instruments/memory_diagnostic.py:260`,
  `growth/neurogenesis_engine.py:123`, `faculties/spiking_jepa.py:1387`, `readout/predictive_coding.py:49`.
  Q2 is deferred to builder-1 (D4); until settled, the DendriticNeuron/_DendriticCell retirement is NOT in D10's
  commit (D10 lands the apical entry; the retirement follows the owner of neuron_zoo). Disclosed: until then two
  apical-shaped code paths exist (one live, one instrument-only).
- **A/theta scale:** R-STDP never sees theta, so the gate may saturate (~2x) or sit at ~1. The P3 throwaway run and
  the pilot report (i) theta over actual return targets, (ii) A/theta at crossing, (iii) **the live share of probe
  queries with at least one return target whose max basal drive lies in [theta/2, theta)**. If (iii) is 0 in the
  pilot, E1/E2 cannot discriminate: the campaign is not run and the owner is told (a stated structural argument that
  owes its count).
- **Column E/I coupling disclosed:** `column_latencies` (`grown_code.py:111-118`) adds `+gamma*theta*psp` (E->I) and
  `-gamma*theta*psp` (I->E) AFTER `_drive`, so in COL arms those terms stay additive on top of the apical-gated drive.
  Isolation still holds with respect to the RETURN (an E unit with B = 0 has D = 0 minus inhibition); an I unit can
  still fire from its E partners' spikes, which is the brain's own circuit, not the return. Test 7 asserts both.
- **Also cited (reviewer-4):** `readout/posed_problem.py:952/972` as further consumers converging on the same site.

### A1.PM Pre-mortem (assume D10 failed; why)
1. No live return target ever sits in [theta/2, theta): apical is inert on real queries (A1.N (iii) catches it).
2. The gate saturates (A/theta >> 1): apical is a fixed 2x step (reported, A1.N (ii)).
3. Isolation starves learning: targets the brain does not fire never learn a return, so the port charge shrinks
   (E2 floor and non-inferiority catch it; reverted; owner decides).
4. Transplanted state fails to load on the additive build (schema drift from D9's concurrent grown_code edit): the
   per-look byte-equality assert voids the look; D9/D10 stack serially.
5. The 437 replacement is rejected: D10 does not land (A1.T).
6. libm `tanh` differs across machines: replay byte-equality catches it; all runs pin one machine.

## Amendment A2 (2026-11-06, D10 agent; reviewer-4 #8660; before any code or data)

Append-only. The prefix (prefix + A1) is byte-for-byte 30,962 B, sha256 31053093b2e1... Where A2 conflicts with
anything above, A2 governs. Source read verbatim: board msg 00008660 body. No code edited, nothing run. Every item
below is a BINDING commitment; the 437 replacement additionally needs the enforcer's acceptance before it lands.

### A2.C1 theta > 0 refusal scope (supersedes A1.B1's placement)
- **Refuse at context build, never per step.** The theta > 0 check is a `_need` at (a) `readout/posed_problem.py:
  _chat_context` (895+; every chat52 unit is a return target there) before any unit is used, and (b) the return-target
  binding (`GrownReturnPort.__init__` and `validate_population`). A refusal there happens before `route_text`
  computes any latency, so no live answer can crash midway.
- The raise inside the pure apical helper stays only as a **never-firing backstop** (unreachable when (a)/(b) hold);
  a test asserts the context-build refusal fires first, so the backstop is never the path a refusal takes.
- **The apical helper is skipped when `afferents is None`** (batch, `column_batch`, plain `latency`/`segment_psp`
  calls without a return): `_drive` returns `base` exactly as today. Test
  `test_grown_code_apical.py::test_no_afferents_path_byte_identical` asserts byte-identical latencies, segment_psp
  and column_latencies on recorded fixtures with `afferents=None`, including a theta <= 0 unit (no refusal there,
  because no return is involved).
- Reviewer-4 (subagent-read): no live unit has theta <= 0 today (construction sites use 1.0; 437 uses 5e-18), so the
  refusal regresses no real unit.

### A2.B4 R2 not firing blocks landing (supersedes A1.B4's R2 bullet)
- **R2 not firing is a TDD red that blocks landing**, the same as R1: the apical change does not land, nothing is
  reverted because nothing merged. The revert-plus-owner-decision route of A1.B4 applies only to E1/E2 nulls or
  harms found AFTER landing.

### A2.Q4 E1 null hypothesis, written out
- **E1:** H0: (additive off-target flip rate - apical off-target flip rate) <= 0; H1: > 0. One-sided; power sized for
  the claimed 0.05. **E2 non-inferiority:** H0: (apical gap - additive gap) <= -0.02. SD bound factor
  `sqrt((k-1)/chi2_{0.20; k-1})` is ~1.57 at k = 8 (reviewer-4's figure), applied to the pilot SD.

### A2.B2 transplant conditions
- **Byte-equality asserted BEFORE and AFTER each read-only eval** on both arms' `state_dict()` (read episodes with
  `learn=False` must change nothing); a mismatch after eval voids the look.
- **The transplant is one-way** (weights learned under apical). The **reverse arm** (additive-trained state on the
  2f5a9c22 build transplanted into the apical build, evaluated read-only) is reported beside C-matched.
- **The matched claim is scoped to the apical-trained state**: "at apical-trained return weights, apical coupling
  gives fewer off-target flips than additive coupling". No claim about additive-trained states beyond the reverse
  arm's report.

### A2.B3 floor statistic, harm bar, plant disclosure
- **E2 floor statistic:** per seed, gap = intact minus return-neutered held-out posed accuracy of the apical arm; a
  one-sided paired t statistic of the mean gap against 0, compared at each look with E2's Lan-DeMets O'Brien-Fleming
  group-sequential critical value (the same boundary as E2 non-inferiority, A1.Q4). Floor passes only if it crosses.
- **Off-target accuracy harm bar (0.02):** applies to the **point estimate** of (C-matched off-target accuracy delta
  minus apical off-target accuracy delta); harm is declared when the point estimate exceeds 0.02 AND its one-sided
  95% lower confidence bound exceeds 0 (practically past the bar and statistically worse). Reported at every look.
- **Disclosure:** the gain=1 plant arm (P0) proves the floor CAN fail (its gap is 0 by construction). It does not
  prove the assay is sensitive to a real small effect; sensitivity rests on the pre-campaign simulation guard
  (planted claimed effects cross with power .8).

### A2.T Test 437 replacement: reviewer-4 ACCEPTED WITH CONDITIONS (enforcer acceptance still owed)
The replacement test keeps 437's fixture and brain-level observable (`_private_brain`, `_bind`, `_teach`,
`brain._g9_publish_context`, `route_text`), both controls (untrained zero-weight arrivals, `:508-513`; equal-count
random routing, `:516-528`), plus the isolation probe and the gain=1 plant red seen first (A1.T). Binding conditions:
1. **Pre-teach answer == baseline** is asserted (437 `:479`).
2. **Zero-born return weights** (`"weight": 0.0` in every routing row, 437 `:466-477`) and the **genuine `_teach`
   scalar**: no reward is assigned by the test (437 `:480-482`); `max(actor.port.weights) > 0.0` asserted after teach.
3. **`assert emitted`** kept: the learned positive rows target unit 0 (437 `:500-505`).
4. **B/theta logged at the probe and asserted in [0.5, 1)**; **A/theta logged**. Disclosed in the test docstring and
   the evidence file: theta ~5e-18 with a first R-STDP update ~1e-17 saturates tanh, so this positive shows a fixed
   ~2x step, not graded gain.
5. **437's old expectation archived as a runnable pinned R4** on a 2f5a9c22 build (the control worktree), with its
   run evidence (command, head sha, result) recorded in `specs/022-unified-brain-arc/evidence/d10-apical-return.md`.
6. **Replaced in the SAME commit**, and only after BOTH g5-reviewer-4 (given, #8660) and the enforcer accept. Without
   the enforcer's acceptance, D10 does not land and 437 stays as written.

## Amendment A3 (2026-11-06, g5-builder-2; orchestrator D-373; before any data; prefix 36592 B = fc4ce8093a31 unchanged)
- s5's pilot "dev problems from instruments/taught_problems" is replaced by an EXACT, closed list, iterated as a
  literal tuple in the harness (never by iterating tp.PROBLEMS, which D5-PRE grows 11 -> 12):
  PILOT_PROBLEMS = ("ii.xor", "ii.twin").
- Why these two: the D10 harness reuses test_g9_posed_actor.py's _bind/_teach fixture, whose posed actor binds a
  registered problem at the chat52 (52-wide, im.N_IN) return context (tests/test_g9_posed_actor.py:17 binds
  PROBLEMS["ii.xor"]); the canonical engine path accepts exactly these two (growth/growth_loop.py:667-669, "registered
  ii.xor/ii.twin problem required"). The other 9 registry ids at 2f5a9c22 (the i.<cell> delayed-cue family, c1d,
  ac1d, aii, U, U_S; taught_problems.py:164-173) are NOT used.
- The harness asserts at load: each id is in tp.PROBLEMS, and the identity check `PROBLEMS[pid] is` the object the
  fixture binds; a missing id refuses (VOID), it is never substituted. The same 2-problem list is used for the pilot
  AND the confirmatory seeds (no problem added later). Seeds, not problems, are the replication unit.

## Amendment A4 (2026-11-07 06:40 CT, builder-2; D-400/D-400-addendum/D-393 correction; before any pilot data; drafted 06:40, reviewed and appended 06:46 CT by builder-2)

Append-only; the 37,813 B above (sha256[:12] 4fc3ff89c2e9) is an exact prefix.
Where A4 conflicts with anything above, A4 governs. Rulings read verbatim: `lanes\DELEGATED-DECISIONS-1028.md`
D-393 (:917-920), D-400 (:977-994), the D-400/D-401 addendum (:1018-1022), D-405 (:1043). Source read at the D10
worktree `b2-d10-1106` (head d2d2ae16) and the control `b2-d10ctl-1106` (2f5a9c22). No code edited, nothing run,
no pilot data exists (D-404/D-405 record no D10 pilot run). pilot.py stays at adaa81fc123b until A4 is agreed;
the changes it owes are listed at the end ("pilot.py changes owed").

### A4.1 Off-target query list (answers D-400 item 1)
- **Why E1 as pinned is VOID.** For kind "ii", `Problem._items` returns `im.UV` (taught_problems.py:80) and
  `Problem._episode` reads `im.TEXTS` (:88-89) on every split, so ii.xor and ii.twin pose the SAME four texts with
  different labels. pilot.py:21/:266 ("off-target = the OTHER pilot problem's") therefore re-reads the on-target
  texts; its E1 is E2 again. Void by construction, replaced here.
- **Selection rule (stated before any output; chosen by source, never by result).** The off-target list is the one
  in-tree text family that (a) is built by the same single-turn B1 construction as (ii)'s texts (one probe turn of
  4 words, <= T_POST = 6, words at ranks by position, fillers per `delayed_cue.check_b1`, delayed_cue.py:354-358),
  (b) uses words disjoint from `im.WORDS` with 52-buckets asserted disjoint from (ii)'s by B1
  (`check_b1_all`, delayed_cue.py:393-414, `disjoint_from_other_families`), and (c) belongs to a registered problem
  this pilot never binds, poses or teaches. Applied to the families at this tree: kind "i"/"u"/"us" fail (a)
  (multi-turn delayed-cue episodes, taught_problems.py:83-85); "c1d"/"ac1d" fail (a) (combo texts,
  taught_problems.py:86-87, a different construction); "aii" alone passes: `dc.TEXTS_AII`
  (delayed_cue.py:236-243, "(ii)'s construction on disjoint words").
- **The list, literal, in `im.UV` order:**
  `OFF_TARGET_TEXTS = ("ram cup emu cod", "ram cup cod emu", "cup ram emu cod", "cup ram cod emu")`.
  Off-target episodes: each text as one probe turn, `PASSES` (= 4) passes, the same text set for every seed,
  problem, tree, state and arm.
- **Asserts at load (any failure = VOID, never substituted):**
  `OFF_TARGET_TEXTS == tuple(dc.TEXTS_AII[uv] for uv in im.UV)`;
  `set(OFF_TARGET_TEXTS) & set(im.TEXTS.values()) == set()`; `set(dc.WORDS_AII) & set(im.WORDS) == set()`;
  every on-target probe text is in `im.TEXTS.values()`.
- **Red (selfcheck, shown firing):** a planted tuple with "cat dog sun sky" appended VOIDs; a planted one-word drift
  of one literal VOIDs.
- **Scope of A3 (conflict, PREREG.md:429-430).** A3 says the other registry ids "are NOT used". A4 narrows that:
  the problem "aii" is never bound, posed, taught or read as a Problem; only its four literal texts are read as
  unposed queries. PILOT_PROBLEMS stays ("ii.xor", "ii.twin").
- **Disclosure (P8 item 4).** E1 (flip rate) needs no label. A1.B3's off-target ACCURACY delta needs one; it uses
  `dc.label_aii` (delayed_cue.py:246-248), a labelling the brain was never taught. That column therefore reads
  "agreement with an untaught separable labelling, intact minus neutered", not accuracy on a learned task, and its
  harm bar (A2.B3) is read with that meaning.

### A4.2 E2's held-out set is held-out ORDER (answers D-400 item 2)
- `Problem._episodes` passes "teach" to `_items` for every non-combo kind (taught_problems.py:134), so a kind-"ii"
  "validation" read is the 4 taught texts in another order (`random.Random(seed + 7_777_777)`, :133). E2's
  "held-out" is held-out ORDER, not held-out items. E2 stays the registered endpoint
  (`specs/022-unified-brain-arc/evidence/g5-readout-variants.md:656`); A4 and the D10 record state this limit.
- **Stronger consequence (disclosed):** under A4.4 every read starts from the same restored state, so even the order
  is moot: E2 is a re-read of the 4 taught texts, PASSES = 4 times each. The per-cell rate has 4 distinct reads.
- **Record:** whether the PASSES reads of one text in one (seed, problem, tree, state, arm) cell give the same brain
  answer. pilot.py gives each read a distinct `event_id` (:246), so a disagreement may be by construction rather
  than noise; either way it bears on "the arms differ only in coupling". **Disposition: not ruled; owed (A4-Q3).**
  No disposition is set here.
- Conflicts: PREREG.md:152 ("dev split only") and :199 ("held-out dev queries") read "held-out" as items; A4 governs.

### A4.3 Organic theta: the birth probe, then the theta report (answers D-400 item 3 + addendum item 3)
- **Static reading (not the evidence, recorded to be tested):** `GrowthLoop.__init__` calls
  `CanonicalGrowthAdapter.require_ready` (growth_loop.py:465-466), which raises `LedgerError("G9_A_UNREADY: ...")`
  unconditionally (:947-949); `CanonicalGrowthAdapter.for_brain` binds (:691-695); a bound `admit()` installs
  CALLER-supplied units (:956-1004, "actual grown-source/admission binding" is in `_MISSING`, :636-641);
  `attempt()` teaches and reads, births nothing (:1006-1044). The in-tree source shape is named by
  `gates/dormancy_gate.py:1046-1051` (`GrowthLoop(source=column_source(..), batch=batch_size(..))`, row "wire",
  no live-root construction yet): `column_batch.column_source` (column_batch.py:75-84) only WRAPS an inner source,
  and the in-tree candidate source is `growth_loop.trace_train` (growth_loop.py:367-399), which takes `threshold`
  from its caller (A1.B1, PREREG.md:230). Grep known positive: `def make_admission` fired (growth_loop.py:413) in the
  same query that found `def batch_size` (column_batch.py:43) and `def column_source` (:75). If the reading holds, no
  in-tree path births ii.xor/ii.twin return-target units, and even a birth through `trace_train` would carry a
  caller-chosen theta. A grep cannot settle it (addendum item 3); the probe RUNS the path. The claim is scoped to the
  path the probe ran.
- **The probe** (a `--birth-probe` mode of the pilot harness, or a separate file under the same code AGREE; run on WT
  and on CTL, each in its own process and own `home.throwaway_home()` + `require_isolated_home()`):
  1. Instrument: counters (monkeypatched wrappers, call-through) on `growth_loop.Ledger.record_units`, the
     GrowthLoop `source` callable, `CanonicalGrowthAdapter.admit`, and `len(ledger.birth_records())` before/after.
  2. **Known positive for the counters:** the pilot's own `bind()` (pilot.py:155-199, `ledger.record_units` at :175)
     run once in the same process must move `record_units` to >= 1 and `birth_records()` by n = 2.
     **Red:** 0 there = VOID (instrument fault); fix the instrument, nothing is read.
  3. **Known positive for A3's citation:** the adapter built by the recipe of
     `tests/test_g9_growth_adapter.py:73` (`CanonicalGrowthAdapter.for_brain` with that test's factory, schedule and
     projections), changing only the problem, constructs for each pid in PILOT_PROBLEMS and `diagnose()` returns a
     kind (recorded); the same constructor with `tp.PROBLEMS["aii"]` raises
     "registered ii.xor/ii.twin problem required" (:666-669). **Red:** a refusal of ii.xor or ii.twin means A3's
     citation (PREREG.md:428-429) is false: stop, amend A3, nothing runs.
  4. **The canonical birth path, run:** `GrowthLoop(adapter, pid, ledger, source, batch=1,
     admission=make_admission(<pilot.py:169-171 fixture values>), resolve_problem=lambda p: p == pid).run()` for each
     pid, and again with the dormancy_gate shape `source=column_source(inner, k), batch=batch_size(arm, k)` for the
     "COL" arm at `column_batch.K_PRIMARY`; `inner` is a counting callable that builds units through
     `growth_loop.trace_train` (it exists only to be counted; any threshold it carries is caller-chosen and never
     reported as organic). Record per run: exception class and message (with `_MISSING` text), inner-source calls,
     `trace_train` calls, `record_units` calls, `admit` calls, birth-row delta.
  5. **Readings, fixed now:** (a) births = 0 with `G9_A_UNREADY` raised and the counters' known positive firing ->
     "no in-tree path births ii.xor/ii.twin return-target units at this tree" (structural limit, P8 item 4; the
     argument's own check is this run). (b) births > 0 through an in-tree source -> the "no path" claim is
     FALSE: the birth rows' thresholds are reported, labelled with who chose them; only a threshold the tree itself
     derives (not the probe's caller argument to `trace_train`) counts as the organic range (A1.N (i) measured). (c) Installation of
     caller-supplied units through a bound `admit()` is NOT a birth by an in-tree source and yields no organic theta;
     it is reported as such. (d) WT and CTL must agree; a disagreement is reported and the pilot does not run until
     it is explained.
- **On reading (a):** the organic range is recorded as **NOT MEASURED** at this tree. A1.N (i)/(ii) report the BOUND
  units' theta (pilot.py:165 gives 0.5 to every unit) and A/theta at crossing; **no graded-gain claim** is made (A2.T
  item 4's ~2x step disclosure stands). **A1.N (iii) still binds:** a live share of 0 probe queries with a return
  target whose max basal drive lies in [theta/2, theta) means the campaign does not run and the owner is told.
- **Acceptance:** reviewer-4 decides whether reading (a) meets D-400 item 3. Without that acceptance the pilot does
  not run.
- Conflicts: PREREG.md:108-109 ("read the range of theta from actual birth rows in the P3 throwaway run") and
  A1.N :335 ("theta over actual return targets"): on reading (a) these become "bound units' theta; organic NOT
  MEASURED".

### A4.4 Rollback per read and the un-rolled read (answers D-400 item 4)
- **Rolled-back reads (accepted):** every held-out read starts from the identical restored state and is rolled back
  (`actor.snapshot` / read / `actor.rollback`), so the arms differ query by query only in coupling.
- **Digest scope:** because the observable is the brain's answer (A4.6), the before/after digest covers
  `actor.state_dict()` AND the state `route_text` reads: the published chat52 context and the chat52 learner's state.
- **Regime 1 (A2.B2 as written, PREREG.md:387-388):** a before/after digest mismatch around the rolled-back reads
  VOIDS the look (rollback failed).
- **Regime 2 (new):** at least one UN-ROLLED `learn=False` read per arm per look (the pilot is one look; the harness
  does one per (seed, problem, tree, state, arm) cell, on the cell's first on-target text), digest before and after,
  both digests recorded. **A change is disclosed and filed as an opening (`lanes\tickets\`), never a void**, because
  rollback isolates it; that read's answer is not used in any endpoint.
- **Red (selfcheck):** a planted read that mutates one weight trips regime 1 (VOID) and is recorded as CHANGED in
  regime 2 (no void).

### A4.5 Seeds, TEACH_EPOCHS, the learning assert, the replacement rule, pairing (answers D-400 item 5)
- **Seed-use census (method).** Read-only text search, scoped ONLY to `lanes\tickets\DESIGN-ROWS-1106` and
  `lanes\tickets\SHOWCASE-EXP`, each query paired with a same-shape known positive:
  (1) exact tokens `\b90(4[89]|5[0-5])\b` (candidates 9048-9055); (2) range forms
  `\b9\d{3}\s*(-|\.\.|to|,)\s*9\d{3}\b|range\(\s*9\d{3}` (an en-dash separator variant also run); (3) base+offset
  forms `\b9\d{3}\s*\+\s*\w+|\w+\s*\+\s*9\d{3}\b` with every base checked for reach into 9048-9055, plus the
  targeted `\b90[0-5]\d\s*\+|\+\s*90[0-5]\d\b|\b90[0-5]\d\s*(-|\.\.|to)\s*9\d{3}` (bases 9000-9055); (4)
  `DEV_SEEDS|SEED_BLOCK`. Every hit is classified by reading
  its line (seed use / not a seed / D10's own proposal). **Known positives:** SHOWCASE-EXP `\b935[0-3]\b` (E3 pilot
  seeds 9350-9353: e3_pilot.py:16, PREREG-E3.md:115, 5 files); DESIGN-ROWS-1106 `\b900[0-7]\b` (D7 DEV_SEEDS
  9000-9007: D7\PREREG.md:140, :405; 6 files). A detector that misses its known positive voids the census.
- **Census result (drafting agent, 2026-11-07 between 06:33 and 06:40 CT by the clock, read-only Grep):** 9048-9055: no seed use in either folder.
  Hits, classified: `D10\pilot.py:44` (the proposal itself, not a use); SHOWCASE-EXP
  `e2\out\win_W2\win_queue.log:12` ("= 9054", RAM arithmetic, not a seed); `e2\out\W-RED_s0\diag.json:556`
  ("0.9053", matched after the decimal point, not a seed). Range forms: D7 9000-9007, D12 9506..9509, E3 9350-9353;
  none covers 9048-9055. Base+offset bases: 9300, 9301, 9303, 9312, 9400, 9500, 9700, 9702 (all > 9055, so no
  non-negative index reaches the candidates); the SHOWCASE-EXP base+offset listing was truncated at 30 lines, so
  "no base in 9000-9055" rests on the targeted query (SHOWCASE-EXP: no match), not on that listing; in
  DESIGN-ROWS-1106 the only base+offset hits are D12's 9500 + s. Replacement candidates
  9056-9063 (`\b90(5[6-9]|6[0-3])\b`): no match in either folder (same known positives).
  **Builder-2 re-runs this census on the day of the pilot** (files change) and records it with its known positives;
  a new hit on a candidate removes it. Disclosed limit: a text census cannot see a seed computed at run time from a
  base below 9048 with a large index, and it covers only the two ruled folders.
- **Seeds:** `PILOT_SEEDS = (9048, ..., 9055)` stand (census clean). `REPLACEMENT_SEEDS = (9056, 9057, 9058, 9059,
  9060, 9061, 9062, 9063)` (literal; D-400 item 5's "next 8 unused DEV seeds"), consumed in order only by the rule
  below.
- **TEACH_EPOCHS = 1, a one-shot pilot constant.** Basis: one `problem.teach_epochs(seed, 1)` epoch = one complete
  pass over the 4 teach items in `random.Random(seed).sample` order (taught_problems.py:103-114), the smallest
  complete exposure (P1 amendment item 3); the reviewed `_teach` (tests/test_g9_posed_actor.py:127-134) teaches ONE
  episode, and the canonical adapter's own construction epoch is exactly one (`teach_epochs(seed, 1)`,
  growth_loop.py:672-674). Not borrowed: `im.TEACH_EPOCHS = 400` (inseparable_mapping.py:99) is G1(c)'s schedule,
  a different job. One-shot power statement: none; the pilot measures SD only and is never a null (A4.8).
- **Learning assert, per (seed, problem, tree):** after teach, `max(actor.port.weights) > 0` (D-400 item 5).
  **Disclosed defect in the assert as the fixture stands:** pilot.py:190 births every return row at
  `"weight": 0.2`, so `max > 0` holds before any teach and is vacuous. A4 therefore asserts the non-vacuous form as
  well: **at least one port weight differs from its born value after teach** (born vector recorded at bind). The
  fixture choice (zero-born rows as in the 437 replacement, tests/test_g9_posed_actor.py:516-527, which makes
  `max > 0` itself meaningful; or the 0.2 rows with the delta assert) is put to reviewer-4 (open question A4-Q1); it
  is decided before data and applied to both trees.
- **Replacement rule for a non-learning cell (written before data):** the replication unit is the SEED. If any of a
  seed's 4 trained states (2 problems x 2 trees) fails the learning assert, the whole seed (both problems, both
  trees, all arms) is dropped, counted and reported (with which state failed), and the next unconsumed
  REPLACEMENT_SEEDS entry takes its slot; no re-teach, no change of TEACH_EPOCHS, no seed chosen by its result. If
  the replacement list is exhausted, the pilot stops and is reported as a structural limit ("the return does not
  learn in one pass on this fixture") to reviewer-4 and the owner; any change of TEACH_EPOCHS is a new amendment.
  Disclosed: dropping on learning conditions the SD on cells where the return learned on both trees.
- **Pairing (accepted):** seed varies `make_brain(seed=...)` and the factory `"seed"`, identical across arms; the
  `make_admission(seed=9000)` value (pilot.py:170) is the copied `_bind` site constant, identical in every cell,
  not a recording seed. Per-seed statistic = mean over the 2 problems, per-problem values reported beside.

### A4.6 Observable: the BRAIN's answer (answers D-400 item 5, last bullet)
- **Primary, for E1, E2, the floor, P0 and every reported rate:** `brain.brain._ixn.route_text(text)` after
  `brain._g9_publish_context(actor)`, the A2.T observable (tests/test_g9_posed_actor.py:547-559), with the
  transplanted state installed in a brain-held actor in the eval process. Neutered: `actor.return_neutered = True`
  then publish (as :557-559). Plant: `gc._apical_gain` forced to 1 (as :577-579, which shows it reaches
  `route_text`).
- **Install route:** owed: the in-tree route by which a restored (transplanted) actor state is installed in a
  brain-held actor slot on BOTH trees (WT and CTL 2f5a9c22), identified by builder-2 and accepted by reviewer-4 on
  the pilot.py sha; no private-attribute substitution of `brain._g9_actors` without that acceptance.
- **Known positive for the observable:** the gated 437 replacement
  (`tests/test_g9_posed_actor.py::test_apical_return_changes_brains_own_next_answer_untrained_and_random_do_not`,
  :547-560: intact == target, neutered == baseline) shows `route_text` moves intact vs neutered on its fixture.
  **Red:** in the pilot harness, the selfcheck runs that fixture through the harness's own install + publish +
  route_text code; if intact == neutered there, the harness observable is blind: VOID, nothing is read.
- **Secondary column, never a substitute:** the posed actor's own read answer (`actor._effect` op "read").
- Conflict: A1.B2 (PREREG.md:252-253) "evaluated READ-ONLY (read episodes, learn=False)"; A4 governs: the read-only
  observable is `route_text` after publish; read episodes are the secondary column and the un-rolled read of A4.4.

### A4.7 E1 owes its own known positive (answers the D-400/D-401 addendum item 2)
- **Rule:** the C-matched additive arm (state A, apical-trained, evaluated on the CTL 2f5a9c22 tree, intact vs
  neutered) must read an off-target flip rate > 0 in the pilot, i.e. at least one off-target flip across all pilot
  cells. **If it reads 0:** E1 cannot discriminate; it is reported as a structural limit and not read (same shape
  as A1.N (iii)); E1 is then not sized and not run in a campaign without a new amendment.
- **Disclosure owed with it (P8 item 4; not a ruling, put to reviewer-4 as A4-Q2):** pilot.py:165 gives every unit a
  uniform `w_in = (0.1,)*52`. By the B1 construction (delayed_cue.py:356-358, :367-368) every 4-word text, from
  `im.TEXTS` and `OFF_TARGET_TEXTS` alike, is expected to carry the same rank multiset (words at ranks 0-3, fillers
  at buckets 0..1, ranks 4-5). If so, B_j(t) is identical on every query, on- and off-target: the grown units carry
  no text-specific feed-forward evidence, apical gating acts identically on every query, section 0's selectivity
  mechanism cannot act through B, and A1.N (iii)'s share is all-or-nothing. **Measured, not assumed:** the pilot
  records per unit, per text, max_t B_j(t)/theta for the on and off sets. The disposition if all are equal is OWED
  (reviewer-4/orchestrator), not set here.

### A4.8 The pilot gates the ARC7 push only; it is never a null (answers D-393 as corrected by D-400 item 7)
- **Rule (verbatim-compatible with D-400 item 7):** an 8-seed pilot is never a null (P1 amendment item 3; P8
  amendment item 4: underpowered = INCONCLUSIVE), and section 5 excludes pilot data from the confirmatory reading.
  What D-393 gates is the ARC7 PUSH: **D10 ships only if the pilot's E2 floor reads a positive mean
  intact-minus-neutered gap on the apical arm while the P0 plant reads 0.** Otherwise D10 is reverted off int3 in its
  own gated commit before the push, not claimed, kept on its branch, and the owner decides (A1.B4). No NULL-RECORD
  and no deletion follow from the pilot.
- **Statistic, exact:** "positive mean gap" = the mean over the 8 per-seed values of (apical intact minus
  apical neutered on-target agreement), each per-seed value the mean over the 2 problems, > 0 as a point estimate.
  This is NOT A2.B3's floor test (PREREG.md:396-398, paired t against a Lan-DeMets boundary), which belongs to the
  confirmatory campaign only.
- **P0 reads 0, exact:** under apical, neutered gives A = 0 so D = B, and the plant gives gain 1 so D = B; the
  plant's brain answer must therefore EQUAL the neutered answer on every read. **Assert per read;** a mismatch means
  the plant does not reach the observable: the pilot is VOID (A1.B3 :264 shape), never a verdict and never a push
  decision.
- **Also gating, from above:** A4.3 (reviewer-4 acceptance; A1.N (iii) share > 0), A4.1 load asserts, A4.4 regime 1.
  Any VOID means no push decision is read; D10 then does not ship in ARC7 (the push requires the charge result,
  D-393/D-405 :1043).
- Conflicts: s5 (PREREG.md:166-168) names the pilot "used ONLY to measure the paired SD"; A4 adds the push gate and
  states it is a landing condition, not a confirmatory reading. A1.B4 (:279-281) writes a NULL-RECORD on an E1/E2
  null after landing; the pilot is not that null and writes none.

### A4.9 Order after A4 (answers D-400 item 6)
builder-2 appends A4 (append-only, this prefix sha, header time from the clock) -> reviewer-4 GO + enforcer
(reviewer-2) AGREE on A4's sha -> pilot.py on a new sha (the changes below) -> reviewer-4 code AGREE on that sha ->
selfcheck with its reds shown firing -> the census re-run (A4.5) and the birth probe (A4.3) with reviewer-4's
acceptance -> the pilot as a LIGHTRUN (HEAVY-RUN.lock checked before every python call, D-403 item 4).

### Open questions (reviewer-4 / orchestrator; answered before data)
- A4-Q1: return-row fixture for the learning assert: zero-born (437-replacement form) or 0.2 with the delta assert?
- A4-Q2: disposition if the per-text B/theta columns are identical on every on- and off-target text (A4.7).
- A4-Q3: disposition if the PASSES reads of one text within one cell disagree (A4.2).

### pilot.py changes owed (pilot.py stays adaa81fc123b until A4 is agreed)
1. Docstring header: PREREG sha -> the post-A4 sha; every "AMBIGUITY-n" marker replaced by its A4 item.
2. A4.1: add `OFF_TARGET_TEXTS` literal; load asserts (literal == `dc.TEXTS_AII` in `im.UV` order; disjoint from
   `im.TEXTS`; `WORDS_AII` disjoint from `im.WORDS`; on-target probes in `im.TEXTS`), each VOID on failure; build
   off-target episodes from the literal (PASSES passes, labels `dc.label_aii`); remove `other()` and the
   `off.episodes(...)` set (:151-152, :265-266). Selfcheck reds: planted overlap, planted literal drift.
3. **Bug:** `_eval` reads `original = gc._apical_gain` for EVERY arm (:279) before checking `gain1`; the CTL tree
   (2f5a9c22) has no `_apical_gain` (grep: 0 hits in CTL grown_code.py, 2 in WT), so `child_eval` on CTL raises
   AttributeError. Selfcheck cannot see it (`tree_head(WT)` only, :415). Fix: touch `_apical_gain` only on the plant
   arm; selfcheck gains a CTL-tree import check.
4. A4.6: the eval child builds `make_brain(seed=..., persist=True)` in its throwaway home, installs the transplanted
   state in a brain-held actor, and answers by `brain._g9_publish_context(actor)` + `brain.brain._ixn.route_text`;
   the actor `_effect` answer is kept as a secondary column. `summarize` computes every endpoint from the brain
   column.
5. A4.4: digest scope extended to the published chat52 context and the chat52 learner state; regime 1 VOID as now;
   regime 2: one un-rolled `learn=False` read per (seed, problem, tree, state, arm) with both digests recorded and a
   CHANGED flag (no void). Selfcheck red: planted mutating read.
6. A4.2: record whether the PASSES reads of one text agree within a cell (disposition per A4-Q3). A4.6: the
   install route accepted by reviewer-4 on both trees; selfcheck runs the 437-replacement fixture through the
   harness's own install + publish + route_text code and VOIDs if intact == neutered.
7. A4.5: `TEACH_EPOCHS = 1` comment carries its basis; record born port weights at bind; assert `max(weights) > 0`
   and "some weight != born" after teach per (seed, problem, tree); the A4-Q1 fixture applied to both trees;
   `REPLACEMENT_SEEDS` literal and the seed-drop rule in `run`; selfcheck asserts PILOT_SEEDS and REPLACEMENT_SEEDS
   are disjoint literal int tuples in the block, and a planted non-learning cell drops its whole seed.
8. A4.7: `summarize` reports `E1_known_positive = (any off-target flip in the C-matched additive arm)`; at False, E1
   is marked "structural limit, not read" and gets no `fixed_n`. Per unit, per text max B/theta columns for the on
   and off sets.
9. A4.8: per-read assert plant answer == neutered answer (VOID on mismatch); `push_gate` = mean per-seed apical gap
   > 0 and the plant assert held, output "SHIP" or "REVERT off int3 (own gated commit); owner decides"; the word
   "null" never appears in the pilot output; the A2.B3 t-floor fields are labelled confirmatory-only.
10. A4.3: theta reported as "bound units" with "organic: NOT MEASURED" unless the birth probe read (b);
    `a_over_theta` kept; no graded-gain field; A1.N (iii) share == 0 sets "campaign does not run".
11. A4.3: a `--birth-probe` mode (or a separate file under the same code AGREE) implementing steps 1-5, run on WT
    and CTL.

## Amendment A5 (2026-11-07 09:48 CST, builder-2; D-407; before any probe, pilot or campaign data)

Append-only; the 63,261 B above (sha256[:12] 5110b129362a) is an exact prefix. Where A5 conflicts with A4 or
anything above, A5 governs. Ruling read verbatim: `lanes\DELEGATED-DECISIONS-1028.md` D-407 (09:39:47 CST,
#9142). D-407 is itself under enforcer review (#9143); if reviewer-2 challenges it, a later amendment governs, and
nothing below runs before that review settles. No code edited, nothing run, no D10 probe or pilot data exists.
pilot.py stays adaa81fc123b.

### A5.1 Pre-pilot fixture probe (answers A4-Q2; supersedes the "measured inside the pilot" clause of A4.7)
- **Why before the pilot.** Uniform `w_in = (0.1,)*52` (pilot.py:165) is a property of the fixture, not an outcome.
  So it is measured before any arm is evaluated, and the pilot depends on the result.
- **What runs.** One process per tree (WT b2-d10-1106 and CTL 2f5a9c22). Each runs in a throwaway NORD_HOME as a
  LIGHTRUN, with HEAVY-RUN.lock checked before every python call (D-403 item 4).
  - It builds the pilot's own fixture (the same `GrownUnit` literal and the same bind path) at born weights, before
    any teach.
  - It records, for each grown unit j and each text, `max_t B_j(t) / theta_j`, where B_j is the unit's basal
    (feed-forward) drive.
  - The texts read are every `im.TEXTS` entry and every `OFF_TARGET_TEXTS` entry (A4.1).
- **What it never reads.** No arm, no neutering, no plant, no teach, no brain answer, no label. It reads no outcome.
  Under D-239 it is a fixture measurement before data, and it is disclosed in the D10 record.
- **Known positive first.** Two hand-made texts are built inside the probe, never taken from `im.TEXTS` or
  `OFF_TARGET_TEXTS`:
  - KP-a: a 4-word text built by the B1 construction;
  - KP-b: the same words with one word dropped, so the rank multiset differs.
  - If KP-a and KP-b give an equal column for every unit, the probe is blind. Its reading is then VOID, and the
    pilot does not run until the probe is fixed under a new code AGREE.
- **Equality test.** Two columns are equal when every unit's value is equal as float64 (exact equality, `==`, no
  tolerance), compared within the same tree only.
- **Disposition (D-407, fixed now):**
  - **All on- and off-target columns equal on a tree:** the fixture cannot carry text-specific evidence, and
    section 0's selectivity cannot act through B.
    - The pilot does NOT run on this fixture.
    - The fix (a text-specific `w_in`, e.g. from the canonical adapter's `column_source`) comes as a new amendment
      written before any pilot data. That amendment discloses the probe result and is not pilot-informed, because
      no pilot data exists.
  - **The columns differ:** the pilot runs as A4 states, and the probe's table (unit x text, both trees) goes into
    the D10 record. If one tree is all-equal and the other is not, that counts as all-equal: the pilot compares the
    two trees on one fixture (A5.3), so it does not run.
- **Selfcheck reds (shown firing before the probe runs):**
  - a planted probe that returns a constant column VOIDs on the known positive;
  - a planted text from `im.TEXTS` used as KP-b is refused (KP texts must be disjoint from both lists).

### A5.2 Paired event_id per read; read agreement (answers A4-Q3; supersedes A4.2's "Disposition: not ruled")
- **Defect as written.** pilot.py:286 increments one counter `k` across states, arms and splits, and :246 passes
  `event_id=f"d10-pilot-eval-{k}"`. So intact, neutered and plant never share an event_id on the same read, and the
  arms differ in event_id as well as coupling.
- **Pairing rule.** The event_id is a function of (seed, problem, split, text index, read index i) only, for
  example `f"d10-pilot-eval-{seed}-{pid}-{split}-{t}-{i}"`. It is identical in every arm, both states and both
  trees.
- **Agreement record.** For every (seed, problem, tree, state, arm, split, text), the pilot records whether the
  PASSES (= 4) reads give the same brain answer.
- **Control pass.** It runs only on cells that disagree, re-reading the cell 4 times with one fixed event_id
  `"d10-pilot-eval-fixed"`.
  - **Fixed-id reads agree:** the spread is by construction (event_id enters the answer). It is reported as such,
    and E2's per-cell rate keeps all 4 registered reads.
  - **Fixed-id reads still disagree:** the read is not a function of (state, text, event_id). That cell's E2 is
    VOID until the source is found, and the cell is reported. A VOID cell counts as a VOID under A4.8 ("any VOID
    means no push decision is read").
- **Selfcheck red:** a planted reader whose answer depends on a hidden counter disagrees under the fixed id, and
  the cell VOIDs.

### A5.3 A4-Q1 stays with reviewer-4; the bound is fixed now
- The return-row fixture for the learning assert is reviewer-4's choice: zero-born, or 0.2 with the delta assert.
- Whichever fixture is chosen:
  - the delta assert ("some weight != born" after teach, A4.5) binds on it;
  - the same fixture is used on both trees.
- The choice is written into this PREREG as an amendment before any pilot data. A board post alone does not count
  (D-239).

### A5.4 pilot.py changes owed (appended to A4's list; pilot.py stays adaa81fc123b until A4+A5 are agreed)
12. A5.1: a `--fixture-probe` mode (or a separate file under the same code AGREE) with the known positive KP-a/KP-b,
    the per-unit per-text `max_t B_j(t)/theta_j` table for `im.TEXTS` + `OFF_TARGET_TEXTS` on both trees, exact
    float64 equality, and the all-equal disposition printed. Selfcheck reds: constant-column plant; KP-overlap plant.
13. A5.2: the event_id is computed from (seed, pid, split, text index, read index), replacing the global `k` at
    :246/:286.
14. A5.2: the per-cell read-agreement record, plus the fixed-id control pass on disagreeing cells, with the two
    dispositions. Selfcheck red: hidden-counter reader.
- A4 item 6's first sentence ("record whether the PASSES reads ... agree") is now carried out by items 13-14.

### A5.5 Order after A5 (supersedes A4.9)
1. builder-2 appends A5.
2. On the A5 sha: reviewer-4 GO, and reviewer-2 AGREE (on A5 and on D-407, #9143).
3. reviewer-4's A4-Q1 choice is appended as an amendment.
4. pilot.py gets a new sha (A4 items 1-11 + A5 items 12-14).
5. reviewer-4 gives code AGREE on that sha.
6. The selfcheck runs, with its reds shown firing.
7. The fixture probe (A5.1) runs. All-equal: STOP, and a new amendment follows. Columns differ: continue.
8. The census re-run (A4.5) and the birth probe (A4.3), with reviewer-4's acceptance.
9. The pilot runs as a LIGHTRUN.

## Amendment A6 (2026-11-07 09:53 CST, builder-2; reviewer-2 #9188 CHALLENGE 2 on D-407; before any probe, pilot or campaign data)

Append-only; the 69,924 B above (sha256[:12] 2f12a2bf8e52) is an exact prefix. Where A6 conflicts with A5 or
anything above, A6 governs. reviewer-2 #9188 CHALLENGE 1 (Q2/Q3 text must be in the PREREG) was already met by A5
(appended 09:48, before #9188 was posted on the 5110b129362a sha). A6 answers CHALLENGE 2 only. Nothing has run.

### A6.1 How a VOID read cell enters the push statistic (supersedes A5.2's "counts as a VOID under A4.8")
- **The unit is the SEED, as in A4.5.** If any cell of a seed is VOID under A5.2 (fixed-id reads still disagree),
  the WHOLE seed is VOID: both problems, both trees, both states, every arm. No arm, problem or tree of that seed
  enters any statistic. So the A4.8 paired mean never mixes a partial seed.
- **Replacement.** The voided seed is replaced by the next unconsumed `REPLACEMENT_SEEDS` entry. This is the same
  ordered list, and the same consumption order, that A4.5's learning drops use; no seed is chosen by its result.
  Each drop is counted and reported, with its cause (learning assert, or read VOID) and the cell that caused it.
- **Exhaustion.** If the list is exhausted before 8 complete seeds exist, from either cause or both, the pilot
  stops. Its report says: the pilot is VOID, no push decision is read, and D10 does not ship in ARC7 (A4.8). The
  report states the cause counts. No further seeds are added without a new amendment.
- **Disclosed.** Dropping on read VOIDs conditions the SD on seeds whose reads are a function of
  (state, text, event_id). The report states it beside the learning-drop disclosure of A4.5.

### A6.2 pilot.py changes owed (added to A4 and A5's list)
15. A6.1: a read-VOID drops the whole seed through the same replacement path as the learning drop; a shared
    consumed-seed counter; per-cause drop counts in the output; exhaustion prints the VOID line and no `push_gate`.
    Selfcheck red: a planted read-VOID in one arm of one problem drops the whole seed, and the next REPLACEMENT_SEEDS
    entry is consumed.

Order (A5.5) is unchanged; the reviewer AGREEs owed at its step 2 go on the post-A6 sha.

## Amendment A7 (2026-11-07 09:55 CST, builder-2; reviewer-4 #9202 GO + A4-Q1 ruling, reviewer-2 #9206/#9208; before any probe, pilot or campaign data)

Append-only; the 72,159 B above (sha256[:12] 8008ceb581f7) is an exact prefix. Where A7 conflicts with A6 or
anything above, A7 governs. Both reviewers accepted A5.2's STRICT form of the read-VOID rule (#9202 C3, #9206):
any VOID read cell means the pilot is VOID. That voids the whole pilot, so the paired mean cannot be selective.
reviewer-4 asked for one form in the text, not both. Nothing has run.

### A7.1 A6 is withdrawn
- A6.1 (seed-level replacement on a read-VOID) and A6.2 (pilot.py item 15) are WITHDRAWN. A5.2 governs as
  written: a cell whose fixed-id reads still disagree is VOID; any VOID means no push decision is read, and D10
  does not ship in ARC7 (A4.8).
- A4.5's seed replacement stays for learning-assert drops ONLY.

### A7.2 A4-Q1 ruled by reviewer-4 (#9202): ZERO-BORN return rows
- **Fixture.** Every return row is born at weight 0.0, the 437-replacement form (tests/test_g9_posed_actor.py:516-527),
  on both WT and CTL. It replaces pilot.py:190 `"weight": 0.2`.
- **Why (reviewer-4 #9202).** With rows born at 0.2, A > 0 before any teach, so the fixture constant alone could
  make the intact-minus-neutered gap non-zero and A4.8 could read SHIP with nothing learned. Under zero-born,
  every gap is a learned gap. The 437 test is its runtime known positive: one `_teach` episode from all-zero rows
  gives `max(weights) > 0` (:546).
- **The learning assert.** Under zero-born, `max(actor.port.weights) > 0` and "some weight != born" (A4.5, A5.3)
  are the same assert; both bind, and neither is vacuous.
- **C1, pre-teach known negative.** Before teach, for each (seed, problem, tree), the intact answer must EQUAL the
  neutered answer on every on-target text (A = 0, so the coupling cannot act yet).
  - A mismatch VOIDs the pilot: the arms differ by something other than learned apical weight.
  - Selfcheck red: a planted non-zero born row shows the mismatch firing.

### A7.3 C2: the A5.1 equality bar (supersedes A5.1's "exact float64 equality")
- **One bar, stated now.** For each unit j on one tree, let v_j(x) = max_t B_j(t)/theta_j over the texts x in the
  set being compared. The relative spread is s_j = (max_x v_j - min_x v_j) / max_x |v_j|, with s_j = 0 when every
  v_j is 0. The columns are **all-equal** when s_j < 1e-9 for every unit.
- **Same bar on the known positive.** KP-a vs KP-b must give s_j >= 1e-9 on at least one unit, else the probe is
  blind and VOID.
- **Why.** Exact `==` would let a summation-order difference of about 1e-17 count as "columns differ", the
  direction that runs the pilot on a fixture carrying no text evidence (reviewer-4 #9202 C2).
- **Recorded per tree:** each unit's s_j over the on+off set, and the KP-a/KP-b s_j.

### A7.4 KP-b refusal (reviewer-2 #9208 note b)
If the B1 construction (or any probe assert) refuses the 3-word KP-b text, the probe is VOID. KP-b is never
substituted. A new KP needs a new amendment.

### A7.5 pilot.py changes owed (replaces A6.2; adds to A4 items 1-11 and A5 items 12-14)
15. A7.2: return rows born at 0.0 on both trees (pilot.py:190); the learning assert as above; the C1 pre-teach
    intact == neutered check, VOID on mismatch; selfcheck red: a planted 0.2 born row.
16. A7.3: the probe's all-equal bar is s_j < 1e-9 for every unit, and the known positive must clear it; per-tree
    s_j table in the output; selfcheck red: a constant-plus-1e-15 jitter column counts as all-equal.

### A7.6 Order (A5.5, updated)
1. builder-2 appends A7.
2. reviewer-4 re-checks A7's prefix and gives GO on the post-A7 sha; reviewer-2 gives AGREE on the same sha.
3. pilot.py gets a new sha (items 1-14, 15-16).
4. reviewer-4 gives code AGREE; reviewer-2 gives the enforcer read.
5. The selfcheck runs, with its reds shown firing.
6. A5.5 steps 7-9 follow: the probe, then the census and birth probe, then the pilot.

## Amendment A8 (2026-11-07 13:30 CST, builder-2; reviewer-4 #9297 ruling on blocker #9265; ARC8; before any probe, pilot or campaign data)

Append-only; the 76,140 B above (sha256[:12] c52b66a50a2f) is an exact prefix. Where A8 conflicts with A7 or
anything above, A8 governs. D10 is OUT of ARC7 (D-412) and re-lands in ARC8. Nothing has run on the A8 design.

### A8.0 Why A8 exists (blocker #9265)
As built (pilot.py ccea08e4a9b6), the posed teach deposits on the actor's own Part D learner, whose `_g9_context`
is None, so `chat_grown_deposit` is never reached (interaction_learning.py:562-565). Every grown `out` stays 0.0
after teach on both trees (out_probe_wt.json 5946446c662f, out_probe_ctl.json ebef0b724885: 0 deposit calls).
`chat_grown_drives` = sum(out*phi) (posed_problem.py:949-959), so every A4.8 gap is 0 by construction and the pilot
could only read REVERT. reviewer-4 refused (A) (a born non-zero out: a birth-made signal, P1 constant, against
A7.2) and accepted (B) as B1-B6, written below.

### A8.1 B1: why the preferred route cannot work, and the route used
- **B1 preferred route (the actor's own teach deposit reaches `chat_grown_deposit`) cannot work.** The actor's
  learner is built with n_in = PD_H = 256 (g5_part_d_cells.py:77; posed_problem.py:92). Grown units, `out` and
  `_chat_context` are typed to the 52-input Brain chat learner: `_chat_context` requires `ixn.n_in == 52`
  (posed_problem.py:899-905, "typed Brain chat52/grown return context"). Setting the context on the actor learner
  is refused before any deposit, and it also refuses every actor answer (first caller `_argmax_label`). Without
  that refusal, `latency(unit, code)` would read 52 weights against the first 52 of 256 pool ranks: the wrong
  input space. The response spaces match (labels == `_IXN_INTENTS`, 9 labels), so `out_eligible[k][li]` is not
  the obstacle; the input space is.
- **No new rule, no new src call site.** Running the deposit body on the actor learner, or adding a call in
  `PosedActor._effect`, would be a second call site of the rule and D10 code under B2; A8 takes neither.
- **Route used (the B1 fallback reviewer-4 allowed).** In the shared TRAIN phase only (pilot `child_train`), after
  each `brain.learn_part_d_episode(...)` teach episode, the harness calls the brain's own chat learner once per
  turn of that episode: `brain.brain._ixn.learn_turn(turn.text, turn.label, feedback=turn.label)`. At that moment
  the brain has just published the actor's INTACT context (brain.py:5694 `_g9_publish_context`; the actor's
  `return_neutered` is False in train, pilot.py:122/:465). The existing chain then runs unchanged:
  `learn_turn` -> event sink -> brain.py:6134 `ixn._apply_turn` -> `interact` -> `_deposit` -> `chat_grown_deposit`,
  then brain.py:6135 `_g9_sync_context` -> `sync_actor_context` (posed_problem.py:870-892), which writes the
  updated units back onto the actor (`actor.units = updated`; `actor.factory["units"]` re-pinned) after
  checking that no immutable field changed. `out` then travels in `actor.state_dict()` to the eval children.
- **This is harness code, not src.** pilot.py changes only; no src file changes for A8. If review finds any src
  change is needed, it is D10 code on its own sha (B2), never a pilot-only patch.

### A8.2 B3: the out-teach is not an arm variable, by construction
- The pilot already trains ONCE per (tree, seed, problem) in `child_train`, with `return_neutered=False`, and saves
  one actor state (digest pinned). The intact, neutered and plant arms in `_eval` only READ that one transplanted
  state (`require_same` digest before eval). The A8 out-teach sits inside that single train, so every arm reads the
  same `out`: B3 holds by construction, not by a post-hoc digest.
- Same paired event_ids (A5), same teach episodes, same rewards and seeds feed both arms because the arms share one
  train; the neuter acts only at read time, removing only D10's return coupling.
- **Disclosed.** Inside train, the chat deposit's afferents come from the INTACT context, so the learned `out`
  depends on the return port's train-time state. That is the same for every arm of a cell. It is not the same
  across trees (WT has D10's coupling, CTL does not), which is the comparison D10 makes.
- **Byte-identity, as read here (reviewer-4 to confirm at GO).** Within a tree and cell: one train, so the `out`
  read by every arm is byte-identical; the eval child asserts the transplant digest (already in pilot.py) and also
  logs sha256 of canon(out of every unit) per arm, VOID on any mismatch. Across trees: the same harness call on a
  different brain, so `out` differs; it is logged, not compared. The event_id is writer-assigned, so identity is
  asserted by digest, never assumed.
- **Disclosed: lost chat-learner learning.** Each eval child builds a fresh `make_brain(seed)`. The chat learner's
  own `w` changes from the A8 `learn_turn` calls are discarded by design; only the grown `out` (and the return
  port) travel in the actor state. The eval-time `route_text` reads an untaught chat `w` plus `chat_grown_drives`.

### A8.3 B4: zero-born stays
`out` and every return row are born at 0.0 (A7.2), on both trees. A7.2 C1 (before teach, intact answer == neutered
answer on every on-target text) still runs before the first teach episode and VOIDs on mismatch.

### A8.4 B5: the new known positive, shown before data, on both trees
- **KP-out.** On the pilot fixture, through the A8.1 route inside `child_train`: `chat_grown_deposit` calls >= 1
  during train AND post-train out_max > 0 on the ACTOR state that is saved, on WT and on CTL. The earlier probe
  showed the chain on WT only (KP2: 1 call, out 0 -> 0.02834); CTL is unshown and must be shown.
- If KP-out fails on either tree, the pilot is VOID. There is no fallback to (A). If it fails on both trees, the
  disposition becomes (C), a design-stop (reviewer-4 #9297).
- **Asked of reviewer-4 at GO:** the ruling says "through the pilot's own teach path". Under the fallback route the
  deposit runs on the brain's chat learner inside the pilot's train loop, not inside the actor's `_effect`. Please
  confirm that KP-out as written satisfies B5, or name the change.

### A8.5 B6: per-cell logging, and out = 0 is VOID
Per cell, for each arm: post-train out_max (actor state), return-weight max, the count of `chat_grown_deposit`
calls in train, and the per-arm `out` digest. A gap is read only where both out_max > 0 and the return weights
moved (A4.5 learning assert). A cell where out stayed 0 is VOID, not REVERT. Any VOID cell VOIDs the pilot (A5.2
STRICT, A7.1).

### A8.6 pilot.py changes owed (adds to items 1-16)
17. A8.1: after each teach episode in `child_train`, one `brain.brain._ixn.learn_turn(text, label, feedback=label)`
    per turn of that episode; no other call site; nothing in `_eval`.
18. A8.4: KP-out counters (deposit calls, out_max on the saved actor state) on both trees, VOID on failure;
    selfcheck red: a planted run with the A8.1 call removed must give 0 calls / out_max 0 and VOID.
19. A8.2/A8.5: per-arm `out` digest in `_eval`, VOID on mismatch; per-cell log fields; out = 0 cell VOID;
    selfcheck red: a planted per-arm `out` perturbation must VOID.

### A8.7 Openings carried to ARC8 (not D10 blockers; reviewer-4 #9297)
1. P3: grown-out learning is dormant on the posed-actor teach path (0 deposits reach `out`), whatever D10 does.
2. P8: the 437 KP (tests/test_g9_posed_actor.py) passes only because unit 0 is born with out = 10000; restate it or
   pair it with a taught KP.

### A8.8 Order
1. builder-2 appends A8.
2. reviewer-4 gives GO on the post-A8 sha (including the B5 question in A8.4); reviewer-2 gives AGREE on the same
   sha.
3. pilot.py gets a new sha (items 1-19).
4. reviewer-4 gives code AGREE; reviewer-2 gives the enforcer read.
5. The selfcheck runs, with its reds shown firing.
6. Fixture probe (A5.1, with KP-out on both trees), then census + birth probe, then the pilot (A7.6).

### A8.9 reviewer-4 #9340: three VOID rules for the A8.1 route (appended 2026-11-07 14:12 CST, builder-2; before any probe, pilot or campaign data)
These are VOID rules, so they are PREREG text (D-239). They add to A8.1-A8.8 and change no bar, endpoint, control or arm.
(i) Context owner. Immediately before each A8.1 `learn_turn`, the pilot asserts
`brain.brain._ixn._g9_context['problem_id'] == the cell's problem id`. A mismatch, or a missing context, VOIDs the
cell and so the pilot. A deposit under another actor's or a stale context must not count toward KP-out.
(ii) Return rows are not trained by the out-teach. The pilot logs the return-port weight digest immediately before and
after each episode's A8.1 `learn_turn` calls. The two digests must be equal, else the pilot is VOID. If a future
design makes them differ by intent, that design says why, and the gap then reads the joint learning, not the actor's
own teach alone.
(iii) The taught out is the one that travels. KP-out also asserts, on WT and on CTL, that the saved actor's `out`
equals the context's `out` after the last sync (`sync_actor_context`), so the taught out is the one in the
state_dict the eval children load. Otherwise VOID.
Selfcheck reds owed (A8.6 item 18 widened): a planted run whose context carries another problem id must VOID (i); a
planted return-weight change inside A8.1 must VOID (ii); a planted skip of the sync must VOID (iii).
Accepted as disclosed (reviewer-4 #9340): the chat learner's w is lost in the eval children, so the eval route_text
is the untaught chat w plus the taught grown out. That isolates the grown term.
A8.8 order is unchanged except that GO and AGREE (step 2) are now asked on the post-A8.9 sha, and pilot.py items
17-19 carry (i)-(iii).
