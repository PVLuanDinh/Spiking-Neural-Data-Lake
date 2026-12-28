# R2 in the live path: widening an open posed reader when a join commits (design r1, 2026-12-17; lenses A+B CONFIRM WITH CHANGES, option A; built)

Status: design only, pre-build. Base main b4480db3f. Branch claude/project-thread-0m8ks7. For reviewers A and B
via the coordinator. Nothing here changes a pinned number.

Sources read on main: docs/handoff/READOUT-WIDENING-LAW-DESIGN-1205.md (r2 law, R2.1 build result, R7 rulings);
specs/022-unified-brain-arc/evidence/p9e-one-reader-one-growth/P9E-UNBUILT-PARTS-DESIGN-DRAFT-1214.md (section 4
GF-W, fold B9); specs/022-unified-brain-arc/evidence/LIFTING-AMENDMENT-1214.md section 1 (R1.21);
growth/feed_readout.py `join_in_transaction` and `GUARDED_SITES`; readout/interaction_learning.py `widen_lines`;
readout/block_rank.py; readout/posed_problem.py `lines`, `line_stamp`, restore at the open-learner check.

## 0. The question and why it matters

Today `join_in_transaction` raises `JoinWaits` whenever any unsolved posed reader is bound to the pool, because an
open learner on a wider pool refuses `G9_POOL_WIDTH_CHANGED` (posed_problem.py `lines` and the restore check:
"an open learner, R2 is held"). So while any posed problem is open, the reservoir cannot grow by a join. R2 is the
rule that lets an open reader follow the pool's width.

