# Multi-problem posed port: design note (no code)

Date 2026-12-05. Branch `claude/f32-posed-fork-1205` (draft, uncertified). DESIGN ONLY: nothing here is
built, measured or claimed. First live use of this port, and lifting the live-home taught refusal, are the
owner's own decision each time. Read against F32 head d748b263; PR 23 was read at d13ffc98.

## 1. What exists today (read in code, cited by symbol)

- `readout/posed_problem.py::PosedActor` is ONE PROBLEM'S actor: its own learner
  (`OwnedPartDReader.learner`, built by `g5_part_d_cells._learner`, no plasticity stack), its own pool fork
  (`reservoir_fork`, taken at each `reset`), its own ordered unit segment (`factory["units"]`), feed matrix
  (`w_feed`, pool cells x units), output mask (`out_eligible`) and `GrownReturnPort`.
- `PosedActor.__init__` refuses a unit born for another problem: every birth row must carry
  `problem_id == factory["problem_id"]` ("wrong posing population"), and `require_admissible` is called with
  `known_unit=lambda uid: False`.
- `Brain._g9_publish_context(actor)` publishes ONE actor's context to the chat learner
  (`ixn._g9_context`, a single dict with one `problem_id`); `sync_actor_context` looks the owner up by that id.
  `chat_grown_drives` and `chat_grown_deposit` read that one context.
- PR 23's `retire` op refuses "retire of a unit another posed actor holds" (`Brain._g9_apply_source`).

So today the problem id SELECTS the units at read time, twice: by which actor is asked, and by which single
context the chat learner holds. That is the property this design removes.

## 2. Target properties

1. Every admitted, active unit drives at every read, whichever problem is being read or taught.
2. A problem's segment is BOOKKEEPING: who posed for the unit, which ledger paid, what the retention read
   covers. It never gates a drive, a deposit or a feed column.
3. Unit ids are unique in the lake, not per problem.
4. A later problem may reuse an earlier problem's units through its own output synapses and return rows.
5. Guard 2 (learned state cannot be erased by an admission) and restore cover every segment.
6. One design serves the posed door and the chat learner; no second port.
7. The single-problem case is byte-identical to today.

## 3. Shape

One port, owned by the Brain, replacing the per-actor unit tables:

- **Population**: one ordered list of units, lake order of birth (unit id ascending; ids are already
  lake-unique because they come from IMMORTAL birth rows). Each unit keeps its birth row, so its posing
  problem stays readable.
- **Segments**: `{problem_id: [unit ids]}` derived from birth rows at boot, never stored as a second source
  of truth, never consulted by `_effect`, `chat_grown_drives` or `chat_grown_deposit`.
- **Feed**: one matrix, pool cells x ALL units. A problem's admission appends columns; old columns are
  never resampled (the existing `expanded` check, applied to the whole population).
- **Outputs and mask**: `out` and `out_eligible` stay per unit x label. Labels are the one canonical
  vocabulary already required ("canonical ordered output vocabulary"), so no per-problem label table.
- **Return rows**: `(source, target)` rows keep their meaning (source = a learner answer, target = a unit id).
  A row may target any admitted unit; the row records which problem's teaching created it (bookkeeping).
- **Actors**: an actor keeps what is truly per problem: the reader's learner state, the episode clock, the
  pool fork, read and teach counts. It holds a VIEW of the port, not a copy.
- **The `wiring=` hook**: `GrownReturnPort.__init__` takes no wiring argument on any branch read (F32, PR 23
  d13ffc98, PR 31 e4bbf7d3), so the hook is new. Proposal: `wiring=None` on the port constructor, a pure
  function `(source_id, unit) -> bool` deciding whether a return row may exist. `None` means today's rule
  (any source to any attached target). The join work supplies a non-default function later; the port is
  built first with the default only, and the default path is the byte-identity red below.

## 4. Brain side

- `_g9_publish_context` publishes the PORT, not an actor: all units, all afferents, one `t_post_g`, the mask.
  The `problem_id` field leaves the chat context (or stays as a provenance list that nothing branches on).
