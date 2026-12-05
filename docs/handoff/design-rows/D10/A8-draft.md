
## Amendment A8 (2026-11-07 13:30 CST, builder-2; reviewer-4 #9297 ruling on blocker #9265; ARC8; before any probe, pilot or campaign data)

Append-only; the 76,140 B above (sha256[:12] c52b66a50a2f) is an exact prefix. Where A8 conflicts with A7 or
anything above, A8 governs. D10 is OUT of ARC7 (D-412) and re-lands in ARC8. Nothing has run on the A8 design.

### A8.0 Why A8 exists (blocker #9265)
As built (pilot.py ccea08e4a9b6), the posed teach deposits on the actor's own Part D learner, whose `_g9_context`
is None, so `chat_grown_deposit` is never reached (interaction_learning.py:562-565). Every grown `out` stays 0.0
after teach on both trees (out_probe_wt.json 5946446c662f, out_probe_ctl.json ebef0b724885: 0 deposit calls).
`chat_grown_drives` = sum(out*phi) (posed_problem.py:949-959), so every A4.8 gap is 0 by construction and the pilot
could only read REVERT. reviewer-4 refused (A) (a born non-zero out: a birth-made signal, P1 constant, against
A7.2) and accepted (B) as B1-B6, written below.

### A8.1 B1: why the preferred route cannot work, and the route used
- **B1 preferred route (the actor's own teach deposit reaches `chat_grown_deposit`) cannot work.** The actor's
  learner is built with n_in = PD_H = 256 (g5_part_d_cells.py:77; posed_problem.py:92). Grown units, `out` and
  `_chat_context` are typed to the 52-input Brain chat learner: `_chat_context` requires `ixn.n_in == 52`
  (posed_problem.py:899-905, "typed Brain chat52/grown return context"). Setting the context on the actor learner
  is refused before any deposit, and it also refuses every actor answer (first caller `_argmax_label`). Without
  that refusal, `latency(unit, code)` would read 52 weights against the first 52 of 256 pool ranks: the wrong
  input space. The response spaces match (labels == `_IXN_INTENTS`, 9 labels), so `out_eligible[k][li]` is not
  the obstacle; the input space is.
- **No new rule, no new src call site.** Running the deposit body on the actor learner, or adding a call in
  `PosedActor._effect`, would be a second call site of the rule and D10 code under B2; A8 takes neither.
- **Route used (the B1 fallback reviewer-4 allowed).** In the shared TRAIN phase only (pilot `child_train`), after
  each `brain.learn_part_d_episode(...)` teach episode, the harness calls the brain's own chat learner once per
  turn of that episode: `brain.brain._ixn.learn_turn(turn.text, turn.label, feedback=turn.label)`. At that moment
  the brain has just published the actor's INTACT context (brain.py:5694 `_g9_publish_context`; the actor's
  `return_neutered` is False in train, pilot.py:122/:465). The existing chain then runs unchanged:
  `learn_turn` -> event sink -> brain.py:6134 `ixn._apply_turn` -> `interact` -> `_deposit` -> `chat_grown_deposit`,
  then brain.py:6135 `_g9_sync_context` -> `sync_actor_context` (posed_problem.py:870-892), which writes the
  updated units back onto the actor (`actor.units = updated`; `actor.factory["units"]` re-pinned) after
  checking that no immutable field changed. `out` then travels in `actor.state_dict()` to the eval children.
- **This is harness code, not src.** pilot.py changes only; no src file changes for A8. If review finds any src
  change is needed, it is D10 code on its own sha (B2), never a pilot-only patch.

### A8.2 B3: the out-teach is not an arm variable, by construction
- The pilot already trains ONCE per (tree, seed, problem) in `child_train`, with `return_neutered=False`, and saves
  one actor state (digest pinned). The intact, neutered and plant arms in `_eval` only READ that one transplanted
  state (`require_same` digest before eval). The A8 out-teach sits inside that single train, so every arm reads the
  same `out`: B3 holds by construction, not by a post-hoc digest.
- Same paired event_ids (A5), same teach episodes, same rewards and seeds feed both arms because the arms share one
  train; the neuter acts only at read time, removing only D10's return coupling.
