# G11 / T142 -- what a unit and an answer cost as the engine grows: pre-registration (DRAFT)

> **Status: DRAFT, NOT FROZEN.** Written 2026-12-14 against base `697c0961` on a local branch. No seed is claimed.
> The instrument exists and has been run once at small sizes in the cloud as a DEV look (`DEV-LOOK-1214.md`,
> report-only, not a claim). Nothing here freezes until the owed list (section 10) is closed and a panel reviews it.
>
> - **Row:** PLAN-FINAL-2026-09-02.md "G11 / T142" (two copies, same text); tasks.md T142. The sizes 2,560 and 3e5,
>   the fitted exponent and the planted O(N^2) red were folded 2026-12-11 (reviewers C and D). Where this file and
>   the row differ, the row binds.
> - **Source:** owner, 2026-12-10, verbatim: "Add one cost row (gap 4)." Gap 4 is in
>   `evidence/engine-design-review-1210/engine-design-review-2026-12-10.md`.
> - **Instrument:** `src/snn_data_lake/instruments/g11_cost.py`. Reds: `tests/test_g11_cost.py`.

## 1. What this row is

An instrument, not a mechanism and not a width target (X1). It measures what one more unit, one more taught item
and one more answer cost, on the parts built since Phase 3: the reservoir, the reader, and the save and restore
step. **It decides nothing by itself. It never writes the live lake.**

## 2. What is measured

Every cost is measured at several constructed pool sizes and regressed on size. Time is wall-clock seconds, the
fastest of `--reps` runs. Memory is bytes, read by `tracemalloc` (which counts Python and numpy allocations).

| Part | Metric | Kind |
|---|---|---|
| reservoir | `reservoir.build_s`, `reservoir.bytes` | per added unit (time, retained memory) |
| reservoir | `reservoir.percept_s`, with `reservoir.active` beside it | per answer, the pool's own activity |
| reservoir | `reservoir.quiet_percept_s`, with `reservoir.quiet_active` = 0 | per answer at 0 active units |
| reader | `reader.bytes` | per added unit (the labels-by-lines weights) |
| reader | `reader.answer_s`, `reader.answer_peak_bytes` | per answer at ACTIVE = 64 active inputs |
| reader | `reader.teach_s`, `reader.teach_bytes_per_item` | per taught item at 64 to 71 active inputs |
| save | `save.reservoir_s`, `save.reservoir_bytes`, `save.reader_s`, `save.reader_bytes` | per added unit; bytes are the serialized JSON, the form the brain persists |
| restore | `restore.reservoir` (accepted or the refusal text), `restore.reservoir_s` | the brain's own `restore_reservoir` |
| restore | `restore.kernel_s` | the size-neutral part: the kernel carrier onto a same-size twin |
| restore | `restore.reader_s` | the reader's `load_state_dict` |

**How the parts are built, and why no `Brain`.** `make_reservoir` builds a 256-unit pool, always. A `Brain` cannot
hold a pool of another size without changing `brain.py`. So the instrument builds the parts directly:
`build_pool(n)` is `make_reservoir`'s body with `n` in place of 256 (same config, recording seed, draw order and
encoder law). A test pins that `build_pool(256)` has the same fingerprint as `make_reservoir(0)`. The reader is
`SpikingInteractionLearner(labels, n)`, the class the posed-problem reader uses. Save and restore call the brain's
own `reservoir_carrier` and `restore_reservoir`. Every run points `NORD_HOME` at a fresh temp dir and sets
`SNDL_LIVE_HOME_GUARD=1`.

## 3. Sizes, labels, activity

- **Sizes:** 2,560, 1e4, 1e5, 3e5 and 1e6 units, each constructed. A warm-up at the born size (256) runs first; it
  is not in the fit, and its restore is the control that today's restore accepts an unchanged pool.
- **Label count:** L = 4, held fixed at every size. S2's slope turned out to measure label cardinality
  (`s2-state-per-unit.md` 6.1). Here L is fixed, so the slope is per unit at L = 4. The reader's bytes are
  expected to scale with L times n; a second L is owed (section 10).
- **Active count:** fixed at 64 inputs for the reader, and 0 units for the quiet percept. The carried percept's
  activity is whatever the pool does (about 15 percent of units in the DEV look) and is stated beside its cost.
- **Seeds:** brain seed 0, a development seed. No seed is claimed.

## 4. Method: S2's slope, plus an exponent

This reuses S2's method (T065, `gates/perf_baseline._measure_state_per_unit`): hold everything but size fixed, and
regress cost on size. The **slope** is the cost per added unit. The **intercept** is the fixed overhead, which a
cost-over-size ratio would blame on the units. The largest residual is reported.

Beside it, a **log-log exponent** b is fitted over all sizes (cost ~ a * n^b), and the exponent between the two
largest sizes is reported next to it. How b is read:

- b near 1: linear in units.
- b above 1.5 (`EXPONENT_BAR`): flagged SUPERLINEAR. 1.5 is halfway between linear and quadratic.
- At small sizes a fixed overhead pulls b down. So a b below 1 is read as "overhead not yet amortized", not as
  "cheaper than linear". Nothing is extrapolated past the largest constructed size.

