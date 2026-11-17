# LANE E5 -- phase 1 report (the six owner-drawn engine connections as manifest entries)

Base: origin/main f93f94f9, worktree D:\AI-project\lanes\fcc-e5-1116. PHASE 1 ONLY: no file
under src/ or tools/ was touched, and the five protected brainstem files are untouched. Three
files were written for this lane: DESIGN-E5.md, tests/test_fcc_e5_engine_ports.py, and this
REPORT.md. Nothing has been executed by me; the orchestrator runs every test between rounds.

NOTE ON THIS FILE: the worktree's REPORT.md as found contained a DIFFERENT lane's report
("Phase 1a report: collapse the full-lake scans in Python", lane rust-p1a 2026-10-17, worktree
rust-p1a-1017, base 06744945 -- not this lane, not this base, not this worktree). It is
preserved UNCHANGED below the ARCHIVED marker; its authoritative copy lives on that lane's
branch (its own section 9 records it was committed there as claude/rust-p1a-1017's REPORT).

## 1. What changed, file by file

- **DESIGN-E5.md** (new, worktree root) -- the phase-1 design: how the manifest declares a
  connection and which checker reads it (wiring_manifest.py declare_port/declare_edge, the
  five checks, manifest_gate REGISTRANTS + the divergence red); the file:line map of where
  each of the six owner-drawn connections actually happens in code today; the six manifest
  entries to add (one edge per connection, each with real source and sink symbols and
  per-entry disclosures); which existing checker verifies them (manifest_gate --assert, then
  p6_gate T023 and region_charge_gate T022 over the same manifest); the posed-problem-path
  finding stated plainly; and the frozen-atlas blocker with its two dispositions.
- **tests/test_fcc_e5_engine_ports.py** (new) -- the RED/CONTROL pair. The RED asserts the six
  connections exist in the committed wiring-manifest artifact (endpoint ports with OUT/IN
  kinds and their required delivery/join policies, plus the edges); the CONTROL asserts
  growth_stop's existing T047 subscription is found by the SAME lookup. The test only loads
  the committed artifact, exactly as gates/manifest_gate.run loads it (strict=False).
- **REPORT.md** (this file) -- written as this lane's deliverable per the brief.

## 2. Exact pytest command

```
PYTHONUTF8=1 PYTHONPATH=src python -m pytest tests/test_fcc_e5_engine_ports.py -v
```

The package refuses import under a GIL-enabled interpreter (src/snn_data_lake/__init__.py
`require_free_threaded`; NORD_ALLOW_GIL=1 downgrades that to a warning but is not a supported
test mode), so the run needs the free-threaded CPython build like every other test in this
tree. h5py is required to load the artifact, as it already is for tests/test_manifest_gate.py.

## 3. What each test proves

- **test_red_six_engine_connections_are_manifest_entries** (expected RED on the base): none
  of the six owner-drawn engine connections -- posed problem, feed, transport, reservoir,
  readout, return (specs/022-unified-brain-arc/evidence/engine-structure-2026-09-25.md
  section 1) -- is declared in the committed wiring manifest, so "wired and charged"
  (docs/POLICIES.md P4d) is not checkable for any of them. WHY IT FAILS ON THE BASE FOR THE
  RIGHT REASON: it fails only on the named absences (missing port, wrong kind, missing
  policy, missing edge -- each named per connection in the assertion message), and the
  CONTROL proves the same lookup finds an entry that IS committed, so the failure is the
  entries' absence, not a broken lookup, an unloadable artifact, or an import fault. A lookup
  that finds nothing cannot pass.
- **test_control_growth_stop_entry_found_by_the_same_lookup** (expected GREEN on the base):
  the growth_stop entry the lane brief named as the control -- the lp_in subscription
  (learning_progress.lp_out -> growth_stop.lp_in, T047, declared in growth_stop.declare_ports
  and committed in tools/wiring_manifest.nir) -- is found by the identical lookup: both
  endpoint ports exist with kinds OUT/IN, the OUT port carries a delivery_policy, the IN port
  carries a join_policy, and the edge is present. That is the reachable-input proof for the
  lookup itself; the control is not the method.
- **What NEITHER test proves** (the honest statement every mechanism owes): charge. A declared
  port is anatomy, not liveness -- P3's "registration alone never greens a region" -- and the
  measured charge attribution is instruments/port_charge_probe's to make (T022) after the
  entries land. The tests also do not prove the six connections run on the default tick (they
  do not; DESIGN-E5.md section 5 -- a finding, not a failure), and they do not prove the
  phase-2 entries will type-check (dtype/unit choices are design guidance; the gate's five
  checks enforce them at landing). No claim is made that any test passes: I cannot run them.

## 4. Open questions

1. **The atlas ruling (the one blocker).** region_check requires region_of(declaring_module)
   to resolve, and region_of reads the frozen pre-G8 LEGACY tables only
   (brain_atlas.py:37-45). Four entries (posed problem, transport, reservoir, readout) land
   atlas-green with their natural holders (brain, growth_stop, recurrent_pool,
   interaction_learning, dopamine_nuclei); the feed and return entries' natural SOURCE
   holders (grown_feed, grown_code) are unknown to the atlas (region_of -> None), so as
   naturally declared they would red region_check. DESIGN-E5.md section 6 recommends a region
   annex (the LEGACY_TRAIN_TIER precedent) scoped to exactly grown_feed + grown_code, or
   waiting for the G7/G4 re-target the atlas docstring itself anticipates. The test pins only
   the edges and endpoint port names, so the ruling stays free. REFUSED as dishonest:
   declaring the ports on an atlas-known module that does not hold the mechanism, or
   region=None (which passes only because None == None).
2. **The orchestrator's gap-analysis document** (the lane brief cites "gap-analysis 2.3 item
   5") was not found in the repo at the paths I could guess
   (specs/022-unified-brain-arc/evidence/gap-analysis.md, PLAN-FINAL*.md, a root
   GAP-ANALYSIS.md). The six connections were taken from the owner-drawn drawing itself
   (engine-structure-2026-09-25.md section 1), which the brief identifies as their source; if
   the gap-analysis text adds requirements beyond those six, phase 2 should see them.
3. **The PosedActor "owner" is now identified**: engine/brain.py. The Brain class holds
   _g9_actors/_g9_apply_receipt (brain.py:5764-5765, in _r2_boot), wires the chat learner's
   teach_sink/event_sink (5766-5767), and poses the problems (bind/learn/read_part_d_episode,
   5716-5750); PosedActor.apply's owner contract is posed_problem.py:575-590. This resolves
   the open question from the evidence round and is what makes the brain.problem_out source
   port honest rather than invented.
4. **Region labels and the charge gates**: a "growth" label does not exist in the LEGACY
   tier, so the annex names one; whether region_charge_gate (T022) and p6_gate (T023) need
   the new label registered anywhere is phase-2 homework.
5. **Small design judgments flagged for phase-2 review**: the posed-problem port's dtype
   (i8 EVENT id slot vs the live string problem key); reusing the existing
   dopamine_nuclei.da_out for the readout edge (one broadcast, two consumers: r_stdp's
   eligibility gate and the readout learner's reward) versus a second, modulated port naming
   the competence_executive.DopamineModulator hop; the return port's dense (9,) consumer
   surface versus its EVENT-grade afferent payload.

## 5. Anything not done

- No edits under src/ or tools/ (the phase-1 constraint): no declare_ports written, no
  REGISTRANTS row added, the artifact NOT regenerated. All landing work is phase 2.
- No charge measurement (port_charge_probe not run; P3 forbids treating registration as
  charge), no gate run, no test run -- nothing in this tree has been executed by me; the
  orchestrator runs every test between rounds.
- The transport connection's live exercise remains the G1(c) campaign only; wiring it into
  the default tick is engine work outside this lane's phase 1.
- Shapes in the design are the birth anatomy (pool n=256 at birth, prefix-stable growth,
  recurrent_pool.py:141-145); the manifest has no growth parameterization, which is a
  disclosed model limit, not something this phase fixed.

---

# PHASE 2 (build): the four atlas-green entries land

Appended to the phase-1 report above. Same base (origin/main f93f94f9), same worktree
(D:\AI-project\lanes\fcc-e5-1116). The five protected brainstem files are untouched; the
atlas (brain_atlas.py, REGIONS/LEGACY tables in __init__.py) is untouched; the tracked
REPORT.md is untouched (this lane's report file is LANE-REPORT-E5.md; the ARCHIVED content
below stays as found). Nothing has been executed by me; the orchestrator runs every test
between rounds.

## Phase 2.1 -- What changed, file by file

- **src/snn_data_lake/engine/brain.py** (declare_ports, appended after the audition_in edge,
  now ~:7084-7124): two NEW OUT ports, both edge-declared by their consumers (the registrant
  convention). `problem_out` -- (1,), i8, "problem_id", EVENT, cortex, all-or-none: the G9
  apply source's posed-problem id slot (bind/learn/read_part_d_episode, all keyed by
  problem_id); the live id is a string key, the port declares the SLOT (DESIGN-E5.md 3.1's
  disclosure, repeated in the comment). `carried_encoder_out` -- (N, N_IN) = (256, 64)
  DERIVED by importing recurrent_pool's pinned birth constants (the vision/audition
  never-retype precedent), f4, "weight", VEC_DENSE, cortex, all-or-none.
