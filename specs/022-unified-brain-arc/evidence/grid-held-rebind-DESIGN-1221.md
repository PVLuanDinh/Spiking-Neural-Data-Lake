# Held grid readers across a reservoir change (rebind) and sleep supersede marks -- DESIGN r0, 2026-12-21

Owner request (Luan, 2026-12-21 06:19Z, relayed in the build brief BRIEF-1221): build the owed items, all versions,
grounded in the 1221 research (research-owed-1221.md). Standing rules: nothing is chosen by fitting ARC or ARC-shaped
task scores (N-2); never forget (P4b): a held reader is never moved or deleted.

Builds on GD (grid-engine-route-DESIGN-1215.md r1, as built in its section 12). This design closes two of that
design's owed items (section 6):

- item 0: re-binding held readers across a reservoir change. It blocks live G3 growth for grid readers: any join or
  encoder swap changes the binding, so every held reader goes unbound (skipped by select and warm start, never
  deleted) and never forget would hold only on paper;
- item 5: sleep pruning or consolidating H (P4d "after a solve, sleep prunes and saves"), under never forget.

Not a pre-registration: this file is a design; it registers no run, seed or counted read. The A-level reads are
pre-registered by the exam thread's prereg on PR 106. (Added 2026-12-21, reviewer D on 3be1d7fc.)

## 1. What

A. Kept records carry their demos. Every reader record this build keeps gains two keys: `demos` (the demo pairs as
the canonical JSON lists `demo_digest` already hashes) and `rebound_from` (None for a reader kept from a task; the
original's index for a rebind). At restore, stored demos are checked as grids and against the record's
`demo_digest`; a record that fails is refused by name, like a sha mismatch: the rest of H loads and the record is
carried under `grid_readers.refused.*` (the existing path). A record without stored demos stays valid: PR 108's
records (written before demos were stored) and any `keep` given none. Select and warm start use it as before; it
CANNOT be rebound, and every rebind says so (`no_demos` in the report). (Lens fold M1, Dec 21, said plainly: "as
before" holds only on the binding it was kept under. Every PR 108 record lacks FEATURE_SCHEMA in its binding, so
since 1221 no answer reads it and no rebind can re-fit it: it can never be used again. It stays held and is counted
at `state()["grid_held_no_demos"]`.)

B. Rebind (item 0). `grid_answer.rebind(held, pool, binding, limit)`; on the Brain, `rebind_grid_held(limit=None)`,
on a deep copy of the reservoir (the live pool, its counters and fingerprint are untouched, as when answering).
Candidates, in index order: a reader kept from a task (`rebound_from` None) whose binding is not the current one,
with no rebind on the current binding (no record with `rebound_from` = it and this binding) and no unsolved
rebind logged for it on this binding. For each, up to `limit`:
1. its stored demos are checked (grids, digest); a failure is refused by name, nothing is taught or logged;
2. a NEW reader is taught from zero on the stored demos over the current pool: `_demo_rows`, `_teach_rows`, the
   path a fresh reader takes (section 3.1);
3. kept ONLY if it reproduces every stored demo cell: appended by `keep` with the original's digest and demos,
   start "zero", a leave-one-demo-out result as any kept reader, `rebound_from` = the original's index. The
   original record is never touched: it stays, byte-identical, bound to its old binding;
4. unsolved: nothing is kept; `{"reader": index, "binding": binding}` is appended to `rebind_unsolved`, so it is
   not retried on this binding (section 3.6).

C. Supersede (item 5). (Replaced by lens fold L1, Dec 21: the rebind now runs this SELECT first and logs a
covered task without teaching or keeping anything, so no new mark is made; marks already in a record are kept, read
and honoured by the rule below. Section "Lens folds (Dec 21)".) Right after a rebind is kept, one SELECT runs on its
stored demos over the live readers of the current binding (every one of them is earlier than it): the earliest that
reproduces every stored demo cell is recorded as `superseded[new] = by`. `HeldSet.bound` (what select and warm start
read) skips a marked reader, but only while its superseding reader is itself in that list (loaded, on this binding,
not skipped). Records stay; the marks are their own structure in the held-set record (`superseded`: [[index, by],
...]), written and restored with it. The head-exact flush rule is unchanged and keeps holding: a rebind only
appends, a mark touches no record.

D. When it runs. Night block: a persisted brain that holds a set runs `rebind_grid_held(REBIND_PER_SLEEP)` in its
own guarded block before the durable flushes (fault site `enter_grid_rebind`, counted like every sleep site), so
`_flush_grid_held` writes the same night what it kept. A persist=False brain's night never runs it (its night stays
as it was; such a brain is a test or scratch brain). On demand: `Brain.rebind_grid_held(limit=None)`. Never while
answering: `answer_grid_task` does not call it. A default brain holds no set, so it rebinds and writes nothing.

E. Record. Held-set schema `grid.held.v2` (two new set keys, `superseded` and `rebind_unsolved`, and two new reader
keys); `grid.held.v1` records are read as they are (no marks, no log, readers without demos). (Lens folds, Dec 21:
`grid.held.v3` adds the reader key `size_rule`, the set key `rebind_covered` and an unsolved entry's `teach`, `stop`
and `passes`; v2 and v1 records are read as they are.)
`state()["grid_held_rebind"]`: the last rebind's report (None until one ran).

## 2. Why (research)

- Re-fit on stored inputs (Q2). An echo-state readout is a linear map re-solved on the states the reservoir gives
  for stored inputs (Lukoševičius 2012, "A practical guide to applying echo state networks",
  doi 10.1007/978-3-642-35289-8_36); an incremental learner keeps exemplar INPUTS and recomputes its classifier from
  them after the feature map changes (Rebuffi et al. 2017, iCaRL, arXiv 1611.07725). Both store inputs, never
  features: features belong to one reservoir. Here the inputs are the demo grids: GridInputMap has no weights, so a
  grid fixes its frames on every pool. Small (a 6 x 6, 4-demo task is 288 cells, about 0.6 KB of JSON). The
  research note's minimal store per reader ("demo input frames and target colours ... and a reservoir version") is
  exactly demos plus the binding the record already has.
- Replay at sleep (Kumaran, Hassabis & McClelland 2016, complementary learning systems,
  doi 10.1016/j.tics.2016.05.004): stored episodes are replayed offline into the slow store; here, a held task's own
  demos are replayed onto the current reservoir.
