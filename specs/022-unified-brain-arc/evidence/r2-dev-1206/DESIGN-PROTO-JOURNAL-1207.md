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

## r1 (2026-12-07, A confirmed r0 for build, B confirmed for r1 with changes; union folded)

Shape accepted: R for the arm learner, J for the vision and audio learners only.

R as built (`Brain._r2_rebuild_prototypes`): the arm sub-record of `growing_learners.json` now carries `r2_cursor`
= [session, seq, pseq] of the last `percept` row appended before that flush (inside the arm sub-record, so an older
build's loader ignores it and its next flush drops it; a record without it is named "record absent: rows not rebuilt").
At boot, after the record is adopted, R re-observes ONLY the percept rows after that cursor, onto the flushed state, in
lake order, on a copy. Exact means: every row's pseq continues the chain (same session +1, a new session starts at 1),
every replayed id equals the row's category, every count equals the row's n_protos, and a restored grown model's output
width (m = max category + 1) is not beyond the rebuilt count; a mismatch refuses that store BY NAME, never re-numbers, and
the boot goes on with the flushed state. Writes nothing: no journal row, no growth, and the D2 durability counts
(proto_boot / proto_flushed) stay the record's, so the grower's stale-prototype proof is unchanged. Cost O(rows since the
last flush), named with its time on `state()["r2_proto_rebuild"]` (the boot line). Known residual: an arm observation that
reaches no sink attempt (no grower, or the grower refuses before its sink: width/negative category) leaves no row and no
pseq gap; a recruit there shows as an id mismatch (refused), a refinement there is invisible.

J as built (`proto_recruit` kind; `Brain._journal_recruit`): write-ahead, appended under the R2 lock BEFORE the prototype
enters the learner; a row that does not land refuses that recruit (counted `proto_recruit_refused`, learner untouched); a
failed append latches like every learner writer. Slots: store (vis|aud), unit, n_protos, x (base64 float64), provenance.
Scale: one row per recruit, 8 bytes per input dimension per recruit plus about 200 bytes of slots (a 1,156-wide frame is
about 9.4 KB per recruit); recruitment is rare by vigilance. Vision/audio sub-records carry `r2_cursor` = [session, seq]
of their last row; restore re-adds rows after it only when unit == current count and n_protos == unit + 1, else refuses
that store by name. A new row kind: its first live write is the owner's yes (named in the live-restart ask). Older builds
refuse it rather than skip it: their strict reader marks a r2.v1 row of an unknown kind critical (git-show red).

Affect SOM and lifelong learner (not journaled), named on the boot line with a count where one exists: "affect: recruits
since last flush lost (not journaled): N wake ticks" (N = arm rows after the cursor) and "lifelong: night learning before
its flush, count not recorded". Owner R2/T103; reason: the SOM learns every wake tick and is not recruit-keyed; the
lifelong learner learns only at night inside the persist block.

Replay and restore claims here are same-platform claims (A+B, 2026-12-07 byte-diff ruling).

## Build (2026-12-07, PR 55 066ec949; cloud key, same platform)

Code: engine/brain.py (`_r2_rebuild_prototypes`, `_journal_recruit`, r2_cursor in the arm/vis/aud sub-records, boot line
`state()["r2_proto_rebuild"]`, counter `proto_recruit_refused`), substrate/learner_events.py (KIND_SPECS proto_recruit),
substrate/home.py (LEARNER_EVENT_KINDS), readout/interaction_learning.py (cursor-only hydrate branch, its own elif so the
shipped percept branch the P3 positive control mutates stays intact).
Reds (tests/test_r2_proto_journal.py, child processes, dev seed 15000, recruits planted as one-hot percepts through the
real wake path): R3 at k=1 and k=3 (prototypes, ids, state digest equal to the unkilled twin); R3 with a landed growth
record naming recruits (old-order lake; the refit before it is planted: `neuro._refit()` at the kill point, disclosed);
R1 (0 lake bytes appended by construction, with and without the rebuild; only `r2_proto_rebuild` and the prototypes
move); R2 (vigilance plant = unjournaled rule change -> "id/count mismatch at <event>", arm stays as flushed, boot goes
on); J re-add (3 vision recruits equal the twin); J unjournaled vision prototype -> refused by name, arm still rebuilt;
J write-ahead (a row that does not land refuses the recruit, learner untouched); git-show red (the a92ccd42 strict reader
refuses a lake holding a proto_recruit row). All 9 pass; the existing R2 files rerun green (flush order, P3 percept
transitions, kind dispositions, R1 static, upcast, g0c, reader refusals, replay hydration, instrument, instr fix).
Disclosed: the reds were written alongside the code; two pins moved with the new kind (tests/test_r2_kind_dispositions.py
kind count 7 -> 8; tests/r1_c8_fixture.py distractor set gains a proto_recruit row). One change from r1 found by red R1:
the grower's transition hydration takes the RECORD's arm count (captured before the rebuild), not the rebuilt count,
so a rebuild moves no grower state; the crashed tail stays refused as stale_proto exactly as before.
The counted T103 blocks ran at a92ccd42, before this build; any later R2 run names the new tree.
