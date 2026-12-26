# Output size by rule: an ordered list of size rules, each with its cell map -- DESIGN r0, 2026-12-21

Luan, 2026-12-21 06:19Z: "Full build of the code and all versions + suggestions based on /webgrab research"; standing
direction (2026-12-15): "Do not train the brain for the benchmark but rather refine a solution using the engine to help
it solve problems dynamically". Consumer: the ladder's A5 ("as A1; output size answered") and its progress read
"Output size right" beside "output size = input size" (engine-test-ladder-ARC-RECUT-DESIGN-1215.md at 4291ba26,
section 2 and A-9). This is item 1 owed by grid-io-DESIGN-1215.md section 8 ("Size change by rule (ladder A5)").

Scope: `answer_shape`, the cell map that `_demo_rows` / `teach` / `answer` read through, and `size_rule` in the
results (readout/grid_answer.py). NOT in scope (other builders, same day): `_features`, the teach stop rule, HeldSet.
`GridInputMap` is unchanged (it already reads any (r, c), OUTSIDE beyond the grid). Attempt 2 is unchanged. (Scope
corrected by lens B L7, Dec 21: as merged (726a971d) and folded, the rule also reaches HeldSet (a kept record's
`size_rule` label, read back by the rebind) and the teach stop rule (the "conflict" stop is this design's map check,
`_refuted`); `brain.py` carries it only in the `Brain.answer_grid_task` docstring. Section "Lens folds (Dec 21)".)

## 1. What changes

Today (shape rule v1, grid-io section 3): every demo keeps its shape -> the test input's shape; else one shared demo
output shape -> that shape; else REFUSED "shape not supported". Output cell (r, c) always reads input cell (r, c). A
task whose output size is any other function of the input's size (scaled, tiled, shrunk, transposed) is refused, so
A5's "output size answered" cannot be reached.

v2: an ordered list of size rules, fixed here before any data. Each rule states the output shape from the input's
shape and its cell map: the input cell each output cell reads. The reader is taught and answers through the chosen
rule's map. Every result carries `"size_rule"`. Anything the list does not cover keeps the existing refusal text.

## 2. The list and how a rule is chosen

Input h x w. A rule's integers a, b are read off the first demo, then checked on every demo.

| # | size_rule | output shape | output cell (r, c) reads input | integers | operations (shape + map) | L |
|---|---|---|---|---|---|---|
| 1 | `same` | h x w | (r, c) | 0 | 0 + 0 | 0 |
| 2 | `constant axb` | a x b | (r, c); OUTSIDE where the input has no such cell (v1, unchanged) | 2 | 0 + 0 | 2 |
| 3 | `transpose` | w x h | (c, r) | 0 | 1 + 1 | 2 |
| 4 | `scale_up axb` | a*h x b*w | (r // a, c // b) | 2 | 2 + 2 | 6 |
| 5 | `tile axb` | a*h x b*w | (r mod h, c mod w) | 2 | 2 + 2 | 6 |
| 6 | `scale_down axb` | h/a x w/b, exact | (r*a, c*b): the top-left cell of its a x b block | 2 | 2 + 2 | 6 |

Integers: `constant` = demo 1's output shape; `scale_up` / `tile` = output side / input side; `scale_down` = input side
/ output side; each must be a whole number >= 1, else the rule does not apply.

Choosing, in this order (fixed; v2 as built. Size rule v3, lens fold ruling 1, Dec 21, reads step 2's map check
across every rule that gives the shapes: section "Lens folds (Dec 21)"):
1. SIZE, from the demos' shapes alone (icecuber's size step, section 3): walk the list; a rule is chosen only if it
   gives every demo output its exact shape; the first such rule wins.
2. MAP, from the demos' contents, only where shapes cannot decide. Rules 4 and 5 have one shape function and two maps,
   so no set of demo shapes can separate them (without this step rule 5 could never be chosen). A map is REFUTED by the
   demos when two demo output cells read the same frame through it but are taught different colours: no reader can
   answer both, because the reader's features are a function of the frame alone (grid-io R11: phi is computed once
   per distinct frame; the percept arm reads the frame itself; the same argument as grid-io R3's bottleneck). Of rules
   4 and 5, the first map the demos do not refute is chosen; if they refute both, rule 4 (the shape is still answered;
   the reader then fails its demos and says so, `demo_solved` False, as in R3). No other rule has a second map, so the
   contents never change rules 1, 2, 3 or 6.