- **src/snn_data_lake/growth/growth_stop.py** (declare_ports, appended after the lp edge,
  now ~:452-470): NEW IN port `problem_in` -- (1,), i8, "problem_id", EVENT, cortex,
  join_policy="arbitrate" (one posed problem at a time; the gate's verdict is problem-keyed,
  observe_problem/should_grow_problem) -- plus THE edge
  brain.problem_out -> growth_stop.problem_in. The existing lp_in port/edge are untouched.
- **src/snn_data_lake/reservoir/recurrent_pool.py** (NEW `declare_ports`, ~:1750-1792, in a
  new manifest section before the self-check): IN port `encoder_in` -- (N, N_IN), f4,
  "weight", VEC_DENSE, cortex, join_policy="arbitrate" (replace_encoder swaps W_in
  wholesale; two encoders cannot sum) -- plus THE edge
  brain.carried_encoder_out -> recurrent_pool.encoder_in; and OUT port `activity_out` --
  (N,), f4, "activity", VEC_DENSE, cortex, all-or-none (percept_drive's mean per-unit
  activity; its consumer declares that edge). Shapes derive from THIS module's N/N_IN.
- **src/snn_data_lake/readout/interaction_learning.py** (NEW `declare_ports`, ~:2753-2800,
  in a new manifest section before main()): IN port `features_in` -- (N,) derived from
  recurrent_pool.N, f4, "activity", VEC_DENSE, cortex, join_policy="sum" -- plus THE edge
  recurrent_pool.activity_out -> interaction_learning.features_in; and IN port `reward_in`
  -- (1,), f4, "level01", SCALAR_DENSE, cortex, join_policy="sum" -- plus THE edge
  dopamine_nuclei.da_out -> interaction_learning.reward_in (da_out is ALREADY declared,
  T029; only the sink and edge land, exactly as DESIGN-E5.md 3.5 says). No existing
  function touched.
- **src/snn_data_lake/gates/manifest_gate.py** (REGISTRANTS, two new rows at the end,
  ~:106-116): `snn_data_lake.reservoir.recurrent_pool` then
  `snn_data_lake.readout.interaction_learning` (producer before consumer for READING order;
  both sit after every row whose ports their edges need). Feed and return are DELIBERATELY
  NOT registered -- the comment in the tuple says why.
- **tests/test_fcc_e5_engine_ports.py**: the phase-1 single red test SPLIT into one
  parametrized test per connection (six tests); feed and return carry
  `pytest.mark.xfail(strict=True, reason="atlas annex pending: grown_feed/grown_code
  unknown to the frozen pre-G8 atlas")`; the growth_stop CONTROL is UNCHANGED (still reads
  the committed artifact); ONE added test, `test_rebuilt_manifest_is_check_clean_with_the_
  four_entries`. The per-connection tests read the REGISTRANT REBUILD, not the artifact --
  the reason is in Phase 2.3 and the artifact consequence in Phase 2.5.
