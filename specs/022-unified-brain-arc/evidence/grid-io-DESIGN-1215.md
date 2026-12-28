# Grid in, grid out: the brain reads colour grids and answers with a grid -- DESIGN r2, 2026-12-15

Luan, 2026-12-15 21:22Z: "Make the brain read grids and produce a grid". Consumer: the ARC re-cut of the
engine test ladder (PR 106), plan rows GA / T143 (grid in) and GB / T144 (grid out), dated block after G11
in PLAN-FINAL on branch `claude/project-thread-mvbyuh` (194df41e2). Scoring: `reasoning/arc_bench.py::score_task`.

Scope: the interface and its reds. NOT in scope: making the brain good at ARC, growth for grid problems,
lake persistence of grid readers, GC (the sealed scorer change, ladder thread), any POLICIES change, any
frozen pre-registration. r0 -> r1: lenses A (design) and B (code as built) both CONFIRM WITH CHANGES;
every change folded (section 9).

Not a pre-registration: this file is a design; it registers no run, seed or counted read. The A-level reads are
pre-registered by the exam thread's prereg on PR 106. (Added 2026-12-21, reviewer D on 3be1d7fc.)

## 1. What exists and is reused (P2)

| Need | Reused | Where |
|---|---|---|
| The one reservoir and its percept | `make_reservoir`, `percept(x)` -> phi (n,), `reset_carriers()` | `engine/brain.py:129`, `reservoir/recurrent_pool.py:565, 819` |
| The input-map hook shape | `apply()` / `reset()` / `record()` (as `Brain._input_map` uses it) | `engine/brain.py:480`, `sensorimotor/eprop_shd.py:486-540` |
| Readout learning rule | `OnlineReadout(kind="delta").learn(model, s, cat)` on a holder with float32 `beta`, `m` | `readout/online_readout.py:70-115` |
| Scoring and solver signature | `score_task(solver, task, attempts=2)`; solver(train, test_input, attempts) -> list of grids; [] or raise = fail | `reasoning/arc_bench.py:66` |

Not reused, with reason: posed readers refuse any label set but the 9 intents (`posed_problem.py:326-330`);
`Brain._drive_reservoir` applies a CI-IN brain's audio map, discards phi and counts wake ticks
(`brain.py:2904-2927`); `ArcExpert._grid` parses text lossily and the interface takes int lists;
`arc_solver._ok` int-casts, so bool/float would pass (the new check names it `distinct-from`).

## 2. GA: reading a grid

Grid = list of rows of ints 0-9 (not bool), rectangular, 1..30 x 1..30; anything else REFUSED by name.

One percept per cell, row-major. Frame for cell (r, c): one-hot over 5 places (cell, up, down, left,
right) x 11 symbols (colours 0-9, 10 = outside the grid) = 55 lines, then lines 55-63 zero, so the frame
is the reservoir's 64-wide input exactly. `GridInputMap` is a new input-map schema `grid.cell5.v1` with
the hook's shape: `apply(grid, r, c)` -> 64 floats, `reset()` (no state), `record()` -> `{"schema"}` only
(it holds no learned content; a fixed code, not a projection). `decode_frame(u)` inverts it (lossless red).

Why one-hot lines and not a mixed projection (pilot, cloud, seed 0, 1500 random cells, ridge decode of
the centre colour, 1000 fit / 500 test): random Gaussian 99 -> 64 projection: 0.856 from u, 0.466 from
phi; distinct lines: 1.000 from u, 1.000 from phi. The 3x3 neighbourhood (99 lines) does not fit 64; the
4-neighbourhood (55) does. The limit is named: diagonals, a wider neighbourhood and absolute position are
not in the frame (bottleneck red R3).

## 3. GB: answering with a grid

`GridReader`: ten readout neurons over a feature vector s, weights `beta` (width x 10, float32) learned by
`OnlineReadout.learn` (normalised delta step, no new constant). One reader per task.