- Library consolidation (Q4). DreamCoder's sleep keeps the library pieces that shorten the description of the solved
  corpus (Ellis et al. 2021, arXiv 2006.08381); "drop readers whose tasks another reader already covers". Never
  forget forbids the drop, so the mark takes the reader out of the ACTIVE set (select, warm start) and keeps its
  record. Q4's safety rule ("never delete a reader without first re-checking its stored demos against whatever
  replaces it") is the mark's only trigger: a select on those stored demos.

## 3. Choices and their grounds (all fixed here, before any run; none read off a task score)

3.1 Zero start, not the old beta. The old beta's rows are weights on the OLD pool's units. A changed binding says
those units' responses changed, not how: an encoder swap rewrites every input row and keeps n; a join adds a unit
and (coin on) re-points existing entries; a host change requantizes. With the shape matched (swap, host), the old
beta is a vector in an unrelated basis: as a start it is the SHAM control (grid-engine-route section 4: "a seeded
random beta of the same norm"), and section 4 keeps a single start on purpose (its Q1). So "old beta when the shape
matches" gates on the wrong property: the shape matches exactly where the coordinates are least related (a swap)
and fails where they are most related (a coin-free join keeps every old unit's inputs and adds one). Both cited
re-fits are memoryless in the old readout (ridge re-solve; iCaRL recomputes its means). Zero makes the rebind a
function of (stored demos, current pool) only: the rebound reader is byte-identical to what a fresh brain keeps
for that task on that pool (red RB2 pins it), and a sham set's rebind is not seeded by its random beta. What it
costs, named: a reader that was solvable only from a warm start may be unsolved from zero within MAX_PASSES; that
rebind keeps nothing and the original stays held, unbound (section 5).

3.2 Which readers a supersede check can mark. The wake loop keeps a reader only after SELECT, on exactly its
demos and its binding, found no live reader that reproduces them; every reader that could supersede it (earlier,
same binding) was in that select. So a kept reader cannot be superseded, and checking it again would repeat that
select. Redundancy enters H only through a re-fit that runs WITHOUT a select: the rebind (it re-fits each held
task by itself, from zero). So the check runs once per rebind, when it is kept, and needs no queue or progress
record. (A reader appended by a direct `keep` call, outside the loop, is never checked: no brain path does that.)

3.3 Direction. Earlier supersedes later, as select's tie rule already prefers earlier: on every stored task's
demos, select picks the same reader with or without the mark (the earlier one reproduces them and comes first).
What a mark changes: the later reader is no candidate for select on NEW tasks nor for warm start (it adds nothing
on the stored corpus, the MDL reading). Rebind order is index order (earliest solved first), so the rebound readers
keep their originals' relative order and the tie rule among them.

3.4 A mark never strands a task. A mark applies only while its superseding reader is in `bound`'s list: if that
reader is refused at restore (tampered), or skipped itself, the marked reader is live again. So every skipped
reader's demos are reproduced by a live reader, and the kept duplicate is a backup: never forget doing work.

3.5 Bound per sleep: REBIND_PER_SLEEP = 1 (a count argued from cost). One rebind is, function for function, the
grid work of one waking `answer_grid_task(carry=True)` that misses select: one percept per distinct demo frame
(`_demo_rows`), one zero-start teach of at most MAX_PASSES passes over the demo cells (`_teach_rows`), one
leave-one-demo-out (`_leave_one_out`, one refit per demo) and one select over the live readers (the supersede
check). The night block runs inside one `tick()` call (synchronous, under the caller's lock, "returns fast"); one
task solve is the only grid work unit the brain already performs inside one synchronous call. One rebind per
night keeps the night's added grid work inside that accepted unit; any K > 1 multiplies it with no engine quantity
to say by how much, and 0 never rebinds. The same count, for the same reason, as `posed_problem.CONSOLIDATE_PER_NIGHT
= 1` ("one install per night until a timing row sizes it"). For scale only (this host, seed-0 pool; not the reason):
a 6 x 6, 4-demo task reads 144 frames in about 22 ms, teaches in 2 passes in about 10 ms, and its LOO takes about
26 ms; a persisted scratch brain's first night took 4.3 s. Consequence, named: after one binding change, m held
originals need m nights by sleep alone; a caller that changes the reservoir (a G3 join step) can call
`rebind_grid_held()` itself and pay the cost (section 5).

3.6 An unsolved rebind is logged per binding and not retried there. The re-fit is deterministic in (stored demos,
pool), so a retry repeats the same passes to the same failure; and without the log a bounded sleep would retry the
first unsolvable reader every night and starve every reader after it. A refused rebind (demos fail their digest)
is not logged and costs no teach: it is reported every time, and is not counted against the limit.

3.7 Rebinds are rebound from their original. A rebound record is never itself a candidate; on a later binding
change the ORIGINAL is rebound again (one rebind per original per binding, `rebound_from` always names a reader
kept from a task, never a chain). If a rebound record is lost (refused at restore), its original is rebound again.

## 4. Reds (each a test that can fail; tests/test_grid_held_rebind.py)

- RB1 kept records store their demos: canonical lists equal to the demos, `demo_digest` of them equals the
  record's digest, `rebound_from` None; a held set round-trips through its record byte for byte; a record whose
  stored demos fail the digest is refused at restore by itself and the rest of H loads.
- RB2 rebind makes a reader usable again: a reader kept on pool A is unbound on pool B (a task on B is re-solved
  from zero); after `rebind` on B the same task is SELECTED (0 passes) with the rebound reader; the rebound record
  has binding B, `rebound_from` 0, the original's demos and digest, start "zero"; its beta is byte-identical to a
  fresh reader taught from zero on the stored demos over pool B (pins 3.1); the original record is byte-identical.
- RB3 not rebound again: a second rebind on the same binding adds nothing and reads no frame.
- RB4 refuses stored demos that fail their digest (tampered in memory): refused by name, nothing kept, nothing
  logged.
- RB5 no demos: a reader kept with no demos and a `grid.held.v1` record (no demo keys) stay valid (selected on
  their own pool) and are reported `no_demos`, never rebound.
- RB6 unsolvable keeps nothing: stored demos with grid-engine-route E3's bottleneck (a one-row grid whose cells 1
  and 7 read one frame and are taught 2 and 3; planted by hand, since answering never keeps such a reader): the
  rebind is unsolved, nothing is kept, and the log names it with `stop` "conflict", `passes` 0 and the teach key (no
  frame read); a second call does not retry it (no frame read); another binding is tried. (Reworded by lens A L3,
  Dec 21: r0 said "a pool whose encoder is zero", which the test never built.)
- RB7 bounded and in index order: with two originals and limit 1, one call rebinds the earlier one and reports 1
  pending, the next call the other.
- RB8 supersede marks: a task kept on B by the wake loop, then its original rebound on B: the rebind is marked
  superseded by the earlier reader; `bound` lists only the earlier one; select picks it; every record is still
  there, the earlier records byte-identical. (Lens fold L1, Dec 21: the rebind selects first, so the task is logged
  covered by the wake loop's reader, no teach runs and no record or mark is added; a second rebind adds nothing
  while that reader is live; select picks it.)
- RB9 select and warm start skip a superseded reader (a mark set by hand on a two-reader set): the task the
  marked reader solves is no longer selected with it, and warm start no longer starts from it; held count unchanged.
- RB10 a mark is inert when its superseding reader is missing: tamper that reader's beta, restore: it is refused
  (carried as it was), the mark survives in the record, and the marked reader is live and selected.
- RB11 Brain on demand (persist=False): after `brain.reservoir` changes, answering with carry never rebinds (no
  record gains `rebound_from`); `rebind_grid_held()` then rebinds, the next carry answer selects the rebound
  reader (the binding the rebind used is the one answering uses), the live reservoir is untouched, the report is
  in `state()`.
- RB12 the night block of a persist=False brain does not rebind (held set unchanged, no report).
- RB13 lake (child processes, scratch NORD_HOME, SNDL_LIVE_HOME_GUARD=1): a persisted brain's night rebinds
  exactly REBIND_PER_SLEEP reader (one pending), marks a rebind its earlier reader covers, and close writes demos,
  `rebound_from`, the mark and the record; a new process restores them exactly (the restored record equals the
  lake's, key for key; note None), selects the earlier reader, its night rebinds the pending one and the flush passes
  the head-exact rule; a third night has nothing to do and the lake is unchanged. A default persisted brain's night
  leaves it holding no set and its night and close write no grid record.
- Fault site: `enter_grid_rebind` is counted, named and never raised (tests/test_sleep_fault_report.py, the
  site list there gains it: an intended change).

## 5. What it does not do (named limits)

- No feature-map alignment (Shen et al. 2020, arXiv 2003.11942; Lenc & Vedaldi 2015, arXiv 1411.5908: one map moves
  every reader at once) and no distillation (Li & Hoiem 2016, arXiv 1606.09282): both need the old pool's phi on
  probe frames, so the old pool kept or rebuilt. Rebind cost grows with the number of originals; a reservoir that
  changes more often than once per m nights cannot be kept rebound by sleep alone. Owed, with live G3: a join step
  calls `rebind_grid_held()` itself, or alignment is built.
- No small-drift tracking (Rule & O'Leary 2022, doi 10.1073/pnas.2106692119): a re-fit replaces nothing; it adds.
- Zero start: a task solvable only from a warm start may stay unbound on the new pool (logged; the record stays).
- An unsolved rebind is not retried on that binding even if the teach rule later changes (P4d budget, research
  Q1/Q3): the log entry names no rule version. Owed with that change. (Closed by lens fold H2, Dec 21: an entry
  carries the teach key and counts only under the current one.)
- Marks are judged on stored demos only: a marked reader that would have answered some future task its
  superseding reader cannot is out of select for it (MDL on the observed corpus, Ellis 2021).
- Storage: demos add their JSON to each record, a rebind adds a whole record (about 20 KB of hex at n = 256), and a
  mark frees nothing. The growth debt (grid-engine-route section 3) stands; nothing is pruned from the lake.
- `unbound` in an answer still counts an original whose rebind exists (it is unbound; the rebind is what is read).
- A restored held set has no `sham_seed` (as before): a rebind on a restored SHAM set keeps real readers.
- Nothing runs on the live brain: a default brain holds no set, so its night and close write no grid record; the
  first live grid record is still Luan's separate yes (grid-engine-route E8).
- Touches no brainstem file, no frozen prereg, no POLICIES text, no `_features` / `teach` / `answer_shape`.
  (Corrected by lens B L7, Dec 21: as merged and folded the rebind reads the teach loop (`_teach_rows` gains a
  `plateau` switch, off for a rebind and its leave-one-demo-out), the map check (`_refuted`) and the size rules
  (`_shape_rules`, `size_rule` through `_stored_rule`); `brain.py` gains `state()` keys, `_grid_held_pending` and the
  flush's mark and log checks. Still no brainstem file, frozen prereg or POLICIES text, and `_features` and
  `answer_shape` are untouched by this design.)

## 6. As built (r0, 2026-12-21, branch grid-b-held-1221 on cc10dd56)

Built as written above; nothing run on the live brain (scratch homes only).

- `readout/grid_answer.py`: `HELD_SCHEMA` v2 (v1 read), `_READER_KEYS` (+ `demos`, `rebound_from`; the v1 key set
  stays valid), `_canon` (the one canonical form `demo_digest` hashes and a record stores), `_stored_demos`,
  `HeldSet.superseded` / `rebind_unsolved` (record, restore, validation of their shapes), `HeldSet.bound` (the
  inert-mark rule), `HeldSet.keep(..., demos, rebound_from)` (refuses demos that do not hash to the digest),
  `REBIND_PER_SLEEP`, `rebind`; `_solve` changed in one line (its KEEP passes the demos); the module self-check
  gains a computed verdict (a reader kept on pool 0, rebound on pool 1, selected there).
- `engine/brain.py`: the night block's guarded rebind before the durable flushes (fault site `enter_grid_rebind`
  in `SLEEP_FAULT_SITES`), `Brain.rebind_grid_held`, `Brain._grid_binding` (answering and rebinding read one
  binding; `answer_grid_task` now calls it, same value as before), `state()["grid_held_rebind"]`.
  `_flush_grid_held` and `_restore_grid_held` are unchanged but for the report's initial None: the head-exact rule
  holds because a rebind only appends and a mark touches no record.
- `instruments/ci1_store_audit.py`: the grid_readers row's text names the rebind (disposition unchanged).
- Tests: `tests/test_grid_held_rebind.py` (14 reds, RB1-RB13 plus the record round trip);
  `tests/test_sleep_fault_report.py` gains the new site in its site list and a plant for it (an intended change:
  the site list is that test's pin). The 41 existing grid tests pass unchanged.

Planted faults (each applied alone, its reds run, then restored):

| Plant | Red(s) that went red |
|---|---|
| P1 warm start from the old beta when the shape matches | RB2 (beta no longer equals the fresh reader's) |
| P2 the rebind moves the original record (binding rewritten) | RB2 (original not byte-identical) |
| P3 no digest check on stored demos | RB4, RB1 (restore keeps the tampered record) |
| P4 an unsolved rebind is kept | RB6 |
| P5 no already-rebound / unsolved-log check | RB3, RB6 |
| P6 `bound` ignores marks | RB8, RB9 |
| P7 supersede removes the record | RB8 |
| P8 restore drops the marks | record round trip, RB10, RB13 (lake) |
| P9 the night block rebinds without persist | RB12 |
| P10 no bound per call | RB7, RB13 (two rebinds in one night) |
| P11 a mark applies with its superseder missing | RB10 |
| P13 the night rebind is not guarded (only ImportError caught) | sleep-fault red for `enter_grid_rebind` |
| P14 the rebind binds to another binding than answering (no `n`, not JSON-plain) | RB11 |
| P15 the rebind runs on the live reservoir | RB11 |
| P12b the night hook makes a default brain hold a set | RB13 (default part) |

P12 (the flush's "nothing held, nothing restored" guard planted out, alone) stayed GREEN, and that is right: a
default brain's set is None, so the flush returns at its second guard; the realistic regression is the night hook
creating a set on a default brain, so the red was strengthened to assert the set stays None (P12b, red).

Found while designing, stated for the next row: a reader the wake loop keeps can never be superseded (section
3.2), so a general bounded consolidation pass over H would only re-run selects that already failed; redundancy in H
comes from rebinds, and the check sits there.
If the reading changes what a reader reads (another feature width, research Q1), `Brain._grid_binding` must name
the reading too: then every old reader is unbound and this rebind re-fits it from its stored demos; without it, a
held reader of the old width would be "bound" and select would read it against features of another width.

## Lens folds (Dec 21)

Two reviewer lenses (A: the design, B: the code) confirmed this design with changes; all are folded on branch
claude/project-thread-ajo5rg (code and reds in 7fde0b84; this text in the commit after it). The record is
`grid.held.v3`: a reader record gains `size_rule`; the set gains `rebind_covered`; an unsolved entry gains `teach`,
`stop` and `passes`. v2 and v1 records are read as they are.

Lens A:

- H2, teach to solved or the cap. A rebind's teach has no plateau stop (`_teach_rows(..., plateau=False)`); waking
  answers keep PATIENCE (ruling 2). Ground: the plateau's disclosed cost (grid-reading section 3: two-flat-pass swaps
  stop one pass short of a solve) is paid once by a waking answer, whose task stays open, but a rebind's unsolved
  stop strands a task the brain already solved on its own binding for good (logged, not retried there); the run is
  one bounded re-fit per sleep, and MAX_PASSES still caps it. An unsolved entry records `stop` and `passes` and the
  teach key `teach` = {features: FEATURE_SCHEMA, patience: PATIENCE, max_passes: MAX_PASSES, size_rules:
  SIZE_RULES_VERSION}. It counts (the task is not retried on that binding) only under the current key, so a change of
  any of the four retries it; a v2 entry (no key) is retried once. This closes section 5's "not retried even if the
  teach rule later changes". PATIENCE rides in the key as the lens set it, though a rebind's teach no longer reads it:
  a change of it costs one retry per logged task, never a missed one. Reds: rb16 (the toy read's recolour task 6:
  answered, it stops on the plateau at pass 4, short 1; rebound, it solves at pass 5), rb17 (MAX_PASSES 3: logged
  with stop "cap", passes 3 and the key; not retried under that key, no frame read; retried once the cap is 40 again;
  a v2 entry retried), RB6 (the conflict entry).
- M1, said plainly. A record with no stored demos is never rebound. PR 108's records are such records, and their
  bindings lack FEATURE_SCHEMA, so no answer reads them either: they can never be used again. They stay held (P4b)
  and are counted at `state()["grid_held_no_demos"]` (rb22 plants a v1 record on a brain: held 1, no demos 1,
  pending 0; an answer counts it unbound; a rebind reports it in `no_demos`). Section 1 A says so in place. The live
  lake holds none (E8).
- M2 (with lens B M1), the size rule rides with the record. `keep(..., rule)` stores the label (`"scale_up 2x3"`;
  None for records kept before). The rebind reads it back inside the refusal path (`_stored_rule`: the rule of
  SIZE_RULES with that label, a and b off stored demo 1, that gives every stored demo its shape; no label:
  `size_rule(demos)`): a label not in the list, or stored demos no rule fits, is refused (`report["refused"]`, no
  teach, no log, not counted against the limit, never raised). The rule list is not in the binding: a list change
  would unbind every held reader, the ones whose rule did not change too; it rides in the teach key only. Reds: rb14
  (below), rb21 (an unknown label refused by name while the next task is rebound; stored demos no rule fits refused
  with v1's text, no frame read).
- L1, select first. Before teaching, the rebind runs one SELECT on the stored demos (through their rule's map) over
  the live readers of the binding: `bound`'s list, plus every rebind kept earlier in the same call. One that
  reproduces every stored demo cell covers the task: `{"reader", "binding", "by"}` is appended to
  `rebind_covered`, `[task, by]` is reported, and nothing is taught or kept. This is the check section 1 C ran after
  keeping, moved before the teach (the wake loop's own order: select, refine, keep). It saves the teach, the
  leave-one-demo-out and a whole record (about 20 KB at n = 256) per covered task. A covered entry counts only while
  its covering reader is live: with that reader refused at restore or itself left out, the task is a candidate again
  (section 3.4's never-strand rule, kept for the log). No new mark is made. Marks in records written before are kept,
  read and honoured by `bound`, and RB9 and RB10 now set theirs by hand. Reds: RB8 (reworded in place), rb15, rb18,
  RB13 (lake: the night logs 0 covered by 2 and leaves 1 pending; restored, 2 is selected and 1 is rebound).
- L3 (doc). RB6's description now names its fixture, the bottleneck (reworded in place).
- Ruling 3. REBIND_PER_SLEEP = 1 stays (section 3.5). A step that changes the reservoir (a G3 join, an encoder swap)
  must call `Brain.rebind_grid_held(None)` itself: the method's docstring and the comment at REBIND_PER_SLEEP say so.
  No G3 code is touched or wired here. `state()["grid_held_pending"]` counts the tasks a rebind on the current
  binding still owes (`rebind_pending`: no frame read, no teach; refused and demo-less tasks left out). Reds: rb22
  (2 owed after a reservoir change, 1 after `rebind_grid_held(1)`, 0 after `rebind_grid_held()`), RB7.
- Ruling 4. A rebind keeps its leave-one-demo-out; each refit runs the teach that made the reader (from zero,
  `plateau=False`). Red: rb16 (`loo` {"exact": 0, "of": 5}).

Lens B:

- H1. The lens's red, as given: rb14 (a scale_up 2x3 task whose two demos have two input shapes, kept on pool A, is
  rebound on B through its stored rule and selected there; the rebound beta is byte-identical to a fresh teach through
  `size_rule` on B; both records say "scale_up 2x3"). Its variant through the map, rb15: the wake loop keeps the same
  task on B, and the rebind logs it covered (through the identity map reader 1 would not reproduce the demos).
- L1. One helper, `_held_binding(binding)` = the binding plus FEATURE_SCHEMA, read by answering, `rebind` and
  `rebind_pending`.
- L2. The flush's never-forget rule covers the marks and logs too: beside the head-exact reader rule, the restored
  marks must be a subset of the held set's (as (index, by) pairs) and each restored log a prefix of its log; else the
  flush writes nothing and counts a failure. Red: rb23 (child processes, scratch NORD_HOME, SNDL_LIVE_HOME_GUARD=1:
  a dropped mark, a dropped unsolved entry and a rewritten covered entry are each refused; an appended entry
  flushes).
- L3. A malformed mark or log entry is refused by itself, carried as `{"entry": its list, "value": it}` beside the
  refused readers (so `_flush_grid_held` keeps it under `grid_readers.refused.*`), and the restore note counts it;
  the rest of the set loads. Well formed: a mark is two ints [index, by], by < index, one per reader; a log entry has
  one of its list's key sets, int `reader` / `passes` / `by`, a dict `binding` / `teach`, a str `stop`. A set whose own
  lists are not lists is still refused whole. Red: the record round trip.
- L4. When an original is refused at restore, its earliest loaded rebound record (same demos and digest) is the
  task's record and a rebind candidate; the new record still names the original in `rebound_from`, one rebind per
  task per binding (rb19). This extends section 3.7 ("if a rebound record is lost, its original is rebound again")
  to the other direction.
- L5. A record on the binding whose width is not the width the binding reads is refused by `_reader_from(rec,
  width)` with GridRefused and counted unbound by `bound`. Before, select read a 4-wide beta against 321-wide
  features and raised a RuntimeError inside answering and rebinding (rb20).
- L7. Docstrings: `Brain.answer_grid_task` (size_rule, stop, short, the arms), `Brain.rebind_grid_held` (covered,
  solved or the cap, ruling 3), `rebind`, `HeldSet`. Section 5's scope bullet is corrected in place.
- L8 is the size design's (one size rule per task).

Plants (each applied alone to the folded code, its reds run, the file restored; every one turned its reds red):

| plant | red(s) |
|---|---|
| the rebind reads every task through the identity map | rb14, rb15 |
| no select-first in the rebind | RB8, rb15, rb18 |
| the rebind's teach stops on the plateau | rb16, rb17 |
| unsolved entries count under any teach rule | rb17 |
| unsolved entries without stop and passes | RB6, rb17 |
| a covered entry counts with its covering reader missing | rb18 |
| only originals are rebind candidates (no L4 fallback) | rb19 |
| `bound` reads a record of another width | rb20 |
| the stored rule read outside the refusal path | rb21 |
| the stored label ignored (the rule recomputed) | rb21 |
| `state()` pending not computed (0) | rb22 |
| readers without demos not counted | rb22 |
| a malformed entry refuses the whole set | the record round trip |
| the rebind binds without the feature schema | RB2, RB11 |
| a rebind keeps no leave-one-demo-out | rb16 |
| the flush checks only the reader head | rb23 |

Named limits of the folds: (1) no mark is made any more, so RB9 and RB10 read hand-set marks, as records written
before the fold may hold them. (2) The plateau switch inside a rebind's leave-one-demo-out is fixed by the argument
(a refit runs the teach that made the reader), not pinned: on rb16's fixture the refits score 0 of 5 with or without
it. (3) `state()["grid_held_pending"]` is computed at every `state()` call: one `_reader_from` (a hex decode and a
sha256) per record on the binding, no frame read; it grows with H. (4) A covered task whose covering reader goes
missing is retried and logged again, so `rebind_covered` can hold two entries for one task on one binding; both are
kept (never forget). (5) Ruling 3's join call is documented, not wired: G3 is not built here.

## Lens folds 2 (Dec 21)

A reviewer lens read the merged views build with the Dec 21 folds and confirmed them with changes; all are folded on
branch grid-e-fold2-1221 (from 21d8ed41). The one that belongs to this design:

- M2, plant PB: a rebind kept earlier in the same call must join the live readers (lens fold L1's "plus every rebind
  kept earlier in the same call"). The lens planted "a rebind kept in this call does not join `live`" and every red
  stayed green: no fixture held one task under two originals. New red rb24: the wake loop keeps one task on two old
  bindings (originals 0 and 1, one set of demos); a rebind on a new binding rebinds 0 as record 2, and 2 covers 1 in
  the same call: report rebound [[0, 2]], covered [[1, 2]], three records, one covered entry {reader 1, by 2}, so the
  task is not rebound twice. It passed on the merged code (a guard: the build already did this); the plant turns it
  red (rebound [[0, 2], [1, 3]], covered []).
- Not changed, said for the reader of grid-reading's lens folds 2 (M1, the conflict stop now teaches for the answer):
  a rebind on stored demos that refute their map still stops "conflict" at 0 passes with no frame read (RB6
  unchanged). M1 teaches a refuted reader because it answers the tests; a rebind answers nothing and keeps only a
  reader that reproduces every stored demo cell, which the proof rules out, so a teach there would buy nothing.

Plant (applied alone in memory to the folded code, the five grid test files run without the slow lake reds, and the
module self-check run): PB, rb24 red (alone; the self-check stayed green: its rebind has one original).

## Review folds (Dec 21, reviewer D + exam ruling)

Two sets of review asks on PR 108 at d5e7d724, adopted as the reviewers' recommendations and folded on branch
claude/project-thread-ajo5rg (code, reds and this text in one commit): reviewer D's static review of d5e7d724 (one
blocker, three asks), and the exam thread's ruling on the re-cut design's sections 20-21 (PR 106; both lenses
confirmed): a rebind counts as N-5 upkeep only for held records stamped with their source from a scored stream. The
record is `grid.held.v4`: a reader record gains `source`; v3, v2 and v1 records load as they are, their readers
unstamped (no `source` key, read as None), and nothing rewrites them.

The nightly rebind, said here as asked: it teaches held readers from their stored demos outside any sitting (the
night block of a persisted brain, or `rebind_grid_held` called by hand; never `answer_grid_task`, red rb28). It is
N-5 upkeep only for records stamped from the scored stream (E3 below); every other record stays held, untaught and
reported. The CLEAN arm's brain holds no set (persist=False restores none, carry=False keeps none), so it never
rebinds.

Reviewer D:

- D1 (blocker), the G6 census. The census's discovery pass (`instruments/eligible_circuit_census.py`) found three
  Brain sites with no disposition (none on main), so
  `tests/test_eligible_circuit_census.py::test_every_discovered_handle_is_disposed_on_the_real_tree` failed, with
  four other census reds that read the same tree: `self._grid_held = HeldSet()` (answer_grid_task),
  `self._grid_held_note = self._restore_grid_held()` (`__init__`) and `self._grid_held_restored_logs =
  copy.deepcopy(...)` (`_restore_grid_held`). The census's rule, in reviewer D's words: a new learned population is
  either eligible and judged (a Record with a reachable red) or out, on the named dated list (`EXCLUDED`) with its
  reason. Each site now has an `EXCLUDED` row, in the file's own conventions:
  - `Brain._grid_held` (superseded the same day by "Review folds 2" below: a Record, REQUIRED_UNMAPPED, as its
    premise that no sleep process touches the set was wrong): OUT, dated 2026-12-21, on map section 4's retention
    exclusion, which #1038 keeps ("preserve existing safety/anatomy/validation/retention exclusions"). (1) The set
    is learned, but every record in it is a
    retention record: a readout beta written once, at keep, on a reservoir copy, and never moved or deleted (P4b);
    the flush refuses any set whose head is not exactly the restored records, so a mask that pruned or refined a held
    reader could never be written. That is the census's own wording for what is not a mask element ("immutable
    teaching/validation/future/retention records ... are not mask elements, though they are still brain state that
    must reconcile"), the rule `Brain.buffer` is under; the set reconciles through ci1_store_audit's
    grid_readers.json row. (2) It is outside the active network the arm masks: no wake tick, sleep pruner or G6
    circuit reads or writes it; only the grid methods do (`answer_grid_task` and `rebind_grid_held`, each on a deep
    copy of the reservoir; the night block's guarded call to the rebind, which only appends; `state()`'s counts,
    `_grid_held_pending`, and the restore and flush pair). "Eligible and judged" needs a red in which masking the set
    moves an outcome a G6 circuit drives; nothing a G6 circuit drives reads it, so no such red is reachable, and OUT
    is what the rules leave. The premise is pinned by rb31 (an AST read of src: the functions that name `_grid_held`
    are exactly those seven brain.py methods, so a new toucher anywhere is red until the row is revisited), and the
    row names what ends it: a rule that moves a kept reader in place, or a sleep mask proposed over the set, owes a
    Record.
  - `Brain._grid_held_note`: OUT, the restore note `state()` shows (a reading), the rule `_reservoir_restore_note` is
    under.
  - `Brain._grid_held_restored_logs`: OUT, NON_POPULATION integrity bookkeeping (the restored logs the flush checks,
    lens B L2), as the checkpoint integrity rows are.
  The census test passes by name, with the four others; `python -m snn_data_lake.instruments.eligible_circuit_census`
  is green. Named limit: the discovery pass does not see tuple targets, so the set's second construction site
  (`self._grid_held, refused = HeldSet.from_record(rec)` in `_restore_grid_held`) is named in the row, not found.
- D2, N-2 for the grid pins (re-cut section 20). The statement is grid-reading-DESIGN-1221.md section 4, "N-2
  statement for the grid pins" (PATIENCE 2, MAX_PASSES 40 and SIZE_RULES, one engine line each, their provenance, and
  the toy-traced changes said plainly), and for SIZE_RULES also grid-size-DESIGN-1221.md section 6. In short: fixed
  by design reasoning (designer priors from engine properties and cited research), chosen by no toy, A-level or ARC
  read, and not moved since. A toy did prompt the reading move (grid-io's "recolour v+3 mod 10" gap), the frame arm
  and the credit rule (added after the toy rows, both stricter) and red rb16 (built from the toy read's recolour task
  6); the prereg's toy trace (A0/A1 section 18) names nothing else.
- D3, the first live-lake write (E8) is refused in code. `Brain.answer_grid_task(carry=True)` on a brain that
  persists to the live home raises GridRefused "REFUSED: GRID_CARRY_LIVE: ..." before it reads, teaches, makes or
  keeps anything, so its night and close write no grid record. The reading is the brain's one, the shared guard
  (`Brain._g9_on_live_home`: False on a brain that does not persist; else substrate/home.py `assert_not_live_home` on
  the brain's home, against the default live home and the OS profile's, fail-closed: an error reads as live), so
  persist=False brains and scratch homes (NORD_HOME=tmp, SNDL_LIVE_HOME_GUARD=1) are unchanged. No flag, environment
  variable or earlier approval lifts it: the first live grid record stays Luan's own yes. Reds: rb29 (the reading
  planted live: refused, no set made, an existing set byte-identical, carry off still answers) and rb30 (child
  processes: a scratch home planted as the live home only around the call, read through the shared guard end to end:
  refused, no set, its close writes no grid record; the same call on a scratch home keeps and writes the stamped
  record). `tests/test_g9live_apply.py`'s census of live-home readers gains the site (10 call sites, was 9) and its
  refusal's covering red, rb29: an intended change, that census is the test's pin.
- D4, timeouts. Every `subprocess.run` in tests/test_grid_engine_route.py (1), tests/test_grid_held_rebind.py (3) and
  tests/test_grid_augment.py (1) passes `timeout=SUBPROCESS_TIMEOUT`, 900 s: the repo's most-used bound (9 sites,
  tests/test_p4b_restart_restore.py among them). A hung child fails its red instead of hanging the run.

Exam ruling (re-cut sections 20-21):

- E1, the stamp. `Brain.answer_grid_task(carry=True)` requires `source`: a dict with exactly the keys stream, level,
  seed and sitting (sitting = the sitting or its ledger row id), JSON-plain; anything else is refused (GridRefused)
  before anything is read. The module's `answer_grid_task(held=..., source=...)` passes it to `keep`, which stores a
  JSON copy (the caller's dict moving later moves no record), and a rebind's record copies its original's stamp. Held
  schema v4; older records load unstamped (None); a record whose stamp is not those keys is refused at restore by
  itself (carried under `grid_readers.refused.*`, as a sha mismatch is). The module keeps `source=None` (unstamped)
  open to direct callers: the stamp is required where carry is offered, on the Brain. Red: rb25.
- E2, carry refuses any task whose stream is not exactly "scored" (N-5 (b)): GridRefused before anything is read;
  nothing taught or kept, the held set byte-identical, no frame counted. The rule is carry's, on the Brain: a direct
  module caller may keep a record stamped from another stream, and it is held and never rebound (E3). Red: rb26 (E4).
- E3, the rebind skips and reports. A held task whose record is unstamped, or stamped from another stream, is skipped
  in `_rebind_work` after the refusal and demo checks: reported in `report["unstamped"]` (record indexes) on every
  call, never taught, logged or deleted, and left out of `rebind_pending`, so `state()["grid_held_pending"]` counts
  only what a rebind owes. Red: rb27. The module self-check's rebind verdict now keeps one stamped and one unstamped
  reader and requires the second skipped.
- E4, red: a "dev" draw is never carried (rb26: "dev", "Dev", "scored " and four other values, None among them,
  augment off and on, on a held task and on a new one; no set is made when none existed, and an existing set stays
  byte-identical).
- E5, red: a sitting reports pending sets and never rebinds (rb28: after a reservoir change `state()` reports 2
  pending before and after each of three carried answers; no record gains `rebound_from`, no covered or unsolved
  entry is logged, no rebind report appears and no reservoir tick runs; `rebind_grid_held()` afterwards, outside the
  sitting, covers both). Pending is reported at `state()["grid_held_pending"]`, not in the result dict.
- `tools/arc_score.py` is unchanged: it calls carry=False only.

Updated on purpose (the ruling changes carry's contract): every Brain `carry=True` call in the grid tests passes a
scored toy stamp (RB11, RB12, RB13's child, rb22; grid-engine-route E6 and the child of its two lake reds;
grid-reading D4; grid-augment L1), and tests/test_grid_held_rebind.py's helpers (`_run`, `_planted`) stamp what they
keep the same way, so the rebind reds RB2-rb24 still rebind stamped records; RB1 and the record round trip read
schema v4 and the stamp; RB2's report gains `unstamped` and its rebound record carries the original's stamp; RB13's
lake reads v4 and the stamp after a restore; `tests/test_g9live_apply.py`'s live-reader census (D3).

New reds (tests/test_grid_held_rebind.py): rb25-rb31 (rb30 slow, pool). Before the build rb25-rb29 failed (TypeError:
no `source` keyword); rb31 passed (a guard: its premise already held; plant D1c turns it red); the census test failed
on d5e7d724 with the three sites.

Plants (each applied alone to the folded tree by a harness that restored the file byte for byte, sha256-checked; each
ran the panel RB1, RB2, rb25-rb29, rb31, the census test and the live-reader census, rb30 with the E8 plants, and the
module self-check with the grid_answer.py plants; on the unplanted tree all eleven pass and the self-check is green):

| plant | red(s) |
|---|---|
| D1a the census row for `Brain._grid_held` dropped | the census test, rb31 |
| D1b the census row for `Brain._grid_held_restored_logs` dropped | the census test |
| D1c the wake tick reads the held set | rb31 |
| E1a the Brain's carry reads the stream with no stamp check | rb25 |
| E1b `keep` stores no stamp | RB1, RB2, rb25, rb27, rb28, self-check |
| E1c the stamp is the caller's dict (no copy) | rb25 |
| E1d a stamp the lake cannot write is not refused by name | rb25 |
| E1e a rebind does not copy its original's stamp | RB2, rb25, self-check |
| E1f a v3 set is not read | rb25 |
| E1g a malformed stamp on a record is not refused at restore | rb25 |
| E2a carry keeps any stream (no scored check) | rb26 |
| E2b the stream read loosely (case, spaces) | rb26 |
| E3a the rebind ignores stamps | rb27, self-check |
| E3b any stamp counts (a dev record is rebound) | rb27 |
| E3c unstamped records skipped but not reported | rb27, self-check |
| E5 answering with carry rebinds first | rb28 |
| E8a no live-home check | rb29, rb30, the live-reader census |
| E8b a held set is made before the live-home check | rb25, rb26, rb29 |
| E8c the live check reads persist only | rb29, rb30 (the scratch home refused too), the live-reader census |

Run on the folded tree: the files the review named (tests/test_grid_*.py, test_sleep_fault_report,
test_ci1_store_audit, test_instrument_guard, test_eligible_circuit_census, test_live_home_default_deny,
test_home_guard, test_reservoir_restart, test_p4b_restart_restore) with tests/test_g9live_apply.py and
tests/test_g10_alpha_fill.py: 341 passed and 5 skipped (test_home_guard's five, as on d5e7d724) with -n 4, --dist
loadgroup and -m "not timing and not pool", then the 33 pool and timing ones serially, 33 passed
(tests/test_grid_held_rebind.py: 32 of 32). Every gate of the brief is green: ruff check, ruff format --check src
tests tools, gradient_claim_gate, dormancy_gate and import_manifest (each --assert), p4c_ratchet, red_reachability
and doc_command_guard (--assert), citation_guard, the grid_answer self-check and the census self-check.

Not folded, or folded with a limit, said plainly:
1. The stamp is the caller's claim. `_stamp` checks the keys and that the values are JSON-plain, not that the stream,
   level, seed or sitting are true: a caller that labels a dev draw "scored" is carried. Making the claim true is the
   runner's (R3 draws from the scored stream and owns the ledger row); the red holds for a draw labelled as what it
   is.
2. Answering still reads unstamped held records: select and warm start read every bound record, stamped or not (the
   ruling gates what a rebind restores). Through the Brain's carry every record kept from now on is stamped "scored";
   an unstamped record is an older one (scratch homes only: the live lake holds none) or one a direct module caller
   kept. A CARRIED sitting that restored a set holding one would carry from it: for the runner to refuse, or for a
   further ruling (select skips them); not built, not asked.
3. The night rebind is not separately refused on the live home: the live lake holds no set (carry is refused there,
   and nothing else keeps a grid reader), so a live brain's night has nothing to rebind.
4. Pending is reported in `state()`, not in the result dict (E5 allows either). The CARRIED label "rebound (no
   plateau)" (re-cut section 21) is the runner's to print: a select hit says "selected i", and record i's
   `rebound_from` says whether it is a rebind; no result key was added.
5. rb31 is a static read: a toucher that reaches the set through an alias passed elsewhere, or a getattr by string,
   is not seen.
6. The interface pin moves: `readout/grid_answer.py`'s blob and `getsource(Brain.answer_grid_task)` both change here
   (blob dd9838b4a409b59a7e3c723438707fe3e9ed5d28 to 482274636a524828c66ecf78b6eae4f755a4262e; sha256 of the
   getsource d257fa1d8384f3d2a9e7c1b883f35d5230efcd9a7b8126e3f9a716149bb48d8b to
   a4c31023144e0a26b7b71d51dee4c7eff5fb9affc4d86ddbaf11e39cb7b99154), so the A0/A1 prereg's section 17 pin must be
   re-pinned by the exam thread before any counted read.

## Review folds 2 (Dec 21, reviewer D on 3be1d7fc)

claude/project-thread-ajo5rg on 3be1d7fc (code, reds and this text in one commit). Reviewer D's read of 3be1d7fc,
adopted, asks two small changes.

- F1, the census holds the set as a Record. D1 above put `Brain._grid_held` on `EXCLUDED` under map section 4's
  retention exclusion, on the premise that no sleep process touches the set. That premise is wrong: the night block
  (`_enter_sleep`) calls `rebind_grid_held(REBIND_PER_SLEEP)`, which writes new learned readers at sleep, and a kept
  superseded mark changes which reader answers (`HeldSet.bound`). Each record's beta is a readout learned by the delta
  rule (`GridReader` delegates to `OnlineReadout.learn`), and the nearest precedents are eligible Records:
  `Brain.neuro.online_readout` and the posed actors' Part D readout neurons (`Brain._g9_actors`), both
  REQUIRED_UNMAPPED. So `Brain._grid_held` is now a Record, REQUIRED_UNMAPPED, in the online_readout form: storage =
  the kept betas (`HeldSet.readers`, cited at grid_answer.py:539), with each record's stored demos and N-5 source
  stamp named as retention content inside it, not mask elements; identity = the record index (minted by `next_index`,
  never reused); boundary = the grid_readers.json writer, `_flush_grid_held`. P4b is unaffected: no mask adapter
  exists, and one could only leave readers out of selection, never move or delete one (the flush refuses a set whose
  head is not exactly the restored records). The row keeps the two construction sites as a note, and names its limit:
  who touches the set is a static read, rb31, whose AST premise is unchanged (exactly the seven brain.py methods; a
  toucher through an alias or a getattr by string is not seen, limit 5 above). rb31 now asserts the set is that
  REQUIRED_UNMAPPED Record, naming rb31 in its notes, and is not on `EXCLUDED` (an intended change: it asserted the
  EXCLUDED row). `_grid_held_note` (a reading) and `_grid_held_restored_logs` (bookkeeping) stay OUT. The census reads
  34 records (was 33), 94 exclusions (was 95), REQUIRED_UNMAPPED 12 (was 11), 0 undisposed sites.
- F2, sample_size_gate. On 3be1d7fc `python -m snn_data_lake.gates.sample_size_gate --assert` showed 4 R-NO-SECTION
  reds: this file, grid-io-DESIGN-1215.md, grid-engine-route-DESIGN-1215.md and grid-reading-DESIGN-1221.md. Rule R2
  matches an evidence file that says "prereg" anywhere, and each cites a pre-registration (the ladder's, the A0/A1
  prereg or a frozen one). None is a pre-registration: each now says so of itself (a line under its title: a design
  that registers no run, seed or counted read; the A-level reads are pre-registered by the exam thread's prereg on
  PR 106) and is named in `NOT_PREREGISTRATIONS` with its reason. The gate reads 114 pre-registrations, 37 declared not,
  0 owing: green, as main is (origin/main b4480db3 and the remote main a8aea9ed each read 0 reds, run in a scratch
  worktree). grid-size and grid-augment never say prereg, so R2 does not reach them. tests/test_sample_size_gate.py
  pins no list or count here.

Red first: the updated rb31 failed on 3be1d7fc's census (no Record) and passes after the fold. Plants (each alone, the
file restored byte for byte, sha256-checked; panel: tests/test_eligible_circuit_census.py, rb31, the census
self-check and the gate's --assert; all green unplanted):

| plant | red(s) |
|---|---|
| C1 the `Brain._grid_held` Record dropped | 5 census tests, rb31, the census self-check (the site undisposed) |
| C2 back to the old `EXCLUDED` row (Record dropped) | rb31 |
| C3 the Record kept and an `EXCLUDED` row added | 5 census tests, rb31, the census self-check (both a Record and an exclusion) |
| C4 the Record's disposition CONDITIONAL | rb31 |
| C5 rb31 dropped from the Record's notes | rb31 |
| G1 grid-reading-DESIGN-1221.md dropped from `NOT_PREREGISTRATIONS` | the gate (1 R-NO-SECTION) |

Run on the folded tree: tests/test_eligible_circuit_census.py, tests/test_sample_size_gate.py, tests/test_grid_*.py
and tests/test_g9live_apply.py, 316 passed with -n 3, --dist loadgroup and -m "not timing and not pool", then the 6
pool and timing ones serially, 6 passed. Every gate of the brief is green, with sample_size_gate --assert and the
census self-check.
