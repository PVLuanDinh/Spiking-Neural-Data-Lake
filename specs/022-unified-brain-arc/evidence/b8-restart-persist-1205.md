# B8: what a restart of the brain reads back (status read, 2026-12-05)

Read-only. Read against the landing branch `claude/project-thread-1sesx2` at 062796df. Nothing in the
brain changes; no default moves. GROUNDWORK-1203 lists the row as "Restart-persistence status read (B8)
... read-only; cheap". Its RESTART-PERSIST-1129 folder never existed, so this record replaces it. The
time-cell part also discharges the item the one-grower design's B8 row owed separately ("check that
`save()` writes to the lake (P4b, UNCONFIRMED)").

## Method

`tests/test_b8_restart_persist.py` runs two separate interpreters on throwaway homes. Child A drives a
persisted brain (`make_brain(persist=True, device="cpu")`) and lists every named state record it
leaves in the lake. Child B builds a brain on a copy of that lake and records three things:

- every state name it reads at construction;
- every state name it reads through its first whole subjective night;
- which of A's records it replaced.

Child B runs twice: once with the default environment, and once with `NORD_TIME_CELLS_RESTORE=1`.
The test pins the short configuration (60 ticks, day period 20). The longer runs below came from the
same probe run as a script. Raw outputs are in the project files, under b8/.

## Result

Five runs: seeds 0 and 1 at 1,000 ticks with day period 200, and three short runs.

| learned state (lake name) | written | read back by a default restart | read with `NORD_TIME_CELLS_RESTORE=1` |
|---|---|---|---|
| circadian clock, reservoir pool, growing learners, interaction learner, reasoning curriculum | yes | yes, at construction | yes |
| nightly skills (`nightly_skills.json`, `skills/*.npz`) | yes (short runs) | yes, at the first sleep entry | yes |
| recall trace (`recall_trace.json`) | yes | lazily, at the every-4th-night consolidation (not reached in one night) | same |
| episodes (0x04), growth deltas (0x08) | yes | yes (episode window 64 restored; growth restore is persist-gated, `brain.py` around :1746) | yes |
| **time-cell ladder (`time_cells.json`)** | yes, on every earned growth | **no; then overwritten** | yes |
| **arm coverage ledger (`coverage_cells`)** | yes, every night | **no; then overwritten** | yes |

- A default restart builds the time-cell clock at 64 cells, whatever width was saved. A saved ladder
  of 68 to 75 cells came back as 64 in every run.
- That restart then grows from 64 again. Its first earned growth saves a ladder narrower than the one
  on disk; for example, 64 -> 68 replaced a saved 70.
- The coverage ledger is flushed every night (`_flush_coverage`, gated on persist alone), so the
  first night of a default restart replaces the saved ledger with a fresh one.
- With the switch on, both come back at their saved values: seed 0 booted at 70, seed 1 at 75.
- The lake keeps older records until a consolidation prunes the state history. After that, the
  replaced ladder and ledger are gone.

## Where the switch is set

Only `learn_daemon.bat` sets `NORD_TIME_CELLS_RESTORE=1` (line 70). The live daemon started through it
(and through `snn-learn-daemon.vbs`, which runs the .bat) carries both. Every other persisted
construction does not: `python learn_daemon.py` (the command in README.md :174), the chat servers, and
any experiment or tool that builds a persisting brain on the real home. The split is deliberate. The
code comment at `brain.py` :1179-1196 and the .bat say restore stays opt-in because an unconditional
restore made construction depend on disk (non-deterministic in about 42% of trials, measured before
the gates moved to throwaway homes).

## Map/territory notes (not fixed here: read-only row)

- `brain.py` :1179-1184 still opens with "OFF BY DEFAULT ... with the flag unset the clock is
  constructed at 64 and never grows". The paragraph below it says growth has been on by default since
  2026-08-02, and the code agrees.
- `brain.py` :2928 says growth is "opt-in via NORD_TIME_CELLS_GROW=1". It is on unless
  `NORD_TIME_CELLS_GROW=0`.

## Open question (to the coordinator, for Luan or the research-and-debate rule)

Under P4b (the lake is part of the brain), any persisted brain started without the .bat forgets its
grown time cells and coverage ledger, and the next growth overwrites what was saved. Options:

1. Restore by default whenever the brain persists.
2. Keep restore opt-in, but stop a brain that did not restore from overwriting what it did not read.
3. Leave as is and document it.

This record takes no position. The question goes to the coordinator separately.

## Owed

The full battery at the end. The new test is marked `slow` and `pool` (it starts brain child
interpreters, about 25 s in the cloud).
