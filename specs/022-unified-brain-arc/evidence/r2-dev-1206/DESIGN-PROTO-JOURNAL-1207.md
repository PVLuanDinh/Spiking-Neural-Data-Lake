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

## r2: crashed-tail adoption (c'), reviewers A+B 2026-12-07 14:10Z; build on PR 55 (cloud key, same platform)

History: count-only proof (a) refused by both reviewers; (c) (a digest-keyed `proto_adopt` journal row) was built first
and broke R2 restart equality (the extra row moved the res_K2 cursor: 4 instrument reds in
tests/test_replay_hydration_instrument.py failed), so the builder proposed (c') and A (14:10:29Z) and B (14:10:33Z)
both ruled YES, digest dropped. (c) code, the proto_adopt kind and its digest are removed; the kind count stays 8.
Interim (b), exclusion, stood only until this build.
- Same boot: an EXACT arm rebuild is this boot's own proof. The grower's vocabulary is the arm as restored (rebuilt
  count; the r1 build passed the record's count, which refused the rebuilt categories as vocab and starved the grower,
  found by B's convergence red), so the crashed tail's transitions are admitted now. The durable D2 counts
  (proto_boot, proto_flushed) stay the record's.
- Lineage proof, no journal row: the exact rebuild becomes an entry `{"from": [session, seq], "to": [session, seq],
  "n_protos": n}` (the tail's first and last percept rows, the rebuilt count). Every prototype flush writes
  `r2_adopted` = the accepted arm record's entries + this boot's own entry into the arm sub-record of
  growing_learners.json, so it is carried forward flush to flush. A later boot admits a tail session only from an entry
  of the arm record it ACCEPTED (0 < n_protos <= its arm count) or from its own exact rebuild.
- B's condition: any R refusal this process (any store, read literally: "any R refusal"), an arm record cursor that is
  absent or refused while rows exist, or an arm record that was refused at load (fresh arm or a kept copy adopted) sets
  `_r2_adopted_drop`: the record's entries admit nothing this boot and every later flush of this process omits
  `r2_adopted`. Loss is bounded: those tails' transitions stay excluded as stale_proto, rows kept.
- An older build loads the record (GrowingLearner ignores extra keys) and writes it back without `r2_adopted` and
  without `r2_cursor`; the next newer boot then has no proof (cursor "absent" is an R refusal) and excludes the tail.
- A crash before the adopting boot's first flush leaves no entry; the next boot rebuilds the same tail from the same
  cursor and proves it again on its own rebuild.
- Boot line: `stale_proto: N crashed-tail transitions excluded (permanent, rows kept)`, or `(permanent, adopt proof
  failed: <entry> ...)`; N is every stale row the boot saw in the lake (running total over all crashes). `adopted`
  lists the sessions admitted. Rows are never deleted or compacted (no code path does; a red pins it).
- Finding (scope of convergence): on dev seed 15000 the killed session had no grower refit before the kill, so B's red
  compares models that start equal. A refit inside the crashed night before the kill is unflushed growth and is lost on
  any crash (a growth-flush matter, not prototypes); a red for that case is owed if the reviewers want it.
Reds (tests/test_r2_proto_journal.py; logs in proto-journal-r2-logs/, each with one mutant that turns it red):
| Red | Mutant (fails the red) |
|---|---|
| R3 rebuild equals the unkilled twin: k=1; k=3 at torch threads 1 and 4 (A condition 3; Windows twin owed on the machine list) | no_rebuild |
| R3 landed growth record names recruits (planted refit at the kill) | no_rebuild |
| B convergence: kill, restore, adopt, one more refit; prototypes, ids, output width and grower (buffer, categories, units, W digest) equal the unkilled twin's | no_rebuild |
| R1 under (c'): construction appends nothing (0 lake bytes); only prototypes, boot line and grower (adopted tail) move | rebuild_writes (an extra row) |
| R2 planted mismatch refused by name, boot goes on | no_id_check |
| J vision recruits re-added | no_rebuild |
| J unjournaled vision prototype refused by name | no_id_check |
| A's hole + B's drop-back (one scenario): adopt, flush r2_adopted; crash after an unjournaled rule change; next boot's R refuses, arm drops back, recruits reuse ids, flush -> that boot admits nothing on a carried proof, its record has no r2_adopted, a later boot neither; the reused-id tail is excluded and counted (the first tail stays proven by the next session's boot witness, P3 rule, its ids flushed) | no_drop (refusals never void the carried proof) |
| A rows kept across two more boots, boot line names the total; the proof is carried by two flushes and admits the tail | no_stale_line; no_carry (flush omits r2_adopted) |
| crash before the first flush: next boot re-proves the tail on its own rebuild | no_own (own rebuild is no proof) |
| older build round trip (a92ccd42 child with its _native): record comes back without r2_adopted and r2_cursor; next boot admits nothing, names the exclusion | trust_rows (every journaled session taken as proven) |
| A 14:38Z: after a drop the excluded tail appears in the boot line's running total (N > 0 at the dropping boot, not smaller at the next; in the drop-back scenario) | zero_stale (the line never counts) |
| J write-ahead | skip_write_ahead |
| older build refuses proto_recruit (git show a92ccd42) | new_reader (fails at the positive-control guard) |
Mutants that act on a flush (no_drop, no_carry, no_own, trust_rows) are applied to every boot of their red; the others
to the restore boot only. The older-build red skips where no a92ccd42 checkout with _native exists (R2PJ_OLD_SRC).
R2 regression after the build: tests/test_replay_hydration_instrument.py (86 incl. the 4 restart reds the (c) row broke)
and tests/test_r2_*.py, test_r3_structural_hydration, test_g0c_learner_persists, test_r1_static: all pass (cloud key).
Disclosed: reds written with the code; first mutant pass for no_drop/no_carry did not reach the flushing boots (the
harness injected mutants into restore boots only) and passed vacuously; fixed and rerun, both now red. The crash-before-
flush red first stopped in setup (a boot with no planted recruit never reached the guarded flush); it now plants one.

Rulings on c458b2dc (A 14:38Z CONFIRM, B 14:38Z CONFIRM):
- Exclusion (b) is retired as the default and stays the NAMED FALLBACK after a drop-back, an R refusal or an
  older-build round trip: rows kept and never deleted, the running total named on the boot line, at most buffer_cap
  transitions per drop. P4b leak finding (stale_proto): closed as "recovered by lineage proof" on the default path (B);
  the drop-back and older-build exclusions remain as this named fallback (A, B).
- Cause of the vacuous mutant runs: the harness applied every mutant to restore boots only, while no_drop and
  no_carry act on the flushing boots, so they never ran. Rule now in force: every mutant must reach the boot that
  admits (and, for lineage mutants, every boot that flushes); flush-acting mutants are listed in _EVERY_BOOT_MUTANTS.
- Found while building A's running-total red (fixed, same commit): the boot line counted only `stale_proto`, but a
  dropped tail whose ids lie beyond the restored arm is refused earlier as `vocab` (a lost recruit's id), so the
  dropping boot showed 0. The line now reads `stale_proto: N crashed-tail transitions excluded (S unproven, V beyond
  the arm; permanent, ...)` with N = S + V. Also found: in the (c) hole red and the first (c') drop-back red, the
  "reused ids" boot planted the same one-hots as the first crash, so it matched existing prototypes and recruited
  nothing new (the setup assert compared against the wrong start count and passed). That boot now plants shifted
  one-hots and the assert uses its own start count, so its recruits really reuse the dropped ids. A further finding,
  in the rule as it already stood: a crashed tail is also proven when the next session's boot witness (its
  `proto_boot`) holds the tail's ids, which is the record lineage the R2 P3 rule already used; (c') adds proof only
  where that witness is missing.

## r3: C+D code review of c458b2dc..4aebb03d, A+B scope ruling 15:00Z (build on PR 55, cloud key, same platform)

- M1 (C and D): a vision/audio refusal set the drop flag while the arm rebuilt exactly, so that boot admitted the arm's
  tail on its own rebuild, flushed no entry, and the next boot (under the P3 boot-witness rule) differed: buffers
  differed across two boots (measured: first boot 8 vocab refusals and an empty buffer, next boot 10 pairs).
  RULED (B, then A): the drop is PER STORE. Only an arm R refusal, an arm cursor absent/refused with rows, or an arm
  record refused at load sets it; the arm's own entry is carried whenever the arm rebuild was exact. Vision and audio
  have no grower admission: a refused vision/audio tail stays excluded by the J rule (left as flushed, the live cursor
  passes it, never re-added).
- Disjoint id spaces (A+B condition), cited from code: the grower's only feed is brain.py
  `self.grower.observe(res["percept"], int(res["unit"]))`, whose unit is autonomous_loop.py
  `unit, _grew = self.learner.observe(pat)` (the arm learner); its write-ahead sink `_record_percept` writes kind
  `percept`, which is the only kind `hydrate_transitions` reads. Vision and audio learners are separate GrowingLearner
  instances (`_vis_learner`, `_aud_learner`, brain.py W4a) whose ids are indexes into their own prototype lists,
  journaled only as `proto_recruit` rows by `_journal_recruit`. No counter is shared. Pinned by a static red.
- With the per-store scope, D's "own proof under the flag" case cannot occur: the flag means the arm did not rebuild (or
  dropped back), so there is no own entry and the restored arm count equals the record's. The interim strict code
  (skip own, pass the record's count) was removed as dead.
- Medium 2 (D): a record entry proves only if from <= to <= the record's arm cursor (the record took those rows; D's
  "after the cursor" read as at-or-before, since the record holds the tail) and 0 < n_protos <= the record's count. A bad
  entry is named on the boot line ("adopt proof failed: record entry ..."). L2 (C): from/to are coerced to int inside
  the check, so a malformed entry is named, never raising out of hydration.
- L1 (C): the boot line names the cause: "V beyond the restored arm" plus "; arm dropped back, lost-record rows
  included" when the arm dropped back.
- Low (D), pruning rule named, NOT built: an entry may be dropped at a flush once the lake holds a percept row of
  session to[0] + 1 whose proto_boot >= the entry's n_protos (the P3 boot witness then proves that tail forever).
  Until then the list grows by at most one entry per crashed-and-adopted boot; prove() is O(entries x percept rows) at
  boot only.
- Stale comment in hydrate_transitions fixed ("a lineage entry or this boot's exact rebuild").
- Restart ask: the new arm-record key `r2_adopted` goes on the one ordered live-restart ask beside proto_recruit.
New reds (tests/test_r2_proto_journal.py):
| Red | Mutant (fails the red) |
|---|---|
| arm exact + vision refused: arm tail admitted on both boots, buffer and excluded total equal, vision refusal named | strict_scope (any store voids) |
| mirror: arm refused + vision exact (J): arm tail excluded and counted on both boots, buffers equal, vision re-added | no_id_check |
| per-store hole: vision refuses, new vision recruits reuse its ids and flush; the old vision tail never returns; arm tail admitted on both boots and its entry carried | strict_scope |
| malformed or too-wide record entries (from > to, past the cursor, non-int) refused by name; hydration still runs | no_bounds |
| static: arm, vision and audio prototype ids are separate namespaces; only arm ids reach the grower | (static source pin) |

- Run note: m-mirror first passed vacuously (no_id_check reached restore boots only); no_id_check is now an every-boot mutant and m-mirror, m-r2, m-junj were rerun red (summary7). R2 regression rerun green after r3.
- C 15:36Z CONFIRM and D 15:36Z CONFIRM of 767e3fa1. D's write-side red added (in the drop-back red): the own entry's
  `from` is the first row after the previous record's arm cursor, its `to` the last row rebuilt, n_protos the rebuilt
  count. Mutant wide_own (entry starts at [0, 0]) turns it red (summary8). Prototype journal (c') is code-reviewed.
