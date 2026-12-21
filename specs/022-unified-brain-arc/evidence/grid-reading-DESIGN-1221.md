# Grid reading: the reservoir arm reads [1; frame; centred phi], and teaching stops on a plateau -- DESIGN r0, 2026-12-21

Owner, 2026-12-21 06:19Z: "Full build of the code and all versions + suggestions based on /webgrab research"; standing
(2026-12-15): "Do not train the brain for the benchmark but rather refine a solution using the engine to help it solve
problems dynamically". Builds the two owed items of grid-io-DESIGN-1215.md section 8 that are the reader's own: item 4
(few-shot reading of the reservoir) and item 3 (P4d's budget replaces `MAX_PASSES`). Research:
`/mnt/project-files/grid-io/research-owed-1221.md` Q1 and Q3. Scope: `readout/grid_answer.py` reading and teaching, and
the binding a held reader is checked against. Not touched: HeldSet record keys, the Brain's lake hooks, `answer_shape`,
the percept arm, the frame code. (Scope corrected by the lens folds, Dec 21, lens B L7: the folds add the frame arm
and the conflict stop in `grid_answer.py`, rewrite the `Brain.answer_grid_task` docstring in `brain.py` (no code) and
add the feature schema to `tools/arc_score.py --engine`'s score line; section "Lens folds (Dec 21)".)

Not a pre-registration: this file is a design; it registers no run, seed or counted read. The A-level reads are
pre-registered by the exam thread's prereg on PR 106. (Added 2026-12-21, reviewer D on 3be1d7fc.)

## 1. The gap, and what the engine says about it

Measured (grid-io section 4, toy, one pool seed, 40 fixed passes): a delta-rule reader on the reservoir's phi
reproduces 0.672 of test cells on 3x3 recolour where the same rule on the raw frame reproduces 0.983; ridge with 1000
samples decodes the centre colour from phi exactly. So phi holds the information and a few-shot delta reader cannot
get it out (research Q1: conditioning, not capacity). The pilot's frame+phi concatenation (no bias line) read 0.733.

Engine properties, measured on the pool (`make_reservoir(0)`, 2000 uniformly random frames, 11 symbols x 5 places; a
property of the reservoir, not a task score; `grid-reading-1221/phi_stats.py.txt`, `feat_stats.py.txt`):

| property | value |
|---|---|
| phi is a {0,1} spike vector; active units per frame | 46.8 +- 6.0 of 256 (fraction 0.183); unit rates 0.18 +- 0.09, none silent or saturated |
| overlap phi . phi' of two frames sharing no place / self | 8.6 / 46.8: every delta step on one cell moves every other cell's scores by ~18% of the step through phi alone |
| overlap per shared place | +4.3 per place (8.6, 12.4, 17.0, 22.0, 29.0 at 0-4 shared), SD 2.9-4.7 around it |
| second moment of [1; u; phi]: top / second eigenvalue | 11.9 (phi's common level); 3.4 after subtracting each frame's own mean(phi) |
| share of the input energy, raw [1; u; phi], n = 256 / 512 | frame 0.095 / 0.050, phi 0.886 / 0.940, bias 0.019 / 0.010 |

Two readings follow. (a) phi is all-positive with a large common level: LeCun et al. 1998 section 4.3 (normalising the
inputs: shift each input so its average is near zero; with all-positive inputs every update of a unit's weights has the
same sign); Lukoševičius 2012 section 4.8 (the convergence of LMS "is unfortunately severely impaired" by a large
eigenvalue spread of XX^T). (b) In a raw concatenation the frame's voice is an accident of the
pool's size: OnlineReadout normalises each step by the whole input's energy, so each source takes a share of every
correction equal to its share of the energy, and phi's energy grows with n. P4d's reservoir grows (joins; Luan
2026-12-10: past 256), so a raw concatenation would read grids differently, frame drowned, as the brain grows.

## 2. The reading (item 1)

Arms (`ARMS = ("reservoir", "percept", "phi")`; `"frame"` added by lens fold H1, Dec 21):
- `reservoir` (the engine claim): s = [1; u / |u|; c / |c|], c = phi - mean(phi), width 1 + 64 + n. The echo-state
  readout input [1; u(n); x(n)] (Jaeger 2001, GMD Report 148; Lukoševičius 2012 eq. 4, the research's Q1 top pick),
  with two changes, each grounded above and neither fitted: (i) x is centred by the frame's own population mean
  (reading (a); an ESN's x is a tanh state, centred on zero by its odd nonlinearity, ours is a {0,1} spike vector);
  (ii) each source is scaled to unit norm (reading (b)): bias, frame and reservoir each take one third of every
  correction at any n and any firing fraction. Lukoševičius 2012 (sections 3.2.5 and 3.3.1-3.3.2) splits the scaling
  of the reservoir's input weights by source (the bias column, and input channels "of different nature") and picks
  each scale by the trained readout's training or validation error; picking the readout's source scales that way
  here would be the fit N-2 forbids, so they are fixed at the one ratio that needs no number. |u| = sqrt(5) for
  every frame; a silent c stays zero.
- `percept` (control, unchanged): s = u, the frame.
- `phi` (control, NEW name for the incumbent): s = phi exactly as the reservoir arm read it until today, byte for byte.
  It is the neuter of the frame and bias lines. Reservoir vs phi is the frame's share (what the bias and frame lines
  add to phi), not the reservoir's; phi vs percept compares two inputs neither of which is the engine claim.
- `frame` (control, lens fold H1, Dec 21): s = [1; u/|u|], the reservoir arm with its c/|c| block cut, the same
  scaling, width 1 + 64 = 65; it reads no pool. It is the reservoir arm's matched control: the engine's delta is
  reservoir minus frame, and the reservoir is credited on a task only where the reservoir arm passes and the frame
  arm fails. (Reworded by lens A H1: this bullet said the claim reads "reservoir vs percept (what the reservoir adds
  to the frame)"; percept differs from the reservoir arm by the bias line and the scaling too, so that difference is
  not the reservoir's.)

Why centring by the frame's own mean and not another mean: a running mean of phi makes a cell's features depend on what
was read before, which the engine's scan-order invariance forbids (grid-io R11: phi depends on the frame only); a mean
over the task's demos makes a held reader's answer to a frame depend on which task it is read in (select and warm start
read a held reader as a fixed function of the frame under its binding); a per-unit mean needs a reference distribution
of frames that no engine property fixes. The frame's own population mean needs none: c is a function of the frame alone
(c is orthogonal to the all-ones line, so the bias line is the reader's only constant channel). Measured: the overlap of
frames sharing no place goes 8.6 -> 0.07, and in the unit-source form 0.002 +- 0.063 (n = 256) and 0.000 +- 0.044 (512),
against 0.10 per shared place: the reservoir block's noise falls as the pool grows instead of drowning the frame.

The rule: ONE, the brain's surviving readout rule `OnlineReadout("delta")` (P2), unchanged; `GridReader.learn` stays the
LOCAL row it is. Not taken, with reasons: ridge (closed form) is the rule the L1c A/B deleted (P2; `online_readout.py`
KINDS); RLS / FORCE (Sussillo & Abbott 2009) cures exactly the eigenvalue spread that centring removes at its source,
but it carries an inverse-correlation matrix shared by every synapse of the reader (not a local row) and is "notorious
for numerical stability issues" (Lukoševičius 2012 section 4.8); a prototype head (Snell et al. 2017) is a second
readout rule beside the incumbent and does not fit the demos, while select / keep read "reproduces every demo cell".
None of these was measured to choose; the choice is by the grounds above, before any task read.

Binding: `FEATURE_SCHEMA` (a constant string in `grid_answer`) names the reservoir arm's reader input. Inside
`grid_answer.answer_grid_task`, the one place, a held set is read and kept under `dict(binding, features=FEATURE_SCHEMA)`:
a held reader learned on another feature (every reader kept before this change: width n, no `features` key) is
"unbound": skipped for select and warm start, counted, never moved or deleted (P4b; the same path as a changed
reservoir, grid-engine-route section 3). The live lake holds no grid record (E8), so no live reader is unbound by this.

## 3. The teach budget (item 2)

A pass teaches every demo cell once, in the fixed order, then counts the demo cells the reader reproduces (learning
off). Stop at the first pass that reproduces every demo cell ("solved", as before); else when the count has not risen
above its own running best for `PATIENCE` consecutive passes ("plateau"); else at `MAX_PASSES` ("cap"). The first pass
always counts as a rise (there is no count before it). Every result reports `"stop"`; a select hit is "solved" at 0
passes. Leave-one-demo-out refits run the same rule. `teach` returns (passes, stop).

PATIENCE = 2, derived from the rule's schedule (research Q3: Prechelt 1998 patience on a non-improving count; the count
against its own running best is P1's running-baseline form, Frémaux & Gerstner 2016): the rule is cyclic, one update
per demo cell per pass at a fixed position. A pass whose count did not rise fixed nothing, or broke a cell for each it
fixed; a cell broken by updates later in that pass gets its own next update in the next pass, so the next pass is the
first that can show such a swap as a rise. 2 is the smallest patience that gives every cell a flat pass broke one
re-teach before the stop is read. It is the only value this argument fixes: a larger one would claim that a separation
needs more than one re-teach, which depends on how much a task's cells overlap, and reading that off tasks is the fit
N-2 forbids. Cost, disclosed: a task that would separate after two or more flat passes stops "plateau" (unsolved, not
kept; the problem stays open, P4d), where the old rule ran on to 40.

MAX_PASSES = 40 stays, as a resource cap only (no longer the budget): it binds a run whose count still rises at least
every PATIENCE passes at pass 40, and the result says "cap". The P1 debt is narrowed to that case; replacing the cap
by P4d's persisted running baseline (the passes the brain's own solved readers took, the held records' `passes`) is
owed: the CLEAN arm has no held set to read it from.

## 4. Fixed before any data

| value | source |
|---|---|
| reservoir input [1; u/|u|; c/|c|], c = phi - mean(phi) | ESN readout (Jaeger 2001; Lukoševičius 2012 eq. 4); centring and unit sources by section 1's engine properties |
| percept and phi arms | percept unchanged; phi = the incumbent reservoir arm |
| rule | OnlineReadout delta, MU 1.0 as built (P2) |
| FEATURE_SCHEMA in the binding | a held reader reads one input; the never-forget unbound path |
| PATIENCE 2 | section 3's schedule argument |
| MAX_PASSES 40 | the existing value, now a resource cap |
| the toy read below | protocol fixed here; read once, after the reds and the build; chooses nothing |

N-2 statement for the grid pins (review folds, Dec 21: reviewer D and re-cut section 20; A0/A1 prereg section 18 is
to cite it at its next re-pin). PATIENCE 2 and MAX_PASSES 40 (this design) and SIZE_RULES, the six-rule menu and its
order (grid-size-DESIGN-1221.md section 6), were fixed by design reasoning, as designer priors from engine properties
and cited research, before any A-level or ARC-shaped read could choose them. None was chosen by the toy recolour
pilot or by any other read, and none has moved since it was set (the toy read's runs past the plateau are a
disclosure and the reds' MAX_PASSES 1 and 3 are fixtures, each run after the value was fixed). Engine grounding, one
line each:
- PATIENCE 2: the delta rule's cyclic schedule (one update per demo cell per pass, fixed order) gives a cell a flat
  pass broke its next update in the next pass, so 2 is the smallest patience that re-teaches each such cell once
  before the stop is read (section 3; Prechelt 1998's patience form).
- MAX_PASSES 40: a resource cap on one synchronous answer, binding only a count that still rises at least every
  PATIENCE passes at pass 40 (section 3); the number itself has no engine derivation (grid-io's disclosed P1 debt,
  owed to P4d's running baseline of the held records' passes).
- SIZE_RULES: icecuber's size families and VSA's "function of the input" (grid-size section 3), ordered by grid-size
  section 4's unit count (description length, Ferre 2023), chosen among by refutation (grid-io R11: a reader's
  features are a function of the frame, so one frame gets one answer).

Provenance: MAX_PASSES 40 since grid-io r0 (d2fe7131, 2026-12-15), the toy pilot's own loop bound, written before the
pilot ran; PATIENCE 2 in this design's r0 (5f3de85e, 2026-12-21 06:46Z), before its reds, build and toy read;
SIZE_RULES with grid-size's build (bc806276, 06:59Z; that r0 was committed with its build, not before it). The reads
before them could not choose them: the grid-io toy pilot ran 40 fixed passes, no patience, on same-size grids; the A1
DEV reads at pin 06547927 (prereg section 12) ran PR 108's code (no patience, size rule v1), and no grid design cites
them; and every one of them is a same-size task whose rule reads only the cell or its left neighbour (both in the
frame), so its demos refute no map and every version of the list answers it "same". Where a toy did prompt a change,
said plainly (prereg section 18): this design's move itself was prompted by the grid-io pilot's "recolour v+3 mod 10"
gap (section 1), an A1-family rule; the frame arm and the credit rule (reservoir passes and frame fails) were added
after the toy rows were seen, and they make credit stricter, never a fitted value; red rb16 (grid-held-rebind lens
folds H2) is built from the toy read's recolour task 6. The toy read showed PATIENCE's disclosed cost (two recolour
tasks stopped one pass short) and PATIENCE was not changed; none of these moved MAX_PASSES or SIZE_RULES.

Toy read protocol (labelled toy, one pool seed, a report and never a selector): rules recolour (v+3 mod 10), identity,
left neighbour (grid-io pilot's three); 10 tasks per rule, task t = 5 demos + 20 test grids, 3x3, uniform colours from
`random.Random(t)`; pool `make_reservoir(0)` deep-copied per task; arms: the code before this change (reservoir = phi,
40 passes or solved) and after (reservoir, phi, percept); reported: test cells correct, exact test grids, demos
solved, mean passes, stop reasons. Attribution rows (computed in the same run, after the design, choosing nothing):
the raw [1; u; phi], the centred [1; u; c] at raw scale, and [1; 0; c/|c|] (frame lines cut, retaught).

## 5. Reds (each a test that can fail; `tests/test_grid_reading.py` unless named)

- D1 the reservoir arm reads the frame lines: a taught reader's answers change when its frame synapses are cut.
- D2 the reservoir input is the stated form: s[0] = 1, |frame block| = 1, |reservoir block| = 1, the reservoir block
  sums to 0 and is c/|c| of the cached phi.
- D3 the phi arm exists and reads phi only: its input is the pool's phi bit for bit (width n); with phi zeroed a taught
  phi reader answers the untaught default (colour 0, confidence 0.1) everywhere.
- D4 the feature schema unbinds an old held reader: a record kept without `features` (the old kind), and one kept under
  another schema at the same width, are skipped, counted unbound, and byte-identical after; the new reader is kept
  under FEATURE_SCHEMA. Same through `Brain.answer_grid_task(carry=True)`.
- D5 plateau: the R3 bottleneck stops "plateau" before the cap on the percept arm (grid-io R3, updated) and on the
  reservoir arm, and the replayed counts show PATIENCE passes without a rise at the stop.
- D6 solved unchanged: a solvable task stops "solved" at the first pass that reproduces every demo cell (replayed).
- D7 stop reported: "solved", "plateau", "cap" (cap with MAX_PASSES lowered in the test), and "solved" at 0 passes
  on a select hit.
- D8 determinism on all three arms.
- Existing reds updated where the behaviour changes on purpose: R3 (plateau, not 40 passes), R4/R6/R8 and E4 (reader
  width, binding with the schema). Everything else unchanged and passing.

## 6. What this does not do

It does not re-bind held readers across a feature or reservoir change (research Q2; owed), close the gap by claim (the
toy read is a toy), grow reservoir units, choose any value on ARC or ladder tasks, change the frame code, the percept
arm, `answer_shape`, the held-record keys or the Brain's lake hooks, or touch `brain.py`. (Lens folds, Dec 21: this
design's folds rewrite the `Brain.answer_grid_task` docstring, no code; the re-bind is grid-held-rebind-DESIGN-1221.md.)

## 7. As built (2026-12-21, branch grid-a-reading-1221; r0 committed as 5f3de85e before the reds, build and toy)

Built as section 2-3 say, no deviation: `readout/grid_answer.py` (`_width`, `_features` for the three arms,
`FEATURE_SCHEMA` added to the binding inside `answer_grid_task`, `_teach_rows` with `PATIENCE` and the stop reason,
`"stop"` in every answered result, the self-check also cuts the frame lines and runs the bottleneck). `brain.py` is
untouched: the binding line lives in `grid_answer.answer_grid_task`, so every caller (the Brain and direct callers)
reads held readers under the schema. `teach` returns (passes, stop); its callers ignored the old bool.

Reds: `tests/test_grid_reading.py` 14 (D1-D8, parametrised), all red on the code before the build (D8 determinism
passed before too: a guard, not a new behaviour). Updated on purpose: `test_grid_answer.py` R3 (stops "plateau"
before the cap; was `passes == MAX_PASSES`), R4/R6/R8 (reader width from `_width`; R4 now runs all three arms),
the solved-predicate test (asserts `stop == "solved"`); `test_grid_engine_route.py` E4 (readers kept by hand use
the new width and the binding with the schema). The three files: 55 passed (41 before + 14), the two slow lake
tests included. D7's select-hit case ("solved" at 0 passes) is asserted in D4's positive control.

Planted faults (each in the built file, the named test run, the file restored; a no-plant control stayed green):

| plant | caught by |
|---|---|
| frame lines zeroed in the reservoir input | D1 (the frame synapses never learn: `0.0 > 0.0` fails) |
| phi not centred | D2 |
| phi arm returns the reservoir input | D3 |
| `FEATURE_SCHEMA` left out of the binding | D4 (both: kept binding lacks the schema) |
| no plateau stop | R3 (`'cap' == 'plateau'`), D5 |
| plateau one pass late (PATIENCE + 1) | D5 replay (reservoir arm: counts 9, 9, 9, 10 stop at 7, not 3) |
| solved stop removed / read one pass late | the solved-predicate test, D6 |
| stop not reported / the cap reported as plateau | D7 (`KeyError: 'stop'` / `'plateau' == 'cap'`) |
| unseeded noise in the reservoir input | D8 |

Gates (all green): ruff check, ruff format --check src tests tools, gradient_claim_gate, dormancy_gate,
import_manifest (each `--assert`), p4c_ratchet, red_reachability, doc_command_guard (`--assert`), citation_guard,
and the module self-check: `python -m snn_data_lake.readout.grid_answer`.

Toy read (labelled toy, one pool seed; `grid-reading-1221/RESULTS.md` has the full table and both scripts; read
once, after the build; it chose nothing). Test cells reproduced, 10 tasks x 20 grids per rule:

| arm | recolour (= identity) | left neighbour | demos solved (recolour) |
|---|---|---|---|
| before: reservoir = phi (cc10dd56) | 0.489 | 0.334 | 10 / 10 |
| after: reservoir [1; u/|u|; c/|c|] | 0.605 | 0.394 | 8 / 10 (2 plateau) |
| after: phi (byte-identical to before) | 0.489 | 0.334 | 10 / 10 |
| after: percept (identical to before) | 0.754 | 0.467 | 10 / 10 |
| attribution: raw [1; u; phi] / centred raw-scale [1; u; c] / frame cut | 0.539 / 0.569 / 0.449 | 0.353 / 0.369 / 0.317 | |

Read plainly (reworded by lens A H1, Dec 21): the reservoir arm reads better than phi alone (+0.116 and +0.060 of
cells), and that difference is the frame's share (the bias and frame lines added to phi), not the reservoir's. The
reservoir's own share is read against the matched frame arm [1; u/|u|] (lens fold row, `RESULTS.md`): frame 0.676
and 0.434, so reservoir minus frame is -0.071 and -0.040 of cells, and by exact test grids the reservoir arm is
credited on 0 of 200 (recolour) and 1 of 200 (left neighbour), the frame arm on 1 and 0. On this toy the c/|c|
block costs the reader cells against the frame lines alone, so P4d's engine red stays reversed here. The cost section
3 disclosed is real: on recolour the reservoir arm stopped two tasks on
the plateau at 44 of 45 demo cells, and both would have solved one pass later (`plateau_cost.py.txt`). PATIENCE was
not changed after seeing this (N-2); see question 1. The phi and percept arms never reached a plateau before solving
on this toy, so their reads did not move. The percept arm reads 0.754 here against the grid-io pilot's 0.983: the
pilot taught 40 fixed passes, the code stops at the first pass that reproduces the demos (question 2).

Open (for the owner or the next design, not built here):
1. PATIENCE = 2 is the schedule's minimum; the toy shows two-flat-pass swaps one pass short of a solve. Choosing a
   larger K from that would be the fit N-2 forbids. The principled alternative is a finer progress signal than the
   count: the summed margin deficit of the wrong cells (research Q3: learning progress, Oudeyer 2007; gradient SNR,
   Mahsereci 2017), which moves during a flat count.
2. The "solved" stop ends teaching at zero margin, and generalisation then trails the 40-pass pilot on every arm. A
   margin solved predicate (research Q3 row 4) with P1's case (a) fixed point on a normalised output (the taught
   colour holds more than half of the softmax) would teach past the first reproduction; it changes "solved" (select,
   keep), so it is its own design.
3. Held readers kept before 1221 are unbound and never deleted; re-binding them (research Q2) stays owed. The live
   lake holds none (E8). (Lens fold M1, Dec 21: not owed but impossible, they store no demos; they can never be used
   again. Section "Lens folds (Dec 21)".)
4. `Brain.answer_grid_task`'s docstring names the percept arm as the control and not the phi arm (brain.py was out of
   this scope); the Brain carries only the reservoir arm, as before. (Done by lens B L7, Dec 21: the docstring names
   the four arms, the four stops, `size_rule` and `short`.)

## Lens folds (Dec 21)

Two reviewer lenses (A: the design, B: the code) confirmed the 1221 grid builds with changes, and every change is
folded on branch claude/project-thread-ajo5rg (code and reds in 7fde0b84; this text, the toy row and the evidence
script in the commit after it). The folds that belong to this design:

- H1, the matched control (A). The engine claim was read against controls that differ from the reservoir arm by more
  than the reservoir: percept reads the raw frame (no bias line, no unit scaling), phi reads phi alone. New arm
  `frame`: s = [1; u/|u|], the reservoir arm's bias line and frame block, its c/|c| block cut; width 65; it reads no
  pool (no phi is computed or cached, so `answer_grid_task(None, ...)` answers on it). The engine's delta is
  reservoir minus frame; the reservoir is credited on a task only where the reservoir arm passes and the frame arm
  fails; reservoir minus phi is the frame's share. Section 2's arm list and section 7's reading are reworded in place
  to say so. `tools/arc_score.py --engine` names the input it read in its score line (`features=` FEATURE_SCHEMA,
  before the pre-registration's path and sha256). The Brain still carries the reservoir arm only; no control carries.
  Reds: D10 (the frame arm's input equals the reservoir arm's first 65 lines; width 65; it fills no phi cache, and
  replacing every phi moves none of its answers), the arc_score line red in `test_grid_answer.py`; D3, D6 and D8 run
  all four arms.
- Toy row for H1 (section 4's protocol on the folded code; labelled toy, one pool seed, read once after the build,
  chose nothing; `grid-reading-1221/toy_frame.py.txt`, output in its `RESULTS.md`). Test cells reproduced:

  | arm | recolour (= identity) | left neighbour | exact test grids credited to the arm alone (of 200) |
  |---|---|---|---|
  | reservoir [1; u/\|u\|; c/\|c\|] | 0.605 | 0.394 | 0 (recolour), 1 (left neighbour) |
  | frame [1; u/\|u\|] (matched control) | 0.676 | 0.434 | 1, 0 |
  | reservoir minus frame (the reservoir's share) | -0.071 | -0.040 | |
  | reservoir minus phi (the frame's share) | +0.116 | +0.060 | |

  The reservoir, phi and percept rows equal section 7's: the conflict stop and size rule v3 change nothing on these
  tasks. The frame arm stops 2 recolour and 2 left-neighbour tasks on the plateau (section 3's cost; not acted on).
  (Disclosed by lens folds 2, Dec 21: random toy grids never refute. Each toy rule reads only the cell and its left
  neighbour, both in the frame, so no two demo cells that read one frame are taught two colours: 0 of the 30 tasks
  refute their size rule's map, and this toy cannot show the conflict stop, or what lens folds 2 M1 changed in it.)
- D6's frame case: on D6's task 0 the frame arm stops on the plateau at pass 6, one cell short (counts 29, 33, 34,
  35, 35, 35 of 36; taught on, it solves at pass 8: section 3's disclosed cost), so the frame arm's solved case reads
  task 2. PATIENCE is unchanged.
- L2, the schema pin (A). FEATURE_SCHEMA promises that one name is one input; nothing checked it. D11 pins it: the
  sha256 of the reservoir arm's `_features` (rounded to 1e-9, little-endian f8) on the 12 frames of a 3 x 4 probe grid
  (`random.Random(21)`) over `make_reservoir(0)`, looked up by the schema's name. A change to the input that keeps its
  width (so a held reader would be read as bound against another input) is red until FEATURE_SCHEMA is renamed and
  re-pinned. Named limit: the pin reads the seed-0 pool's phi too, so a change to how the reservoir is built also
  turns it red; there the reservoir binding already unbinds held readers, and the fix is a re-pin under the same name.
- Ruling 2, the stops (A). PATIENCE = 2 stays for waking answers. New stop "conflict", at 0 passes: when the demos
  refute the size rule's map (`_refuted`: two demo cells read one frame and are taught two colours) no reader can
  reproduce them, its features being a function of the frame alone (grid-io R3, R11). That is a proof, so no pass
  runs and the reader stays untaught. (Changed by lens folds 2, M1, Dec 21: the stop stays "conflict", unsolved and
  never kept, but the reader is taught to the plateau for the answer; R3 and D9 moved with it. Section "Lens folds
  2".) Every answered result reports `"short"`: the demo cells not reproduced at the
  stop (0 on a select hit). The stops are solved, plateau, cap and conflict. Fixtures moved with it: R3 and
  grid-engine-route E3's bottleneck now stop on the conflict (D9 on the percept, reservoir and frame arms; R3 in
  `test_grid_answer.py`: passes 0). So D5 reads the plateau on demos no map refutes: a one-row XOR of a cell and its
  left neighbour on the percept arm (every frame distinct; a reader additive over the places cannot answer it) and
  the toy read's recolour task 6 on the reservoir arm (plateau at pass 4, 44 of 45, short 1). D7 reads all four
  stops (cap: the XOR with MAX_PASSES 1).
- M1, said plainly (A). The readers kept before this design (PR 108's: phi width, no `features` in the binding, no
  stored demos) are unbound under FEATURE_SCHEMA and cannot be rebound (their demos were never stored). They can never
  be used again. They stay held, never moved or deleted (P4b), and are counted at `state()["grid_held_no_demos"]`.
  The live lake holds none (E8), so no live reader is lost. Open item 3 of section 7 is closed by this, not by a
  rebind.
- L7, scope (B). The `Brain.answer_grid_task` docstring lists `size_rule`, the four stops, `short` and the frame, phi
  and percept arms (closing open item 4); the scope line and section 6 are corrected in place.

Plants (each applied alone to the folded code, its reds run, the file restored; every one turned its reds red):

| plant | red(s) |
|---|---|
| the frame arm reads phi when the cache holds it | D10 |
| the frame arm 64 wide (no bias line) | D10 |
| the reservoir input changed at the same width, FEATURE_SCHEMA kept | D11 |
| no conflict stop (refuted demos taught) | D9 (three arms), D7, R3 |
| `short` not counted (always 0) | D5 (both arms) |
| no plateau stop on waking answers | D5 (both arms), D7 |
| arc_score's engine line without the feature schema | `test_arc_score_engine_line_names_the_feature_schema` |

Named limits: the toy row is one pool seed and toy tasks; it reverses the engine claim on this toy and decides
nothing (N-2). Credit by "passes" is read per exact test grid here; on ARC the same rule applies per task.

## Lens folds 2 (Dec 21)

A reviewer lens read the merged views build with the Dec 21 lens folds and confirmed them with changes; all are folded
on branch grid-e-fold2-1221 (from 21d8ed41). The ones that belong to this design (ruling 2's bullet and the toy row
above corrected in place, marked):

- M1, the conflict stop teaches for the answer. As folded (ruling 2), a task whose demos refute the map was left
  untaught: it answered colour 0 everywhere, and with a held set another task's held reader answered as it was,
  labelled "refined from i" at 0 passes. The proof says only that the demos cannot all be reproduced; the reader
  still answers the tests, and most of a refuted task's cells can be reproduced (the bottleneck: all but one of its
  12; taught to the plateau the readers reproduce 9 or 10). Now
  the stop stays "conflict", `demo_solved` False, and the task is never kept (keep reads "solved"), but the reader is
  taught as any unsolved task is: to the plateau by the existing PATIENCE rule, or to the cap (`_teach_task`: the
  teach runs, and the stop is "conflict" whenever `_refuted` says so). `passes` counts the passes run, `short` the demo
  cells not reproduced there (more than 0, by the proof). The start label now says what ran: "zero" is a reader taught
  from zero, "refined from i" a copy of held reader i taught to the plateau; the held record never moves. A rebind's
  conflict keeps its 0 passes and no frame read (grid-held-rebind lens folds 2: it answers nothing). Changed on
  purpose, said so: D9 pinned the untaught reader (colour 0 everywhere, 0 passes, no learn call) and now pins the
  taught one (stop "conflict", passes the replayed first flat run and under MAX_PASSES, `short` the replayed shortfall,
  `teach` returning (passes, "conflict") with the answer of a reader it taught, not the colour-0 grid); R3 (passes 0
  -> 0 < passes < MAX_PASSES), the module self-check's verdict (now "stopped on the conflict, taught to the plateau at
  pass 3, 3 short"), grid-engine-route E3 and the views' M2 moved with it. Cost: a refuted task's passes, up to its
  plateau (3 on the bottleneck on the percept, reservoir and frame arms; 3 to 6 on the views' Toy B crop).
- The toy row's disclosure (in place above): random toy grids never refute (0 of the 30 tasks), so this toy cannot
  show the conflict stop or M1. The views' Toy B crop does refute: its original reader, untaught on the merged code
  (0.000 of test cells), reads 0.113 / 0.120 again (grid-augment lens folds 2).
- M2, plants PA and PC: reds that passed with the feature broken. PA (the held path taught refuted demos with no
  conflict stop) was green on every red: no red read the conflict on the held path. New red, D9's held case: a
  planted held reader whose bias line says colour 1 (10 of the bottleneck's 12 cells) is the warm start; the answer
  stops "conflict", not solved, nothing kept, start "refined from 0", passes = a by-hand `_teach_rows` from that start
  to its plateau (3), `short` = 12 minus what that reader then reproduces (2), and the held record does not move.
  PC (the held path reported `short` 0) was green likewise: E3 now asserts `short` on the held path (0 on the solved
  task; on the bottleneck the stop "conflict" and 0 < short < 12), E4 that both its solved answers are 0 short, and
  D9's held case pins the count.

Reds: `tests/test_grid_reading.py` 22 (21 before: D9's held case added, D9's three arm cases rewritten); updated on
purpose: R3 (`test_grid_answer.py`), E3 and E4 (`test_grid_engine_route.py`). On the merged code's module, D9's four
cases, R3 and E3 fail; E4's new line passes there (a guard: the merged held path counted `short`).

Plants (each applied alone, in memory, to the folded module; the five grid test files run without the slow lake reds;
the module self-check run):

| plant | red(s) |
|---|---|
| M1a the conflict stop leaves the reader untaught (the merged behaviour) | D9 x4, R3, E3, the views' M2 x3, self-check |
| M1b the conflict reports the teach's own stop ("plateau") | D9 x4, D7, R3, E3, the views' M2 x3, self-check |
| M1c a refuted task taught to the cap (no plateau stop) | D9 x4, R3, self-check |
| PA (the lens's) the held path teaches refuted demos with no conflict stop | D9 held case, E3 |
| PC (the lens's) the held path reports `short` 0 | D9 held case, E3 |

Run on the folded branch: the seven `tests/test_grid_*.py` files 162 passed (the slow lake reds included); every
gate of the brief green. Not folded: nothing.
