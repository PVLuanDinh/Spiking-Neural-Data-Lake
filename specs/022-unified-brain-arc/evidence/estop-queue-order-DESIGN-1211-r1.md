# A queued E-STOP goes first, and stale motion never runs: design r1 (2026-12-11; for A and B)

Supersedes r0 (estop-queue-order-DESIGN-1211.md, PR 23 50ea21fe1). Owner of the row: the engine
steps 6-8 thread, which holds `Acts`, the cockpit and the daemon loop (A+B, relay 2026-12-11 12:24Z).
Code read at PR 23 50ea21fe1.

## 0. Brainstem files (fold 4)

This row touches none of the five brainstem safety files (reflex.py, serial_arm.py, so101_arm.py,
arm_config.py, interpreter.py). It edits `infra/cockpit.py` (`Acts`) and `engine/learn_daemon.py`
only. `So101Arm.apply()`, its latch and its sidecar are unchanged. The row needs no brainstem
recommendation on record.

## 1. Why the latch alone does not stop stale motion (fold 1, HIGH)

r0 let commands queued ahead of the E-STOP run after it, relying on the latch to swallow them.
That guarantee does not hold, for two reasons in the code as it is:

- `so101_arm.py` (`apply`, step 1 and the `_CLEARS_LATCH` branch): a stop that this process
  tripped is cleared by HOME or RETRACT_ALL "from anyone"; `deliberate` matters only for a stop
  restored from a previous process.
- `autonomous_loop.py` (the `_estop_self_clear` branch, ~line 1995): the daemon turns on the
  loop's self-clear (via learn_daemon.bat), and the loop then applies HOME on its own while the
  arm is stopped. A cockpit E-STOP is a stop this process tripped, so that HOME clears it.

So under r0: tick N pumps the E-STOP; on tick N+1 the loop's self-clear applies HOME; then the
pump runs stale MOVE_A, and the arm moves. A HOME queued in `Acts` ahead of the stop does the
same. The latch cannot be what guarantees this.

**r1 flushes instead.** When a pump finds an E-STOP in the queue, it applies the earliest E-STOP
and DROPS every entry that was queued before it. A dropped entry is never applied: its ticket
records `{"applied": False, "reason": "dropped: superseded by E-STOP ticket <id>"}`. Entries queued
after the E-STOP keep their FIFO place and meet the latch as today; they are new intents made
after the stop, so they are not stale. The guarantee is by construction (a dropped entry cannot
reach `apply_observed`), so it does not depend on the latch, on who may clear it, or on when.

## 2. Proposal

- P1 `Acts` holds its queue in a `collections.deque` under its existing `_lock`, so that `submit`
  and the scan-and-flush below are atomic with each other (a `queue.Queue` cannot be scanned
  safely). At the start of each pump, under the lock: if any entry is `EMERGENCY_STOP`, take the
  earliest one; drop every entry before it (recorded as above); apply the E-STOP first through
  the same `apply_observed(..., deliberate=True)` call. The E-STOP keeps its ticket and its
  `_done` record and counts as one command against the budget. With no E-STOP queued, the pump
  is today's FIFO.
- P2 Daemon order. When `Acts` holds a queued E-STOP, the tick loop pumps `acts` before `turns`
  in that tick. With none queued, the order is today's.
- P3 Cycle gap. Chat ingest (step 2) checks for a queued E-STOP before each `respond()`, and pumps
  `acts` once first if one is there.
- P4 `Acts.has_estop()` is the one query P2 and P3 use (under the lock).
- Behaviour change, named: commands queued ahead of an E-STOP are now dropped, never run, and
  their tickets say so. That includes a HOME or RETRACT_ALL queued ahead of the stop.

## 3. Reds (their own commit before the build)

