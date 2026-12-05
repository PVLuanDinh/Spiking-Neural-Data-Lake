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

## 7. T6b design lines (2026-12-05 ~10:45Z, for reviewers A and B, written before the build)

**What T6b binds.** The Grower becomes the ONE place in `src` that constructs a taught grow-attempt loop.
- `Grower.pose_taught(owner, problem, *, factory, teach_schedule, projections, unit_arm, k, admission, ...)`:
  refuses unless `owner.grower is self`; calls `CanonicalGrowthAdapter.for_brain` (the existing door that binds
  the REAL owner actor into `Brain._g9_actors` through `bind_part_d_reader`), builds the loop over the grower's
  own ledger (`engine.unit_ledger`) with `adapter.grown_source(ledger)`, registers it, returns it. This is the
  owner-binding line: the brain's refusals ("admission/effect before actual posed owner binding",
  `sync_actor_context` "live context lacks its real owner actor") are NOT loosened; the grower is the caller
  that makes them pass, and a red shows a learner event refused before the pose and accepted after it.
- `Grower.pose_arm(learner, problem_id, source, *, unit_arm, k, ...)` for a learner that is not the brain's
  (G3's `ArmLearner`), on `Grower.over_ledger(ledger)`: a grower with a ledger and no percept engine (its
  `observe`/`tick` refuse). `run_arm` and `c10_pair` go through it. Red: on a dev seed the ledger rows are
  byte-identical to a bare `GrowthLoop` built in the test.
- A static red: no `GrowthLoop(` construction in `src` outside `growth/grower.py`. This closes T6a's dated P2
  item for `src` ("two ways to run a taught loop") and gives `Grower.pose`/`run` their real callers.

**growth.batch_size, single live site.** Both pose methods take `unit_arm` (COL / SINGLE / BATCH9) and `k` and
compute `batch = column_batch.batch_size(unit_arm, k)` in one private helper in `grower.py`; no caller passes a
batch number any more (`run_arm(batch=9)` becomes `unit_arm="BATCH9"`, k = 8, the same 9). No default arm:
which unit arm is live is G3 P4a's unread result, so the caller names it and the name is kept on the posed
entry. The dormancy table's `column_batch` row says it retires at the first live-root loop passing
`column_source/batch_size`; this build passes `batch_size` only, so the row is re-worded, not retired.

**Budget values.** The brain's ledger view carries `values=None` (percept writes births only). A taught
problem needs them: `pose_taught` sets `BudgetValues(first=taught_problems.FIRST_BUDGET (52), beta=None)` on
the grower's ledger if unset, in `grower.py`. Both are the frozen values as they stand (beta None = the second
positive-spend problem is refused until G3's dated dev amendment). `engine/brain.py` is not edited.

**Restart / re-pose rule.** The posed registry stays in memory. After a restart the Brain restores
`_g9_actors` from the lake; the grower holds a taught problem again only when its caller calls `pose_taught`
again with the SAME factory (the adapter already refuses a differing one: G9_ENGINE_CONFIG_DRIFT). The loop
resumes from the ledger rows (spend, attempts, unsettled batch). Nothing re-poses by itself; `run` on an
unposed id refuses. Reds on a throwaway home: same-factory re-pose continues the ledger; a differing factory
is refused; `run` before the re-pose is refused.

**Files touched.** `growth/grower.py` (the methods), `instruments/growth_campaign.py` (two construction
sites), `gates/dormancy_gate.py` (one row's wording), one new test file, this record, BATTERY-OWED-PR23.md.
NOT touched: `growth/growth_loop.py`, `engine/brain.py`, `readout/posed_problem.py`, the five brainstem files.

**Frozen plans and pins.** No frozen plan value changes. `grower.py` changes, so any pin over its source goes
stale and the percept fingerprint must be re-read on the owner's machine (percept code paths are not edited;
`Grower.__init__` gains nothing the percept path reads). G3 rows already measured on the bare loop stand as
measurements of the head they ran on (A+B, section 6).

**Stays owed after this build (named T6c here).** (1) Moving `Ledger` and the loop body into `grower.py` as
`TaughtProblem`, porting `tests/test_growth_loop.py`, deleting `GrowthLoop` / `NeurogenesisSelfImprove`: needs
the fingerprint A/B on the owner's machine, PR 18's holder, and the stacked threads told. (2) Section 6 item
2: taught admissions still go through `make_admission` and their own ledger rows, not the grower's five
percept guards or the label gate's percept path; routing them is a behaviour change that needs its own design
lines. (3) Tests still construct bare loops until the port. (4) Any run on the live home, the first live
restart on this build and the legacy migration: the owner's own yes.

**Not known.** Whether G10's driver (PR 40/44) can supply `factory`, `teach_schedule` and `projections` for
every TRAIN problem it teaches; whether the join caller (PR 31) needs more from the pose than the bound actor.
