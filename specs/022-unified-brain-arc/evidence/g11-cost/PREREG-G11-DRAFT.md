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
| reservoir | `reservoir.join_s` (or `reservoir.join`, the refusal text) | per added unit: one join by growth's own path |
| reader | `reader.bytes` | per added unit (the labels-by-lines weights) |
| reader | `reader.answer_s`, `reader.answer_peak_bytes` | per answer at ACTIVE = 64 active inputs |
| reader | `reader.teach_s`, `reader.teach_bytes_per_item` | per taught item at 64 to 71 active inputs |
| save | `save.reservoir_s`, `save.reservoir_bytes`, `save.reader_s`, `save.reader_bytes` | per added unit; bytes are the serialized JSON, the form the brain persists |
| restore | `restore.reservoir` (accepted or the refusal text), `restore.reservoir_s` (accepted sizes only) | the brain's own `restore_reservoir`, through `restore_outcomes` |
| restore | `restore.kernel_s` | the size-neutral part: the kernel carrier onto a same-size twin |
| restore | `restore.reader_s` | the reader's `load_state_dict` |

**How the parts are built, and why no `Brain`.** `make_reservoir` builds a 256-unit pool, always. A `Brain` cannot
hold a pool of another size without changing `brain.py`. So the instrument builds the parts directly:
`build_pool(n)` is `make_reservoir`'s body with `n` in place of 256 (same config, recording seed, draw order and
encoder law). A test pins that `build_pool(256)` has the same fingerprint as `make_reservoir(0)`. The reader is
`SpikingInteractionLearner(labels, n)`, the class the posed-problem reader uses. Save and restore call the brain's
own `reservoir_carrier` and `restore_reservoir`. Every run points `NORD_HOME` at a fresh temp dir and sets
`SNDL_LIVE_HOME_GUARD=1`; both are restored, and the temp dir removed, when the run ends.

**The join (folded 2026-12-14, reviewer A1).** The join path the grower is meant to use is `KernelLsmPool.join` through `growth/feed_readout.
join_fed_unit`. Today `growth/growth_loop.py` does not call it: the seam is a dormant EXEMPT row (`gates/dormancy_gate.py`) that T117a binds (folded 2026-12-14, reviewer A re-check). `join_fed_unit` draws a join row, dry-applies it for its params, and applies
it. `draw_join` walks every one of the n * k weights (`np.nonzero` over the sign-matched mask, then one coin per
match) and `apply_join` copies and recompiles the n * k table, so one join costs about n. The instrument times
that same sequence (`draw_join`, `apply_join(dry=True)`, `apply_join`) on the constructed pool at each size, one
added unit per rep, sign +1, a zero encoder row. It leaves out the ledger row and the feed-column retirement, which
need a live ledger and feed; they are owed (section 10). A join is measured at a fixed count (one added unit), so
`reservoir.join_s` is in the DENSE set; it is also read against the SUPERLINEAR bar like every metric. A per-join
exponent b means growing to N by joins costs about N^(1+b) in all, so DENSE on `reservoir.join_s` (b above 0.5)
is the same fact as a superlinear total growth cost (above 1.5). A refused join is reported as `reservoir.join`
with its text, not worked around.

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
largest sizes is reported next to it. **Both bars read the larger of the two** (`worst_exponent`, folded
2026-12-14, reviewer A3), so a cost that turns upward only at the largest sizes is not averaged away. How b is read:

- b near 1: linear in units.
- b above 1.5 (`EXPONENT_BAR`): flagged SUPERLINEAR. 1.5 is halfway between linear and quadratic.
- At small sizes a fixed overhead pulls b down. So a b below 1 is read as "overhead not yet amortized", not as
  "cheaper than linear". Nothing is extrapolated past the largest constructed size.

## 5. What counts as a finding

Each finding is a fact about today's path. None is a verdict.

- **SUPERLINEAR:** a metric whose exponent (the larger of whole-span and top-pair) is above 1.5.
- **DENSE:** a per-answer, per-item or per-join metric, measured at a fixed count, whose exponent (the same larger
  of the two) in n is above 0.5
  (`DENSE_BAR`). Its cost follows the units that exist, not the units that are active. 0 means it follows the
  active units only; 1 means it follows all units. The DENSE set: `reservoir.quiet_percept_s`, `reservoir.join_s`,
  `reader.answer_s`, `reader.answer_peak_bytes`, `reader.teach_s`, `reader.teach_bytes_per_item`.
- **When the bars were set.** 1.5 and 0.5 were written into the instrument and this draft before the DEV look
  ran, and were not moved after it. In the DEV look no DENSE-set metric fell near 0.5: every one read 0.78 or
  above at either exponent (`DEV-LOOK-1214.md`). The panel still reads the bars (section 10, item 4).
