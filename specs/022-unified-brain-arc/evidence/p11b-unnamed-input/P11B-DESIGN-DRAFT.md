# P11b: who answers an input that names no problem, design d1 (2026-12-14; d0 + lens A/B folds, built)

Status: d1, UNCERTIFIED. Lens A and lens B: CONFIRM WITH FOLDS on d0 (e3339514f); every fold is taken below
(record: `P11B-REVIEW-1214.md`). R1 is built on this branch. Pre-data: no run, no seed, no live use. Engine design d2.8 row P11b (K4).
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

*Withdrawn in d1 (lens B):* d0 claimed a second, restart order-dependence. It is not true as built: the checkpoint
encodes `_g9_context`, replay before the checkpoint returns early and later posed events reset it, so a live and a
restarted brain hold the same context (`test_posed_checkpoint_and_pending_event_survive_real_restart` asserts that
parity). What does survive a restart is the leak itself: the restarted chat still consults the last posed actor.

Lens B's probe on e3339514f (scratch home): with one grown unit whose out-weight is 1e4 on a non-baseline label,
`route_text` changed label right after the bind, and one `brain.brain.teach(...)` changed both `actor.units` and
`factory["units"]`.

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

Three lines in `engine/brain.py`, nothing else in production code:

1. `_g9_publish_context(actor)`: keep the carrier update (`_g9_carriers`, which the checkpoint needs) and set
   `self.brain._ixn._g9_context = None` instead of the actor's context. The posed door's named effect never used the
   chat context (`_effect` reads through the actor's own reader), so the named path is unchanged.
2. `_g9_replay_event`: the same for replay (`staged._g9_context = None`), so live and replayed brains agree, and a
   checkpoint taken between events always holds None.
3. `_g9_stage_registry`: drop a context that a pre-R1 scratch checkpoint still holds, at boot (lens B fold 3),
   since the non-posed replay path never clears it.

`chat_grown_drives`, `chat_grown_deposit` and `sync_actor_context` stay as they are; each returns at once when the
context is None. Stated plainly (lens A fold 3, P3): under R1 no production path sets a context, so in production
these three are DORMANT: `chat_grown_drives` adds zeros and the other two return at once. They are reached only by
named reads that install a context themselves (tests, and any instrument that says so). Disposition: dormant pending
R2 (section 6), which either wires them as its router's chat side or deletes them. Lens A asked that the rule
census entry (`tools/rule_census.json`, `readout/posed_problem.py::chat_grown_deposit`) carry this; that entry records
the rule's locality ("delegated", gradient-claim gate), which R1 does not change, so the dormancy is recorded here and
in the PR, not in the census. No new API is added: a named chat-side read sets `_ixn._g9_context = actor_context(actor)`
itself.

**Correction, dated 2026-12-23 (reviewer B, PR 171).** A named chat-side read must not install `actor_context(actor)`
directly: that skips the mask that keeps chat from writing into a solved problem's grown units. It installs
`Brain._g9_actor_context(actor, actor_context)`, the one home of that mask, the port's mask and the two refusals. What the
first live caller owes is in `docs/handoff/BATTERY-OWED-f32.md`, row SOLVED-SYNC-GATE.

## 4. Reds and changed tests

New file `tests/test_p11b_unnamed_input.py` (pool tier, private scratch brain, same helpers as
`tests/test_g9_posed_actor.py`):

- **P11b-R1 (answer).** Bind a posed actor whose grown units drive a non-baseline label strongly; teach it once through
  the posed door. A chat `route_text` on an unrelated line equals its value before the bind. Red on R0 (the grown
  units flip it), green on R1.
  The same test then installs the actor's context by hand (a named read) and the answer DOES flip, so the red is not
  vacuous.
- **P11b-R2 (no out-of-trial write).** After a posed teach and a checkpoint, run one chat teaching turn
  (`brain.brain.teach`, the R2 chat path) with the label the grown unit drives. The actor's `units` (out-weights
  included), its `factory["units"]` and the chat learner's `_g9_carriers` are identical before and after; then a
  fresh process REPLAYS that chat event and its carriers still equal the pre-turn ones (lens A fold 5). Red on R0
  (`chat_grown_deposit` + `sync_actor_context` move them), green on R1.