- O1 (fold 1) Queue MOVE_A, MOVE_B, then EMERGENCY_STOP. One pump: the E-STOP is applied and the
  arm is latched. A and B are recorded as dropped, never applied. Then re-arm (HOME through the
  cockpit, and separately the loop's self-clear HOME) and pump until the queue is empty: the arm
  never moves by A or B, measured as joint angles equal before and after.
- O1-mutant: restore r0 (reorder without flush). O1 fails on the self-clear re-arm: A moves the
  arm.
- O2 (fold 2) A stop queued behind N arm commands (N = 1, 5, 64) is applied in the first pump
  after it is queued, before any of the N.
- O3 (fold 3) With no E-STOP queued, pump order and results are byte-identical to today (FIFO).
  Commands queued after an E-STOP keep FIFO order among themselves.
- O4 The E-STOP's ticket and result are recorded under its own ticket id; each dropped entry's
  ticket names the E-STOP ticket that superseded it.
- O5 Daemon order: with an E-STOP queued and a slow planted turn queued, the arm latches before
  `respond()` runs.
- O6 Cycle gap: an E-STOP queued during chat ingest is applied before the next `respond()`.
- O7 Concurrency: a submitter thread racing pumps never loses an entry and never applies one that
  a flush dropped (every ticket ends in exactly one `_done` record).
- Mutant: restore plain FIFO; O1 and O2 fail.

## 4. Questions answered from r0

- Q1 Only `EMERGENCY_STOP` jumps the queue. A re-arm (HOME, RETRACT_ALL) queued BEFORE a stop is
  dropped with the rest; one queued AFTER keeps its FIFO place and cannot overtake the stop.
- Q2 Owner: this thread.
- Q3 Live use: the row changes the live daemon's actuation surface. Under Luan's 2026-12-11 09:31Z
  rule it proceeds on A and B's joint recommendation, with Luan told after; brain_lake.bin is
  backed up before any live use.

## 5. Not in this row

The grower refit's yield to a pending E-STOP (G3's row) is separate. This row does not change the
loop's self-clear; it only stops queued cockpit commands from outliving a stop.

## r1.1 folds and build record (2026-12-11; A+B relay 12:27Z)

Built on this branch: reds d1a06820 (before the build), Acts d320badc, daemon 84c02db1.

1. Commands submitted while stopped (joint fold): built in A's stop-epoch form, not B's
   refuse-at-submit. `Acts._observe` runs on the tick thread before and after each pump entry. It
   marks a stop whenever the real gate's latch (`brain.brain.arm.arm.stopped`) reads set, whatever
   tripped it (cockpit, reflex, chat route). At the first pump that sees the latch clear (cockpit
   HOME or `_estop_self_clear`), it drops every entry still queued, with the reason
   "dropped: submitted while stopped (ticket <id>)". Why not refuse at submit: submit runs on the
   HTTP thread, which must never read the arm. Assumption, stated: the pump sees every stop. The
   daemon pumps every tick, and a self-clear needs a later tick than the stop it clears. Red O8
   covers this, for a cockpit stop and for a reflex stop.
2. Several E-STOPs: the earliest is applied. Each later queued stop is recorded as
   "folded into E-STOP ticket <id>; no-op" (red O4). None is dropped silently.
3. No silent drops: every dropped or folded entry gets its own `_done` record, which
   `/api/act?id=<ticket>` returns to the cockpit. Chat-origin motion does not go through `Acts`
   (respond() routes it through the gated arm directly), so there is no chat ticket to report to.
   The bound is unchanged: records are kept for the last `_REPLY_KEEP` (64) tickets.
4. HIGH finding, reported 12-11 (read-only; no brainstem change): `_estop_self_clear` clears an
   operator's cockpit stop as well as the daemon's own. so101_arm refuses an automated HOME only
   for a stop restored from a previous process. Awaiting A and B.

Reds and mutants: O1, O2 (N = 1, 5, 64), O3, O4, O5, O6, O7 and O8 (two forms) pass, and
tests/test_cockpit_actuation.py still passes. The red commit (plain FIFO) fails O1, O2, O4, O8
and has_estop. With `has_estop` forced False, O5 and O6 fail. The learn_daemon self-check is OK.

### PR 69 (b937d479) strict xfails this row fixes

tests/test_full_history_estop.py:
- `test_a_motion_queued_before_the_estop_does_not_run_first` (Acts FIFO).
- `test_a_chat_motion_does_not_run_before_a_pending_estop` (chat pump before arm pump).

They flip to passing when PR 70 lands, with three changes in that file, because its harness
replays the old loop by hand:
- `_daemon` must call `learn_daemon._pump_cockpit(b, turns, acts)` in place of its own
  turns-then-acts lines.
- `test_the_daemon_loop_order_is_tick_then_chat_then_arm` must pin `_pump_cockpit` instead of the
  two pump strings; they now live in that helper, outside `while True:`.
- `_Arm` needs `self.arm = self`, because `Acts` reads the latch at `brain.brain.arm.arm.stopped`.
Then remove both xfail marks; being strict, they would fail as XPASS otherwise.

## r1.2: A+B checks on r1.1, and the refit-yield wiring (2026-12-11; relays 12:37Z, 12:38Z)

### Check 1: does the pump see every stop?

Order within one daemon tick (learn_daemon `main`): first `b.tick()`, then `_pump_cockpit` (the
chat turn and the arm pump), then chat ingest.

- `b.tick()` runs at most one `AutonomousArm.step`: one `LiveBrain.tick` per wake tick, and a
  sleep tick does not step the arm. In `step`, the breach check comes first and RETURNS after
  the E-STOP. The self-clear block ("1b", ~line 1995) is reached only when the breach reads
  clear. So one step either trips or self-clears, never both, and the reflex cannot set and
  clear in one tick.
