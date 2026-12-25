# Selected battery closes a landing (owner, 2026-12-13): evidence record

The binding rule is in `docs/POLICIES.md`, cross-cutting invariants, "AMENDED 2026-12-13, owner: A SELECTED BATTERY
CLOSES A LANDING; ONLY THE OWNER ORDERS A FULL ONE". It supersedes the provisional D-434 push-per-part rule
(`d434-push-per-part-2026-11-07.md`, kept as history).

## Owner text
- 2026-12-09: "i want to use this method for main too, I am prioritizing speed ..."; "Test selection replace it
  there too" (the selected battery replaces the full battery before `main`).
- 2026-12-11: "Set that up so it starts automatically after tonight's run" (selected battery per landing build).
- 2026-12-13 09:21Z: "I am the only one who can request a full re run, after the last run to main today, all pushes to
  main should use test-selection only".

## The runner
Lives on the owner's machine, outside the repo: the selected-queue watcher under the engine-1024 lane (its README is
the operating text). A build is enqueued by tree + head + label; the result lands in `done/<label>.result.txt`; a GREEN
result is closed by the build owner with a `policy_manifest --certify` record commit naming the mode.

- Selection: pytest-testmon, `--testmon-forceselect --testmon-nocollect`, against the database the last FULL battery
  wrote on an ancestor of the head. Marker stages need `--testmon-forceselect` (without it testmon selects every test
  when `-m` is given; measured 2026-12-09).
- Always-run set: `always_run.txt`, rebuilt by every full battery from its runtime records: every test file that
  started a Python child, ran a non-Python build or binary, or listed a source-tree root, plus the tests of the five
  brainstem files, boot, journal, lake persistence, the home guard and E-STOP.
- The record names what closed the landing (reviewers A+B, 2026-12-13): `policy_manifest --certify --battery
  full|selected --selection-key <key>` writes `battery: {mode, selection_key, selected_since_full}`, the count carried
  on from the previous record (0 after a full battery; None when the previous record has no such line). A selected
  battery without a key is refused.
- Run in full on every selected battery: ruff, `run_selfchecks.py`, the policy gate commands, `policy_manifest
  --assert` then `--certify`. The coverage floor is not read on a selected battery (a subset cannot measure it).

## Refusals
- No database, a database older than the last full battery, or one written under another interpreter build or
  package set: selection is refused and the landing waits for the owner (no automatic full run, owner 2026-12-13).
- A RED verdict skips the record pass and releases the locks at once (owner 2026-12-12, "Make sure nothing stall
  again").

## Miss log
Every selected battery records its deselected tests. When the owner orders a full battery, its failures are checked
against them; a deselected test that fails there is a MISS, reported to the owner with the landing it rode.

## Counts
- Earned 2026-12-09 on 65b9de7ab (the Dec 8 journal boot failures): selection caught 3 of 3 real failures; selected
  battery estimated at 67 of 72 minutes (the always-run set holds every pool-tier file). A testmon-collecting battery
  costs 1.7x a plain one (121 vs 72 min), so only full batteries collect.
- Selected closes on `main` before this text: f7a899a5 (PR 73), 8869bee4 (PR 72), ddfaf3a6 (PR 76).
- 3.15t: the first selection data is written by the full record pass that carries this amendment (owner-ordered,
  selwrite=1; its record says so). No selected battery runs on 3.15t before that data exists; if it is red, nothing
  lands by selection until the owner orders another full run.

## 2026-12-17 amendment: green selected batteries refresh the data (owner: "Do all those changes")

Source: the ranked list in `TEST-SELECTION-SPEED-1217.md` (project files, research round of 2026-12-17) and the PC
keeper's read of the live runner (`engine-1024/battery_mapped.sh`, selected run r3-1216c, 2 h 54 m: self-checks 35 min,
parallel pytest 60 min with 9,055 of 9,316 tests selected, pool 50 min serial, always-run 23 min, the rest ~6 min).
Reviewers A and B: CONFIRM WITH CHANGES on ca837e8; this text and the head after it carry their changes.

Why the parallel stage barely shrank: selection read the 2026-12-13 full battery's data and 73,000 lines had changed
since. testmon keeps one fingerprint per test (checksums of the code blocks it ran) and forgets nothing on a partial
run, so data collected by selected runs answers the same as data written by a full run, for what testmon sees.

### Selection data (item 1)
- The selected pytest stage drops `--testmon-nocollect` on its throwaway copy. Only a GREEN battery of mode `selected`
  promotes the copy (a delta re-run, PR 119, runs no collection and never promotes); RED discards it.
- **Kept sets, ancestor rule (A, must-fix 1).** A battery runs on a PR head; a squash, rebase or abandoned branch would
  leave a lone stamp that is no ancestor of later heads and strand every landing. So the runner keeps the last five
  promoted sets and selects from the newest whose STAMP head is an ancestor of HEAD; a non-ancestor set is skipped,
  not refused. When no kept set qualifies the runner reports "no ancestor data" and the landing waits for the owner (A). Landings keep the
  battery head as an ancestor of `main` (fast-forward or merge, never squash).