This note is narrow on purpose. R2 alone does NOT make the join live. Three other blockers stay (named for Luan
on 2026-12-17): no sleep review keeps a taught or fed unit (the join's decided trigger), no taught problem solves,
so the NOCOIN contrast is unread (C+D: no live join before it), and taught growth is refused on the live home until
one-grower T6c's guard routing.

## 1. What is already on main

| piece | where | state |
|---|---|---|
| Law r2 R1: a solved learner keeps its born line set; restore checks it by name | posed_problem.py `line_stamp`, restore `READOUT_LINE_MAP_MISMATCH` | built, live |
| Law r2 R2: block rank rule (born among born, joined block from zero, `t_post` pinned at the born width) | readout/block_rank.py `BlockRankLearner` | built, dormant (dormancy row "block_rank", expires when the readout-encoding row decides) |
| GF-W: `widen_lines(learner, k)` on the posed reader class, `t_post` held | interaction_learning.py | built, dormant; `GUARDED_SITES["widen"]` is None; W-R2 (save, widen, load) owed |
| Join through `trial_on_copy` (zero scope), JoinWaits on open readers | feed_readout.py | built, no src caller |

## 2. A finding: GF-W's `widen_lines` is neutral only while the joined unit is silent

`widen_lines` keeps the incumbent `rank_code`. Its reds pad old percepts with a silent (0.0) line, and under that pad
every old drive is unchanged. But a joined unit that FIRES has a value above the silent born lines, so `rank_code`
ranks it ahead of them and every lower born line moves one rank later. This is law r2's R0 finding again.

Measured today on main (32-line learner, 200 teaching turns, 50 test percepts, 2 labels, seed 3; a throwaway script,
not a test yet): drives that change after widening by one line:

| learner | joined line silent (0.0) | joined line fires (1.0) |
|---|---|---|
| incumbent + `widen_lines` | 0 of 100 | 100 of 100 |
| `BlockRankLearner.widen` | 0 of 100 | 0 of 100 |

So `widen_lines` cannot be the live widening as built: on the first tick the joined unit fires, every open reader's
old answers can move. The block rule is the neutral one. Proposed red W-R5: drives on old percepts are byte-identical
after widening for the joined line's value in {0.0, 0.5, 1.0, a large value}.

## 3. What still holds R2 (recorded rulings, not mine to lift)

- R7 (C+D, 2026-12-05): "HELD: the widened learner (R2) and R5", until the readout-encoding row decides.
- R2.1: the reachable red FAILS. A joined block ranked from zero sits at the earliest ranks, where the PSP is about
  1e-14, so an open learner can never earn weight on a joined line. The law reads: "W1 is not neutral; every join is
  judged by the transaction alone."
- R1.21: the readout-encoding row decides through the P9e stage-1 adoption line (a reader named by commit). The reader
  row (P9b) is held for a fix, with a dated end: "if no fix is pinned by 2026-12-31, part B runs on E.S1 as built".

So any widening built now widens a reader that cannot use the new line. That is honest only as structure: the pool
grows and old answers stay put, but the joined unit adds nothing to any open reader until the encoding row adopts a
reader that can reach it.

## 4. Options

- **(A) Build the live wiring now, neutral and inert, behind the one recorded hold. RECOMMENDED.**
  The open reader widens with the BLOCK rule inside the join's trial. One constant names the hold,
  `R2_LIVE = False`, with a dated dormancy row that expires on the P9e adoption line. While False, `JoinWaits`
  stands exactly as today, so this build changes no live behaviour. Flipping it is the reviewers' call once the
  encoding row decides, or earlier if they rule that a neutral, inert widening is enough to let joins proceed
  (question Q1).
- (B) Lift R7 for neutral widening now, on the incumbent reader. Losing as a default: it overrides a recorded C+D
  hold, and the reader may change at adoption (R1.22 fold 3: "Any change to the reader ... reopens them").
  Offered as Q1.
- (C) Wait for the encoding row and build nothing. Losing: the wiring and its reds are the same under any rank rule
  that keeps a born block, and building them now removes a step from the critical path.

## 5. Build list for (A)

1. **Learner.** An open posed reader that may widen is a `BlockRankLearner`. With no joined line it equals the
   incumbent byte for byte (R2.1 k = 0 check, PASS), so no pinned number moves. `RANK_RULE` gains a second value,
   `"block_rank v1"`, stamped only once a learner holds a joined line. Folding `widen_lines` (GF-W) and
   `BlockRankLearner.widen` into one operation: OWED to the GF-W owner. This build calls the block form only and
   leaves `widen_lines` untouched.
2. **Join.** In `join_in_transaction`, when `R2_LIVE` is True: the staged trial widens every OPEN reader bound to the
   pool by one line, in the same copy, before the transaction read. Solved readers are untouched (R1). The join row
   records `widened: [problem_id, ...]`. `GUARDED_SITES["widen"]` names this site. When `R2_LIVE` is False, nothing
   changes (JoinWaits).
3. **Line map.** `line_stamp` and `line_map` carry `joined: [[unit_id, "live" | "left"], ...]` in join order for a
   widened open reader. The owner mask (R3: a problem's learner gets no line for its own units) is applied at widen
   time, with a red.
4. **Carrier and restore (W-R2).** The posed carrier records `born` and `joined`. On restore onto a pool of n + k
   with k journaled joins after the flush: widen by the joins in journal order, then check the line-map digest.
   Any other gap refuses by name, as today. A carrier never restores onto a narrower pool.
5. **Reds.** W-R5 (section 2); W-R2 (save at n, restore onto n + k, drives unchanged); join with an open reader
   commits and every old answer is byte-identical (fires and silent); owner mask; `R2_LIVE = False` keeps
   JoinWaits (pins today's behaviour); the R2.1 reachable red stays a strict xfail citing this note.

Size: about 150 lines of src and 200 of tests. No pinned number moves; no brainstem file is touched.

## 6. Questions for the reviewers

- Q1. May joins proceed with a neutral, inert widening (option B's reading, `R2_LIVE = True`) before the encoding
  row decides, given that every join is already "judged by the transaction alone"? Recommended: no, keep R7's hold.
  It would not make joins live anyway (section 0).
- Q2. Section 2: is `widen_lines` (GF-W) withdrawn for live use in favour of the block rule, or does GF-W's owner
  fold the block rule into it?
- Q3. Is `RANK_RULE "block_rank v1"` the right stamp, or does a widened learner need its own rule version even at
  k = 0?

## 7. r1 (2026-12-17): lens A and lens B rulings, folded; what was built

Both lenses: CONFIRM WITH CHANGES, option A. Where this section and sections 0-6 differ, this section stands.

**Rulings.**
- Q1 (A and B): No. R7's hold stays, `R2_LIVE = False`. A joined line ranked from zero sits where the PSP is about
  1e-14, so flipping it needs its own ruling after the P9e adoption line.
- Q2 (A and B): one widening mechanism, the block rule. GF-W's `widen_lines` (incumbent rank) is WITHDRAWN FOR LIVE
  USE: a dated line in its docstring, the firing case kept as a strict xfail (tests/test_r2_widen_neutrality.py), and
  a static red that the live site reaches only the block form. Folding the two into one operation stays OWED to the
  GF-W owner.
- Q3 (A and B): stamp `"block_rank v1"` only once a joined line exists, with a one-way door: a carrier of a learner
  in the block form is schema `g9.part_d.owner.v5`, which an older build (v4 only) refuses by name.

**Rework risk (lens B, MEDIUM).** R1.21's fallback runs part B on E.S1 as built if no fix is pinned by 2026-12-31.
E.S1 uses an event code, not `rank_code`. If P9e adopts E.S1, the block form (item 1) is moot and the reader's
`widen_for_join` is reimplemented for that reader. Items 2-5 (join site, line map, carrier, restore) go through the
hook and stay. Option C's losing reason in section 4 ("the same under any rank rule") was overstated.

**Hold and its calendar.** `R2_LIVE` (posed_problem.py) carries the dated hold: it lifts only by its own ruling after
the P9e stage-1 adoption line; if no adoption line exists by 2026-12-31, the hold goes back to the reviewers. The
dormancy gate is module-level, so the hold lives at the constant, and the old `block_rank` EXEMPT row is retired:
the module is now reachable (the gate reds a stale exemption).

**Scale (lens A, change 4).** One join widens every OPEN posed reader bound to the pool, one line each: per reader,
L label neurons x 4 per-line fields appended, plus the replay ring padded (at most `_REPLAY_CAP` = 64 stimuli, each
copied, O(64 x width)). So a join costs O(R x (L + 64 x N)) for R open readers on a pool of N units. R is bounded by
the open posed problems bound to the pool; nothing bounds it today beyond that. The larger cost wall is unchanged
from the 1205 law's section 6: each open reader's per-trial Python loop is O(L x N). Both must be measured by G11
before any live join past fixture sizes.

**What was built (behind `R2_LIVE = False`; no pinned number moves while it is False).**
- `readout/block_rank.py`: `BlockRankLearner.widen` also pads the replay ring and the last deposit and refuses the
  synapse-delta writer; `adopt_block_rank(learner)` turns an incumbent learner into the block form in place (k = 0:
  same state, only the codec's class name and `born` differ).
- `readout/interaction_learning.py`: the checkpoint codec treats `BlockRankLearner` as the incumbent (same excluded
  wiring fields); `widen_lines` dated withdrawal line.
- `readout/posed_problem.py`: `R2_LIVE`, `BLOCK_RULE`, `OWNER_SCHEMA_V5`; `OwnedPartDReader.joined` and
  `widen_for_join(unit_id, owner)` (refuses `R2_HELD` while held; False for a solved reader (R1) and for the
  problem's own unit (R3)); `line_stamp` carries `joined` and the block rule; `lines` reads born lines plus each
  joined unit's pool line in join order (incumbent learners keep the R1 prefix read byte for byte); `mark_left`
  covers open joined lines; `state_dict` writes v5 with `lines` for the block form; `load_state_dict` restores the
  block form at its saved width before the weights, and (W-R2) widens an open learner over joins made after the
  save in pool order, owner-masked, marking units already left; the behaviour probe builds its twin in the same
  form (joined values from their own stream, so no unwidened digest moves); snapshot/rollback carry `joined`.
- `growth/feed_readout.py` `join_in_transaction`: while held, JoinWaits exactly as before. When live, each open
  reader must offer `widen_for_join` (else refused by name), and after the commit each one widens with the unit's
  owner from its birth row. Deviation from section 5 item 2, disclosed: the widen runs after the commit, not inside
  the trial copy. The trial reads the unwidened learner on the wider copy, which by W-R5 drives old rows exactly as
  the widened block learner does; a held join widens nothing.
- `gates/dormancy_gate.py`: stale `block_rank` exemption retired.
- `instruments` capacity table regenerated (`--write-table`; interaction_learning.py's blob changed).

**Reds** (tests/test_r2_live_widening.py, tests/test_r2_widen_neutrality.py): R2 held as built (constant, R2_HELD,
JoinWaits); the live site reaches only the block form (static); k = 0 block form saves and restores as the
incumbent; open reader widens, old answer holds at the actor, own unit masked, duplicate line refused, it still
learns, and a solve freezes the joined line set; two open readers on one join, each told the owner; an open reader
without the hook refused; v5 round trip and the older build's refusal; restore over a join, a leave and a second
join in pool order (and the held path still refuses it); the behaviour probe in block form; W-R5 for silent, half,
fires, large and a tie with a born line's value; `widen_lines` firing case strict xfail.

## 8. Build review (2026-12-21, lenses A and B on 30650b28e: CONFIRM WITH CHANGES), folded

The deviation (widen after the commit) is accepted on these conditions, all folded:
- **A1 = B1, nothing refuses after the commit.** `join_in_transaction` looks the owner up once from the unit's
  birth row (refused by name if missing) and dry-runs every open reader's `widen_for_join(..., dry=True)` before the
  trial or any write. The post-commit loop only applies. Red: two open readers, the second refuses in the dry run;
  nothing commits, the pool digest is unchanged, no ledger row, and the first reader was never widened.
- **A2, the width tripwire outside the trial.** `OwnedPartDReader.open_width_ok()`: an open learner may read only a
  pool exactly as wide (no join yet, today's rule), a staged trial copy (`_staged_read`, set only inside
  `read_held(pool=...)`), or a pool whose every line past the born ones is a joined line it holds or a masked own unit
  (`masked`, recorded at widen and carried in v5). A reader that missed a widen refuses `G9_POOL_WIDTH_CHANGED`.
  Red: planted skipped widen, then a read, refuses; the staged read is still allowed.
- **A owed (a) + B (a), live equals restore and the crash red.** Restore (W-R2) now widens over every pool line past
  born that the learner does not hold, so a crash between a join's commit and its widen is repaired at the next
  restore. Red: carrier saved before the join, join committed with no widen, restore; line stamp and learner snapshot
  equal the reader widened live on the same join.
- **A owed (b).** Red: the unwidened learner's staged read on the wider copy answers the held episode as the widened
  learner does on the live pool.
- **B (b), what the trial reads.** `read_held` is the caller's. A posed actor's `read_held(pool=copy)` reads an open
  learner UNWIDENED on the staged copy. The claim that this equals the widened read rests on W-R5 and the post-widen
  reds above, not on the trial read itself.
- **R2.1 stands** (A): a joined line sits near PSP 1e-14. This build is structure, not reach.

## 9. Lens B re-read of 103c0b7b6 (CONFIRM) and its six lows, folded

1. Never narrower at restore: an open carrier whose joined or masked unit is not in the rebuilt pool refuses at
   restore, `READOUT_LINE_MAP_MISMATCH` naming the units (red).
2. The crash red now plants a carrier WRITTEN between the join's commit and its widen (the fork already holds the
   join and the learner is unwidened, a v4 carrier at pool n 257). The 103c0b7b6 restore repairs it; the 30650b28e
   restore read it silently through its born prefix.
3. The dry run checks the learner class by identity, as `adopt_block_rank` does.
4. The staged-read exemption is narrowed: inside `read_held(pool=copy)` the only extra lines allowed are the units in
   the copy and not in THE reservoir (the units under trial). A staged copy of a pool with a missed widen refuses.
5. The trial-read red compares answers AND every drive, over eight ii.xor episodes, with the joined line read as
   firing in both arms. FINDING (for the pool owner, not fixed here): on this fixture a joined unit drawn by
   `draw_join` + `apply_join` stays silent at `percept` even with its encoder row scaled 1,000x (born units fire), so
   the joined value is planted at the read. Worth a check before any reach claim.
6. v5 now requires `masked`, so a v5 carrier written by 30650b28e would be refused. None exists: `R2_LIVE` was False
   on every build, so no reader ever widened or masked.

Owed before `R2_LIVE` flips (lens B, not now): nothing in src calls `join_in_transaction` or `replay_reader_leaves`
yet. When restore is wired, it must replay leaves after the posed actors restore, with a red.

## 10. Stacked draft (2026-12-21): what the R2_LIVE flip owes, built; finding 5 corrected

**Finding 5 corrected (section 9 item 5).** The joined unit was not silent because of the pool. Its encoder row
times the percept gave a NEGATIVE drive (-690 at 1,000x on an all-ones percept); scaling a row only magnifies its
sign. With a positive row (|row| x 3, drive +17.0) the joined unit fires at `percept` (feature 1.0) beside the born
units. So nothing for the pool owner to explain; the trial-read red still plants the firing value so its teeth do not
depend on a fixture's drive sign.

**Built (lens B's list before the flip).**
- `feed_readout._lines` sees an open reader's joined lines, so `replay_reader_leaves` reaches them.
- `replay_reader_leaves(..., left_units=)`: the left unit ids from another source in place of ledger rows.
- `Brain._g9_restore_carriers`: after every posed actor restores, each actor's leaves are replayed from THE
  reservoir as restored (CORRECTED in section 11: at 4cf0e2db the record could NOT carry a leave; the brain
  journals no tagged leave rows today).
  A reader ahead of the pool is refused alone, its carrier kept. `Brain._reservoir_left_units` is registered in
  `RESERVOIR_READ_SITES`.
- `OwnedPartDReader.mark_left` keeps the learner's own `joined` rows in step with the solved stamp (found by the red:
  a solved widened reader's carrier otherwise restored with a line map that disagreed with its stamp).
- Reds: `_lines` + replay on an open widened reader; a solved widened reader saved before its joined unit left is
  marked left at restore with the stamp re-digested; a reader ahead of the pool is refused alone.

**Not built, still blocked (named for Luan on 2026-12-17):** a src caller of `join_in_transaction` (T117a). No sleep
review keeps a taught or fed unit, no taught problem solves (NOCOIN contrast unread), and taught growth is refused
on the live home until T6c's routing.

## 11. Lens A re-read of 4cf0e2db (2026-12-21): three pieces CONFIRM, one HIGH owed before the flip, folded

**HIGH (A): the reservoir's record could not carry a leave.** At 4cf0e2db `reservoir_carrier` refused any pool with
a leave (`_recordable_joins`: "the record has no leave row"); `_flush_reservoir` caught it and only counted
`reservoir_flush_failed`. So after a joined unit left, the reservoir never flushed again, and the next boot brought
the pool back from the last record before the leave, with `_left` empty: a silent pool rollback, then every reader
whose carrier recorded the leave refused as "ahead of the pool". Section 10's red missed it: it ran in one process
on the in-memory pool. Folded:
- `KernelLsmPool.leaves`: every leave row applied on the full path (never dry, never inside a batched replay), in
  order, with its staged `params`; the twin of `joins`.
- `reservoir_carrier` writes `leaves` beside `joins` when the join AND leave histories are whole; a pool with a leave
  and a partial history is still REFUSED at the write (never a joinless record). Each leave row's `n` (the pool's
  size at the leave) places it among the join rows, so no new position field is needed.
- `restore_reservoir` (record-only path): `_replay_record_joins` applies each leave row when the pool reaches its
  `n`, through `apply_leave` (which refuses a row that is not the plan the pool's joins make, or whose params are not
  the staged ones); a leave row with no place is REFUSED by name. A record carrying leaves beside journal structure
  rows is REFUSED (the v4 structure watermark is owed for the journal path; unchanged).
- **Second finding, found by A's fresh-boot red:** the boot restored the posed actors (`_r2_boot`) BEFORE the
  reservoir's lake record (`_restore_reservoir`), so the actors restored, and their leaves replayed, against a
  FRESH factory pool. A solved reader came back with its line still "live". Folded: `Brain._boot_reservoir`
  (counters + record restore) now runs before `_r2_boot`; a brain without the R2 boot restores it where it did.
  This also means posed forks taken during the boot replay read the pool as saved, joins included.
- Swap rows are not added: an encoder swap still restores as a refused record (`input_crc`, loud, not silent).
- Reds: a pool with a leave flushes without counting a failure, its record carries the leave and alone restores the
  same fingerprint, a misplaced leave row and one with no place are refused; leave -> flush -> fresh boot from the
  lake -> the saved solved, widened reader comes back marked left with its stamp re-digested;
  `test_reservoir_joined_restore`'s leave-refusal test replaced by a whole-history round trip plus the partial and
  journal refusals.

**Lows (A), folded.** `mark_left` looks the row up before changing anything (a solved reader whose unit is in its
joined rows but not its stamp returns False, nothing changed; red added). `_lines` tests `line_map is None`.
`RecurrentPool.left_unit_ids()` is the accessor at both sites (`Brain._reservoir_left_units`, still the registered
read site, and the posed restore); a left index with no unit id is refused, never dropped.

**A's answers.** (a) Refusing only the actor is right: `replay_reader_leaves` checks "ahead" lines before marking,
so no reader is half-marked. (b) Accessor, as folded above.

## 12. Lens B re-read of 4cf0e2db (2026-12-21, CONFIRM WITH CHANGES): same HIGH; items folded

B's items, against the build after section 11:
1. **Durable leave: leave rows in the record, lake order** (section 11). Chosen over the v4 writer + journal replay
   because the Brain's only restore path is record-only (CORRECTED in section 13: it IS a one-way door for
   rollback) (`_restore_reservoir` passes no
   journal rows). Limit, named: a leave is durable at the next reservoir flush, not at its write-ahead row. Equal to
   the unkilled twin after a kill between the leave and that flush needs the journal route (v4 writer + boot journal
   replay; a one-way door, joint A+B recommendation, reported to Luan). Landed as a strict xfail naming it.
2. **Commit order, built.** `_flush_interaction_learner` (the one disk writer of posed carriers) first flushes THE
   reservoir when its structure (join rows, leave rows) differs from what the lake holds
   (`_reservoir_flushed_structure`, set at boot and on each successful reservoir flush); if that flush fails, no
   carrier is written and the refusal is reported. So a carrier never reaches disk ahead of the pool it reflects,
   for a join as for a leave, whatever step (sleep or wake) applied it.
3. **Refuse a leave on THE reservoir until item 1 lands:** not needed, item 1 landed.
4. **End-to-end reds through the real writer and boot** (join, widen, solve, checkpoint, leave, mark_left, then a
   new Brain on the same home): after a graceful close, and after a carrier checkpoint followed by a kill: the pool
   holds the leave, the reader is in step ("left"), nothing refused, `reservoir_flush_failed` 0. A kill before any
   flush: pool and reader both come back before the leave (consistent, never ahead), nothing refused. A kill after
   the leave equal to the unkilled twin: strict xfail (item 1's limit). The "carrier flushed, reservoir not" kill
   point cannot be reached any more (item 2).
5. **Wording corrected:** the brain.py comment, the `replay_reader_leaves` docstring, and section 10.

(a) Low: the refusal reason now names the source ("no leave in THE reservoir as restored (the pool never left
them)"); the boot's existing refusal report (`_g9_report_refusals`) lists every refused actor, these included.
(b) `RecurrentPool.left_unit_ids()`: no getattr default at either site; refuses a left index with no unit id
(red added). A missing `_left` is an AttributeError by name.
Lows: `_lines` also makes the live `leave_joined_unit` mark an OPEN reader's joined line left (red added).
`mark_left` refuses by name (READOUT_LINE_MAP_MISMATCH) when a solved reader's own row and its stamp disagree; a
unit in neither is False with nothing changed (red). No journaled row pins a solved stamp's digest: the digest lives
only in the posed carrier (checked at restore, posed_problem `_stamp_digest`) and in `state_mark`'s transient retry
key, so re-digesting it at a leave breaks no lake row.

**Also found and fixed (dormancy gate):** at 4cf0e2db the boot imported `feed_readout.replay_reader_leaves`, which
made feed_readout reachable and its T117a EXEMPT row stale (the dormancy gate red at that head). The per-reader step
now lives in posed_problem (`mark_reader_leaves`, `reader_lines`; feed_readout delegates), so the posed restore does
not reach the join seam's module and the row stays T117a's. If A+B prefer retiring the row instead, that is a
one-line change plus the expiry tests.

## 13. A + B re-reads of 0ad919f30 (2026-12-21): both CONFIRM the draft; lows and B's bounds folded

**Correction to section 12 item 1 (B item 3): the leave record is a one-way door for rollback.** Any build before
650542114 reads a reservoir record carrying `leaves` as malformed (`restore_reservoir` at f4f64abca:
`keys = set(binding) | _RESERVOIR_STATE_KEYS | ({"joins"} if carried else set())`, then `if set(rec) != keys:
REFUSED: malformed reservoir record`), loudly: `_restore_reservoir` boots a fresh pool and `_flush_reservoir` keeps the
record aside as a refused copy before its first overwrite. A newer build does not pick that copy back up. So after
the first live leave, rolling the build back loses the grown pool. Listed beside the v5 posed-carrier door.

**Three lines for Luan's first-live-leave / R2_LIVE flip ask (A):**
1. One-way door: builds before 650542114 refuse a reservoir record with leave rows as malformed, boot a fresh pool
   and keep the record only as a refused copy (beside the v5 carrier door).
2. Durability: a leave is lost if the brain is killed before the next reservoir flush; pool and readers stay
   consistent (both come back before the leave).
3. Scale: the record route rewrites every join and leave row at each flush; at millions of units the v4 journal
   route is the answer for size as well as durability.

**B's condition 1 (MEDIUM), owed to T117a, not built here:** the live join/leave journals its row before applying
it, but the record route makes it durable only at the next reservoir flush. After a kill between them, pool and
readers roll back together, but the ledger keeps a row for a change that never stuck. The owed record-against-fed-
ledger check must cover leave rows and settle it: roll the row forward (journal route) or close it with an abandon
row the adopting boot writes. Red owed with it: kill between row and flush, boot; the row is applied or closed, and
named; a later journal replay never applies it. No live caller writes such a row today (T117a blocked).

**B's condition 2 (MEDIUM), built.** `state()["reservoir_checkpoint_deferrals"]` counts learner checkpoints held back
because THE reservoir's changed structure would not flush (reset on the next success). After
`RESERVOIR_DEFER_LATCH` (3) in a row, R2 latches by name (phase `reservoir_structure`): loud, never a silent stall of
every checkpoint. Red: a reservoir flush that keeps refusing after a join counts 1, 2, 3 and latches.

**Lows, folded.**
- (A1) `_recordable_joins` compares WHICH units left (`{r["unit"] for r in pool.leaves} == set(pool._left)`). Red.
- (A2) a leave row that is not a dict is refused by name at restore (malformed reservoir leave rows). Red.
- (A3) THE reservoir's left units are read once per restore; a pool-level fault refuses each actor naming the pool
  ("THE reservoir's left units: ..."). Red.
- (A4 / B older) the R2 boot's early pool now carries the brain's `neuron_models`: before, a persisted brain with
  neuron models on a fresh home kept a pure-LIF pool and its next boot refused that record. Red (fails without
  the fix, checked).
- (B) `_reservoir_structure`'s docstring says counts suffice only because both histories are append-only.
- (B) the live `leave_joined_unit` calls every reader's `check_mark_left` (OwnedPartDReader: the stamp/own-row check
  mark_left makes) before anything is journaled or left. Red: a reader that would refuse stops the leave with no
  row and no change.
- (B) the strict xfail's reason says it applies the leave with no journaled row, and that when the journal route
  lands it must go through `leave_joined_unit` with THE reservoir's journal.

**B's re-read of dba46988 (CONFIRM) and A's two lows, folded or recorded (2026-12-21):**
- **Owed to T117a, before its live caller and the flip (B, correcting its condition 1; A agrees):** an abandon row
  alone is not sound. The R2 boot replays every learning row after the checkpoint cursor through the same effect body
  onto the pool restored from the record; a posed teach journaled between a join/leave row and the reservoir flush
  was learned on the changed structure and would replay on the pool without it, and the carrier (from before the
  change) leaves the "resumed on a changed reservoir" check silent. No learning row carries a pool fingerprint
  (checked: the only one is `Brain._reservoir_fp` for state(), and the posed carrier's own binding). Rule: no learning
  row is journaled between a structure row and its flush: the Brain's join/leave step flushes THE reservoir in the
  same step and latches on failure, or the change rolls forward through the journal route. Red owed with it: kill
  after a join row plus one posed teach on the widened pool, before the flush; the boot equals the unkilled twin or
  refuses by name. No Brain caller makes a join or leave today.
- `RESERVOIR_DEFER_LATCH` = 1: the first deferral latches R2 by name, as a failed carrier save already does. This is
  the common all-learning latch (everything stops until restart, not only widening); the flip ask says so.
- `check_mark_left` is part of the reader protocol (named in `leave_joined_unit`'s docstring): a reader holding the
  unit without it is refused before any row. Red.
- (A) any successful reservoir flush (night block, close, checkpoint) resets the deferral count, beside
  `_reservoir_flushed_structure`. Red: fail (1), a direct flush (0), fail again (1, and latched).
- Found while folding: the trial-on-copy static red (`test_g_r1_every_wired_kinds_mutating_call_is_inside_its_trial_or_dated_exempt`)
  was red at 650542114 and dba46988: `brain._replay_record_leaves` calls apply_leave on restore; dated exempt row added
  beside `_replay_record_joins`.

**Owed before the first live join and before `R2_LIVE` is turned on (reviewers C and D on PR 157, 2026-12-22):**
the boot replays the ledger's join AND leave rows onto the restored pool, before any new join. A join or leave is
journaled before the pool is saved, so after a restart the ledger can say "joined" while the pool does not hold the
unit. Until the replay exists, that unit can join again and the ledger then holds two join rows for it, which
`rebuild_joined_pool` refuses. This adds joins to the leave replay already owed above. Red owed with it: kill between
the join row and the flush, boot; the unit is in the pool once, and the ledger holds one join row for it. Guards built
now: `apply_join` and `apply_leave` refuse a faulted pool before any write, and `leave_joined_unit` refuses when the
pool's unit at the journaled index is another unit.

**Owed (dated 2026-12-23, lens C low on the PR 137 merge 7dfbaf937; landed on main in batch 2, 8480739d5):** a
reservoir record that carries any leave row always restarts row by row (`_replay_record_joins`, route reason "the
record carries leave rows"), so once a pool has had one leave it never takes the one-pass restart again. Lens C
measured the row-by-row route at about 3.4 to 4.5 times slower. To close it, let the one pass cover records with
leave rows (joins and leaves placed by `n`, the same refusals), or take the v4 journal route. No pool has a leave
today: there is no live leave caller (T117a).
Built 2026-12-28 (code review by C and D still owed): `rebuild_joins(rows, leaves)` places each leave row by `n` in the same pass, with
apply_leave's checks, and the restored pool equals the row-by-row one (tests/test_reservoir_resize.py). Not covered: the
params of a leave that another structure row follows, which only the audit route checks, as for the joins between.

**Also owed before `R2_LIVE` is turned on (reviewers C and D on PR 158, 2026-12-22):** a widening rule or a named wait
for an open posed reader with a `reader_code` (event.v1, event.v2). It has no block form and refuses `widen_for_join`
in the dry run, before any write, so one such reader stops every join (growth) until it is solved. The refusal is
`PosedRefused`, not the counted `JoinWaits`.
Built 2026-12-28 behind the hold, for A and B to rule on: R2-CODED-READER-WIDENING-1228.md.

## 14. Built 2026-12-28 (T117a, the owed roll-forward)

Three owed items of section 13 are closed: the join and leave rows a kill left unsaved, the double join, and "no
learning row between a structure row and its flush".

- **Boot.** `Brain._roll_forward_reservoir`, before any posed actor restores or any lesson replays. The record's
  join and leave history must be the start of the ledger's (`unsaved_structure_rows`); the ledger's later rows are
  applied through `apply_join` / `apply_leave`, each checked against its journaled params. `state()["reservoir_restore"]`
  names them. It writes nothing: the next checkpoint saves the pool first, and until then each boot repeats it.
- **One step.** `Brain.change_reservoir(change)`: checkpoint, then the change, then the save. A row that was written
  and not applied, or a save that fails, closes learning until a restart, whose boot applies the row.
- **Chosen: roll forward, no abandon row.** An abandon row would have to be honoured by every reader of join rows, and
  through the step a roll-forward is always exact. Where it would not be exact (a posed row between the checkpoint and
  the structure row, which only a caller outside the step can write), the boot applies nothing and closes learning by
  name. Limit: such a home stays closed at every boot, because nothing repairs it.
- **No v4 record.** The v3 record is unchanged. The leave door of section 13 stays the only one-way door here.
- `join_fed_unit` refuses a unit that is already in the pool. `RESERVOIR_CHANGE_LIVE` refuses the step on the live home
  (census re-pin 19 -> 20, needs A+B).
- **Tests replaced:** the strict xfail `test_a_kill_after_the_leave_restores_the_unkilled_twin` and
  `test_a_kill_before_any_flush_restores_the_pool_and_reader_before_the_leave` became the "kill" case of
  `test_a_leave_survives_the_real_writer_and_boot`. The helpers in that file now write the ledger row first, as the live
  seam does; a pool with a join its ledger does not know now closes learning.
- **Still owed:** T117a's caller, the pool structure check at admission (built 2026-12-28, 24f44424f), a widening rule for open coded readers, the
  one-pass restart for records with leaves. The born feed a joined unit left is not rebuilt at boot.
