# b3-g9 report (item e)

Worktree D:\AI-project\lanes\b3-g9-1020, branch claude/b3-g9-1020 off ab2f68c1. Commits:

- 90eac0db test(isolation): PostTestHomes recorder + separation / restore asserts
- 4f4322a2 fix(tests): g9 `monkeypatch.undo()` leak removed + watcher test

Verified env: snn_data_lake imported from this worktree; `_native.cp314t-win_amd64.pyd` sha256
f2108fbfba31a55aceac6d605f1da123ed1eaf37186aa99aaae3925dd9927f8b; NORD_HOME under .lane-tmp/nh.

## What changed
- `tests/test_g9_growth_adapter.py`: `monkeypatch.undo()` inside `_owner()`/`throwaway_home()` replaced by
  `with monkeypatch.context()`. Mechanism: undo() reverted `_hermetic_home`'s NORD_HOME and emptied the cleanup
  stack, then `throwaway_home` restored its stale prev (the function home), which stayed set afterwards.
  Added `test_no_g9_test_leaves_its_home_behind`.
- `tests/test_module_home_isolation.py`: `PostTestHomes` (teardown hookwrapper recording NORD_HOME after the whole
  function teardown), module-autouse fixture `post_test_homes`, separation test (two tests, different function
  homes), restore test (every earlier test left the module home), two sensitivity controls (leaked home recorded;
  last test / other module not recorded).
- `src/.../home.py` untouched (throwaway_home did not need a change).

## Red shown
Old undo() pattern restored temporarily in the g9 file, new watcher kept: rc=1,
`FAILED tests/test_g9_growth_adapter.py::test_no_g9_test_leaves_its_home_behind`, recorded set contained
`...test_resource_receipt_refuses_0\nord_home` besides the module home. Fixed file: rc=0.
Copies of the old files: .lane-tmp/g9_old.py, .lane-tmp/iso_old.py (not committed).

## Tests run (OMP_NUM_THREADS=4, `--no-cov -p no:cacheprovider`)
- tests/test_module_home_isolation.py rc=0 (7 tests)
- tests/test_g9_growth_adapter.py rc=0 (14 tests, +1 watcher)
- tests/test_home_pytest_tripwire.py rc=0 (adjacent, unchanged)
- all three together: rc=0, 29 passed (before the final comment-only trim; the two files re-run after it: rc=0)
- ruff check . and ruff format --check . on the whole repo: clean.
- A single node id `...::test_no_g9_test_leaves_its_home_behind` skips (no earlier test recorded), by design.

## For the lead (not done, outside this lane)
1. Cost: module-scoped autouse fixtures make `conftest.pytest_collection_modifyitems` put every g9 test into one
   xdist_group. g9 restart tests spawn child processes, so under `-n --dist loadgroup` the module is now serialised
   onto one worker (the recorder needs that to see the whole module). To avoid it, exempt `post_test_homes` in the
   conftest next to `_hermetic_module_home` (weaker, per-worker coverage) or accept the cost.
2. Sibling mid-test `monkeypatch.undo()` calls remain: tests/test_carried_state_campaign.py:942 and
   tests/test_carried_state_driver.py:628. They do not leak past teardown (no stale-prev restorer around them) but
   run the rest of the test on the module home.
3. The recorder lives in a test module and g9 re-exports it by assignment alias
   (`_post_test_homes = test_module_home_isolation.post_test_homes`; a plain import trips ruff F811). Pytest docs
   discourage importing fixtures; conftest is the documented home (conftest not owned by this lane).

## Not done / unverified
- Codex peer review leg of /review-code failed in all rounds: "usage limit ... try again at Oct 24th, 2026 6:28 PM".
  Rounds 2 and 3 skipped it; only internal reviewers (Opus) ran. Round 3 used two combined reviewers (6 types) instead
  of one agent per type, to cap cost.
- /finalize ship step: /ship and /split-and-ship were not invoked (they use bare git, push and PR creation; the brief
  forbids push and denies bare git; `git.exe reset` is denied). The two commits were made by hand with
  `git.exe commit -- <path>`.
- /update-changelog: skipped by its own rule (tests-only; CHANGELOG.md not owned).
- No graphify update: no src/ code changed.
- No full suite (brief: only touched files).
- Unattended choices: Escalate verdicts and AskUserQuestion steps resolved to the documented default (leave as-is,
  record here). TaskCreate missing: steps tracked in notes.
- Task-observer: obs 2515 logged (implement/finalize chain has no lane mode).