## 5. What counts as a finding

Each finding is a fact about today's path. None is a verdict.

- **SUPERLINEAR:** a metric whose fitted exponent is above 1.5.
- **DENSE:** a per-answer or per-item metric, measured at a fixed active count, whose exponent in n is above 0.5
  (`DENSE_BAR`). Its cost follows the units that exist, not the units that are active. 0 means it follows the
  active units only; 1 means it follows all units.
- **RESTORE_REFUSED:** a size whose saved reservoir today's `restore_reservoir` refuses. This is **reported, not
  worked around.** The instrument does not patch, bypass or wrap the restore.
- **UNCONSTRUCTED:** a size that could not be built (MemoryError or any other exception). It is a finding, not a
  crash, and the run goes on to the next size.

## 6. The paths named as unable to reach the owner's scale

The owner's scale is millions to billions of neurons. Three paths on today's path are named by the row, and each
has a metric that shows it:

1. **The reader is a dense labels-by-lines matrix.** One weight per label per unit, held as Python lists
   (`reader.bytes`, slope per unit at L = 4). Every answer and every taught item walks all n inputs
   (`reader.answer_s`, `reader.teach_s` flagged DENSE). The replay ring also stores each taught stimulus whole
   (`reader.teach_bytes_per_item`).
2. **The restore refuses any pool whose size changed.** `restore_reservoir` rebuilds a fresh 256-unit pool from the
   seed and refuses a record bound to other parameters. The saved record carries the pool's state but only a CRC of
   its weights, so a grown or resized pool cannot come back from its own record (RESTORE_REFUSED at every size but
   256).
3. **Cost per answer follows the units that exist, not the units that are active.** The reservoir's quiet percept
   (0 active units) and the reader's answer at 64 active inputs are both measured against n.

## 7. Keeping units on disk re-opens T068

A design that keeps most units on disk is paging. Paging was built and deleted on its cost null (S5 / T068:
26 times the resident tick, corrected, against a bound of 3; `s5-paging-null.md`). Any such design re-opens T068
and owes that row's bound: a paged tick within 3 times the resident tick, measured the same way. This row does not
build or measure one.

## 8. Reds and controls

Each red must fail on a planted defect. Each has a clean twin that must not be flagged. All six run as the
module's bare self-check (`run_selfchecks` CORE) and as tests in `tests/test_g11_cost.py`. They go through the
same timing (`scan`) and flagging (`findings`) code as the real parts.

| Red | Planted defect | Must be | Clean twin | Must be |
|---|---|---|---|---|
| (a) | an answer that sums all n units | DENSE | an answer that sums only the 64 active units | not flagged |
| (b) | a restore that refuses any size but 256 | RESTORE_REFUSED | a restore that accepts any size | not flagged |
| (c) | a cost of n^2 steps | SUPERLINEAR | a cost of n steps | not flagged |

Also tested: an unconstructed size is a finding; the fit recovers a known slope, intercept and exponent; with one
size there is no slope (never a ratio); today's real restore accepts 256 and refuses 2,560, and the instrument
reports that.

## 9. What this decides

Nothing by itself. It produces numbers and findings for a later row to read. It is independent of G9's order. It
never writes the live lake.

## 10. Owed before freeze

1. The 1e5 to 1e6 run on the owner's PC (command in section 11), and its platform recorded.
2. A second label count (for example L = 16), so the reader's slope is shown to scale with L.
3. More than one seed, if any number here is to be quoted as a claim rather than a DEV reading.
4. Whether the exponent bar (1.5) and the dense bar (0.5) are the right bars: a panel reads them before freeze.
5. Whether the reader's restore should be checked against a resized learner too. In a cloud probe,
   `load_state_dict` onto a learner of another width did not refuse; this row only reports it.

## 11. Commands

Self-check (planted reds and twins, under a second):

    python -m snn_data_lake.instruments.g11_cost

Cloud DEV look (about 2 minutes at these sizes):

    python -m snn_data_lake.instruments.g11_cost --sizes 2560,10000,100000,300000 --out dev.json

Owner's PC, all five sizes (MUJOCO_GL=disable; expect several minutes and a few GB at 1e6):

    python -m snn_data_lake.instruments.g11_cost --sizes 2560,10000,100000,300000,1000000 --reps 5 --out specs/022-unified-brain-arc/evidence/g11-cost/PC-RUN.json

## Sample size (P1)

- **One-shot:** this is a cost measurement of a deterministic build at fixed sizes, not a test of an effect between
  arms; there is nothing to add samples to, so looks, a spending function, futility and a cap do not apply.
- **Measured SD:** none is used. Each time is the minimum over `--reps` runs, and the spread is not an endpoint.
- **Effect:** none is claimed. The findings are threshold readings (section 5), not effects.
- **Target:** five constructed sizes, one seed, reps = 5. A claim would owe more seeds (section 10, item 3).
