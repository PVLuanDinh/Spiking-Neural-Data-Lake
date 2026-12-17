# Multi-problem posed port: design note (no code)

> **F32 scope (2026-12-06, A+B):** every F32 claim in this record holds for the POOL only. The return port's afferents carry across taught episodes today (pin d2d80eef); the boundary rule is owed (design row RETURN-EPISODE-BOUNDARY in docs/handoff/BATTERY-OWED-f32.md).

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

## r2 (2026-12-05 16:50Z): folds signed by reviewers A and B (design text only; nothing live)

Reviewer findings relayed by the coordinator, not owner words. Where r2 and sections 1 to 7 differ, r2 wins.
Losing positions recorded: A's "content rule alone", B's "replay / consolidation off".

1. **Red renamed** to "problem id never selects UNITS". Plain statement of what stays selected: on the posed
   door the frozen readout (the per-problem learner, 9 label neurons) is STILL chosen by problem id. One
   shared learner is not decided now; it waits for the shared-weights testbed.
2. **`wiring=None` accepted, tightened.** The predicate's identity is stored in port state; restore refuses a
   different one; the brain cannot write it. It is consulted only when a return row is CREATED, the result is
   recorded in the row, and it is never re-evaluated at a read. It governs return rows only. Relation to the
   grown-reads-grown links of PR 45: ONE wiring mechanism; this port does not add a second (P2). I have not
   read PR 45; that sentence is the reviewers' requirement, to be checked against its code before build.
3. **No gap in protection.** The retire refusal and the "wrong posing population" check lift ONLY in the same
   change that makes the retention read binding on this port: no commit with neither in force. A retire of a
   shared unit is judged by the read over EVERY solved problem before it commits. "Wrong population" becomes
   a same-lake birth row plus the guard-2 birth-field compare.
4. **`t_post_g`** is a declared port constant, set by a stated rule with headroom, recorded in the lake at
   first bind. Every "window does not fit" refusal is counted and reported. Do today's per-problem values
   agree? NOT VERIFIED: it is a factory input supplied by the caller; the one literal found under src is 15.0
   (`instruments/replay_hydration.py`). If two problems carry different values, R-SINGLE-IDENTICAL cannot hold
   for both, so the build's first step is a census of the values in use; the red is then stated per value.
5. **Chat route (HIGH).** `chat_grown_deposit` would deposit onto every problem's units. Chat deposits onto
   port units are OFF by default, with a red. Turning them on requires the binding retention read to cover
   chat-taught answers in both directions, plus a fixed-probe-set red on chat answers. Restore covers the
   whole port (outputs, return rows, pending arrivals) and the taught problem's learner.
6. **Build order, missing line.** The port's first read outside a fixture waits for the selective readout
   contest, which gains a required reading: "held items lost".
7. **Protection shape.** A growth batch and its teaching run on a FORK; held problems are served from the
   last committed state; the binding item-by-item zero-loss read is taken at commit; a unit under trial does
   not drive held reads before commit; a refused commit discards the fork (an ordinary failed trial, not a
   fault). The fork copies only what the trial touches; a whole-learner copy per batch goes on the owed scale
   list. This amends target property 1: every COMMITTED active unit drives at every read. Candidate admission
   rule, NOT adopted (a PR 23 fixture tests it): no new unit reads an always-on filler line.
8. **Scale.** Summation order is fixed (unit id ascending over firing units) so an indexed pass can be
   byte-identical later. Cost is read at 1,000 / 10,000 / 100,000 units before any use outside a fixture.
   OWED (dated 2026-12-05): a sparse feed, and skipping units that cannot fire.
9. First live use of the port stays the owner's own yes.

Added reds: R-CHAT-OFF (a chat deposit moves no port unit by default); R-NO-GAP (no commit in the series has
both the old refusals and the binding read absent); R-TRIAL-INVISIBLE (a unit under trial changes no held
read before commit); R-WIRING-IDENTITY (restore with a different predicate is refused).

## r3 (2026-12-05 17:18Z): folds signed by reviewers A and B, two rounds (design text only; nothing live)

Source: new rows on PR 23 (a28f8e59). They showed that a unit rule alone protects nothing on a shared
stacked learner. Numbers below are PR 23's, on dev seeds; none was measured on this port.

1. **Admission assertion: necessary, never sufficient.** Required for the port's first read outside a
   fixture: every new unit is asserted silent on every held text when it is admitted. On the PR 23 fixture
   it protected nothing without a rule keeping teaching deposits off what held texts read. Every candidate
   the assertion refuses is counted and reported.