- **Blind spots that fresh data widens (B, medium 1).** testmon selects on Python code only: a changed data file
  (JSON pins, `tools/` artifacts, `models/`) selects nobody unless a changed .py block reads it, and module state
  coupling between tests is invisible. Stale data used to over-select and hide this. Two answers: the always-run set
  is unchanged, and each selected battery runs a canary, a 2% sample of its deselected tests drawn with
  `random.Random(<head sha>)`; a canary failure is a MISS (logged and reported to the owner like a full-run miss) and
  turns the battery red.
- **Cost check (A).** Collection costs about 1.7x per test that runs (121 vs 72 min, 2026-12-09). The first three
  promoted batteries report the selected-test count and the stage time beside r3-1216c (9,055 tests, 60 min); if a
  battery is slower at a comparable count, the runner goes back to `--testmon-nocollect` and the owner is told.

### Self-check carry (item 4)
- `run_selfchecks.py --battery --carry --carry-store=<dir>` carries a PASS whose carry-cache key (gates/
  selfcheck_cache.py, envelope v3) is unchanged since a green run of the same form; the in-process and subprocess
  halves keep separate store files, and the runner's per-run temp NORD_HOME is left out of the key (it would flip every
  key). Tree scanners (81 at the cache's landing) re-run on any change.
- **What the key holds (A, B).** The envelope holds the interpreter version and free-threaded tag, the runner and root
  `__init__` logic, the brainstem files, POLICIES.md and every NORD_* variable; a module whose closure loads the
  extension carries the native sources and the loaded extension's bytes. It does NOT hold installed package versions
  (the cache's blind spot 3) or BLAS/OpenMP thread variables. The battery store therefore sits under a runtime key
  (`_carry_env_key`: interpreter version, platform, Py_GIL_DISABLED, every installed distribution and version, the
  extension's bytes, OMP/OPENBLAS/MKL_NUM_THREADS; the same parts as PR 119's `env_key` plus the thread variables): any
  change opens an empty store, so nothing carries across it. Reds: `test_carry_env_key_moves_with_packages_and_thread_vars`.
- A store inside the live home is refused in code (red `test_battery_carry_refuses_a_store_in_the_live_home`). The
  run prints `SELFCHECKS CARRIED <n>`; the runner passes it to `policy_manifest --certify --selfchecks-carried <n>`,
  which records it and refuses a full battery with a count above zero (red in tests/test_policy_manifest.py).
- A carried run that goes red is re-run without `--carry`; that run decides.
- The live-home refusal uses substrate/home.py's two spellings (expanduser and the OS-resolved profile, which a decoy
  HOME cannot move; an unreadable profile counts as live) (B, low 2).
- Not yet required (B, low 1): `--selfchecks-carried` stays optional until the runner passes it on every battery,
  because the runner in use today does not, and requiring it would refuse this landing's own record. The keeper spec
  makes the runner pass it always (0 on full batteries); the next change after that makes it required with a red.
- PRs 119, 120 and 121 raise the same POLICIES budget line, and 119 and 121 both extend `battery_line` (B, low 3): the
  later landing re-measures the budget, keeps both arguments, and adds a red that a delta line also carries
  `selfchecks_carried`.

### Pool stage on 3 workers (item 3)
- `tests/conftest.py` allows `-n 3 --dist loadgroup -m "pool and not timing and not procpool"`; pool tests beside
  plain tests, timed or `procpool` tests beside workers stay refused. `-m "pool and (timing or procpool)"` runs
  serially after it. `procpool` marks the tests that start their own 4-process pool (the 4 in
  test_real_percept_stream, D-33); the pool census requires it on every test that reaches a process pool.
- **Why pool tests were serial (B, medium 3).** Memory, not correctness: each pool test starts a multiprocessing pool
  (about 3 GB of commit per child) or a brain child Python (1.5-4.8 GB, D-176), so beside five plain workers they ran
  the PC out of commit. Three pool-only workers peak at about 15 GB on a 31.8 GB machine, and loadgroup keeps each
  module-fixture group on one worker as in the parallel stage. Timing tests stay serial because their own wall-clock
  asserts noise-refuse under load.
- **Equivalence before adoption (A must-fix 3, B).** On one head, the serial and 3-worker runs must give the same
  pass/fail/skip sets and the pool byte-pin tests the same values. The binding A/B is the keeper's, on the PC, before
  the runner changes.
- **Cloud A/B, 2026-12-17 (4 cores, 15 GB).** First try (`-m "pool and not timing"`, ca837e8): the 4 process-pool
  tests failed under `-n 3` on their own runtime guard, so `procpool` was added. Second try (c68a99f,
  `not procpool`): its two arms ran on different trees (serial on a git worktree, 3 workers on a copy without `.git`),
  so it does not count. **Same-tree A/B, 2026-12-17 (3ce8a37, one git worktree, same `-m "pool and not timing and
  not procpool"`): serial 1,628 s vs 3 workers 709 s; 206 tests each, identical sets: 203 pass, 2 skip, 1 fail.**
  The common fail is test_growing_learner_restart::test_prototypes_survive_a_new_process_and_an_empty_home_does_not:
  the gitignored perception packs (models/nmnist_pack.npz, models/shd_pack.npz) are not in the worktree, so its
  parent arms 0 prototypes and the test refuses a vacuous compare. The 2 skips are test_brain_hermeticity's
  perception-tier and staleness checks, skipped because the gitignored models/eprop_*.pt and pc_cortex files are absent.
  Byte pins: each pool pin test asserts a fixed expected value (digests, restart-identical payloads), so passing in
  both runs means both produced the pinned bytes; every such test passed in both (e.g. the 11 test_r2_checkpoint_prefix,
  test_r2_sleep_bout and test_r3_structural_hydration digest/identity cases). The binding check stays the PC A/B.

### Not adopted, unchanged
- **Child-spawning tests stay always-run (item 2).** Measured 2026-12-17 on pytest-testmon 2.4.2: its
  `--testmon-singleprocess` option exists but the collector never sets up subprocess coverage, so an edit reached only
  in a child (`subprocess` or a `spawn` pool) is not selected. A static carry keyed like the self-check cache was
  built and measured: 47 of 112 always-run files are keyable, but every file whose closure reaches `engine.brain`
  carries the tree surface, so one edit anywhere re-ran all but 6. Not adopted (no saving for its complexity).
- **Coverage (item 5).** Selected runs already pass `--no-cov` (keeper, 2026-12-17).

### Fail fast (item 6)
The runner stops at the first red stage, cheapest stages first (ruff, child_scan, gates, always-run, parallel
selected + timing, self-checks, pool). The RED verdict lists every later stage as NOT RUN, never passed; the miss log
is not written for a stopped battery; and the result file carries `stages <name>=done|stopped,...` (format agreed with
PR 119), so a delta re-run refuses a base whose pytest stages were not all `done` (B, high). A green battery runs every
stage. testmon already orders the selected tests shortest first.

### Smoke check before queueing (owner: "Close all the gaps")
`python -m snn_data_lake.gates.smoke_check --run [base]`: ruff on the changed .py files, then the changed tests, the
brainstem / home-guard / E-STOP / boot safety files and the direct importers of changed src modules, 270 s budget (exit
3 when the budget ends first). Advisory only: its pick never feeds a battery's selection.

Unchanged: only the owner orders a full battery; no automatic full run; the miss log; the closing record's fields
(plus `selfchecks_carried` when given).

## 2026-12-23: no test twice, pool tests two at a time (owner: "Yes you should prepare the two savings")

Two separate changes to the PC's runner (`engine-1024/battery_mapped.sh`), both in since 2026-12-24 18:18 UTC (owner,
17:41 UTC: "Yes to both"). Each battery's `record.txt` shows what they did. The batteries before them took 212 to 224
minutes; the first finished one with them (batch 7, battery-20261224-140832, GREEN) took 173.

