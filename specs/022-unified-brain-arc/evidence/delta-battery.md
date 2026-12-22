# Delta battery (owner, 2026-12-17): evidence record

The binding rule is in `docs/POLICIES.md`, cross-cutting invariants, "AMENDED 2026-12-17, owner: A DELTA BATTERY MAY
RE-RUN A SELECTED BATTERY'S HEAD". The tool is `src/snn_data_lake/gates/delta_battery.py`; its reds are
`tests/test_delta_battery.py` and the delta case in `tests/test_policy_manifest.py`.

## Owner text
- 2026-12-17 01:57Z: "Use test-selection to speed up".
- 2026-12-17 01:59Z, decision card "Should repeat battery runs after test-only fixes rerun just the affected tests?":
  chose "Yes, build the quick re-run".
- Spec: reviewers A+B (relayed by the PR 89 owner, 2026-12-17). A full battery stays the owner's alone to order.

## Why
A selected battery on the owner's machine takes about 3 h (pytest about 60 min). On PR 89 every tests-only fix cost a
whole new battery, though the production code it measured had not changed a byte.

## Disclosure: the map is static
On 2026-10-02 the owner chose a RUNTIME reader map over a static one for the docs-only battery. This battery's map is
STATIC (AST imports, string names, directory listers) because the base battery keeps no per-test runtime records of
which test reads which test helper. The allowlist is what makes a static map tolerable here: `src/`, `tools/`,
`conftest.py`, `tests/fixtures/` and `tests/instruments/` cannot change, so the code under test is byte-identical to
the head the selected battery measured, and only edges between `tests/` files and data files need finding.

The root package's lazy `__getattr__` / `_MOVED` edges (research note TEST-SELECTION-SPEED-1217) are `src/`-side and
cannot move under the allowlist, so the walk does not reuse `dormancy_gate.import_graph()`, which walks `src/`.

## Refusals (`--check`; exit 2, nothing runs)
- The tree is dirty.
- The first result is not a `mode selected` battery, or a later link is not `mode delta`, or a head in the chain does
  not descend from the one before it.
- This would be delta 4 on one selected battery (also refused by `policy_manifest --certify --delta-from`).
- The base result has no `stages always_run=<v>,parallel=<v>,timing=<v>,pool=<v>` line, or any value is not `done`
  (`stopped`, `not_run`): a battery stopped at its first red never measured the later stages (reviewer B, PR 121
  review; line format by the PR 121 owner; `pool=done` only when both pool halves finished).
- The base result has no `envkey` line, or the runtime key differs (interpreter build, `sys.platform`,
  `platform.machine()`, `Py_GIL_DISABLED`, installed packages, native extension bytes: `delta_battery --env-key`, a sha256 truncated to 16 hex). An `envkey` line is never
  added to an old result file by hand. Not the boot run-env key (`engine.brain.run_env`): that one imports the
  engine and names thread variables, not packages.
- Nothing changed since the previous link's head, or (at `--select`) a RED id of the previous link whose file is not
  reached by the diff since that link: its own file, its import walk, or a data file it names (reviewer B: no re-rolls
  of the same code, even behind an unrelated edit, to fish a flaky RED green).
- A chain RED id whose file or test the fix deleted or renamed (reviewer B: a RED must pass, not disappear; its
  removal needs both reviewers named in the record, outside this tool).
- The import walk reaches any `conftest.py` (its collection hooks are out of reach).
- The diff from the base head is empty, or any path in it is off the allowlist: `tests/**/*.py` except `conftest.py`,
  `fixtures/` and `instruments/`; `*.md`; `specs/**/evidence/*.json`.

## Selection (`--select`)
The chain's RED pytest ids, `FAILED` and `ERROR` lines both (a RED id in a selected file runs as the file); changed and added test files; every
`tests/` file that imports a changed, added or deleted `tests/` module, or a `tests/` helper that names a changed data file's basename, to a fixpoint (any import spelling,
function-local, `import x as y`, relative, or a string constant naming the file or its dotted name, which covers
importlib by path; only `test_*` files run); every test file that lists a tree (glob/rglob/iterdir/listdir/scandir/walk together with `__file__`,
`ROOT` or a string under `tests/`, `docs/` or `specs/`), on any change (reviewer A: a new evidence JSON must reach a
test that globs its directory; the count is printed); every test file
whose source names a changed data file's basename; the always-run set. Ruff, `run_selfchecks.py`, every gate and
`policy_manifest --assert`/`--certify` run in full. Every
pytest stage (the parallel stage, `-m pool` and `-m timing`) takes `selected.txt` with its own marker; no pytest stage
runs unselected.

The 1216b red: battery landing-batch-r3-1216b went red only in `test_pool_marker_census.py` after a pool-marked test
left `test_real_percept_stream.py`. Modifying or deleting that module selects the census on the real tree.

## Runner recipe (the PC keeper's watcher)
1. Every selected battery writes `envkey <delta_battery --env-key>` and its `stages` line into its result file. A battery run before this
   line exists cannot be a delta base.
2. A delta run: `python -m snn_data_lake.gates.delta_battery --select R.result.txt [D1.result.txt ...]
   --always-run <always_run.txt> --out <dir>`. It prints the `--delta-from` arguments; each `sha` is the full sha256
   of that result file's bytes as written. `policy_manifest` records the chain and never re-checks the sha.
3. Run the selected battery's stages with every pytest stage given `<dir>/selected.txt` instead of the testmon
   selection and writing `--junitxml`.
4. `delta_battery --verify <dir> <junit.xml ...>`: every chain RED id must be collected and PASS; a fail, error, skip,
   xfail or missing id makes the delta RED. A file-level RED (a collection error) passes only when its file collects at
   least one case and every case passes. The RED ids come from the chain's result files themselves (paths in
   `<dir>/chain.json`, re-read and re-hashed; `red.txt` is informational). It writes `<dir>/verified.json` (the
   verdict, each result file's sha256, each junit report's sha256). Only then certify: `policy_manifest --certify --battery delta --selection-key <R's key>
   --delta-from ... --delta-verified <dir>/verified.json`, which refuses a missing or failing verification, result shas
   that differ from `--delta-from`, or a junit report changed since, and records the hashes.
5. The result file says `mode delta`. Every file in `<dir>/carried.txt` goes to the miss log as deselected, with the
   base battery's verdict and its result sha; a file marked `partial` ran only its RED ids.
6. A delta battery never promotes selection data: it runs no testmon collection (reviewer A, PR 121 review).
7. The record's `selected_since_full` counts selected AND delta batteries since the last full one; `chain` tells them
   apart.

## Named blind spots
- A test that reads a data file through a computed path that never spells the file's basename.
- Coupling through module state between test files that do not import each other (order under xdist).
- A test that names another test by a node id string built at runtime.
- A non-Python child reading a changed test file.
- `conftest.py` collection hooks (e.g. `pytest_collection_modifyitems`) see test files added or removed; the delta
  does not re-run what they influence.
- The run-time check that every RED id passed relies on the junit reports the runner writes.

## Counts
None yet. The first delta waits for A+B sign-off, its own selected battery on the owner's machine, and a base battery
whose result carries an `envkey` line.
