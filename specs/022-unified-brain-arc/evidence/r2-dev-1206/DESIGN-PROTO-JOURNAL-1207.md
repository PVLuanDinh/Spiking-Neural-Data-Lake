# Design note r0: make lost prototype recruitment visible to replay (owed item, R2 F2, 2026-12-07)

Status: r0 for reviewers A+B (design) then C+D (code). Nothing built. Owed before the first live restart on the
F2 build (record section 9).

## The hazard left after F2

F2 orders the flushes so no growth row names a prototype the lake lacks. A kill before `_flush_prototypes` still
loses every prototype recruited since the last flush, and nothing in the lake says so: the restart simply holds fewer
categories. Today the only trace is on `percept` rows (arm learner only): `n_protos` (live count at the observation)
and `proto_flushed` (count the lake provably held). A restart that sees `n_protos > proto_flushed` on a journaled row
knows recruits happened that may not have landed, but it neither rebuilds them nor reports them.

Which stores recruit (brain.py): the arm context learner (`arm.learner`, fed the journaled percept), the vision and
audio learners (`_vis_learner`, `_aud_learner`, `observe(percept)` on live camera/audio frames, not journaled), the
affect SOM (learns every wake tick) and the lifelong consolidator (learns at night, flushed in the same block).

## Options

- R (re-observe, no new kind): at restore, after adopting `growing_learners.json`, re-observe every journaled
  `percept` row after the flush that wrote it (rows with `proto_flushed` below the adopted count are already in) in lake
  order with the same `GrowingLearner.observe`; then require the rebuilt count to equal the last row's `n_protos`, else
  a counted restore fault (never a silent shortfall). Covers the arm learner only. Needs: observe is deterministic on
  the same state and inputs (to check; the R2 K1g arms already compare buffers exactly, which suggests yes).
- J (new learner kind `proto_recruit`): one row per recruitment (`grew` true) in any recruiting store, written before
  the in-memory learner changes: store name, unit index, vector (b64 float64), session, seq. Restore compares journaled
  recruits after the adopted record to the restored set and re-adds missing units from the rows (or refuses, see below).
  Covers arm, vision and audio. Costs: a new KIND_SPECS row + lake_migrate disposition, writes on the live lake,
  vectors are 64-wide floats per recruit (recruitment is rare by vigilance; cheap at scale).
- N (report only): restore counts and states the shortfall from `percept` rows; rebuilds nothing.

Re-add vs refuse: re-adding a unit restores the category but not the refinements later observations made to it before
the kill; those are lost under every option (same as today's loss of any unflushed refinement).

## Recommendation

R for the arm learner (uses rows the lake already holds, no schema change) plus J limited to the vision and audio
learners (their inputs are not journaled, so only a recruit row can show the loss). Affect SOM and lifelong learner stay
out: the SOM learns every tick and is not a recruit-keyed store; the lifelong learner learns only at night in the same
persist block. Reds: kill before `_flush_prototypes` after k planted recruits (arm: rebuilt count = k and percept-equal
to the twin; vis/aud: k rows, k units re-added); a deleted recruit row is a counted fault, never a pass; no change to
any lake where nothing was recruited since the last flush (byte-equal).

Live consequence (owner's call at the live-restart ask): J writes a new row kind on the real lake; R changes what a
restart of the real brain holds when a past kill lost prototypes (it adds them back).
