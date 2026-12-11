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
