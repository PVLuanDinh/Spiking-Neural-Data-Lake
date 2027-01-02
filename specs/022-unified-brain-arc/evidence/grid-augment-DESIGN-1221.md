# Own-demo views: the task's 8 symmetric copies, map back, product of experts; smallest description first; a demo-swap leak guard -- DESIGN r0, 2026-12-21

Owner request (Luan, 2026-12-21 06:19Z, relayed in the build brief BRIEF-1221): build the owed items and the /webgrab
research suggestions, all versions. Standing (2026-12-15): "Do not train the brain for the benchmark but rather refine a
solution using the engine to help it solve problems dynamically". The research suggestion that fits it (research-1221
SUMMARY row "GD / A-track"; ARC-RSI-exam.md B1, B3, T4): a per-task refinement loop that uses ONLY the task's own demos.

Scope: `readout/grid_answer.py` (new functions; one keyword on `answer_grid_task`, default off) and
`Brain.answer_grid_task` (the same keyword, passed on). With the keyword off every existing caller's result is
unchanged, bit for bit. Not touched: `_features`, `teach` / `_teach_rows`, `answer`, `size_rule`, `_solve`, `HeldSet`,
`rebind`, the frame code, the lake hooks, `tools/arc_score.py` (the CLEAN engine score keeps the default).

## 1. What

`answer_grid_task(pool, demos, tests, ..., augment=False)`; with `augment=True` (on the Brain,
`Brain.answer_grid_task(..., augment=True)`), per task:

1. ORIGINAL. The task is answered exactly as without the keyword: a fresh reader, or with `carry` GD's select / refine /
   keep (grid-engine-route-DESIGN-1215.md, as built).
2. SELECT, smallest description first (section 5). If that reader reproduces every demo cell, it answers and no view is
   taught: the result is the one without the keyword plus `"augment": {"chosen": "original", "views": ["identity"],
   "excluded": []}`.
3. VIEWS. Else each of the other 7 symmetries v of the square (section 3: a fixed list in a fixed order) is applied to
   every demo input, every demo output and the test input. The view's size rule is recomputed from the view's demos by
   the existing `size_rule`; a fresh reader (zero start, the existing `teach`) is taught on the view's demos through
   that rule. A view whose reader reproduces every one of its demo cells is ADMITTED; the others are EXCLUDED: the
   brain's own check, the same predicate select and keep read.
4. PRODUCT OF EXPERTS. Each admitted view's reader answers the view's test input, learning off. Its per-cell
   log-softmax is mapped back by v^-1 onto the task's own canvas, and the log-probabilities are summed over the admitted
   views cell by cell. Attempt 1 = per-cell argmax of the sum (a colour tie to the lower colour); confidence = the
   normalised product's top probability; attempt 2 = attempt 1 with its least-confident cell (row-major on ties) set to
   that cell's second-ranked colour: today's attempt rules (grid-io section 3), read on the combined ranking.
5. If no view is admitted, the original's unsolved answer stands: `"chosen": "original"`, `"views": []`, all 8 views
   excluded (identity first), the rest of the result as without the keyword.