- **Disclosed.** Inside train, the chat deposit's afferents come from the INTACT context, so the learned `out`
  depends on the return port's train-time state. That is the same for every arm of a cell. It is not the same
  across trees (WT has D10's coupling, CTL does not), which is the comparison D10 makes.
- **Byte-identity, as read here (reviewer-4 to confirm at GO).** Within a tree and cell: one train, so the `out`
  read by every arm is byte-identical; the eval child asserts the transplant digest (already in pilot.py) and also
  logs sha256 of canon(out of every unit) per arm, VOID on any mismatch. Across trees: the same harness call on a
  different brain, so `out` differs; it is logged, not compared. The event_id is writer-assigned, so identity is
  asserted by digest, never assumed.
- **Disclosed: lost chat-learner learning.** Each eval child builds a fresh `make_brain(seed)`. The chat learner's
  own `w` changes from the A8 `learn_turn` calls are discarded by design; only the grown `out` (and the return
  port) travel in the actor state. The eval-time `route_text` reads an untaught chat `w` plus `chat_grown_drives`.

### A8.3 B4: zero-born stays
`out` and every return row are born at 0.0 (A7.2), on both trees. A7.2 C1 (before teach, intact answer == neutered
answer on every on-target text) still runs before the first teach episode and VOIDs on mismatch.

### A8.4 B5: the new known positive, shown before data, on both trees
- **KP-out.** On the pilot fixture, through the A8.1 route inside `child_train`: `chat_grown_deposit` calls >= 1
  during train AND post-train out_max > 0 on the ACTOR state that is saved, on WT and on CTL. The earlier probe
  showed the chain on WT only (KP2: 1 call, out 0 -> 0.02834); CTL is unshown and must be shown.
- If KP-out fails on either tree, the pilot is VOID. There is no fallback to (A). If it fails on both trees, the
  disposition becomes (C), a design-stop (reviewer-4 #9297).
- **Asked of reviewer-4 at GO:** the ruling says "through the pilot's own teach path". Under the fallback route the
  deposit runs on the brain's chat learner inside the pilot's train loop, not inside the actor's `_effect`. Please
  confirm that KP-out as written satisfies B5, or name the change.

### A8.5 B6: per-cell logging, and out = 0 is VOID
Per cell, for each arm: post-train out_max (actor state), return-weight max, the count of `chat_grown_deposit`
calls in train, and the per-arm `out` digest. A gap is read only where both out_max > 0 and the return weights
moved (A4.5 learning assert). A cell where out stayed 0 is VOID, not REVERT. Any VOID cell VOIDs the pilot (A5.2
STRICT, A7.1).

### A8.6 pilot.py changes owed (adds to items 1-16)
17. A8.1: after each teach episode in `child_train`, one `brain.brain._ixn.learn_turn(text, label, feedback=label)`
    per turn of that episode; no other call site; nothing in `_eval`.
18. A8.4: KP-out counters (deposit calls, out_max on the saved actor state) on both trees, VOID on failure;
    selfcheck red: a planted run with the A8.1 call removed must give 0 calls / out_max 0 and VOID.
19. A8.2/A8.5: per-arm `out` digest in `_eval`, VOID on mismatch; per-cell log fields; out = 0 cell VOID;
    selfcheck red: a planted per-arm `out` perturbation must VOID.

### A8.7 Openings carried to ARC8 (not D10 blockers; reviewer-4 #9297)
1. P3: grown-out learning is dormant on the posed-actor teach path (0 deposits reach `out`), whatever D10 does.
2. P8: the 437 KP (tests/test_g9_posed_actor.py) passes only because unit 0 is born with out = 10000; restate it or
   pair it with a taught KP.

### A8.8 Order
1. builder-2 appends A8.
2. reviewer-4 gives GO on the post-A8 sha (including the B5 question in A8.4); reviewer-2 gives AGREE on the same
   sha.
3. pilot.py gets a new sha (items 1-19).
4. reviewer-4 gives code AGREE; reviewer-2 gives the enforcer read.
5. The selfcheck runs, with its reds shown firing.
6. Fixture probe (A5.1, with KP-out on both trees), then census + birth probe, then the pilot (A7.6).
