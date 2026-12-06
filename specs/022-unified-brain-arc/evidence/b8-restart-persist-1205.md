# B8: what a restart of the brain reads back (status read, 2026-12-05)

Read against the landing branch `claude/project-thread-1sesx2` at 062796df. Sections Method to
Map/territory are the status AS FOUND (read-only, commit 5115a17d); the Decision section and after
record what changed on it. GROUNDWORK-1203 lists the row as "Restart-persistence status read (B8)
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

## Map/territory notes (as found; both fixed in 789a17d8)

- `brain.py` :1179-1184 still opens with "OFF BY DEFAULT ... with the flag unset the clock is
  constructed at 64 and never grows". The paragraph below it says growth has been on by default since
  2026-08-02, and the code agrees.
- `brain.py` :2928 says growth is "opt-in via NORD_TIME_CELLS_GROW=1". It is on unless
  `NORD_TIME_CELLS_GROW=0`.

## Decision (2026-12-05, reviewers A and B, two rounds, under Luan's debate rule of 08:39Z)

Reviewer-level decision, reported to Luan afterwards. The first restart of the live brain on this
build is still Luan's own yes.

- **Taken: option 1 plus a write guard.**
  - Restore whenever the brain persists. `NORD_TIME_CELLS_RESTORE=0` stays as an explicit
    off-switch.
  - A brain may write the ladder or the coverage ledger only if it adopted the saved record or the
    lake holds none. Refused, unreadable, raised or switched off means no write in this process.
    `time_cells_writes_held` and `coverage_writes_held` count the skipped writes in `state()`, and
    a line on stderr reports it at boot.
  - An unreadable record is a refusal, not "nothing saved": `load_state` answers None for both, so
    the guard checks whether a raw record is present.
- **Build order.**
  - The guard and its reds come first, in commit 789a17d8.
  - The default flip follows on its own, in commit 80483f6e.
  - If the final battery shows the flip breaks determinism, the flip reverts and the guard stays.
- **Losing position, recorded:** option 2 alone, with no flip until the battery.
  - The guard alone removes the only harm that cannot be undone.
  - Opt-in restore was a measured decision: about 42% of constructions were non-deterministic when
    tests shared a home.
  - Restore is partial (see `_nov_base` below) and a behaviour change; option 2 is more reversible.
- **Rejected:** option 3 (leave and document).

## Reds (tests/test_b8_restart_persist.py, slow + pool; the short configuration)

