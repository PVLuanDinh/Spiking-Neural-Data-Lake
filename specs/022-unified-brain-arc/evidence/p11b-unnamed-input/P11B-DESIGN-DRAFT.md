# P11b: who answers an input that names no problem, design DRAFT d0 (2026-12-14)

Status: DRAFT, UNCERTIFIED, not frozen. Pre-data: no run, no seed, no live use. Engine design d2.8 row P11b (K4).
Written by the cloud thread "Write the P11b G0-route design" on branch `claude/project-thread-h28mom` (off PR 79,
`claude/project-thread-6o3uf8` at 27d1b72ea). Every quoted line names its source; anything not settled is marked
**OWED**.

## 0. The question and what is already settled

The posed door names its problem (`problem_id` on every posed source). A chat turn names none. Row P11b asks which
reader answers such a turn, and what it may touch.

Settled by the owner decision block of 2026-12-14 (`PLAN-FINAL-2026-09-02.md`, "Owner decisions settled as
recommended (2026-12-14)", item P11b, both reviewers of the finish thread):

> Interim default: chat stays on G0's learned route; posed readers answer only when the input names their problem.
> Any router is a new mechanism and waits for a G5 return-path owner.

Plan row G0: "The repaired learner is the incumbent every later G row must beat." (`PLAN-FINAL`, line 1694).

Approved in the same block (item "Out-of-trial deposit guard", gap iii): "any out-weight write to a unit in a solved
actor's freeze set outside a trial is refused".

This design therefore does not reopen the choice. It asks whether the code as built does what the settled default
says, and writes the smallest change and reds that make it true.

## 1. Finding: the code does not follow the interim default (scratch homes only)

Read on 27d1b72ea (same code on `main` 697c0961b):

1. After every posed event (bind, admit, teach, read, reset), the owner installs that actor's grown population into
   the CHAT learner: `Brain._g9_apply_source` calls `self._g9_publish_context(actor)` (`engine/brain.py` ~6053), which
   sets `self.brain._ixn._g9_context = actor_context(actor)` (~5882). Replay does the same for the last replayed posed
   event (`_g9_replay_event`, ~5968: `staged._g9_context = actor_context(actor)`).
2. From then on, every chat answer adds that actor's grown drives:
   `InteractionLearner._argmax_label` (`readout/interaction_learning.py` ~503-507) calls `chat_grown_drives`.
   `respond`, `route_text`, `Brain.respond`'s learned route and `LiveBrain.route` all read through it.
3. Every chat deposit writes into that actor's grown out-weights: `_deposit` (~562) calls `chat_grown_deposit`
   (`readout/posed_problem.py` ~959), and after the turn the owner copies the changed weights back into the actor:
   `_g9_sync_context` -> `sync_actor_context` (`posed_problem.py` ~870; called from the R2 chat path, `brain.py`
   ~6533, and from replay of every non-posed event, ~5924).

So, today, an input that names no problem is answered by G0's learner PLUS the grown units of whichever posed
problem was touched last, and a chat turn that teaches moves that problem's grown out-weights. That is an
unregistered router ("last posed event wins"), which the settled default rules out, and it is an out-of-trial write
into a posed actor, which the approved gap-iii guard will refuse once that actor is solved.

Scope of the finding. Posed events are refused outside an isolated home (`require_isolated_home()` in
`_g9_apply_source`), so the live lake has no posed actor and its chat path is unaffected: `_g9_context` is None
there. The leak exists in scratch brains only: the G9 campaign, the G5/G3 instruments that bind actors, and tests.
Those are exactly where G-R9 reads "the brain's own next answer" and the retention endpoint, so it matters before any
G9 seed. No registered datum was read for this finding; it is from the code.

A second, smaller inconsistency follows from the same line: the chat checkpoint encodes `_g9_context`, and replay
sets it from the last replayed posed event but a bounded boot from a checkpoint with no posed event after it keeps
whatever the checkpoint held. Pre- and post-restart chat answers then depend on where the checkpoint fell (G-R9 (vi)
reads answers across a restart).

## 2. Options

| id | rule for an unnamed input | what it costs | status |
|---|---|---|---|
| R0 | Keep as built: chat consults, and teaches, the last-touched posed actor's grown units | Order-dependent answers; chat writes into posed actors out of trial; contradicts the settled default and gap iii | rejected |
| R1 | G0's learned route only. No posed actor's grown units join a chat answer or receive a chat deposit. Posed readers answer only through the posed door, which names the problem | Chat loses access to grown units in scratch brains (it never had it on the live lake). The return-path software positive must name its read (section 4) | **recommended; build now** |
| R2 | A router: pick among posed readers (or compose them, G10 rung C) for an unnamed input, by a margin or confidence read | A new mechanism (P2: one survivor per job), needs the P9e reader choice, a G5 return-path owner, its own pre-registration and reds | parked by the settled default; section 6 lists its preconditions only |

Why R1 and not a softer R1' (chat reads grown units but never deposits into them): a read-only R1' still lets the
last posed event change chat answers, so it is still "last event wins" for the answer, and still order-dependent
across a restart. R1' is a router without a design. The settled default says chat stays on G0's route.

What R1 does not remove. Connection 6 (the return path, row P11) is untouched: the posed actor's OWN read uses its
port (`PosedActor._effect`: `afferents = self.port.context(...)` before `segment_psp`), so the return path still
changes that problem's next answer and next attempt, which is where G-R5 and G-R9 (ii) read it. R1 only stops the
return path's effect from leaking into turns that name no problem.

## 3. The build (R1)

Two lines in `engine/brain.py`, nothing else in production code:

1. `_g9_publish_context(actor)`: keep the carrier update (`_g9_carriers`, which the checkpoint needs) and set
   `self.brain._ixn._g9_context = None` instead of the actor's context. The posed door's named effect never used the
   chat context (`_effect` reads through the actor's own reader), so the named path is unchanged.
2. `_g9_replay_event`: the same for replay (`staged._g9_context = None`), so live and replayed brains agree, and a
   checkpoint taken between events always holds None.

`chat_grown_drives`, `chat_grown_deposit` and `sync_actor_context` stay as they are: each already returns at once when
the context is None. They stay reachable as modules (the dormancy gate reads imports, not values), and a later R2
design may use them. No new API is added: a test or instrument that wants a NAMED chat-side read of one problem's
grown units sets the context itself, as `test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not`
already does for its zero-born and random controls.

## 4. Reds and changed tests

New file `tests/test_p11b_unnamed_input.py` (pool tier, private scratch brain, same helpers as
`tests/test_g9_posed_actor.py`):

- **P11b-R1 (answer).** Bind a posed actor whose grown units drive a non-baseline label strongly; teach it once through
  the posed door. A chat `route_text` on an unrelated line equals its value before the bind. Red on R0 (the grown
  units flip it), green on R1.
- **P11b-R2 (no out-of-trial write).** After a posed teach, run one chat teaching turn (`Brain.teach` / the R2 chat
  path) with a label the grown units are eligible for. The actor's `units` (out-weights included) and its
  `factory["units"]` are byte-identical before and after. Red on R0 (`chat_grown_deposit` + `sync_actor_context`
  move them), green on R1.
- **P11b-R3 (restart).** After a posed event, a fresh process (the existing restart helper) gives the same chat
  answer as before restart on the R1 line, and `_ixn._g9_context` is None in both.
- **Named path unchanged.** The posed door's own answer to its teach and read sources is the same on R0 and R1 (the
  existing `tests/test_g9_posed_actor.py` posed tests stay green unchanged, except the one below).

Changed test: `test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not` read the return path's
effect through chat after `_teach` with no name (R0). Under R1 it names its read: it sets the actor's context
(`actor_context(actor)`) for the intact read, as it already does for its neutered, zero-born and random reads, and
clears it after. Its claim (a learned return changes a grown output that the untrained and random controls do not) is
unchanged. Its docstring gains one line saying the read is named.

Planted check of the reds (before the fix): each red is run on the R0 code and must fail; the record says so with the
failing assertion.

## 5. What this does not claim

- Nothing about whether chat SHOULD ever use grown units; that is R2 and waits.
- Nothing on the live lake changes (no posed actor exists there).
- No G9, G5 or G3 result moves: no deciding read has run with chat reading grown units. Any dev look that did read
  chat with a posed actor bound (none found on this branch) is to be re-read under R1 before it is cited.

## 6. R2 (a router) preconditions, recorded only

Not designed here. Before any pre-registration: (a) a G5 return-path owner is started (settled default); (b) P9e's
stage-1 reader is adopted, so the router chooses among one kind of reader; (c) the gap-iii out-of-trial guard is
built, so a router can never write into a solved actor; (d) G10 rung C's routing record, since composition is a
router over solved actors; (e) a cost row in G11 (a router that scores every posed actor per chat turn is O(actors)
per turn). Its incumbent is R1 (G0's learner), per plan row G0.

## 7. Review

**OWED**: lens A (plan and owner-goal) and lens B (skeptic, code as built) confirm or fold. Record:
`P11B-REVIEW-1214.md` in this folder.