3. TEST: the chosen rule gives each test input its shape. A shape that is not whole (`scale_down`, a side that is not a
   multiple) or is over 30 a side (the ARC format; icecuber also drops a candidate whose test size is outside 1..30)
   refuses that test only.
4. No rule gives every demo its shape: every test refused with "REFUSED: shape not supported", nothing taught (v1).

## 3. Why: the research, and what is taken from it

- icecuber, 1st place Kaggle ARC 2020 (https://github.com/top-quarks/ARC-solution, src/brute_size.cpp; research note
  Q5): output-size candidates come from a fixed enumeration (constants 1..30; a seed size times 1..5 plus -3..3; sums
  of two seeds; height and width also solved apart); a candidate is ranked by how many demos it matches, then by a cost
  that grows with its multiplier and offset; on an exact tie the first enumerated wins; a candidate whose test size is
  outside 1..30 is dropped. TAKEN: a fixed list, a rule kept only if it matches every demo's size, ties to the simpler
  and then to the first listed, the 1..30 test check. NOT TAKEN: its cost weights and ranges (multipliers 1..5, offsets
  -3..3, the products that rank candidates). They were set to win a competition on ARC tasks, so adopting any of them
  would choose a value on benchmark scores (N-2). The unit count of section 4 has no weight to choose.