- **P11b-R3 (restart).** Bind, teach, checkpoint, restart (lens A fold 6, lens B fold 2): the restarted state equals
  the live one AND holds no posed context. On R0 the parity half passes and the no-context half reds.
- **Named path unchanged.** The posed door's own answer to its teach and read sources is the same on R0 and R1 (the
  existing `tests/test_g9_posed_actor.py` posed tests stay green unchanged, except the one below).

Changed test: `test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not` read the return path's
effect through chat with no name (R0), and its neutered read went through `brain._g9_publish_context(actor)`, which
under R1 installs None and would make the neutered control equal baseline for free (lens A fold 1, lens B fold 1). Under
R1 it sets `brain.brain._ixn._g9_context = actor_context(actor)` itself for the pre-teach read, the intact read and
the neutered read (after `return_neutered = True`), and clears it at the end. Its claim (a learned return changes a
grown output that the untrained and random controls do not) and every assertion are unchanged.

**OWED to the G5 owner (lens A fold 2).** That test shows the return path through a chat-side named read only. A
production assertion that the return path changes the posed door's OWN next answer (a posed `read` with the return
intact against `return_neutered=True`) is PD-R4, which belongs to D2 and has not run (engine design d2.8 row P11c).
This design does not add it.

Planted check of the reds (done, 2026-12-14, on e3339514f, R0 code, scratch home): R1 failed at the answer
(`'GREET' == 'INTEROCEPT'`: the grown unit flipped the unnamed answer); R2 failed at `actor.units` (out-weight
10000.0 -> 10000.022 after one unnamed chat turn); R3 failed at the no-context assertion (parity half passed, as
lens B predicted). On R1: the three reds and `tests/test_g9_posed_actor.py`, `test_g9_growth_adapter.py`,
`test_g9_live_home_boot.py` pass (37 tests).

## 5. What this does not claim

- Nothing about whether chat SHOULD ever use grown units; that is R2 and waits.
- Nothing on the live lake changes (no posed actor exists there).
- No G9, G5 or G3 result moves: no deciding read has run with chat reading grown units, and lens B found no
  production instrument that reads chat while an actor is bound (growth_loop and the census go through the posed
  door only). Any dev look that did is to be re-read under R1 before it is cited.
- G10 is affected in text (lens A fold 4): the G10 selection-learning row's S1 arms "switch only the GROWN output
  deposit (`chat_grown_deposit`)" (`g10-selection-learning-row-DRAFT`), and the G10 live-retention read names the
  chat sync path as its hazard (`g10-live-retention-read-PREDATA`). Under R1 that deposit fires only on a named read,
  so both drafts must name their context, or carry a dated line against R1, before they freeze.

## 6. R2 (a router) preconditions, recorded only

Not designed here. Before any pre-registration: (a) a G5 return-path owner is started (settled default); (b) P9e's
stage-1 reader is adopted, so the router chooses among one kind of reader; (c) the gap-iii out-of-trial guard is
built, so a router can never write into a solved actor; (d) G10 rung C's routing record, since composition is a
router over solved actors; (e) a cost row in G11 (a router that scores every posed actor per chat turn is O(actors)
per turn); (f) it is charged against R1 by a neuter A/B (P3) with a fresh-process red in the form of G-R9 (vi);
(g) a P4b red: a router's answer never moves the held answers of any solved actor (the gap-ii retention read). Its
incumbent is R1 (G0's learner), per plan row G0.

## 7. Review

d0 reviewed by lens A (plan and owner-goal) and lens B (skeptic, code as built), both CONFIRM WITH FOLDS; folds
taken in d1 as listed in `P11B-REVIEW-1214.md`. d1 and the build go back to both lenses for a hash confirm.
