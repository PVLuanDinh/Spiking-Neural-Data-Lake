# DESIGN r0: the trial fork on the Brain's posed path (gate 10 of the posed retention block)

**Status: r1, 2026-12-06, DESIGN TEXT ONLY. Nothing is built. r1 folds A and B's round 1 on r0 (05652dc7, relay 04:12Z: both CONFIRM FOR BUILD after these changes; section 8 lists them). Nothing runs on a live home; the first
Brain use of the fork stays Luan's own yes.** Author: the G3 runners thread (PR 23). For reviewers A and
B. The door-side points (section 7) go to the steps 6-8 owner for confirmation.

Read for this design, not run: grower.py `_guard_retention`, `_finish_trials` (PR 23 b79cb56f);
growth_campaign.py `TrialFork`; brain.py `_g9_apply_source`, `_g9_snapshot` / `_g9_restore`,
`_g9_replay_event`, `_g9_reconcile`; growth_loop.py `CanonicalGrowthAdapter.admit` / `attempt` /
`_retention_read`; batch_reconciler.py; interaction_learning.py `interact(_event_id=)`;
grown_code.py `GrownReturnPort.apply` (`last_event_id`).

## 1. What must hold (from one-grower-t6-fold-1205.md sections 32, 34 and 35, signed)

- The grower's trial-then-commit is ONE mechanism (P2). The posed path supplies the five hooks
  `trial_probe / trial_open / trial_fault / trial_commit / trial_discard` and `crosses`. It does not
  get a second commit rule.
- The committed state is never written before the commit. A refused trial leaves the committed state
  byte-identical, and the problem stays open.
- Commit order, fault-before-commit, VOID on a committed-side write or a failed commit pass, and the
  crash rule are all as the grower signs them, carried to the Brain's two stores.
- Section 34 item 3 is the gap this design closes. Every posed op is append-first (the immortal event
  is written before the effect), and admission needs immortal birth rows and a ticket.

## 2. Three facts from the code that fix the shape

1. **Event ids enter state.** `interact(..., _event_id=)` stores the id in the reader learner's replay
   memory, and `GrownReturnPort.apply` stores `last_event_id`. A trial run under provisional ids can
   therefore never be byte-identical to the same ops replayed from the journal with real ids.
   Installing the trial objects at commit (a plain handle swap of the trial) would make the live state
   differ from what a restart rebuilds. That breaks the rule that replay reaches the recorded state.
2. **Births live in the goal store, not the posed journal.** The grower writes `unit` birth rows and the
   batch's `spend` row into the owner's goal store (`Ledger._over_owner_store`). `reconcile_batches`
   needs births covered by a spend, and nothing else. The posed journal sees a unit only when an
   `admit` event names it.
3. **The posed registry is restorable as a slice.** `_g9_snapshot` / `_g9_restore` already take the
   population once, then the actors, and restore them in place. 2d-ii already installs a staged registry
   by handle swap after its append (R-NO-GAP).

## 3. The design

### 3.1 The trial slice (`trial_probe`, `trial_open`)

- The **slice** is the bound problem's actor. With the multi-problem port on, it is the population and
  EVERY actor that shares it, since every unit drives every actor's reads (2d-i).
- `trial_open` deep-copies the slice into a **trial registry**. Like the arm `probe`, it checks the copy
  equals the original under the actors' own codecs (`snapshot()` digests plus the population's
  `state()`). It records the committed slice's digest and the chat learner's digest.
- `trial_probe` is the same check with nothing kept, run at the pose before any row. A slice that cannot
  be copied is refused at the pose (no row), as on the arm path.
- The live reservoir is not in the slice. Posed events drive only the actor's own fork, reset per event
  (F32), and the fork is inside the actor, so the copy carries it.
  - Section 34's unchecked question ("does a teach on a copy drive anything shared through the
    reservoir") is answered by a red: the live reservoir's fingerprint and count are unchanged across a
    whole trial.

### 3.2 Trial ops: no journal (`_g9_trial_apply`)

While a trial is open, the adapter's `admit`, `attempt` (teach + validation reads) and `_retention_read`
go to ONE door-side entry, `Brain._g9_trial_apply(value, *, ticket=None)`:

- **The same checks as the live door, before any effect:** `posed_source`, `live_read_ok`,
  `validate_effect`, the held-silence admission check (over the TRIAL registry's actors), the
  reconcile, the birth check and the `admit_rows` check.
- **The ticket is checked on a deep copy and never consumed in a trial** (section 3.5).
- **Then `actor.apply(value, owner=self, event_id=...)` on the trial registry,** with a provisional id
  `trial:<n>`.
- **What it never does:** append, move the chat cursor, publish context (chat never sees a trial actor;
  R-CHAT-OFF is unchanged), or touch the committed registry.
- **Recording:** each accepted op's canonical source goes on the trial's op list, in order. A refused op
  raises and records nothing.

**Exclusivity (A+B union).** While a trial is open, the live door refuses by name
(`G9_TRIAL_OPEN`) any op whose target is in the slice, chat syncs onto a slice actor included. While a
bracket is open, the door is LOCKED: nothing but that bracket's own ops, its close and its abandon may
be appended. VOID can then never fire on a legitimate concurrent op.

This is the "off-journal trial entry" the posed owner named in section 34 item 3. It is one function
beside `_g9_apply_source`, sharing its check code. It is not a second door: it can write only the trial
registry.

### 3.3 Fault (`trial_fault`), read before the commit

- **Committed side:** the committed slice's digest, or the chat learner's digest, differs from the open.
  That is VOID, as on the arm path.
- **Trial side:** a write outside the slice: the committed registry has a different set of keys, or a
  refused-actor entry changed. The trial is dropped and the door raises, as section 35 point 1.
- **Concurrent (dated correction 2026-12-06, steps 6-8 owner's text):** the post-reset fork fingerprint
  (structure) moved, compared at the bracket open: discard (concurrent).
- **Dated correction 2026-12-06 (door fold 2, A-D):** VOID detects a committed move only on a span with no
  slice-touching append; a move during a span with one is "concurrent" (trial discarded, home not latched;
  the door counts slice-touching appends in `trial["slice_touched"]`). RESIDUAL CASE (B, C): a broken writer
  that moves the slice during a span that also had a slice-touching chat turn (even a refused sync that
  wrote nothing) reads "concurrent", not VOID. The grower routes the door's in-commit
  `G9_TRIAL_DISCARDED (concurrent|trial)` raise to the same outcomes as its own `trial_fault()` (C's
  check 3; red `test_a_door_discard_at_the_commit_is_the_concurrent_outcome_never_a_refusal`).

### 3.4 Commit (`trial_commit`): one bracket in the journal, one handle swap in memory

The decision is the grower's, unchanged: the retention read on the TRIAL shows zero loss. The posed
commit is then:

1. **Bracket open.** One posed event, `trial_commit_open` {problem_id, n_ops, trial_digest_masked}.
   Its event id is the bracket id `B`. `n_ops` is recorded but never delimits the bracket.
2. **Staged re-execution.** Copy the committed slice (`_g9_snapshot` form) into a staged registry.
   Re-execute the trial's op list on it, in order, through the live door's own body, with each op's
   REAL event id and **the bracket tag `bracket: B`** in its source:
   - one append per op, then the effect on the STAGED registry;
   - the real ticket is consumed by the bracket's `admit` op.
3. **Equivalence check.** The staged slice's digest, with event-id fields masked, must equal
   `trial_digest_masked`. The masked fields are a closed list:
   - the reader learner's `_replay_ids`;
   - the `_replay_counts` keys;
   - the port's `last_event_id`;
   - the actor's `last_event_id`.

   No event id seeds a random draw or enters a hash outside this list. Checked by reading
   interaction_learning.py (`interact` -> `_remember`), grown_code.py and posed_problem.py: every
   `event_id` use there is a store into one of those four fields or an inequality check. This is pinned
   by red R-ID-INERT (section 4). A mismatch closes the R2 latch, drops the
   staged registry, and the bracket stays unclosed: VOID for the home, as a failed commit pass.
4. **Bracket close.** One posed event, `trial_commit_close` {bracket: B, problem_id, n_ops,
   commit}. `commit` equals the grower's `taught_commit` row field for field: `problem_id`, `unit_ids`,
   `epochs`, `solved`, `report`, `held_gained`, `held_gained_then_lost` (red R-CLOSE-BODY). A posed-path
   `taught_commit` with no closed bracket of the same body is refused (A).
5. **Handle swap.** The staged registry is installed (actors and population). Context is published
   once; the chat cursor is suppressed in the bracket and moved once at the close (dated correction
   2026-12-06, steps 6-8). The committed objects are never written in
   place before this point, so in memory the commit is all-or-nothing.
6. **Grower row.** The grower writes its `taught_commit` row (goal store). If it is missing after a
   crash, it is written from the close body at boot or at the next pose, whichever comes first (B).

**Dated amendment of the signed commit order (2026-12-06, B):** one-grower-t6-fold-1205.md section 34
signs "commit row, then the state goes in", where a crash between the two is VOID. On the POSED path
only, the order becomes: bracket close (the state, durable, carrying the whole commit body), then the
grower's commit row. The crash between them is RECOVERED, not VOID. The arm path keeps the signed
order. This amendment is appended to the t6 fold record in the build commit.

Cost: the trial's teaching runs twice (trial, then staged re-execution), plus two slice copies per
trial. That is named, not hidden. The scale row (an overlay or copy-on-first-write of touched rows,
section 34 item 2) is still owed before scale, and this design does not discharge it.

### 3.5 Refusal and refused birth rows (`trial_discard`)

- The trial registry is dropped. Nothing was journaled on the posed side, so the posed journal never
  names the trial's units.
- The grower writes, as today, one `taught_trial_refused` row and one `unit_retire` row per trial unit
  in the goal store. The births stay with their spend row, so `reconcile_batches` passes: births covered
  by a spend, nothing unsettled.
- No posed `retire` op is needed and the retire guard is not touched, because the units never entered a
  posed actor in the journal. Red: after a refused trial, `_g9_reconcile`, the next admit's projection
  ordinal and `G9_UNIT_ID_HELD` all behave as for a home where those units were never admitted.
- The ticket: it was checked only on copies. At refusal it is consumed with the refused rows
  (`ticket.consume`), so it can never pay for a later batch. The spend row stands, as on the arm path.
  (Q4.)
- **DATED AMENDMENT 2026-12-06 (A+B ruling (b), 05:51Z): ordinals are spent like ids, never reused.**
  The red above ("the next admit's projection ordinal ... as for a home where those units were never
  admitted") is withdrawn for the ordinal: a refused trial's births keep their ordinals, so the next batch
  takes the next ones (as built; section 13). The equality claim R-TRIAL-EQ is stated on the SAME
  goal-store history, refusals included. Replay never recomputes an ordinal: the admit source carries
  units, birth_rows, w_feed and attachments. A crash mid-trial spends ordinals as a refusal does.

### 3.6 Crash rule (what a restart finds), one case per gap

**Bracket membership is by TAG, never by position (A+B, HIGH).**
- Every op re-executed in a bracket carries `bracket: B` in its canonical source.
- A bracket ends only at its `trial_commit_close` or its `trial_commit_abandoned` row; `n_ops` never
  delimits it.
- Events with no tag replay normally wherever they fall: a chat teach turn, a percept, another
  actor's posed event. The door lock makes the last impossible live, but replay does not depend on it.
- `posed_source` checks the exact field set, so an older build refuses a tagged op. That is a
  fail-closed one-way door: an older build cannot boot a home holding brackets (stated, with R-READERS).

| crash after | posed journal | goal store | restart does |
|---|---|---|---|
| trial ops only (no bracket) | nothing of the trial | births + spend, no commit/refused row | replay rebuilds the committed state; `_finish_trials` writes the unfinished-trial row and retires the units (today's arm rule) |
| bracket open, before close | open + some tagged ops | as above | replay SKIPS the ops tagged `B`. Boot writes `trial_commit_abandoned` {bracket: B} (Q3), then the row above |
| close, before the grower row | closed bracket | births + spend, no commit row | replay applies the bracket's tagged ops; the grower's commit row is written from the close body at boot or at the next pose, whichever is first |
| grower row | closed bracket | commit row | nothing to do |
| equivalence mismatch (no crash) | open, unclosed | no commit row | latch closed now; at restart, row 2 applies: the problem comes back at its last commit |

**The abandoned row (Q3, both; A: it is the bracket's terminator).**
- It is the FIRST append at boot, before any other posed event.
- (Dated correction 2026-12-06, steps 6-8 owner's text, replacing "the B8 write guard":) the abandoned
  row is appended only by a boot that hydrated this journal, is the home's persisting writer holding the
  home write lock, and is not latched; any other boot keeps the open brackets skipped in memory and
  writes no row. Exactly once per open id. OWED: switch to PR 32's guard when the stacks meet.
- (Dated correction 2026-12-06, door fold 3, A-D:) posed ops stay refused (`G9_BRACKET_UNABANDONED`) in a
  process whose boot could not take the home write lock, until a lock-holding boot writes the abandoned
  rows (fail-closed). A lockless process stays refused even after another process's boot wrote the rows
  (its in-memory set is never refreshed); a restart clears it (C). The daemon's boot is the expected
  recovery point, and the first live use names that step in Luan's ask (B).
  Red: two boots find one row.
- Replay skips an unclosed bracket's tagged ops whether or not the row exists yet.
- A journal with an open bracket that has no close and no abandon, followed by LATER posed events, is
  refused at replay. It cannot arise under the door lock; seeing it means a writer broke the lock.

**What skipping is (stated for P4b).** A bracket is a write-ahead log with commit markers. No row is
changed or deleted. Never-forget protects committed state, and an unclosed bracket never became
committed state. Its rows stay in the journal and are shown by every audit reader.

**Order (Q2, both).** The bracket closes BEFORE the grower's commit row (the dated amendment in 3.4).

## 4. Reds (to be built with it; names provisional)

- **R-TRIAL-UNTOUCHED.** A trial changes no committed byte: committed slice digest, chat digest, live
  reservoir fingerprint and count, and the journal length are all unchanged after open, ops and discard.
- **R-TRIAL-EQ.** A committed trial equals the same ops applied through the live door with no fork, byte
  for byte (real ids on both sides), across SEVERAL fixture seeds. A mismatch latches the home until
  restart, so non-determinism must be found in the fixture first.
- **R-ID-INERT.** Two trials of the same ops under different provisional id prefixes give equal masked
  digests. A static scan finds no `event_id` reaching a random draw or a hash call in the three modules.
- **R-MASK.** The masked-digest list is closed. Planted: an id field outside the list moves the masked
  digest, so the check is sensitive.
- **R-BRACKET (cases).**
  - a planted CHAT event between open and close survives crash-and-replay (A+B, HIGH);
  - an untagged POSED event of another actor after an open bracket that has no close or abandon row
    makes boot REFUSE (fail closed; see section 12 point 1);
  - an open bracket with no close or abandon, followed by later posed events, is refused at replay;
  - two boots after a crash find exactly one abandoned row, and it is the first posed append of the
    first boot;
  - a crash after N of M bracket ops gives a restart equal to the pre-trial state, plus the abandoned
    row;
  - a closed bracket with no grower row gives the commit row written at the next pose, equal to the
    close body;
  - an unclosed bracket inside a closed one is refused (no nesting);
  - a `bind`, `retire` or `solved` op inside a bracket is refused.
- **R-REFUSED-BIRTHS.** After a refused trial: reconcile passes, the units are retired in the goal store,
  the posed journal never names them, and the next batch's projection ordinals are as for a home without
  them.
- **R-TICKET.** A refused trial's ticket is consumed. A trial never consumes the real ticket. The
  bracket's admit consumes it.
- **R-NO-CHAT.** No chat-visible context is published from a trial, and the chat learner digest is
  unchanged across a trial.
  Dated line 2026-12-28 (A+B yes with terms, 05:24Z; ruling 4D's place of checking): per op for the chat
  learner and for WHICH saved states it holds; per attempt for the saved states' contents. Those are read
  when the trial opens, after the first op of each kind and every admission, after an op that raises
  (reviewer F), before an attempt's exam,
  before the commit's first append, before a discard, at the end of the live repeat and of the recheck,
  and before a chat lesson's new states become the reference.
- **R-READERS (widened, both).** Every reader that COUNTS or REPLAYS posed events applies the bracket rule
  or refuses, before a row of the new kinds can exist: step 11's counts, the drift reads, the bounded
  boot walks, and `_g9_replay_event`. Audit readers SHOW abandoned brackets and never hide them. An older
  build refuses tagged ops: a one-way door, stated.
- **R-CLOSE-BODY.** The close body equals the grower's commit row field for field. A posed-path
  `taught_commit` with no matching closed bracket is refused.
- **R-EXCLUSIVE.** With a trial open, a live op on a slice target is refused by name. With a bracket
  open, a foreign append is refused.
- Carried from the arm reds (section 34/35 list): faults named on both sides, uncopyable refused at the
  pose with no row, VOID on a committed-side write, and the mid-trial raise leaves the problem refused
  until re-posed.

## 5. What this does not do

- No warm read: held reads stay cold (gate 5 of the N2 criteria).
- No scale claim: whole-slice copies. This is fine for fixture homes and the N2 block, and it does not
  gate this build (both). But the overlay / copy-on-first-write row (section 34 item 2) must land
  before the first Brain use of the fork, and before any run whose slice passes the size the build
  states. The build measures copy time and re-teach time at 256 and 2,048 lines (B).
- The future ask to Luan for the first Brain use of the fork names the boot's abandoned-row write and the
  scale row. The first boot of this row-writing code on the live home falls under "first live restart on
  a new build", which is Luan's yes.
- No admission onto a shared population: that is PORT-ADMIT-SHARED, whose admit path will call this
  commit, never a direct install (A+B order).
- No live use. The first Brain use is Luan's yes.

## 6. Decided (A+B round 1, relay 04:12Z)

- Q1: re-execute.
- Q2: close first, with the dated amendment.
- Q3: write the abandoned row (first boot append, B8 guard, once per id).
- Q4: consume the ticket at refusal.

## 7. Door-side points for the steps 6-8 owner (brain.py / posed door)

1. `_g9_trial_apply`: a new entry sharing `_g9_apply_source`'s checks; it writes the trial registry only.
2. Three posed event kinds (`trial_commit_open` / `_close` / `_abandoned`) and the `bracket` tag field
   in `posed_source`. R-BRACKET (by tag) goes in `_g9_replay_event`, and the boot's abandon append is the
   first posed append, under B8.
3a. The door lock while a bracket is open, and the `G9_TRIAL_OPEN` refusal on slice targets while a trial
   is open (exclusivity).
3. Staged re-execution plus the handle swap at close (the 2d-ii staged-registry form), and the R2 latch
   on any failure inside the bracket.
4. The census red (`_door_flags`) widened to name `_g9_trial_apply` as a door, so its arguments are dict
   literals too.

## 8. Changes from r0 (A+B round 1, relay 04:12Z)

1. HIGH: bracket membership is by tag. Untagged events replay; an open bracket followed by later posed
   events is refused; the older-build one-way door is stated; a chat-survives red is added.
2. Exclusivity: the slice-target refusal while a trial is open, and the door lock while a bracket is
   open.
3. The close body equals the grower row field for field (red); a posed `taught_commit` with no closed
   bracket is refused.
4. R-READERS widened to every counting or replaying reader; audit readers show abandoned brackets.
5. Scale: the overlay row lands before the first Brain use or past a stated slice size; copy and
   re-teach time measured at 256 and 2,048 lines.
6. The write-ahead-log statement for P4b, and the Luan ask items.
- Plus Q1-Q4 as decided: R-TRIAL-EQ across seeds, the R-ID-INERT citation and red, the dated amendment
  of the t6 commit order, and the abandoned row as the first boot append under B8, once per id.

## 9. Door-side changes from the steps 6-8 owner (relay 04:13Z), folded into r1

The owner read the design and PR 48's door code (ran nothing) and accepted all four door points with six
changes. All six are adopted. Where they overlap the A+B union, the A+B rule stands (membership by
bracket-id tag, never by position).

1. **One check body (P2).** `_g9_apply_source`'s checks are factored into ONE function that takes the
   target registry: `posed_source`, `live_read_ok`, the latch, the refused-actor check, `validate_effect`,
   held silence over THAT registry, reconcile, the birth check and the `admit_rows` check. The live door
   and `_g9_trial_apply` both call it. Red: a planted extra check fires on both doors.
2. **The bracket span holds `_r2_lock`** (an RLock) from the open append to the handle swap. This is
   B's door lock in its concrete form. Red: a chat teach from a second thread during a bracket waits,
   then lands after the close (and replays untagged, section 3.6).
3. **No checkpoint while a bracket is open.** `_flush_interaction_learner` refuses or defers. Red: a flush
   mid-bracket leaves no checkpoint whose prefix ends inside a bracket, and a crash after N of M ops
   restarts to the pre-trial state.
4. **R-BRACKET is a pre-scan, not streaming.** Hydrate holds the whole event list. The pre-scan first
   finds the open bracket ids (no close, no abandon), then `_g9_replay_event` skips only ops TAGGED with
   those ids. Nesting and an orphan close or abandon are refused in the pre-scan.
5. **"bind / retire / solved refused inside a bracket" lives in the DOOR**, not in `posed_source` (a pure
   per-value check). `posed_source` gains only the field shapes of the three kinds and the tag.
6. **Staged re-execution is the live door body retargeted at the staged registry**, with context publish
   and the chat cursor suppressed in the bracket, moved once at the close (dated correction 2026-12-06). A mismatch, or any raise inside the span, closes the
   latch and drops the staged registry. Red: a planted mismatch leaves the committed registry
   byte-identical, the latch closed and the bracket unclosed.

On the questions: Q1 re-execute; Q2 close first; Q3 the boot write, provided it comes before any new
append and goes through the door's append path (as section 3.6 states); Q4 no door effect.

**Build split: ACCEPTED.**
- **PR 48 (steps 6-8; brain.py + posed_problem.py):** the door points with changes 1-6.
  - Reds: R-BRACKET (the cases of section 4 plus interleave and checkpoint), R-MASK, R-NO-CHAT,
    R-READERS for the three kinds, R-EXCLUSIVE, R-CLOSE-BODY's refusal half, and the door half of
    R-TRIAL-UNTOUCHED.
- **PR 23 (G3 runners):** the five grower hooks and `crosses` on CanonicalGrowthAdapter, and the
  dated amendment of the t6 commit order.
  - Reds: R-TRIAL-EQ end to end across seeds, R-ID-INERT, R-REFUSED-BIRTHS, R-TICKET, R-CLOSE-BODY's
    field-for-field half, the reservoir-fingerprint half of R-TRIAL-UNTOUCHED, and the census widened
    to name `_g9_trial_apply`.
  - The 256 / 2,048-line copy and re-teach timing.
- **Dormancy.** `_g9_trial_apply` has no live caller on PR 48 until PR 23 stacks. The owner leans to a
  dated `method_dormancy_gate` exemption that retires when the grower hooks call it; the alternative is
  that both halves land in one merge. **For A and B to pick.** I have no preference, provided PR 23
  merges PR 48's half before any of my reds are read.

## 10. A+B on the door half and dormancy (relay 04:14Z)

- The steps 6-8 owner's six changes and the split are ACCEPTED by both. The owner is cleared to start the
  door half on PR 48.
- **Dormancy DECIDED M** (tie rule; A: M, B: E). There is no dormancy exemption for `_g9_trial_apply`.
  Both halves land in ONE merge, and the door reds run on PR 48 meanwhile as plain tests.
- The bracket span holding `_r2_lock` from open to swap meets the slice-exclusivity change for the
  bracket. The tag stays.
- **Scale row addition (A):** the chat wait during the second teaching pass, which runs under the lock,
  is a cost named in the scale row and measured with the 256 / 2,048-line timings.
- The t6-fold commit-order amendment is appended to one-grower-t6-fold-1205.md in this commit, ahead of
  the build (A+B: mine to write).

## 11. Revised split (steps 6-8 owner's correction, relay 04:14Z), REPLACES the split in section 9

The multi-problem port (`_g9_population`, `held_silence`, 2d-i and 2d-ii) exists ONLY on PR 23. PR 48
has none of it, so no door code for this design can be built on PR 48.

- **Fork door half.** The steps 6-8 owner builds it as brain.py owner, on a NEW draft branch cut from
  PR 23's tip (H merged): the shared check body, `_g9_trial_apply`, the bracket kinds, the R-BRACKET
  pre-scan, the lock span, no checkpoint mid-bracket, the staged swap and the boot abandoned row.
  Section 9's six conditions stand. Its reds run on its own branch.
- **Mine on PR 23:** the grower hooks, `crosses`, R-TRIAL-EQ, R-ID-INERT, R-REFUSED-BIRTHS, R-TICKET,
  the census widening and the timings.
- **Dormancy M:** I merge the door branch into PR 23 in the SAME merge commit that adds my hooks calling
  `_g9_trial_apply`.
- **Order:** H merged (done) -> the owner's fork door branch from PR 23's tip -> my grower half + that
  merge -> PORT-ADMIT-SHARED (its door points built by me on PR 23, each door commit reviewed by the
  owner).

## 12. Text folds on the confirmed r1 (A+B, relay 04:15Z; log only, no new round)

FORK DESIGN r1 is CONFIRMED FOR BUILD by A and B. Both halves may start under M.

1. **Chat vs posed inside a bracket (B; matches A's round-1 refusal rule).**
   - A CHAT event (not a posed event) inside a bracket always survives replay.
   - An untagged POSED event after an open bracket with no close or abandon row cannot happen while the
     door lock holds. It marks an inconsistent journal, and boot REFUSES (fail closed). The red's actor
     case expects that refusal; its chat case expects survival.
   - Section 3.6's line "untagged events replay normally wherever they fall" holds for non-posed events,
     and for posed events outside every unclosed bracket's span.
2. **Scale (A).** The overlay / copy-on-first-write row lands before the first Brain use OR past the
   stated slice size, whichever comes first. The first Brain use is never deferred by a small slice.
3. **R-ID-INERT (A).** The `_replay_counts` keys end up in sort_keys digests, which is fine because they
   are masked. The red also plants a sorted iteration over those keys, so later code that ORDERS
   behaviour by id string fails it, not only code that hashes ids.

## 13. Dated folds at the grower build (2026-12-06)

- **Mask list gains `_last_drawn` (C+D 05:31Z).** The reader learner's `_last_drawn` (event ids drawn by
  `replay()`) is in the learner codec (`_state_attrs` does not exclude it), so it enters the slice digest.
  The door owner adds it to `_g9_slice_digest`'s closed list (renamed by ordinal, like the ring ids).
  Red: `test_r_mask_last_drawn_is_renamed_by_ordinal` (strict expected-fail until that fold merges).
  No decision inside a trial reads it: the retention verdict reads held items through `read_held`
  (answer == taught label per episode; growth_loop.py `held_items`), and its only src readers are report
  fields (brain.py sleep redo, instruments/replay_hydration.py).
- **DATED CORRECTION of 3.4 point 3.** "Every `event_id` use is a store into one of those four fields" was
  incomplete: `replay()` stores drawn ids into `_last_drawn`, a fifth field. No posed op calls `replay()`
  (whole call graph from apply / `_effect` / `expanded`, red `test_no_replay_call_is_reachable_from_the_trial_ops`;
  dynamic tripwire inside R-TRIAL-EQ: `replay` raises on every learner; `_last_drawn == []` on every actor
  after the run), so the field stays empty on the posed path today.
- **Third fault outcome (door round 2, 05:27Z).** `("concurrent", why)` = discard, ticket consumed, the
  problem stays open and may retry; the grower writes the refused-trial rows and returns False without
  counting it toward amendment (i)'s stop.
- **Posed held reads.** The grower's held reads go through `held_state` (the adapter), never the
  adapter's `learner` (the CHAT learner). A held problem in the trial's slice is read on the trial copy,
  any other on its committed actor (a trial cannot write it). `CanonicalGrowthAdapter.as_held()` builds the
  held problem (read_held, its distinct taught texts). `crosses` is the cold latency test
  (`fires_on_taught`'s function); the door's held-silence check stays the warm one.
- **FINDING (to A+B): refused births shift later projection ordinals.** The adapter's admit keys each new
  unit's frozen projection by its ordinal among the problem's immortal births, which include a refused
  trial's births. So a batch after a refused trial takes LATER projection columns than a home without the
  refusal; 3.5's "as for a home without them" does not hold as built. Red (strict expected-fail):
  `test_r_refused_births_the_next_batch_takes_the_projections_of_a_home_without_them` (fixture: ordinal 9
  used where 0 is expected).
- **RULED (b), A+B 05:51Z, replacing the FINDING above.** Ordinals are spent like ids (3.5 amendment).
  Built: the strict expected-fail is retired; `test_r_trial_eq_holds_with_a_refused_trial_on_the_same_goal_store_history`
  (a refused trial on the live side and the same refused rows on the comparison home: equal) and
  `test_a_crash_mid_trial_spends_the_ordinals_as_a_refusal_does` (crash after the births, restart,
  `_finish_trials` retires them; the next batch takes ordinal 9).
- **RULED S, A+B 05:52Z: the projection table stays for now, sized from lifetime births.**
  `Grower.pose_taught` refuses, before the binding, a table that lacks any ordinal below
  `k_max x batch x floor(budget / batch)` (`G9_PROJECTION_TABLE_SHORT`, formula in the message). Why that
  bounds births, refusals included: every birth is charged by a spend row before any trial op and the row
  stands for a refused or concurrent trial and across a crash; a budget admits a batch only while
  spend + batch <= budget; a taught problem draws at most k_max budgets. `batch` is the first pose's
  (a re-pose naming another arm is refused by `pose_arm`); `budget` is the open row's, else the one
  `open_problem` would write (`Ledger.budget_for`, factored out of `open_problem`). An ordinal past
  the table still refuses loudly at the admit (`G9_PROJECTION_REQUIRED`). Reds:
  `test_a_table_short_of_the_lifetime_bound_is_refused_before_the_binding` (26 of 27: refused, nothing
  bound, no ledger row; checked red with the check removed) and
  `test_a_run_at_the_lifetime_bound_never_runs_out_of_projections` (budget 9, BETA planted 1, three
  budgets, every trial refused: 27 births on a 27-entry table, new teaching then refused, the gate admits
  nothing; a 28th admit by hand past the gate raises `G9_PROJECTION_REQUIRED`). Fixture default table
  in tests/test_one_grower_t6b.py `_pose_args` 54 -> 135 (a first problem's bound, 3 x 9 x 5).
  OWED DESIGN ROW (mine, after the fork merge; before any live Brain use of the fork or any scale claim):
  hash-derived projection keyed (seed, problem, ordinal), binding-schema change + migration rule, and a
  read-only count of posed bind rows carrying `projections` on a live-lake copy (expected 0).
- **TIMINGS (B; A's chat-wait addition), measured 2026-12-06 ~06:15Z, cloud box (4 cores,
  OMP/OPENBLAS threads 1), report only, fixture seed 9900, no board seed.** Fixture: ii.xor solved and
  held, ii.twin posed with it (one epoch, batch 9), solved after one committed trial; the slice is the two
  actors. Three runs. At **256 lines**: slice copy (`_g9_copy_slice`, once at the pose probe and once at
  `trial_open`) 0.043-0.051 s; commit (bracket + staged re-execution with real ids + digest check + swap,
  under `_r2_lock`) 1.09-1.15 s; a chat call that asks for the lock 1 ms into the commit waits
  1.09-1.15 s, i.e. the whole commit (the chat wait the scale row names). At **2,048 lines: NOT
  MEASURABLE AS BUILT.** The adapter's binding and the door accept only a 256-line feed
  (`G9_POOL256_WIDTH`), so no posed slice of 2,048 lines exists to copy or re-teach. Measuring it needs a
  2,048-line posed fixture, which needs that width check opened (a door/adapter change, not mine to make
  for a timing). Asked A+B: accept 256 only, with 2,048 owed to the overlay row (which lands before any
  Brain use anyway), or name a stand-in. The probe script is scratch, not committed (no .py under specs/).
- **Folds on the local merge 62d7a440 (all four reviewers, relay 06:11Z).**
  - MUST FIX (B, C, D): `_recover_commit_rows` compared commit rows with only `kind` stripped, so a
    recovered row (`recovered: True`) never equalled its body and another was appended at every later
    pose. Fixed: `recovered` is stripped too. Red widened: three restarts, each followed by a pose of
    both problems, leave exactly one `taught_commit` row for the close body (failed before the fix).
  - LOW (C, D): `CanonicalGrowthAdapter.trial_commit` settles the held ticket when the door raises
    (`_settle_ticket()`, then re-raise). Red `test_a_door_raise_in_the_commit_settles_the_held_ticket`
    reads the adapter at the raise, before the grower's discard (failed with the settle removed).
  - LOW (B): recovery runs at the problem's next pose, not at boot. No reader between a boot and that
    pose needs the commit row (the goal-store reconcile needs only spend coverage). Stated in the
    method's docstring.
  - Concurrency (A), parts (a) and (b) BUILT: a concurrent discard's trial row carries
    `concurrent: true`; `Grower._concurrent(pid)` counts them over the problem's lifetime; on a held pose
    every terminal state row (`UNSOLVED`, `CONTRADICTORY`, the a_max terminal) and the blocked /
    source-exhausted rows carry `concurrent_discards`; a paused row whose budget ran out
    (spend + batch > budget) with any concurrent discard carries reason
    `budget spent under concurrency` (state stays UNSOLVED: a new state name would touch every
    reader of the fold). The SOLVED decision is an attempt row and carries no count. Red: parametrized
    concurrent vs plain refusal on a one-batch budget. Part (c), whether a concurrent discard is
    charged at all, is owed (BATTERY-OWED-PR23.md).
  - A's condition (06:18Z): the ledger fold carries the state row's `reason` (`ProblemRecord.reason`)
    and `ProblemRecord.outcome` reports UNSOLVED_UNDER_CONCURRENCY apart from UNSOLVED; the N2 criteria
    gain a dated condition that its tallies read `outcome`. No src reader tallies ledger states today
    (searched instruments/ and growth/); the arm-side campaign states are not ledger rows.
  - Report-only `max_abs_out` (A+B 06:38Z): {unit id: largest |out|} of the segment going in, on every
    `taught_commit` row (as the row's own field, NOT in the close body: the door pins the close body's
    fields, and `_recover_commit_rows` strips it before comparing; a recovered row carries none, since the
    state at the close is not kept) and on every `taught_solve_snapshot` row. Gates nothing. Reds:
    `test_commit_and_snapshot_rows_report_the_largest_grown_out_weight_per_unit` (fixture outs do not learn,
    out_eligible is empty, so the values are 0.0; keys and equality to the actor are checked) and
    `test_max_abs_out_is_the_largest_magnitude_per_unit` (planted segment).