- Joffe and Eliasmith 2025, "Vector Symbolic Algebras for the Abstraction and Reasoning Corpus"
  (https://arxiv.org/abs/2511.08747, section 3.2 and Table 2): the solver forms its size hypothesis first, in the
  order identity (every demo keeps its size), then constant (one shared output size), then a function of the input.
  Rules 1 and 2 are that order and v1 as built; rules 3-6 are a fixed list of "function of the input" sizes.
- Ferre 2023 (https://arxiv.org/abs/2311.00545): description length (MDL) as the principle that ranks grid models. Here
  it orders the rules (section 4), counted on the rules themselves, never on task scores.
- Engine grounds: the map check rests on R11 (features depend on the frame alone, so one frame gets one answer); the
  refusal over 30 is the grid format (`MAX_SIDE`); the reader, its rule and its budget are unchanged.

## 4. The order, from description length

L = integers + operations: what must be written down to state the rule beyond the input grid. Each integer read off
the demos counts one; each arithmetic step or swap applied to a size or to a position counts one; no weights. Simplest
first: same (0) < constant (2) = transpose (2) < scale_up (6) = tile (6) = scale_down (6). The order only matters
where two rules both give every demo its shape, and that happens only in these cases (h, w a demo input's shape):

- same and constant: every demo input has one shape and keeps it. Same first (L 0 < 2); v1.
- same and transpose: every demo input is square and keeps it. Same first (L 0 < 2).
- constant and any of 3-6: every demo input has one shape (then the demos cannot tell a constant from a function of
  that one shape). Constant first. Against transpose this is an L tie broken towards today's rule; against 4-6, L 2 <
  6. Stated plainly: icecuber's costs would rank a x2 scale above a constant there; keeping constant first keeps every
  answer v1 gave (R9 and its callers) and is the cited VSA order. (v3, Dec 21: a constant whose map the demos refute
  now yields to a later rule they do not refute, so "every answer v1 gave" holds where the demos do not refute
  constant's map, or refute every fitting map; section "Lens folds (Dec 21)".)
- scale_up and tile: always together (one shape function): the contents choose (section 2 step 2); the order (scale_up
  first, the listing order, a convention fixed here) decides only when the demos refute neither map or both.
- Never together (so their order changes no answer): transpose with 4, 5 or 6, and scale_down with 4 or 5. For a
  scale a, b: a*h = w and b*w = h force a*b = 1, i.e. rule 1; a scale up by a and down by a' on one side forces
  a*a' = 1 likewise.

## 5. The cell maps

- `same`, `constant`: v1's map, unchanged (a constant output larger than the input reads OUTSIDE past the input).
- `transpose` (c, r): the output canvas is the input's with rows and columns exchanged. Of the four rigid maps from a
  w x h canvas onto an h x w one (transpose, two rotations, anti-transpose), it is the only one with no reflection term
  (the rotations need h-1-c or w-1-r, the anti-transpose both), so it is the shortest. The frame's places stay the
  input cell's own up/down/left/right; that relabelling is the same for every cell, so a reader can learn it.
- `scale_up` (r // a, c // b): every output cell of an a x b block reads the one input cell the block was made from.
- `tile` (r mod h, c mod w): every output cell reads the input cell at its offset inside its copy.
- `scale_down` (r*a, c*b), not refused: (1) the ladder reads output size right apart from cells (A-9), so a right
  shape through a lossy map is information and a refusal is none; (2) the top-left is the block's first cell in
  row-major order, the tie convention attempt 2 already uses for its weakest cell, and the shortest map term (no
  offset); (3) its loss is grid-io's named bottleneck: the frame shows that cell, its right and down neighbours (inside
  the block when a, b >= 2) and its up and left neighbours in the blocks before; cells further into a block (a 2 x 2
  block's bottom-right) are not in the frame, and a demo that needs them fails the brain's own check (`demo_solved` False),
  never hidden. When every block is one colour (the inverse of `scale_up`) nothing is lost.

## 6. Fixed before any data

| Value | Source |
|---|---|
| the six rules, their shapes and maps | this design (sections 2, 5); scale, tile and transpose named by the brief, the families of icecuber's enumeration and VSA's "function of the input" |
| the order | section 4's unit count; constant before transpose by v1; scale_up before tile by the listing order |
| integers read off demo 1, checked on every demo | a rule is kept only if it matches every demo (icecuber) |
| the map check (refuted = one frame, two colours) | grid-io R11 and R3 |
| the top-left of a block | row-major first cell (grid-io section 3's tie convention) |
| test shape refused past 30 or not whole | the ARC format (`MAX_SIDE`); icecuber's 1..30 check |
| the refusal text | v1, unchanged |

No value was chosen on ARC or ladder tasks; toy fixtures in the reds only test that the code does what it says.

N-2 statement for SIZE_RULES (review folds, Dec 21: reviewer D and re-cut section 20; the statement for all three
grid pins, PATIENCE 2 and MAX_PASSES 40 beside this one, is grid-reading-DESIGN-1221.md section 4): the six-rule menu
and its order were fixed by design reasoning, as designer priors (icecuber's size families and VSA's "function of the
input", section 3; the order by section 4's unit count), before any A-level or ARC-shaped read could choose them; the
toy recolour pilot did not choose them. Engine grounding in one line: among the rules that fit the demos' shapes, one
is chosen by refutation alone (grid-io R11: a reader's features are a function of the frame, so one frame gets one
answer), with no weight and no score. Said plainly: this r0 was committed with its build (bc806276, 06:59Z), not
before it, so "before" rests on the text and on what the earlier reads could show: the grid-io toy pilot and the A1
DEV reads at pin 06547927 are same-size tasks whose demos refute no map, which every version of the list answers
"same", so none could tell one menu or order from another. The menu and the order have not changed since (v3, lens
fold ruling 1, changed the choosing step, argued on R11, and wrote the five shape groups as one list in the same
order), and the A0/A1 exam draft's toy trace (its section 18) names nothing in this design.

## 7. Reds (each a test that can fail; tests/test_grid_size.py)

- S1 each rule chosen on its own fixture: `size_rule` and the results' `size_rule` and `shape` name the rule.
- S2 each map read: a planted copy reader (beta = the cell's own colour, no learning) answers each fixture's test input
  as that rule's transform of it, and every demo; under the identity map it does not (rules 3-6).
- S3 learned: a scaled task taught on the percept arm through the chosen map reproduces its demos and answers the test
  exactly; the same task taught and answered through the identity map does not (the demos refute that map).
- S4 map check: on a tile task the demos refute scale_up's map and not tile's; on a scale task the reverse.
- S5 order and ties: every demo input one shape and a x2 output -> constant (not scale_up); 2 x 3 -> 3 x 2 throughout ->
  constant (not transpose); one-colour inputs refute neither scale_up nor tile -> scale_up, and its map is read.
- S6 still refused: no rule gives every demo its shape -> every test refused, no frame read, nothing kept; a test whose
  shape is over 30 or not whole under the chosen rule -> that test refused, the others answered.
- S7 R9 unchanged where it was defined: on every task of small shapes where v1 answered, v2 gives the same shape
  through the identity map (`same` or `constant`); v1's R9 test passes unchanged.
- S8 determinism: the same task twice -> identical results, bit for bit; reordering the demos leaves the rule unchanged.
- S9 the held-set loop with a scaled task: kept on first meeting (`start` zero, `kept` 0), selected on the second
  (`selected 0`, 0 passes), the held record unchanged.

## 8. What it does not do (owed)

1. Sizes from the input's contents: object bounding boxes and crops (icecuber's seeds from searched pieces, ARGA's and
   arc-dsl's crop primitives), counts (A5's "counting"), sums of two sizes, offsets. 2. Mixed sides (up on one side,
   down on the other) and rotations or flips for the transposed shape: no map for them; a rotated task gets the right
   shape and a reader that fails its demos. 3. Attempt 2 from the second-ranked size (re-cut section 9): with this
   list, "second-ranked" would be the next rule that also gives every demo its shape; not built, since it changes
   R10's attempt-2 contract. 4. Choosing between constant and a function of the input when every demo input has one
   shape and the demos refute constant's map: the size step keeps constant (v1); letting the contents overrule it
   would change v1's answers. For the ladder: an A5 task whose demo inputs all share one size gets `constant` (the
   right size for a test of that size, read through the identity map); the size rules 3-6 need demo inputs of at least
   two sizes. (Item 4 resolved by lens fold ruling 1, Dec 21: the contents now overrule a refuted constant, and v1's
   answers change exactly there; so with one demo input size a later rule is chosen when the demos refute constant's
   map and not that rule's, and the "at least two sizes" sentence holds only where they do not refute constant.)
   5. The reservoir arm's few-shot gap (grid-io section 4) is untouched: a right map does not make phi easier to read.

## 9. As built (2026-12-21, branch grid-c-size-1221 from cc10dd56)

Built in `readout/grid_answer.py`: `SIZE_RULES` (the five shape groups of section 2, named by their maps), `SAME`
(v1's map, the default), `size_rule(demos)` -> (map, a, b), `answer_shape(demos, test_input, rule=None)`, `_reads`
(the cell maps), `_refuted` (the map check), `_out_shape`, `_integers`, `_label`. `_demo_rows`, `teach`, `answer` and
`_solve` take `rule=SAME`, so every existing caller reads through v1's map unchanged; `answer_grid_task` chooses the
rule from the demos and passes it on. Results carry `size_rule` (for example `"tile 2x3"`). `GridInputMap`,
`_features`, the teach stop rule, HeldSet and brain.py are untouched. The module self-check adds one computed verdict:
the demos refute scale_up's map on a tile task, and a planted copy reader reads the test through tile's map (and not
through the identity).

Reds: `tests/test_grid_size.py`, 22 tests (S1 x6, S2 x6, S3, S4, S5, S6, S7, S8 x4, S9), red before the build (22
failed), green after. The 41 tests of `test_grid_answer.py` and `test_grid_engine_route.py` pass unedited.

Planted faults, each run by hand on the built code and restored (every one turned at least one red):

| Plant | Reds that turned red |
|---|---|
| P1 tile dropped from the list | S1, S2, S8 (tile); self-check |
| P2 scale_up's map reads (r, c) | S2 (scale_up), S3, S4, S5, S9; self-check |
| P3 the map check never refutes | S1, S2, S8 (tile), S3, S4; self-check |
| P4 the scale group before constant | S5, S7, and the existing R9 test |
| P5 tile before scale_up | S4, S5 |
| P6 no refusal (fall back to same) | S6, and the existing R9 test |
| P7 no 30-a-side check on the test shape | S6 |
| P8 transpose before constant | S5, S7 |
| P9 the integers checked on demo 1 only | S1-S9 (S8 at its demo-order line, all four fixtures); self-check |
| P10 `_solve` reads the demos through the identity map | S3, S9 |
| P11 `answer_grid_task` answers through the identity map | S3 |
| P12 scale_down reads the block's bottom-right | S2 (scale_down; its test input has non-uniform blocks for this) |
| P13 tile wraps by the factors, not the input's sides | S1, S2, S8 (tile), S4; self-check |
| P14 transpose reads (r, c) | S2 (transpose) |
| P15 scale_up swaps its factors | S2 (scale_up), S3, S4, S9 |

Not planted: S8's double run (the size step has no source of nondeterminism to plant without contriving one; its
demo-order half is P9's).

Readings on the toy fixtures (one pool seed; they test the code, they are not findings): S3's scaled task (4 demos,
x2 x3) on the percept arm reproduces its demos in 1 pass and answers its held-out test exactly; the reservoir arm
reproduces the same demos in 1 pass and misses the test (grid-io section 4's few-shot gap, unchanged by a right map).
S7 covers 1,512 demo sets (one or two demos, inputs up to 3 x 3, outputs up to 4 x 4: 90 answered `same`, 1,422
`constant`) and 13,608 (demo set, test) shapes. With one demo, v2 is v1 exactly: a single demo always has one shared
output shape, so constant always applies.

Departures from the brief, stated: (1) scale up and tile were listed as two rules chosen by shape; by shape alone tile
could never be chosen (one shape function), so the map step reads the demos' contents (section 2 step 2). (2) Scale
down answers through the block's top-left rather than refusing (section 5). (3) Transpose is third, by the unit count,
not last; its place changes no answer (section 4).

## Lens folds (Dec 21)

Two reviewer lenses (A: the design, B: the code) confirmed the 1221 grid builds with changes; all are folded on branch
claude/project-thread-ajo5rg (code and reds in 7fde0b84; this text in the commit after it). The folds that belong to
this design:

1. Ruling 1, size rule v3 (`SIZE_RULES_VERSION = "grid.size.v3"`; v2 is section 2 as built). The rule is the first of
   SIZE_RULES that gives every demo output its shape AND whose cell map the demos do not refute; if they refute every
   shape-fitting map, the first that gives the shapes (the reader then stops on the conflict at 0 passes and says
   so: `stop` "conflict", `demo_solved` False; since grid-reading's lens folds 2, M1, it is taught to the plateau
   for the answer, the stop still "conflict"). Section 2's step 2 read the contents only between scale_up and tile;
   v3 reads them across the list, on the same ground (R11: one frame, one answer), with no weight and no score. Owed
   item 4 is answered by it: a constant the demos refute yields to a later rule they do not refute. What changes
   against v1, stated: where every demo input has one shape and the demos refute constant's (identity) map, v3 can
   answer another shape than v1; section 4's "keeps every answer v1 gave" now holds wherever the demos do not refute
   constant's map, or refute every fitting map. S7 and the R9 test pass unedited: their grids are one colour (0), and
   one-colour demos refute no map. S5's one-shape case now uses one-colour demos (constant unrefuted, still first).
   Red: S10 (two 2 x 2 demos scaled x2: constant 4x4 fits and is refuted, so scale_up 2x2 is chosen and a 3 x 3 test
   is answered 6 x 6 through it, where v2 said constant 4x4; with a tiled second demo instead, which refutes scale_up
   while the first refutes tile, every fitting map is refuted and constant 4x4 is chosen again).
2. L8 (B), one rule per task. The rule depends on the demos alone, so `answer_grid_task` chooses it once, before the
   per-test loop; a task no rule fits refuses every test with v1's text and reads no frame. Red: S11 (`size_rule`
   called once for three tests, and once for a refused task).
3. The version is a key (A H2). A held task's unsolved rebind is retried when SIZE_RULES_VERSION changes
   (grid-held-rebind lens folds). S12 pins the version: a sha256 over the list and, for each fixture, the chosen label
   and its cell map on a 4 x 4 probe. A change to the list, its order, the choosing step or a map is red until the
   version is renamed and re-pinned.
4. The rule rides with the held record (A M2, B M1). `HeldSet.keep(..., rule)` stores its label, and a rebind reads
   it back (`_stored_rule`: the rule of the list with that label, a and b off stored demo 1, that gives every stored
   demo its shape) inside the rebind's refusal path. The list is not in the reservoir binding (grid-held-rebind lens
   folds; rb14, rb15, rb21).
5. The conflict stop (A, ruling 2) is this design's map check applied to teaching: `_refuted` decides it, before any
   pass (grid-reading lens folds; D9). (Since grid-reading's lens folds 2, M1, Dec 21, it decides the stop and the
   reader is still taught to the plateau; and since grid-augment's lens folds 2, H1, a view's own rule, read by this
   check on the view's demos, can differ from the task's.)
6. Scope (B L7): corrected in place at the top.

Plants (each applied alone to the folded code, its reds run, the file restored; every one turned its reds red):

| plant | red(s) |
|---|---|
| v2's choice: the contents read only between scale_up and tile | S10, S12 |
| the size rule chosen per test | S11 |
| scale_down reads the block's bottom-right, the version kept | S12 |

Named limit: S12 reads each rule's map at one (a, b) on one 4 x 4 probe; a map change that agrees with the old map
there passes it (S2 still reads every map on its own fixture).