- **`once`.** The always-run stage leaves out a test that already PASSED earlier in the same battery. Every test of the
  always-run set still runs in every battery, so the 2026-12-13 rule reads as before. A test that did not run, failed,
  was skipped or xfailed earlier runs here; a missing or cut report leaves nothing out. A second check, apart from the
  plugin, turns the battery red if a left-out test has no PASSED line. In battery-20261223-100437 (batch 5) this stage
  took 35 minutes and all 4,286 of its passes were repeats.
- **`pool`.** The split of "Pool stage on 3 workers" above, with two workers, not three: `-n 2 --dist loadgroup -m "pool
  and not timing and not procpool"`, then `-m "pool and (timing or procpool)"` alone. It runs serially when two workers
  do not fit in 70% of the free memory at 4.5 GB each, when another run holds the heavy-run lock, or when the last
  battery that reached this stage passed 70% of memory in its pairs, ended during them or left no reading. The two
  halves must add up to the whole pool cell, or the battery is red.
  Timing run on the PC, 2026-12-24, batch 6's head e294c524c: all 417 pool tests had the same outcome as in that head's
  serial stage. One at a time took 76.2 minutes; this way took 39.7 (24.0 in pairs, 15.6 alone). At least 10.3 GB of
  the PC's 31.8 GB stayed free during the pairs.
- **What this gives up.** `once` drops the second look at a flaky test, which was also the only look without the
  test-selection plugin; in the 20 batteries checked that look found nothing new. The pairs run with 6 BLAS threads
  each, the serial stage with the machine's 28; a test that depends on the count would have shown in the timing run.

The closing record's fields and POLICIES.md are unchanged by both.
