# One-grower T6 (fold GrowthLoop under the Grower): staging note and first step (2026-12-05)

Status: UNCERTIFIED build note on draft PR 23, for reviewers A and B. Design: docs/handoff/ONE-GROWER-DESIGN-1016.md
section 2 and the T6 row (PR 21).

## 1. What T6 asks, and why it is staged here

T6: `TaughtProblem` = the taught adapter under `Grower`; `tests/test_growth_loop.py` reds ported; A/B "identical
ledger rows on the scripted runs, percept fingerprint vs T5 unchanged"; then `GrowthLoop` and
`NeurogenesisSelfImprove` are deleted, and `Ledger` moves into `grower.py`.

Three facts stop the whole row from landing in one cloud commit:
- The deletion's A/B includes the percept fingerprint, which is pinned to the owner's machine (P2: no deletion
  before its A/B).
- `growth/growth_loop.py` (1,352 lines) is PR 18's file and is imported by 17 files; `NeurogenesisSelfImprove`
  by 34, among them CI1's frozen grower path. PR 35 and PR 36 are stacked on this branch and use `GrowthLoop`
  through `run_arm`. Moving the code now conflicts with every one of them.
- No live root constructs a `GrowthLoop` today (only `instruments/growth_campaign.py`); the dormancy table's
  row retires at the first live-root loop.

## 2. Staging proposed (reviewers to rule)

- **T6a (built here, additive):** the Grower owns taught problems. `Grower.pose(loop)` registers a taught
  problem's grow-attempt loop; `Grower.run(problem_id)` runs it. Refusals: a loop whose ledger is not the
  grower's own ledger object (one grower, one ledger; a grower with no ledger holds no taught problem), an id
  already held (so "percept" cannot be re-posed), and `run` on "percept" or an unposed id.
- **T6b (owed, not built):** move `Ledger` and the loop body into `grower.py` as `TaughtProblem`, port
  `tests/test_growth_loop.py` onto it, re-run the scripted A/B and the percept fingerprint on the owner's
  machine, then delete `GrowthLoop` / `NeurogenesisSelfImprove`. Needs: the stacked threads told first, PR 18's
  holder agreeing to the file move, and the fingerprint run.

T6a adds no flag and no mode: a loop run through the grower is the same object running the same code.

## 3. Check run for T6a

`tests/test_one_grower_t6_pose.py`: the three scripted runs of `growth_loop.main` (pause at 45/52, attempt cap,
solve at 18) run bare on one throwaway lake and through `Grower.pose` / `run` on another: same states, and
`Ledger.rows()` equal row for row. The refusals above each have a red.

## 4. What this does NOT establish

- Not T6: nothing is merged or deleted, and no `tests/test_growth_loop.py` red is ported.
- No live caller poses a taught problem; `Grower.pose` has a test caller only. Whether it needs a dated
  no-consumer row in the dormancy table until G9's engine poses through it is a question for the reviewers
  (the dormancy gate is green as built, since `grower.py` is reachable).
- The percept fingerprint is not touched by this step and was not run.

## 5. Questions for reviewers A and B

1. Is the T6a / T6b split acceptable, or must T6 land whole?
2. One ledger by object identity: right check, or should it be by store?
3. Should G3's `run_arm` pose its loop through a Grower now (it has no percept engine), or only at T6b?
