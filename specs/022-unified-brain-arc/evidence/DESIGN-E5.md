# LANE E5 -- the six owner-drawn engine connections as wiring-manifest entries (PHASE 1 DESIGN)

## 0. The problem, stated

The owner's engine drawing (specs/022-unified-brain-arc/evidence/engine-structure-2026-09-25.md,
section 1, quoted verbatim in appendix A) names SIX connections:

1. **posed problem** -- Brain -> New neuron(s)
2. **feed** -- New neuron(s) -> Liquid Reservoir ("Neurons is fed into the Reservoir")
3. **transport** -- Brain -> Liquid Reservoir ("WEIGHTS TRANSPORTED BY THE BRAIN")
4. **reservoir** -- Liquid Reservoir -> Readout neurons
5. **readout** -- Brain -> Readout neurons ("THE BRAIN TUNES NEURONS VIA A LEARNING RULE
   (e.g.: STDP, Topographical Clustering, Predictive coding)")
6. **return** -- Readout neurons -> Brain ("THE NEURONS GAIN RELATIONAL PROPERTIES AND
   INFORMATION TO CONNECT TO THE BRAIN")

NONE of the six is declared in the wiring manifest. Reading the declaration surface
(src/snn_data_lake/engine/wiring_manifest.py and the registrant declare_ports functions behind
gates/manifest_gate.py REGISTRANTS) finds no port or edge for reservoir, readout, transport,
return, feed or a posed problem; the control term `growth_stop` hits three times (its lp_in
port, its edge, its REGISTRANTS row). So "wired and charged" (docs/POLICIES.md P4d) is not
CHECKABLE for any of the six: no declared port means no port edge for the region-charge rule
to read, and nothing for p6 to compare against live traffic.

This design is PHASE 1 ONLY: it names the entries, the checkers that verify them, the
posed-path finding, and the one honest blocker (the frozen atlas). No file under src/ or
tools/ is touched by this phase.

## 1. How the manifest declares a connection, and who checks it

- A connection is `declare_port(faculty, Port(...))` twice plus `declare_edge(src_f, src_p,
  dst_f, dst_p)` (engine/wiring_manifest.py:146-153). Edges are 4-tuples; ports are keyed
  `(faculty, port_name)`. An IN port MUST declare `join_policy` in {sum, max, concat,
  typed-merge, arbitrate} and an OUT port MUST declare `delivery_policy` "all-or-none" or
  ("graded", association_source) AT CONSTRUCTION (wiring_manifest.py:84-113) -- a defaulted
  join is the silent-sum defect T020 is named after.
- The ONLY declaration path is gates/manifest_gate.py REGISTRANTS (manifest_gate.py:46-106), a
  curated (module, attr) list; `rebuild_from_registrants()` (109-118) imports exactly those and
  calls their declare_ports. Collecting declarations by import scan is the forbidden mechanism
  (the pygenn incident, T016).
- CI runs `manifest_gate --assert` (manifest_gate.py:121-150): load the committed artifact
  tools/wiring_manifest.nir with strict=False, run the five checks (validate_structure /
  infer_types / check_types / region_check / join_check, wiring_manifest.py:296-299), then
  require the committed artifact to EQUAL the registrant rebuild (the divergence red, 129-134).
  **Any landing edits a declare_ports, adds the REGISTRANTS row, and regenerates the artifact
  in the same commit.**
- region_check (wiring_manifest.py:226-239): `port.region` MUST equal
  `brain_atlas.region_of(port.declaring_module)` -- the manifest cannot invent anatomy the
  atlas does not hold. This is the binding constraint of section 6.
- The SAME manifest is read by gates/p6_gate.py (T023: declared wiring vs measured live
  cross-module traffic) and gates/region_charge_gate.py (T022: the P3 region-charge rule --
  "charged" = reachable AND >= 1 manifest port edge touching the region carrying a MEASURED
  charge attribution from instruments/port_charge_probe). "Registration alone never greens a
  region" (docs/POLICIES.md P3): the entries below make the six connections VISIBLE to these
  gates; they do not make them charged.

## 2. Where each connection happens in code today (file:line)

| # | connection | mechanism (real symbols) | exercised by |
|---|-----------|--------------------------|--------------|
| 1 | posed problem | instruments/taught_problems.py:56 `Problem`, :163-172 `PROBLEMS`, :186-194 `solved`; posed by the brain itself: engine/brain.py:5716-5750 `bind_part_d_reader` / `learn_part_d_episode` / `read_part_d_episode` -> `_g9_apply_source`; growth/growth_loop.py:580-622 `GrowthLoop.run` (open_problem :584); gated problem-keyed at growth/growth_stop.py:188-202 `observe_problem` / `should_grow_problem` | the posed path (chat/admitted source), plus the growth loop's own runs |
| 2 | feed | growth/grown_feed.py:50-53 `feed_drive` ("w_feed @ segment_psp", citing g3 2.10 connection 2); consumed at reservoir/recurrent_pool.py:441-456 `percept_fed` ("G3 P5 feed port"); computed live at readout/posed_problem.py:654-656 via instruments/g5_readout_cells.py:725-736 `pool_features` | the posed path only |
| 3 | transport | reservoir/recurrent_pool.py:208-229 `transported_encoder` (the random encoder with rows 0..L-1 replaced by the L x 64 block w_b, rows rescaled), installed by :421-428 `replace_encoder`; :232 `fresh_encoder` is the swap control | the G1(c) campaign only: instruments/carried_state_controls.py:315-388 (`forbidden_request` :322, `stage_transport` :388) through memory_diagnostic's replay arms |
| 4 | reservoir | instruments/g5_readout_cells.py:725-736 `pool_features` ("one turn's 256-vector: the pool's mean activity over T_in ticks", calling `pool.percept` / `pool.percept_fed`); consumed at readout/posed_problem.py:656-658 `learner.respond(features)` | the posed path only |
| 5 | readout | the brain's producer: instruments/g5_readout_cells.py:601-637 `BrainProducer` (DopamineNuclei behind competence_executive.DopamineModulator, "the ONE RPE -> modulation step"); reward applied at readout/posed_problem.py:666-688 (`producer.factor` :668-673, `learner.interact` :679-686); the rule is R-STDP, plasticity/r_stdp.py, declared LOCAL in GRADIENT_CLAIM | the posed path only |
| 6 | return | growth/grown_code.py:236+ `GrownReturnPort` ("plastic afferents on ACTUAL born targets"), built at readout/posed_problem.py:537-544, applied at :711-723 (packet :704); consumed by the brain's own chat learner through the G9 context: posed_problem.py:854-867 `actor_context`, :870-892 `sync_actor_context`, :946-956 `chat_grown_drives`, :959-982 `chat_grown_deposit`; the learner's sinks are wired by the owner at engine/brain.py:5752-5767 (`_r2_boot`) | the posed path only |

The PosedActor's "owner" (posed_problem.py:575-590 requires `owner._r2_fault is None`,
`owner._g9_actors[problem_id] is self`, `owner._g9_apply_receipt`) is **engine/brain.py** -- the
Brain class itself holds `_g9_actors`/`_g9_apply_receipt` (brain.py:5764-5765) and wires the
chat learner's `teach_sink`/`event_sink` (brain.py:5766-5767). The brain POSES the problems in
code, exactly as the drawing's arrow 1 says.

## 3. The six manifest entries to add

One edge per connection. Faculty names follow the existing convention (the mechanism-holding
module's basename); `declaring_module` is the anatomical holder region_check reads. Shapes are
the BIRTH anatomy (the pool is n=256 at birth and grows prefix-stable, recurrent_pool.py:141-145
-- growth beyond the declared shape is disclosed in section 7, not hidden).

### 3.1 posed problem -- brain.problem_out -> growth_stop.problem_in

- OUT `brain.problem_out`: region "cortex", shape (1,), dtype "i8", unit "problem_id",
  encoding "EVENT", declaring_module "brain", delivery_policy "all-or-none".
- IN `growth_stop.problem_in`: same shape/dtype/unit/encoding, region "cortex",
  declaring_module "growth_stop", join_policy "arbitrate" (one posed problem at a time; the
  gate's verdict is problem-keyed, growth_stop.py:193-202).
- Real symbols: source -- brain.py:5716-5750 (the G9 apply source that binds/teaches/reads a
  posed problem by id); sink -- growth_stop.py:188-202 (`observe_problem(problem_id, solved,
  spend, budget, batch)` / `should_grow_problem`).
- Disclosure: the live problem id is a STRING key into taught_problems.PROBLEMS
  (taught_problems.py:163-172); the port declares the id SLOT as an integer event tag. The edge
  asserts the ROUTE (the brain poses, the growth gate consumes problem-keyed), not the id's
  encoding. The chain between the two endpoints (growth_loop.py:580-622 opens the problem and
  feeds the gate) is a within-route hop the faculty-level edge does not name.

### 3.2 feed -- grown_feed.feed_drive_out -> recurrent_pool.feed_in

- OUT `grown_feed.feed_drive_out`: region "growth" (PENDING the atlas ruling, section 6),
  shape (256,), dtype "f4", unit "drive", encoding "VEC_DENSE", declaring_module "grown_feed",
  delivery_policy "all-or-none".
- IN `recurrent_pool.feed_in`: same shape/dtype/unit/encoding, region "cortex",
  declaring_module "recurrent_pool", join_policy "sum" -- sum is the LITERAL mechanism:
  `percept_fed` adds the feed to the drive `W_in @ x` (recurrent_pool.py:456).
- Real symbols: source -- grown_feed.py:50-53 `feed_drive` (w_feed @ segment_psp, one external
  drive per pool unit); sink -- recurrent_pool.py:441-456 `percept_fed` ("G3 P5 feed port").
  The live atlas itself names this connection: REGIONS comments grown_feed as "the grown units'
  projection into the G1 reservoir (connection 2)" (__init__.py:500-501).
- Disclosure: the feed matrix is the posed actor's (posed_problem.py:510-516 checks it) and the
  segment is grown_code's `segment_psp` (:654); the edge names the drawing's endpoints (new
  neurons -> reservoir), not the actor hop.

### 3.3 transport -- brain.carried_encoder_out -> recurrent_pool.encoder_in

- OUT `brain.carried_encoder_out`: region "cortex", shape (256, 64), dtype "f4", unit
  "weight", encoding "VEC_DENSE", declaring_module "brain", delivery_policy "all-or-none".
- IN `recurrent_pool.encoder_in`: same shape/dtype/unit/encoding, region "cortex",
  declaring_module "recurrent_pool", join_policy "arbitrate" -- `replace_encoder` swaps W_in
  wholesale (recurrent_pool.py:421-428); two encoders cannot sum.
- Real symbols: sink -- recurrent_pool.py:208-229 `transported_encoder` (the copy form: rows
  0..L-1 replaced by the L x 64 block w_b, each row rescaled to the random draw's mean row
  norm) installed by `replace_encoder`; source -- the brain's carried encoder block (the
  drawing: "WEIGHTS TRANSPORTED BY THE BRAIN").
- Disclosure: TODAY no brain-tick code transports weights. The mechanism is exercised by the
  G1(c) campaign's transport stage (carried_state_controls.py:315-388, arms pool-copy /
  pool-act / pool-swap through memory_diagnostic's replay), and the posed path pins the pool's
  W_in by CRC instead (posed_problem.py:127, 189-194). The manifest DECLARES INTENDED anatomy
  -- that is its stated purpose ("p6 compares the two at T023+", wiring_manifest.py:44) -- and
  p6 will hold this gap visible until the default path grows a transport.
- E-prop note: this is a forward copy of carried weights into the encoder, never a learning
  gradient; the e-prop invariant (eprop_transport_gate: a transposed weight may not reach a
  weight update) is untouched by the entry.

### 3.4 reservoir -- recurrent_pool.activity_out -> interaction_learning.features_in

- OUT `recurrent_pool.activity_out`: region "cortex", shape (256,), dtype "f4", unit
  "activity", encoding "VEC_DENSE", declaring_module "recurrent_pool",
  delivery_policy "all-or-none".
- IN `interaction_learning.features_in`: same shape/dtype/unit/encoding, region "cortex",
  declaring_module "interaction_learning", join_policy "sum".
- Real symbols: source -- recurrent_pool.py:458-471 `percept_drive` (returns `total / t_in`,
  the pool's mean per-unit activity; `percept`/`percept_fed` are its two front doors); sink --
  `SpikingInteractionLearner.respond(features)` (readout/interaction_learning.py), called at
  posed_problem.py:656-658 after g5_readout_cells.py:725-736 `pool_features` shapes the turn's
  256-vector.
- Disclosure: the posed readout learner and the brain's chat learner are TWO INSTANCES of the
  same faculty; the manifest is faculty-level anatomy and does not distinguish them.

### 3.5 readout -- dopamine_nuclei.da_out -> interaction_learning.reward_in

- OUT `dopamine_nuclei.da_out`: ALREADY DECLARED (T029: shape (1,), dtype "f4", unit
  "level01", encoding "SCALAR_DENSE", region "midbrain", delivery_policy "all-or-none",
  dopamine_nuclei.py:65-86). This entry adds only the EDGE and the sink port.
- IN `interaction_learning.reward_in`: shape (1,), dtype "f4", unit "level01", encoding
  "SCALAR_DENSE", region "cortex", declaring_module "interaction_learning",
  join_policy "sum".
- Real symbols: the reward that tunes the readout is `producer.factor(...)` (posed_problem.py:
  668-673) applied through `learner.interact` (:679-686) -- the R-STDP third factor; the
  producer is DopamineNuclei behind competence_executive.DopamineModulator
  (g5_readout_cells.py:601-637). The edge declares the drawing's route (midbrain DA -> the
  readout's learning rule); the modulator hop is disclosed here and is NOT a manifest hop.
- The consumer declares the edge (the registrant convention: "the consumer's declare_ports
  also declares THE edge, its subscription", manifest_gate.py:44-45) --
  interaction_learning is a NEW registrant carrying all three of its IN ports and edges.

### 3.6 return -- grown_code.return_out -> interaction_learning.grown_drive_in

- OUT `grown_code.return_out`: region "growth" (PENDING the atlas ruling, section 6), shape
  (9,), dtype "f4", unit "drive", encoding "VEC_DENSE", declaring_module "grown_code",
  delivery_policy "all-or-none".
- IN `interaction_learning.grown_drive_in`: same shape/dtype/unit/encoding, region "cortex",
  declaring_module "interaction_learning", join_policy "sum".
- Real symbols: source -- grown_code.py:236+ `GrownReturnPort` (applied at posed_problem.py:
  711-723); sink -- the brain's chat learner consuming the return through the G9 context:
  `chat_grown_drives` (posed_problem.py:946-956) computes one drive per chat intent
  (len(_IXN_INTENTS) = 9, readout/__init__.py:4-14) and `chat_grown_deposit` (:959-982)
  updates the grown units' out-synapses toward the chat learner's neurons.
- Disclosure: the (9,) dense surface is what the CONSUMER reads (one drive per intent); the
  underlying payload (per-unit afferent (time, weight) pairs, eligibility masks) is
  EVENT-grade detail the dense shape does not carry. The live consumer instance is the
  brain's own chat learner (brain.py:5766-5767 wires its sinks).

## 4. Which existing checker verifies each entry

- **gates/manifest_gate.py --assert (T019)** verifies ALL six, twice over: the five checks on
  the committed artifact (validate_structure: both endpoints exist, directions OUT->IN;
  check_types: dtype/unit/shape agreement under the join; region_check: each port's region
  equals region_of(declaring_module); join_check), and the divergence red (the committed
  artifact must equal the registrant rebuild, so the entries cannot land as artifact-only or
  registrant-only).
- **gates/p6_gate.py (T023)** then compares each declared edge against MEASURED live
  cross-module traffic -- the entries make the six connections comparable, which is the point.
- **gates/region_charge_gate.py (T022)** reads the same manifest for the P3 rule; a region
  becomes "charged" only when a manifest port edge touching it carries a MEASURED charge
  attribution (instruments/port_charge_probe). The entries are the NECESSARY condition for
  "wired and charged"; the probe's neuter-A/B measurement is the sufficient one, and it is
  NOT owed by this phase.
- **gates/gradient_claim_gate.py / eprop_transport_gate** are untouched by the entries but
  bound by them: the readout edge's rule is R-STDP (LOCAL, already declared in
  GRADIENT_CLAIM), and the transport entry is a forward weight copy, never a gradient path.

## 5. Which connections run ONLY on the posed-problem path (a finding, not a failure)

Stated plainly: **the brain's default tick reaches NONE of the six.** README.md:58-61 already
records the reservoir half of this ("At this commit the reservoir kernel runs only on the
posed-problem path (readout/posed_problem.py); the brain's default tick does not reach it (by
static reading...)"). Per connection:

- 1 posed problem: driven by the brain's G9 apply source (brain.py:5716-5750) from the
  chat/admitted path, and by the growth loop's own runs -- not by `Brain.tick()`.
- 2 feed: `percept_fed`'s only live caller with a real feed is posed_problem.py:654-656.
- 3 transport: runs NOWHERE near either path -- it is exercised by the G1(c) campaign
  (carried_state_controls.py:315-388), and the posed path pins W_in by CRC instead
  (posed_problem.py:127, 189-194).
- 4 reservoir: `pool_features` is called only from the posed path (posed_problem.py:656).
- 5 readout: `producer.factor` + `learner.interact` fire only inside PosedActor._effect
  (posed_problem.py:666-688).
- 6 return: consumed through `_g9_context` by the brain's chat learner
  (posed_problem.py:854-982) -- chat-driven, not tick-driven.

This is a finding, not a failure: the manifest's job is to DECLARE the anatomy so the
instruments can hold the gap visible (p6) and so charge becomes measurable the day the
default path grows these wires (P3: "registration alone never greens a region" -- and equally,
unregistered wiring cannot be measured at all).

## 6. The honest blocker: the frozen atlas does not know the grown-neuron modules

region_check requires `region_of(declaring_module) == port.region`, and `region_of` reads the
FROZEN pre-G8 LEGACY tables only (brain_atlas.py:37-45; the freeze and its rationale at
__init__.py:778-786). Atlas-known today: brain, growth_stop, recurrent_pool,
interaction_learning, dopamine_nuclei (cortex/midbrain). NOT known (region_of -> None):
grown_feed, grown_code -- and every other G-phase engine module (taught_problems,
posed_problem, g5_readout_cells, growth_loop). Consequences:

- Entries 1, 3, 4, 5 land atlas-green with their natural holders.
- Entries 2 and 6 have natural source holders (grown_feed, grown_code) the atlas does not
  know: as naturally declared they would RED region_check ("the manifest cannot invent
  anatomy the atlas does not hold"). Substituting an atlas-known holder that does not hold
  the mechanism is REFUSED (it is the invented anatomy region_check exists to prevent), and
  so is `region=None` (it passes only because None == None -- a defeat of the check, not a
  use of it).

Phase-2 dispositions, in order of preference:

1. **A region annex for the grown-neuron modules** -- the same shape as LEGACY_TRAIN_TIER,
   which was itself added to region_of's iteration when a new tier needed labels
   (2026-08-11). Scoped to exactly the modules the two blocked entries need (grown_feed,
   grown_code), proposed as its own reviewed change with its own red (a port whose declaring
   module the atlas does not know MUST fire region_check -- the constructed red already
   exists in manifest_gate.self_check). A "growth" label does not exist in the LEGACY tier,
   so the annex names one; whether region_charge_gate/p6 need the label registered is an
   open question for REPORT-E5.
2. **The G7/G4 re-target** the atlas docstring itself anticipates ("re-targeting the region
   rules to grown-neuron labels is later G7/G4 work") -- if the orchestrator prefers to wait
   for it, entries 2 and 6 stay documented debt and the red test stays red on exactly those
   two, which is the honest state, stated.

The test (tests/test_fcc_e5_engine_ports.py) pins the six EDGES and their endpoint ports --
NOT declaring_module/region -- so the atlas ruling stays free for phase 2.

## 7. What this design does NOT show

- No CHARGE claim anywhere. Declared anatomy is the necessary condition for "wired and
  charged"; the measured attribution is port_charge_probe's, after landing (P3).
- Shapes are the BIRTH anatomy: the pool is n=256 at birth and grows prefix-stable
  (recurrent_pool.py:141-145); a grown pool's feed/activity edges carry more than the
  declared (256,) and the manifest has no growth parameterization. That is a manifest-model
  limit, disclosed rather than smoothed.
- The readout edge reuses da_out; the live reward is the RPE MODULATED through
  competence_executive.DopamineModulator (g5_readout_cells.py:601-637). The edge names source
  and sink faculties; the modulator hop is not a manifest hop and is not hidden.
- The return's dense (9,) surface does not carry the afferent/eligibility payload.
- The posed-problem port declares the id slot (i8 EVENT); the live id is a string key.
- Nothing here has been RUN: no test, no gate, no probe. The orchestrator runs everything
  between rounds.

## Appendix A -- the six connections, verbatim (engine-structure-2026-09-25.md section 1)

1. Brain -> New neuron(s) (posed problem)
2. New neuron(s) -> Liquid Reservoir "Neurons is fed into the Reservoir" (feed)
3. Brain -> Liquid Reservoir "WEIGHTS TRANSPORTED BY THE BRAIN" (transport)
4. Liquid Reservoir -> Readout neurons (reservoir)
5. Brain -> Readout neurons "THE BRAIN TUNES NEURONS VIA A LEARNING RULE (e.g.: STDP,
   Topographical Clustering, Predictive coding)" (readout)
6. Readout neurons -> Brain return path "THE NEURONS GAIN RELATIONAL PROPERTIES AND
   INFORMATION TO CONNECT TO THE BRAIN" (return)