| test | what goes red |
|---|---|
| `test_no_restart_writes_a_record_it_did_not_read` | THE STANDING RED over this record's table. In every arm (default, restore on, restore off, another seed, unreadable record), every state record the lake held is read before the restarted brain's first write of it, and none is replaced unread. The default arm runs nine nights, through the every-eighth-night lake consolidation (`_nights % 8 == 0` on this branch) that reads and then writes `recall_trace.json`, so it carries no exemption (seed 1 checked: read, not replaced unread); the one-night arms exempt that one record. The nightly skills are read at the first sleep entry, before their first write. |
| `test_a_refused_restart_leaves_the_saved_records_byte_identical` | Another seed (the ladder's lineage refuses), an unreadable record, and the off-switch each leave the guarded records byte-identical and count at least one held write. The coverage ledger's lineage is the body (cell size, reach), not the seed, so another seed adopts it, reads it first and may write it. |
| `test_a_default_persisted_restart_boots_at_the_saved_width` | The default and restore-on arms boot at the width the daemon saved and read every record (exemption as above). |
| `test_a_refusing_restart_replaces_only_what_it_adopted` | Reviewer B's fold: a read is not an adoption. In the other-seed and unreadable arms every replaced record must be on a written list with its reason (other seed: coverage ledger, interaction learner, reasoning curriculum, nightly skills, all adopted; unreadable: every non-guarded record, all adopted). The other-seed holes still open are pinned as replaced (B8-O3 below), so closing one forces the list to change. |

Both guard reds fire with the guard removed (mutant run 2026-12-05, cloud). The boot line now also prints when the off-switch holds the writes (reviewer A).

## Instruments and frozen plans: restore mode pinned

Each instrument that builds a persisted brain over a lake an earlier build wrote now states its
mode. Frozen plans keep the mode they froze under, which was restore off.

- `instruments/replay_hydration.py`: the `--proc` entry (each R2 role's child) sets `NORD_TIME_CELLS_RESTORE=0`, not `run_process` itself, so an in-process caller (several tests call `run_process` directly) keeps its environment.
- `gates/move_gate.py`, arm (i) (`_RL1_BRAIN`, the brain over H): sets `NORD_TIME_CELLS_RESTORE=0` inside the child script string, so it reaches only that child (reviewer A's leak concern does not apply: the parent never runs that line).

Under "off", the write guard now also holds the two writes those builds used to make without
reading, so the lake they leave can differ from before. Any number that moves gets a dated note at
the final battery.

`tools/timing_heldout.py` builds one brain on a fresh temp home, so it has nothing to restore; its
behaviour is unchanged and it is not pinned. Pinned fingerprints were not re-run in the cloud: the
test_grower and G3 fingerprints are pinned to Luan's machine.

## Battery-owed

The tests that build a persisted brain, often twice on one home, and may change under the flip:

- test_p4b_restart_restore, test_episode_durability, test_r3_structural_hydration;
- test_append_budget_wire (`coverage_cells` is counted in its budget);
- test_g8_checkpoint_translation, test_r1_port, test_g9live_owner_lock, test_restart_circadian;
- test_growing_learner_restart, test_r2_p3_percept_transitions,
  test_r2_reader_refusals_through_restart;
- test_g9_growth_adapter, test_brain_growth_restart, test_r2_checkpoint_prefix,
  test_reservoir_restart;
- test_signal_calibrator_lake, test_r2_sleep_redo, test_g9_live_home_boot,
  test_brain_hermeticity;
- test_r2_hydration_no_motor_side_effects, test_lake_recall, test_episode_write_fault_counted,
  g9live_support;
- test_r2_replay_hydration, test_sleep_fault_report, test_p4b_sidecar_migration,
  test_fcc_e2b_pieces.

Also owed: the replay_hydration and move_gate runs, and the full battery. Two numbers the final battery
reports beside its result (reviewers A and B):

- Time-cell resets in the first 50 ticks after a restored start against a fresh start (same seed).
- Cells grown after a restart against the same brain continuing uninterrupted over the same ticks. The
  "booted at 70, grew to 82" figure below has no comparison yet.

Updated in this PR (cloud green): test_time_cells, where `test_restore_stays_opt_in` became
`test_restore_is_on_when_persisting_and_has_an_off_switch`, and test_coverage_persistence, where
"cold" is now the =0 off-switch.

## Disclosed, not built

- **`_nov_base` restarts at 0.0 under restore** (specs/010 findings.md :474). The novelty baseline
  is an EMA with tau 0.02 (about 50 ticks) that no record carries. After any restart, the first
  ticks read every novelty as above baseline (explore, and more time-cell resets, hence more growth
  chances).
  - Measured on the probe's 1,000-tick runs, restore arm: seed 0 booted at 70 cells and grew to 82
    within its first night; seed 1 booted at 75 and stayed at 75. Not separated from ordinary
    growth.
  - No bar is set, so no red is claimed (P8). Both reviewers accepted this.
  - OWED ROW B8-O1 (dated 2026-12-05): persist `_nov_base` with the ladder. It changes the ladder's
    record format, see B8-O4.
  - This disclosure goes with the ask to Luan for the first live restart on this build: every
    restart gives extra growth chances, and restore now keeps that growth.
- **OWED ROW B8-O2 (dated 2026-12-05): two processes saving to one lake** (the daemon and a chat
  server on the same seed): the later save wins. Not built. Until it is settled the daemon is the ladder's owner. A process
  whose lineage refuses (for example a chat server on another seed) never writes the ladder, and its
  boot line says so.
- **B8-O3, CLOSED 2026-12-05 (was: three more records a refusing restart saves over).** On another
  seed, `circadian_clock.json` (fresh day), `growing_learners.json` (lifelong prototypes) and
  `reservoir_pool.json` (fresh pool) are refused at boot and written at the first night. They are not
  lost, though: the existing R2-M1 rule (`Brain._keep_refused`) keeps each refused record under its
  own refused-prefix name before the first flush replaces it. For the learners, each refused
  sub-store is either carried in the new record or kept. `test_a_refusing_restart_replaces_only_what_it_adopted`
  now proves both byte for byte: the circadian and reservoir copies match the daemon's digest, and
  every refused learner sub-store survives unchanged. The test goes red when `_keep_refused` stops
  saving (mutant run, cloud). The reviewers' conditions are met without an expiry, because nothing
  is left owed:
  - a refusing process's boot line now names the refused records ("refused at boot, kept before any
    write: ...");
  - the working rule for the live-restart ask stands as the coordinator holds it: no second
    persisting process on another seed against the live home. Kept copies are retried by the
    restore, newest first (R3-M2), but two writers is B8-O2.
- **Read-only check on Luan's machine (2026-12-05, launchers and config only).** The only real
  launcher is the learning daemon (`learn_daemon.bat` -> `engine/learn_daemon.py`, `make_brain(seed=0)`,
  persist on, live home, restore =1). Autostart is off, it is not running, and the lake was last
  written 2026-10-15. No launcher runs on another seed. Two residual risks, recorded:
  - about 100 lane worktrees hold copies of `learn_daemon.bat` that leave `NORD_HOME` at the default,
    so one launched by hand would write the live home on seed 0 from that worktree's build;
  - an ad-hoc script calling `make_brain()` without `NORD_HOME` or `persist=False` writes the live home
    at its own seed.
- **OWED ROW B8-O4 (dated 2026-12-05): a ladder format bump.** A new `STATE_FMT` makes every
  existing saved ladder refuse (fmt mismatch), so the daemon would hold its time-cell writes for
  ever. The boot line says so, but growth would stop being kept until a migration reads the old
  format. Any format bump (B8-O1 is one) owes that migration, and the migration lands in the SAME
  commit as the bump, never after it (reviewers A+B).
- `learn_daemon.bat` still sets `NORD_TIME_CELLS_RESTORE=1`. That is now redundant and harmless; its
  REM text ("the one place it is opted into") is stale. Left for the launcher's owner.
- Map/territory: both contradicting comments are fixed in commit 789a17d8, and the restore comment
  is rewritten again for the flip in commit 80483f6e.
