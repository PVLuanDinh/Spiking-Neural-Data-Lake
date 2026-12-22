# Live home default-deny + persist-off writes nothing (design r1, 2026-12-11)

Row: the 12-11 live-lake leak. My diagnostics outside pytest (`python -c make_brain(...)`,
`python -m snn_data_lake.infra.cockpit`) ran with NORD_HOME unset and wrote to the live home:
an `estop.latch` (07:05:14 CST) and coalition records appended to `brain_lake.bin`
(07:06, 08:26). Nothing in the live home is touched by this row; the stray latch and records stay.
Branch `claude/live-home-default-deny-1211`, off origin/main 6380fd80. Ships only at a restart,
after a verified lake backup, because it changes how the live daemon is entered.

## Measured before design (scratch home, guard armed)

`make_brain(seed=0, persist=False)` with `NORD_PERSIST=0`, 8 ticks, then `respond("stop")`:
- after the ticks: `brain_lake.bin` = 1,905 bytes (coalition records; persist=False did not stop them);
- after the stop: plus `estop.latch` = 102 bytes.
So both writers the coordinator named are real, and `persist=False` gates neither.

## Item 3: did the diagnostic stop reach hardware? No.

`SerialArm` is constructed only in `sensorimotor/live_arm.py` (the `snn-arm` console script), never on
the `make_brain` path, and it refuses to drive hardware while `arm_config.SAFETY_CALIBRATED` is False
(it is False on main). The probe's arm was the MuJoCo `So101Arm`. The stop reached the simulator and
the latch file only.

## Part 1: the live home is default-deny

`substrate/home.py::home()` today refuses the live home only under pytest or `SNDL_LIVE_HOME_GUARD`.
Change: it refuses the live home in EVERY process unless `SNDL_LIVE_HOME_OK=1` is set.

- "The live home" = what `home()` resolves to when that equals `_default_live_home()`, whether
  NORD_HOME is unset or points at it explicitly. The existing `_refuse_if_live` comparison is reused.
- Under pytest or `SNDL_LIVE_HOME_GUARD`, the refusal stays absolute: `SNDL_LIVE_HOME_OK` cannot
  override an armed guard (a test cannot opt into the live lake).
- Refusal raises the existing `LiveHomeRefused` before `os.makedirs`, with a message naming the
  opt-in. No fallback: nothing ever substitutes a scratch home on refusal.
- Opt-ins (the only two): `learn_daemon.bat` (`set SNDL_LIVE_HOME_OK=1`, beside NORD_SELFMOD) and the
  frozen launcher `integrations/packaging/snn_ui_main.py` (sets it before importing learn_daemon).
  `python learn_daemon.py` by hand then refuses until the operator sets it: intended.
- Paths that bypass `home()` (`_log(path=...)` explicit, `move_gate`, `selfcheck_cache`, instruments
  that read the live lake by `_default_live_home()` for read-only audits): `_log`'s explicit-path
  branch gets the same default-deny; the read-only audit readers keep their own live-lake handling
  and are listed, not changed (they open read-only; a census line below pins that).
- Disclosed consequence: `snn-demo`, `snn-loop`, `snn-arm` and ad-hoc probes now need NORD_HOME or
  the opt-in. A `So101Arm` built with neither comes up STOPPED, because `_honour_sidecar` already fails
  closed on an unreadable home. Safe direction; no brainstem change.
- E-STOP is not weakened: `_persist_latch` already swallows a home failure and counts it, so a stop
  under a refused home still stops in-process.

Reds:
- R1 bare build: subprocess, NORD_HOME unset, no guard, no opt-in, `HOME`/`USERPROFILE` pointed at a
  temp dir so `_default_live_home()` is a decoy: `make_brain(seed=0)` raises `LiveHomeRefused` and the
  decoy live home is not created.
- R2 daemon without opt-in: same decoy; `learn_daemon.main()` exits with LiveHomeRefused naming
  `SNDL_LIVE_HOME_OK`, decoy not created, and no scratch home appears anywhere it could fall back to.
- R3 opt-in works: same decoy plus `SNDL_LIVE_HOME_OK=1`: `home()` returns the decoy.
- R4 guard wins: under pytest, `SNDL_LIVE_HOME_OK=1` with NORD_HOME unset still raises.
- R5 entry pins: `learn_daemon.bat` and `snn_ui_main.py` each set the opt-in (source check), and
  nothing else in the tree does (grep pin), so a new opt-in is a reviewed change.

## Part 2: persist-off writes nothing to the home

The contract: a brain built with `persist=False`, or any process with `NORD_PERSIST=0`, leaves the
home directory byte-identical (no new file, no growth).

One guard on the append path: the lake's single append funnel (`BinLog` append/append_many, reached
through `_log()`) checks one predicate, `home.writes_enabled()`, false when `NORD_PERSIST=0`. When
false it writes nothing and counts the skipped record on the log (`skipped_persist_off`), so the drop
is visible, not silent. Per-brain `persist=False` reaches the same predicate: `make_brain(persist=False)`
does not attach the coalition journaller (`AutonomousArm` gets `persist` and skips `LakeJournaller`),
because a process can hold persist=True and persist=False brains at once and an env flag cannot tell
them apart. Cockpit records go through the same funnel.

