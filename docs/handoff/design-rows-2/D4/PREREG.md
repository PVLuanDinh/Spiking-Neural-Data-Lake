# D4 PREREG -- pluggable (integrate, fire) dynamics over KernelState fields + a neuron factory reached from make_brain

Row D4 (DESIGN-ROWS-1106, D-352; owner lane g5-builder-1, kernel group). Author: Opus row-author subagent for
g5-builder-1, written 2026-11-06. STATUS: DRAFT for g5-reviewer GO + g5-reviewer-2 (enforcer) AGREE; frozen by sha
before ANY D4 data (D-239: an analysis counts as pre-registered only once it is in this text).
Read at: worktree `D:\AI-project\lanes\b1-d4-dynamics-1106`, branch claude/b1-d4-dynamics-1106, HEAD = int3 2f5a9c22.
Nothing was executed for this file except `graph-exists.js` (node) and read-only grep. All line numbers below are
at 2f5a9c22 and are re-checked after D11 and D1 land (section 1.5).

## E. Engine part served (D-353, binding)
Owner, verbatim: "SNDL engine is the entire project". This row serves **the engine's tick for the liquid reservoir and
for the grown brain units fed into it** (P4d): `KernelTick` is the one host of the reservoir (`KernelLsmPool`,
`reservoir/recurrent_pool.py:554`, "the one pool implementation"), grown units join it through
`KernelLsmPool.apply_join` (`recurrent_pool.py:770`, the G3 feed seam), and the Brain reaches it on a posed problem
(`engine/brain.py:5538-5637` -> `readout/posed_problem.py:66,88` `OwnedPartDReader` -> `instruments/g5_part_d_cells.py:198`
`_Drive` -> `instruments/g5_readout_cells.py:709` `pd_pool` -> `KernelLsmPool._start` `recurrent_pool.py:624-636`).
- **What changes in the engine:** today every reservoir and grown unit is one hard-coded LIF update
  (`kernel_tick.py:226-234`). After D4 a unit's dynamics are a per-unit choice the engine makes and records (a
  `model` field in KernelState, a lake-persisted frame), so the reservoir can hold adapting / resonating / bursting
  units whose temporal memory the readout can use.
- **How the engine's own outcome is measured:** the held-out score of the Brain-owned readout that returns to the
  brain (`OwnedPartDReader`, the e-prop/R-STDP-family local readout of G5 Part D) on a posed problem, mixed models vs
  pure LIF at the same unit, synapse and tick budget, with a shuffled assignment as the non-method control (section 4,
  Phase B). Plus the engine's tick cost (section 7). An isolated benchmark win (a memory-capacity curve on a scratch
  pool) is reported but does NOT qualify the row; only the Part D held-out endpoint credits it.
- **Phase A alone serves the engine as a refactor with zero behaviour change** (byte-identical tick). It is landed
  only because Phase B needs it; if Phase B is never run, the interface is the "registry nobody registered with"
  (P3 shape 7) and must be retired (section 5).

## 0. Raising-ambition self-apply (SNDL hook, 2026-10-25)
- **Axis: DEPTH** (the field's best practitioner -- a simulator author such as NEST/GeNN/Brian2 -- would make the model
  a code-generated or table-driven elementwise kernel over SoA state, prove bit-parity against the incumbent, and only
  then ask whether heterogeneity buys anything).
- **Ladder.** (1) Land the interface with one LIF plug-in byte-identical to `_propagate` and stop.
  (2) **PICKED:** (1) + port every zoo model that has a consumer-reachable unique capability to SoA plug-ins (each
  with a parity A/B against its equation owner), retire `neuron_zoo`'s per-cell adapters and `Population`, derive the
  zoo's per-kind input scales instead of keeping magic constants (P1), and pre-register the mixed-vs-pure engine
  comparison as a sequential design (Phase B) on the Brain's own posed-problem readout.
  (3) The grower chooses each grown unit's model by error while a problem is unsolved (a learned, per-unit kind).
- **Rung 3 ruled out by:** P4d's one-grower rule (owner #3403, "ONE grower") and the kernel-group/growth-group split
  (DESIGN-ROWS: the grower's write path is g5-builder-2's), and P2's "better requires a measurement that exists": no
  measurement yet says any non-LIF kind helps the engine; Phase B is that measurement. Rung 3 becomes a growth-group
  row only if Phase B credits heterogeneity.
- **Range pass.** (a) The artifact: a per-unit dynamics table that the reservoir tick runs, for the engine's readout,
  under the determinism contract and a < 5% tick-cost bar. (b) Crew: a **simulator author** (NEST/GeNN: elementwise
  update kernels grouped by model, one dispatch per group, never per unit); a **numerical analyst** (float32 vs float64
  drift of stiff ODEs -- AdEx `exp`, Izhikevich quadratic -- and NaN containment, measured as first-divergence tick);
  **adversarial: a replay forger** (a plug-in that differs only in its reset, on ticks where few units fire, must still
  be caught by parity and refused by restore).
- **Outside judge:** HEAD-recorded fixtures (byte compare, no model judgement), `gates/determinism_gate.py --assert`,
  `gates/replay_gate.py --assert`, the profiler call counts of the P3 check, and Phase B's paired-seed held-out score.

## 1. The claim and exactly what changes

### 1.1 Claim (Phase A)
`KernelTick._propagate` delegates the membrane update, the fire predicate and the reset to a **neuron-model plug-in**
selected per unit; with the default model assignment (every unit LIF) every observable of the tick -- the fired train
bytes per tick, end-run `v`/`thr`/`refrac`/`last_spike`/`sign` bytes, the integer accumulators, the ring contents, and
`KernelLsmPool.fingerprint()` crc -- is **byte-identical** to HEAD 2f5a9c22 on the recorded fixtures (section 4 R1).

### 1.2 The plug-in interface (one contract; BrainCog `BaseNode.integral/calc_spike` shape, `partial(node_type)` factory)
A model is a frozen record (module-level, no Python per-unit state):
- `name: str`; `fields: tuple[(field, dtype)]` -- the EXTRA SoA fields it owns beyond S0 (LIF: none; ALIF: `a <f4`;
  AdEx: `w <f4`; Izhikevich: `u <f4`; resonate: `y <f4`); `params: tuple[(name, float)]` -- the caller's/derived
  constants, frozen, entering the replay snapshot's `params` (section 1.4);
- `integrate(arrays, idx, cur, decay, params) -> None` -- writes `v[idx]` and its own fields only;
- `fire(arrays, idx, params) -> bool[len(idx)]` -- the crossing predicate (it does NOT apply refraction);
- `reset(arrays, fired, v_reset, params) -> None` -- writes `v[fired]` and its own fields for the fired units.
The call site (`_propagate`) keeps what is common to every model and is NOT a plug-in's: draining `self._acc[p][m]`,
adding `ext_q`, the dequantization `cur = inj / scale`, zeroing the accumulator, the refractory gate
(`gated = refrac > 0`, decrement, `can_fire = fire(...) & ~gated`), `refrac[fired] = refrac_ticks`,
`last[fired] = tick_index`, and the return of `fired`.
**Determinism rules a plug-in must satisfy (asserted by a registry check, section 6):** elementwise only -- no
reduction across units (no sum/mean/max over `idx`), no RNG, no wall clock, no Python-level per-unit loop; every
per-unit state lives in a KernelState field (persisted in the frame), never on the model object; the synaptic sum stays
the integer accumulator it is today (no float sparse accumulation is introduced; the only float math is the per-unit
elementwise membrane update the determinism contract already allows, `kernel_tick.py:11-12`); non-finite guards are
elementwise `np.where(np.isfinite(...))` resets to the model's rest values (the zoo's HH/Izhikevich guards, ported).
**LIF plug-in = the HEAD arithmetic, op for op and dtype for dtype:** `v[m] = (v[m] * decay + (inj / scale)).astype(np.float32)`;
fire `v[m] >= thr[m]`; reset `v[fired] = v_reset`. The plug-in receives `cur = inj / scale` (float64, computed at the call
site exactly as at `kernel_tick.py:226`) so the expression tree is unchanged.

### 1.3 Mixed models in one partition, and how the factory selects them (P4d: no regions as code, no index ranges)
- A unit's model is a **per-unit data field** `model |u1` (index into the registry tuple), written once at birth or
  join, persisted in the KernelState frame, never inferred from an index range or a faculty name.
- `KernelTick.__init__` precomputes, per partition `p`, `self._groups[p] = [(model, idx_k)]` -- members of `p` grouped by
  `model` (each `idx_k` ascending). `_propagate` dispatches ONCE per (partition, model) per tick, never per unit; the
  returned `fired` is the concatenation over groups, and `tick()` already sorts (`kernel_tick.py:296`), so the train
  bytes do not depend on group order. With one model the single group IS `self._members[p]` (same array object),
  so the pure-LIF path does exactly HEAD's indexing.
