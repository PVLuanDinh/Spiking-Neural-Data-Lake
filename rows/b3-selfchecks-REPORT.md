# b3-selfchecks REPORT (branch claude/b3-selfchecks-1020, base ab2f68c1, commit 7ac060f1)

Files: run_selfchecks.py, tests/test_run_selfchecks_tools_stage.py (22 tests, was 8).

| item | change | red shown |
|---|---|---|
| a | `SNDL_LIVE_HOME_GUARD=1` in `_ENV` (39 subprocess modules + 7 TOOLS_GATES) | probe pops NORD_HOME, calls home(): old code REACHED the fake live home (rc 3), new REFUSED (rc 0). Three tests (direct env, run_tools_gates, run_all env=) |
| b | `_rearm_guard()` before EACH in-process check (guard + NORD_HOME) | check 1 pops both; old loop gave checks 2,3 `(None, None)` |
| c | `isinstance(code,int) and code==0` | expected values come from a REAL interpreter (None,0,1,False,True,0.0,'x',IntEnum 0/1,np.int64(0)); old `type() in (int,bool)` failed IntEnum 0 |
| g | latch test: CORE/TORCH empty, fake USERPROFILE home with planted estop.latch | passes on new code; RED (planted latch gone) on a runner copy whose latch path is `~/.snn_data_lake/estop.latch`. Positive control: runner's own stale latch IS cleared |
| h | quiet when home already gone; stderr closed/None -> os.write(2) -> file in home's parent; scratch rmtree reports; `_reap_stale_homes` at import (>24 h, dirs only, never younger/other names/files) | each test fails on the pre-fix file (reaper: no function; age-floor mutant not run separately, the young-dir assert covers it) |
| k1 | `TIMING_DEFERRED=["gates.amdahl_gate"]`, `battery_partition(defer_timing, timing_only)`, `main(argv)` with `--battery --defer-timing` and `--timing-only` | partition test + main() wiring test fail on old file; partition raises if a deferred module is not in-process |

Tests run (WSL -> Windows .venv-lake python, OMP_NUM_THREADS=4, `--no-cov -p no:cacheprovider`):
- new code: `tests/test_run_selfchecks_tools_stage.py` 22 passed, rc=0.
- pre-fix run_selfchecks.py + new tests: 14 failed (rc=1), list in the commit message.
- `ruff check .` rc=0, `ruff format --check .` 659 files formatted.
- spot check: `snn_data_lake.substrate.home` self-check as a child with guarded `_ENV`: rc=0.

Unverified / disclosed:
- Single commit for all items (they share two files); the "one change per commit" rule was not met.
- No full `--battery`, `--timing-only` or `--defer-timing` run (load rule); only the flag wiring and partition are tested. Whether other subprocess modules tolerate the guard in `_ENV` was spot-checked on one module only.
- `snn_data_lake.__file__` was this worktree; `_native.cp314t-win_amd64.pyd` sha256 f2108fbfba31a55aceac6d605f1da123ed1eaf37186aa99aaae3925dd9927f8b, not compared to the int3 build.
- The first red run of the tools-gate test used a stale USERPROFILE in `_ENV`; the old code's probe only called home() (makedirs on the existing live dir, no write). Fixed in the test (it now patches `rs._ENV`) and re-run.
- Red scratch copies live in D:\AI-project\lanes\.b3-selfchecks-copies (outside the repo).
- Hub: route line declared `fix -> implement`; the `implement`/`finalize` chain (polish, review, smoke) was NOT run in this report. graph-exists was run for the reaper and partition capabilities: no lexical match (not under src/).