- r1.1 still had one same-tick set-and-clear path, and it would never have seen the stop: the
  tick's reflex trips the arm; then a human chat HOME in the same tick's chat turn (deliberate,
  through the gated arm) clears it; only then does the arm pump run. r1.2 closes it in the
  cockpit, with no brainstem change. `_pump_cockpit` calls `acts.observe(b)` FIRST, right after
  `b.tick()` and before the chat turn, so the arm pump sees the clear and drops what was queued
  across the stop.
- Ingest's `respond()` never actuates: it runs with human=False, and live_brain `chat` returns
  "No motion" for an arm intent. So no stop or clear happens there.
- No epoch counter in the arm latch is needed, so there is no brainstem change.
- Reds: `test_r12_stop_and_chat_clear_in_one_tick_still_drop_stale_motion` and
  `test_r12_stop_and_self_clear_in_adjacent_ticks_drop_stale_motion`. Mutant: with
  `acts.observe(b)` deleted from `_pump_cockpit`, the one-tick red fails.

### Check 2: chat-origin motion

`LiveBrain.chat` applies an arm intent synchronously, through
`arm.apply_observed(..., deliberate=True)`. While the arm is stopped, the gate refuses it and the
reply says "the arm is frozen (E-STOP holds); no motion". It is never retried.

It can, however, be deferred. `Turns` queues the TEXT, so a turn typed while stopped and pumped
after a self-clear would run its motion. It now gets the same epoch rule:

- `Acts` keeps a stop epoch: +1 at each stop and at each clear the tick thread sees, so the epoch
  is odd while stopped.
- `Turns(acts)` stamps each turn with that epoch at submit. The stamp is an integer read under
  Acts' lock; the HTTP thread never reads the arm.
- At pump, a turn whose NL intent is an arm command, and whose stamped stop epoch has since
  ended, is not passed to `respond()`. Its reply is "Refused: an arm command typed while the
  E-STOP held is not run after the clear. No motion; send it again if you still want it.", with
  route "act (refused: submitted while stopped)".
- Non-arm turns are unaffected.

Red: `test_r12_chat_motion_typed_while_stopped_is_refused_after_the_clear` checks three cases.

1. Pumped while still stopped: the reply says "frozen".
2. Typed while stopped and pumped after the self-clear: refused, and the arm does not move.
3. Typed after the clear: it runs ("Done").

### Refit yield wiring (G3, PR 23 59967b1fc), Y5

- Finding: the handed line `b.brain.grower.abort_check = ...` names no live object.
  - `b.brain` has no `grower`.
  - `b.grower` is the `Grower` wrapper, which has no `abort_check`.
  - The refit engine that reads `abort_check` is `b.neuro` (NeurogenesisSelfImprove).
- The daemon calls `_wire_estop_yield(b, acts)`, which sets
  `b.neuro.abort_check = lambda: GR.estop_queued(acts)`. Without the torch tier it does nothing.
- `grower.estop_queued` used to peek `acts._q.mutex` and `acts._q.queue`. A `queue.Queue` has
  those; r1.1's deque does not. It now returns `acts.has_estop()`: the same read-only peek,
  under Acts' own lock, with no second copy (P2).
- G3's Y11 now uses the real `Acts`, and its `_Acts` stub is deleted.
- Red `test_y5_the_daemon_wires_the_refit_yield_to_a_queued_stop`: the check is False with only
  motion queued, and True once a stop is queued. Nothing is consumed or applied.
- The cockpit self-check stub arm gained `stopped = False`. r1.1 had broken
  `python -m snn_data_lake.infra.cockpit`, and I had not run that self-check then; it passes now.

### PR 69's loop-order pin, and why it is wrong under r1.1

`test_the_daemon_loop_order_is_tick_then_chat_then_arm` pins two strings, `turns.pump(b, budget=1)`
then `acts.pump(b, budget=1)`, in that order inside `while True:`.

Under r1.1 that order is no longer fixed: when a stop is queued, the arm pump runs before the
chat pump. Both pumps now live in `_pump_cockpit`, after `acts.observe(b)`. A pin of "chat before
arm" would assert the very ordering bug that the file's own xfail,
`test_a_chat_motion_does_not_run_before_a_pending_estop`, names.

The re-pin should assert only that `b.tick()` precedes `_pump_cockpit(b, turns, acts)` in the
loop. The order inside `_pump_cockpit` is left to O5's red.

### Test record (r1.2, head before push)