- `sync_actor_context` writes updated output weights back to the port; the "live context lacks its real
  owner actor" lookup goes away with the single owner.
- `_g9_replay_event` / `_g9_apply_source`: `admit` and `retire` act on the port. The retire refusal
  "a unit another posed actor holds" must be LIFTED ON PURPOSE in the same change, with its own red, because
  under this design every actor reads every unit by construction; what replaces it is the retention read
  (PR 23) deciding whether a retire harms a held problem.
- `PosedActor.__init__`'s "wrong posing population" check becomes: every unit has a same-lake birth row for
  SOME registered or generated problem. `known_unit` stops being constant False.
- One `t_post_g` for the population: today it is per factory and must exceed every unit's window. With one
  port it is the maximum requirement over all units. OPEN: a later admission with a longer window would
  change the read time of earlier problems. Proposed rule: `t_post_g` is fixed at the first bind and a unit
  whose window does not fit is refused at admission. To be decided before build.

## 5. Reds owed (each constructed to fail first)

- R-ALL-DRIVE: with two problems bound, silencing a unit born for problem B changes a read of problem A
  that depends on it; and a read of A is byte-identical whether it is asked through A's actor or with the
  actor order swapped. Red arm: a build where segments gate the drive must fail this.
- R-ID-NEVER-SELECTS: static and dynamic. Static: no branch on `problem_id` inside the drive, deposit or
  feed path (a scan with one planted positive). Dynamic: relabel every unit's posing problem in a scratch
  copy; reads and deposits are byte-identical.
- R-SINGLE-IDENTICAL: one problem, default wiring: actor state, port state, lake rows and reads are
  byte-identical to the current single-actor build on the same seed and events.
- R-REUSE: problem B, taught after A, gains a nonzero output weight on a unit born for A, and A's retention
  read is taken before and after.
- R-GUARD-2-ALL: an admission for B cannot change any learned weight, trace, pending arrival, feed column
  or mask row of a unit born for A (the `expanded` checks over the whole population).
- R-RESTORE-ALL: fresh-process boot restores every segment; a snapshot missing one problem's units is
  refused, not repaired.
- R-RETIRE-SHARED: retiring a unit that another problem's read depends on is caught by the retention read,
  not by the lifted refusal.
- R-WIRING-DEFAULT: `wiring=None` and an always-true function give byte-identical ports; an always-false
  function yields no return rows and says so.

## 6. Disclosures and risks

- Shared units make forgetting possible where it is impossible today: teaching B moves output synapses and
  return rows on units A reads through. This is the same family as the 2026-12-05 retention finding on the
  stacked learner; here the posed learner has no stack, so the routes are the unit `out` weights, the return
  rows and the shared label neurons only. The retention read must exist on this port before any second
  problem is bound outside a fixture.
- Per-problem learners stay separate in this design (9 label neurons each). Whether problems should also
  share ONE learner is a different decision and is not taken here.
- Cost: a read computes a latency per unit, so it is linear in ALL admitted units, not the problem's own.
  At 1e6 units a pure-Python pass per turn is not usable; the feed matrix is pool x units dense float64
  (256 x 1e6 x 8 bytes = 2 GB). Both need a sparse feed and a vectorized latency pass before scale; named,
  not designed here. Measure at 1e3, 1e4 and 1e5 units before choosing.
- F32 + PR 23 need the one-line `reservoir_of` port in `PosedActor.retired` when stacked (found by trial
  merge; whoever lands second carries it).
- Seeds: none used. No number in this note is a result.

## 7. Build order (when approved)

1. The port object with default wiring, single-problem byte-identity red first.
2. Brain publication and sync on the port; lift the retire refusal with R-RETIRE-SHARED.
3. Two-problem fixture on a scratch home: R-ALL-DRIVE, R-ID-NEVER-SELECTS, R-REUSE, R-GUARD-2-ALL.
4. Restore and replay (R-RESTORE-ALL).
5. Cost read at three sizes. First live use waits for the owner.