Arms: `reservoir` (default, the engine claim: s = phi of the reservoir for that cell's frame) and
`percept` (control: s = the 64-wide frame). Both are reported by the ladder; the arc_bench adapter and
`tools/arc_score.py --engine` reach `reservoir` only.

Reservoir form: carriers reset before EVERY cell. Ground (r2, an engine property, not the pilot): a cell's
answer must not depend on the order cells are scanned or on the grid read before (scan-order invariance,
red R11). So phi depends only on the frame; it is computed once per distinct frame and cached, and teaching
passes rerun only the reader. (r1 cited the recolour pilot for this; that rule is ladder level A1's family,
so under Luan's 2026-12-15 direction it may not choose an interface value: section 10.)

Live brain untouched: the sweep runs on `copy.deepcopy(brain.reservoir)` (KernelLsmPool defines
`__deepcopy__`), the same parameters, joins and encoder, so the live reservoir's carriers, count,
`_reservoir_ticks` and `_reservoir_fp` are bit-for-bit unchanged (red R7). Grid percepts are counted in
their own `brain._grid_percepts`. P4b position: answering a grid task is test-time scratch that leaves no
trace in the brain; keeping solved grid readers in the lake is owed (section 8).

Teach: demo (in, out) pairs; cell (r, c) of `out` is learned from the frame of `in` at (r, c) (outside
symbols where `in` has no such cell). A pass is one sweep over all demo cells in demo order. Stop at the
first pass after which the reader reproduces every demo output exactly (the solved predicate), else at
`MAX_PASSES = 40`: a named P1 debt (to become P4d's running-baseline budget), not an exception claim.

Shape v1 (as GB's row): every demo output has its input's shape -> test input's shape; else every demo
output has one shared shape -> that shape; else REFUSED "shape not supported" (adapter returns []; the
ladder records "shape refused").

Answer (learning off, beta sha unchanged): argmax per cell and softmax confidence. Attempt 1 = argmax grid.
Attempt 2 = attempt 1 with the least-confident cell set to its second-ranked colour; ties go to the first
such cell in row-major order, and a colour tie inside a cell goes to the lower colour (build fold: torch's
topk did not order ties). A grid may be given as lists or tuples of rows.

Entry points: `grid_answer.answer_grid_task(pool, demos, tests, arm)` (the work, on a pool copy) and the
thin `Brain.answer_grid_task(demos, tests, arm="reservoir")` (copies the brain's reservoir, counts grid
percepts). The adapter `engine_solver(brain)` lives in `tools/arc_score.py` (readout/ may not import
reasoning/).

## 4. Pilot numbers (one seed, 20 test grids, 3x3, 5 demos: an underpowered pilot, not a finding)

| Toy rule | percept cells / exact | reservoir carried cells / exact | reservoir reset-per-cell cells |
|---|---|---|---|
| recolour (v+3 mod 10) | 0.983 / 17 of 20 | 0.494 / 0 | 0.672 |
| identity | 0.928 / 10 of 20 | 0.561 / 0 | 0.633 |
| copy left neighbour | 0.544 / 0 | 0.389 / 0 | 0.444 |

On this task P4d's engine red ("with its reservoir removed ... must lose") is currently REVERSED: removing
the reservoir wins. The reservoir keeps the information (1.000 decode with 1000 samples); a few-shot reader
on it generalises worse. The design does not hide this by making `percept` the answer path.

## 5. Reds (each a test that can fail)

- R1 malformed grid (ragged, empty, 31 wide, colour 10 or -1, bool, float, non-list) -> REFUSED by name.
- R2 lossless encode: `decode_frame(apply(g, r, c))` recovers the cell and its 4 neighbours for every cell.
- R3 bottleneck: a planted rule needing information outside the cell and its 4 neighbours (out[r][c] =
  in[r][c-2]) has two cells with identical frames and different answers, so no reader on the percept arm
  can answer both; the test finds such a pair and shows the trained reader misses one.
- R4 planted reader on the `reservoir` arm: beta fitted (the same delta rule, many cells) to read the
  identity answers a held-out grid exactly; same on the `percept` arm.
- R5 determinism: same seed and task -> same attempts and confidences, bit for bit.
- R6 learning off on tests: beta sha before answering = after.
- R7 live reservoir untouched: carriers, count, fingerprint, `_reservoir_ticks` equal before and after.
- R8 neuter: a reservoir whose phi is replaced by zeros changes the `reservoir` arm's answers.
- R9 shape: mixed demo shapes -> "shape not supported"; shared output shape -> that shape.
- R10 attempt 2 differs from attempt 1 in exactly one cell, the least-confident (row-major on ties).
- R11 scan-order invariance: phi per frame is identical read row-major or reversed; the carried form fails it.
- Tests build brains only with persist=False under a scratch NORD_HOME and SNDL_LIVE_HOME_GUARD=1.

## 6. Registration and gates

Module `readout/grid_answer.py` imports torch (the reader holds a torch beta for `OnlineReadout`), so it is
registered in `TORCH_TIER["readout"]` and `run_selfchecks.TORCH_GATED`, with a `main()` self-check whose
verdicts are computed. `GRADIENT_CLAIM` declares `GridReader.learn` LOCAL (delegates to
`OnlineReadout.learn`). `Brain.answer_grid_task` calls the reader's learn from brain.py; an `EXEMPT_METHOD`
"wire" row only if the method gate asks for one (its consumer is the ladder). `# distinct-from:` lines on
the validator and the frame.

## 7. What this changes and does not

Adds one module, one Brain method plus a counter, one solver option on `tools/arc_score.py`, tests. No
brainstem file, no posed reader, no frozen prereg, no POLICIES text. The wake tick is unchanged.

## 8. Owed

1. Size change by rule (ladder A5). 2. P4b: solved grid readers in the lake. 3. P4d budget replaces
`MAX_PASSES`. 4. Few-shot reading of the reservoir (section 4's gap), for G3/G5.

## 9. Lens folds (r0 -> r1)

A1/B2/B3 live reservoir untouched + own counter (deepcopy, R7). A2/B6 the grid path does not go through
`_drive_reservoir` (it would apply the CI-IN map). A3 `max_passes` named a P1 debt, solved-predicate stop.
A4 P4b and P3 positions stated. A5 planted red on the reservoir arm, neuter red, round-trip red dropped.
A6 phi cached. A7 reset-per-cell per the pilot, pilot labelled, reversed P4d red stated. A8/B4 `_grid`
row dropped; one work function + thin Brain method; percept unreachable from the adapter. B1 float32 beta
(mean/sd moot: GA's row asks for a new schema, so `EncoderInput.projection` is not used). B5 torch tier.
B7 adapter in tools. Plan row GA's bottleneck and lossless reds adopted (R2, R3); GB's shared-shape rule
adopted. One deviation from GA's row text: grid percepts do not enter through `percept_source` (the wake
tick), because a wake tick discards phi and would count grid cells as wake percepts; GA's hook SHAPE
(apply/reset/record, new schema, 64 wide) is kept.

## 10. r2: Luan's direction of 2026-12-15 (no training for the benchmark; a step towards AGI and RSI)

Luan, 21:58Z: "Do not train the brain for the benchmark but rather refine a solution using the engine to help it
solve problems dynamically"; 22:00Z: "The goal is for the brain to be a step towards true AGI and Recursive Self
Improvement using the SNDL Engine".

Complies today: nothing is fitted to ARC ahead of time. The frame is a fixed code (no weights); the reader starts
at zero for every task and learns only from that task's own demos at test time, by the brain's existing delta
rule; test inputs are read with learning off; the percept arm is a control the scorer cannot reach; the engine
scorer refuses the evaluation split without an existing pre-registration (`tools/arc_score.py --prereg`), and
the symbolic solver is imported only on the non-engine path. The grid path never reaches the chat route that
sends "arc:" lines to the symbolic ArcExpert: `Brain.answer_grid_task` calls only `readout/grid_answer.py` on a
reservoir copy, and no lazy import from `readout/` into `reasoning/` is listed in `gates/import_manifest.py` (a
convention the manifest records, not a block). An engine score line names its pre-registration's path and sha256.

Would count as training for the benchmark, and is removed or barred: (1) r1 chose the per-cell carrier reset from
a recolour pilot (A1's family): re-grounded on scan-order invariance with red R11; (2) any value tuned on ladder
or ARC tasks: none is (table below); (3) reading held-out ARC tasks before a reading is fixed: refused.

Source of every interface value:

| Value | Source |
|---|---|
| 1..30 sides, colours 0-9 | the ARC task format |
| WIDTH 64 | `reservoir/recurrent_pool.py` N_IN |
| 5 places (cell + 4 neighbours) x 11 symbols | the largest neighbourhood whose one-hot fits 64 distinct lines (55); distinct lines because a mixed projection loses the cell (decode pilot on uniform random cells, not ARC tasks) |
| delta rule and its step | `OnlineReadout` as built (MU 1.0, its own P1 record) |
| MAX_PASSES 40 | none: a named P1 debt, to become P4d's running-baseline budget |
| attempt-2 rule, tie rules | fixed with the ladder before any data |
| shape rule | plan row GB |
| per-cell carrier reset | scan-order invariance (R11) |

The gap against the direction, stated plainly: a fresh scratch reader per task is NOT yet the engine. It selects no
existing units, grows none, composes nothing from earlier solved tasks and keeps nothing (P4b), so it cannot get
better from one grid task to the next. And with the carriers reset on every cell, the reservoir arm uses none of
the reservoir's memory: it is a fixed nonlinear expansion of the frame. That is the part that would make this a step towards AGI and RSI. The
owed row (proposed, not built here; it touches G3 growth, G10 rung C selection and P4b, so it is a plan
question): a grid task is posed as an engine problem; the brain first tries the readers it already holds for
earlier grid problems (select first), grows a new reader or units only when none reproduces the demos (grow
only if needed), and keeps every solved grid reader in the lake (never forget), with the ladder reading whether
task N+1 is solved with fewer demos or passes than a fresh brain (the measure of self-improvement).
