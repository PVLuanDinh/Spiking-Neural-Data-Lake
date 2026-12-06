# DESIGN r0: the trial fork on the Brain's posed path (gate 10 of the posed retention block)

**Status: r0, 2026-12-06, DESIGN TEXT ONLY. Nothing is built. Nothing runs on a live home; the first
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

This is the "off-journal trial entry" the posed owner named in section 34 item 3. It is one function
beside `_g9_apply_source`, sharing its check code. It is not a second door: it can write only the trial
registry.

### 3.3 Fault (`trial_fault`), read before the commit

- **Committed side:** the committed slice's digest, or the chat learner's digest, differs from the open.
  That is VOID, as on the arm path.
- **Trial side:** a write outside the slice. The live reservoir fingerprint moved, the committed
  registry has a different set of keys, or a refused-actor entry changed. The trial is dropped and the
  door raises, as section 35 point 1.

### 3.4 Commit (`trial_commit`): one bracket in the journal, one handle swap in memory

The decision is the grower's, unchanged: the retention read on the TRIAL shows zero loss. The posed
commit is then:

1. **Bracket open.** One posed event, `trial_commit_open` {problem_id, n_ops, trial_digest_masked}.
2. **Staged re-execution.** Copy the committed slice (`_g9_snapshot` form) into a staged registry.
   Re-execute the trial's op list on it, in order, through the live door's own body, with each op's
   REAL event id:
   - one append per op, then the effect on the STAGED registry;
   - the real ticket is consumed by the bracket's `admit` op.
3. **Equivalence check.** The staged slice's digest, with event-id fields masked, must equal
   `trial_digest_masked`. The masked fields are a closed list: the reader learner's replay-memory ids,
   the port's `last_event_id`, the actor's `last_event_id`. A mismatch closes the R2 latch, drops the
   staged registry, and the bracket stays unclosed: VOID for the home, as a failed commit pass.
4. **Bracket close.** One posed event, `trial_commit_close` {problem_id, n_ops, unit_ids, epochs,
   solved, report}. It carries the body of the grower's `taught_commit` row (section 3.6).
5. **Handle swap.** The staged registry is installed (actors and population). Context is published
   once, and the chat cursor moves to the close event. The committed objects are never written in
   place before this point, so in memory the commit is all-or-nothing.
6. **Grower row.** The grower writes its `taught_commit` row (goal store), as today.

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

### 3.6 Crash rule (what a restart finds), one case per gap

| crash after | posed journal | goal store | restart does |
|---|---|---|---|
| trial ops only (no bracket) | nothing of the trial | births + spend, no commit/refused row | replay rebuilds the committed state; `_finish_trials` writes the unfinished-trial row and retires the units (exactly today's arm rule) |
| bracket open, before close | open + a prefix of ops | as above | replay SKIPS every event of an unclosed bracket (rule R-BRACKET). Boot appends one `trial_commit_abandoned` {open event id} (Q3). Then the row above. |
| close, before the grower row | closed bracket | births + spend, no commit row | replay applies the bracket. At the next pose the grower finds a closed bracket with no `taught_commit` and writes the commit row FROM the close event's body (no VOID: the state and the decision are both durable) |
| grower row | closed bracket | commit row | nothing to do |
| equivalence mismatch (no crash) | open, unclosed | no commit row | latch closed now. At restart the bracket is unclosed, so row 2 applies: the problem comes back at its last commit |

- **R-BRACKET.** An event is applied at replay iff it is outside every bracket or inside a closed one.
  - Skipping an unclosed bracket is atomicity, decided by the journal's own rows, so the replay rule
    still holds: replay applies what apply decided, and an unclosed bracket was never decided.
  - The rule "never skip a population change because a carrier is damaged" is a different case and is
    untouched.
  - A bracket can hold no op that is not a trial op (`bind`, `retire` and `solved` are refused inside
    one).
- **Order (Q2).** The bracket closes BEFORE the grower's commit row. The arm path writes the commit row
  first, so a crash leaves a detectable VOID. Here the close event carries the whole commit body, so the
  same crash is recoverable instead.

## 4. Reds (to be built with it; names provisional)

- **R-TRIAL-UNTOUCHED.** A trial changes no committed byte: committed slice digest, chat digest, live
  reservoir fingerprint and count, and the journal length are all unchanged after open, ops and discard.
- **R-TRIAL-EQ.** A committed trial equals the same ops applied through the live door with no fork, byte
  for byte (real ids on both sides).
- **R-MASK.** The masked-digest list is closed. Planted: an id field outside the list moves the masked
  digest, so the check is sensitive.
- **R-BRACKET (four cases).**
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
- **R-READERS.** Every existing reader of the posed journal knows or ignores the three new event kinds,
  before a row of them can exist (step 11's rule). An older build on a home with such rows is a one-way
  door, stated.
- Carried from the arm reds (section 34/35 list): faults named on both sides, uncopyable refused at the
  pose with no row, VOID on a committed-side write, and the mid-trial raise leaves the problem refused
  until re-posed.

## 5. What this does not do

- No warm read: held reads stay cold (gate 5 of the N2 criteria).
- No scale claim: whole-slice copies (section 34 item 2 owed).
- No admission onto a shared population: that is PORT-ADMIT-SHARED, whose admit path will call this
  commit, never a direct install (A+B order).
- No live use. The first Brain use is Luan's yes.

## 6. Questions for A and B

- **Q1.** Commit by staged re-execution (exact; the teaching runs twice) or by installing the trial
  objects with event ids rewritten? The second needs a proof that ids reach nothing beyond the closed
  field list, plus a rewrite red. My lean is re-execution: one door body, no id surgery.
- **Q2.** The bracket closes before the grower's commit row, with the close carrying the commit body
  (recoverable). The alternative is the arm order, commit row first (crash = VOID). My lean is close
  first.
- **Q3.** On an unclosed bracket, does boot append `trial_commit_abandoned` (one boot write, so later
  boots and readers see it settled), or does every boot re-derive the skip with no write? My lean is the
  write, as `_finish_trials` writes its unfinished-trial row.
- **Q4.** A refused trial's ticket is consumed at refusal. Alternatively it could be returned unconsumed
  for the next batch, but then the spend row would pay twice. My lean is consume.

## 7. Door-side points for the steps 6-8 owner (brain.py / posed door)

1. `_g9_trial_apply`: a new entry sharing `_g9_apply_source`'s checks; it writes the trial registry only.
2. Three posed event kinds (`trial_commit_open` / `_close` / `_abandoned`) in `posed_source`, with
   R-BRACKET in `_g9_replay_event` and the boot's abandon append.
3. Staged re-execution plus the handle swap at close (the 2d-ii staged-registry form), and the R2 latch
   on any failure inside the bracket.
4. The census red (`_door_flags`) widened to name `_g9_trial_apply` as a door, so its arguments are dict
   literals too.
