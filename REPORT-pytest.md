# battery-pytest lane: REPORT (INTERIM, 2026-10-18)

Status: owner decision #3900 implemented except the two parts that need `resource:timing`
(the full-suite baseline and the routine-vs-full wall time). The claim is held by other lanes
(battery-cache until 02:28 at last check); a retry loop is running. Nothing below claims a
saving in seconds yet.

## Owner decision #3900 (implement)

| item | state |
|---|---|
| (a) declare pytest-testmon under P7 | BLOCKED on a held path: `tools/dependency_ledger.py` is claimed by `r02-edge`. Delivered as two patches (see below); `dependency_ledger --assert` is green on this branch because the declaration is not in it. Applying the patches together makes it green (verified on my tree before reverting: `gate OK`, `test_dependency_ledger.py` 9 passed). Note #3902 posted, no answer yet. |
| (b) the two command forms written down | DONE, commit 7e6c7275, in the `[tool.pytest.ini_options]` comment block of `pyproject.toml`. |
| (c) the red | DONE, below. |
| (d) routine vs full wall time | PENDING `resource:timing`. |
| `.testmondata` out of git | DONE, commit 12eaf4df. |

Patches (apply together, in this order, by the integrator or by `r02-edge` once the claim is free):
- `D:\AI-project\lanes\battery-pytest-pyproject-dev.patch`: adds `pytest-testmon` to `[dev]`.
- `D:\AI-project\lanes\battery-pytest-ledger.patch`: adds `pytest-testmon` to `TOOL_DISTS`.

Process note: I edited `tools/dependency_ledger.py` before seeing the claim, then reverted it
and committed nothing to it.

## The routine form is NOT the one in #3900

#3900 gives `pytest -m "not slow" --testmon`. Measured on this tree (Python 3.14.6 free-threaded,
pytest 9.1.1, coverage 7.15.3, pytest-testmon 2.2.0), that command does not select anything:

1. `testmon: selection automatically deactivated because -m was used` and every test re-runs.
   `--testmon-forceselect` keeps selection on together with `-m`.
2. Under the default coverage core (sysmon) testmon's per-test attribution is incomplete, so it
   UNDER-selects: after a no-op edit to `affect_integrator._clamp`, which 7 tests reach, it
   selected 1 (`1 passed, 27 deselected`). That reads as a green run that skipped 6 affected
   tests. `COVERAGE_CORE=ctrace` selected all 7.
3. `--no-cov` is needed: the 70% gate is meaningless on a subset.

Written down as: `COVERAGE_CORE=ctrace pytest -m "not slow" --testmon --testmon-forceselect --no-cov`.
Cost of ctrace: the recording run is slower (53 s vs 18 s on the 28-test sample).

## The red (c), 28 tests over 3 files (signal_ring, affect_integrator, dependency_ledger)

Script: `D:\AI-project\lanes\tmp\red-testmon.ps1 ctrace`; output `...\tmp\red-ctrace.out`.

| step | result |
|---|---|
| A baseline, fresh DB | 28 passed (records) |
| B nothing edited | `28 deselected in 0.22s`, nothing selected |
| C no-op edit in `affect_integrator._clamp` | `7 passed, 21 deselected`; only `test_affect_integrator.py`; the signal_ring and dependency_ledger tests untouched |
| D edit reverted | the same 7 re-selected (a revert is a change), then |
| E again | `28 deselected`, nothing selected |

Same sequence under the default sysmon core: B and E identical, C selected 1 of 7. That is why
ctrace is in the written-down form.

Known limit, stated in the pyproject comment: tests that start child interpreters are invisible
to testmon's tracer. That is the `slow` shape, which is why routine batteries never certify.

## Not done yet

- Task 1 (measure `--durations=50`, spawn/tick/fixture/import grouping, `-X importtime`).
- Task 2 (fixes, one change per commit, before/after).
- (d) routine vs full wall time.
All three need the full-suite run under `resource:timing`.

## Prior numbers (memory, not re-measured here)

`-m "not slow"` removes only the 2 `slow` tests (`test_brain_growth_restart`, about 30 s of 1143 s
at battery #50). The suite's large blocks are the in-process self-checks
(`test_selfchecks.py::test_core_selfcheck_in_process`, 167 s for `brainstem.autonomous_loop`
alone) and `test_episode_durability` (152 + 37 + 37 s). testmon's saving depends on the diff,
not on `slow`.
