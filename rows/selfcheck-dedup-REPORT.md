# selfcheck-dedup REPORT (2026-10-19, re-run on the real worktree)

Branch `claude/selfcheck-dedup-1019`, base d639bb87. Commit aca9845b. Worktree `D:\AI-project\lanes\selfcheck-dedup-b-1019`.

**Status: PARTIAL. The build is done and the dry-run proof passes. The full coverage run (brief item 6) was NOT run: `resource:timing` is held by `lead` until 05:10 (board claim exit 1), so the before/after TOTAL and per-file diff are still owed. Nothing below is a claim about full-suite coverage.**

## Route and steps
- Route: `route: dedup refactor, few files -> implement (context: SNDL)`; `code-style` loaded. No task-specific skill matched (not loaded).
- POLICIES P2, P3, P5b and the cross-cutting invariants read. P2 is the governing one: one mechanism survives. The in-process copy is deleted rather than kept behind a flag.
- graphify: `graphify query` on the runner/coverage question returned only generic nodes (1346 matches, 63 shown, none decisive), so the design came from reading `run_selfchecks.py`, `tests/test_selfchecks.py`, `pyproject.toml` and the installed coverage 7.15.3 source directly. No new def or class was added under `src/`, so `graph-exists.js` was not owed.
- TaskCreate/TaskList are not available in this lane; steps were tracked in notes.

## What changed (committed)
`tests/test_selfchecks.py`: deleted `test_core_selfcheck_in_process` and everything only it used (`runpy`, `sys`, `CORE`, `TORCH_GATED`, `_TORCH`, `_IN_PROCESS`). The three other tests are untouched. The docstring now says where the coverage signal comes from. ruff check and ruff format pass on the file.

| | before | after |
|---|---|---|
| tests collected in `tests/test_selfchecks.py` | 338 | 3 |
| in-process self-check re-runs (parametrized cases) | 335 | 0 |

Note: the brief says 331; collection shows 335 parametrized cases (CORE + TORCH_GATED size on this base). Counts are from `--collect-only`.

Tests run, rc captured directly, `--no-cov -p no:cacheprovider -p no:nengo -o addopts=`, OMP/MKL threads 1, `snn_data_lake.__file__` confirmed under my worktree:
- BEFORE (HEAD copy, `-k "not test_core_selfcheck_in_process"`): `3 passed, 335 deselected`, rc=0. I did not run the 335 in-process cases (load rule).
- AFTER: `3 passed`, rc=0.

## Coverage mechanism chosen (shared files not edited)
`pyproject.toml` and `run_selfchecks.py` are held by other agents (shared holders: del-misc, del-reasoning, f2-pkg on pyproject; del-reasoning, lead, r02-lead on run_selfchecks), so an exclusive claim exit 1. I delivered an exact patch instead: `rows/selfcheck-dedup-battery.patch` (Section 1 = those two files; Section 2 = the battery script outside the repo, which I did not touch). Both sections pass `patch -p1 --dry-run` against the git blobs.

Choice: `[tool.coverage.run] patch = ["subprocess"]`, not COVERAGE_PROCESS_START. Read from the installed `coverage/patch.py` and `config.py`: `patch=subprocess` forces `parallel = true` and exports `COVERAGE_PROCESS_CONFIG` (a serialized config) into `os.environ`. `run_selfchecks._ENV` is `{**os.environ, ...}`, so each child inherits it. The venv already carries `a1_coverage.pth` (calls `coverage.process_startup`), so no new site-packages write is needed. `source = snn_data_lake` and the existing `omit` keep working.

Battery order (Section 2 of the patch): `coverage erase`, `coverage run -p run_selfchecks.py`, `coverage combine`, then `pytest --cov-append`. `--cov-append` is on the battery command line, not in `addopts`, so a local `pytest` does not silently append to a stale `.coverage`.

Two small edits ride in Section 1: `r.stderr[-2000:]` becomes `r.stderr[-8000:]` in the failure echo (see below), and the `_assert_tiers_agree_with_regions` docstring stops citing the deleted `_IN_PROCESS`. The comment at `pyproject.toml:329` about runpy's "found in sys.modules" warning is left; other tests may still use runpy (not checked).

