# Grid in, grid out: the brain reads colour grids and answers with a grid -- DESIGN r0, 2026-12-15

Luan, 2026-12-15 21:22Z: "Make the brain read grids and produce a grid". Context: the ARC re-cut of the
engine test ladder (PR 106) needs the learning brain, not the symbolic `ArcExpert`, to take ARC-style
colour grids and emit a whole answer grid that `reasoning/arc_bench.py::score_task` can score.

Scope: the interface (perception tier + many-valued grid answer) and its reds. NOT in scope: making the
brain good at ARC, growth for grid problems, lake persistence of grid readers (owed, section 7), any plan
row or POLICIES change, any frozen pre-registration.

## 1. What exists and is reused (P2)

| Need | Existing piece reused | Where |
|---|---|---|
| A percept into the one reservoir | the reservoir's 64-wide encoder, `percept(x)` returning phi (mean unit activity over T_in) | `engine/brain.py::make_reservoir`, `reservoir/recurrent_pool.py::_Pool.percept` |
| A frozen map from a raw frame to 64 | `EncoderInput.projection` (the input-map class's second schema, record + sha + one restore) | `sensorimotor/eprop_shd.py:434` |
| A learning rule for readout neurons | `OnlineReadout` (`kind="delta"`, the brain's surviving readout rule; ridge/sign deleted by P2) | `readout/online_readout.py:70` |
| Grid text form | `ArcExpert._grid` ('rows split by `|`, digits 0-9') | `reasoning/reasoning_cortex.py:304` |
| Scoring | `arc_bench.score_task(solver, task, attempts=2)` and its solver signature | `reasoning/arc_bench.py:66` |

Not reusable, by measurement or by contract: the posed readers refuse any label set but the 9 intents
(`posed_problem.py:326-330`), so the 10-colour reader is its own class; the CI-IN brain-level input map
slot (`Brain._input_map`) holds the audio map for a CI-IN brain, so the grid map is applied by the grid
path itself, not by swapping the slot (section 3).

## 2. Reading a grid: one percept per cell, a lossless neighbourhood code

A grid is a list of rows of ints 0-9, rectangular, 1..30 by 1..30 (anything else REFUSED by name).
The brain reads it as a raster sweep, one percept per cell (r, c), row-major.

The frame for a cell is a one-hot over 5 places x 11 symbols = 55 lines: the cell itself and its 4
neighbours (up, down, left, right), each one of colours 0-9 or "outside the grid" (symbol 10).
The grid input map is `EncoderInput.projection(P, mean=0, sd=1, c=1)` with P the 64 x 55 selection
matrix (row i = unit vector i for i < 55; rows 55-63 zero), so u = clip(max(P x, 0), 0, 1) is the frame
on the reservoir's first 55 input lines. Its record is the existing `ci_in.projection.v1` schema.

Why this code and not a random 99 -> 64 projection of the full 3x3 neighbourhood (measured, cloud,
seed 0, 1500 random cells, 1000 fit / 500 test, ridge decode of the centre colour):

| Frame | decode from u | decode from reservoir phi |
|---|---|---|
| random Gaussian 99 -> 64 projection, ReLU | 0.856 | 0.466 |
| distinct lines per colour (population code) | 1.000 | 1.000 |

A mixed projection loses the cell's colour; distinct lines lose nothing, through the reservoir too.
The 3x3 neighbourhood does not fit 64 distinct lines (99); the 4-neighbourhood does (55). Diagonals are
not seen directly; the carried reservoir state holds the sweep's history.

Carriers: the reservoir's carriers are reset at the start of each grid sweep (a new image), so a grid's
read does not depend on which grid came before, and the same grid read twice gives the same states
(determinism red R5). Within a sweep the state is carried (form "carried", as built).

## 3. Answering with a grid: a 10-colour reader on the reservoir

`GridReader`: ten readout neurons (one per colour) over the reservoir's phi (256 wide, or the pool's
current n after joins), weights `beta` (n x 10) learned by `OnlineReadout.learn` (the delta rule, its own
normalised step mu / (|s|^2 + 1), no new constant). One reader per task.

- Teach (demos): for each demo pair (in, out) with out the same shape as in, sweep `in`; at cell (r, c)
  the reader learns (phi, out[r][c]). Repeated in demo order until the reader reproduces every demo
  output exactly or `max_passes` is reached (default 40, a disclosed constant: P1 case (c)-like budget
  owed to the P4d running-baseline budget, section 7).
- Answer (test input, learning off): sweep the test input; at each cell take argmax and the softmax
  confidence. Attempt 1 = the argmax grid. Attempt 2 (fixed rule, the brain's own readout, never a
  baseline) = attempt 1 with its single least-confident cell set to that cell's second-ranked colour; a confidence
  tie goes to the first such cell in row-major order (pinned with the ladder, PR 106 section 9).
- Output shape v1: (a) every demo output has its input's shape -> answer shape = test input shape, cell
  (r, c) read at input cell (r, c); (b) otherwise REFUSED with "shape not supported" (the task is
  answered with no grid and scored as a fail by the caller). Size change (ladder A5, 10x10) is owed:
  it needs an output sweep over cells that do not exist in the input; section 7.

Brain entry point: `Brain.answer_grid_task(demos, test_inputs, *, arm="reservoir", max_passes=40)`
returns, per test input, `{"attempts": [grid1, grid2], "confidence": [[...]], "shape": "same"}` or a
`{"refused": reason}`. It drives `self.reservoir` (the brain's one reservoir, P4) through the grid map,
counts each percept in the same counters `_drive_reservoir` keeps, and refuses on a brain whose reservoir
encoder is not 64 wide. A module-level `solver(brain)` adapter gives `arc_bench`'s
`solver(train, test_input, attempts)` signature so `tools/arc_score.py` can score the engine
(`--engine`, report only).

## 4. Arms

- `reservoir` (default, the engine claim, P4d "readout neurons driven by the reservoir").
- `percept` (control): the same reader on u (64 wide), skipping the reservoir. Not an answer path; a
  registered control like feed_readout's `direct` arm. Exists so the reservoir's cost or gain is read.

Measured today (cloud, seed 0, 3x3 grids, 5 demos, 20 held-out test grids, delta reader, 40 passes;
a prototype, not a pre-registered run):

| Toy rule | percept: cells / exact | reservoir carried: cells / exact | reservoir reset per cell: cells |
|---|---|---|---|
| recolour (v+3 mod 10) | 0.983 / 17 of 20 | 0.494 / 0 | 0.672 |
| identity | 0.928 / 10 of 20 | 0.561 / 0 | 0.633 |
| copy left neighbour | 0.544 / 0 | 0.389 / 0 | 0.444 |

So the reservoir keeps the information (1.000 decode with 1000 samples) but a few-shot reader on it
generalises far worse than on the percept. This is the finding the ladder needs: the engine arm is
expected to fail A0/A1 today. It is a capability gap for growth / readout work, not an interface bug,
and this design does not hide it by making `percept` the answer path. The choice of which arm is "the
brain's answer" is a claim question; r0 recommends `reservoir` (P4d) and asks the lenses.

## 5. Reds (each reachable, each a test)

- R1 malformed grid (ragged, empty, > 30, colour outside 0-9, bool, float) -> REFUSED by name.
- R2 frame is exactly one-hot per place: sum 5, each place one of 11; "outside" exactly at borders.
- R3 the grid map record round-trips through `EncoderInput.from_record` and its sha refuses a tamper.
- R4 planted reader: a reader whose beta is set to read the identity on the `percept` arm answers
  every grid exactly (the ladder's planted control; proves decode/assembly, not learning).
- R5 determinism: same brain seed, same task -> same attempts, bit for bit; carriers reset per grid.
- R6 learning off on tests: answering does not change beta (sha before = after).
- R7 shape: a demo whose output shape differs from its input -> "shape not supported"; never a guess.
- R8 attempt 2 differs from attempt 1 in exactly one cell, the least-confident one.
- R9 the reservoir arm is not the percept arm: on the same task the two arms' readers read different
  inputs (phi width = pool n, u width 64) -- a wiring red against silently falling back to the percept.
- R10 scratch home only: the test brain is built with persist=False under a scratch NORD_HOME and
  SNDL_LIVE_HOME_GUARD=1.

## 6. What this changes and does not

Adds one module (`readout/grid_answer.py`), one Brain method, one solver option on `tools/arc_score.py`,
tests; the module is registered in `REGIONS`, `run_selfchecks.py` and the dormancy gate as the
repo requires (AGENTS.md "Adding a module"). Touches no brainstem file, no posed reader (source-receipt hashed), no frozen prereg, no plan row,
no POLICIES text. The wake tick is unchanged (grid reading is called, not ticked): P3 disposition is
"wired, charge owed" until the ladder's A0/A1 consumes it (the ladder is its consumer).

## 7. Owed, not built here

1. Size change (ladder A5): an output sweep for output cells with no input cell.
2. P4b: the grid readers are per task and in memory; writing them to the lake (never-forget) needs its
   own design (what a solved grid task leaves in the lake).
3. P4d budget: `max_passes` replaced by the per-problem running-baseline budget.
4. Few-shot reading of the reservoir (section 4's gap): a growth or readout question for G3/G5.

## 8. Open questions for the lenses

Q1 Is the 4-neighbourhood one-hot (55 of 64 lines) the right frame, or should the 9 spare lines carry
something (e.g. diagonals as "same colour as centre" bits)? r0: leave them zero (no unasked features).
Q2 Carrier reset per grid sweep: right, or should a task's demos and tests share one carried stream?
Q3 Default arm `reservoir` with `percept` as control, given section 4's numbers?
Q4 Should the grid path go through `Brain._drive_reservoir` (sharing its refusal counters) rather than
calling `reservoir.percept` directly? `_drive_reservoir` discards phi and applies the CI-IN map.