- **RESTORE_REFUSED:** a size whose saved reservoir today's `restore_reservoir` refuses: any exception it raises,
  reported with its text. The real restore goes through the same `restore_outcomes` as red (b). This is
  **reported, not worked around.** The instrument does not patch, bypass or wrap the restore, and a refused
  restore's time-to-raise is left out of the fits.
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
   (0 active units) and the reader's answer at 64 active inputs are both measured against n. Part of the reader's
   DENSE reading is its input format: `respond` and `interact` take a dense list of n values, and `interact`
   keeps a copy through `_remember`, so even a sparse reader core would pay n per call at this interface.

Not named by the row, added on review (A1): **each join costs about n**, so growth by joins would cost about N^2 in
all once T117a wires the join into the grower (`reservoir.join_s`, section 2).

Not named by the row, added 2026-12-21 (reviewer D's read of PR 102, G3, relayed by the coordinator): **the F5
feed law re-derives every entry one at a time.** `join_law_ordinal.v1` (`growth/feed_law.py`, PR 102 at
38e69a84f) walks every sign-matched entry in a Python loop, and each entry builds its own
`np.random.default_rng([seed, unit_id, i, j])`. `check_feed_law` recomputes every ordinal on each `bind_engine`, so
one bind costs O(units x N x k). That is fine at 256, but not at the owner's scale. No metric measures it yet, because
the path is not on main.

## 7. Keeping units on disk re-opens T068

A design that keeps most units on disk is paging. Paging was built and deleted on its cost null (S5 / T068:
26 times the resident tick, corrected, against a bound of 3; `s5-paging-null.md`). Any such design re-opens T068
and owes that row's bound: a paged tick within 3 times the resident tick, measured the same way. This row does not
build or measure one.

## 8. Reds and controls

Each red must fail on a planted defect. Each has a clean twin that must not be flagged. All eight run as the
module's bare self-check (`run_selfchecks` CORE) and as tests in `tests/test_g11_cost.py`. They go through the
same flagging (`findings`) code as the real parts, and the same restore path (`restore_outcomes`). Red (d) goes
through the real `measure_size` itself, with `build_reader` replaced by a stub and `build_pool` held at 256 units
(the pool is not under test there). Reds (a), (c) and their twins use `scan`. The planted sizes are a decade apart
(1e4, 1e5, 1e6, 15 reps; folded on review A4, where the twin's exponent had ranged -0.07 to 0.29 at 2e4..1.6e5),
and the twins read about 0.0 to 0.13 against the 0.5 bar.

| Red | Planted defect | Must be | Clean twin | Must be |
|---|---|---|---|---|
| (a) | an answer that sums all n units | DENSE | an answer that sums only the 64 active units | not flagged |
| (b) | a restore that refuses any size but 256 | RESTORE_REFUSED | a restore that accepts any size | not flagged |
| (c) | a cost of n^2 steps | SUPERLINEAR | a cost of n steps | not flagged |
| (d) | a reader inside `measure_size` whose answer and teach sum all n inputs | DENSE | one that touches only the 64 active inputs | not flagged |

Also tested: an unconstructed size is a finding; the fit recovers a known slope, intercept and exponent; with one
size there is no slope (never a ratio); a late upturn is flagged through the top-pair exponent; `build_pool(256)`
has the brain's fingerprint and binding; today's real restore accepts 256 and refuses 2,560, and the instrument
reports that; a run restores the environment and removes its scratch home.

Tests and the DEV look ran on CPython 3.15.3 free-threaded (3.15.3t) with `_native` built locally (maturin).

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
6. The join's ledger row and feed-column retirement (`join_fed_unit`'s other steps), which need a live ledger and
   feed and are not timed here.

## 11. Commands

Self-check (planted reds and twins, about 5 seconds):

    python -m snn_data_lake.instruments.g11_cost

Cloud DEV look (re-run after the review folds at reps = 3; see `DEV-LOOK-1214.md` for its wall time):

    python -m snn_data_lake.instruments.g11_cost --sizes 2560,10000,100000,300000 --reps 3 --out dev.json

Owner's PC, all five sizes (MUJOCO_GL=disable; expect several minutes and a few GB at 1e6):

    python -m snn_data_lake.instruments.g11_cost --sizes 2560,10000,100000,300000,1000000 --reps 5 --out specs/022-unified-brain-arc/evidence/g11-cost/PC-RUN.json

## Sample size (P1)

- **One-shot:** this is a cost measurement of a deterministic build at fixed sizes, not a test of an effect between
  arms; there is nothing to add samples to, so looks, a spending function, futility and a cap do not apply.
- **Measured SD:** none is used. Each time is the minimum over `--reps` runs, and the spread is not an endpoint.
- **Effect:** none is claimed. The findings are threshold readings (section 5), not effects.
- **Target:** five constructed sizes, one seed, reps = 5. A claim would owe more seeds (section 10, item 3).
