# hot-homestat REPORT (2026-10-19)

Route: investigate (lane hotfix). Branch claude/hot-homestat-1019, base d639bb87.

## Change
`src/snn_data_lake/substrate/home.py::_scan_home_entries`: `os.stat(e.path)` is now taken ONCE per file entry
before the `any(os.path.samestat(...))`, instead of once per live-home file. Refusal semantics unchanged
(alias handling, recursion, entry cap, hardlink refusal and message).

## Counts (os.stat calls from `_scan_home_entries`, scratch home N=40 files, live home M=25 files)
- before (HEAD function): 1000 (= N*M)
- after: 40 (= N)
Script: `.lane-tmp/count.py` (not committed).

## Tests (OMP/MKL threads=1, `--no-cov -p no:cacheprovider`, one file at a time)
Round 1 (no `_native`): test_home_guard (26), test_home_pytest_tripwire (8), test_world_red_probe_guard (3),
test_growth_loop (66) rc=0 before and after; they include 3 existing hardlink-refusal tests in test_home_guard.py
(lines 192, 212, 239), so no new test was added.
Round 2 (lead supplied `_native.cp314t-win_amd64.pyd`, sha256 f2108fbf..., gitignored, not committed):
the 12 Brain files that failed on missing `_native` were run at HEAD~1 (old `home.py` swapped in; git stash is
hook-denied) and at HEAD (fix). All 12 rc=0 BEFORE and AFTER, 594 dots (passed) each run, 0 FAILED/ERROR:
test_g9_live_home_boot, test_sleep_pressure, test_g5_readout_cells, test_r2_p3_percept_transitions,
test_r2_replay_hydration, test_r2_sleep_redo, test_r3_structural_hydration, test_replay_hydration_instrument,
test_sleep_plasticity_ab, test_sleep_pruner_census, test_staged_sleep_bout, test_taught_campaign.
Final `home.py` byte-equals the committed fix (cmp checked); `git status` clean apart from `.lane-tmp/`.

## Could not verify
- No wall-clock claim (battery running). Counts only.
- The pre-change run swapped the old file in temporarily (git stash is denied by a hook) and restored the new one;
  final file equals the committed fix.