The latch is the exception I recommend keeping, and it is a choice for A and B:
- (a) Keep the latch write under persist-off. It is a brainstem writer (`so101_arm._persist_latch`);
  changing it needs the envelope approval path, and suppressing it means a daemon that ever ran with
  NORD_PERSIST=0 would restart un-stopped. Default-deny already keeps it off the live home.
  The persist-off red then asserts "home unchanged except `estop.latch`", with the latch listed as
  exempt-with-reason. RECOMMENDED.
- (b) Skip the latch under persist-off (one guarded line in `_persist_latch`). Needs A+B's specific
  recommendation on record and touches the envelope; buys a fully byte-identical home.

Reds:
- R6 the measured leak: the probe above (8 ticks + stop) leaves `brain_lake.bin` absent or unchanged.
  Fails today (1,905 bytes).
- R7 cockpit self-check: `cockpit.main()` run with NORD_PERSIST=0 leaves its starting home unchanged
  (already landed as f71622578 via throwaway_home on the E-STOP branch; carried here).
- R8 census: one persist-off session that exercises every writer the suite can reach in under a
  minute (brain ticks, sleep entry, chat respond, the stop path, cockpit chat and arm pumps) snapshots
  every file under the home (size + crc32) before and after; any change other than the exempt latch
  fails and names the file. A new writer that bypasses the funnel turns this red without anyone
  having to list it.
- R9 funnel mutant: force `writes_enabled()` True: R6 and R8 go red (proves they can).

## What this does not do

No change to the five brainstem files under (a). No change to the live home, its latch or the
appended records. Read-only live-lake instruments keep their current handling.

## Build record r1 (2026-12-11, after A+B confirmed r1 with six adds)

Built in 7618fd38: `home()` default-deny (`LIVE_HOME_OK`, `_live_ok`, `_refuse_live_by_default`, the
same refusal on `_log`'s explicit-path branch); the persist-off funnel `binlog.WRITES_OFF` checked by
`append`, `extend` and `rewrite` (skips counted in `skipped_writes`), `_log` returns an uncached
`_AbsentLog` instead of creating a missing lake inside the scope; every public `Brain` method and
construction run inside `home.writes_off(not persist)`; `learn_daemon.main()` resolves `home()` first,
before the singleton lock, the chdir and the brain; opt-ins in `learn_daemon.bat` and
`integrations/packaging/snn_ui_main.py`.

How each add landed:
1. (A) persist=False disables writes on its own: the scope is per Brain call, from the brain's own
   resolved `_persist`, so NORD_PERSIST does not have to be set. Deviation from r1, disclosed: the
   funnel does NOT read NORD_PERSIST directly. NORD_PERSIST=0 still reaches it through the brain
   (persist=None resolves from it), and an explicit `persist=True` keeps winning over the env, the
   existing rule at `Brain.__init__` ("AN EXPLICIT persist= NOW WINS OVER THE ENV OFF-SWITCH").
2. (A) R8 stays whole-home: `test_r6_r8_...` crc32-snapshots every file under the home, not the lake.
3. (B) Launcher census, read-only, this machine, 2026-12-11 ~08:50 CST:
   - Scheduled tasks: none starts the brain (the only SNDL task is the leak guard).
   - Startup folder, Start Menu, both desktops, HKCU/HKLM Run keys: nothing starts the brain.
   - In the repo: `learn_daemon.bat` (opted in); `snn-learn-daemon.vbs` (the login autostart, which
     only runs `learn_daemon.bat` beside it, so covered); the frozen `snn-ui.exe` via
     `snn_ui_main.py` (opted in). No Remote Control launcher references the daemon.
   - NOT covered, fail closed, name in the restart note: `python learn_daemon.py` by hand; stale
     copies of `learn_daemon.bat` outside the live checkout (`D:\AI-project\sndl-gitattr`,
     `D:\AI-project\sndl-d14`, `spiking-neural-data-lake\0\rv10-c370-*`), which lack the line.
   - The daemon was not running at census time.
4. (A) Coalition writer note: beside the scope in `engine/brain.py`. Any future reader of coalition
   content excludes the 36 stray ids c6606150-c6606185 by this record.
5. (B) Coalition ids enter no digest and no seed key. The only use of the coalition count is
   `GlobalWorkspace.attach_ring(base_ordinal=tag_count(_T_COALITION))`, so the next live coalition
   id is shifted by +36. The id sits inside its own record's payload, so it reaches only that
   record's BinLog dedup fingerprint. No module in src reads coalition content back from the lake.
6. Restart: the code and the `.bat` line ship together; without the line the daemon refuses to start.

Reds, measured: R1 bare make_brain refuses (red under the mutant `_live_ok` always True); R2 daemon
without opt-in refuses, nothing created; R3 opt-in reaches the decoy; R4 armed guard beats the opt-in;
R5 only the two launchers set the opt-in (it first caught my own comment in learn_daemon.py naming
the assignment; reworded). R6/R8 and the R9 funnel mutant run under the heavy-run lock.
