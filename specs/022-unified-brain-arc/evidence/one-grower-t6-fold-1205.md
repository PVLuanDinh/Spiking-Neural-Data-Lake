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

## 6. Reviewers' ruling and folds (2026-12-05 09:30Z relay)

Reviewers A and B CONFIRMED T6a at 2880e43c. Q1: the T6a / T6b split is acceptable. Q2: ledger identity by
object, as built; the red now also uses a second ledger OBJECT over the grower's own store. Q3: `run_arm`
poses through a Grower only at T6b, with a red that the rows are byte-identical on a dev seed; results on the
bare loop stand as measurements of the head they ran on.

1. **Closed gate (A), built.** `Grower.run` refuses (AdmissionRefused, nothing written) while the engine's
   `growth_refused` is set or its growth gate reads closed on the current trajectory. Red:
   `test_run_refuses_while_growth_is_refused_or_the_growth_gate_is_closed`. Disclosure: this is one more read
   of the gate, at pose-run time, outside the once-per-refit read; the gate is a pure function of the
   trajectory as built.
2. **Admission guards (A), NOT established.** A taught loop run through the grower still admits by its own
   code (`make_admission` + its ledger rows), not through the grower's percept guards (the five T2/T3 guards,
   the label gate's percept path). T6b routes them.
3. **Dormancy / P2 (A+B), dated item 2026-12-05.** `Grower.pose` and `Grower.run` have a TEST CALLER ONLY.
   They expire at T6b or the first real caller, whichever is first; if T6b is abandoned they are deleted. The
   dormancy table is keyed by module and `grower.py` is live, so it has no slot for a function-level row: this
   paragraph and the BATTERY-OWED line are the record. Until T6b there are TWO ways to run a taught loop (bare
   `GrowthLoop.run`, and through the grower): a dated P2 item, closed by T6b's deletion of the bare path.
4. **Restart (A), owed with T6b.** The posed registry lives in memory. After a restart a taught problem with
   open ledger rows is not held by the grower until it is posed again; the re-pose rule (who re-poses, from
   which ledger rows, and what happens to a loop found open) is not designed here.
5. **The brain's refusal with no posed owner.** `Brain` refuses a learner admission or effect whose problem
   no posed actor owns (`engine/brain.py` `_need(pid in actors, "admission before actual posed owner
   binding")` and `"effect before actual posed owner binding"`, the G9 context path). No row of the one-grower
   design names the step that removes it. Reading recorded here: T6b at the earliest, because only there does
   the grower's registry replace `_g9_actors` as the owner binding; it needs its own line in T6b's scope and
   also depends on the posed-door retirement the join design (PR 31) is waiting on. Until then "waits for
   T6" (PR 40) means "waits for T6b's owner-binding line", not for T6a.