- **NOT touched**: brain_atlas.py; src/snn_data_lake/__init__.py (REGIONS and the frozen
  LEGACY tables); dopamine_nuclei.py (da_out reused as declared); grown_feed.py /
  grown_code.py (the blocked entries' holders -- not declared, per the brief);
  tools/wiring_manifest.nir (cannot be regenerated without execution -- Phase 2.5).

## Phase 2.2 -- Exact commands for the orchestrator

The lane's test:

```
PYTHONUTF8=1 PYTHONPATH=src python -m pytest tests/test_fcc_e5_engine_ports.py -v
```

REQUIRED for the artifact-side gates to go green -- regenerate the committed artifact (the
repo's same-commit rule, "any landing edits a declare_ports, adds the REGISTRANTS row, and
regenerates the artifact in the same commit"):

```
PYTHONUTF8=1 PYTHONPATH=src python -c "from snn_data_lake.gates.manifest_gate import rebuild_from_registrants; rebuild_from_registrants().commit_artifact()"
```

Every existing manifest gate and self-check that consumes the manifest (each must pass once
the artifact is regenerated; all are in run_selfchecks.py's CORE/TOOLS_GATES lists):

```
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.manifest_gate --assert
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.manifest_gate --self-check
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.engine.wiring_manifest
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.region_charge_gate --assert
PYTHONUTF8=1 PYTHONPATH=src python tools/p6_gate.py --assert
PYTHONUTF8=1 PYTHONPATH=src python run_selfchecks.py
```

Notes, so the runs are read correctly:

- manifest_gate bare mode (what run_selfchecks CORE runs) = --assert + --self-check together.
- region_charge_gate: the four new edges have NO MEASURED evidence records in
  tools/region_charge_evidence.json, so the charged census is UNCHANGED by this lane
  ("registration alone never greens", P3) and the gate must read exactly as on the base.
- p6_gate is a static workspace write:read + connectome-diff walk; it does NOT read the
  wiring-manifest artifact, so these entries cannot move it either way.
- The interpreter must be the free-threaded build (cp314t), as for every test in this tree.

## Phase 2.3 -- What each test proves

- **test_engine_connection_is_a_manifest_entry[posed problem] / [transport] / [reservoir] /
  [readout]**: each landed connection exists in the manifest the tree WOULD produce -- both
  endpoint ports (OUT with a delivery_policy, IN with a join_policy) AND the edge. Reading
  the REBUILD (manifest_gate.rebuild_from_registrants()), not the artifact, is deliberate
  and is the STRONGER lookup for this change: the rebuild imports exactly the REGISTRANTS
  modules, so the test reds if a declare_ports function is wrong OR if its REGISTRANTS row
  was forgotten (the exact failure the forbidden import-scan would hide, T016). It also
  means the four pass as soon as the CODE lands, independent of the binary artifact this
  lane cannot regenerate; the artifact side is separately enforced by manifest_gate's
  DIVERGENCE red.
- **test_engine_connection_is_a_manifest_entry[feed] and [return]**: xfail(strict=True) --
  each FAILS today because its entry is honestly absent (the natural holders grown_feed /
  grown_code are unknown to the frozen pre-G8 atlas; declaring them would RED region_check,
  "the manifest cannot invent anatomy the atlas does not hold"), and FAILS LOUDLY (XPASS is
  an error under strict) the day anyone lands either entry without the atlas ruling that
  lets region_check pass. The tests still run and still assert the full entry -- the honest
  state made mechanical, not a skip.
- **test_rebuilt_manifest_is_check_clean_with_the_four_entries** (ADDED, beyond the brief's
  split): the rebuild WITH the four entries passes ALL FIVE checks through the gate's own
  verdict path (all_findings() == []). This is the atlas-green claim made mechanical --
  every new port's region equals brain_atlas.region_of(declaring_module) -- plus
  dtype/unit/shape agreement across each new edge under its declared join, and
  endpoint/direction sanity for every new edge.
- **test_control_growth_stop_entry_found_by_the_same_lookup** (UNCHANGED from phase 1, still
  reads the COMMITTED artifact): the same lookup finds growth_stop's committed T047
  subscription, so the lookup itself is proven on an entry that IS committed; the control
  is not the method.
- **What NONE of this shows**: charge (the measured attribution is port_charge_probe's,
  T022; P3 forbids treating registration as charge); that the four connections run on the
  default tick (they do not -- DESIGN-E5.md section 5, unchanged); or that the committed
  artifact is in sync (that is manifest_gate's DIVERGENCE red, Phase 2.5). No claim is made
  that any test passes: I cannot run anything.

## Phase 2.4 -- Open questions

1. The atlas ruling for feed and return (DESIGN-E5.md section 6) is unchanged and remains the
   owner's: a region annex scoped to exactly grown_feed + grown_code (the LEGACY_TRAIN_TIER
   precedent), or waiting for the G7/G4 re-target. The strict xfails are what make waiting
   loud instead of silent; whoever lands the annex must also remove the xfail marks, and the
   strict mode forces exactly that confrontation.
2. Whether region_charge_gate (T022) or p6 (T023) need a "growth" region label registered
   anywhere once the annex lands (phase-1 question 4, still open).
3. The phase-1 design judgments landed as designed and should be re-reviewed at promotion:
   problem_id declared as an i8 EVENT slot while the live id is a string key; da_out REUSED
   for the readout edge (one broadcast, two consumers: r_stdp's eligibility gate and the
   readout learner's reward) rather than a second, modulated port naming the
   competence_executive.DopamineModulator hop.

## Phase 2.5 -- Anything not done

- **tools/wiring_manifest.nir was NOT regenerated -- it cannot be, in this lane.** The
  artifact is a ~320KB binary NIR-HDF5 file; regenerating it requires EXECUTING
  `rebuild_from_registrants().commit_artifact()`, and this lane has no shell (the
  orchestrator runs everything between rounds). Until the Phase 2.2 regeneration command
  runs, `manifest_gate --assert` reports DIVERGENCE (committed artifact != registrant
  rebuild) -- the repo's own same-commit rule holding the gap visible; that is the gate's
  designed behavior, not a silent failure, and it is the ONE named gate that cannot pass at
  handoff. Everything else in Phase 2.2 is unaffected by the artifact's state.
- **The 800-line rule conflict, disclosed rather than smoothed**: the registrant convention
  requires declare_ports to live in the mechanism-holding module, and four of the five
  touched src/ files already exceed 800 lines on the base (brain.py ~7093,
  interaction_learning.py ~2826, recurrent_pool.py ~1829, growth_stop.py ~813). The
  additions are the minimal in-place declarations (~40 lines each); no new module was
  created, because a declare_ports anywhere else would be the substitute-holder anatomy the
  brief forbids.
- No charge measurement (port_charge_probe not run), no live-wiring work: transport's live
  exercise remains the G1(c) campaign only, and the default tick still reaches none of the
  six connections (DESIGN-E5.md section 5). Wiring the default tick is engine work outside
  this lane.
- Shapes remain the birth anatomy (pool n=256, prefix-stable growth); the manifest has no
  growth parameterization -- the disclosed model limit, unchanged by this phase.

# PHASE 3 (build): the atlas annex lands, and with it the feed and return entries

Appended to the phases above. Same base (origin/main f93f94f9), same worktree
(D:\AI-project\lanes\fcc-e5-1116). Owner ruling D-543, verbatim "Yes, annex them". The five
protected brainstem files are untouched; the tracked REPORT.md is untouched; the FROZEN LEGACY_*
tables (region_of's first three tiers) are byte-identical to the phase-2 state. Nothing has been
executed by me; the orchestrator runs every test between rounds.

## Phase 3.1 -- The region label ruling, stated plainly

The annex names NO new region. The frozen pre-G8 vocabulary has no "growth" label; the live
"growth" region holds grown_code and grown_feed but is a package of the LIVE layout, which
region_of never reads. So the annex maps exactly those two modules onto the EXISTING "cortex"
label -- the region that holds the grown units. File:line evidence:

- src/snn_data_lake/__init__.py:782-809: LEGACY_REGIONS is FROZEN ("NEVER edited after S1a",
  :785), its keys run cortex ... substrate with no "growth" label anywhere in the table
  (:787-980). The live map instead holds grown_code at :499 (comment :498) and grown_feed at
  :501 ("the grown units' projection into the G1 reservoir (connection 2)", :500) under the LIVE
  region "growth" (:466).
- growth/placement.py:2 -- "every grown neuron gets a PLACE, a LAYER and an immutable SIGN, from
  the H01 human prior"; :6-7 -- "This gives each one a coordinate in the H01 cortical geometry,
  the layer that coordinate falls in, and a Dale sign drawn from that layer's measured
  excitatory fraction." The grown units are cortical units by the atlas's own placement
  machinery.
- The frozen atlas holds that machinery under "cortex" itself: cortical_prior (:803),
  h01_ingest (:804), arealization (:805), growth_program (:806), placement (:808) and
  growth_stop (:809) are all LEGACY cortex members.

The annex is therefore {"cortex": ["grown_code", "grown_feed"]} -- the one label the atlas can
justify, attached to exactly the two modules the ruling unblocks. It is published as its own
reviewed table in src/snn_data_lake/brain_atlas.py (GROWN_NEURON_ANNEX), a SEPARATE table that
region_of reads in the same shape as LEGACY_TRAIN_TIER (the tier added to region_of's iteration
on 2026-08-11), read AFTER the frozen tiers so a frozen answer always wins.

## Phase 3.2 -- What changed, file by file

- **src/snn_data_lake/brain_atlas.py** (202 lines, under the 800 limit): NEW module-level
  constant `GROWN_NEURON_ANNEX` (with the ruling, the freeze respect, the non-invention, and the
  placement evidence in its comment) and `region_of` gains the annex as a fourth tier in its
  iteration, docstring updated. Placement decision, disclosed: the annex lives HERE and not
  beside the LEGACY tables in `__init__.py`, because (a) the G8 freeze makes `__init__.py`'s
  label tables literally the wrong place for a post-freeze tier -- it must stay visibly outside
  them; (b) region_of is the annex's one reader by design; (c) `__init__.py` is 1271 lines and
  the lane's 800-line rule pushes the only new table into the file that reads it.
- **src/snn_data_lake/growth/grown_feed.py** (165 lines): NEW `declare_ports` before main() --
  OUT `feed_drive_out`, shape (recurrent_pool.N,) = (256,) DERIVED lazily (the
  never-retype precedent), f4, "drive", VEC_DENSE, region "cortex" (the annex's label),
  declaring_module "grown_feed", all-or-none. This is entry 2's natural source holder.
- **src/snn_data_lake/growth/grown_code.py** (648 lines): NEW `declare_ports` before main() --
  OUT `return_out`, shape (len(_IXN_INTENTS),) = (9,) DERIVED lazily from the chat-intent table
  (readout/__init__.py:4-14), f4, "drive", VEC_DENSE, "cortex", declaring "grown_code",
  all-or-none. Entry 6's natural source holder. The (9,)-dense disclosure is carried in the
  comment (the per-unit afferent payload is EVENT-grade detail the shape does not carry).
- **src/snn_data_lake/reservoir/recurrent_pool.py**: `declare_ports` gains IN `feed_in` --
  (N,), f4, "drive", VEC_DENSE, cortex, join_policy "sum" (percept_fed literally ADDS the feed
  to `W_in @ x`; sum is the mechanism, not a choice) -- plus THE edge
  grown_feed.feed_drive_out -> recurrent_pool.feed_in (the consumer-declares-edge convention).
  The transport and reservoir halves are untouched.
- **src/snn_data_lake/readout/interaction_learning.py**: `declare_ports` gains IN
  `grown_drive_in` -- (len(_IXN_INTENTS),), f4, "drive", VEC_DENSE, cortex, join "sum" -- plus
  THE edge grown_code.return_out -> interaction_learning.grown_drive_in, plus the lazy
  _IXN_INTENTS import. features_in / reward_in untouched.
- **src/snn_data_lake/gates/manifest_gate.py** (285 lines): two new REGISTRANTS rows --
  `snn_data_lake.growth.grown_feed`, then `snn_data_lake.growth.grown_code` -- appended after
  the phase-2 rows (declaration order is mechanically irrelevant: declare_edge appends and
  validate_structure checks order-independently); the phase-2 "deliberately not here" comment
  is replaced by the D-543 landing note.
- **tests/test_fcc_e5_engine_ports.py** (rewritten, 165 lines): the strict xfails and their
  ATLAS_BLOCKED machinery are GONE (all six connection tests must now pass; a would-be
  regression must RED, not xfail); `test_rebuilt_manifest_is_check_clean_with_the_four_entries`
  renamed to `..._with_the_six_entries`; NEW
  `test_an_unannexed_module_still_fires_region_check` (the annex-scope red + control, Phase
  3.4). The six endpoints and the growth_stop control are unchanged.
- **tools/wiring_manifest.nir**: NOT regenerated -- it cannot be, in this lane (Phase 3.5).
- **NOT touched**: all five brainstem files; REPORT.md; the LEGACY_* tables and the live
  REGIONS/TORCH_TIER/TRAIN_TIER tables in __init__.py; dopamine_nuclei.py (da_out was already
  declared, T029); DESIGN-E5.md (see the disclosure below); brain_geometry.py, p6_gate.py,
  region_charge_gate.py -- none of which read brain_atlas.region_of, verified by direct read:
  brain_geometry self-derives from the LEGACY tables, p6_gate carries its own frozen-label copy
  ("the gate's own copy of the rule", tools/p6_gate.py:1331-1333), region_charge_gate reads
  LEGACY_REGIONS and port.region off the committed artifact, and region_wiring's region_of is
  its own connectome-node rule with coverage() keyed off LEGACY_REGIONS.

**DESIGN divergence, stated:** DESIGN-E5.md sections 3.2/3.6 wrote the two blocked ports'
region as "growth" PENDING the atlas ruling. The landed ports declare "cortex": the task's
no-invention rule wins over the design's tentative "the annex names one" wording, exactly as
phase 1 anticipated ("a region label does not exist in the LEGACY tier, so the annex names
one" was a suggestion, and the task's ruling is that naming an invented label is refused). The
design file is left unchanged as the phase-1 record; THIS section is the disposition that
resolves its "pending".

## Phase 3.3 -- Exact commands for the orchestrator

The lane's test:

```
PYTHONUTF8=1 PYTHONPATH=src python -m pytest tests/test_fcc_e5_engine_ports.py -v
```

The neighboring pytest surfaces this lane touches or relies on:

```
PYTHONUTF8=1 PYTHONPATH=src python -m pytest tests/test_wiring_manifest.py tests/test_grown_feed.py tests/test_grown_code.py tests/test_p6_g8_legacy_labels.py -v
```

REQUIRED once, at integration, for the artifact-side gates to go green -- regenerate the
committed artifact (the repo's same-commit rule; until it runs, manifest_gate --assert holds
the DIVERGENCE red, as in phase 2):

```
PYTHONUTF8=1 PYTHONPATH=src python -c "from snn_data_lake.gates.manifest_gate import rebuild_from_registrants; rebuild_from_registrants().commit_artifact()"
```

Every manifest gate, self-check and atlas test that must still pass:

```
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.manifest_gate --assert
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.manifest_gate --self-check
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.engine.wiring_manifest
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.brain_atlas
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.region_charge_gate --assert
PYTHONUTF8=1 PYTHONPATH=src python tools/p6_gate.py --assert
PYTHONUTF8=1 PYTHONPATH=src python run_selfchecks.py
python -m ruff check .
python -m ruff format --check src tests tools
```

`run_selfchecks.py` covers every registered module's self-check (grown_feed and grown_code have
main() self-checks that run there) plus the seven tools gates; the lint-job gates
(p4c_ratchet, dependency_ledger, citation_guard, doc_command_guard, native_ratchet,
growth_coverage_gate, gradient_claim_gate, policy_manifest, null_scale_gate, sample_size_gate,
p5b_gate -- each --assert plus --self-check per AGENTS.md) are part of the operator's full
battery. The interpreter must be the free-threaded build (cp314t), as for every run here.

## Phase 3.4 -- What each test proves

- **test_engine_connection_is_a_manifest_entry[feed] and [return]**: the two previously-xfail'd
  entries exist in the registrant rebuild with their NATURAL holders -- both endpoint ports
  (OUT with a delivery_policy, IN with a join_policy) AND the edges. With the xfails REMOVED the
  tests must PASS; deleting or breaking the annex, the declare_ports functions, or either
  REGISTRANTS row turns them RED on named absences (the same `_absent` itemization phase 1
  used). WHY THESE WERE RED ON THE BASE FOR THE RIGHT REASON: on the base they failed only on
  the named absences (missing ports, missing policies, missing edges), with the growth_stop
  CONTROL proving the identical lookup alive -- the absences were honest, held visible by
  xfail(strict), and landed only with the annex that ends the atlas blocker.
- **test_engine_connection_is_a_manifest_entry[posed problem]/[transport]/[reservoir]/
  [readout]** and **test_rebuilt_manifest_is_check_clean_with_the_six_entries** (renamed):
  unchanged in method, now covering six entries. The check-clean test is the atlas-green claim
  through the gate's own verdict path: all_findings() == [] means region_check resolved
  region_of("grown_feed") and region_of("grown_code") through the annex exactly as it resolves
  brain, growth_stop, recurrent_pool, interaction_learning and dopamine_nuclei through the
  frozen tables, plus dtype/unit/shape agreement under each declared join and endpoint sanity
  for every edge.
- **test_an_unannexed_module_still_fires_region_check** (NEW red + control): the annex is
  SCOPED, not an open door. A port declared on readout's posed_problem -- a REAL module of this
  tree (the actor the posed path executes; the engine drawing's connection 1 is POSED through
  it), in NEITHER the frozen tables NOR the annex -- must still fire region_check, and
  region_of("posed_problem") must answer None. The CONTROL arm is not the method: the SAME
  constructed declaration on the annexed grown_feed must produce NO finding, so the red is
  attributed to the annex's scope, not to a broken check or a refusing constructor; and the
  construction reuses the manifest's own Port/region_check, not a reimplementation. ON THE BASE
  this test's red arm fires but its CONTROL arm reds honestly (region_of("grown_feed") was None)
  -- the annex is precisely what makes the control green while the red arm keeps firing.
- **What NONE of this shows**: charge (the measured attribution is port_charge_probe's, T022;
  P3's "registration alone never greens a region" is untouched -- the two new edges have NO
  evidence records, so region_charge_gate's charged census does not move); that any of the six
  connections runs on the default tick (it does not; DESIGN-E5.md section 5, unchanged); or
  that the committed artifact is in sync (that is manifest_gate's DIVERGENCE red until the
  Phase 3.3 regeneration runs). No claim is made that any test passes: I cannot run anything.

## Phase 3.5 -- Anything not done

- **tools/wiring_manifest.nir was NOT regenerated** -- same blocker as phase 2.5: it is a
  ~330KB binary NIR-HDF5 file and regeneration requires execution. Until the Phase 3.3 command
  runs, `manifest_gate --assert` reports DIVERGENCE -- the ONE named gate that cannot pass at
  handoff, by design.
- **The census pin in tests/test_wiring_manifest.py::test_artifact_is_tracked_and_loadable was
  left untouched, and that must be read together with the regeneration.** The pin asserts the
  COMMITTED artifact is (38 ports, 20 edges) with an exact 20-edge set -- truthful today,
  because the committed artifact lags the registrant truth (phase 2's +7/+4 and phase 3's
  +4/+2 are in the REBUILD, not the binary). The moment the orchestrator regenerates, the
  census becomes (49, 26) and that premise must be updated IN THE SAME ACT -- its own rule
  ("a count above the pin means a registrant landed without updating this premise"; the T082
  precedent recorded in that test) -- adding the six new edges to the pinned set. Updating it
  now, to a number only the regeneration can produce, would make the test RED against the
  artifact this tree actually carries; that is why it is disclosed here instead. The
  no-dangling-port pin over the artifact stays green under regeneration as well (every new OUT
  port sources an edge).
- **The 800-line rule**: brain_atlas.py (202), grown_feed.py (165), grown_code.py (648),
  manifest_gate.py (285) and the test file (165) are all under. recurrent_pool.py (1894) and
  interaction_learning.py (2895) already exceeded the limit on the base; the additions are
  the minimal in-place declarations (~35 and ~26 lines) in the registrant convention's forced
  location -- the same disclosed conflict as phase 2.5, nothing new added to it.
- **No execution at all**: no test, gate, probe or formatter run (no shell in this lane); all
  commands in Phase 3.3 are for the orchestrator. Ruff conformance (double quotes, <=100 cols,
  one-line docstrings, import order) is argued from direct reads, not measured.
- Shapes remain the birth anatomy ((256,) pool, (9,) intent surface); the manifest has no
  growth parameterization -- unchanged, disclosed in the design.

## Phase 3.6 -- Open questions

1. **Scope creep watch, now mechanical**: the annex holds exactly grown_feed and grown_code.
   Every other post-freeze engine module (posed_problem, taught_problems, g5_readout_cells,
   growth_loop -- DESIGN-E5.md section 6) remains atlas-unknown, and the new red test pins one
   of them by name. A future manifest entry naming any of them owes its own owner-scoped annex
   row -- pinned behaviorally, not promised.
2. **The G7/G4 re-target is still the real vocabulary work.** If it ever introduces a genuine
   grown-neuron label, the two entries' port regions and the annex row must move together;
   region_check holds that mechanically (each port's region must equal region_of of its
   declaring module under the then-current tables).
3. Phase-2 open questions 1 and 4 are RESOLVED by this phase and closed; 3 stays open as
   recorded. (1) the atlas ruling is the owner's D-543 "Yes, annex them", carried out exactly as
   DESIGN-E5.md section 6 disposition 1 proposed, disclosed in Phase 3.1 above; (4)
   region_charge_gate and p6 need NO new label registration, because the annex names the
   EXISTING "cortex" -- already in region_charge_gate's LEGACY_REGIONS denominator and p6's own
   frozen vocabulary; the charged census reads port.region off the committed artifact and no new
   evidence records exist, so "registration alone never greens" still holds verbatim.
   Q3's design judgments (the i8 problem-id slot, da_out reuse) are committed anatomy since
   phase 2 and should be re-reviewed at promotion as recorded there; Q2 (the gap-analysis
   document) is untouched by this phase. PHASE 4 AMENDMENT: Q3's first named judgment -- the
   i8 problem-id slot -- is exactly reviewer condition 1, now fixed (Phase 4.1); the da_out
   reuse judgment is reviewer condition 2, now disclosed (Phase 4.0, fix 2).

---

# PHASE 4 (review fixes): the posed-problem dtype and the reward_in unit

Appended to the phases above. Same worktree (D:\AI-project\lanes\fcc-e5-1116), branch
claude/fcc-e5-1116, head ede39e4f (phases 1-3 built). The two reviewers agreed with
conditions (**boards #13015 reviewer-b / #13019 reviewer**); EXACTLY those two were fixed and
nothing else: the atlas and GROWN_NEURON_ANNEX are untouched, carried_encoder_out stays the
visible P3 debt it was, the five brainstem files are untouched, and tools/wiring_manifest.nir
is NOT regenerated (the orchestrator owns that act). Nothing has been executed by me; the
orchestrator runs every test between rounds.

## Phase 4.0 What the reviews asked, and what was measured before editing

**Fix 1 -- problem_out / problem_in dtype ("i8", EVENT).** The live problem id is a STRING
key into instruments/taught_problems.py `PROBLEMS` (:163-172 -- "i.S0C1".. "ii.twin", "c1d",
"ac1d", "U", "U_S"), consumed problem-keyed by growth_stop (observe_problem /
should_grow_problem) and posed string-keyed by the brain's G9 apply source (bind/learn/
read_part_d_episode, engine/brain.py, all keyed by `problem_id`). What the manifest actually
constrains, read from engine/wiring_manifest.py: `ENCODINGS` is the only closed vocabulary
(:60); `Port.__post_init__` (:83-113) validates encoding, kind and the join/delivery
policies and NEVER dtype or unit -- the dtype field (:74) is an unvalidated free string.
There is no "allowed dtypes" list in the model at all. THE CENSUS, closed by direct read plus
the check's own transitivity: every registrant's declare_ports was read directly this round
(raphe_serotonin, evidence_accumulation, interoceptive_arousal, homeostatic_drives,
interoceptive_relay, interoceptive_integration, astrocyte_modulation, percept_surprise,
task_set, region_coherence, global_workspace, report_channel,
brain, dopamine_nuclei, r_stdp, interaction_learning, growth_stop, the afferent/efferent
boundaries, learning_progress, grown_feed) -- every port read declares f4; every port NOT read
(recursive_tom.belief_out, reentrant_workspace.reroute_out, autonomous_loop.coalition_out /
action_out, grown_code.return_out, recurrent_pool.activity_out / encoder_in / feed_in, the
afferent vision/audition rows) is joined by an edge to a directly-read f4 endpoint, and
check_types' dtype equality in a green manifest forces it f4 too. **The two problem ports were
the ONLY i8 rows in the manifest**, and no string or key dtype exists anywhere.
`check_types` (:202-223) compares dtype (:211) and unit (:214) by STRING EQUALITY along each
edge -- that is the whole of the type comparison, so any dtype change must land on BOTH
endpoints of the edge. p6_gate does not read the manifest artifact (its halves are the
workspace write:read walk and the connectome diff; verified by direct read in phase 3), so no
second gate holds a dtype vocabulary; the only other machinery is manifest_gate's DIVERGENCE
red, which holds the artifact to the rebuild and is why the regeneration command below is
REQUIRED.

**The manifest has NO string or key dtype.** Per the reviewer's rule, the closest supported
declaration that does not claim an integer payload is the repo's own symbolic-token row:
**f4 + EVENT**, and the tree carries TWO standing precedents for exactly this shape.
(1) the T030/T031 "TYPE HONESTY" precedent (faculties/global_workspace.py, declare_ports):
`broadcast_out` carries a string token (the winning content, e.g. 'threat') declared (1,)
f4 unit "workspace_content" encoding EVENT, with the note that "the manifest's type row
still cannot carry symbolic structure", the f4 row describes the numeric field only, and the
EVENT encoding marks the content symbolic. (2) the efferent lane's `action_out`
(sensorimotor/efferent_boundary.py, declare_ports): "its chosen action token -- symbolic,
EVENT-encoded per the TYPE HONESTY discipline", declared (1,) f4 unit "action_token" -- a
STRING carried by the f4+EVENT row this very manifest already uses as its house form for
symbolic tokens. Exactly why f4+EVENT and not the neighbours: (i) keeping i8 re-claims the
integer event-tag payload the reviewer struck (DESIGN-E5.md 3.1 said it outright: "the id
SLOT as an integer event tag"); (ii) writing a "key"/"str" token would ADD a new dtype to
the manifest vocabulary -- refused this round, recorded as the finding below; (iii) every
dense/sparse encoding claims a numeric tensor payload. EVENT is the only vocabulary entry
asserting a discrete/symbolic event rather than a numeric tensor, and f4 is the only in-use
dtype that does not claim an integer payload. HONEST LIMIT, stated: unlike
report_channel's report_out (whose f4 describes an `as_vector` numeric projection BUILT BY
CODE), and unlike broadcast_out's coalition bidding field, the problem-key row has NO
numeric field at all -- the f4 names nothing and says so. **FINDING (manifest model): a
string/key dtype is NEEDED.**

**Fix 2 -- reward_in unit ("level01").** da_out is TRULY [0,1]:
faculties/dopamine_nuclei.py `da_level` rectifies and clips (:126-129, "Dopamine LEVEL in
[0, 1]... rectified and clipped"), and its T029 declaration already says "the phasic dopamine
population rate in [0,1]". The SIGN is added by the modulator hop, off the wire: the
posed-path producer is instruments/g5_readout_cells.py `BrainProducer` (DopamineNuclei
behind competence_executive.DopamineModulator), whose `to_signed`
(instruments/g5_readout_cells.py:619-623) is documented as "the single unit conversion (the
modulator's output is an unsigned learning-rate multiplier; interact's scalar branch needs a
signed reward)... m is in [-1, +1]", applied in `factor` (:639); the scalar then feeds
interact's scalar arm (readout/posed_problem.py:666-688). The reviewer's -1.0 arises TWO
ways: in that producer conversion, and in `SpikingInteractionLearner.interact`'s TEACHING
branch itself (readout/interaction_learning.py:643-652 in THIS tree; the review cited
:651-654 -- the same branch, shifted by the module's later line additions), which deposits
d=-1 directly. The OTHER da_out consumer (plasticity/r_stdp.dopamine_in, T029) signs the same
way off-wire (d = rate - tonic, in `consume_dopamine`). So: keep level01 on da_out (true of
the source and of the wire) -- and check_types does NOT allow a different unit on reward_in
alone: unit equality (:214-215) reds the edge the moment the two ends differ (the new test's
constructed control proves this red fires). No signed unit exists anywhere in the manifest
vocabulary and inventing one is refused. THEREFORE, per the reviewer's otherwise-clause:
level01 stays on BOTH ends, and the MISMATCH -- the declared unit is true of the wire's [0,1]
payload while the deposit's third factor is signed [-1,+1] -- is disclosed in the port
comment and here as a **FINDING**, without inventing a unit.

## Phase 4.1 What changed, file by file

- **src/snn_data_lake/engine/brain.py** (declare_ports, ~:7084-7107): `problem_out` dtype
  i8 -> f4; the "id SLOT as an integer event tag" sentence is REPLACED by the phase-4
  comment (the string-key evidence with file:line, the no-string-dtype fact, the
  broadcast_out TYPE HONESTY precedent, and the key-dtype finding). Kind/shape/unit/
  encoding/delivery_policy and the edge declaration are unchanged.
- **src/snn_data_lake/growth/growth_stop.py** (declare_ports, ~:452-470): `problem_in`
  dtype i8 -> f4, with the matching phase-4 comment; moved in the SAME act as the brain's
  endpoint because check_types compares dtype by equality along the edge. lp_in untouched.
- **src/snn_data_lake/readout/interaction_learning.py** (declare_ports, ~:2776-2797): NO
  declaration value changed -- reward_in keeps (1,) f4 "level01" SCALAR_DENSE sum, exactly as
  the reviewer's conditional requires; the port comment GAINS the phase-4 UNIT disclosure
  with file:line (da_out [0,1], the to_signed hop, interact's teaching branch, the unit-
  equality red, and the finding). features_in / grown_drive_in are untouched.
- **tests/test_fcc_e5_engine_ports.py** (now 263 lines): a PHASE 4 paragraph in the module
  docstring; a `_port` helper (re-declares a rebuilt port through Port's own to_dict shape);
  and the two new tests detailed in Phase 4.3. All phase-1/2/3 tests are intact and
  unmodified.
- **NOT touched**: tools/wiring_manifest.nir (the orchestrator regenerates it -- Phase 4.2);
  the atlas and GROWN_NEURON_ANNEX; the five brainstem files; carried_encoder_out
  (untouched, still the declared-ahead P3 debt named in DESIGN-E5.md 3.3); REPORT.md;
  DESIGN-E5.md (left as the phase-1 record, the phase-3 precedent -- its section 3.1 "i8"
  and 3.5 wording are superseded by THIS section, the same way phase 3 superseded its
  "growth" region label); any schema/model file (NO new dtype was added to the manifest
  model, per the brief).
- The 800-line rule: brain.py (~7142), interaction_learning.py (~2908) and growth_stop.py
  (~836) all already exceeded the limit on the base; the additions are net +8 / +13 / +5
  lines (measured against the phase-3 head) inside the registrant convention's forced
  in-place location -- the same disclosed conflict as phases 2.5/3.5, nothing new added to
  it. All edited comment lines are under 100 columns, double-quoted, no code-format issues
  argued from the direct reads.

## Phase 4.2 Exact commands for the orchestrator

The lane's test (both new tests included):

```
PYTHONUTF8=1 PYTHONPATH=src python -m pytest tests/test_fcc_e5_engine_ports.py -v
```

REQUIRED once, at integration -- regenerate the committed artifact (the repo's
same-commit rule; until it runs, `manifest_gate --assert` reports DIVERGENCE, the same
held-visible state as phases 2.5/3.5, because the two dtype edits make the registrant
rebuild differ from the committed binary):

```
PYTHONUTF8=1 PYTHONPATH=src python -c "from snn_data_lake.gates.manifest_gate import rebuild_from_registrants; rebuild_from_registrants().commit_artifact()"
```

The gates that must accompany the regeneration (each was green at phase-3 handoff; the
census is UNCHANGED by this phase -- no port or edge was added or removed, so the
(49, 26) premise from Phase 3.5's note still holds after regeneration):

```
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.manifest_gate --assert
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.manifest_gate --self-check
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.engine.wiring_manifest
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.brain_atlas
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.growth.growth_stop
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.interaction_learning
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.faculties.dopamine_nuclei
PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.region_charge_gate --assert
PYTHONUTF8=1 PYTHONPATH=src python tools/p6_gate.py --assert
PYTHONUTF8=1 PYTHONPATH=src python run_selfchecks.py
python -m ruff check .
python -m ruff format --check src tests tools
```

Note the two module self-checks that the comments touch (growth_stop, interaction_learning):
their __main__ arms are unchanged by comment/dtype edits inside declare_ports, and
declare_ports is not on any self-check path; growth_stop's self-check constructs no
manifest (its declare_ports imports Port lazily inside the function). The interpreter must
be the free-threaded build (cp314t), as for every run in this tree.

## Phase 4.3 What each test proves

- **test_problem_ports_do_not_claim_an_integer_payload** (NEW, FIX 1): the registrant
  rebuild's two posed-problem ports declare encoding EVENT, dtype f4 and unit "problem_id".
  RED ON THE BASE for the right reason: on the base (ede39e4f) both endpoints declare dtype
  "i8" -- the exact wrong declaration this phase removes -- and nothing else about the
  ports changed, so the red is attributable to the dtype claim alone; a HALVED fix (one
  endpoint reverted) is also caught twice, by this pin and by check_types' dtype-equality
  red (held by test_rebuilt_manifest_is_check_clean_with_the_six_entries). If a real
  string/key dtype lands in the manifest model later, the test's own message says to
  RE-READ the pin, never delete it. What it does NOT show: that the string key is carried
  correctly at runtime -- declared anatomy only; nothing about charge or liveness (P3).
- **test_reward_in_names_the_wire_and_the_sign_stays_off_wire** (NEW, FIX 2): four arms.
  (1) the equality pin: da_out and reward_in both declare unit "level01" and the edge is
  present in the rebuild -- any re-declaration on either end reds. (2) FACT 1 of the
  disclosure, on the REAL source: `DopamineNuclei.da_level` saturates at both ends
  (da_level(+1e6) == 1.0, da_level(-1e6) == 0.0) -- the wire's [0,1] claim is true of the
  mechanism, so "level01" is not a guess. (3) FACT 2, on the REAL consumer, a reachable
  input: a scalar feedback of -1.0 through `SpikingInteractionLearner.interact` (the same
  arm the posed path's `producer.factor` feeds) reaches the R-STDP gate unchanged
  (learner._last[3] == -1.0) -- the deposit's third factor is signed while level01 cannot
  be; this arm is what holds the disclosure in place against "fixing" the mismatch by
  clipping the mechanism instead of declaring it. (4) the CONTROL, not the method: a
  constructed copy of the two ports with reward_in re-united to a hypothetical "signed01"
  reds check_types on the edge -- the honest-signed-unit path is CLOSED by the manifest's
  own check, which is exactly why the disposition is a disclosed finding rather than a
  re-declaration; the round-trip assert closes the helper itself. GREEN ON THE BASE BY
  DESIGN, stated plainly: fix 2's defect was an UNDISCLOSED mismatch, not a wrong manifest
  value -- the value stays "level01" on both ends (the reviewer's conditional), a comment
  cannot be pytest-pinned, so this test makes the disclosed FACTS mechanical instead, and
  reds any attempt to bring the mismatch back either as a silent re-declaration (arm 1/4)
  or as a mechanism edit (arms 2/3). What it does NOT show: that reward_in as a port ever
  carries a live frame (nothing does -- charge is port_charge_probe's, T022; the posed path
  routes through the producer's own nucleus), nor anything the five checks could not
  themselves falsify (checks compare declarations to declarations).
- **All pre-existing tests in the file are unchanged** and keep proving what phases 1-3
  recorded: the six connections exist in the registrant rebuild with OUT/IN kinds and
  policies; the growth_stop control (committed artifact) keeps the lookup honest; the
  annex-scope red and its control are untouched.

## Phase 4.4 Open questions

1. **The key dtype (manifest-model finding, fix 1).** The honest form of the problem-key row
   is a string/key dtype (or a numeric projection built by code, the report_channel
   discipline); landing one is a manifest-model change: it needs an owner decision on the
   vocabulary (a closed DTYPE set with validation, or a documented convention), a
   serialization note (the JSON payload carries dtype as a string -- no breakage), and the
   same re-read of this phase's pin. NOT invented in this round, per the brief.
2. **The hop visibility (fix 2, the older phase-2 question 3 half).** The signed conversion
   lives at a hop the manifest cannot name (a faculty-port edge has exactly two endpoints).
   If the owner ever wants the modulator hop on the anatomy, it would be an explicit
   producer port (a second dopamine surface, SEMANTICALLY [-1,+1]) with its own dtype/unit --
   which is precisely what the missing signed-unit vocabulary blocks today; the two
   findings compound.
3. **Citation drift on one old line reference.** competence_executive.py's docstring still
   cites "clipped to [0, 1] at faculties/dopamine_nuclei.py:96" but the clip is now at
   :126-129 -- one of the stale re-citations that file itself warns about ("re-cited
   2026-08-12: this session's own +7 line insertion shifted it"). Not fixed here (outside
   the two reviewer conditions), recorded so nobody re-derives from the stale cite.

## Phase 4.5 Anything not done

- **No command was run**: no test, gate, formatter or self-check (no shell in this lane).
  Every claim above is argued from direct reads; the orchestrator's runs are the
  verification. No claim is made that any test passes.
- **tools/wiring_manifest.nir is NOT regenerated** -- same blocker as phases 2.5/3.5: it is
  a binary NIR-HDF5 artifact and regeneration requires execution, which the brief reserves
  to the orchestrator ("the orchestrator regenerates it"). Until the Phase 4.2 command
  runs, `manifest_gate --assert` reports DIVERGENCE -- the designed held-visible state, the
  one named gate that cannot pass at handoff. The divergence here is exactly the two dtype
  values in the problem-port rows.
- **No value change on reward_in** -- by design, per the reviewer's conditional: check_types
  allows only unit equality along the edge, so the honest disposition available is the
  disclosure + finding, and inventing a signed unit was refused. The unit mismatch itself
  REMAINS (disclosed, at the port comment and here) and is open owner work once a signed
  unit vocabulary exists.
- **DESIGN-E5.md left as the phase-1 record** (no edit): its 3.1 "i8" and its 7 "the
  posed-problem port declares the id slot (i8 EVENT)" are superseded by this phase, the
  same disposition phase 3 took for the design's "growth" region label.
- The census/edge set of the manifest is byte-count identical to phase 3 (only two dtype
  strings changed), so the (38, 20) pin in tests/test_wiring_manifest.py is unaffected by
  THIS phase in either state; the Phase 3.5 premise note about regenerating remains the
  orchestrator's act as recorded there.

---

# [ARCHIVED -- NOT THIS LANE'S CONTENT] Phase 1a report: collapse the full-lake scans in Python (lane rust-p1a, 2026-10-17)

Branch `claude/rust-p1a-1017` at base `06744945` (= origin/main). Worktree `D:\AI-project\lanes\rust-p1a-1017`.
Pre-registered criteria: `D:\AI-project\sndl-rust-port-phase0-report-2026-10-17.md` section 4 "Phase 1a", quoted
verbatim in section 3 below. Nothing was loosened. Lake snapshot: live `~/.snn_data_lake` copied once (minus
`telemetry*`, `*.bak*`, `*.retired`, `*.lock`, `selfcheck_cache*`) to `D:\AI-project\lanes\rust-p1a-1017-data\home_src`,
sha256 `695d01cfd0f3ae2c8cfe98ce44be4e78ec0da09e827c23f9e8d643350b84af8c`, 3,456,242,033 B (the Phase 0 snapshot,
unchanged: live mtime 2026-10-15 15:17:30). Every run used a fresh copy of it, the daemon stayed down, the live lake
was only ever read by the copy. All copies are deleted at the end (section 9).

## 0. Verdict in one line

Boot 7 -> 2 disk passes, night 9.02 -> 0.015 lake-reads, consolidation tick 7 passes -> 0 disk passes + the rewrite,
lake byte-identical in 7/7 runs, red fires, per-consumer loads equal; criterion (c) (tick median <= 13 s) is a
MISS as pre-registered (median 19.5 s against 27.3 s baseline) with the variance located in the 3.47 GB rewrite's
I/O, not in the scans (section 5).

## 1. The change (3 files, one mechanism, no flag, no dual path)

1. `src/snn_data_lake/substrate/binlog.py` (claimed #3633). `BinLog.__init__` already materialises
   `payloads = list(self.replay())` and keeps every payload in `_seen` (dedup). It now keeps that same list, in
   append order, as `self._payloads` (one pointer per record: 64 MB on 8.0M records; `None` for `dedup=False`, where
   keeping it would add 3.46 GB). `append`/`extend` append written payloads to it, `rewrite` replaces it with the
   survivors. `replay()` yields the resident list when `stale()` is False (the same stat `home._log` already trusts
   to hand out the cached instance) and falls through to the unchanged disk scan otherwise (stale instance,
   `dedup=False`, bare `BinLog.__new__`). Construction's two passes (`_repair_torn_tail` + replay) are untouched.
2. `src/snn_data_lake/substrate/home.py` (HELD by claude-homecensus-1017: worktree copy edited, exact patch at
   `patches/home.py.patch` against 06744945, NOT committed). `KnowledgeLog.consolidate` makes ONE pass over the
   lake: FACT records are decoded for the immortal guard exactly as `replay()` decodes them, every other tag is
   collected raw for the pass-through. Same `lost`, same `foreign`, same `ImmortalRefusal`; the `_prune_state_history`
   call and the `_snn_state_index` pop are unchanged. `BinLog.rewrite` semantics untouched.
3. `src/snn_data_lake/engine/brain.py` (claimed #3634). `_enter_sleep` builds ONE `KnowledgeLog` and ONE
   `records = list(klog.replay())` for both the nights%4 schema block and the nights%8 lake block (each used to build
   its own KnowledgeLog, a fact-count pass, and replay the facts again). `records` stays exactly what the lake block's
   own replay would have yielded: a schema-induction row that actually lands (`log.append` returned True) is appended
   as `unpack_fact(pack_fact(rec))`, the dict a replay returns. Gating is equivalent (`records is not None` <=>
   persist and nights%4==0 and the KnowledgeLog built).
4. `tests/test_binlog_resident_replay.py` (claimed #3636): the one runnable check -- resident replay equals a
   `dedup=False` disk read, reads nothing (`open` monkeypatched to raise), follows `rewrite`, and an external
   writer / truncation makes the same instance read the disk again.

`sleep/lake_consolidation.py` (held) was not changed. No new def/class under `src/`: `graph-exists.js` was run with
`--root` for the three capabilities ("resident payload list in BinLog", "consolidate single pass", "shared sleep
read"); the exact hits were `BinLog` and `KnowledgeLog`, which were edited in place (reuse), the rest were
distinct-from (other stores: `lake_memory`, `self_model` spike-lake trace, `lake_bridge` raw iteration).

## 2. Instruments

`D:\AI-project\lanes\rust-p1a-1017-tools\` (outside the worktree; results in `results\`):

- `run1a.ps1`: one brain run on a fresh copy; env set INSIDE Windows (`PYTHONPATH=<repo>\src`, `NORD_HOME=<copy>`,
  `NORD_GPU=1`, `PYTHONDONTWRITEBYTECODE=1`), Phase 0 `cpucheck.py --wait` quiet gate (system CPU < 12% on two
  consecutive 3 s samples; the post-gate sample is logged per run), sha256 of the lake after. Both arms run with
  cwd = `D:\AI-project\spiking-neural-data-lake` (section 7, finding 2). Every script prints
  `snn_data_lake.__file__` and asserts it is under `--repo`.
- `prof1a.py`: Phase 0 `prof_tick.py` mode=time with `--repo` and the `__file__` assert (220 ticks, warm 10).
- `scan1a.py`: Phase 0 `scan_count.py` minus cProfile/PFC fixture, plus: per-`replay()` read-byte delta (a full
  replay is a DISK pass when the process read counter moved >= 0.5 lake sizes during it, else resident), the
  per-consumer boot loads of criterion (f), and a tag census. Positive controls run first and passed in both arms:
  scratch-log construct = {construct 1, repair 1, replay 1}, explicit full / early-close partial, and one explicit
  RAW replay of the copy moved the read counter by exactly 3,456,242,033 B (ratio **1.000** in CNT_B and CNT_A: the
  control re-run the brief asked for).
- `red1a.py`: Phase 0 `red_1a.py` with `--repo` (consolidation's foreign pass-through silently drops `_T_SELFBUILD`).
- Timed arms interleaved baseline/after: B1 (after CNT_B), then A1 B2 A2 B3 A3 (after CNT_A), then RED.

Baseline = main checkout `D:\AI-project\spiking-neural-data-lake` at 06744945 (its `src/` is clean; only
`.gitattributes`/`AGENTS.md` are locally modified). After = the worktree.

## 3. Pre-registered criteria, baseline vs after

| criterion (Phase 0 section 4, verbatim) | baseline (this lane) | after | verdict |
|---|---|---|---|
| (a) consolidation tick <= 1 full pass + the rewrite; counter view AND read-byte view <= 1.1 lake sizes excl. the rewrite's write | 7 disk passes + rewrite; read-byte 7.005 | **0 disk passes** + rewrite; read-byte **0.000**; `replay()` was called 4 times on the tick, all served resident (0 bytes) | PASS (see disclosure D1) |
| (b) night total <= 2.1 lake-reads | 9.021 (9 disk passes) | **0.015** (0 disk passes; the 0.015 is tick 15's `language_acq.npz`-class reads, identical in baseline) | PASS |
| (c) consolidation tick median of 3 quiet-gated runs <= 13 s | 24.50 / 29.06 / 27.28 -> median 27.28 s | 19.53 / 20.23 / 8.42 -> **median 19.53 s** | **MISS** (section 5) |
| (d) post-220-tick lake sha256 == 6c9375e0...bbca8 (3,455,394,651 B) | 6c9375e0 in CNT_B, B1, B2, B3 | 6c9375e0 in CNT_A, A1, A2, A3 (3,455,394,651 B) | PASS, 7/7 |
| (e) wake mean within 112.45-113.38 ms +/- 5% (106.83-119.05) | 108.70 / 129.42 / 112.11, mean of means 116.74 | 106.88 / 114.74 / 134.88, mean of means **118.83** | PASS on the mean of means (by 0.2 ms); single runs on BOTH arms left the band today (B2 129.4, A3 134.9): day noise, section 5 |
| (f) per-consumer boot loads equal baseline | table below | identical | PASS |
| boot passes 7 -> <= 3 (construction's two untouched) | 7 disk passes, read-byte 7.02 | **2 disk passes** (repair + construction replay), read-byte **2.02**; `replay()` called 6 times, 5 resident | PASS |
| unprofiled construction <= 106.45 s | 99.10 / 98.59 / 89.27 | 84.07 / 81.09 / **101.57** (max) | PASS |
| RED `red_1a.py` must change the lake hash | Phase 0: 42a9879b | **42a9879b5f1b40f474942287297617bea4d13c7ab66bb3df9343aa92468b21b7**, 3,447,033,966 B, `prune_calls=1 selfbuild_dropped=53666 errs=0` | FIRES |
| control: read-byte counter calibrated 1.000 on one explicit replay | 1.000 (CNT_B) | 1.000 (CNT_A) | re-run, holds |

### (f) per-consumer boot loads (scan1a.py wrappers; recorded in the baseline run BEFORE the change)

| consumer | baseline CNT_B | after CNT_A |
|---|---|---|
| `_restore_episodes` -> `load_episodes(limit=64)` | 64 episodes, sha c839742401ecca99 | 64, c839742401ecca99 |
| `_r2_boot` -> `scan_learner_events` (strict all-kinds `load_episodes`) | 784,868 episodes (sha 22d7c8c28fb32a08); 123,338 events, 0 refusals, session 2 | identical |
| `load_growth` (`_make_neuro`) | 5,715 B blob, sha e773171b53d8c7d4 | identical |
| named states (`_state_index` at boot) | 8 names (coverage_cells, growing_learners.json, interaction_learner.json, nightly_skills.json, reasoning_curriculum.json, recall_trace.json, signal_calib.json, time_cells.json), index sha b62c301c10ae8b0a; rebuilt after consolidate: 8, 8280e2c1dbf030ec | identical |
| coalition ring `base_ordinal` | 6,606,150 | 6,606,150 |
| `KnowledgeLog()` fact count (t91, t189) | 30,452 | 30,452 (one construction per tick instead of two at t189) |
| end of run: `_lake_kept/_lake_pruned/_lake_night/_lake_refused/_schemas/_nights` | 30452 / 0 / 8 / 0 / 0 / 9 | identical |
| lake tag census (records) | 01:30,452 03:86,095 04:784,868 05:53,666 07:25 08:437,729 0a:6,606,150 (7,998,985) | same snapshot |

The only differing number is the R2 receipt sha (f5f2ba05 vs 9eff1ce7): the receipt embeds the lake file's
`mtime_ns`/inode stat records, which differ per fresh copy; its counts (events, refusals, session) and the final
lake hash are identical.

## 4. Timed runs (n=3 per arm, interleaved, quiet-gated; `results\<tag>.json`)

| run | order | arm | post-gate CPU % (wait s) | construct s | wake mean ms | wake median | wake p90 | tick 189 s | lake sha |
|---|---|---|---|---|---|---|---|---|---|
| B1 | 1 | baseline | 17.2 (6) | 99.10 | 108.70 | 114.63 | 128.02 | 24.50 | 6c9375e0 |
| A1 | 2 | after | 5.8 (6) | 84.07 | 106.88 | 114.21 | 124.83 | 19.53 | 6c9375e0 |
| B2 | 3 | baseline | 6.0 (18) | 98.59 | 129.42 | 135.68 | 150.99 | 29.06 | 6c9375e0 |
| A2 | 4 | after | 10.7 (6) | 81.09 | 114.74 | 121.55 | 134.23 | 20.23 | 6c9375e0 |
| B3 | 5 | baseline | 5.6 (6) | 89.27 | 112.11 | 116.72 | 129.86 | 27.28 | 6c9375e0 |
| A3 | 6 | after | 51.6 (9) | 101.57 | 134.88 | 133.05 | 174.65 | 8.42 | 6c9375e0 |

Post-gate CPU: B1's 17.2% was a Claude-side `python.exe` (pid 48192); A3's 51.6% was `vmmemWSL` at 665% (the WSL
VM, my own side) -- A3 is the FAST after run, so the co-tenant rule does not rescue (c): A1 (5.8%) and A2 (10.7%)
were quiet and both exceed 13 s.

Instrumented runs (not timing arms): CNT_B tick 189 = 29.66 s (7 disk replays 3.5-6.2 s each, rewrite 5.37 s,
`_state_index` rebuild 2.65 s); CNT_A tick 189 = **7.72 s** (4 resident replays 0.53 + 0.59 + 0.82 + 0.41 s,
rewrite 3.47 s). Boot (instrumented): CNT_B 139.6 s, CNT_A 97.4 s; resident passes at boot: coalition count 0.73 s,
`_state_index` 0.89 s, `load_growth` 6.51 s (growth-chain hashing), `_restore_episodes` 3.27 s, strict
`scan_learner_events` 22.35 s (per-episode sha256 -- the consumer, not the scan, as Phase 0 said).

## 5. The (c) miss, located

The after tick is 8.4 s (A3), 7.7 s (CNT_A) when it is fast and ~20 s (A1, A2) when it is slow; the resident
scans are 2.3 s in every run, so the swing is in the 3.47 GB `BinLog.rewrite` (write + fsync + `os.replace`) and
whatever the OS is doing to the disk when it lands -- each timed run starts with a fresh 3.4 GB `Copy-Item` of the
lake, whose write-back is still draining when tick 189 fires ~4 min later on a fast boot. That is the rewrite the
brief says is NOT this lane's to change (compaction semantics, owner decision), and the "<= 5 s" target was already
recorded as unreachable without it. ATTRIBUTION BATCH (not the pre-registered n=3, run afterwards with a
disk-write-quiet gate added to the CPU gate and the rewrite timed inside the tick): see section 5a.

## 5a. Attribution batch (A4 A5 B4 A6: CPU gate + disk-write gate; `rewrite_s` recorded)

Same harness plus `cpucheck.py --disk` (system disk writes < 20 MB/s on two consecutive 3 s samples, after the CPU
gate) and a one-line wrapper timing `BinLog.rewrite` inside the tick (both arms). NOT the pre-registered n=3; it
does not replace section 4's verdict.

| run | arm | gate wait s (CPU post-gate %) | construct s | wake mean ms | tick 189 s | rewrite s | tick minus rewrite s | lake sha |
|---|---|---|---|---|---|---|---|---|
| A4 | after | 135.3 (15.7) | 109.54 | 132.23 | 8.55 | 4.00 | 4.55 | 6c9375e0 |
| A5 | after | 72.0 (20.9) | 89.73 | 165.63 | 37.11 | **33.15** | 3.96 | 6c9375e0 |
| B4 | baseline | 123.0 (8.0) | 100.06 | 118.78 | 28.92 | 9.17 | 19.75 | 6c9375e0 |
| A6 | after | 18.0 (7.7) | 82.68 | 107.74 | 7.15 | 3.52 | 3.63 | 6c9375e0 |

Read it this way: the part of the consolidation tick that this change owns (everything but the rewrite) is
**3.6-4.6 s after** against **19.8 s baseline** (B4) -- inside the ~4.5 s the Phase 0 criterion allotted for "one pass
+ other". The rewrite itself swung 3.5 / 4.0 / 9.2 / **33.1 s** across four back-to-back runs on this box today (Phase 0
measured 7.7 s), and the disk-write gate did not remove the swing (A5 had waited 72 s for a quiet disk). So (c) is a
MISS on the pre-registered median because the 3.47 GB rewrite's I/O time is not reproducible on this machine today,
not because the scans were not collapsed; whether the rewrite goes incremental is the owner's compaction decision
the Phase 0 report already names. Lake hash identical in all four (11/11 overall).

Timing token: `resource:timing` was held by this lane from 10:36 through every run; the lease renewed at 11:52
(#3657, 2 h) expired at 13:52 and `r02-reader` took it over at 13:53 (#3670/#3671), after this lane's last brain run
exited at 12:08 -- no overlap. Lake copies deleted at 15:25.

## 6. Tests (worktree code, cwd = main, rc captured directly)

- `python -m snn_data_lake.substrate.binlog` rc=0; `python -m snn_data_lake.substrate.home` rc=0;
  `python -m snn_data_lake.sleep.lake_consolidation` rc=0 (`results\tests1a.log`).
- `pytest --no-cov -p no:cacheprovider` on tests/test_binlog_resident_replay.py test_home_guard.py
  test_home_pytest_tripwire.py test_episode_consolidation.py test_g9_live_home_boot.py
  test_learn_daemon_telemetry_home.py test_lake_bridge.py test_lake_engine_recovery.py test_lake_recall.py
  test_episode_durability.py test_growth_delta_chain.py test_brain_growth_restart.py test_g0c_learner_persists.py
  test_r2_sleep_bout.py test_selfchecks.py -k "not test_selfchecks or home or binlog or lake_consolidation":
  **150 passed, rc=0**. (The first pass, with cwd = worktree and the repo's 70% coverage threshold on a subset,
  reported rc=1: one real red, finding 2 below, and the coverage threshold; both resolved as stated.)
- `ruff check` and `ruff format --check` clean on the three files.

## 7. Findings and disclosures

1. **D1, the counter view after the change.** The Phase 0 counter wrapped `BinLog.replay()` and called an
   exhausted call a full pass; after this change a cached instance's `replay()` exhausts without touching the
   disk. `scan1a.py` therefore records, per call, whether the process read counter moved (the calibrated control),
   and reports both: on tick 189 `replay()` is called 4 times (ctor count, records, consolidate's one pass,
   `_state_index` rebuild), 0 of them disk; at boot 6 times, 1 disk. The read-byte view (the independent control the
   criterion names) is what shows the collapse is real; the raw call count is reported so nobody has to trust the
   classifier.
2. **cwd-relative untracked data in the main checkout changes the brain's trajectory.** The first pytest pass
   reddened `test_episode_durability::test_recall_reaches_past_working_memory` on the worktree only. Probe
   (`rust-p1a-1017-tools\probe_recall.py`, 1600 fresh-lake ticks, deterministic in 2/2 repeats per arm): main cwd ->
   2,904 lake records, first episode `where='6'`, test passes; worktree cwd (same main code or worktree code) ->
   2,865 records, `where='None'`, window-tier recall returns a 0.6-confidence wrong episode; **worktree code with
   cwd = main -> 2,904, `where='6'`, passes.** Cause: `Brain._place_here` (grid-place binding) depends on something
   read relative to cwd that exists untracked under main (`0/`, `docs/knowledge/`, `.claude/`, ...) and not in a
   clean worktree. Not this lane's defect; a determinism hazard for the lead: a fresh clone or a worktree is not the
   same brain as the operator's checkout. All measurement here runs both arms with cwd = main.
3. The after boot is 15-18 s faster unprofiled (84/81 s vs 99/99 s on the first two pairs) and A3 101.6 s: all under
   the 106.45 s bar; not a claim, n=3 and the day was noisy.
4. Wake-mean noise today was ~25 ms peak-to-peak on BOTH arms (Phase 0 saw 1%); the paired delta after - baseline is
   +2.1 ms (+1.8%) on means of means; no wake-path code changed except one `list.append` per lake append.
5. Memory: +64 MB resident for the dedup instance (pointers only; the bytes were already in `_seen`);
   `dedup=False` instances unchanged. Concurrency note: a resident reader holds no file handle, so on Windows a
   concurrent `rewrite()`'s `os.replace` can no longer collide with a reader's open handle (that collision raised
   before); a reader mid-iteration keeps the old list, the same "whole old or whole new" the docstring promises.
6. The resident list is a CACHE over the disk (P4b wording): validity is `stale()`, the one stat `_log()` already
   trusts; a same-size external rewrite is invisible to it exactly as it was invisible to `_seen`/`_count` before.

## 8. Protocol steps that could not apply (named per the no-skip rule)

- Reload item 0 `i-have-adhd`: not installed in this lane's skill set (checked `~/.claude/skills`); output shape
  rules followed from the brief's own text.
- agent-fleet "open the TUI tab" (Desktop rule): terminal lane, no Desktop terminal tool; `fleet.py` not used (the
  lane rule forbids listing/spawning sessions).
- `graphify update .`: the graph is main's commit and `graphify-out/` lives only in the main checkout; the worktree
  change is folded by the integrator, who runs the update after promotion. `graph-exists.js --root <worktree>` was run
  before every edit (three queries; hits disposed in section 1).
- Reload item 9 advisor tool: not present in this session. The repo `verify` skill (`.claude/skills/verify`) targets the
  cockpit/daemon, which the brief orders DOWN; the equivalent proof here is the 220-tick lake byte-identity x7 and
  the selfchecks.
- Per-arc rhythm panel / battery / push / daemon poll: reserved to the integrator by the brief ("never push, promote
  or battery"); the branch is delivered for review.
- No AskUserQuestion/TaskCreate was needed; no step took a documented default in place of an answer.

## 9. Deliverables, claims, cleanup

- Commits on `claude/rust-p1a-1017`: `f2534a94` perf(lake): the change (binlog.py, brain.py, the test, the home.py
  patch); the next commit adds this REPORT.md. Nothing pushed, promoted or batteried (lane rule).
- Memory handoff: claude-mem #17476 (project `spiking-neural-data-lake/rust-p1a-1017`); the lane hook refuses writes
  under `.claude`, so no memory FILE was written -- the lead folds this report into the SNDL memory store.
- Patches for held paths: `patches/home.py.patch` (against 06744945). `lake_consolidation.py`: no patch needed.
- Board: thread RUST-P1A, status #3638; result + request to lead posted at the end.
- Claims to release: binlog.py #3633, brain.py #3634, tests/test_binlog_resident_replay.py #3636, resource:timing.
- Lake copies under `D:\AI-project\lanes\rust-p1a-1017-data\` deleted after the last run (`home_src`, `home_run`).
- Scripts and results: `D:\AI-project\lanes\rust-p1a-1017-tools\` (kept; not part of the repo).
