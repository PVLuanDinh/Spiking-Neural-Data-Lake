# battery-xdist report (2026-10-19) — steps 1-4 done (round 2: loadgroup), step 5 NOT done

Branch `claude/battery-xdist-1019`, base d639bb87. Route: `fix, few files (test-infra) -> implement (context: SNDL)`.
Env: `snn_data_lake.__file__` = this worktree; `NORD_HOME` under `.lane-tmp/`; `OMP/MKL_NUM_THREADS=1`.
Note for the env recipe: WSLENV needs `PYTHONPATH/l` and `NORD_HOME/p` (path-translating); plain `PYTHONPATH` resolved to the main checkout, not the worktree.

## 1. P7 — nothing to add
`pytest-xdist` is already in `pyproject.toml` `[dev]` and `tools/dependency_ledger.py` `TOOL_DISTS` (owner-approved 2026-08-20, "battery-pilot parallel runner"). `dependency_ledger.py --assert` rc=0 ("gate OK"), `--self-check` "5/5 criteria proven falsifiable". No pyproject / ledger patch needed; no claim taken on them.

## 2. Parallel-safety sweep (static, grep over tests/, 205 files)
Safe already:
- NORD_HOME: `tests/conftest.py::_hermetic_home` is autouse + function-scoped (`tmp_path/nord_home`) — per test, so per worker.
- Ports: no fixed TCP port in tests. The one server test, `test_cockpit_actuation.py::test_serve_forwards_the_queue...`, uses `serve(port=0)`. No `8137` / `NORD_TELEMETRY_PORT` in tests/.
- Repo-tree writes: no test names `tools/policy_certification.json`, `doc_reader_map.json`, `graphify-out` or `.coverage` for writing. `--update-baseline` tests (gradient_claim_gate, native_ratchet, r02b_cache_rust) pass tmp paths via monkeypatch / `root=tmp_path`.
- `SNDL_DOC_AUDIT` hook writes `<pid>.jsonl` per process — worker-safe.
- `SNDL_R2_CHILD_DEADLINE_NS`: set in `pytest_configure`, which runs in every worker; each computes its own bound — fine.

Fixed (commit df73b4ae, `test(xdist)`): subprocess timeouts that only matter under load, raised to 300 s (they elapse only on a hang; no assert touched):
- `tests/test_g6_mask_committed.py:88` 30 -> 300
- `tests/test_batch_reconciler.py:64,176` 45 -> 300
- `tests/test_collection_env_leak.py:38` 60 -> 300
Serial before/after: 12 + 11 + 4 passed (rc=0 each). `-n 3 --dist worksteal` on the three: 27 passed, rc=0.

Not proven (static only, a miss is UNKNOWN): `importlib.reload(H)` in test_episode_durability.py / test_signal_calibrator_lake.py and `sys.path.insert` in ~8 files mutate per-process state only (each worker is its own process), so no cross-worker hazard found; module-level singletons that read files outside tmp were not exhaustively traced. The full parallel run (step 5) is the real detector.

## 3. Coverage under xdist
Source (`.venv-lake` pytest-cov 7.1.0, `engine.py` DistMaster): without `--cov-append` the master does `self.cov.erase()`; with it, it keeps the existing data file, and `finish()` does `combining_cov.load(); combine(); save()` — worker data merges ONTO the loaded file. So `--cov-append -n N` is supported.
3-file demonstration (`coverage run -p -m snn_data_lake.sleep.nightly_skills` -> `coverage combine`, then `pytest -n 2 --dist worksteal --cov-append` on test_g6_mask_committed + test_cutover + test_home_guard): self-check data 353 files / 3270 lines -> after pytest 353 files / 7168 lines, 41 passed rc=0. Caveat: I showed growth, not a per-line superset (no pre-copy kept for a set diff); the source read above is the stronger argument.
Use a repo-independent `COVERAGE_FILE` only for dry runs; the real battery uses the default `.coverage`.

## 4. Battery patch
`rows/battery-xdist-battery.patch` (ROUND 2: `--dist loadgroup`, per lead #4177; was worksteal): one hunk, on top of selfcheck-dedup's Section 2 (I applied theirs to a scratch copy to build the context; the combined result patches clean):
`run_stage pytest $PY -m pytest -p no:cacheprovider -n 8 --dist worksteal --cov-append --durations=50`.
N=8 reasoning: peak RSS measured on `PYTHONPATH`-this-tree via psutil poll — test_episode_durability.py 1503 MB (tree 1507), test_pool_selection.py 609 MB single / 1127 MB tree. Host: 32 GB total, 6.6 GB available NOW (B2 battery running), 28 cores. 8 x ~1.5 GB = 12 GB ~= 70% of ~17 GB, which assumes the battery has ended and ~17 GB is free. Cores are not the limit. NOT measured: the heaviest files (test_brain_growth_restart, test_r2_p3_*; multi-minute children) — if any exceeds ~2 GB, lower N. Round 2 (lead #4177): worksteal can split a module's tests across workers and each worker rebuilds that module's `scope="module"` fixtures. Sweep: 28 module-scoped fixtures in 23 test modules, no session-scoped one in tests/. Rather than 23 hand marks, `tests/conftest.py::pytest_collection_modifyitems` (`tryfirst=True`) adds `xdist_group(<module>)` to every test whose fixture closure has a module-scoped fixture (273 of 4307 tests, 23 groups); a test with an explicit `xdist_group` (carried-speed's `carried_state`) is left alone. Serial runs ignore the mark. Gotcha found by checking: without `tryfirst` the hook ran AFTER xdist's own nodeid-suffix pass and grouping silently did nothing (3 of 4 modules split across workers). With it, 4 modules (sleep_pressure, recursive_tom, sleep_pruner_census, interoceptive_tract) at `-n 3 --dist loadgroup -vv`: each group's tests all on ONE worker; 99 passed rc=0. Fixture times were NOT measured per module (load discipline), so ALL module-fixture modules are grouped, not only >30 s ones; the cost is some serialization of those modules (tail latency), visible in step 5's `--durations`.
`--durations=50` under xdist works (aggregated from workers).

## Findings
- PRE-EXISTING serial red on base d639bb87: `tests/test_episode_durability.py::test_recall_reaches_past_working_memory` (episode `when` 615 != 0). Failed 3/3 serial runs here; hot-skills-1019's report records the same failure before and after its change. It is not an xdist issue; the parallel-vs-serial SET comparison in step 5 must carry it on both sides.

## NOT done
- Step 5 (one full parallel run + pass/fail/xfail set vs B1 r3 4256 passed / 2 xfailed, wall time): `resource:timing` is held by `lead` until 05:10 (claim exit 1). Claim again and run:
  `PYTHONPATH=<tree>/src NORD_HOME=<tree>/.lane-tmp/home python -m pytest -p no:cacheprovider -n 8 --dist worksteal --cov-append --durations=50` (after selfcheck-dedup's coverage stage), expect ~4256 + (xfail 2) minus 335 deleted in-process cases, with the one episode_durability red above.
- No wall-clock claims made. No full suite / run_selfchecks / --durations sweep run (load discipline).
- Skill steps not applicable: /preview (no UI), /finalize's push/PR (lane forbids push). TaskCreate/TaskList absent: steps tracked in notes.