The 11 related test files (cockpit, daemon, refit yield, G0 correction, efferent boundary, self-clear, and 5 more) ran in the CI two-pass form. The parallel pass (`-n 4 --dist loadgroup -m "not timing and not pool"`) gave 146 passed. The serial pass (`-m "timing or pool"`) gave 13 passed. One fold came out of the first parallel run: `tests/test_g0_correction.py::test_turns_correction_never_dispatches_command` pinned the old 3-field Turns entry, and it now expects the stop epoch as a fourth field. Self-checks: learn_daemon, cockpit and grower all OK.

## r1.3: chat-turn epoch folds (A+B, relay 2026-12-11 12:55Z)

1. Compare epochs (B). An arm-intent turn is refused whenever the stop epoch at run time differs
   from the epoch stamped at submit, not only when it was stamped during a stop. This closes the
   case of a turn typed after a stop latched but before the tick saw it: it is stamped with the
   even epoch e, and a stop plus a clear bring the epoch to e+2. Red:
   `test_r13_a_turn_typed_before_an_unseen_stop_is_refused_after_stop_and_clear`.
2. Placement (A). The refusal sits where motion is applied. For a turn whose epoch moved,
   `Turns._respond_without_motion` replaces the arm's tapped passage, `apply_observed`, for that
   one `respond()`: it records the command and returns the current state without moving the arm.
   `apply_observed` is the one path chat motion takes (`LiveBrain.chat`). The instance attribute
   is deleted in a `finally`, so the class method is the passage again. The reply stays as it
   was, and the record gains `motion_refused`. The classifier check is kept as well, for its
   clear refusal text. Red: `test_r13_the_refusal_sits_where_motion_is_applied`. The classifier
   is forced to say "non-arm"; after the stop and clear, the arm and effector do not move, the
   non-arm reply is still returned, and the passage is restored.

Tests: 148 passed in the parallel pass and 13 in the serial pass, across the same 11 files. The
cockpit self-check is OK.

## r1.4: the swap must never swallow a stop (A+B HIGH, relays 2026-12-11 13:02Z)

1. Pass-through. The swapped `apply_observed` forwards EMERGENCY_STOP, the one latch-setting
   command, straight to the real passage, and refuses motion only. HOME and RETRACT_ALL are
   latch CLEARS that also move the arm, so for a stale turn they stay refused.
2. The classifier check no longer counts a stop intent as an arm motion. A stale "stop" turn is
   never refused before `respond()`.
3. Single-threaded for the whole swap. The `apply_observed` callers in src are
   `AutonomousArm.step` (4 sites), `LiveBrain.chat` and `Acts.pump`. All of them run on the
   daemon's tick thread, and the swapped `respond()` holds that thread. The threads src does
   start are compute pools (connectome_router, global_workspace, region_wiring, r_stdp), the
   telemetry compactor and the cockpit's HTTP server. None of them calls the arm, and the HTTP
   thread never touches it by design (that is why `Acts` and `Turns` exist).
4. Found while building B's red: chat stop words ("stop", "halt", "freeze", ...) reach the gate
   through `LiveBrain`'s raw `self.arm.arm.apply("EMERGENCY_STOP")` (live_brain.py ~517), not
   through `apply_observed`. So a typed stop never passed through the swap at all. That raw call
   is the only one in chat, and it sends only EMERGENCY_STOP. Chat MOTION has `apply_observed`
   as its one path.

Reds:
- `test_r14_a_stop_inside_a_swapped_respond_reaches_the_gate`: inside a swapped `respond()`, a
  stop sent through `apply_observed` trips the latch, a motion is refused, and the passage is
  restored. Mutant (pass-through removed): it fails.
- `test_r14_a_stop_typed_during_a_stop_runs_after_the_clear` (B): the stop is applied after the
  clear, nothing moves, no motion_refused entry is recorded, and the passage is restored. It
  stays green under that mutant, because of finding 4.

Tests: 150 passed in the parallel pass and 13 in the serial pass (same 11 files). The cockpit
self-check is OK.

Static pin (A+B low, 13:10Z): `test_r14_apply_observed_callers_are_pinned` walks src with ast and pins the `apply_observed` callers to `AutonomousArm.step`, `LiveBrain.converse` (the chat route; r1.4 called it `LiveBrain.chat`, which delegates to it) and `Acts.pump`. A planted fourth caller fails it.

## Landing off main (2026-12-11, coordinator relay 14:24Z, option b)

This row lands on its own branch off main (6380fd80) instead of stacked on PR 23, because PR 23 fails three policy gates (P3 method dormancy, e-prop gradient claim, P4c ratchet) that this row does not touch. Left out here, to land with PR 23 because they need its engine `abort_check`: the refit-yield wiring (`_wire_estop_yield`, `grower.estop_queued` -> `acts.has_estop()`), red Y5, and the Y11 update. The r0 design file (from PR 23 50ea21fe1) is carried so this record is complete.
