# A queued E-STOP goes first: design r0 (2026-12-11; separate safety row from the grower yield row; for A and B)

Basis: Q5 of grower-refit-estop-yield-DESIGN-1211.md. A+B ruled (relay 2026-12-11 12:15Z) that this is its own safety
row, at high priority, because it touches the E-STOP path. The brainstem files (reflex.py, serial_arm.py, so101_arm.py,
arm_config.py, interpreter.py) are NOT touched. This row edits `infra/cockpit.py` (`Acts`) and `engine/learn_daemon.py`
only. The gate `So101Arm.apply()` and its latch stay as they are. Owner of the row: to be assigned. G3 drafts it
because the gap was found there.

## 1. The gap (code read at PR 23 705dc644b)

- `Acts` is a FIFO `queue.Queue`. The daemon pumps it with `budget=1` once per tick (learn_daemon.py ~421), AFTER
  `turns.pump(b, budget=1)` (a chat `respond()`, which can take a while).
- An E-STOP submitted behind k arm commands waits k more ticks, and those k commands RUN first. Each one goes
  through the gate, so each one moves the arm if it is not latched.
- Between 20-tick cycles, the daemon's chat ingest (step (2), `respond()` under a budget) pumps no arm commands.

## 2. Proposal

- P1 `Acts.pump` priority. At the start of each pump, if any queued command is `EMERGENCY_STOP`, that one entry is
  taken out first (the earliest, if there are several) and applied through the same `apply_observed(..., deliberate=True)`
  call. It keeps its ticket and its `_done` record. The other entries keep their order. The budget counts the E-STOP
  as one command.
- P2 Daemon order. When `Acts` holds a queued E-STOP, the tick loop pumps `acts` BEFORE `turns` in that tick. When it
  holds none, the order is today's.
- P3 Cycle gap. The chat-ingest step checks for a queued E-STOP before each `respond()` call. If one is there, it
  pumps `acts` once first.
- Behaviour change, named: commands queued AHEAD of an E-STOP no longer run before it. They run after it and hit
  the latch, so they move nothing; their tickets say "E-STOP latched; no motion". That is the intent, but it is a
  change in what a ticket reports.

## 3. Reds (intents; their own commit before the build)

- O1 Queue [MOVE_A, MOVE_B, EMERGENCY_STOP], then one pump: the E-STOP is applied first and the arm is latched. Two
  more pumps: MOVE_A and MOVE_B are applied in order and swallowed ("no motion", 0.000000 deg moved).
- O2 With no E-STOP queued, pump order and results are byte-identical to today (FIFO).
- O3 The ticket and the result of the E-STOP are recorded under its own ticket id.
- O4 Daemon order: with an E-STOP queued and a slow planted turn queued, the arm latches before `respond()` runs.
- O5 Cycle gap: an E-STOP queued during chat ingest is applied before the next `respond()`.
- Mutant: restore the FIFO; O1 fails.

## 4. Questions for A+B

- Q1 Should P1 also reorder `HOME` / `RETRACT_ALL`, the deliberate re-arm? Proposal: no. Only `EMERGENCY_STOP` jumps
  the queue, and a re-arm keeps its FIFO place so it cannot overtake a stop.
- Q2 Who owns the row? G3 is not the cockpit's owner.
- Q3 Should it need Luan's yes before live use? It changes the live daemon's actuation surface. Proposal: yes, through
  the restart ask, like the other live switches.