2. **What this port has and lacks.** The per-problem learners' rows are not shared (separate stack-free
   readouts), so that route is absent for them; that protection comes from the id selecting the readout, the
   limit already named. The shared grown outputs and return rows are a route of the same kind and are
   UNMEASURED here; a row on the stack-free learner is owed before any statement about this port.
3. **NEW DEFAULT RULE: a held text's units take no later deposit.** Output synapses and return rows of any
   unit a held text reads through take NO deposit from a later problem's teaching. The freeze takes effect
   when a problem is solved and is written as a row at that point: frozen is a fact in the lake, not
   inferred from which actor asks. Units of a problem still being learned stay trainable. A later problem
   reuses an old unit only by a NEW unit reading it (the PR 45 grown-reads-grown links), never by retraining
   it, so the port's reuse depends on that work. The reuse red is rewritten: reuse goes through a link, and
   the old unit's outputs are bit-identical afterwards. The default may be relaxed later by a dated
   amendment if a fixture shows direct reuse passing the commit read. The binding commit read (r2 item 7)
   stays behind the rule.
4. **Shared learners.** Any shared learner (chat, the arm path, G10's learner) also needs the own-lines
   deposit rule; without it every held item was lost on six of six dev seeds, with or without the assertion.
5. **Pins.** The assertion runs before any birth row (a refused candidate spends search and leaves no
   permanent row). A batch is exactly nine passing units. All candidates drawn to reach nine are counted as
   evaluations on the spend row, with a stated cap on draws per batch.

Not adopted: "the commit read is the only cover"; a "not fewer" progress gate at commit (withdrawn: no
progress gate at commit, reads are report-only).

### r3 additions (2026-12-05 17:22Z): reviewer B's confirm of the r3 text (reviewer A's reading still to come)

1. **Where they differ, r3 wins over sections 1 to 7 and r2.** Section 2's target property 4 and section
   5's R-REUSE still describe direct reuse through the later problem's own output synapses. r3 item 3
   forbids that by default; read both as replaced by "reuse through a link, old unit's outputs
   bit-identical afterwards".
2. **Own-lines rule, paired form (item 4).** A row rewrite touches only the lines the deposit touched. It
   is never "no deposits on the always-on lines" by itself: that form alone was shown harmful.
3. **"A unit a held text reads through" (item 3).** Any unit that fires on any taught text of the solved
   problem, whichever problem it was born for, worked out when the problem is solved. This decides which
   rows the freeze writes. (Reviewer B's reading; an amendment follows here if reviewer A's differs.)
4. **Risks, two dated facts (PR 23, six dev seeds, not this port).** The grown route is confirmed: masking
   the new units out of held reads gave zero loss at every read. The lines form and the firing form each
   held zero loss only beside the own-lines rule; alone each lost every held item.

### r3 additions, part 2 (2026-12-05 17:23Z): reviewer A's confirm (no further round)

Source for every count below: PR 23 at 009a536f, the "What the counts say" list (points 2, 3, 4, 7, 8) and
the follow-up rows Ca, Fa, Fe in its one-grower fold record (evidence file one-grower-t6-fold-1205.md, on
that branch only). Six dev seeds, a 27-unit / 180-epoch fixture; not this port. Where this part and
"r3 additions" item 4 differ in wording, these counts are the statement.

1. **Paired own-lines rule in full.** A row rewrite touches only the lines the deposit touched, or the
   bias is frozen. Never a filler mask on the label rows alone: the nofill result, harmful alone, is why.
2. **Precedence.** Where r3 differs from an earlier section, r3 wins. SUPERSEDED by r3 item 3: section 2
   target property 4 and red R-REUSE in section 5.
3. **r2 item 7's "candidate admission rule".** "No new unit reads an always-on filler line" is now the
   source-side candidate cell in the PR 23 fixtures. It is not a port rule.
4. **Fork before any Brain use.** The in-place trial is acceptable on the arm path only. It does not carry
   over: a Brain trial runs on a fork (r2 item 7).
5. **Risks, two dated facts.**
   (i) The grown route is confirmed. With the frozen rows held and the new problem's units masked out of
   held reads (cell B), nothing was lost at any of 1080 epoch reads; the mask is diagnostic only. The
   drives on the empty text grew from 1.6 to 2.7 at the first epoch end to 48 to 149 at the end.
   (ii) The lines form (cell A) held worst loss 0 on all six seeds but forbids reuse. The firing form with
   the own-lines rule (Fe) lost 0 at every read while refusing 16 to 24 of 27 drawn units. A unit rule
   alone (Ca, Fa) lost all 8 held items on all six seeds from the second admit on.