(Lens folds 2, H1, Dec 21: steps 4 and 5 are read per test. A test is answered by the product of the admitted views
whose own size rule gives their view of it a shape that maps back to the original's answer shape; with none, the
original's answer stands for that test. The block also lists `"off_shape"`, the admitted views a test's shape left out,
and `"rules"`, each view's size rule; section 3.4 and "Lens folds 2".)

`demo_solved` is True when the views answer (their product reproduces every demo: section 4a). `passes`, `stop`,
`start`, `kept` stay the original reader's: they describe the held-set loop's reader, which is what GD reads. `short`
is the answer's: 0 when the views answer (lens folds 2, L1). The frame count adds the views' distinct frames: every
percept the views read on the pool copy.

## 2. Why (research)

- ARC Prize 2025 technical report (arXiv 2601.10904, read in full by the research round): the central theme is the
  per-task "refinement loop", a candidate iterated under a feedback signal from the task's own demos. Here the candidate
  is the reader, the signal is "reproduces every demo cell", and the refinement step, taken only when the task as given
  does not fit, reads the task through its other symmetric copies.
- Franzen, Disselhoff and Hartmann 2025 (ICML, arXiv 2505.07859; research-owed-1221 Q6): score answers by a product of
  experts over D8 and colour-permuted views of the same task. Hinton 2002 (doi 10.1162/089976602760128018): a product of
  experts is the normalised product of the experts' probabilities, a sum of log-probabilities. TAKEN: views of the
  task's own demos, the exact map back, the summed log-probabilities. NOT TAKEN: their pretrained model fine-tuned on
  augmented ARC-like data (N-1; a dead end in ARC-RSI-exam.md section 3), colour permutations (section 3.3), sampled
  candidate search (the reader answers every cell; there is nothing to search).
- CompressARC (arXiv 2512.06104, full): one puzzle at a time, no pretraining, description length (MDL) as the objective,
  a network equivariant to rotation, flip, colour permutation and example order; the research reads "equivariance and
  MDL are what matter" (a U-Net fitted per task without those biases did far worse). TAKEN: the MDL order of section 5,
  and the product's exact equivariance over the square's symmetries (section 4b).
- HRM analysis (arcprize.org/blog/hrm-analysis, full): there, inference-time augmentation had limited impact and
  training-time augmentation mattered. Not hidden: the one reader per view here is test-time learning on each copy, and
  the product answers only where the task as given fails (section 5); the toy read reports the always-product row as an
  attribution row, so the HRM prediction can be read on this toy (it chooses nothing).
- ARC-RSI-exam.md: B1 (expand the task's own demos under D8 and colour permutations, map back, vote; "the augmentation
  group is fixed a priori ... disclose it as a pin"; keep only views consistent with the task); B3 ("Among candidates
  that reproduce every demo, keep the one with the smallest description ... 'select existing units first, grow only if
  needed'"; "Description-length weights are themselves pins; fix them on engine grounds"); T4(a) (pair each task's
  demos with another task's test).

## 3. Views: which, and why they are sound for this reader

3.1 The list: identity, rot90 (clockwise), rot180, rot270, flip_lr (columns reversed), flip_ud (rows reversed),
transpose, anti_transpose: the 8 symmetries of the square (the dihedral group of order 8), rotations then reflections,
fixed here. Ground, an engine property, nothing chosen: the frame reads a cell and its four neighbours, and the square's
8 symmetries are exactly the maps of the grid's lattice that carry every cell's four-neighbourhood onto a
four-neighbourhood. So every view of a grid is read by the same frame code with its four neighbour places permuted (and
OUTSIDE where the view's grid has no cell): no view brings anything outside the frame's reach into it, and the whole
group is taken, so none is left out by choice. The four views that exchange rows and columns (rot90, rot270, transpose,
anti_transpose) swap a non-square grid's height and width.

3.2 Sound without any symmetry in the rule (conjugation). View v is applied to the demo inputs, the demo outputs and
the test input, and v^-1 to the answer. If the task's rule is R, the view's demos are the task relabelled by v: they
teach the rule v R v^-1 (a rule that copies the left neighbour becomes, in the rot90 view, a rule that copies the
neighbour above), the view's reader is taught and read on that relabelled task alone, and v^-1 maps its answer to
v(test) back to R(test). So no view assumes R symmetric: a recolour is not colour-swap invariant and "copy the left
neighbour" is not rotation invariant, and neither needs to be. What differs between the views is only what the READER
does not treat symmetrically: the delta rule's row-major scan visits the same cells in another order; the reservoir's phi
of a frame with permuted places is not a permutation of phi but another random feature vector; the tie rules (lower
colour, row-major weakest cell). That is the "perspective" Franzen et al. exploit: one task, read by readers that err
differently.

3.3 Rejected, with reasons:
- One reader taught on all the views' demos at once (a union; "learning from augmented demos"). That reader must answer
  v's frames with R's colours, so R must be invariant under v, and the demos cannot establish it: a frame that recurs
  with two colours (`_refuted`'s test) is rare in a few demos, and a union reader that reproduces every view's demos
  shows nothing, since the reservoir arm's 1 + 64 + n features can fit tens to hundreds of demo cells outright. The
  stricter check (admit a view only if the reader taught on the original demos already reproduces the view's demos)
  admits a view only where the original reader already generalises to the view's mostly unseen frames: where the added
  demos teach least, and almost nowhere on the reservoir arm, whose few-shot reading is the open gap
  (grid-reading-DESIGN-1221.md section 7). Not built.
- Colour permutations. Sound in the per-view form (the same conjugation on colours, OUTSIDE fixed, the answer's colours
  relabelled back), not built: (a) the square's symmetries are a finite group the frame itself fixes and are taken
  whole; the colours have no such group short of all 10! (9! fixing 0) permutations, and any finite list of them, and its
  length, is a choice no engine property makes; (b) on the percept arm a colour view is an exact copy of the original
  reader (a permutation of the frame's symbol lines and of the ten outputs, to both of which the delta rule and the
  softmax are equivariant; the scan order is unchanged), so there it adds no perspective, only the tie rule's colour
  order; (c) the tie rule sends an untaught cell to colour 0, the one place a colour has a role in the reader, and a
  permutation that moves 0 changes what that default means after the map back. Owed, with a ground for a finite set.
- Answering from one single non-original view (the one with the fewest passes or the smallest norm): section 5.

3.4 The size rule per view: `size_rule(view's demos)`, unchanged code. Claimed (red V2): it is the original rule's map,
its integers exchanged on the four row-column views, and the view's answer shape, mapped back, is the original answer
shape. Why: the size step reads shapes only, and each rule's shape function commutes with the exchange; the choice
between scale_up and tile reads frame conflicts, both maps are carried onto the view's own blocks and offsets
(r // a, c // b and r mod h, c mod w commute with every view), and frames map one to one, so the same conflicts are
read. A view whose relabelled rule the map does not read (a transpose task in the rot90 view is an anti-transpose,
which no size rule reads; a corner crop under `constant`'s identity map moves to another corner; scale_down's top-left
cell becomes another corner of the block) gets a reader that fails its demos and is excluded by the check. The size
rules are not extended.

(Corrected by lens folds 2, H1, Dec 21: the claim above is size rule v2's, which read the contents only between
scale_up and tile. Under v3 (grid-size lens fold ruling 1: the first fitting rule whose map the demos do not refute)
every view still has the original's fitting rules, in the original's order, integers exchanged on the row-column views,
but the constant, transpose and scale_down maps are not carried onto themselves by every view (the corner examples
just given), so the demos can refute a map in one view and not in another, and a view can choose another rule of the
list. On the lens's fixture (9 demos, 4 x 4 -> 2 x 2, out[r][c] = in[2r + 1][2c + 1]) the task as given refutes both
constant 2x2 and scale_down 2x2 and reads the first, while the six views that carry the odd-odd cells onto even-even
ones choose scale_down 2x2. On a test of a demo input's shape every fitting rule gives that demo output's shape, so
the views agree with the original there; on another shape they can differ (6 x 6: 2 x 2 against 3 x 3) or refuse
(5 x 5). So the views' answer shape is not the original's in general: per test, only the admitted views whose shape,
mapped back, is the original's answer it, and the result keeps the original's `shape` and `size_rule`. V2 still holds
on its six fixtures; V8, V9 and V10 read the rest.)

## 4. The product of experts: two properties

The sum, per cell, of the admitted views' mapped-back log-softmax (float64, from the reader's float32 scores; summed in
list order). Claimed, each a red:

(a) It reproduces every demo. An admitted reader's argmax on each of its view's demo cells is the taught colour (that is
admission), and a sum of log-probability vectors that share an argmax has that argmax; a tie in the sum would need a tie
in every term, which the lower-colour rule breaks the same way in each. So `demo_solved` is True when the views answer.
(b) It is equivariant over the square's symmetries: answering g(task) gives g(answer to the task) for every symmetry g,
whichever views are admitted, because the views of g(task) are the views of the task re-indexed (view v of g(task) is
view v g of the task: the same grids, so the same reader, bit for bit) and admission is read on those same grids. The
original reader alone is not equivariant (scan order, phi). (Exact up to the summation order of the float64 sum.)

## 5. Smallest description first (the select)

Candidates that fit every demo: O, the original reader (the task as given), and A, the product over the admitted views.
Description length from the engine's own quantities, as B3 asks: a candidate's readers (ten new readout neurons each),
their passes and their weight norms, summed over its readers.

- The identity view is the task as given, and its reader is the one step 1 produced (fresh, or with `carry` selected or
  refined); it is never taught twice. When O fits, the identity view is admitted with O's reader, so every product over
  admitted views contains O's reader (the product over the identity alone IS O). Any description length additive over
  readers, with a positive cost per reader, per pass and per unit of norm, ranks O at or below every such product,
  WHATEVER the weights between readers, passes and norm.
  So no weight is fixed, because none is needed: O answers whenever it fits, and no view is taught (growing seven
  readers whose product can only lengthen the description is what "grow only if needed" refuses, P4d).
- When O does not fit, the product over the admitted views is the only candidate that fits; it answers if a view is
  admitted.
- A single admitted non-original view (one reader) would also be shorter than the product. It is not a candidate: it is
  the same task relabelled, so its passes and norm differ from another admitted view's only through what the reader does
  not treat symmetrically (section 3.2), and ranking the copies by them chooses on the reader's asymmetries; an order
  between passes and norm is itself a weight no engine property fixes. The product ranks none of them, and it is
  equivariant (4b), the property CompressARC builds into its network. Disclosed: a strict per-reader MDL would answer
  from one copy; the product over the copies is this design's one choice, stated here.

Cost of the select, disclosed: where O fits, O answers, so the product's equivariance is given up on those tasks; the
toy read reports the always-product row beside it (attribution, chooses nothing).

## 6. The held set (carry)

With `carry`, step 1 is GD's loop as built, on the original view only. Views are taught from zero, never from a held
reader, and never kept: (1) a view's reader solves a relabelled copy, not a task the brain met (GD keeps only readers of
tasks the brain solved, in the order met); (2) kept as a plain held reader it would be read by select on frames of the
original orientation, through the wrong relabelling; (3) never forget makes a wrong keep permanent, and seven readers a
task is grid-engine-route section 3's storage debt seven times over. So a task the views answer keeps nothing (its own
reader did not fit; the task stays open, P4d), exactly as without the keyword, and the held set evolves byte-identically
with and without `augment` (red M3). A product record (a composite held entry that select reads as a product) would be a
new record kind: owed.
(Review folds, Dec 21: with carry, the original's kept record stores the task's N-5 source stamp; the views keep
nothing, so they carry none. Carry with a stream other than "scored", or on the live home, is refused before any view
is taught (rb26 reads it with augment on and off). L3's child process has the 900 s timeout:
grid-held-rebind-DESIGN-1221.md, "Review folds (Dec 21, reviewer D + exam ruling)", D4 and E1-E2.)

## 7. Leak guard (ARC-RSI-exam T4)

Every answer and everything kept is a function of the demos and test inputs the call is given, in the order given:
- L1 truth-blind: a carried sequence scored by `reasoning/arc_bench.score_task` with a solver over
  `Brain.answer_grid_task(carry=True, augment=True)`, rerun with every test output scrambled and rerun with the tasks'
  test outputs permuted among them: every answer and the held record byte-identical, while the scores differ (the scorer
  did read other truths). Positive control, in the same red: a planted runner that hands each scored truth to the next
  task as an extra demo (hindsight with the test outputs, the leak B7 forbids) changes them.
- L2 per test: the answer to test i is the same asked alone, beside the other tests, or in reversed order.
- L3 demo swap, no cross-task state (carry off): after a brain has answered a sequence, task A's demos with task B's test
  input give byte-for-byte the answer a fresh brain gives that pair, and the answer the same brain gave it before the
  sequence; the answer follows A's rule, not B's truth.
- L4 what is kept depends on the demos only: with carry, A's demos with B's test keep the record A's demos with A's test
  keep.

## 8. Fixed before any data

| value | source |
|---|---|
| the 8 views, rotations then reflections | the square's symmetry group, fixed by the frame's four-neighbourhood (3.1); listing order |
| one reader per view, from zero; exact map back | conjugation (3.2); a view is no task the brain met (6) |
| admission = reproduces every view demo cell | the brain's existing select / keep predicate |
| product = summed log-softmax; attempt rules | Hinton 2002; Franzen et al. 2025; grid-io section 3's attempt rules |
| O before the product; no view taught when O fits | the subset argument (5), invariant to any positive weights |
| the product over all admitted views, not one view | section 5 (the one choice, stated) |
| nothing kept from the views | section 6 |
| no colour views, no union reader | 3.3 |
| the toy protocol | section 10: read once, after the reds and the build; it chooses nothing |

No value was chosen on ARC or ladder tasks; the toy fixtures in the reds only test that the code does what it says.

## 9. Reds (tests/test_grid_augment.py)

- V1 the list: each view undone by its inverse; the 8 views of an asymmetric 2 x 3 grid are 8 distinct grids; rot90 is
  clockwise; the four row-column views swap the shape.
- V2 the size rule per view (3.4): on a fixture for each of same, constant, transpose, scale_up, tile, scale_down, every
  view's rule has the original's map, integers exchanged on the row-column views, and its answer shape maps back to the
  original's; the readers the views are taught through carry those rules. (Lens folds 2, H1: so on these fixtures,
  not in general under size rule v3; V8-V10.)
- V3 exact map back: a planted copy reader (no learning) answers each view of a test input; mapped back, every view, and
  the product of all eight, gives the test input itself.
- V4 the product's rules (synthetic log-probabilities): a product, not a mixture (a confident lone expert loses to two
  that agree); attempt 2 from the combined ranking (the combined weakest cell, not any one expert's); one expert ranks as
  `answer` ranks the same reader.
- V5 admission: on a bottom-right crop (the identity map reads the top-left: every original frame is background, the
  targets differ, so no reader fits), exactly rot180 and anti_transpose are admitted (they carry the block to the
  top-left, where the reader copies the cell) on both arms; the other six are excluded, identity first. (Lens folds 2,
  L2: and on the frame arm.)
- V6 views invent nothing the frame lacks: grid-io R3's bottleneck (one frame, two colours) is a contradiction in every
  view (frames map one to one), so every view is excluded and the answer is the one without the keyword.
- V7 equivariance (4b): the product over the 8 views, on a task and its rot90 / flip_lr copies, gives the copied
  answer; the original reader's answer is not so carried on the same fixture (the red is not vacuous).
- M1 smallest first: a task the original fits gives the result without the keyword, key for key, plus the "original"
  block, and reads no extra frame (no view taught).
- M2 the views answer when the original fails: the crop is answered by the views (`chosen` "views", `demo_solved` True,
  `short` 0, `stop` the original's "conflict", attempt 1 the truth); without the keyword the answer is wrong and
  unsolved; the product reproduces every demo (4a). (Lens folds 2, L1: r0 said `stop` "plateau", the stop before the
  conflict fold; the crop's demos refute constant's map, so the original's stop is "conflict", its reader taught to the
  plateau since lens folds 2 M1. `short` added. The frame arm added, L2.)
- V8-V10 (lens folds 2, H1) a view's own size rule per test: section "Lens folds 2".
- M3 the held set: a carried sequence (solved tasks, the crop, the bottleneck) leaves the held record byte-identical with
  and without `augment`; the crop keeps nothing.
- M4 determinism: the same task twice, bit for bit.
- L1-L4 (section 7).
- B1 the Brain: the keyword reaches the views; the live reservoir's fingerprint, count, ticks and carriers unchanged; the
  grid percept count includes the views' frames; the default call is unchanged.
- Self-check (`python -m snn_data_lake.readout.grid_answer`): one computed verdict, the crop answered by the views.

## 10. Toy read protocol (labelled toy, one pool seed; read once after the build; a report that chooses nothing)

- Toy A, grid-reading-DESIGN-1221's toy reused: rules recolour (v+3 mod 10), identity, left neighbour (column 0 kept);
  10 tasks a rule, task t = 5 demos and 20 test grids, 3 x 3, colours from `random.Random(t)`; pool `make_reservoir(0)`
  deep-copied per task; arms reservoir and percept. Rows: augment off; augment on (as built); attribution: the product
  over the admitted views of all 8 views, always (O among them where it fits), computed by the same functions. Read:
  test cells right (of 1800), exact test grids (of 200), demos solved (of 10), tasks the views answered, admitted views.
- Toy B, a task the identity map cannot read: the bottom-right 2 x 2 crop of a 4 x 4 grid, background 0, block colours
  uniform 1-9 from `random.Random(t)`; 10 tasks, 4 demos and 10 test grids each; same arms and rows.
- Toy C, the shuffle control (T4(a)): Toy A's task t with rule X's demos and rule Y's test grids (X != Y), reservoir arm,
  augment on, scored against Y's truths, beside the matched rows.
- (Lens folds 2, L2, Dec 21: Toys A and B also read the frame arm, the reservoir arm's matched control, and print
  reservoir minus frame per row; with views, the reservoir's own share.)

## 11. What it does not do (owed)

1. Colour views and the union reader (3.3). 2. A product record in the held set, or select over products (6).
3. The research's outer loop (B2: the brain's own output fed back for K passes) and the product as attempt 2 beside the
original's attempt 1 (it would compute the views where O fits, and change R10's attempt-2 contract). 4. Views on
select: a held reader is selected only on the task's own orientation. 5. Example-order permutations (CompressARC's
fourth symmetry): the delta rule's demo order matters, but no finite set of orders is fixed by an engine property beyond
the given one. 6. The reservoir arm's few-shot gap is untouched where the original fits.

## 12. As built (2026-12-21, branch grid-d-aug-1221 on 726a971d; r0 committed as cccbfb49 before reds, build, toy)

Built as sections 1-7 say. `readout/grid_answer.py`: `answer_grid_task(..., augment=False)` gains a docstring
paragraph (inserted lines) and, as its first statement, the hand-off to `_answer_with_views`; `main()` prints a second
verdict ("a crop the identity map cannot read answered by ['rot180', 'anti_transpose']"); no other existing line
changed. New, after `answer_grid_task`: `VIEWS` (name, map; section 3.1's order), `_INVERSE`, `_view` / `_unview`,
`_view_readers` (a fresh reader a view, the view's size rule from `size_rule`, taught by `teach`), `_log_probs`,
`_combine` (the float64 sum, section 1's attempt rules on the combined ranking), `_poe`, `_answer_with_views`
(sections 1 and 5), `_views_self_check`. `engine/brain.py`: `Brain.answer_grid_task(..., augment=False)`, a docstring
sentence (inserted lines) and the keyword passed on its one call. The frame count adds the views' own distinct frames
(their own cache: a frame the original and a view both read is counted in each, as the pool was driven by it in each).

Three deviations from section 9, all in the fixtures:
1. The crop fixture (V5, M2-M4, L1-L3, B1, the self-check) has 9 demos, block colours a Latin square (demo k's block
   (k + j) mod 9 + 1, j = 0..3), test block (8, 3, 6, 1). With 4 demos (the first draft) the admitted readers fit
   their demos at pass 1 leaning on the position lines and answered the last demo's colours: the readers' few-shot
   reading, not the views'. Toy B kept its 4 demos (fixed in section 10 before the read).
2. M2 asserts the exact test answer on the percept arm only, and B1 (the Brain, reservoir arm) not at all: the
   reservoir arm still misses the unseen block (grid-reading section 7's gap). There M2 asserts the answer is the
   admitted readers' product (`_poe`) and that the product reproduces every demo (4a).
3. L1 scores the crop on one of its own demo inputs, so the views answer it exactly (4a) and the base scores carry a
   True that scrambled truths must move.

Reds: `tests/test_grid_augment.py` 28 (V1 1, V2 6, V3 1, V4 3, V5 2, V6 2, V7 1, M1 2, M2 2, M3 1, M4 1, L1 1, L2 2,
L3 1, L4 1, B1 1; L3 in a child process, `NORD_HOME` a tmp dir, `SNDL_LIVE_HOME_GUARD=1`), all red before the build
(no `VIEWS`, no keyword). M4, L2, L3 and L4 are guards in substance: a build that ignored the keyword would keep
them; each went red on a plant below. The five existing grid files (test_grid_answer, _engine_route, _reading, _size,
_held_rebind; 91) pass unedited beside them: 119 passed; test_sleep_fault_report 21 passed.

Planted faults (each alone in the built file; the augment file and the module self-check run; files restored, sha256
checked):

| plant | caught by |
|---|---|
| P1 each view undone by itself | V1, V3, V7 (self-check green: its two views are their own inverses) |
| P2 views admitted without reproducing their demos | L1, M2 x2, M3, V5 x2, V6 x2, self-check |
| P3 the original's size rule used in every view | V2 (constant, scale_down, scale_up, tile) |
| P4 a mixture (summed probabilities) for the product | V4 product-not-mixture, V4 attempt two |
| P5 attempt 2 from the first expert's ranking | V4 attempt two |
| P6 views taught although the original fits | M1 x2, M3 |
| P7 views never taught | B1, L1, M2 x2, M3, V5 x2, V6 x2, self-check |
| P8 the admitted views' readers kept in the held set | M3 |
| P9 answers memoised by test input (cross-task state) | B1, L1, L2 crop, L3, M3, M4; M1, M2, V6 reservoir arm |
| P10 the views' readers keep learning from test to test | L2 crop, M2 x2 |
| P11 the identity view taught again from zero | V5 x2, V6 x2 |
| P12 no map back (summed in view coordinates) | L1, M2 x2, V3, V7, self-check |
| P13 `demo_solved` left False when the views answer | B1, M2 x2, self-check |
| P14 the Brain drops the keyword | B1, L1 |
| P15 test inputs, labelled by a first answer, kept as demos | L4, L1, L2 x2, M1 x2, M2 x2, M3, V6 x2, self-check |

P15 (B2's outer loop wired into keep) was planted after the others, for L4, the one red none of them had moved.

Gates (all green): ruff check, ruff format --check src tests tools, gradient_claim_gate, dormancy_gate,
import_manifest (`--assert`), p4c_ratchet, red_reachability, doc_command_guard (`--assert`), citation_guard, the
module self-check.

Toy read (`grid-augment-1221/RESULTS.md`; labelled toy, one pool seed, read once after the build; it chose nothing).
Test cells, exact grids of 200 (Toy B: of 100), demos solved of 10:

| toy, arm | off | on (as built) | product, always (attribution) |
|---|---|---|---|
| A recolour (= identity), reservoir | 0.605, 6, 8 | 0.599, 5, 9 (views answered 1) | 0.618, 5, 9 |
| A recolour, percept | 0.754, 18, 10 | the same (no view taught) | 0.755, 18, 10 |
| A left neighbour, reservoir / percept | 0.394, 1 / 0.467, 0 | the same | 0.401, 0 / 0.467, 0 |
| B crop, reservoir | 0.113, 0, 0 | 0.343, 2, 10 (views 10) | the same as on |
| B crop, percept | 0.120, 0, 0 | 0.388, 2, 10 (views 10) | the same as on |

(Lens folds 2, Dec 21: the Toy B "off" rows were read before the conflict stop existed, with the crop's original reader
taught to the plateau; on the merged code (21d8ed41) that reader stopped on the conflict untaught and they read 0.000;
since lens folds 2 M1 it is taught again, and the re-read gives every row of this table back: `RESULTS.md`, "Lens
folds 2 re-read".)

Off reproduces grid-reading-1221's after rows exactly. The views fix the crop's demo fit on both arms but its test
grids only twice in 100 (4 demos: deviation 1's position lines); where the original fits the build changes nothing,
and the always-product moves cells by +0.000 to +0.013 with no exact grid gained. Toy C (shuffle): cells 0.036 to
0.257 and 0 exact against matched 0.394 to 0.599 and 1 to 5; the answers follow the demos given.

Open (for the owner or the next design; not built):
1. Original first or always the product: section 5's select gives up the product's equivariance wherever the
   original fits. The toy's attribution row gives no reason either way (and chose nothing); the owner's call.
2. A strict per-reader MDL would answer from one view; the product over the copies is the stated choice (section 5).
3. "Reproduces every demo" admits copies that read the test no better than the original (Toy A's one reservoir task:
   0.605 -> 0.599 overall). Admission is the brain's solved predicate; grid-reading's open question 2 (a margin
   predicate) would change it, and admission with it.
4. Owed (section 11): colour views with a ground for a finite set, the union reader, a product record in the held
   set, views on select, example-order views, the outer loop.
5. `tools/arc_score.py` and every existing caller keep the default (off); a scored run with `augment=True` must say
   so, and whether a CLEAN score should ever use it is the owner's call.

## Lens folds 2 (Dec 21)

A reviewer lens read the merged views build (`VIEWS`, `_view_readers`, `_answer_with_views`, `_poe`, `_out_shape`) with
the Dec 21 lens folds (conflict stop, size rule v3, rebind select-first) and confirmed it with changes; all are folded
on branch grid-e-fold2-1221 (from 21d8ed41). The ones that belong to this design (sections 1, 3.4, 9, 10 and 12
corrected in place, marked):

- H1, a view's own size rule. Under size rule v3 a view can choose another rule than the task as given (3.4, as
  corrected), and the merged build crashed or answered the wrong shape. On the lens's fixture (9 Latin-square demos,
  4 x 4 -> 2 x 2, out[r][c] = in[2r + 1][2c + 1]; the task reads constant 2x2, six views scale_down 2x2) a 5 x 5 test
  raised a TypeError (scale_down gives it no shape: `_out_shape` None inside `_poe`) and a 6 x 6 one was answered
  3 x 3 under `shape` (2, 2); where the admitted views mixed constant and scale_down (the lens's probe2 fixture) a
  6 x 6 test raised a ValueError in the sum. Fold, per test (`_same_shape`): each admitted view's shape is `answer_shape`
  of its view of the test under its own rule, inside the refusal guard; only views whose shape, mapped back by v^-1,
  equals the result's shape (the original's) answer the test; with none, the original's answer stands for it
  (`chosen` "original", the result byte for byte the one without views but its block). The result keeps the
  original's `shape` and `size_rule`; the block lists each view's rule (`"rules"`, the identity's first: the
  original's) and the admitted views the test's shape left out (`"off_shape"`), so where views were taught the names
  in views, excluded and off_shape are the 8 views, each once. Not taken: a view's shape for the result, or a vote
  among the views' shapes; the task's own rule is the smallest description (section 5), and a vote is a weight on the
  views no engine property fixes.
- L1, which `short` a views answer reports: the product's own, 0 (the admitted views reproduce their demos, 4a). In
  one line: `short` and `demo_solved` both describe the answer, so `short` is 0 exactly when the answer reproduces
  every demo, on every path, while `stop` and `passes` already say how the original reader's teach ended (a second
  name for its count would add a key that says less than they do). Section 9's M2 text is corrected (it said `stop`
  "plateau", the stop before the conflict fold).
- L2, the frame arm. The reds' arms are percept, reservoir and frame (V5, V6, V8-V10, M1, M2). On the crop the frame
  arm admits rot180 and anti_transpose as the other two arms do, and misses the unseen test block as the reservoir arm
  does (M2 asserts the exact answer on the percept arm only, as before). The toy read gains the frame rows and prints
  reservoir minus frame (section 10).
- M1 here (the fold is grid-reading's lens folds 2): a refuted task's reader is taught to the plateau again, its stop
  still "conflict". The crop's original reader, untaught on the merged code, is taught again, so the Toy B "off" rows
  read again as first read (table in section 12; re-read below). A view refuted in its own frame is taught to the
  plateau too and stays excluded (admission reads "solved").

Reds (`tests/test_grid_augment.py`, 41: 28 before; V5, V6, M1 and M2 gain the frame arm, V8-V10 are new, 3 arms each):

- V8 the lens's fixture: the task's rule constant 2x2, both fitting maps refuted; "rules" names scale_down 2x2 for
  rot90, rot180, rot270, flip_lr, flip_ud and anti_transpose, constant 2x2 for identity and transpose; the 4 x 4 test
  is answered by the six (2 x 2, demos reproduced, `short` 0; the truth on the percept arm); the 5 x 5 and 6 x 6
  tests by the original, byte for byte the answer without views, the six in "off_shape".
- V9 the probe2 fixture (the Latin square's colours at (2, 0), (1, 2), (3, 0), (2, 3), answered 2 x 2): rot90 and
  flip_ud read constant 2x2, rot180 and anti_transpose scale_down 2x2; all four answer a 4 x 4 test; on a 6 x 6 one
  the two constant views alone answer, the answer `_poe` over them at 2 x 2, the other two in "off_shape".
- V10 the map back (added for plant H1c, which no other red saw): a 4 x 5 grid's bottom-right 2 x 3 crop; the
  anti_transpose view reads constant 3x2 and answers its view 3 x 2, which maps back to the original's 2 x 3, so it
  answers beside rot180.
- V5, V6, M1 assert the block's new keys; M2 asserts `short` (0 with views, > 0 without) and the original's
  "conflict" stop with passes > 0.
- On the merged code's `grid_answer.py` (these tests, 21d8ed41's module) V5, V6, V8, V9, V10, M1 and M2 fail on every
  arm (TypeError and ValueError on V8 and V9 as the lens found; missing keys and `short` elsewhere).

Plants (each applied alone, in memory, to the folded module; the five grid test files run without the slow lake
reds; the module self-check run; every plant turned at least one red red):

| plant | red(s) |
|---|---|
| H1a no shape filter: every admitted view answers every test | V8 x3, V9 x3 |
| H1b no refusal guard around a view's shape | V8 x3 |
| H1c a view's shape compared unmapped (no v^-1) | V10 x3 (green on every red before V10) |
| H1d each view's rule not listed | V5 x3, V6 x3, V8 x3, V9 x3, V10 x3 |
| L1 a views answer keeps the original's `short` | M2 x3, V8 x3, V9 x3 |
| L2 the views read the percept arm when asked for the frame arm | V9 frame, M2 frame |
| M1 the conflict stop leaves the reader untaught (the merged behaviour) | M2 x3, and grid-reading's reds |

The module self-check (the crop answered by the views) stayed green under every H1 and L plant: its tests share the
demos' shape and it reads no `short` or block keys; the reds above carry those.

Toy re-read (`grid-augment-1221/RESULTS.md`, "Lens folds 2 re-read"; labelled toy, one pool seed, read once after the
build; it chose nothing). Every reservoir, percept and Toy C row equals the first read; the frame rows are new. Test
cells, exact grids of 200 (Toy B: of 100), demos solved of 10:

| toy, arm | off | on | product, always (attribution) |
|---|---|---|---|
| A recolour (= identity), frame | 0.676, 7, 8 | the same (no view admitted) | 0.678, 7, 8 |
| A left neighbour, frame | 0.434, 0, 8 | 0.437, 0, 10 (views 2) | 0.447, 0, 10 |
| B crop, frame | 0.122, 0, 0 | 0.305, 2, 7 (views 7) | the same as on |
| reservoir minus frame, A recolour | -0.071, -1 | -0.077, -2 | -0.060, -2 |
| reservoir minus frame, A left neighbour | -0.040, +1 | -0.043, +1 | -0.046, 0 |
| reservoir minus frame, B crop | -0.010, 0 | +0.038, 0 | +0.038, 0 |

Read plainly: with views, the reservoir's own share is still negative on Toy A and +0.038 of test cells with no exact
grid on the crop; one pool seed, toy tasks.

Run on the folded branch: the seven `tests/test_grid_*.py` files 162 passed (the slow lake reds included), with
`test_sleep_fault_report`, `test_ci1_store_audit` and `test_instrument_guard` 216; every gate of the brief green
(the shape filter is named `_same_shape`: gradient_claim_gate reads a function whose name holds a learn verb, as
`_fitting` did, as a learning rule).

Not folded: nothing. Named limit: V8-V10 read square and non-square crops whose tests the views answer through
constant and scale_down; a view whose rule is tile or scale_up beside the original's other rule is covered by the same
code path, not by its own fixture.

## Removed, 2027-01-02 (reviewers A and B, 2027-01-01)

The views and their `augment` keyword are out of the code. They went because nothing used them, not because they
failed: no written design had a caller, and the A0/A1 exam plan keeps them off on every read. What the one toy read
showed stays as it was (section 12; one pool seed). On the crop, tasks with every demo solved went from 0 to 10 of 10,
exact grids from 0 to 2 of 100 and right test cells from 0.113 to 0.343 on the reservoir arm; on the frame arm, which
has no reservoir, test cells went from 0.122 to 0.305, so most of the gain is not the reservoir's. Elsewhere the gain
was none or small. Answers without the keyword are the same to the bit. Reds L1 to L4 stay, without the keyword, in
`tests/test_grid_engine_route.py`: they guard every answer. To take the views back, or to rerun the toy read: commit
9b4c304701a9016f3e3ffc2b858b5857ec2cb8c3, the last one that holds them.