- **Lazy fields (kept byte-identical by construction):** the `model` field and every extra field are allocated only
  when a non-LIF model is present. A pure-LIF KernelState has exactly HEAD's (D11/D1-amended) field set, so its frame
  name, its blob and `fingerprint()` crc are unchanged (this is the rule `kernel_state.py:23-25` already states: "A
  richer model ... adds its field WHEN it adopts the kernel, and every layout change is a NEW named frame"). A state
  with extra fields saves under a new frame name `kernel_state.v<k>` whose blob carries its field list; `from_blob`
  of a frame without them restores as all-LIF (migration disposition: exactly HEAD semantics), tested both ways.
- **The factory:** the registry lives in ONE place (section 2 MERGE: `growth/neuron_zoo.py`, re-written as the SoA
  registry). `make_brain(**kwargs)` (`engine/brain.py:6455`) passes a new `neuron_models` kwarg through to
  `Brain.__init__` (`brain.py:277-286`), default `("lif",)`, stored as an immutable spec; the spec travels with the
  posed-problem path to `pd_pool` and to `KernelLsmPool` (new constructor option), whose `_start` builds the
  KernelState's `model` field from the spec's **assignment rule** (Phase B's rules, section 4) using the pool's own
  realization seed, then constructs `KernelTick(..., models=registry_subset)`. A default brain is byte-identical
  because the default spec is pure LIF. Grown units joined via `apply_join` take the model their join record names
  (default `lif`); writing that name into the grower's record is NOT this row (growth group; rung 3).

### 1.4 File:line touch points at 2f5a9c22
- `src/snn_data_lake/reservoir/kernel_tick.py`
  - `:182-203` `KernelTick.__init__`: new `models=None` parameter (None = the LIF plug-in); build `self._groups`
    beside `self._members` (`:198`); validate that every `model` id in state is registered.
  - `:206-235` `_propagate`: lines `:226` (membrane), `:230` (crossing), `:232` (reset) move into the plug-in calls,
    looped over `self._groups[p]`; `:223-225, 227-229, 231, 233-235` stay at the call site. **This is the whole kernel
    diff.** `_route` (`:237-245`), `_deliver_and_rotate` (`:254-280`), `compile_bundles` (`:91-141`), `tick` (`:282-307`)
    are NOT touched.
  - `:28-33` header "EQUATION OWNERSHIP" paragraph and `:52` distinct-from line: amended (the LIF step now lives in the
    LIF plug-in; see 1.6 disclosure).
- `src/snn_data_lake/reservoir/kernel_state.py`
  - `:56-62` `FIELDS`: unchanged (S0 + whatever D11/D1 add); new `MODEL_FIELDS` declaration read from the registry.
  - `:80-100` `__init__`: optional `extra_fields` argument (lazy allocation, 128-byte aligned via `_aligned_zeros`).
  - `:108-118` `to_blob`, `:126-148` `from_blob`: frame name chosen by field set; restore-as-LIF migration.
- `src/snn_data_lake/gates/replay_gate.py` `capture` (`:65-85` region, params dict at `:78-88`) and `restore` params
  compare (`:125-150` region, `:140-146`): add the model registry fingerprint (names + params of the models in use)
  to the asserted parameter dict, so a snapshot restored into a kernel with a different reset is REFUSED.
- `src/snn_data_lake/engine/brain.py` `:277-286` (`Brain.__init__` kwarg `neuron_models`), `:6455-6475` (`make_brain`
  docstring + pass-through), and the posed-problem construction sites `:5538-5637` that build `OwnedPartDReader`
  (spec handed down; exact line fixed at build, after D11/D1).
- `src/snn_data_lake/readout/posed_problem.py:62-90` (`OwnedPartDReader.__init__`: accept and forward the spec),
  `src/snn_data_lake/instruments/g5_part_d_cells.py:182-198` (`_Drive`), `src/snn_data_lake/instruments/g5_readout_cells.py:700-720`
  (`pd_pool`), `src/snn_data_lake/reservoir/recurrent_pool.py:582-602` (`KernelLsmPool.__init__` option),
  `:624-636` (`_start`: write `model`, pass `models`), `:770` (`apply_join`: read the record's model, default lif),
  `:922` (`make_pool` pass-through).
- `src/snn_data_lake/growth/neuron_zoo.py` (926 lines): `:94-268` per-cell adapters, `:289-352` `NeuronZoo`/
  `make_neuron`/`sample_population`, `:353-` `Population` + `_worker_ladder` + `_step_serial` -> replaced by the SoA
  registry (section 3); `:77-80` the four input-scale constants -> derived (section 3, P1).
- Importers re-pointed (section 3): `growth/heterogeneous_microcircuit.py:42,136-160,284,333`;
  `readout/interaction_learning.py:481-497`; `growth/brian2_backend.py:78-80`; `gates/amdahl_gate.py:18,116`;
  `__init__.py:512,832`; comment-only mentions `gates/docs_only_battery.py:503`, `gates/gradient_claim_gate.py:1752`,
  `gates/policy_manifest.py:285,319`, `instruments/attention_schema.py:255`, `instruments/joint_mask_search.py:34`,
  `instruments/memory_diagnostic.py:125,260`, `instruments/world_red_probe.py:89,191`, `plasticity/r_stdp.py:125,164`,
  `reservoir/cortical_microcircuit.py:352`.
- `docs/POLICIES.md` P2 "Worked merge" paragraph names `growth/neuron_zoo.py` as the worked merge: the module and the
  name SURVIVE (that is why the registry is merged INTO it rather than into a new file), and the paragraph's quote
  ("IMPORTS the existing neuron modules and puts a thin adapter in front of each") becomes stale -> owner-visible
  one-line dated amendment proposed to the reviewer, NOT self-applied (open question Q5).

### 1.5 Stack order (all kernel_tick / kernel_state changes, one head, builder-1)
D11 (recording flag on KernelState) -> D1 (unit slots + active bit) -> **D4 (this row, third)** -> D6 (int8 weights in
`compile_bundles`) -> D5 (synaptic trace in delivery) -> P5ROUTE v2 (`_route`).
- **What D4 uses from D11 (D-354; interface FIXED by D11 PREREG section A1.I, cited, not restated beyond use):**
  `KernelState.observer` (None = OFF; called by `KernelTick.tick` once per tick as `obs(kt, fired)` after the rotate),
  `TickTrace` (the one recorder: `tr = TickTrace(); state.observer = tr`), `TickTrace.compare(a, b, *, expect_ticks)`
  and `TraceRefused`. D4 adds NO second hook (P2): no plug-in-level recorder, no fixture tap. Plug-ins never read the
  observer (a recording mode must not change dynamics -- a test asserts trains equal with a `TickTrace` installed vs
  `observer = None` under a mixed assignment). D4 is a consumer under D11's A1.R pairing rule: if D1 does not pair with
  D11, D4's R1/R6 checks are the pairing evidence.
- **What D1's active bit means for D4 (D1 as relayed: the bit gates units ONLY through each partition's member list
  `_members`, built in `KernelTick.__init__`; D1 leaves the bodies of `_propagate`, `_route`, `_deliver_and_rotate`
  untouched):** a plug-in sees an inactive slot NEVER. D4's groups are DERIVED from D1's list, not from the index
  space: `self._groups[p] = [(k, members[p][model[members[p]] == k])]`, computed on the line right after
  `self._members` is built, from `self._members[p]` only. So D4 re-implements no active mask and reads no `active`
  field; whatever D1 excludes from `_members` is excluded from every model group by construction. Wherever D1 rebuilds
  `_members` (construction today; a slot flip if D1 adds one), the groups are rebuilt by that same code path, as one
  derived structure (a test asserts `concat(groups[p]) == sorted(members[p])` after every rebuild, and that an
  inactive slot's `v` and extra fields stay byte-unchanged across ticks). A slot that becomes active gets its model's
  rest values in its extra fields at activation (a test asserts it does not inherit a pruned unit's `a`/`w`/`u`/`y`).
  With one model the single group IS `self._members[p]` (the same array object), so D1's list is used exactly as
  HEAD+D1 uses it.
- **What D6 will see:** `_propagate`'s dequantization line (`cur = inj / scale`) stays at the call site, in one place,
  so D6 changes it once (per-group int8 scale, int32 accumulation) without touching any plug-in; the plug-in contract
  takes `cur` as a float current in LIF units, whatever produced it. D6 must re-record the HEAD fixtures it changes;
  D4's fixtures are recorded before D6 and are not D6's parity oracle.
- **What D5 will see:** nothing in `_propagate`; D5 edits `_deliver_and_rotate`. `fired` keeps its meaning (sorted
  post spikes of the tick), so a post-spike trace update reads the same array.
- **P5ROUTE v2:** `_route` untouched; its route bench drives `KernelTick` with the default (LIF) models, so its timings
  include D4's dispatch overhead -- measured in section 7 so P5ROUTE can subtract it.

### 1.6 Disclosed pre-existing divergence (found while reading; changes nothing in Phase A)
`kernel_tick.py:28-30` says the kernel step is "the VECTORIZED form of `growth/lif_neuron.py`". It is not quite:
`LIFNeuron.step` (`lif_neuron.py:31-44`) CLAMPS `v = v_reset` and integrates nothing while refractory and leaks toward
`v_rest`; the kernel keeps integrating during refraction (only firing is gated) and has no `v_rest`. They agree only at
`refrac_ticks = 0`, `v_rest = 0` (the `KernelLsmPool` host policy, `REFRAC_TICKS = 0`). D4's LIF plug-in follows the
KERNEL (byte-identity is to HEAD's tick, not to LIFNeuron). The zoo's "lif" kind therefore changes semantics when it
moves onto the kernel at `refrac > 0`; reported in section 3 and as Q3.

## 2. Existence check BEFORE proposing anything new (P2)
- **graph-exists.js** (run 2026-11-06 from the SNDL repo). Known positive first: "heterogeneous neuron population"
  -> `growth/neuron_zoo.py` L1 as hit 1 (the detector fires on the known incumbent). Then: "pluggable neuron dynamics
  integrate fire" -> adex_neuron, lif_neuron, quality_diversity.SpikingPolicy, spiking_pid, cortical_microcircuit,
  gwt_deep, brain_native_selfbuild (all per-object or fixed-population steppers; none is a per-unit plug-in table over
  KernelState); "neuron model factory" -> hodgkin_huxley, heterogeneous_microcircuit, izhikevich_neuron, **neuron_zoo**,
  srm_neuron; "vectorized ALIF adaptive threshold kernel" -> alif_neuron, h01_ingest._lif_defaults,
  **kernel_tick._propagate**, deep_stdp, recurrent_pool.fingerprint; "Izhikevich vectorized" -> NO LEXICAL MATCH
  (UNKNOWN, not absence; source read: `izhikevich_neuron.simulate` is a scalar batch loop, not an SoA step).
- **grep (known positive: `neuron_zoo` hits its own file and its 4 real importers):** real importers of
  `growth/neuron_zoo` = `growth/heterogeneous_microcircuit.py:42` (`Population`), `readout/interaction_learning.py:487`
  (lazy, opt-in `readout_zoo`), `growth/brian2_backend.py:78-80` (class-path strings in a contract list), the
  `__init__.py:512,832` registries; everything else is a comment/distinct-from mention. `tests/` has no direct import.
  `engine/brain.py` imports none of it (confirms D-351). `brain.py:5891` explicitly treats a learner with `readout_zoo`
  as an unbound effect and `posed_problem.py:102-106` refuses it on the owned path.
- **Other neuron-model code found:** `growth/basic_components.py:51` `Node` Protocol (BrainCog-adopted composition
  palette, per-object `step/reset`, EXEMPT permanent); `heterogeneous_microcircuit` (EXEMPT permanent "PALETTE
  EXAMPLE", `dormancy_gate.py:429`); `reservoir/cortical_microcircuit.py` (fixed 8-population PD circuit, own stepping,
  declared distinct at `kernel_tick.py:48`); equation owners `lif_neuron`, `alif_neuron`, `adex_neuron`,
  `izhikevich_neuron`, `resonate_and_fire`, `srm_neuron`, `dendritic_neuron`, `autapse_neuron`, `hodgkin_huxley`.
- **Disposition: MERGE, not a new mechanism.** The SoA registry replaces `neuron_zoo`'s adapters INSIDE
  `growth/neuron_zoo.py` (one registry survives; the module P2 already cites keeps its job "one heterogeneous population
  behind a single contract", now over SoA fields). `basic_components.Node` is a per-object composition protocol for
  the palette examples, a different job (composition demo, not the substrate tick); it is not merged, and
  `heterogeneous_microcircuit` moves onto the SoA registry (section 3) so no palette example keeps a second population
  stepper. No new module is created by this row; the plug-in functions live in `neuron_zoo.py`, citing each equation
  owner (kernel_state.py:12-18 P2 disposition: the model modules survive as EQUATION OWNERS).

## 3. P2 retirement of `neuron_zoo`'s per-cell population (each unique capability ported first or dropped with reason)
| zoo kind / part | disposition | how / why |
|---|---|---|
| `lif` | PORT (= kernel LIF) | byte-identical to HEAD `_propagate`; semantic change vs `LIFNeuron` at refrac>0 disclosed (1.6) |
| `alif` | PORT | field `a`; `a *= rho` every tick, effective threshold `thr + beta*a` computed, `thr` NEVER written (D3 owns `thr`); parity vs `ALIFNeuron` at refrac=0 |
| `adex` | PORT | field `w`, `exp` term in float32 on v in mV; parity vs `AdEx` |
| `izhikevich` | PORT (opt-in, guarded) | field `u`; dt=0.5 sub-update as the adapter; elementwise NaN/1e6 guard -> rest |
| `resonate` | PORT | field `y` (second coordinate of the resonator); parity vs `ResonateFire(10.0)` |
| `srm` | PORT as soft-reset variant **iff** its eta kernel is exponential (read `srm_neuron.py` at build, recorded before data); else DROP with the reason recorded | the zoo adapter's event API has no SoA form other than a kernel-as-trace |
| `autapse` | PORT as edges, not as a model | a delayed self-loop is a `Synapses` edge (u->u, delay d) the one compiler already handles; parity vs `AutapseNeuron(delays=(1,2,3))` |
| `dendritic` | DROP here, owed to D10 | needs a second (apical) input channel into the kernel = D10's apical-entry row; equation owner `dendritic_neuron.py` stays; named, not lost |
| `hh` | DROP | opt-in, excluded from SAFE_KINDS, zero callers ever select it (grep `kinds=` callers: none name `hh`); a 1-tick HH needs sub-stepping the kernel does not have; equation owner stays |
| `Population` + `_worker_ladder` + `_step_serial` (measured thread crossover for per-object stepping) | DROP | superseded by KernelTick partitions + threads (determinism-gated); with no per-object population left there is nothing to step; its measured crossover table is kept as text in the module history |
| `_ADEX_SCALE` 1500, `_RES_SCALE` 130, `_HH_SCALE` 45, `_IZHI_SCALE` 55 (P1 hardcodes) | DERIVE | each = model rheobase / LIF rheobase (thr), computed deterministically from the model's own parameters at registry build (bisection on constant current); old constants reported beside the derived values, not required equal |
| `make_neuron`, `sample_population`, `SAFE_KINDS`, `DEFAULT_KINDS` | REPLACE | `sample_population` becomes a KernelState builder with the round-robin `model` assignment; `SAFE_KINDS` keeps its meaning (finite models) |
Importers: `heterogeneous_microcircuit` -> its LIF/Izhikevich/AdEx cells become model ids on one KernelTick (an
EXEMPT-permanent example; its self-check numbers change and are re-recorded with that disclosure);
`interaction_learning` opt-in `readout_zoo` (`:481-497`) -> an 8-unit SoA pool, round-robin SAFE kinds, 32 ticks,
total spikes (default `readout_zoo=None` path byte-identical, test-asserted; `move_gate.py:1662` fixture kept green);
`brian2_backend.py:78-80` contract strings updated to the surviving class paths; `amdahl_gate.py:18,116` per-object
path list updated; `__init__.py` entries unchanged (module survives). Every per-kind port owes its parity A/B (section
4 R4) BEFORE its adapter is deleted; a port that fails parity keeps nothing: its kind is DROPPED with the measured
first-divergence recorded, never kept as an adapter (no dual path, P2 merge guard).

## 4. P8: reachable REDs, a non-method control, and the engine comparison

### Phase A (lands the interface; one-shot fixed checks, P1 amendment item 3: no inference across seeds)
- **Fixtures are recorded at HEAD before the refactor commit** (commit order: fixtures + tests that pass on HEAD ->
  refactor). Fixture set: (F1) the `tests/test_kernel_tick.py` nets (64 units, 512 random edges, delays 1-5) at
  P in {1, 2, 8}, T in {1, 4}, refrac_ticks in {0, 2}, 300 ticks, one pre-drawn drive; (F2) `KernelLsmPool` at
  `PD_POOL_CONFIG` for recording seeds 9101, 9102, 200 steps on a pre-drawn drive; (F3) the h01-ingested population
  (W2 of P5ROUTE) 200 ticks. Recorded per tick: `fired.tobytes()`; at end: every KernelState array's bytes, the
  accumulators, ring contents, `fingerprint()` (F2). sha256 of the fixture file posted with the freeze.
- **The train is read ONLY through D11's interface (D11 PREREG A1.I, exactly):** each arm's `KernelState` gets a
  `TickTrace` installed before its first tick (`tr = TickTrace(); state.observer = tr`; a pool-hosted arm uses
  `pool._kt.state.observer = tr`, never also the pool-level `observer` property), the check is
  `TickTrace.compare(a, b, expect_ticks=N)` with N = the fixture's tick count (300 for F1, 200 for F2/F3), and every
  check restores `state.observer = None` on exit (try/finally). `TraceRefused` is the refusal (empty, partial or
  non-contiguous record) and reads VOID, never PASS; an `AssertionError` from `compare` is a parity FAILURE (distinct).
  End-run state (KernelState arrays, accumulators, rings, `fingerprint()`) is compared directly after the last tick,
  not through the observer (`TickTrace` records `fired` bytes only; no second recorder is added).
- **R6 (D11's red, in every D4 check):** the same R1 / R2 / replay check run with the flag OFF (`state.observer = None`,
  no `TickTrace` installed, so both records stay empty) must raise `TraceRefused`. Test:
  `test_neuron_dynamics_identity.py::test_flag_off_refuses`, one per check family.
- **The golden arm.** HEAD has no observer, so golden rows are recorded by `TickTrace` on the D11 head (D11 is
  byte-neutral against 2f5a9c22 by its own row) in a throwaway sibling worktree, saved as `(tick, bytes)` rows with
  their sha256, and loaded for `compare` with `TickTrace.from_rows(rows)` -- the ONE way to build a trace from
  recorded rows (D11 amendment A2, ruled for Q9; P2). No stand-in object and no direct `__call__` feeding. In-process pairs (R2's wrong-reset vs LIF, replay continuations,
  mixed-assignment ON/OFF) compare two live `TickTrace`s directly.
- **Known positive for the fixtures:** each fixture has total fired > 0 AND at least one unit that fires >= 2 times
  AND (refrac case) at least one crossing that refraction blocks -- asserted, else the fixture is VOID (a reset red on
  a silent net is vacuous).
- **R1 (identity):** the LIF plug-in reproduces F1-F3 byte for byte. A single differing byte -> Phase A fails and the
  refactor is not landed.
- **R2 (wrong-reset plug-in must FAIL replay, reachable):** three constructed wrong plug-ins, each differing from
  LIF only in `reset`: (a) no reset; (b) `v_reset + 0.5*thr`; (c) correct reset except for the highest-index fired
  unit of each tick (the subtle forger). Each must (i) differ from the F1-F3 fixture trains/state (byte compare), and
  (ii) have a snapshot captured under LIF REFUSED by `replay_gate.restore` into a kernel running it (params mismatch
  on the model fingerprint). Plus (iii) the replay gate's own criterion on a mixed assignment: capture at tick 100,
  continue to 200, restore, continue -> byte-identical; the wrong-reset kernel's continuation from the same state
  must differ. Both continuations are recorded by a `TickTrace` installed on the restored state (`from_blob` returns
  the flag OFF, per A1.I, so it is re-installed after `restore`) and compared with `TickTrace.compare(a, b,
  expect_ticks=100)`; the wrong-reset arm must raise `AssertionError` (the red fires as a parity failure, NOT as a
  `TraceRefused`, which would mean the instrument recorded nothing); observers reset to None on exit. **If any of R2 (a)-(c) does not fire, the red is deleted, not weakened, and the row's replay claim is
  not made** (D-352).
- **R3 (determinism per plug-in):** `determinism_gate`'s T-sweep at its constructed P=8 for each ported model alone
  and for the round-robin mix: trains byte-equal across T in {1..16} and end membranes byte-equal; the gate's existing
  float32-accumulation broken arm stays in the same command (unchanged).
- **R4 (port parity, per kind):** SoA plug-in vs its equation owner, one unit per drive level, 5 constant drives
  spanning 0.5x-3x the derived rheobase, 1,000 ticks, refrac 0: PASS iff spike ticks match exactly for >= 99% of
  reference spikes and the first divergence tick is reported (float32 SoA vs float64 per-cell is the disclosed cause).
  Red: a plug-in with its adaptation term zeroed (ALIF `beta=0`, AdEx `b=0`, Izhikevich `d=0`) must FAIL this parity on
  at least one drive -- else the parity check is blind for that kind and the kind is DROPPED.
- **R5 (lazy fields keep the frame):** a pure-LIF KernelState's blob is byte-identical to HEAD's for F2; a mixed one
  saves under the new frame name; a HEAD-frame blob restores into the new code as all-LIF and ticks byte-identical.

### Phase B (the engine comparison; runs only after Phase A lands on int3, its own LIGHTRUN posts)
- **Arms (same units n, same pre/w draws, same w_in, same readout, same ticks, same recording seeds):**
  PURE = all LIF. MIXED-R = the method's assignment rule R: units ranked by their input-drive norm (row L2 norm of
  `w_in`), split into K equal-count bands in rank order, band j gets SAFE port j in registry order (data-keyed, not an
  index range of the layout; K and the kinds = the ports that passed R4). SHUF = the SAME per-kind counts as MIXED-R,
  assigned by a seeded permutation (seed = recording seed + 7_000_000) -- the control that is not the method.
  Disclosure: if R were itself random, SHUF would equal it in distribution; R is deliberately structured so SHUF tests
  the assignment and PURE tests heterogeneity.
- **Endpoint:** the held-out score of `OwnedPartDReader` on the posed problem fixed at freeze (Q1), dev split only
  (the SHD TEST split is spent; Part D's own problem uses its registered held-out episodes), paired per seed:
  d1 = MIXED-R - PURE, d2 = MIXED-R - SHUF. One-sided, Bonferroni alpha = 0.05/2 = 0.025 per endpoint.
- **Sample size (P1 amendment):** measured SD from a pre-registered PILOT, seeds 9401-9406 (6 paired seeds, all three
  arms), SD_d = max(SD(d1), SD(d2)). Claimed effect delta = 0.02 absolute held-out accuracy (a disclosed session call;
  Q2). Fixed-sample target n0 = ceil(((1.960 + 0.8416) * SD_d / delta)^2), power .8 at alpha .025. Sequential design =
  `lanes\tickets\P5-route\seq_sim.py` (sha pinned at freeze) unchanged in form: looks at ceil(n0/2) and n0, cap
  ceil(1.1 x 1.5 x n0), Lan-DeMets O'Brien-Fleming spending per endpoint, non-binding futility taken only at a look whose
  mde (from SD_d) <= delta, boundaries by Monte Carlo (rng 20261106 x 10,000), the guard (planted null FPR <= 1.5 alpha,
  planted delta power >= .80) ENFORCED before the campaign. Counted seeds 9500 + r. If n0 > 60 the campaign is
  INCONCLUSIVE-BY-DESIGN at this scale and is not run (recorded; it goes to g5-integrator as a heavy row or waits).
- **Dispositions.** d1 AND d2 cross -> credit "assignment R helps the engine at n units" (scale-dependent, P8 amendment);
  d1 crosses, d2 does not -> credit heterogeneity only, R is a NULL (record, `scale-retest` at 10x units, then delete
  R); d1 does not cross at a look with mde <= delta -> NULL for heterogeneity: NULL-RECORD (axis = UNITS, a capacity
  mechanism; units, ticks, seeds, mde), off the live path (the factory default stays pure LIF, which it already is),
  ONE 10x-units re-test before the non-LIF ports are deleted; a measured HARM (d1 past -delta at the boundary) ->
  delete the non-LIF ports without re-test; underpowered -> INCONCLUSIVE, no deletion. The interface itself is deleted
  with the last non-LIF port (a one-model registry is P3 shape 7).

## 5. P3 runtime-use check (D-351 method), before and after
Throwaway `NORD_HOME` (fresh temp dir, never the live lake), `NORD_PERSIST=0`, a `cProfile`/`sys.setprofile` counter
on calls into `reservoir/kernel_tick.py` and each plug-in function, one `make_brain(seed=...)` run of 800 ticks with
nights. **Known positive first:** `criticality_regulator` calls counted > 0 in the same run (D-351's positive), else
the instrument is blind and the check is VOID. **Prediction from reading (stated before data):** the default run
reaches `KernelTick._propagate` ZERO times, because the Brain constructs a `KernelLsmPool` only on a `posed_problem`
event (`brain.py:5564`); so the check posts ONE posed problem through the Brain's own event route and must then count
`_propagate` > 0 AND the LIF plug-in's `integrate` == `_propagate` calls (every propagate goes through the plug-in, no
bypass). If no posed problem can be driven inside a LIGHT run, the row reports the plug-in path UNCERTAIN on the live
brain, lands Phase A only as kernel refactor, and Phase B's engine claim is not made (charge, not reachability).
After Phase B, a mixed brain (`make_brain(neuron_models=MIXED-R spec)`) must count every ported plug-in's functions
> 0 in that run. `method_dormancy_gate` must stay green with no new `EXEMPT_METHOD` row (if it reds, report, do not
exempt).

## 6. Tests, per-commit gate, run class
**Tests to write (tests/):** `test_neuron_dynamics_identity.py` (R1 on F1-F3; fixture known-positive asserts);
`test_neuron_dynamics_reset_red.py` (R2 a-c, all three must fail; replay restore refused); `test_neuron_registry.py`
(contract: elementwise-only check by running each plug-in on a permuted index and asserting the permuted result;
no attribute state; params frozen; unknown model id refused; inactive-unit exclusion once D1 is in; reactivated slot
rest values); `test_neuron_ports_parity.py` (R4 per kind + its neutered red); `test_kernel_state.py` additions (R5
lazy fields, frame names, migration both ways); `test_recording_flag_mixed.py` (trains equal with D11's flag on/off);
`test_interaction_learning` default-path byte identity; `heterogeneous_microcircuit` self-check re-recorded.
**Per-commit gate (every commit, in the CPU gate venv 3.14t; Q6 confirms the interpreter):**
`set PYTHONUTF8=1 & set PYTHONPATH=src & set NORD_PERSIST=0 & set NORD_HOME=<fresh temp dir>` from
`D:\AI-project\lanes\b1-d4-dynamics-1106`, interpreter `D:\AI-project\spiking-neural-data-lake\.venv-lake\Scripts\python.exe`:
1. `-m snn_data_lake.gates.method_dormancy_gate` (P3, per method)
2. `-m snn_data_lake.gates.dormancy_gate` (P3, per module; `heterogeneous_microcircuit` row unchanged)
3. `tools/p6_gate.py --assert` and `tools/p6_gate.py --self-check` (P6)
4. `tools/red_reachability.py --assert`
5. `-m snn_data_lake.gates.determinism_gate --assert` (with the per-plug-in arms of R3)
6. `-m snn_data_lake.gates.replay_gate --assert` (with the model-fingerprint params)
7. `-m snn_data_lake.reservoir.kernel_state` and `-m snn_data_lake.reservoir.kernel_tick` self-checks;
   `-m snn_data_lake.growth.neuron_zoo` self-check
8. `-m pytest tests/test_kernel_tick.py tests/test_kernel_state.py tests/test_recurrent_pool.py
   tests/test_replay_hydration_instrument.py tests/test_r2_replay_hydration.py tests/test_binlog_resident_replay.py
   tests/test_g0c_learner_persists.py tests/test_r2_sleep_redo.py tests/test_neuron_*.py -q` (exit code read directly,
   never through a pipe -- the 2026-10-04 commits-on-red lesson)
9. `-m snn_data_lake.gates.gradient_claim_gate` (the zoo's `GRADIENT_CLAIM` entry moves with `_train`'s replacement)
   and `-m snn_data_lake.gates.amdahl_gate --self-check` (its per-object path list changed), and the integrator's
   shard plan (D-348/D-349) for the full battery on the stacked head.
**Run class: LIGHT** for every Phase A check and for the P3 check: one python process at a time, < 4 min, < 4 GB peak
tree RSS (measured; > 4 GB -> heavy -> g5-integrator), throwaway home, never the live lake; HEAVY-RUN.lock and
GATE-LIVE.txt checked absent in a separate tool call right before each python call; board LIGHTRUN start/end posts.
Phase B seeds: LIGHT per seed only if the pilot's measured per-seed wall time and RSS fit; otherwise the campaign goes
under g5-integrator's lock.

## 7. Pre-mortem
- **Indirection cost in the hot loop.** Dispatch is O(P x K) Python calls per tick (not per unit), but at P=1 and small
  pools the extra calls and the `cur` temporary may still show. MEASURED with P5ROUTE v1b's method reused unchanged
  (noise floor sigma1 -> k*, STUB-vs-STUB negative control, planted busy-wait control) at the PD pool width and W2:
  endpoint cost = median(T_D4 x k*) / median(T_HEAD x k*) - 1 with HEAD = the 2f5a9c22 kernel in a sibling throwaway
  worktree. **Bar: cost <= 5% (P5b criterion 1's own "hot" line).** Above it: one redesign (bind the plug-in callables
  to locals once per tick, avoid the `cur` copy), re-measured; still above -> Phase A is NOT landed and the result is
  recorded (no LIF fast path beside the plug-in: that would be two copies of the LIF step, P2).
- **Byte-identity broken by an innocent rewrite** (`inj / scale` computed as float32, `astype` moved, `np.where`
  instead of masked assignment) -> R1 catches it; the plug-in reproduces the HEAD expression literally.
- **Fingerprint/frame drift** from adding fields -> lazy fields (1.3) keep pure-LIF crcs; recorded `boundary`/crc
  values in tests and evidence are compared, not re-derived.
- **Float32 stiffness** (AdEx `exp`, Izhikevich quadratic) -> R4 first-divergence tick; NaN containment elementwise;
  a numpy SIMD-vs-scalar-tail difference in `exp` cannot vary with thread count at fixed P (partition composition is
  fixed), so R3 still holds; it CAN differ across P -- not claimed.
- **Units mismatch in one `v` field** (AdEx/Izhikevich in mV, LIF in threshold units) -> readout reads only `fired`;
  instruments that read `v` as an activity scale (e.g. carried-state reads) must be listed at build; any that mixes
  models' `v` is reported, and Phase B's readout uses spikes only.
- **D3 conflict on `thr`:** ALIF never writes `thr`; if D3 lands a per-partition threshold, ALIF's effective threshold
  composes as `thr + beta*a` on D3's `thr`. A test asserts ALIF leaves `thr` bytes untouched.
- **D1 rebase conflict** in `__init__`/`_propagate` -> D4 rebases onto D1 and re-runs R1-R5 on the rebased head;
  the groups are derived from D1's `_members` on the line after it is built, so the hand-off is that one list.
- **P3 prediction wrong in the other direction** (`_propagate` already called by the default run) -> recorded; the
  check's claim is the count, either way.
- **Phase B effect smaller than delta / huge n0** -> INCONCLUSIVE-BY-DESIGN, recorded with mde, no deletion.
- **The comparison measures a scratch-pool artefact** -> only the Brain-owned Part D endpoint credits (section E).

## 8. Open questions for the reviewer
- Q1. Which registered posed problem (`instruments/taught_problems.PROBLEMS` id) and which Part D arm/mode is Phase B's
  endpoint? Proposed: the one G5 Part D already registers for `pd_pool` (`PD_POOL_CONFIG`), fixed at freeze.
- Q2. delta = 0.02 absolute held-out accuracy is a session call. Accept, or derive it from the problem's solved
  predicate margin (P4d) or from the pilot's PURE between-seed SD?
- Q3. The zoo's `lif` (and `alif`) kind clamps during refraction (`lif_neuron.py:31-35`); the kernel does not. Accept
  the kernel semantics as the surviving LIF (P2: one LIF), with `LIFNeuron` staying equation owner until its own
  cutover parity A/B, or must D4 port the clamp as a model option (which would be a second LIF variant)?
- Q4. `dendritic` deferred to D10 and `hh` dropped: agreed, or must `hh` be ported with sub-stepping now?
- Q5. POLICIES.md P2's "Worked merge" quote about `neuron_zoo` becomes stale when the adapters go. Owner-visible
  one-line dated amendment, or leave the quote as history with a pointer?
- Q6. Confirm the per-commit gate interpreter: `spiking-neural-data-lake\.venv-lake` (3.14t, as `tools/p6_gate.py:3`
  names) or the integrator's CPU gate venv path if different.
- Q7. Frame naming with D1: D1 adds `active` (a layout change -> new frame). Should D4's model-field frame be D1's
  successor name (`v3`) or a field-list-keyed name (`kernel_state.v2+model,a`)? D4 proposes field-list-keyed so the
  pure-LIF frame never changes with model additions.
- Q9. CLOSED (ruled 2026-11-06): D11 adds `TickTrace.from_rows(rows: Iterable[tuple[int, bytes]]) -> TickTrace`
  (D11 amendment A2) as the one loader; D4's golden arm uses it (section 4).
- Q8. Is a refactor that is byte-identical (Phase A) allowed to land before Phase B runs, given P3 shape 7 (a registry
  with one plug), with the dated condition "retired if Phase B is not run before the next pushed arc"?

## A1. Amendment 2026-11-06 17:27 CT (answers g5-reviewer-3 CHALLENGE #8607 on sha d89f782fd300; BEFORE any D4 data)
Append-only: the text above is kept verbatim and read through this amendment; where they conflict, A1 wins. Each
cited line was re-read at 17:27 CT: PREREG :26-28, :121, :246, :307-308, :323-324, :385; `run_selfchecks.py:229`;
`recurrent_pool.py:1168-1185`; `g5_readout_cells.py:709-720`; POLICIES.md :274-279; and the owner-module importers
(grep: `alif_neuron`, `resonate_and_fire`, `srm_neuron`, `autapse_neuron`, `dendritic_neuron`, `hodgkin_huxley` are
imported by `growth/neuron_zoo.py` ONLY; `adex_neuron` and `izhikevich_neuron` also by `heterogeneous_microcircuit`).

**A1.S. The row is SPLIT (answers B3, and shapes B1/B4).** Weighed against B1 and B4: splitting is the only form in
which every landed line has a consumer at merge, so it is taken.
- **Phase A (this PREREG, for GO now):** the plug-in contract in `kernel_tick.py` with ONE plug-in, LIF,
  byte-identical to HEAD; the behaviour fingerprint in `replay_gate` (A1.B5). Nothing else lands. Phase A does NOT
  touch `kernel_state.py` (no lazy fields: LIF needs none), `engine/brain.py` / `make_brain`, `posed_problem`,
  `g5_*`, `recurrent_pool.py`, `growth/neuron_zoo.py`, any equation-owner module or any zoo importer. Phase A touch
  points = `kernel_tick.py:182-203` (`models=None`; only the LIF plug-in accepted), `:206-235` (`:226`, `:230`, `:232`
  move into the LIF plug-in, the rest stays at the call site), `:28-33` and `:52` (header text); `replay_gate.py`
  capture/restore params (A1.B5). Its checks: section 4 R1, R2 (as amended by A1.B5), R3 for LIF only, R6, and the
  section 7 tick-cost bar (<= 5%). R4, R5 and all of section 4 Phase B leave Phase A.
- **Phase B (its own amendment, A2 or later, its own GO + AGREE, frozen before ITS data):** the non-LIF ports into
  their owner modules, the `make_brain` factory and spec, the zoo retirement, the comparison, and the binding terms
  in A1.B2 / A1.B4 / A1.N below. Q1 (the endpoint) moves to it; the sequential campaign freezes only with it.
  Sections 1.2-1.4's factory, lazy-field and zoo text, section 3, R4, R5 and section 4 Phase B are DRAFT for Phase B
  and are not part of Phase A's GO.

**A1.B1. ONE P3 disposition (replaces :26-28, :323-324's "lands Phase A only as kernel refactor", and :385).**
No non-LIF plug-in lands until Phase B's pilot has run it on the posed path. At Phase A's merge the only plug-in is
LIF, which `_propagate` calls on every reservoir tick, so the plug-in function itself is CALLED and is the reservoir's
membrane step. What has no second consumer is the generality (the `models=` option with one plug). That generality
carries a **dated exemption** (POLICIES :278-279, "exempt -- awaiting a prerequisite"; precedent D-354):
disposition `wire`, reason "plug-in contract awaiting D4 Phase B (non-LIF ports + pilot on the posed path)",
`since` = the int3 sha Phase A lands on, expiry = the closing record of the next pushed arc after the one Phase A lands
in; recorded in `kernel_tick.py`'s header beside EQUATION OWNERSHIP and posted on the board. Disclosed:
`dormancy_gate.EXEMPT` keys whole modules and `kernel_tick` is reachable, so no gate row can carry it; it is
review-enforced, as D-354's was. **Retire arc:** if by the expiry Phase B's pilot has not run on the posed path, or
Phase B is not GO'd, or n0 > 60 / INCONCLUSIVE-BY-DESIGN means Phase B does not run, Phase A is REVERTED: the LIF step
is inlined back into `_propagate`, R1 proves the revert byte-identical, and the replay behaviour fingerprint goes
with it unless another consumer needs it. "Lands as a kernel refactor" with no date is withdrawn. If the section 5 P3
check cannot drive a posed problem LIGHT, it runs under the integrator's lock; it is never skipped, and the expiry
still binds.

**A1.B2. A Phase B win changes the live brain (binding on the Phase B amendment).** On the credit branch (d1 and d2
cross), Phase B's landing commit makes MIXED-R the `make_brain()` default (P2: one assignment survives; the pure-LIF
default retires in that commit, no flag), and the section 5 runtime count is run on a BARE `make_brain()` (the
daemon's call), counting every ported plug-in's functions > 0. On the heterogeneity-only branch, the Phase B
amendment must name, before its data, which rule becomes the default (SHUF, the only other rule measured not worse),
or record "no default change -> ports retired after the 10x re-test".

**A1.B3.** Answered by A1.S: Phase A for GO now; Phase B (with Q1) by its own amendment.

**A1.B4. P2 "exactly one mechanism".**
- **Phase A scope, stated exactly: "one LIF mechanism in the KERNEL".** The LIF plug-in lives in `kernel_tick.py`,
  which already declares itself the vectorized LIF owner (`:28-33`). `growth/lif_neuron.py`'s scalar step is NOT
  delegated in Phase A because the two differ during refraction (section 1.6, Q3); that gap predates D4 and is the
  T013 cutover debt (`kernel_state.py:12-18`), disclosed, not claimed closed. Not claimed either: the faculty LIF/ALIF
  copies (`plasticity/eprop_kernel`, `rsnn_encoder`, `prefrontal_executive`, `infra/nengo_bridge`, per-object
  faculty pools) retire at cutover. **`_FloatTwin.step` (`recurrent_pool.py:1168-1185`), an inline float32 LIF copy,
  is EXEMPT-as-red:** it is the float-accumulation broken twin and exists to DIVERGE (float32 cumsum delivery,
  unseeded order); porting it onto the plug-in would void the control (P8's contaminated control). It is named in the
  Phase A header text as the one kernel-adjacent LIF copy kept on purpose.
- **Phase B binding, where the arithmetic lives:** each port's arithmetic is a vectorized SoA function in its
  equation OWNER module (`alif_neuron.py`, `adex_neuron.py`, `izhikevich_neuron.py`, `resonate_and_fire.py`,
  `srm_neuron.py`); the owner's scalar `step` delegates to it as a one-unit call (parity test: scalar-before vs
  scalar-after, byte-equal); the registry entry only points at that function (T013 `kernel_state.py:12-16`: the
  owners' dynamics "run over SoA slices"; POLICIES :222). No dynamics live in `neuron_zoo.py`.
- **Phase B binding, a disposition per owner:** alif, adex, izhikevich, resonate -> PORT as above; srm -> PORT iff
  its eta kernel is exponential, else RETIRED (module deleted with the zoo adapters, reason recorded); autapse ->
  RETIRED, its capability carried as LIF + self-edge built by the ONE assignment function (A1.N4), parity A/B first;
  dendritic -> dated EXEMPT `wire` to D10 (apical entry), expiring at D10's merge, RETIRED if D10 does not consume it;
  hodgkin_huxley -> RETIRED (deleted): zero consumers once the adapters go, never selected ("equation owner stays" is
  withdrawn). **Withdrawn: "dormancy_gate unchanged".** Removing the adapters orphans these six modules, so each
  disposition lands IN THE SAME commit as the adapter removal, or `dormancy_gate` reds; that red is expected and is the
  check.
- **Phase B binding, the two real zoo importers (D-361):** `growth/heterogeneous_microcircuit.py:42` (`Population`) ->
  PORT onto one KernelTick with per-unit model ids (its EXEMPT-permanent row `dormancy_gate.py:429` kept; re-recorded
  self-check disclosed). `readout/interaction_learning.py:487` (opt-in `readout_zoo`) -> RETIRED: refused on the
  owned path (`posed_problem.py:102-106`) and an unbound effect at `brain.py:5891`; its consumers, the
  `move_gate.py:1662` fixture and `test_g0c_learner_persists.py:167` / `test_r2_sleep_redo.py:232` (which assert the
  effect's absence), are re-pointed or edited in the same commit. `run_selfchecks.py:229` (registers
  `growth.neuron_zoo`) joins the importer list; the module survives as the registry, so the entry stays and its
  self-check changes.

**A1.B5. The replay red made real (replaces :121's "names + params").** Every R2 forger registers as `"lif"` with
LIF's exact params, so name and params can never tell them apart. The model fingerprint becomes BEHAVIOURAL: at
registry build each plug-in runs a fixed probe and the fingerprint = crc32 of (name, params, probe output). Probe: an
8-unit KernelState, v = (-0.5, 0.2, 0.9, 1.0, 1.5, 3.0, 0.99, 2.0) x thr, a fixed float64 `cur` vector, decay 0.5,
refrac 0, 3 probe ticks; output = the bytes of `v`, every model field and the fired mask after each probe tick. The
fingerprint enters `replay_gate` capture params and the restore compare. Known positive: asserted >= 2 units fire on
every probe tick, so forger (c) (wrong reset only on the highest-index fired unit) changes the output. R2(ii) now
reads: a snapshot captured under LIF is REFUSED on restore into each forger (fingerprint mismatch), and a
same-name, same-params plug-in with the CORRECT reset is ACCEPTED (the control: identical behaviour must not be
refused). If any forger restores, (ii) is deleted, not weakened.

**A1.N. Non-blocking, folded in.**
- N1 (Phase B): `pd_pool` builds on two paths, `make_pool` (`g5_readout_cells.py:711`) and a direct `KernelLsmPool`
  (`:714`, the neuter modes). The spec is applied inside `KernelLsmPool._start` by the ONE assignment function, and
  both constructions pass it; a test asserts each `PD_POOL_MODES` arm, the neuter arms included, runs the requested
  spec (its `model` field read back), so a neuter arm cannot silently run pure LIF.
- N2: `run_selfchecks.py:229` added to the importer list (A1.B4).
- N3: the `pool._kt.state.observer = tr` install (:246) is SAFE per D11 A3 (sha 06EF6952D1DF): `_start` carries a
  state recorder across reset and join, deepcopy refuses with one installed, and mixing pool-level and state-level
  observers refuses. Cited, not re-implemented.
- N4 (Phase B): R4 neuters for the remaining kinds: resonate -> its coupling into `y` set to 0 (degenerates to a
  leaky integrator); srm -> eta amplitude 0; autapse -> self-edge weight 0. A kind whose neuter does not fail parity
  is DROPPED and recorded. Autapse-as-edge: the ONE assignment function writes the `model` field AND emits the
  self-edges into the same edge list `_compile` gives `Synapses`, for the pool and for any SoA pool; no second
  construction path.
- N5 (P4b, Phase B): the `neuron_models` spec, its assignment rule and seed, and the registry's behaviour
  fingerprints are bound into `OwnedPartDReader.state_dict()`'s receipt (beside `source_receipt` and `pool.host`) and
  into the lake record that builds the pool, so a replay after restart rebuilds the same `model` field (test: save,
  restart in a fresh process, restore, byte-equal trains via `TickTrace.compare`). Phase A has no spec (LIF only); its
  behaviour fingerprint is in the replay snapshot.
- N6 (P1 labels): delta = 0.02 -> SESSION CALL (Phase B derives or ratifies it); R4's 99% spike-tick match -> SESSION
  CALL (rationale: float32 vs float64 drift; the first-divergence tick is reported beside it); the 6-seed pilot ->
  SESSION CALL (the smallest pilot giving 5 df for each paired SD; Phase B may re-derive); n0 > 60 -> SESSION CALL
  from the LIGHT budget, re-derived in Phase B from the pilot's measured per-seed wall time and RSS (seeds x 3 arms x
  per-seed time inside the integrator's lock window), stated before its data.

## A2. Amendment 2026-11-06 18:19 CT (answers g5-reviewer-3 re-review #8667 on sha 44ae1c984e71; BEFORE any D4 data)
Append-only; A2 wins where it conflicts with anything above. Re-read at 18:19 CT: PREREG :270-272, :441-444;
`replay_gate.py:42` (`SNAPSHOT_VERSION = 1`), `:64-95` (capture: `params` is one JSON dict), `:98-150` (restore: version
refused unless equal, `params` compared whole against the kernel's own dict at `:145`); `posed_problem.py:108-114`.

**A2.N-1 (BLOCKING; replaces the retire triggers at :441-444).** Phase A reverts at expiry unless Phase B's
credit-branch landing commit has merged; Phase B lands no ports before its verdict.

**A2.N-5 (the snapshot blob format is carved out of "byte-identical" only where it must be; the shared rule is
followed).** Under the shared rule (D1 A4 / D5, board #8622/#8624: optional top-level keys, nothing new inside
`params`, no `SNAPSHOT_VERSION` bump), the behaviour fingerprint does NOT go into `params` (this supersedes A1.B5's
"enters replay_gate capture params"). It is a TOP-LEVEL optional key `model_fp` (crc32, as A1.B5 defines it):
- capture writes `model_fp` only when the kernel's plug-in fingerprint differs from the canonical LIF fingerprint;
  a kernel running the LIF plug-in writes no new key, so its snapshot blob is byte-identical to HEAD's (R1 compares
  the blob bytes too);
- restore reads `model_fp` if present, else takes the canonical LIF fingerprint (an absent key means a pre-D4 or a
  LIF kernel, and R1 proves those are the same step: a defined meaning, not a silent default), and REFUSES
  (`SnapshotRefused`) when it differs from the restoring kernel's fingerprint. So a LIF snapshot restored into a
  same-name forger is refused (kernel fp != canonical), and a forger's snapshot restored into LIF is refused
  (key fp != canonical);
- old-blob disposition: every pre-D4 blob has no `model_fp` and restores exactly as today into a LIF kernel; it is
  refused into a non-LIF kernel. No version bump, `params` and `:145` unchanged;
- carved out of "byte-identical": only a blob written by a non-LIF kernel (it gains `model_fp`). In Phase A no
  non-LIF plug-in can land (A1.B1), so in Phase A only the R2 test forgers ever write the key.

**A2.N-4.** Disclosed: the A1.B5 probe runs at refrac 0, so a plug-in that differs from LIF only in refraction would
share LIF's fingerprint. In Phase A refraction is not a plug-in's: it stays at the `_propagate` call site (section
1.2), and `refrac_ticks` is already in `params`, so no plug-in can carry a refraction-only difference. Any Phase B
model that owns refraction must add a refrac > 0 probe tick. R2(iii) at :270 ("on a mixed assignment") reads
**LIF-only** in Phase A.

**A2.N-6.** The `readout_zoo` refusal is at `posed_problem.py:112` (inside the `_need` at `:110-114`), not `:102-106`
(A1.B4 citation corrected).

**A2. Carried to Phase B (binding on the Phase B amendment, not now).**
- N-2: the string registry `brian2_backend.py:67-88` (`CUSTOM_KERNELS`), `move_gate.py:579` and `:701`, and
  `__init__.py:470` and `:798` are re-pointed in the same commit as the adapter removal.
- N-3: ONE registry home for the plug-in records (no second table of model names anywhere).
- Sequencing: Phase A's golden fixtures need D11 landed first (they are recorded through D11's `TickTrace`).

## A3. Amendment 2026-11-06 18:20 CT (orchestrator D-367 + enforcer condition C2 #8656; BEFORE any D4 data)
Append-only; A3 wins where it conflicts with anything above. Re-read at 18:20 CT: `determinism_gate.py:77-96`
(`_run_kernel`) and `:100-131` (`_run_fp64_reference`); `replay_gate.py:64-95` (`capture`); `tests/test_kernel_tick.py:65-66`;
`recurrent_pool.py:1116-1135` (`_record`).

**A3.1 Pairing with D11 (D-367).** D1 does not merge this arc, so D4 Phase A is D11's FIRST consumer under D11 A1.R,
and the two are promoted PAIRED, in one step: D11's commit, then D4 Phase A's, each with its own per-commit gate. The
pairing evidence is D4's own checks firing on the stacked head:
- **R1** (LIF byte-identity, flag ON): `TickTrace.compare(golden, live, expect_ticks=N)` returns None on F1-F3;
- **R6** (flag OFF): the same check with `observer = None` raises `TraceRefused`.
Without both, the pair is not promoted. The stack line in section 1.5 reads D11 -> D4 for this arc. D4 is rebased
onto D1 when D1 lands later, and R1-R6 are re-run then. Section 1.5's D1 text, the derived groups, is binding from
that rebase on. Until then `_members` is HEAD's.

**A3.2 C2: TickTrace is the ONE per-tick train recorder and comparator. D4's relation to each existing train
comparison:**
- **`determinism_gate._run_kernel` (`:77-96`), which collects `fired.tobytes()` across thread counts.** Same job as
  `TickTrace`. D4 Phase A does NOT edit it and adds no arm to it: Phase A's R3 is that gate run UNCHANGED, LIF being
  the only plug-in. Migrating its collector onto `TickTrace` is the C2 owner's / D11's call, not D4's. Any Phase B
  per-plug-in arm records through `TickTrace`, never through a second list.
- **`determinism_gate._run_fp64_reference` (`:100-131`, its own `by_pre` table and float64 LIF).** A different job: it
  is the INDEPENDENT FP64 oracle, not a `KernelTick`, so no `KernelState.observer` exists to hook. D4 must NOT route it
  through the plug-in. That would make the oracle the method under test (P8's contaminated control). It stays
  byte-for-byte as it is, and it is the second LIF copy kept on purpose, beside `_FloatTwin` (A1.B4).
- **`replay_gate.capture` (`:64-95`).** A different job: a STATE snapshot (KernelState blob, rings, accumulators, RNG
  positions, params, A2's optional `model_fp`), not a per-tick train. D4 uses capture/restore for state and
  `TickTrace` for the continuation trains (section 4 R2(iii)).
- **`tests/test_kernel_tick.py:65-66` (the inline `b"".join(kt.tick(...).tobytes())` thread-equality smoke).** Same
  job, an existing HEAD test. D4 does not edit it: it stays in the per-commit gate as HEAD regression. D4's new tests
  use `TickTrace` only.
- **`recurrent_pool._record` (`:1116-1135`), a pool-level observer chaining crc32 of activity, percept outputs and
  `fingerprint()`.** A different job: a crc digest record for the pool self-check's P/T/form table, at percept
  granularity, plus state fingerprints, not tick-train parity. D4 does not use it. D4 never installs a state
  `TickTrace` on a pool while `_record` holds the pool-level observer (mixing refuses, D11 A3).
- **D4 itself adds no train collector.** Live arms use `TickTrace` installed on the state, golden arms use
  `TickTrace.from_rows`, and comparison is `TickTrace.compare` only. End-run state is compared directly as arrays, which
  is not a per-tick train.

## A4. Amendment 2026-11-06 21:05 CT (R2(iii)'s fixtures restated as an INSTRUMENT restatement, orchestrator D-383 + D-385; append-only, before the Phase A commit)
**Disclosure (binding):** written AFTER Phase A was built (uncommitted, worktree `b1-d4-dynamics-1106` on D11
`28428086`) and its reds were run. The R2(iii) fixture choice and the certificate below were made after the counts
were seen. In particular, **class (iv) of the certificate was added after seeing the 3-class coverage of
6373 / 6400**, under orchestrator ruling D-385. No campaign data exists for D4; these are test executions.

### What the build found
- Section 4 R2(iii) names no fixture. The builder ran it on F1 (both arms F1/P1/T1/R2, F1/P8/T4/R2), F2/9101 and F3.
- Forger (a), no reset: the continuation diverges on all 4 fixtures.
- Forgers (b), `v_reset + 0.5*thr`, and (c), skip-top-unit: they diverge on F2/9101 and F3, and do NOT diverge on
  either F1 arm. After its transient, F1 runs almost in lockstep (about 62.5 of 64 units fire per tick at refrac 0),
  and (b)/(c) differ from LIF only at ordinals 4-6, before the tick-100 capture.
- Also disclosed: F1's known positive passed and did not detect this. R1's identity sensitivity on F1 is therefore
  transient-only; F2 and F3 carry the R1 identity claim.

### The certificate (F1 is reset-invariant by construction)
An induction over the continuation window [100, 200): while every rule (LIF, forgers b and c) has produced LIF's
train, all three see the same integer `inj` and `refrac`. A lower bound L and an upper bound U on `v` across the three
rules are carried with the kernel's own op `f32(v * decay + inj / 2**frac_bits)` (monotone in v), and after a spike
they take the three rules' reset values. A unit-tick is UNOBSERVABLE (no rule can differ from another) if it is:
(i) refractory under all rules; (ii) forced to fire, `f32(L * decay + cur) >= thr`; (iii) identical, L == U bitwise;
or (iv) forced silent, `f32(U * decay + cur) < thr` (**added after the counts, D-385**). OBSERVABLE means
`L' < thr <= U'`.
- **On both F1 arms: 0 observable unit-ticks.** By classes: (i)-(iii) cover 6373 of 6400 (99.58%), and (iv) covers
  the other 27 (0.42%). F1 is reset-invariant by construction: 99.58% forced-fire, refractory or identical, and 0.42%
  forced-silent. It is NOT described as "saturated".
- **Known positive (the certificate is not vacuous):** F2/9101 has 842 observable unit-ticks and F3 has 95,922. Both
  fail to certify.
- **Planted red:** the same certificate with the window starting at tick 0 (inside F1's transient) fails on both F1
  arms: 11 (P1) and 26 (P8) observable unit-ticks; first uncovered at tick 3, unit 4.

### R2(iii) restated (SUPERSEDES section 4's fixture-free wording for (iii))
- Forger (a): the continuation must diverge on F1 (both arms), F2/9101 and F3.
- Forgers (b), (c): the continuation must diverge on F2/9101 and F3. On both F1 arms, their continuation trains must
  EQUAL LIF's, which is the certificate's prediction, checked and not skipped. They are cited in the commit as such.
- **Each forger fires on at least one fixture** (D-383 condition 2), asserted by its own test.
- Section 4's deletion rule stands: if any forger fails to diverge on every one of its named fixtures, R2(iii) is
  deleted, not weakened. Reviewer-3 may still rule on the (b)/(c) arm if it finds this disclosure insufficient.

### Builder choices disclosed (not pre-registered)
- The probe constants for `behaviour_fingerprint` (A1.B5 left them open): `PROBE_CUR`, thr 1.0, v_reset 0.0.
- Phase A has a single `self._model` dispatch, with no per-model `_groups` loop (sections 1.3/1.4), because A1.S lists
  only the three moved lines. Phase B adds the loop.
- The validator accepts any record named `"lif"` with no extra fields, so the forgers can run. The fingerprint, not
  the validator, separates them (A1.B5).
- The R2(iii) forger continuation restores into a LIF kernel (A2.N-5 refuses LIF -> forger) and then moves state,
  `tick_index`, accumulators and rings into the forger kernel. This happens in the test only.
- The golden `tests/fixtures/d4_golden.json` (ba2654d86f8a) was captured in the build worktree on a clean src at
  `28428086`, the same code as a sibling worktree.
- Snapshot blobs are compared by npz member-content sha, because zip headers carry timestamps.
- F3 reads `data/h01/h01_c3_graph.npz` read-only. Without that file, the golden-coverage test FAILS; it does not skip.

### A4.1 (21:20 CT, factual, numbers from the FINAL 4-class run; no design change)
- Final certificate on both F1 arms over [100, 200): (i) 4250, (ii) 2122, (iii) 1, (iv) 27; covered 6400 / 6400;
  0 observable. The lockstep onset is tick 25 on both arms, and the window start of 100 is asserted to be after it.
  Soundness: forgers (b) and (c), started from the tick-100 snapshot, stay inside [L, U] on every window tick.
- Known positive (final): F2/9101 has 842 observable, covered 24758 / 25600, first at tick 101, unit 254. F3 has
  95922 observable, covered 1325578 / 1421500, first at tick 101, unit 2911.
- Planted red (final, window from tick 0): F1/P1 has 11 observable (12789 / 12800; first at tick 6, unit 46) and F1/P8
  has 26 (12774 / 12800; first at tick 4, unit 18). This SUPERSEDES A4's "first uncovered at tick 3, unit 4", which
  was the 3-class first-uncovered tick, not the first observable one.
- R2(iii) is 12 cases: 4 fixtures x 3 forgers. (a) diverges on all 4; (b) and (c) diverge on F2/F3 and equal LIF on
  both F1 arms. All 12 pass. D4 files plus the regression files: 199 passed, 0 failed, on the final formatted tree at
  D11 `28428086`. The build is now fast-forwarded onto D11 `e9561930` for the A3.1 pairing re-run.

### A4.2 (20:34 CST by the system clock; enforcer #8903 C1-C3; append-only, before the Phase A commit)
- **C3, real times (CORRECTION):** A4's header "21:05 CT" and A4.1's "21:20 CT" are WRONG. They were written by
  g5-builder-1 without reading the clock. The real times: A4 was appended at about 20:21 CST (posted #8886 at
  20:22:10), and A4.1 at 20:24 CST (file mtime 20:24:15, posted #8895 at 20:25:32). The relative order is unchanged:
  both came after the build and the counts, and before any commit. From here on every header time is read from the
  system clock.
- **C1:** the F1 certificate is a TEST in the Phase A per-commit gate (`tests/test_neuron_dynamics_reset_red.py`): the
  4-class split, the onset assert (window start after the tick-25 onset), the [L, U] bounds check on forgers (b) and (c),
  the tick-0 planted red, and the F2/F3 known positive. It runs with the gate on every commit that touches Phase A.
- **C2:** on both F1 arms the (b)/(c) "continuation equals LIF" cases are PREDICTION CHECKS of the certificate, not
  reds. R2(iii)'s red for (b) and (c) is carried by F2/9101 and F3 only. F1 is never credited for R1 identity
  (A4: its sensitivity there is transient-only); the R1 identity claim rests on F2 and F3.

## A5. Amendment 2026-11-07 00:09 CST by the system clock (section 7 tick-cost harness FROZEN; D-239; append-only, BEFORE any counted section 7 sample)

Author: builder-1 (terminal group; was g5-builder-1). No counted section 7 sample exists: the only run so far is the
2026-11-06 smoke (tickcost_out\smoke, 15 children, all CPU-VOID but one, analyzer verdict VOID), which is an
instrument check, not data, and is never pooled with a counted run.

### A5.1 SUPERSEDES section 7's "P5ROUTE v1b's method reused unchanged"
The method is v1b's (k_star, sd_k, Z99, K_MAX, K0 imported from p5b_analyze.py, never edited), WITH the 16 deviations
and the six ambiguity resolutions below. They are copied byte-verbatim from README-TICKCOST.md (its lines 111-158 at
sha dc0b782725da). Text in A5.1 binds; README-TICKCOST.md is the operator's guide and binds nothing beyond it.
Session calls (not derivable from earlier PREREG text, disclosed as such): A1 (PD 16,000 ticks), A2 (each PD seed is
its own width and must pass), A4 (threads = 1), deviations 7-9 (monitor, cpucheck once per width, warm-up loop), and
A5.2 below (the HEAD rule). Everything else restates PREREG text or v1b.

## Deviations from P5ROUTE v1b (every one, with reason)
1. **STUB -> HEAD.** The kernel has no replay stub. The reference arm is the HEAD kernel, the STUB-vs-STUB control is
   HEAD vs HEAD2 (same tree, independent samples), and sigma1 is measured on HEAD samples. The endpoint is
   section 7's cost ratio, not v1b's share.
2. **No pilot, no seq_sim, no A5 guard.** Section 7 is a one-shot fixed comparison against 5%, and Phase A runs
   one-shot fixed checks with no inference across seeds (PREREG :238, P1 amendment item 3).
3. **One child process per sample**, step 0 included (v1b ran K0 / k rounds inside one process). Two arms on two
   worktrees cannot share a process. Step 0 uses the same child shape, so sigma1 describes the instrument that takes
   the counted samples.
4. **The NC breach VOIDs the width** (v1b: repeat-VOID). There is one counted measurement per width, not a sequence
   of repeats.
5. **The floorcheck is folded into the counted HEAD-vs-HEAD2 arm.** There is no separate 5-seed floorcheck phase.
6. **Planted control.** The busy-wait is wrapped around `kt.tick` on the instance, after the real tick (v1b wraps
   after `_route`). T_cal comes from ONE dedicated calib child. There are two criteria: v1b's
   |planted_rel - expected_rel| <= B_nc, AND planted vs HEAD > 5% (the red must read FAIL through the endpoint).
7. **The during-run CPU monitor** (above). VOIDed samples are replenished, with caps of 2 x K0 per step-0 group and
   2 x k* rounds. v1b had no monitor, and a run-once skip VOIDed the width.
8. **`cpucheck.py --wait` runs once per width**, before step 0, not before every child. The per-child guard is the
   monitor.
9. **One untimed warm-up loop per child** (v1b's record/verify passes warmed the code before timing).
10. **Seeds.** v1b's 9011-9015 / 9200+r are not used. The networks and drives are the PREREG fixtures (:241-243):
    PD seeds 9101 and 9102 (drive rng seed + 17) and the W2 h01 net (drive rng 20261106). Replicates are process
    indices.
11. **Ticks.** PD 16,000 (a session call, A1). W2 2,000 (v1b).
12. **PD timing.** PD is timed via `pool._kt.tick(q)` on a pre-quantized drive (route_bench W1 shape), not
    `pool.step`. This avoids diluting the ratio with the mask building, which is the same in both arms.
13. **Pins.** The sha256 of the 3 harness files + 5 P5-route files, each worktree's HEAD, `status --porcelain -- src`
    and the pyd sha are written at the start of each width. The analyzer refuses on a mismatch with the live files.
    There is no posted freeze file yet: **post the sha256s below at freeze.**
14. **New identity check.** The spike total must be equal across all arms, and timed == warm-up within each child.
15. **The verdict reads the point estimate** (PREREG text). A model 99% CI (cost +/- 2.576 sd_k*) and
    `ci_straddles_bar` are reported, descriptive only.
16. **The stall clause** (>= 1 s `_route` call) is not applied: it belongs to P5b's `_route` question, not to tick
    cost.

## PREREG ambiguities resolved (stated plainly)
- **A1, tick count.** Section 7 (:363-366) names widths, not ticks. :241-243's 200 ticks are byte-identity fixture
  counts. W2 takes v1b's 2,000. At the PD width, 2,000 ticks is a ~65 ms loop (v1b's W1 regime, k* 60), so PD uses
  16,000 (~0.5 s). This is a session call; override it with `--ticks PD9101=N,...`.
- **A2, "the PD pool width", singular (:364) vs two recording seeds (:242).** Each seed runs as its own width with its
  own sigma1, k* and verdict, and the bar must hold on both.
- **A3, what the D4 arm contains.** :365 fixes HEAD = 2f5a9c22. The D4 arm is the compose head (D11 + fixes + D4), so
  the endpoint INCLUDES D11's recording-flag overhead. The `--parent` arm (D4 vs D11-only) separates D4's own share,
  descriptive only. By the pre-registered text, a FAIL caused by D11 is still a section 7 FAIL.
- **A4, threads.** Neither section 7 nor PD_POOL_CONFIG states threads. The builders' defaults (threads = 1) are used,
  matching v1b's threads = 1 credit rule; this is asserted per row.
- **A5, bar vs CI.** PREREG compares "cost <= 5%". The harness compares the point estimate and flags a straddling CI.
- **A6.** "A sibling throwaway worktree" (:365) is the integrator's to create, and it needs the pyd copied in.

### A5.2 The arms (SUPERSEDES :365's literal "HEAD = 2f5a9c22" with a rule)
- HEAD = the int3 head the compose worktree is built on, in a sibling throwaway worktree. int3 moved 2f5a9c22 ->
  53022b35 (#8979) after section 7 was written. Measured: `git.exe diff --stat 2f5a9c22 53022b35 -- src/snn_data_lake`
  touches only growth/grown_code.py (+41/-2) and readout/posed_problem.py (+3), and the diff contains no pd_pool,
  kernel_tick, kernel_state or g5_readout text. So the kernel and both fixture paths are byte-identical between the
  two candidate HEADs; the rule changes no timed code. A 2f5a9c22 arm may be added as descriptive only.
- D4 = the compose head: HEAD + D11 (28428086, e9561930, 886274a4) + D4 Phase A (641fc38b), or their rebased shas.
  Every rebase changes the shas; the run records the shas it ran (deviation 13) and its acks must name them.
- PARENT (optional, descriptive) = HEAD + D11 only.

### A5.3 Frozen bytes (sha256 prefix 12; the analyzer refuses on a live mismatch)
- harness: tickcost_driver.py ed8cf04a661b, tickcost_child.py 441acf77af9f, tickcost_analyze.py 059aa8eb8627,
  README-TICKCOST.md dc0b782725da.
- P5-route (imported, never edited): p5b_analyze.py 2f631e564a8e, p5_analyze.py 3f986a82496b, seq_sim.py
  6f6c878e46cf, p5_drive.py f497498bbfd4, cpucheck.py ea1249b22fdd.
- assets: `_native.cp314t-win_amd64.pyd` 81e1208d4041, copied into EVERY arm's src\snn_data_lake (preflight VOIDs
  without it, exit 2); W2 graph `spiking-neural-data-lake\data\h01\h01_c3_graph.npz` a1d0491ac486, read-only, one
  file for all arms.
- #8975 checkpoints: the three harness files read no SNN_EPROP_CKPT / SNN_PC_CKPT / models\ path (grep of
  tickcost_*.py for SNN_|CKPT|eprop_ returns only the child's pd_pool / h01_ingest imports and the NORD_HOME
  assert). A transitive model read inside pd_pool or h01_ingest is NOT checked. It cannot bias the endpoint toward
  a pass: any such read is the same file in every arm, and deviation 14 VOIDs a width whose spike totals differ.
- A fold of any frozen file re-freezes: new shas, a new A5.x, new acks, before data.

### A5.4 Redesign rule (restates section 7)
Above the bar: one redesign, re-measured into a NEW --out dir; still above -> Phase A is NOT landed and the result is
recorded. No LIF fast path beside the plug-in (P2).

## A6. Amendment 2026-11-07 09:46 CST by the system clock (section 7 harness FOLD 1 and RE-FREEZE; D-239; append-only, BEFORE any counted section 7 sample)

Answers g5-reviewer #9057 K1 (blocking) + K2-K4 and reviewer-3 #9022 C2 + N1-N3 and #9060 C3. No counted
section 7 sample exists. The only post-A5 harness executions are the analyzer selfcheck (synthetic cases on the
REAL smoke rows) and a one-width smoke whose every sample is CPU-VOID (box loaded); neither is HEAD-vs-D4 data.

**A6.1 Which HEAD text binds.** A5.2's RULE binds: HEAD = the int3 head the compose worktree is built on, read
from git at preflight (`git rev-parse claude/int3` in the main checkout). A5.1's verbatim A3 sentence ":365 fixes
HEAD = 2f5a9c22" and :365's literal are superseded by it. The HEAD arm's head must EQUAL that int3 head, and the
int3 head must be an ancestor of the D4 (compose) head and of PARENT when given; otherwise PREFLIGHT_VOID (driver)
and width VOID (analyzer, from the recorded `head_rule`). A5.2's optional descriptive 2f5a9c22 arm is not run.

**A6.2 The planted window's reference (fold F2).** A fifth counted arm, WRAPPED0, is pre-registered: the D4
worktree with the planted wrapper installed and plant_ns = 0. The window becomes
planted_rel = median(PLANTED)/median(WRAPPED0) - 1, expected_rel = plant_ns x ticks / median(WRAPPED0), VOID if
|planted_rel - expected_rel| > B_nc. This replaces section 3's "against the arm the plant is added to" (D4) for
this harness only, because the wrapper's fixed per-tick cost is outside plant_ns (#9022 C2). Unchanged: the red is
read through the endpoint (median(PLANTED)/median(HEAD) - 1 must exceed 5%, else VOID); HEAD vs HEAD2 nc rule;
cost = median(D4)/median(HEAD) - 1 <= 5%. wrapper_rel = median(WRAPPED0)/median(D4) - 1 is DESCRIPTIVE only.
Rounds rotate over HEAD, D4, HEAD2, PLANTED, WRAPPED0 (+ PARENT); every arm needs k* valid samples.

**A6.3 Other fold items.** F3: child runs `python -s -P` and asserts numpy's import path. F4: `gc.collect()`
before the timed loop in every arm. K2 scope: the PD endpoint times `pool._kt.tick` only, the observer-off kernel
tick path; the result says so. N3: the monitor's known positive relies on 3.14t free threading (disclosed).

**A6.4 Frozen set (supersedes A5.3's harness shas; P5-route, pyd and h01 pins of A5.3 unchanged).**
tickcost_driver.py 54ce06289be3 (14,179 B), tickcost_child.py 35b372c8039f (6,400 B), tickcost_analyze.py
b5b901ca040d (24,098 B), README-TICKCOST.md 4132ddfd63f7 (14,301 B; its "Fold 1" section is the change list).
A5.4's redesign rule applies: any later change re-freezes with a new A-section, new acks, and a new --out.
## A7. Amendment 2026-11-07 14:04 CST by the system clock (W2 SAMPLING only; D-239; append-only, BEFORE any counted W2 sample)

Author: builder-1 (terminal group, Sonnet relaunch). Answers orchestrator D-416 (2) #9322 and folds enforcer #9327 C-a/C-b/C-c,
reviewer-3 #9324/#9325 and g5-reviewer #9330. Base: PREREG.md 2ac5be4e2814 (76,516 B), this section is a pure append. My earlier
plan #9328 (8,000 ticks, a header time of 14:05 that was not read from the clock) is SUPERSEDED by this text.

**A7.1 Trigger (disclosed; it is the instrument, not an outcome).** Run1 (tickcost_out\run1, verdict.json 78a3541fe7a3, analyzer
b5b901ca040d, A6.4 freeze): PD9101 PASS (cost 1.34%) and PD9102 PASS (1.49%) against the 5% bar. W2 step-0 sigma1 = 0.01906, so
k* = max(3, ceil((365.27 x sigma1)^2)) = 49 > K_MAX 25: INCONCLUSIVE-BY-INSTRUMENT, decided at step 0 from HEAD-only samples.
NO counted W2 round ran, so NO W2 D4-vs-HEAD value exists and fixing W2's sampling is not selection on a result. overall = VOID
(section 7 names PD AND W2); run1 stays VOID on the record, is not re-analysed (D-255), and Phase A's cost claim is NOT met.

**A7.2 The one change.** W2 ticks 2,000 -> 16,000 (the v1b constant, deviation 11). Reason: step-0 spread. Read from run1's step-0
rows by reviewer-3 #9324 and g5-reviewer #9330: corr(timed, warm-up) inside a child is W2 0.30-0.32 (PD9101 0.43-0.45, PD9102
0.60-0.62), so about 70% of W2's per-sample variance is per-loop and a longer loop can average it down; about 30% persists per
process and will not. Loop length alone did not explain the gap (W2 at 2,000 ticks is ~497 ms, PD at 16,000 is ~388 ms; W2's larger
working set, n 14,215, is the likely cause). A projection by reviewer-3's model (sigma(L) = sigma1 x sqrt(0.3 + 0.7/L)) is
k* ~19 at 16,000 ticks (floor ~15); 8,000 ticks gives ~23 of 25, too marginal for a single shot, so 8,000 is withdrawn. The model is
an expectation to be checked by step 0, NOT a claim; step 0 recomputes sigma1 and k* fresh. 16,000 also equals the PD widths'
count (A1), so every width then uses one tick count and the number is not tuned to run1's sigma1.
Applied with the existing flag, so NO frozen byte changes (driver 54ce06289be3 :259/:263 overrides DEFAULT_TICKS; analyzer
b5b901ca040d reads ticks only from rows, :160 :193-196 :321 :338, no 2,000 literal). The exact argv:
python -I tickcost_driver.py --head <HEAD wt> --d4 <D4 wt> --out tickcost_out\run2 --heavy-window --ticks PD9101=16000,PD9102=16000,W2=16000.
The README's "W2 2,000" default line is superseded for run2 by this A7.2 only. Cost, disclosed: a W2 sample is ~4x longer
(~4 s per loop); the child's pre-quantized W2 drives are 16,000 x 14,215 int64 = ~1.82 GB (was ~0.23 GB; this CORRECTS g5-reviewer's
"RSS stays ~285 MB", which holds only at 2,000 ticks), under the 4 GB LIGHTRUN cap; total about 75-90 min HEAVY (g5-reviewer's
estimate, not a measurement).

**A7.3 Unchanged, stated.** Bar 5%; endpoint cost = median(D4)/median(HEAD) - 1; K0 30 x 5 groups; the k* formula; K_MAX 25 (raising
it after an INCONCLUSIVE would be a post-hoc rule change and is refused); B_nc and nc; PLANTED and WRAPPED0 windows and PLANT_FRAC
(expected_rel scales with ticks through the rows); arms and rotation; the A6.1 head rule; monitor, caps, cpucheck; the identity
checks. Same instrument in every arm: ticks is written per width in the pins row and the analyzer asserts it equal across arms.

**A7.4 Run2 binds every width (enforcer C-a).** ALL widths (PD9101, PD9102, W2) are re-measured into a NEW --out run2. The overall
verdict comes from run2 alone. Run1's PD PASSes are descriptive and are never combined with run2; a PD that PASSed in run1 and
fails or VOIDs in run2 is a fail or VOID. No analyzer change, so no combine logic.

**A7.5 The arms follow A6.1, on new worktrees (enforcer C-b).** HEAD = the int3 head that git rev-parse claude/int3 reads at
run2 preflight; D4 = K re-replayed onto that head and descending from it. Both are NEW detached worktrees with the pyd copied in; the
run1 worktrees (s7-head-53022b35, s7-k-0cc96377) are not reused unless A6.1 reads those exact shas. The head rule is not edited.
Disclosed: after D-416 (3) lands ROUTES, D9 and D7 c1 first, HEAD then contains their content. None is expected to touch
pool._kt.tick, the A6.3 endpoint scope; that is stated here, not assumed, and a '=' replay identity AGREE plus the compose gate
cover it. The run script (a new s7_run2.ps1) pins the shas it reads at that time, with the s7_run.ps1 refusals. Integrator only.

**A7.6 Disposition, fixed now (enforcer C-c).**
- W2 step-0 k* <= 25: the counted W2 round runs under A5/A6 unchanged; the endpoint decides.
- W2 step-0 k* > 25 again: W2 is recorded INCONCLUSIVE-BY-INSTRUMENT (not a null, P8 amendment item 4). NO third try, NO tick or
  K_MAX change without a new orchestrator or owner ruling. D4 Phase A is NOT landed in ARC7 on section 7 evidence.
- NO PD-only restricted claim is pre-registered: section 7 names PD AND W2, so a PD-only landing is not available.
- W2 counted and cost > 5%: A5.4's one redesign applies (bind callables, drop the cur copy), into a NEW --out.
- Any later change to a frozen file or to this A7 re-freezes with a new A-section and new acks, before data.

**A7.7 Known weakness (disclosed).** About 30% of W2's variance is per-process; 16,000 ticks may still leave k* above 25. A7.6
handles that without further tuning. This amendment cannot make W2 pass; it can only produce a counted reading or a final INCONCLUSIVE.
Acks owed before run2: reviewer-3, g5-reviewer, reviewer-2.

## A8. Amendment 2026-11-07 14:28 CST by the system clock (K behaviour probe WIDENING; D-239; append-only, BEFORE any code or data)

Source: panel-3 #9355, builder-1 position #9357, g5-reviewer ruling #9363 + review asks #9384 (they bind g5-reviewer's code AGREE on the fold). Scope: kernel_tick.py ehaviour_fingerprint probe constants and the replay_gate overclaim text only. No change to LIF arithmetic, to _propagate, to the tick path (the fingerprint is cached and off the kt.tick path), or to s7. This CHANGES A1.B5's probe constants; A1.B5's PROBE_V (x thr) row is superseded by A8.1 and nothing else in A1 moves.

**A8.1 Widened probe (the exact constants; thr 1.0, decay 0.5, 3 ticks, 8 units unchanged).**
- PROBE_V (x thr) = (0.5, 2.0, 1.5, 3.0, 2.0, 4.0, 2.5, 6.0); PROBE_CUR = (0.75, 0.6, 0.9, 1.2, 0.3, 2.0, 0.5, 1.5); PROBE_V_RESET = -0.3.
- Measured in scratch on the lane src before this text (LIF, NORD_ALLOW_GIL=1, GIL build, arithmetic is dtype-exact): the OLD probe LIF fp is 2627078185 (= g5-reviewer's #9363 number, the known positive for the instrument); the NEW probe LIF fp is 699151012; fired counts per tick are 8 / 3 / 5; units with v == thr after integrate (float32 , kernel_state.py:57): 1 / 0 / 0.
- Closes (a) reset ignoring v_reset (PROBE_V_RESET was 0.0), (c) fire > for >= (unit 0: float32 0.5*0.5+0.75 == 1.0 exactly), and the fired-count class at width 8 (tick 0 fires all 8; the old probe maxed at 5).
- Kept: the BLIND-probe raise (a tick with < 2 fired raises).

**A8.2 Forgers and their reds (red-first).** Each registers as "lif" with LIF's params and differs ONLY as named; each must show LIF's EXACT fp on the OLD constants and a DIFFERENT fp on the new ones (the red fires before the constants change): lit0 (reset writes the literal 0.0), gt (fire uses >), gt5 (reset right except the last fired unit gets v_reset+0.25 when more than 5 fired). Known positive, kept next to them: half (reset to v_reset+0.5) differs on both. Scratch result, old vs new: lit0 same/differs, gt same/differs, gt5 same/differs, half differs/differs. If any forger does not fire its red, that red is DELETED, not weakened (D-352). Spelling for the tests: gt5's threshold is derived from the probe's max fired count (A8.3(2)), so its literal 5 is the OLD max and the test pins the NEW max.

**A8.3 Binding review asks (g5-reviewer #9384, panel-3), all as tests.**
1. Each new forger is REFUSED by eplay_gate.restore (SnapshotRefused) when it is seated over a LIF snapshot, not only fp != LIF.
2. gt5 is pinned to the widened probe: a test asserts the probe really reaches fired == its width (8) on some tick, so a later probe edit cannot blind it.
3. A test asserts that the number of v == thr after integrate on the probe trajectory is >= 1 (checked in v's own float32 dtype), and that half keeps differing from LIF.

**A8.4 Narrow and disclose (g5-reviewer (2)).** No finite probe proves behavioural equality: a plug-in that branches on state outside the probe's regions (unit count, value range, tick index) still passes. The replay_gate docstring (replay_gate.py:162-166) and the D4 record are reworded to say the fingerprint catches plug-ins that differ ON THE PROBE; the R1/F2/F3 byte compares on real trains stay the second line. Disclosed: nothing in src passes models= (production is LIF only), so this is a certificate gap, not a live-path defect.

**A8.5 Small items taken in the same fold.** reset_red.py:37-38 gets a cover assert (fail, or a counted named skip) when F3 data is absent, as identity.py:26 has. The golden (b) window 256 > 8 percepts never reaches the reset branch against the incumbent: reviewer-3 decides between one extra golden with window < percepts and a disclosure in the D4 record; nothing is built for it until that call.

**A8.6 Ordering and shas.** The fold is a stacked commit on K (claude/b1-d4-on53-1107, parent 0cc96377 after the D-416 (3) re-replays), NOT on 641fc38b, so the sha that s7 run2 measures is final. It needs g5-reviewer's code AGREE on the NEW sha, then a '=' re-replay and re-acks of the D11 row, BEFORE run2; the A7 run2 text must name that K sha when s7_run2.ps1 pins it. No snapshot is invalidated: LIF snapshots carry no model_fp key (A2.N-5). The fold is itself unreviewed code until re-reviewed. Any later change to this A8 re-freezes with a new A-section.
Acks owed before code: g5-reviewer, reviewer-3, reviewer-2.
## A9. Amendment 2026-11-07 16:16 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Names the arms and the output of s7 run2 (A7.5, A8.6). Base file sha12 311025e3ebfd (86,503 B, 0 CR), pure append. A7.2-A7.7 and A8.1-A8.6 stand as written; the A7.6 disposition applies unchanged. Every sha below was read with git.exe at the clock time above.

**A9.1 The arms (full 40-hex).**
- HEAD arm = 53895374385604266f384f5d2215a1f4fbf28472 (short 53895374), what `git rev-parse claude/int3` read at the time of this append (orchestrator #9761: D9 landed). It is RE-CONFIRMED at run2 preflight: the run script refuses unless int3 still equals it (A6.1 / A7.5); if int3 moves before launch, this A-section is superseded by a new one naming the new head BEFORE the run.
- D4 arm = K = ccea047b8fc79915aa9ffbe529f30318910384c3 (short ccea047b), the scratch ref `claude/arc7-k-r2-1107`, the K stack re-replayed onto the HEAD arm and descending from it (`git merge-base --is-ancestor` rc 0).
- ARM PURITY, re-derived: `git rev-list --count HEAD..K` = 5, exactly the K stack: 2c992267 (D11 one recording flag), 743111c2 (D11 refuse a state-level overwrite), cb8fbbf5 (D11 declare `_adapter` NOT_A_RULE), 61a29cca (D4 Phase A plug-in record), ccea047b (D4 A8 probe fold). `git diff --name-only HEAD K` = exactly 13 files (replay_gate.py, kernel_state.py, kernel_tick.py, recurrent_pool.py under src/snn_data_lake; tests/d11_recflag_fixtures.py, d4_dynamics_fixtures.py, fixtures/d11_golden.json, fixtures/d4_golden.json, test_kernel_fp_widen.py, test_kernel_recflag.py, test_kernel_recflag_golden.py, test_neuron_dynamics_identity.py, test_neuron_dynamics_reset_red.py), none outside K's set. `git range-diff 53022b35...d66b23b0 HEAD..K` shows all five as '=' (the replay changed no patch). The arms therefore differ ONLY by K.
- The A8 fold is in the D4 arm: kernel_tick.py carries `PROBE_THR, PROBE_DECAY, PROBE_V_RESET, PROBE_TICKS = 1.0, 0.5, -0.3, 3` (the value, not the name, which also exists pre-fold) and tests/test_kernel_fp_widen.py exists at K.

**A9.2 The worktrees and the native module.** NEW detached worktrees `lanes\s7-head-53895374` and `lanes\s7-k-ccea047b`, each at exactly its full sha, `git status --porcelain -- src tests` = 0. The `_native.cp314t-win_amd64.pyd` in BOTH is sha12 81e1208d4041, copied from `lanes\s7-k-0cc96377`, NEVER from the main checkout (918dabe93a8c); a native module difference between arms would be a confound and the preflight refuses it.

**A9.3 Output and argv.** `--out tickcost_out\run2` (new; the script refuses if it exists, A7.4). The driver argv is A7.2 verbatim: `python -I tickcost_driver.py --head <HEAD wt> --d4 <K wt> --out tickcost_out\run2 --heavy-window --ticks PD9101=16000,PD9102=16000,W2=16000`. The harness pins are unchanged: tickcost_driver.py 54ce06289be3, tickcost_child.py 35b372c8039f, tickcost_analyze.py b5b901ca040d, README-TICKCOST.md 4132ddfd63f7. The k* rule stays in lanes\tickets\P5-route\p5b_analyze.py (K_MAX = 25), whose sha12 2f631e564a8e, with p5_analyze.py 3f986a82496b, seq_sim.py 6f6c878e46cf, p5_drive.py f497498bbfd4 and cpucheck.py ea1249b22fdd, are the files the analyzer imports; they equal run1's recorded pins and are part of this freeze.

**A9.4 The run script and the pin it reads.** The run script is `s7_run2.ps1` (integrator-owned). This A9 does NOT name the script's sha12, on purpose: the script pins THIS file's post-A9 sha12 (the FILL-A9 value), so naming the script's sha here would be circular. If the script changes again after this append, its new sha12 is named in a short A10 and the script re-pins to the post-A10 sha12; reviewers read the script on the sha it runs.

**A9.5 Acks asked on the NEW sha, before the run.** reviewer-3, g5-reviewer and reviewer-2 on this text. The integrator runs the script in W1 only after those, the script acks, the K compose gate GREEN on ccea047b (#9763), and the owner's go for the heavy window, under HEAVY-RUN.lock.

## A10. Amendment 2026-11-10 02:10 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Supersedes the ARMS of A9.1 (names the new head and the re-replayed K, both by full 40-hex) as A9.1's own text requires ("if int3 moves before launch, this A-section is superseded by a new one naming the new head BEFORE the run"). Base file sha12 54f8f04313a2 (90,479 B, 0 CR, last byte LF), pure append. A7.2-A7.7, A8.1-A8.6 and A9.2-A9.5 stand as written except where this section replaces a name. Every sha below was read with git.exe at the clock time above, in `D:\AI-project\spiking-neural-data-lake`. No run has started: text before data.

**A10.1 The arms (full 40-hex; replaces A9.1's two arm lines).**
- HEAD arm = f93f94f9afc0b0f8b222cfe533a1f15353ecee6b (short f93f94f9), `git rev-parse origin/main`. DISCLOSED: `git fetch` from that checkout exited 128 earlier today, so this is the remote-tracking ref as last fetched, not a fresh fetch; the orchestrator (#10457) names origin/main f93f94f9 as the head. The former HEAD arm 53895374385604266f384f5d2215a1f4fbf28472 (`claude/int3`, still reads that sha) is NOT an ancestor of f93f94f9 (`git merge-base --is-ancestor` rc 1; 22 commits of origin/main are not in it): it is no longer the HEAD arm and A9.1's "int3 still equals" check does not apply.
- D4 arm = K3 = c0a45dfc566af469c6bcc31bd9609ab841d971c8 (short c0a45dfc), the K stack re-replayed onto the HEAD arm. `git merge-base --is-ancestor f93f94f9 K3` rc 0.
- ARM PURITY, re-derived on this pair: `git rev-list --count origin/main..K3` = 5, exactly the K stack: 066d0448 (D11 one recording flag), 2f12145a (D11 refuse a state-level overwrite), 733f2a59 (D11 declare `_adapter` NOT_A_RULE), 01ac0fec (D4 Phase A plug-in record), c0a45dfc (D4 A8 probe fold). `git diff --name-only origin/main K3` = exactly the 13 files of A9.1 (replay_gate.py, kernel_state.py, kernel_tick.py, recurrent_pool.py; tests/d11_recflag_fixtures.py, d4_dynamics_fixtures.py, fixtures/d11_golden.json, fixtures/d4_golden.json, test_kernel_fp_widen.py, test_kernel_recflag.py, test_kernel_recflag_golden.py, test_neuron_dynamics_identity.py, test_neuron_dynamics_reset_red.py). `git range-diff 53022b35...d66b23b0 origin/main..K3` shows all five as '=' (the replay changed no patch). The arms therefore differ ONLY by K.
- The A8 fold is in the D4 arm: K3's kernel_tick.py carries `PROBE_THR, PROBE_DECAY, PROBE_V_RESET, PROBE_TICKS = 1.0, 0.5, -0.3, 3` and tests/test_kernel_fp_widen.py exists at K3 (`git cat-file -e` rc 0).
- The K compose gate run 3 on K3 (log d01a05b5d667) was read as a log-only AGREE by two reviewers (#10450, #10466). That is a re-verification of the log; it does not ff K. K lands only per A7.6 on the s7 run2 verdict over THESE arms.

**A10.2 The worktrees and the native module.** NEW detached worktrees `lanes\s7-head-f93f94f9` and `lanes\s7-k-c0a45dfc`, each at exactly its full sha, `git status --porcelain -- src tests` = 0 (the old `s7-head-53022b35` and `s7-k-0cc96377` are not reused). The `_native.cp314t-win_amd64.pyd` in BOTH is sha12 81e1208d4041 (re-hashed today in `lanes\s7-k-0cc96377`, the copy source, never from the main checkout), the same file in both arms, so a native difference between arms cannot be a confound. UNVERIFIED: that this pyd equals what a fresh build of f93f94f9 would produce; it is held fixed across both arms, not shown current.

**A10.3 Output and argv.** Unchanged from A9.3 apart from the two worktree paths of A10.2: `--out tickcost_out\run2` (new; the script refuses if it exists, A7.4; run2 does not exist today, only smoke, smoke-fold1 and run1), argv `python -I tickcost_driver.py --head <HEAD wt> --d4 <K wt> --out tickcost_out\run2 --heavy-window --ticks PD9101=16000,PD9102=16000,W2=16000`. Harness pins, k* rule (K_MAX = 25) and its imported files are as A9.3.

**A10.4 The run script.** `s7_run2.ps1` (integrator-owned) still names 53895374 and ccea047b and pins PREREG.md at 54f8f04313a2. It must be re-pinned by the integrator to HEAD arm = f93f94f9afc0b0f8b222cfe533a1f15353ecee6b, D4 arm = K3, and the post-A10 PREREG.md sha12, and its int3 check replaced by an origin/main-equals-HEAD-arm check. This A10 does NOT name the script's sha12, for the circularity A9.4 states; the re-pinned script is a changed file and reviewers read it on the sha it runs, before the run.

**A10.5 Acks asked on the NEW sha, before the run.** Acks on this text are asked of t1110-reviewer and t1110-reviewer-b (owner 2026-11-10 D-467: a load-bearing item needs BOTH reviewers on its newest sha). K-RUN3-PREFLIGHT P3 names g5-reviewer, reviewer-3 and reviewer-2, who belong to the previous group; whether they must also ack is the orchestrator's ruling, not assumed here. Then, as A9.5: the integrator runs the script in W1 only after the acks, the script's re-read, and the owner's go for the heavy window, under HEAVY-RUN.lock.

## A11. Amendment 2026-11-10 02:22 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds the t1110-reviewer CHALLENGE #10484 (blocker B1, fixes F2-F6) on A10 (sha12 ce2acc6a5f9c, 95,375 B; t1110-reviewer-b AGREE #10476 was on that sha and does not carry to this one). Base file sha12 ce2acc6a5f9c, pure append. A7.x, A8.x, A9.x and A10.x stand as written except where this section replaces a statement. No run has started: text before data.

**A11.1 The head rule precondition (B1; corrects A10.1).** A10.1 said A9.1's "int3 still equals" check does not apply. That is wrong for the frozen driver: tickcost_driver.py:40 `INT3_REF = "claude/int3"`, head_rule() (:63-72) and preflight() (:81-83) refuse unless the HEAD arm equals `git rev-parse claude/int3` AND claude/int3 is an ancestor of the D4 arm, and A7.5 states "The head rule is not edited". Today `claude/int3` = 53895374385604266f384f5d2215a1f4fbf28472, which is not an ancestor of K3 (rc 1), so run2 would refuse at preflight. This section does NOT edit the driver. It adds a binding PRECONDITION to W1: before the run, `git rev-parse claude/int3` in `D:\AI-project\spiking-neural-data-lake` reads f93f94f9afc0b0f8b222cfe533a1f15353ecee6b (the A10.1 HEAD arm), so the driver's rule and A10.1 name one sha and `merge-base --is-ancestor claude/int3 K3` is rc 0 as A10.1 already shows for f93f94f9. Moving that ref is the integrator's act under an orchestrator ruling (a D-row is owed; this builder neither moves it nor claims it was moved). If the precondition is not met at the preflight, the driver refuses before any measurement (no data), and the arms are re-named by a new A-section before any further attempt. Disclosed: `git rev-list --count origin/main..53895374` = 16 (int3 commits that origin/main lacks) beside the 22 origin/main commits int3 lacks; per #10484's read 15 of the 16 are patch-equivalent to commits on origin/main, plus ef142f64, and the D10 commits a77e0a88 and 53022b35 are reverted on main by 9cd801f1 with none touching reservoir/ (taken from #10484, not re-derived here).

**A11.2 The K compose gate condition (F2; replaces the A9.5 condition).** A9.5's "the K compose gate GREEN on ccea047b (#9763)" named a sha that is no longer the D4 arm. It is replaced by: the K compose gate run 3 on K3 = c0a45dfc566af469c6bcc31bd9609ab841d971c8, log sha12 d01a05b5d667 (21 steps RC=0), independently re-counted by both reviewers (#10450, #10466). A log-only AGREE of that kind meets this condition as a confirmation of the measured sha; it is NOT the K fast-forward gate (that is A11.3).

**A11.3 The K-landing rule, stated in full (F3).** K lands only if the overall run2 verdict, from run2 alone (A7.4), passes: PD9101, PD9102 and W2 each counted and each within the A7.3 bar (5%, endpoint median(D4)/median(HEAD) - 1), no width failed or VOID (a width that passed in run1 and fails or VOIDs in run2 is a fail or VOID, A7.4), W2 step-0 k* <= 25 (A7.6), the PLANTED, nc and WRAPPED0 windows valid as A7.2/A6 define them, and the head rule met (A11.1). W2 k* > 25 means INCONCLUSIVE-BY-INSTRUMENT, K stays out of ARC7 (A7.6); W2 counted above 5% means A5.4's one redesign into a new --out. K-RUN3-PREFLIGHT section 5's shorter sentence ("W2 counted at cost <= 5% means K may ff after run 3's read") is a summary and gives way to this text. The K ff remains its own push unit with its change-scoped shards, a certify record and the owner's go (D-434).

**A11.4 The run script (F4; replaces A10.4's description of its state).** `s7_run2.ps1` is integrator-owned and was already edited after A10 was appended: at the clock time above its sha12 reads 3E4727D20685, it pins PREREG.md ce2acc6a5f9c and checks `origin/main == -HeadSha`. A10.4's sentence that it "still names 53895374 and ccea047b and pins 54f8f04313a2" is out of date. Any append (this A11 included) changes the PREREG sha12 the script must pin, so this section still does NOT name a final script sha12 (A9.4 circularity). Instead: (a) each ack on the script names the sha12 it read; (b) the integrator adds the script's own sha256 to its START line, so the record can compare the acked file with the file that ran; (c) any literal old sha in its log text (for example the "int3 at END" line, which after A11.1 reads f93f94f9, and any 53895374/ccea047b string) is refreshed. The re-pinned script is a changed file, read on the sha it runs, before the run.

**A11.5 origin/main must be read, not assumed (F5).** A10.1 disclosed that `git fetch` from the main checkout exited 128, so origin/main f93f94f9 was a last-fetched ref. Read at the clock time above: `git ls-remote origin main` in that checkout exits 0 and prints f93f94f9afc0b0f8b222cfe533a1f15353ecee6b. The preflight must repeat that read and refuse unless `git ls-remote origin main` equals the HEAD arm (the integrator adds the line, per A11.4); if origin/main has moved, A10/A11 are superseded by a new section naming the new head before the run.

**A11.6 The binding ack list (F6).** Per the owner's 2026-11-10 "Add a reviewer" (D-467; orchestrator #10465), the acks on A10, A11, the re-pinned script and the preflight are those of t1110-reviewer AND t1110-reviewer-b, both on the newest sha, first reads blind. A9.5's and A10.5's earlier names (g5-reviewer, reviewer-3, reviewer-2) are not required; K-RUN3-PREFLIGHT P3's names are superseded by that ruling.

## A12. Amendment 2026-11-10 02:38 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10511 (items 1-5 and N9) on A11. Base file sha12 e90c421cce74 (100,764 B), pure append. A7.x-A11.x stand as written except where this section replaces a statement. No run has started: text before data.

**A12.1 Script identity binds the run (items 1-2; replaces A11.4's named sha).** A11.4 named s7_run2.ps1 sha12 3E4727D20685; the integrator-owned script changed after that (sha12 6EE31C25F7CD at the clock time above, mtime 02:22:51, pinning PREREG e90c421cce74) and will change again when it re-pins to the post-A12 sha12. This section therefore names no script sha as final. Binding rule: every ack under A11.6 names the CURRENT script sha12 it read, and the script writes its own sha256 on its START line. **If the sha256 on the START line is not one that an A11.6 ack from BOTH reviewers names, run2 is VOID, is not re-analysed, and its data are not read (D-255).** A script change after the acks is a new script sha and needs both acks again before the run.

**A12.2 What "the overall verdict passes" means for K landing (item 3; sharpens A11.3).** The analyzer's overall verdict can be read from whatever width files exist and does not itself check ticks (tickcost_analyze.py overall block; the tick check is in the script). K lands only if ALL hold: (a) verdict.json overall == PASS; (b) all three widths PD9101, PD9102 and W2 are present and each is PASS; (c) the script logs the per-width ticks check OK for all three (16,000 each, A7.2); (d) no REFUSED line on or before the START line; (e) the monitor known-positive control is valid (A7.3's "monitor, caps, cpucheck"). The PLANTED and WRAPPED0 windows, nc and B_nc are those A7.3 holds (A11.3's citation "A7.2/A6" is corrected to A7.3). Anything else is not a landing, and the A7.6 branches stand for the cases it names.

**A12.3 A new compose gate run on K3 is owed before any K fast-forward (item 4).** K-RUN3-PREFLIGHT's own P1 (int3 == the head) and P3 (A10 lands before either run) were not true when run 3 ran (00:24-00:38 CST; A10 was appended at 02:10), so by that file's own text run 3 (log d01a05b5d667) is a CONFIRMATION run, which A11.2 already says. State it either way, as asked: a compose gate run on K3 under K-RUN3-PREFLIGHT P1-P6, after A10, A11 and A12 are acked and claude/int3 reads f93f94f9 (A12.4), is OWED before the K fast-forward and is what the enforcer's gate-log read applies to. Only an orchestrator or owner ruling by a new A-section can waive it.

**A12.4 How claude/int3 is moved, and what that drops (item 5; makes A11.1 executable).** `claude/int3` is checked out in the worktree `lanes\sndl-int3-1101` (`git worktree list`), so `git branch -f` refuses. The move is a NON-fast-forward: 53895374385604266f384f5d2215a1f4fbf28472 is not an ancestor of f93f94f9afc0b0f8b222cfe533a1f15353ecee6b (ahead 16, behind 22). Per the disclosure in A11.1, 15 of the 16 are patch-equivalent to commits on origin/main, and the sixteenth, ef142f64 ("docs: state that the SNDL engine is the entire project", docs only), is the one commit not on origin/main that the move drops (it stays in the reflog and as object ef142f64). Method, integrator's act: in `lanes\sndl-int3-1101`, `git reset --hard f93f94f9afc0b0f8b222cfe533a1f15353ecee6b` (or `git update-ref refs/heads/claude/int3 f93f94f9afc0b0f8b222cfe533a1f15353ecee6b 53895374385604266f384f5d2215a1f4fbf28472` with the worktree then re-synced), after the worktree is clean. **The orchestrator's ruling, as a D-row naming the non-ff and the dropped ef142f64, is a W1 CONDITION: it is posted on the board before W1 and the integrator cites its number on the START line.** Without it the precondition of A11.1 is not met and run2 does not start. This builder moves nothing.

**A12.5 The ack lists of A7.7 and A9.5 are set aside (N9; sharpens A11.6).** A7.7's "Acks owed before run2: reviewer-3, g5-reviewer, reviewer-2" and A9.5's and A10.5's earlier names are SET ASIDE for run2 by the owner's 2026-11-10 "Add a reviewer" (D-467, orchestrator #10465): the binding acks are t1110-reviewer AND t1110-reviewer-b, both on the newest sha. Noted, not changed: the script's check that PREREG.md "names" a sha would also pass for the old A9.1 pair (53895374, ccea047b); what refuses them is the origin/main, ls-remote and claude/int3 checks of the script (A10.4, A11.1, A11.5), and A10.1 and A11 supersede A9.1's arms in the text.

## A13. Amendment 2026-11-10 02:44 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10540 (items 1-3 and the sha note) on A12. Base file sha12 98168d0bd7ac (105,252 B), pure append. A7.x-A12.x stand as written except where this section replaces a statement. No run has started: text before data.

**A13.1 Who checks, and when (item 1; sharpens A12.1 and A12.2).** The check runs in two steps, in this order, and step 2 does not begin until step 1 is posted. STEP 1, after the run's end line and BEFORE anyone opens verdict.json or any file under `tickcost_out\run2`: the integrator posts the log path and end line; each of t1110-reviewer and t1110-reviewer-b reads ONLY `s7-run2.log` and posts separately that (i) the full sha256 on the START (LOCK HELD) line BEGINS WITH a sha12 that both of its own and the other reviewer's A11.6 script acks name (acks name a sha12; the script logs a full sha256), (ii) the START line carries a valid cited D-row (A13.3), (iii) the per-width ticks checks read OK for PD9101, PD9102 and W2 (A12.2 (c)), and (iv) A13.2 holds. A failure in step 1 makes run2 VOID under A12.1, and the data are not read. STEP 2, only after both step-1 posts: both reviewers open verdict.json and tick A12.2 (a), (b) and (e) independently; the integrator's s7 closing record row carries the five ticks and both reviewers read that row. K does not land on a record whose step-1 posts are missing.

**A13.2 Which log lines count (item 2; replaces A12.2 (d)).** `s7-run2.log` is append-only across attempts, so an earlier refused attempt leaves a REFUSED line above a later valid START. The judged run is the invocation whose LOCK HELD (START) line is the LAST in the log, followed by its own ANALYZE line and its end line; within one invocation a REFUSED exits before START, so any REFUSED line AFTER that last START line, or no ANALYZE line after it, fails the check. REFUSED lines of earlier attempts are listed in the closing record and do not block a valid run.

**A13.3 The D-row on the START line (item 3; sharpens A12.4).** The START line must carry a cited D-row (the script's mandatory `-DRow`, matching `^D-[0-9]{3}$`), and the cited row must be the orchestrator's row that authorizes the claude/int3 non-fast-forward move to f93f94f9afc0b0f8b222cfe533a1f15353ecee6b and names the dropped ef142f64, and it must already exist on the board before W1. A START line without a valid cited D-row, or citing a different row, makes run2 VOID under A12.1: not re-analysed, data not read (D-255).

## A14. Amendment 2026-11-10 02:54 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10564 (B1, B2, F3, F4 and the notes) on A13.2/A13.1. Base file sha12 c567911c81e3 (107,808 B), pure append. A7.x-A13.x stand as written except where this section replaces a statement. No run has started: text before data. t1110-reviewer-b's AGREE #10561 was on c567911c81e3 and does not carry to this sha.

**A14.1 The judged span (B1; replaces A13.2's "any REFUSED line AFTER the last START line").** The judged span of `s7-run2.log` runs from the START (LOCK HELD) line of the judged run to that invocation's own LOCK RELEASED line, and nothing else. Only a REFUSED line INSIDE that span, or a span with no ANALYZE line, fails the check. Lines after LOCK RELEASED (an accidental re-invocation logs `REFUSED: <out> exists` at s7_run2.ps1 :25, outside the lock) and REFUSED lines of earlier attempts are listed in the closing record and are not judged. "End line" in A13.1 means this LOCK RELEASED line, the only end marker the script's finally block guarantees. **A START with no LOCK RELEASED after it (killed run) makes run2 VOID.**

**A14.2 Which START is the run (B2).** The run is the FIRST START line written after both reviewers' acks on the final script sha and the PREREG. A later START counts only if every earlier START left NO `tickcost_out\run2` directory and no TICKS or ANALYZE line, AND a new A-section naming the cause precedes it (as A11.1 already requires for changed arms). **Deleting, renaming or moving `tickcost_out\run2`, or clearing a lock directory to run again after any START that wrote either, makes run2 VOID.** So the START cannot be chosen after the data.

**A14.3 The read ban covers every output file (F4; extends A13.1).** Until BOTH step-1 posts of A13.1 exist, nobody opens verdict.json, anything under `tickcost_out\run2`, `D4-DYNAMICS\s7-run2.stdout.txt`, `s7-run2.stderr.txt` or `s7-run2.analyze.stderr.txt`; the driver's stdout carried the per-width relative cost, the W2 verdict and the widths block in run1. Step 1 reads the log only. Disclosed: the log's `ANALYZE rc=` line leaks one bit (0 = PASS or FAIL, 2 = VOID, tickcost_analyze.py:436); it is read in step 1 (iii)-(iv) and is not an analysis.

**A14.4 Two wording fixes (notes).** The prefix match of the START-line sha256 against an acked sha12 ignores case (the log is lowercase, acks have used uppercase). "Before W1" in A12.4/A13.3 means: the orchestrator's int3-move D-row is on the board with a timestamp earlier than the START line's.

**A14.5 Script facts disclosed, not rules (from #10564, read by t1110-reviewer and its opus; not re-derived here).** Every REFUSED exits before the lock; START is written inside the try, so an exception there gives LOCK RELEASED with no START (a VOID by A14.1's rule on the missing START); a malformed pins jsonl line makes ConvertFrom-Json throw and skips the analyzer and END lines, which A14.1 reads as no ANALYZE line, VOID; a transient Get-CimInstance error in the monitor loop can end the script and orphan the driver; a failed ticks check logs VOID and the analyzer still runs; a hard kill leaves a lock directory that Lock-Heavy never takes over. Any fix to the script is a new script sha and needs both acks again (A12.1).

## A15. Amendment 2026-11-10 03:07 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10592 (B1, F2-F7 and notes N8-N11) on A14. Base file sha12 e1f82f2c2ee7 (111,115 B), pure append. A7.x-A14.x stand as written except where this section replaces a statement. No run has started: text before data. t1110-reviewer-b's AGREE #10582 was on e1f82f2c2ee7 and does not carry to this sha.

**A15.1 What counts as an attempt (B1, F2; sharpens A14.1/A14.2/A14.5).** A START is a LOCK HELD line. (a) An invocation with NO START line (a REFUSED, or an exception before START) is not an attempt. (b) A START that left NO `tickcost_out\run2` directory (the driver exited at lock_stop or preflight before creating it, s7_run2/driver :267-270) is a **VOID ATTEMPT**: A14.2's re-run clause applies, a new A-section naming the cause precedes the next START, and run2 itself is not VOID. (c) A START that left the directory and fails A14.1, or ends without LOCK RELEASED (A15.3 aside), makes **run2 VOID**. A14.2's "no TICKS line" is read as "no `TICKS OK:` line" (after a no-data driver exit the script logs `VOID: <w> pins ticks = missing` three times at s7_run2.ps1 :108, which is not a TICKS OK line and does not spend the run). A14.5's "a VOID by A14.1's rule on the missing START" is replaced by this clause: an exception before START is (a), not a VOID.

**A15.2 ANALYZE rc (F5).** An `ANALYZE rc=` value outside {0, 2} (for example 1, from the analyzer's AssertionError or an empty verdict.json) is not an ANALYZE result: run2 is VOID under A14.1. `DRIVER END rc=` and `wall=` leak like `ANALYZE rc=` (rc 4 means a width VOID) and are read only in step 1, not analysed (N9).

**A15.3 LOCK RELEASED and the audit log (F3, N8; sharpens A14.1).** The finally block's `Unlock-Heavy` appends to HEAVY-RUN.audit.log with ErrorAction Stop; if that throws, a complete run can lack a LOCK RELEASED line in `s7-run2.log`. Accepted instead: the audit log's LOCK RELEASED line for the run's tag, read in step 1. Step 1 also requires that the audit log's LOCK HELD count for the run's tag equals the START count in `s7-run2.log` (the audit log is the only trace of an attempt stuck in Lock-Heavy, and nothing protects `s7-run2.log` from deletion; stdout and stderr files are overwritten per Start-Process). A START with neither a LOCK RELEASED line nor an audit-log LOCK RELEASED is a killed run: A15.1 (c).

**A15.4 What a VOID run2 leads to (F4).** A run2 VOID under A15.1 (c) whose `tickcost_out\run2` exists is a spent try: A7.6's "no third try, no tick or K_MAX change without a new orchestrator or owner ruling" and its last bullet (any later change re-freezes with a new A-section and new acks, before data) apply. Nothing is re-run on the same pins without that. The step-0 k* printed on stdout while running is not a result (A14.3).

**A15.5 Step 2 checks the P5-route pins (F6).** The script pins only the five D4-DYNAMICS harness files; A9.3 freezes five P5-route files as well, and the analyzer compares run-time and analysis-time pins with each other only. Step 2 adds: each of the five P5-route sha12 in the pins row of the run equals its A9.3 value: p5b_analyze.py 2f631e564a8e, p5_analyze.py 3f986a82496b, seq_sim.py 6f6c878e46cf, p5_drive.py f497498bbfd4, cpucheck.py ea1249b22fdd. Any mismatch voids run2 under A14.1.

**A15.6 Timestamps (N10).** "After both acks" (A14.2) and "before W1" (A14.4) are read against the board's message timestamps: both reviewers' acks on the final script sha and PREREG sha, and the orchestrator's int3-move D-row, carry timestamps earlier than the START line's.

**A15.7 Script fragilities the integrator is asked to close BEFORE the acks (F3, F7; a request, not a rule).** (i) Unlock-Heavy's audit append wrapped so a failure still logs LOCK RELEASED; (ii) the monitor loop's Get-CimInstance (s7_run2.ps1 :95-97) guarded so a transient error cannot release the heavy lock while the driver is still running (a D-44 mutex breach whose VOID would be final once run2 exists); (iii) the stale header comments (:4, :26-27, :40, post-A9 and int3 wording). Any such change is a new script sha and needs both acks again (A12.1). If left unchanged, A15.3 covers (i) and (ii) stays a disclosed fragility (A14.5).

## A16. Amendment 2026-11-10 03:22 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10623 (B1, F2, F3, F5 and notes) on A15. Base file sha12 d0bac7c9657e (115,391 B), pure append. A7.x-A15.x stand as written except where this section replaces a statement. No run has started: text before data. t1110-reviewer-b's script AGREE #10612 was on a script that pins d0bac7c9657e and does not carry to the PREREG sha this append produces.

**A16.1 One rule for attempts (B1, F2; replaces A15.1 (a)-(c) and A15.3's count sentence).** An invocation is VISIBLE in `s7-run2.log` as a START line, or as a LOCK RELEASED line with no START of its own (Lock-Heavy appends the audit LOCK HELD and returns before the script's try, so a throw at the START line, or a kill between the lock and START, leaves a LOCK RELEASED with no START). Step 1 requires: the audit log's LOCK HELD count for the run's tag equals the number of visible invocations in `s7-run2.log` (each START, plus each LOCK RELEASED with no START of its own); a lower visible count (a deleted or edited log) fails it. Classes: (a) an invocation with no START and no LOCK HELD (a REFUSED before the lock) is not an attempt; an invocation with a LOCK HELD and no START (an exception before START) is a no-data invocation, counted in the step-1 equation and not an attempt either. (b) A START is a **VOID ATTEMPT**, and A14.2's re-run clause (a new A-section naming the cause before the next START) applies, ONLY IF all three are shown: a LOCK RELEASED line (script log or audit), no ANALYZE line, and a line in `s7-run2.log` recording that `tickcost_out\run2` is ABSENT at the end of the invocation. (c) **Every other START makes run2 VOID**: a START with no LOCK RELEASED whatever the directory state (a hard kill, then deleting run2, cannot claim (b)); a START that left the directory and fails A14.1. If the script as shipped writes no run2-absent line, (b) does not exist and every START is the run. The integrator is asked, BEFORE the acks, to add that one log line at the end of the invocation (`RUN2 DIR ABSENT` or `RUN2 DIR PRESENT`), so an honest no-data failure stays recoverable; that is a new script sha (A12.1).

**A16.2 What a spent try is (F3; replaces A15.4's trigger, extends A7.6).** Every run2 that left `tickcost_out\run2` and is not (i) PASS, (ii) FAIL, or (iii) an INCONCLUSIVE from W2 step-0 k* > 25 (A7.6) is a spent try. That includes a monitor self-test VOID, a quiet-gate REFUSE inside the driver, a mid-run lock_stop, an analyzer overall VOID (rc 2) for a reason other than W2 k* > 25, a failed ticks check and a malformed pins row. A7.6's "no third try ... without a new orchestrator or owner ruling" and its last bullet apply to each: nothing is re-run on the same pins without a new A-section and acks, and an environmental failure that spends the try (for example a quiet gate that is never quiet) can only be resolved by that ruling.

**A16.3 The P5-route pins rule cites its source (F5).** A15.5's "voids run2 under A14.1" is replaced by "under A12.1/A13.1 step 2": the pins row is read after step 1, and a mismatch with A9.3 voids run2 as A12.1 voids a run whose START sha is not acked.

**A16.4 The lock helper is pinned (N7).** `heavylock.ps1`, dot-sourced by the script, writes the audit lines A16.1 and A15.3 rely on and is not pinned by the script. Its sha12 as read by t1110-reviewer (#10623) is **352c147391fd** (mtime 2026-10-29). Step 1 re-hashes it with Get-FileHash SHA256 and it must equal that value; a different sha voids run2 under A12.1. The end marker A14.1 accepts includes the variant `LOCK RELEASED (UNVERIFIED: HEAVY-RUN.lock still exists)`; the unlock removes the lock directory with errors silenced (heavylock.ps1 Unlock-Heavy), so an audit LOCK RELEASED line does not prove the lock directory is gone, and a stale directory after a kill is cleared by the integrator under the orchestrator's ruling, not by this text.

**A16.5 Corrections and hash method (notes N4, N8; F-note on hashing).** A15.2's example is wrong: the analyzer's verdict() catches an AssertionError and returns a width VOID with rc 2 (tickcost_analyze.py, verdict); an `ANALYZE rc=` of 1 arises from an uncaught exception. The rule (rc outside {0, 2} is VOID) is unchanged. Line numbers cited in A14.5, A15.1 and A15.7 (:108, :95-97, :4, :26-27, :40) are those of earlier script versions; the cite is the TEXT of the line (for example the `VOID: <w> pins ticks = missing` line), not its number. Every ack that names a script or PREREG sha quotes `Get-FileHash -Algorithm SHA256`, first 12 hex, lowercase-compared (one reviewer's opus tool path reported E3E4E15240F4 for a file whose Get-FileHash sha12 is E96822BD6790).

## A17. Amendment 2026-11-10 03:36 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10649 (B1, B2, F3-F5 and notes N6-N9) on A16. Base file sha12 4968e3e628c0 (120,133 B), pure append. A7.x-A16.x stand as written except where this section replaces a statement. No run has started: text before data.

**A17.1 Visible invocations are LOCKING lines (B1; replaces A16.1's counting sentence).** A hard kill or a host crash does not run the script's finally block (tested by t1110-reviewer's opus with Stop-Process -Force), so a kill between the audit LOCK HELD and the START line can leave NOTHING in `s7-run2.log`; A16.1's "audit LOCK HELD equals visible invocations" would then fail every later honest run2. The script therefore writes a `LOCKING <tag>` line to `s7-run2.log` immediately BEFORE it calls Lock-Heavy (a script change, requested in A17.7). A visible invocation is a LOCKING line. Step 1 requires: (i) the audit log's LOCK HELD count for the run's tag, matched EXACTLY on `what=<TAG>`, is **at most** the number of LOCKING lines in `s7-run2.log` (not equal: Lock-Heavy can wait indefinitely and be killed, leaving a LOCKING with no audit LOCK HELD); a deleted or edited log is still caught, because then the audit count exceeds the visible count; (ii) every START line has a LOCKING line before it. If the script as shipped writes no LOCKING line, A16.1's equation stands as written.

**A17.2 The word START, and the class (c) sentence (B2, N8; replaces A15.1/A16.1's wording).** START is defined as the `s7-run2.log` line that BEGINS `LOCK HELD;` (the script's line; the audit log's own LOCK HELD line is never called START). **(c) Every START that is not a VOID ATTEMPT under A16.1 (b) as amended here is the run (A14.2), judged under A13.1 and A14.1; it is VOID if it has no LOCK RELEASED (script log or audit) whatever the directory state, or if it fails A14.1.** The earlier closing "every START is the run" and "every other START makes run2 VOID" are one rule: the run is the first such START, and it is VOID or valid by these tests. Every (c) START is a spent try, whether or not `tickcost_out\run2` exists (N6).

**A17.3 A VOID ATTEMPT needs a short wall time (F3; amends A16.1 (b)).** A16.1 (b) required a LOCK RELEASED, no ANALYZE line and a RUN2 DIR ABSENT line. A run could be killed after the driver wrote per-sample lines, with run2 then deleted inside the script's poll sleep, and satisfy all three while the log cannot show the deletion. (b) therefore ALSO requires: **no DRIVER END line, or a DRIVER END whose `wall=` is at most 120 s** (honest no-data driver exits are rc 1, 2 or 3 before the directory is created and take seconds). Any longer run is (c).

**A17.4 The lock helper hash is logged by what ran (F5; strengthens A16.4).** A16.4 pins heavylock.ps1 sha12 352c147391fd by a reviewer re-hash AFTER the run, which does not show what the script dot-sourced. The script logs heavylock.ps1's sha256 on the START line next to its own sha256 (requested in A17.7); step 1 compares it, lowercase, with the value of A16.4 (full sha256 352c147391fd62f66072d2fafa3497bd6cf13864d5f2bedeafb59afc81c07aae, re-hashed by this builder on 2026-11-10 from `lanes\engine-1024\heavylock.ps1`, mtime 2026-10-29 02:43:06). A different value voids run2 under A12.1.

**A17.5 Step 1's read set, restated (N7; sharpens A13.1/A14.3).** Step 1 reads ONLY: `s7-run2.log`; the lines of HEAVY-RUN.audit.log for the run's tag; and the Get-FileHash SHA256 of `s7_run2.ps1` and `heavylock.ps1`. The read ban of A14.3 on verdict.json, `tickcost_out\run2`, `s7-run2.stdout.txt`, `s7-run2.stderr.txt` and `s7-run2.analyze.stderr.txt` stands until both step-1 posts exist.

**A17.6 Label only (N9).** A16.2's case (iii) (an INCONCLUSIVE from W2 step-0 k* > 25) and "an analyzer overall VOID for a reason other than W2 k* > 25" can overlap where a PD width is VOID and W2 reads k* > 25; the outcome is the same (A7.6: no third try without a ruling), only the label differs.

**A17.7 Script changes requested BEFORE the acks (a request, not a rule; one new script sha).** (i) Write `LOCKING <tag>` to `s7-run2.log` immediately before Lock-Heavy (A17.1). (ii) In the finally block, call Unlock-Heavy FIRST (or wrap the RUN2-DIR log line in try/catch), so an unwritable log cannot leave the lock stuck with no LOCK RELEASED anywhere. (iii) Log heavylock.ps1's sha256 on the START line (A17.4). The re-pin to the post-A17 PREREG sha12 rides with them, and both reviewers ack the one final script sha (A12.1).

## A18. Amendment 2026-11-10 03:48 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10679 (B1, B2, F3, F4, F5 and notes N6-N10) on A17. Base file sha12 1359ac317d70 (124,683 B), pure append. A7.x-A17.x stand as written except where this section replaces a statement. No run has started: text before data. The script the integrator posted (sha12 66e30d356f09) already carries A17.7 and pins the post-A17 text; it will be re-pinned to the sha this append produces.

**A18.1 One run, and a later START is spent (B1; reconciles A14.2 with A17.2).** A14.2 and A17.2 are read together as follows. The run is the FIRST START (A17.2). **A START that follows an earlier START with no new A-section between them is a SPENT TRY: it is the run only in the sense that it is judged and is VOID**, whatever the first START left behind. A START that follows a VOID ATTEMPT (A16.1 (b) as amended) WITH a new A-section naming the cause, acked by both reviewers on its own sha and on the script sha that runs, is a legitimate later START and is judged under A13.1 and A14.1. The integrator may make the script refuse when `s7-run2.log` already holds a `LOCK HELD;` START line under the same PREREG pin; that refusal is then a REFUSED before the lock (not an attempt), and it is a script change (a new sha and both acks, A12.1).

**A18.2 The VOID ATTEMPT time bound (B2; amends A17.3).** A16.1 (b) also requires that the RUN2 DIR ABSENT line's timestamp be **at most 180 s after the START line's timestamp** (both are `Get-Date -Format o` stamps in `s7-run2.log`, so the number is visible in the log), and, if a DRIVER END line exists, its `wall=` is at most 120 s (A17.3). A run that the driver wrote into for minutes, then had its python child killed, run2 deleted and the script stopped with Ctrl+C in its poll sleep (PowerShell runs finally on Ctrl+C, a hard kill skips it; the driver's append opens and closes the file per write) writes ABSENT and LOCK RELEASED with no DRIVER END and no ANALYZE; the 180 s bound is what makes that path fail (b). Any later ABSENT line is class (c).

**A18.3 The invocation match is time-ordered, and today's state is bound (F3; replaces A17.1 (i)).** A17.1's "audit LOCK HELD count at most the LOCKING count" can be padded: delete `s7-run2.log` and run2, call the script N times while the lock is held elsewhere and kill each in Lock-Heavy (each writes a LOCKING line and no audit LOCK HELD), then run once; `k + 1 <= N + 1` passes. Step 1 therefore requires, instead: (i) **each audit LOCK HELD line for the run's tag, matched EXACTLY as written on that invocation's LOCKING line (the tag's case is kept; Windows ValidatePattern is case-insensitive, the match is not), has its own LOCKING line immediately before it in time, with no other audit LOCK HELD line for that tag between the two**; and (ii) a state bound AT ACK TIME: at the clock time above `s7-run2.log` is ABSENT, `tickcost_out\run2` is ABSENT, and the first 31,093 bytes of `D:\AI-project\lanes\engine-1024\HEAVY-RUN.audit.log` (31,093 B, no growth since the reviewers' reads) hash to sha256 **99a44b29b8e740e152cca36302f0d900792171a4c30cf90c5db3fbdea9a64888** (computed by this builder); step 1 re-hashes that prefix (the audit log is append-only; later lines are other runs) and it must be equal, and `s7-run2.log` must hold no LOCKING line from before the acks. A different prefix, or a pre-ack LOCKING line, voids run2 under A12.1. Deleting the audit log is caught by the prefix (a shorter file cannot hash equal).

**A18.4 Reading the log lines (F4, F5, N9).** Every `s7-run2.log` line is `<Get-Date -Format o> <text>`. A line IS a START when its text AFTER the timestamp begins `LOCK HELD;`; a line IS a LOCKING line when its text after the timestamp begins `LOCKING `. A line belongs to an invocation when its timestamp is on or after that invocation's LOCKING line and before the next LOCKING line (neither log records a script PID; the audit's pid= may be paired with a PID the integrator optionally logs on the LOCKING line, A18.6). LOCK RELEASED (script log or audit) belongs to the invocation whose span contains it.

**A18.5 Paths that end as a spent try and are recoverable only by a ruling (N6, N7, N8; labels).** The 120 s and 180 s bounds are fixed now, not measured: an honest no-data driver exit (rc 1, 2 or 3 before the directory is created: imports, about six local git calls, a pyd hash) is expected to take about 15 to 45 s as the script's poll rounds it, and a hung git call that exceeds the bound makes the attempt class (c). Also class (c) and recoverable only by an orchestrator or owner ruling (A16.2): a host crash or hard kill right after START; a log failure swallowed at the RUN2-DIR line (no ABSENT line, so not (b)); both logs unwritable at the end. "Every (c) START is a spent try" (A17.2) includes a valid PASS or FAIL, which spends the try in the A7.6 sense and is harmless; the label of A16.2 for a PASS or FAIL stays as written there.

**A18.6 Optional script items (a request, not a rule).** The integrator may add the invocation's PID to the LOCKING line (A18.4) and the one-line refusal of A18.1, and may fix the cosmetic header line 1 that still says "A9 .. A16". Any such change is a new script sha and needs both acks again (A12.1); none is a condition of this section.

## A19. Amendment 2026-11-10 04:01 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data)

Folds t1110-reviewer #10705 (B1, F2 and notes N3-N6) on A18. Base file sha12 0a5ffdfe544a (130,029 B), pure append. A7.x-A18.x stand as written except where this section replaces a statement. No run has started: text before data. The script the integrator posted pins the post-A18 sha12; it is re-pinned to the sha this append produces and needs no other change for this section.

**A19.1 The tag match is case-INsensitive and covers every run2 audit line (B1; amends A18.3 (i)).** The script builds its tag as `D4 s7 tick-cost run2 (A7) HEAD <HeadSha> K <KSha>` from the arguments as typed, and its ValidatePattern accepts upper case, so a run with `-HeadSha F93F94F9` carries a different tag string from the lowercase one, and A18.3 (i)'s case-exact match would never look at its audit LOCK HELD line (attack: run once with the upper-case sha, read the data, delete `s7-run2.log` and run2, run again lowercase). Step 1 therefore pairs EVERY audit LOCK HELD line AFTER byte 31,093 of HEAVY-RUN.audit.log whose what= field contains `D4 s7 tick-cost run2`, compared case-insensitively, with a LOCKING line in `s7-run2.log` (the latest LOCKING line before it in time, N6), and **any audit LOCK HELD line of that family without a paired LOCKING line voids run2 under A12.1**. Whatever its sha arguments' case, a run that left an audit line is seen.

**A19.2 The board is the outside witness (F2; strengthens A18.3).** A local file scheme loses to deliberate editing (restoring the audit log to exactly its first 31,093 bytes passes the prefix hash). The integrator's own START and END lines are allowed on the board during a heavy window (COMMON.md quiet rule), so the integrator POSTS the full `LOCKING` line, the full `LOCK HELD;` START line (with its two sha256) and the LOCK RELEASED line on the board as they happen; step 1 requires every audit LOCK HELD line of the family after the prefix to match a posted LOCKING line by timestamp and tag. An audit line with no posted match, or a posted line with no log match, voids run2 under A12.1. Where the integrator cannot post (the board refuses), the lines are saved to the outbox and posted after the END line; the match is still required, and a host-local edit remains a TRUST ASSUMPTION that this text discloses and does not claim to remove.

**A19.3 The legitimate predecessor, widened (N4; amends A18.1).** A START that follows an earlier START with a new A-section between them is legitimate in two cases: after a VOID ATTEMPT, and after a (c) spent try that is followed by an orchestrator or owner ruling recorded in that new A-section (A16.2). Without a new A-section it is a spent try (A18.1).

**A19.4 A VOID ATTEMPT's DRIVER END (N3; tightens A17.3/A18.2).** If a DRIVER END line exists in a VOID ATTEMPT, its `rc=` must also be 1, 2 or 3 (the driver's no-data exits before the directory is created); any other rc is class (c). Honest no-data wall times are expected at about 15 to 30 s and are not measured.

**A19.5 Wording and recommendations (N5, N6, N7, N10).** "Immediately before it in time" in A18.3 (i) is read as "the latest LOCKING line before it". The optional script refusal of A18.1/A18.6 (refuse when `s7-run2.log` already holds a `LOCK HELD;` START under the same pin) is RECOMMENDED, because an accidental re-run after an honest VOID ATTEMPT spends the try; it is still not a condition of this section (a new script sha needs both acks, A12.1). Lock-Heavy's empty catch can leave a lock taken with no audit line (a LOCKING with no audit LOCK HELD and a stale lock directory): classified not-an-attempt in A18, the lock cleared by the integrator under an orchestrator ruling. The cosmetic script header line 1 ("A9 .. A16") is left to the integrator.

## A20. Amendment 2026-11-10 13:57 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data): s7 run3, the ONE change = the claude-mem Chroma MCP server stopped

Written by t1110-builder at the orchestrator's D-478 request (#10953; owner 13:55: "third K timing run FIRST, Chroma server stopped"). Base file sha12 5f828767d069 (133,865 B, 0 CR), pure append. A7.x-A19.x stand as written except where this section replaces a statement. No run has started: text before data (D-239).

**A20.1 The ruling this rests on (A7.6, A15.4, A16.2).** s7 run2 left `tickcost_out\run2` and read overall VOID (D-470, #10885): PD9101 PASS, PD9102 PASS, W2 INCONCLUSIVE-BY-INSTRUMENT (k* 29 > 25). By A16.2 (iii) and A7.6 that is a spent try, and A7.6 says "NO third try, NO tick or K_MAX change without a new orchestrator or owner ruling". **D-478 is that ruling, for exactly ONE run3**: the owner ordered a third K timing run first, with the Chroma server stopped (owner 13:55, via the orchestrator, #10953). It is a ruling under A7.6 and A15.4, not a change of any pin. **A FOURTH TRY IS EXCLUDED**: this section registers no run4; a run3 that is a spent try under A16.2 ends the matter under A7.6's last disposition unless a later orchestrator or owner ruling says otherwise. A pre-registered VOID is never lifted (D-255); run2's VOID stands and its data is not reused.

**A20.2 What is IDENTICAL to run2 (nothing here is re-chosen).** The arms: HEAD = origin/main = `claude/int3` = f93f94f9afc0b0f8b222cfe533a1f15353ecee6b (D-468, #10873; read again with git.exe at A20's clock time: origin/main and claude/int3 both f93f94f9afc0b0f8b222cfe533a1f15353ecee6b), and D4 = K3 = c0a45dfc566af469c6bcc31bd9609ab841d971c8 (`HEAD..K` = 5 commits, read again: 5). The harness files at their A19 pins: tickcost_driver.py 54ce06289be3, tickcost_child.py 35b372c8039f, tickcost_analyze.py b5b901ca040d, README-TICKCOST.md 4132ddfd63f7 (re-hashed at A20's clock time); the pyd 81e1208d4041; ticks 16,000 for PD9101, PD9102 and W2; K_MAX 25; the A7.2 argv apart from `--out`; the A7.3 bar (5%, endpoint median(D4)/median(HEAD) - 1) and every endpoint; the A7.6 disposition applied to run3 as written ("W2 step-0 k* > 25 again: INCONCLUSIVE-BY-INSTRUMENT, NO further try"); the K-landing rule of A11.3 and A12.2, read with "run3 alone" where they say "run2 alone" (A7.4: every width is re-measured into a NEW `--out`; run2's directory and data are NOT reused, read or pooled). Both full shas above are named in this file (A8.6).

**A20.3 The ONE change: the Chroma MCP server is stopped before START, and its absence is logged at START and at END.**
- **What "the Chroma server" is.** The claude-mem Chroma MCP server as it ran in the 11:40-12:40 CST sampler (CPU-BURST-SAMPLER.md): the process chain uvx.exe -> uv.exe -> `chroma-mcp.exe` (command line `chroma-mcp.exe --client-type persistent --data-dir ~/.claude-mem/chroma`) -> python.exe -> python.exe (pids 27068, 33376, 1708, 13200, 22564 at A20's clock time; the pids are not part of the rule). The script identifies it by rule, not by pid: **every process whose command line matches `chroma-mcp`, plus every descendant of one** (the python children carry no such text but descend from it).
- **Who stops it.** The integrator, before the run, as a deliberate act with the orchestrator's D-478 order; the script never stops, kills or restarts anything (A20.4 (a)). No other process or service is stopped, paused or restarted for run3, and the A6/A7 quiet-window rules apply unchanged.
- **The START check (script).** Immediately after the `LOCK HELD;` START line the script counts the processes of the rule above and logs `CHROMA AT START: 0 processes (absent)` or `CHROMA AT START: N processes (PRESENT: name pid ...)`. **If any is present the run is a VOID ATTEMPT**: the script logs `VOID ATTEMPT: Chroma MCP server alive at START`, does NOT start the driver, and runs its finally block (RUN3 DIR ABSENT, LOCK RELEASED), so it has no DRIVER END and its ABSENT line is within seconds of START, which meets A16.1 (b) as amended by A17.3 and A18.2. A VOID ATTEMPT is not a spent try (A18.1): a later START needs a new A-section naming the cause, acked by both reviewers on its own sha and on the script sha that runs.
- **The END check (script).** After the driver and analyzer have finished (or after a refusal that reached the run), the script logs `CHROMA AT END: 0 processes (absent)` or `CHROMA AT END: N processes (PRESENT: ...)`. A PRESENT line at END is REPORTED with the verdict and does NOT by itself change run3's disposition (the rule A20.1 sets is a START rule; claude-mem can respawn its server, and that is exactly what the sampler suggested). Step 1's reviewers record both lines in their posts.
- **Reason, stated as a hypothesis (the owner's, the orchestrator's, and mine).** CPU-BURST-SAMPLER.md (sha256 A633B5E8CDD189612615CF0B6CC1C65747D3FB0FA3E3DC78642E84984F4EF2A4, #10911) found one python.exe, the child of that Chroma server, leading 33 of 48 CPU bursts above 12% of all 28 CPUs in a 60-minute hour with the group working as normal, and run2's step-0 W2 voids reason=cpu were 28 of 178 samples (RUN2-CPU-VOID-CAUSE.md sha256 BA643F68D5586EF068AA31218156A7DD5FCCC4B4E6F6E6A7365059314B87D4DC). That Chroma caused run2's voids is LIKELY, NOT PROVEN (a different hour; 1 s averaging against the monitor's 0.21 s readings). Run3 tests it and claims no cause from either outcome: a W2 k* <= 25 at run3 does not prove Chroma was the cause, and a k* > 25 does not exclude it.

**A20.4 The script, and the run2 protocol carried to run3 by renaming.**
- (a) `s7_run3.ps1` is `s7_run2.ps1` (sha12 9247070d6804) with ONLY these changes, shown as a unified diff in the integrator-facing post: the out dir (`tickcost_out\run3`), the run tag (`D4 s7 tick-cost run3 (A20) HEAD <HeadSha> K <KSha>`), the log and side files (`s7-run3.log`, `s7-run3.stdout.txt`, `s7-run3.stderr.txt`, `s7-run3.analyze.stderr.txt`), the header and the RUN3 DIR log lines that carry the run's name, the PREREG pin on line 29 re-pinned to the sha12 this append produces, and the two Chroma checks and the VOID ATTEMPT branch of A20.3. The refusals, the heavylock sequence, the monitor loop, the A7.2 argv, the TICKS OK read-back and the analyzer call are unchanged.
- (b) **A12-A19 apply to run3 with "run2" read as "run3"**: the one-run rule and what a spent try is (A14.2, A16.2, A17.2, A18.1), the VOID ATTEMPT tests (A16.1 (b), A17.3, A18.2), the LOCKING-line pairing in either case (A17.1, A18.3, A19.1: the family is `D4 s7 tick-cost run3`, compared case-insensitively), the board as the outside witness (A19.2), the script and heavylock hashes on the START line (A17.4), step 1's read set and the read ban on `verdict.json`, `tickcost_out\run3` and the side files until both step-1 posts exist (A13.1, A14.3, A17.5), and the A12.1 rule that a script sha or a PREREG pin that differs from what both reviewers acked voids the run. A12.4's D-row for the int3 move is cited on the START line as before; no int3 move is made for run3 (claude/int3 already sits at f93f94f9afc0b0f8b222cfe533a1f15353ecee6b), so the integrator cites D-468.
- (c) **The state bound at ack time (A18.3 (ii) restated for run3).** At A20's clock time `s7-run3.log` is ABSENT and `tickcost_out\run3` is ABSENT; `heavylock.ps1` has sha256 352c147391fd62f66072d2fafa3497bd6cf13864d5f2bedeafb59afc81c07aae (A16.4, unchanged); and the first **31,330 bytes** of `D:\AI-project\lanes\engine-1024\HEAVY-RUN.audit.log` (its whole current length; last write 2026-11-10 10:29:32 CST, the end of run2) hash to sha256 **cc70c3646fc905a5824cb8a3609963fd706b11ccde74192a714575ec07d8b8c7** (computed by this builder). Step 1 re-hashes that prefix; every audit LOCK HELD line of the run3 family after it must pair with a LOCKING line in `s7-run3.log` and a posted board line (A19.1, A19.2). The A18.3 prefix of run2 (31,093 B) is superseded for run3 by this one.

**A20.5 What this section does not change.** No bar, endpoint, tick count, K_MAX, effect, boundary, red or arm is changed; the A7.6 disposition, the K-landing rule and D-255 stand. If run3 reads PASS or FAIL it is judged as A11.3/A12.2 say; if W2 step-0 k* > 25 again, W2 is INCONCLUSIVE-BY-INSTRUMENT, K does not land, and there is no further try without a new ruling (A20.1).

**A20.6 Acks asked on the NEW sha, text before code (D-467).** t1110-reviewer and t1110-reviewer-b, blind first read, on this PREREG's new sha AND on `s7_run3.ps1`'s sha (A12.1), before anything is stopped or started; prefix proof of A19's 5f828767d069 / 133,865 B in the post.

## A21. Amendment 2026-11-10 16:03 CST by the system clock (D-239; append-only; PREREG TEXT ONLY, no data): s7 run4, the LAST try, claude-mem held off by its own setting

Written by t1110-builder at the orchestrator's D-480 request (#10997; owner 15:14: ONE re-run, run4, claude-mem held off for the hour; GO on the method and its test D-481, #11005). Base file sha12 0e85ab014d32 (142,491 B, 0 CR), pure append. A7.x-A20.x stand as written except where this section replaces a statement. No run has started: text before data (D-239).

**A21.1 The ruling, and what "last" means (A7.6, A15.4, A16.2, D-479, D-480).** s7 run3 left `tickcost_out\run3` and read as a spent try by the text (D-479, #10982): its driver refused at 76 s on the quiet gate (a foreign python in the window, t1110-reviewer-b's LIGHTRUN, #10979), step 1 failed on (ii) and (iii), and no timing was taken. **`verdict.json` and `tickcost_out\run3` are SEALED: nobody reads them, and run3's data is not reused**; run2's data is not reused either (A20.1, A7.4). D-480 (owner 15:14) orders ONE more run, **run4, and it is the LAST: after run4 NO further try is registered or permitted on ANY outcome, a PASS, a FAIL, a VOID, a refusal or an INCONCLUSIVE-BY-INSTRUMENT**, unless a later orchestrator or owner ruling says otherwise in a new A-section. What counts as run4: any invocation of `s7_run4.ps1` that writes a START line (a line that begins `LOCK HELD;`, A17.2) is run4 and is spent, whatever it ends as, **including a VOID ATTEMPT** (A20.3's Chroma check at START included). An invocation that never reaches the lock writes no START and leaves nothing (A18.1), so it may be repeated; I read the orchestrator's "including a refusal" as the refusals a START-bearing run can end in, and I state the reading here so it can be corrected before data.

**A21.2 What is IDENTICAL to run2 and run3.** Everything A20.2 lists, unchanged and re-read now: HEAD = origin/main = `claude/int3` = f93f94f9afc0b0f8b222cfe533a1f15353ecee6b and D4 = K3 = c0a45dfc566af469c6bcc31bd9609ab841d971c8 (`HEAD..K` = 5), the harness files at their A19 pins (tickcost_driver.py 54ce06289be3, tickcost_child.py 35b372c8039f, tickcost_analyze.py b5b901ca040d, README-TICKCOST.md 4132ddfd63f7), the pyd 81e1208d4041, ticks 16,000 for PD9101, PD9102 and W2, K_MAX 25, the A7.2 argv apart from `--out`, the A7.3 bar and endpoints, the A7.6 disposition applied to run4 as the run ("W2 step-0 k* > 25 again: INCONCLUSIVE-BY-INSTRUMENT, K does not land"), and the K-landing rule of A11.3 and A12.2 read with "run4 alone". The integrator cites **D-468** on the START line (A12.4: no int3 move is made; claude/int3 already sits at f93f94f9afc0b0f8b222cfe533a1f15353ecee6b).

**A21.3 The ONE change from run3: claude-mem is held off by its own setting, with a tested hold and a tested restore.** A20.3's Chroma checks stand (the rule, the START check that makes a present server a VOID ATTEMPT, the END check). What changes is HOW the server is kept absent. run3's own log shows why stopping the process is not enough: the integrator's stop gave `CHROMA AT START: 0 processes (absent)` at 14:21:00 and the same six processes (uv, uvx, chroma-mcp.exe, two pythons, one conhost) were back at `CHROMA AT END` 14:22:18, because the claude-mem WORKER respawns its Chroma MCP server on first use. The worker builds its Chroma manager at boot only when the setting `CLAUDE_MEM_CHROMA_ENABLED` is not the string `false` (plugin 15.15.1 worker-service.cjs lines 3202 and 4158: with `false` it logs "Chroma disabled via CLAUDE_MEM_CHROMA_ENABLED=false, using SQLite-only search"). The hold therefore sets that key and restarts the worker. **The hold test of D-481 (builder, 2026-11-10 15:44-16:01 CST, #11015) read: chain 6 processes at baseline, 0 from the worker's restart through every minute of a 10-minute hold with a worker running throughout, the settings file restored byte-for-byte (sha256 equal), the chain back on first use, 13 sampler bursts of which 12 fell in the one minute of the new worker's boot (15:48:06-15:48:59) and none from 15:49 to the end of the sampler about 10 minutes later.**
- **Hold steps, run by the integrator after its compose WAIT and after all three `QUIET` posts (A21.4), BEFORE the START:** (H1) copy `~\.claude-mem\settings.json` to a backup OUTSIDE `.claude-mem` and hash it; the tested file was sha256 5cc276a94ff45713be350ef7b00413bfdfc4d8c729658aa876b2bc6cca164f15 (360 B), and any other hash is recorded, not blocking, because the restore puts back the backup's own bytes. (H2) add ONE key, `"CLAUDE_MEM_CHROMA_ENABLED": "false"`, after the last key (a comma on the previous line), UTF-8 without a BOM, same line endings; the tested result hashed sha256 e5dadb3759ccefc109332257c6d7227325c0e9fd190b16574a3dd4dcb0929cb3, and the file must still parse as JSON. Nothing else under `.claude-mem` is touched. (H3) `POST http://127.0.0.1:<port in worker.pid>/api/admin/shutdown?reason=restart` (HTTP 200 `shutting_down`), THEN run `~\AppData\Local\claude-mem\bin\claude-mem.exe start` (the SessionStart hook command; it prints `{"continue":true,"status":"ready",...}`): the route only SHUTS the worker down (its health reads managed false), and left alone a new worker came up only after a hook event, 3.5 minutes later in the test, so the explicit start is part of the method. Check that worker.pid names a live bun.exe running `...\claude-mem\15.15.1\scripts\worker-service.cjs --daemon` and that `/api/health` is ok. (H4) Check the chain count with A20.3's rule: it must read 0. The new worker's boot cost about one minute of CPU bursts in the test (12 bursts, max 24.8 % of all CPUs, bun and Defender leading), so **wait at least 3 minutes after `/api/health` reads ok, re-check 0, and only then launch**; the hold is never applied inside the START quiet window. (H5) launch `s7_run4.ps1`; its own START and END checks log the chain count.
- **Restore steps, after the script's LOCK RELEASED line:** (R1) put the backup bytes back over `settings.json` and confirm its sha256 equals the hash taken at H1. (R2) the same shutdown POST and `claude-mem.exe start`, check `/api/health` ok and `/api/chroma/status` healthy (it starts the Chroma chain lazily, 5 direct matches in the test). (R3) report the restore, or its failure, on the board at once. During each worker restart claude-mem captures nothing (about 3.7 minutes in the test between the restore POST and the start), and while the key is `false` its search is SQLite-only and `chroma-sync-state.json` does not change (frozen for the whole hold; after the restore it was rewritten and sync resumed; whether observations written during the hold are back-filled into Chroma is NOT known). These are the costs the owner accepted for the hour.

**A21.4 The QUIET rule of D-479 item 5, written into the run.** After the integrator posts its compose WAIT, each other role posts `QUIET <name>` (nothing running, no subagent): t1110-builder, t1110-reviewer, t1110-reviewer-b. The integrator launches only when all three have posted. No LIGHTRUN and no subagent starts while a WAIT or START is the integrator's newest board line. The three posts and their board numbers are cited on the integrator's START post. A foreign python, pytest or subagent seen in the run's window by the driver's quiet gate or by step 1 is not excused by a role's `QUIET` post; the rule exists because the driver's own quiet gate refusing at START spends the try (A21.1), exactly as run3's did.

**A21.5 What a PRESENT Chroma server at END does (decided now, before data; A20.3's END rule made final).** `CHROMA AT END: N processes (PRESENT ...)` is REPORTED beside run4's verdict and does NOT change its disposition: the run is judged by A13.1, A14.1 and the A7.6 disposition as written, because the log cannot say WHEN the server returned. It does change the READING: a run4 that ends with Chroma PRESENT is not read as a test of the Chroma hypothesis in either direction (a W2 k* <= 25 would not show Chroma was the cause, a k* > 25 would not show it was innocent), and the integrator's post says so. A VOID ATTEMPT at START (Chroma present when the START line is written) is a spent try (A21.1), which is why H4 re-checks the chain before launching.

**A21.6 The run2 protocol carried to run4 by renaming, and the state bound at ack time.** A12-A19 and A20.4 (a)-(b) apply to run4 with "run2" read as "run4" (A20.4's mapping, one step on): `s7_run4.ps1`, `s7-run4.log` and its side files `s7-run4.stdout.txt`, `s7-run4.stderr.txt`, `s7-run4.analyze.stderr.txt`, `tickcost_out\run4`, the tag family `D4 s7 tick-cost run4 (A21)` compared case-insensitively (A19.1), the board as the outside witness (A19.2), `RUN4 DIR PRESENT/ABSENT`. `s7_run4.ps1` is `s7_run3.ps1` (sha12 45a3f5353d77, untouched) with ONLY: the header, the out dir, the log and side files, the tag, the PREREG pin re-pinned to the sha12 this append produces, and the RUN4 DIR lines; the Chroma checks and the VOID ATTEMPT branch are run3's unchanged. **State at A21's clock time:** `s7-run4.log` is ABSENT, `tickcost_out\run4` is ABSENT, `tickcost_out\run3` is PRESENT and sealed; `heavylock.ps1` has sha256 352c147391fd62f66072d2fafa3497bd6cf13864d5f2bedeafb59afc81c07aae (A16.4, unchanged); and the first **31,571 bytes** of `D:\AI-project\lanes\engine-1024\HEAVY-RUN.audit.log` (its whole current length; last write 2026-11-10 14:22:18 CST, the end of run3) hash to sha256 **70007996402ecfeefdbb47a950ba9366eb615bb942dfac9c294cee9ed5f8994f** (computed by this builder). Step 1 re-hashes that prefix; every audit LOCK HELD line of the run4 family after it must pair with a LOCKING line in `s7-run4.log` and a posted board line (A19.1, A19.2). The A20.4 (c) prefix of 31,330 B is superseded for run4 by this one.

**A21.7 What this section does not change.** No bar, endpoint, tick count, K_MAX, effect, boundary, red or arm; the A7.6 disposition, the K-landing rule and D-255 stand. If run4 reads PASS or FAIL it is judged as A11.3/A12.2 say; if W2 step-0 k* > 25 again, W2 is INCONCLUSIVE-BY-INSTRUMENT, K does not land, and there is no further try (A21.1).

**A21.8 Acks asked on the NEW sha, text before code (D-467).** t1110-reviewer and t1110-reviewer-b, blind first read, on this PREREG's new sha AND on `s7_run4.ps1`'s sha (A12.1), before anything is stopped, edited or started; prefix proof of A20's 0e85ab014d32 / 142,491 B in the post. D-480 puts these acks ahead of the review queue.

## Default-path restatement (1a), 2026-12-10
Append-only; nothing above is edited. Read on origin/main 6380fd80 (the certified record of 2026-12-08); no code was run.
1. **Original claim.** Section 1.1 (Phase A): "with the default model assignment (every unit LIF) every observable of
   the tick ... is **byte-identical** to HEAD 2f5a9c22 on the recorded fixtures". Section E: the engine outcome is
   credited only by Phase B's held-out score of the Brain-owned readout "on a posed problem". Numbers measured:
   - A4.1: 199 passed at D11 28428086. A5 C2 (in D11/PREREG.md): D4 86ad4451 on D11 e9561930, all gates RC=0, 583
     passed. Both were run on fixtures F1-F3: bench KernelTick nets, KernelLsmPool at PD_POOL_CONFIG seeds 9101/9102
     on a pre-drawn drive, and the h01 population (section 4).
   - Section 7 tick cost, s7 runs 2-4 on the K stack c0a45dfc vs HEAD f93f94f9 (arms PD9101, PD9102, W2):
     - run 2 VOID (W2 INCONCLUSIVE-BY-INSTRUMENT, k* 29 > 25);
     - run 3 a spent try, sealed;
     - run 4 VOID (PD9102 planted window; W2 INCONCLUSIVE, k* 31 > 25).
     K is PARKED and not landed (RUN2/RUN3/RUN4-RECORD.md, D-470/D-479/D-484). Phase B never ran.
   Every number is from fixtures or pool-level arms. None is from the Brain's default tick, and none credits an
   engine outcome.
2. **Default reach today: PARTIAL.** The function D4 changes, `KernelTick._propagate` (`reservoir/kernel_tick.py:206`,
   called from tick `:282`, `:293-295`), is reached on the default wake tick on main. The chain is
   `engine/brain.py:4159` Brain.tick -> `:4175` _wake_tick -> `:2771` _drive_reservoir (only when the percept has a
   unit) -> `:2866` reservoir.percept -> `reservoir/recurrent_pool.py:593` percept_drive -> `:608` _tick -> `:823`
   KernelLsmPool.step -> `:825` self._kt.tick. This is the same chain D3's restatement and D11's (this date) cite.
   D4 itself is NOT on main: `_propagate` is still the hard-coded LIF update, and kernel_state has no `model` field. D4
   sits on claude/b1-d4-dynamics-1106 (641fc38b) and claude/b1-d4-on53-1107 (d66b23b0); the K stack c0a45dfc is parked.
   On main the brain's pool is built by `make_reservoir` (`engine/brain.py:129`) with no `models=`, so no non-LIF unit
   could reach the default tick even after D4 Phase A lands, until Phase B's `models=` wire exists (ARC8 row 2).
3. **KP1 on main: OWED.** The counted KP1 ran on pre-merge tip e0958ec3 (d14_reach.py sha12 eecec49b8c31; D14-EVIDENCE.md
   s4, A26.10), and F32 has since changed posed reads to a fork of the pool. The re-count is `d14_reach.py` (pinned sha12
   eecec49b8c31, or its dated re-pin) on a clean worktree of origin/main 6380fd80, with make_brain(seed=0) and 800 ticks
   per D14 PREREG:64. It runs on Luan's PC under HEAVY-RUN.lock and belongs to the "Finish the remaining engine builds"
   thread. Any further seed block is claimed from the board (SEEDS.md) by that thread; none is named or invented here.
   D4's own byte-identity on the default tick (its R1 through TickTrace on a default-driven Brain pool) is a second owed
   run, after K is un-parked and lands. The s7 tick cost has no try left without a new owner ruling (RUN4-RECORD.md).
4. **Status on the default path: NOT MEASURED.** D4 is unlanded and parked, and Phase B never ran. No default-tick number
   exists, and Phase A credits no engine outcome by its own text. Until the KP1 re-count reports, and for D4 until its
   own R1 runs on a default-driven pool on main, nothing cites a default-path claim for D4.
5. **P8:** none. No null was recorded. The s7 W2 outcomes are INCONCLUSIVE-BY-INSTRUMENT (k* 29 and 31 > 25), not nulls,
   so no NULL-RECORD applies. Phase A's claim is byte identity.
- **Wording fix (reviewer D, 2026-12-10; append-only):** in line 2 above, read "PARTIAL" as **"REACHES (structurally; row not landed)"**. The facts are unchanged.
- **Correction (reviewer C, 2026-12-10; append-only):** item 3's "F32 has since changed posed reads to a fork of the pool" is false of main. F32 is on PR 30, not on main; the re-count is of main as is.
- **Item 3 update (2026-12-14; append-only):** KP1 re-count on main is **CARRIED (kernel-reach clause), 25db1218**. The counted run on origin/main 6380fd80 PASSED with KT 394, TI 393 and P 393 (KT - 1 == TI == P), and C and D signed it. The note is docs/handoff/design-rows-2/D14/KP1-MAIN-RESULT-1214.md on claude/d14-repin-1210 at 25db1218. It carries only the clause that the brain's one reservoir kernel is reached on the default loop. Any "grower/learner reads the reservoir" claim stays NOT MEASURED, and the D14 d + 256 grower-feed clause is NOT ON MAIN. This row's own owed run and items 2, 4 and 5 are unchanged.