## Dry-run proof (3 modules: brain_atlas, connectome, sensorimotor.rank_order_coding)
Scratch rc files and drivers are in `.lane-tmp/cov4` (not committed).
- Subprocess-measured (`coverage run -p` + `patch=subprocess`; 4 data files combined: parent + 3 children) vs the old in-process `runpy` measurement of the same three modules: executed lines **11895 vs 11895; lines only in one side: 0 / 0**; 353 files in each.
- Pytest leg: `pytest tests/test_selfchecks.py --cov-append` onto the combined data: rc=0, missed lines 74410 -> 74356 (it only adds), statements 86305 unchanged.
- This is a 3-module equivalence check, not a total-coverage result.

## Tracebacks (brief item 3)
Planted failing self-check in a scratch package (`.lane-tmp/plant`, driven through `run_selfchecks.run_all`):
- Short stack: rc=1, runner prints `FAIL planted`, and the log contains the innermost frames plus the `AssertionError: PLANTED-FAILURE: ...` line. Reaches the log.
- Deep stack (120 distinct frames): with the current `[-2000:]` cap the log keeps 14 frames and the assertion line but not the `Traceback (most recent call last)` header or the outer frames. With `stderr[-8000:]` it keeps 59 frames. The root-cause frame and message survive at both caps; only the head is lost. So the cap was truncating, and the patch raises the stderr cap to 8000. The `run_all_in_process` echo (`out[-2000:]`) is a different path and is unchanged.

## Environment finding
This worktree had no `src/snn_data_lake/_native.cp314t-win_amd64.pyd` (gitignored build artifact), so `brain_atlas` failed with `ImportError: cannot import name '_native'` before I touched anything. I copied the pyd from `lanes/sndl-b2-int-1018` (read-only source, B2's build). It is untracked/ignored and not committed. The full run needs it.

## Owed: full coverage proof (brief item 6)
Baseline: B2 battery `pytest.txt`, `TOTAL 86240 stmts, 10349 miss, 88%`, `Total coverage: 88.00%`, `4256 passed, 2 xfailed` (path `C:\Users\vinhl\.config\opencode\sndl-runs\2026-10-09-step5\battery-b2-1019\pytest.txt`). Its per-file term-missing rows are the per-file baseline. Note the baseline's pytest included the in-process self-checks; the "after" run must have the patch applied.

To run once `resource:timing` is claimed (exit 0), from a tree with the Section 1 patch applied and `_native` present:
1. `python -m coverage erase`
2. `python -m coverage run -p run_selfchecks.py`
3. `python -m coverage combine`
4. `python -m pytest -p no:cacheprovider --cov-append`
5. Compare the TOTAL line and the per-file rows with the baseline. Report any total loss over 0.5 points, and any file dropping more than 5 points.

Expected risk to check: modules whose lines were reached only by the in-process runner (for example `if __name__` bodies measured through `runpy`, or code under `RESEARCH`/`NENGO_GATED` that the old test skipped) should not lose anything, since the subprocess runner runs the same CORE + TORCH_GATED set. The 3-module diff of 0 lines supports that but does not prove it for all 331.

## Not verified / residue
- Full-suite coverage after the change (above).
- `tools/doc_reader_map.json` lists `tests/test_selfchecks.py` as a reader of several commands; it is a registry/baseline file I must not edit. It may need a refresh by its owner now that the in-process test is gone. Also stale prose elsewhere: `docs/CODEBASE_DIGEST.md:96,145`, and comments in `tools/instrument_guard.py:307`, `src/.../faculties/vsa_structure_mapping.py:42`, `growth/neurogenesis_engine.py:1213` still describe the in-process run. Left alone: out of scope and some are governed files.
- The `--carry` cache path of `run_selfchecks.py` and `--in-process` mode are unchanged; under `--carry`, carried modules are not re-run, so a coverage run must not use `--carry`.
- The B2 battery script was not edited (it is running); apply Section 2 only after it finishes.
