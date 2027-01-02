# A vote of the held readers and the task's own reader: Hedge weights from this task's demos, report only -- DESIGN r0, 2026-12-21

Not a pre-registration: this file is a design; it registers no run, seed or counted read. The A-level reads are pre-registered by the exam thread's prereg on PR 106.

Owner request (Luan, 2026-12-21 06:19Z, relayed in the build brief BRIEF-1221): build the owed items and the /webgrab
research suggestions, all versions. Standing words this serves (Dec 6): "The brain should be able to combine the
knowledge from previously solved problems to solve a new one entirely"; "the brain should be able to pick the neuron
sets that would help solve a new problem set, if the problem cannot be solved with existing neurons then it will grow
more neurons to do so". Standing rules: nothing is chosen by fitting ARC or ARC-shaped task scores (N-2); never forget
(P4b): a held reader is never moved or deleted.

Closes, as a read only, GD's owed item 1 (grid-engine-route-DESIGN-1215.md section 6: "Composition of held readers'
answers (a vote, rung C's C1 gate)"). That design's section 1 kept the warm start and owed the vote: "A vote across
readers is composition of answers (G10 rung C's C1); it is owed here as a later step (section 6) because its gate is
rung C's, not this row's." So this row builds the vote BESIDE the scored path and never in it: the attempts the brain
answers with are unchanged, bit for bit; whether a vote may ever answer is rung C's gate. Research:
`/mnt/project-files/grid-io/research-owed-1221.md` Q6; `/mnt/project-files/research-1221/G3-G10-growth-selection.md`
B1 (SupSup's select-or-allocate).

Scope: `readout/grid_answer.py` (new functions after the views; one keyword `vote=False` on `answer_grid_task`, passed
through the views' hand-off) and `Brain.answer_grid_task` (the same keyword, passed on). Builder F changes the solved
predicate and the plateau signal in parallel; this row reads the predicate through `_reproduced` and touches neither.

## 1. What

`answer_grid_task(pool, demos, tests, ..., vote=False)`; on the Brain `answer_grid_task(..., vote=True)`. With the
keyword on, after the task is answered exactly as without it, every answered result gains a `"vote"` block:

1. CANDIDATES, each once, in a fixed order: the held readers `HeldSet.bound(binding, width)` lists (bound to this
   binding, read at this binding's width, superseded marks honoured: the rebind design's rule), in index order, less
   the reader this task itself kept; then the task's own reader, labelled "own", unless it is a held reader (a select
   hit: its own reader IS "held i", already listed). With no held set (carry off, or an arm that holds none) the own
   reader is the only candidate.
2. COUNTS. For each candidate, m = the demo cells of THIS task it does not reproduce: `_reproduced` on the task's demo
   rows read through the task's size rule (the brain's own check, the one select, keep and the views' admission read).
3. WEIGHTS. w = exp(-rate * m), normalised to sum 1, rate = sqrt(8 ln N / T), N candidates, T demo cells (section 3).
4. THE VOTE, per test (and per demo, for the check): in every cell each candidate casts its weight for its colour (the
   argmax of its `_log_probs`, ties to the lower colour, as `_reproduced` reads it); the per-cell weight shares are
   ranked by `_combine`, the attempt rules every answer uses: attempt 1 = the colour with the most weight behind it
   (a tie to the lower colour), confidence = that share, attempt 2 = attempt 1 with its least-confident cell (the
   most contested; row-major on ties) set to the colour with the next most weight.
5. REPORT. `{"attempts", "confidence", "readers": {label: {"short": m, "weight": w}}, "rate", "demo_solved", "short",
   "differs"}`: `short` = the demo cells the vote's attempt 1 does not reproduce (the brain's own check, read on the
   vote), `demo_solved` = short is 0, `differs` = per attempt, whether the vote's differs from the answer's.

Never keeps anything, never appends a use record, never moves a held reader (it decodes them from their bytes, as
select does), and reads no frame the answer did not read (every frame it reads is in the call's cache: the demo frames
from the teach or select, the test frames from the answer), so the frame count is unchanged. With `augment` the vote
is read the same way and `differs` is taken against the answer the result ends with (the views' product where it
answered).

## 2. Why (research)

- Weighted majority and Hedge (research Q6, "weight each expert by beta^(mistakes on demos), then take a weighted
  vote"): Littlestone & Warmuth 1994 (doi 10.1006/inco.1994.1009), the weighted majority vote of experts whose weights
  shrink geometrically with their mistakes; Freund & Schapire 1997 (doi 10.1006/jcss.1997.1504), Hedge, the same
  update with exponential weights as a distribution over the experts. Here the experts are the candidates, a round is
  a demo cell and a mistake is a demo cell the candidate does not reproduce.
- The rate from the bound: Cesa-Bianchi & Lugosi 2006 (Prediction, Learning, and Games, doi
  10.1017/CBO9780511546921), Theorem 2.2: for a loss convex in the forecast with values in [0, 1], the exponentially
  weighted average forecaster with rate eta has regret against the best of N experts over n rounds at most
  ln N / eta + n eta / 8; the rate that makes the bound least is eta = sqrt(8 ln N / n), where it is
  sqrt((n / 2) ln N). (Chernov, arXiv 1011.5668, restates the bound with time-varying rates; with a constant rate it
  is Theorem 2.2's.) Section 3.2 says why the theorem applies to this vote exactly.
- Bayesian model averaging (research Q6; Hoeting, Madigan, Raftery & Volinsky 1999, doi 10.1214/ss/1009212519):
  weights proportional to p(demos | reader) x prior. Read and not taken: section 3.3.
- Product of experts (Hinton 2002, doi 10.1162/089976602760128018; the views' combiner, grid-augment section 4): a
  product is the AND of experts, every one of which must agree; right for the views, every admitted one of which fits
  the task (augment 4a); not for candidates most of which are readers of other tasks. Not taken: section 3.3.
- Select-or-allocate (SupSup, Wortsman et al. 2020, arXiv 2006.14769, sections 3.3-3.4; research G3-G10 B1): stored
  solutions are fixed, never written; a new task reads their outputs to pick one, and allocates a new one when none is
  confident. GD's scored path is this rule's hard form (select a held reader that reproduces every demo cell, else grow
  a reader); the vote is the soft read beside it: a distribution over the stored readers and the grown one, from the
  same demo check. It picks nothing and allocates nothing.
- Mixture of experts with a gate (Jacobs, Jordan, Nowlan & Hinton 1991, doi 10.1162/neco.1991.3.1.79; research Q6:
  "needs more data, so use it later"): weights that depend on the cell. Not built (section 6): the vote's weights are
  per candidate.

## 3. Choices and their grounds (all fixed here, before any run; none read off a task score)

3.1 The candidates. Every held reader the brain could select on this task is a candidate, and nothing else held: the
`bound` list is select's own list (unbound records, records of another width and superseded records are left out
there, so here). The own reader is the reader the task grew (fresh, or refined from a held reader; the brief: "Also
include, as candidates, the task's own new reader"). A select hit grows nothing: its reader is a held one, listed
once, so no reader votes twice. A reader this task kept is its own reader: listed once, as "own". A carry-off call
(the CLEAN read: a brain carrying nothing from earlier tasks, grid-engine-route section 4) reads no held reader, so
its vote has the own reader alone, even when the Brain holds a set.

3.2 Counts, weights, rate, vote: one forecaster. Read the T demo cells as rounds (in any order: the weights read only
each candidate's count, so the scan order cannot matter, red R11's property) and each candidate as an expert whose
forecast in a cell is the one-hot vector of its colour. The vote's forecast is the vector of weight shares (the
weighted average of those one-hot vectors), and the loss l(q, y) = 1 - q(y) is linear in q, so convex, with values in
[0, 1]; an expert's loss in a cell is exactly 1 when it does not reproduce the cell. That is Theorem 2.2's setting
exactly, so the regret of the shares against the best candidate over the demo cells is at most ln N / rate + T rate / 8,
least at rate = sqrt(8 ln N / T). The test cells are the rounds after the demos; their colours never arrive, so the
weights stay those after the demo cells. The rate is a function of N and T only: no constant is chosen. Read on its
scale: weights compare counts in units of sqrt(T / (8 ln N)), so a difference of a cell or two among hundreds barely
moves a weight and a difference of many such units removes a candidate. N = 1 gives rate 0 and weight 1.

3.3 Colours only, never the softmax. The weights and the vote read each candidate's colour, the one thing the brain's
check reads. Its softmax would add how sharp a reader is, and sharpness here is not fit: the teach stops at the first
pass that reproduces every demo cell (grid-io section 3), so a fresh reader that fits is as flat as one pass leaves it,
while a held reader refined over many passes or tasks can be sharp and wrong. So:
- the likelihood weights of BMA (product over the demo cells of each reader's probability of the taught colour) would
  rank readers by sharpness as much as by fit, and do not give a reader that reproduces every demo cell the top weight
  (a sharper reader that misses one cell can out-score it); and summed over a hundred cells, per-cell log-probability
  gaps of a half make weight ratios near e^-50: the posterior selects one reader, it does not combine;
- a pool of the candidates' probabilities (a mixture, or the weighted product) lets a low-weight sharp reader outvote
  a high-weight flat one in a cell, so weight would not decide;
- with colours only, a candidate that reproduces every demo cell has the top weight (its count is 0, the least); and
  one that holds more than half the weight decides every cell, so then the vote reproduces the demos (its colour has
  more than half the weight in every demo cell). Any rescaling of a reader's scores that keeps its colours leaves the
  vote unchanged.

3.4 `_combine` ranks the shares (P2: one combiner and one set of attempt rules for every answer). It is handed the
log of the shares, so its confidence is the share behind attempt 1 and its attempt 2 moves the cell the candidates
contest most. Disclosed: where no cell is contested (one candidate, or all agree everywhere), attempt 2 moves the
first cell to the lowest colour no candidate voted for, a rule with no opinion behind it; so a vote of one reader
equals that reader's attempt 1, not its attempt 2 (`answer` reads the reader's softmax for attempt 2). `differs` is
reported per attempt for this reason.

3.5 The vote's own check reads its attempt 1 on every demo input through the task's size rule, cell by cell against
the demo output: the brain's check, applied to the vote. It is reported, never acted on.

3.6 In-sample counts, disclosed. The own reader was taught on these very demo cells, so its count is in-sample (0
whenever it solved), while a held reader's is out of sample unless its own task shared demos. Select and keep read the
same in-sample count, so the vote reads what the loop reads. A leave-one-demo-out count for the own reader (research
Q6's Hedge row: "demo errors from leave-one-out give the weights") is owed (section 6): it costs a refit per demo.

## 4. Fixed before any data

| value | source |
|---|---|
| candidates: `bound`'s list in index order, less the task's kept reader; then "own" unless a select hit | select's own list (3.1); P4b |
| carry off: the own reader alone | the CLEAN read carries nothing (3.1) |
| count = demo cells not reproduced (`_reproduced`) through the task's size rule | the brain's own check |
| weight exp(-rate m), normalised | weighted majority / Hedge (LW 1994, FS 1997) |
| rate = sqrt(8 ln N / T) | the least bound, Cesa-Bianchi & Lugosi 2006 Theorem 2.2 (3.2) |
| the vote: weight shares of the candidates' colours, ranked by `_combine` | the forecaster of 3.2; P2 (3.4) |
| colours only, no softmax in weights or vote | 3.3 |
| `short` / `demo_solved`: the vote's attempt 1 on the demos; `differs` per attempt | 3.5, 3.4 |
| report only: scored keys unchanged, nothing kept, nothing moved | GD section 1 (rung C's gate) |
| the toy protocol | section 7: read once, after the reds and the build; it chooses nothing |

No value was chosen on ARC or ladder tasks; the reds' fixtures only test that the code does what it says.

## 5. Reds (tests/test_grid_vote.py)

- W1 vote off is the answer as built: on a carried sequence (a solve, a select hit, a refine, the grid-io R3
  bottleneck, a task whose every test is refused), every result with the keyword on, its block removed, equals the
  result with it off byte for byte, and the frame counts are equal; the results with it off carry no block; with it off
  no vote code runs (its entry point patched to raise).
- W2 never keeps, never moves: after that sequence the held record (readers, uses, marks, logs, next index) is byte
  for byte the record without the keyword, and after every step every earlier record's sha256 is unchanged.
- W3 the weights read this task's demos only: the same demos on copies of one held set with another test input give
  the same readers, weights, rate and demo check; a carried sequence rerun with every test truth scrambled gives the
  same results (the truths never reach the call); positive control: another task's demos give other weights.
- W4 a held reader that fits the demos gets the top weight: a select hit on a later reader (held 1 reproduces every demo
  cell, held 0 does not): held 1's weight is the largest and above held 0's; a task whose own reader solved and whose
  held readers miss cells: "own" has the largest weight.
- W5 unbound and superseded readers are no candidates: a held set with a reader on another binding, one of another
  width and one marked superseded: the labels are exactly `bound`'s list (and "own"); with the superseding reader
  refused at restore, the marked one is a candidate again.
- W6 determinism: the carried sequence twice gives byte-identical results.
- W7 the vote of one: with no held set, on the reservoir, frame and percept arms, the readers are {"own": short = the
  answer's short, weight 1.0}, rate 0.0, attempt 1 is the answer's attempt 1, `differs[0]` False, `short` and
  `demo_solved` the answer's.
- W8 each reader once: a select hit lists no "own"; a solved, kept own reader is "own" and not also "held k".
- W9 the arithmetic: rate = sqrt(8 ln N / T); weights = exp(-rate (m - min m)), normalised; attempts and confidence
  equal the shares computed in the test from each candidate's argmax colours; the demo check equals a count in the test;
  a candidate that fits with more than half the weight makes the vote reproduce the demos.
- W10 the Brain: carry on, the block lists held readers and "own", the held set is byte-identical to a twin brain's
  without the keyword, the live reservoir is untouched; carry off, the vote lists "own" alone though the brain holds a
  set.
- W11 with views: on the crop (grid-augment's fixture: its own reader cannot fit, the views answer), `differs` is taken
  against the views' answer.
- Plants: at least one per red, each applied alone, recorded in section 8.

## 6. What it does not do (owed)

1. Answer with the vote: the scored attempts are the loop's; rung C's gate decides whether a vote may answer.
2. Compose by region: the weights are per candidate, so a task whose rule is one held reader's on some cells and
   another's elsewhere is composed only where the candidates' colours happen to split that way; weights per cell are a
   gate (Jacobs et al. 1991), owed with the data a gate needs.
3. Likelihood (BMA) weights, a pool of probabilities, the weighted product: section 3.3, not built.
4. A leave-one-demo-out count for the own reader (3.6).
5. Views of held readers, or the views' readers as candidates; a vote record or use record in the held set.
6. Readers on other bindings: unbound readers are rebound first (grid-held-rebind), then they are candidates.
7. Cost, named: N candidates x (T demo cells + the test cells) reader reads per call, no frame read; it grows with the
   held set. Off by default.

## 7. Toy read protocol (labelled toy, one pool seed; read once after the build; a report that chooses nothing)

Pool `make_reservoir(0)`, deep-copied per call; reservoir arm (a held set needs it); carry on, one fresh held set per
sequence; binding `{"schema": "toy", "n": 256}`; `vote=True`.

- Toy W-A, a region the frame can see. Rules: A = recolour (v + 3 mod 10), B = identity, C = A on border cells (a
  neighbour place reads OUTSIDE) and B on interior cells. The frame expresses the region (a border cell's frame holds
  OUTSIDE), though no reader additive over the frame's places represents C for every colour (summed over the ten
  colours, the inequalities it needs give 0 > 0); the reservoir arm adds phi. 5 x 5 grids, colours uniform 0-9 from
  `random.Random(100 * s + k)` (k = 0, 1, 2 for A, B, C); 4 demos and 10 test grids a task; sequences s = 0..9, each
  A, B, C in that order.
- Toy W-B, a simple carried sequence: grid-reading's Toy A tasks (3 x 3, 5 demos, 20 test grids, colours from
  `random.Random(t)`), the recolour family t = 0..9 carried in order on one held set, then the left-neighbour family
  the same way; read on t = 1..9 (task 0 meets no held reader).
- Rows per task kind: scored (as built); vote (as built); held only (attribution: the same weights and vote over the
  bound held readers the task met, without its own reader; chooses nothing). Read: test cells right, exact test grids
  (attempt 1), exact with either attempt, demos solved (the answer's `demo_solved`; the vote's), tests where the vote's
  attempt 1 differs from the answer's, the own reader's mean weight.

## 8. As built (2026-12-21, branch grid-g-vote-1221 on d5e7d724; r0 committed as 9c4c604a before reds, build, toy)

Built as sections 1-3 say; nothing run on the live brain. `readout/grid_answer.py`: `answer_grid_task(...,
vote=False)` gains a docstring paragraph, passes the keyword in the views' hand-off and, after the answers, calls
`_add_votes` (one `if`); `_answer_with_views(..., vote=False)` passes it to its inner call and re-reads `differs` where
the views answered (two lines); new, after `_views_self_check`: `_voters`, `_vote_weights`, `_vote_grid`,
`_vote_differs`, `_add_votes`; `import math`. No other existing line changed: `_solve`, `_teach_rows`, `_reproduced`,
`answer`, `HeldSet`, `rebind`, `_combine`, `_log_probs` and `main()` are untouched (the last three are read).
`engine/brain.py`: `Brain.answer_grid_task(..., vote=False)`, a docstring sentence, the keyword passed on (ruff split
the signature and the call one argument a line).

Two deviations, both in the reds or the read, none in the rule:
1. W1-W9's carried sequence gained a last task read through scale_up 2x2's map (3 x 3 -> 6 x 6), after plant P13 (the
   vote reads every grid through the identity map) stayed green on a sequence whose every task reads through the
   identity map; with it, W1's frame count catches P13 (the identity map reads frames the answer did not).
2. Section 7's "own reader's mean weight" is printed as the scored reader's weight: the own reader, or on a select hit
   the selected held reader, which is the task's reader there (3.1).

Reds: `tests/test_grid_vote.py` 16 (W1-W6, W7 x 6: reservoir, frame and percept arms on a solved and a conflict task,
W8-W11), all red before the build (no keyword). The seven existing grid files (answer 28, engine_route 14, reading 22,
size 25, held_rebind 25, augment 41, place_map 7; 162) pass unedited beside them; with `test_sleep_fault_report`,
`test_ci1_store_audit` and `test_instrument_guard`, 232 passed (the slow lake reds included; no `-n`).

Plants (each applied alone to the built files; the vote file run; files restored, sha256 checked):

| plant | caught by |
|---|---|
| P1 the vote's attempts written into the answer | W1, W10 |
| P2 vote code run with the keyword off, its block then dropped | W1 (its entry patched to raise) |
| P3 the vote appends a use record for its top-weight held reader | W2, W10 |
| P3b the vote keeps its top-weight reader in the held set | W1, W2, W4, W8, W9, W10 |
| P4 counts read on the test (agreement with the answer's attempt 1) | W3, W7, W9 |
| P5 weights rise with the count | W4, W9 |
| P6 candidates: every record on the binding, marks and width ignored | W5 |
| P7 an unseeded jitter on the weights | W3, W6, W7, W9 |
| P8 the task's own reader never a candidate | W1-W11 |
| P9 the own reader added on a select hit too | W4, W8 |
| P9b the reader this task kept not left out | W5, W8, W9, W10 |
| P10 rate 1, not the bound's | W9 |
| P10b a mixture of the candidates' probabilities for the colour shares | W9 |
| P10c the vote's demo check counts nothing | W7 (the conflict task) |
| P11 the Brain drops the keyword | W10 |
| P11b the Brain hands its held set to a carry-off vote | W10 |
| P12 `differs` not re-read after the views answer | W11 |
| P13 the vote reads every grid through the identity map | W1 (the frame count) |

Gates (all green): ruff check, ruff format --check src tests tools, gradient_claim_gate, dormancy_gate,
import_manifest (`--assert`), p4c_ratchet, red_reachability, doc_command_guard (`--assert`), citation_guard, the
module self-check (unchanged; it does not read the vote).

Toy read (`grid-vote-1221/RESULTS.md`; labelled toy, one pool seed, read once after the build; it chose nothing).
Test cells, exact grids (attempt 1), either attempt, demos solved; vote rows add the test grids whose attempt 1 differs
from the scored one:

| toy, task | scored | vote | held only (attribution) |
|---|---|---|---|
| W-A A recolour (of 100) | 0.901, 8, 11, 10/10 | 0.901, 8, 8, 10/10; differs 0 | (no held reader met) |
| W-A B identity | 0.837, 9, 10, 10/10 | 0.837, 9, 9, 10/10; differs 0 | 0.011, 0, 0, 0/10 |
| W-A C region | 0.588, 0, 0, 9/10 | 0.588, 0, 0, 9/10; differs 0 | 0.575, 0, 0, 0/10 |
| W-B recolour family (of 180) | 0.931, 118, 129, 8/9 (3 select hits) | 0.932, 119, 125, 8/9; differs 1 | 0.863, 92, 100, 3/9 |
| W-B left-neighbour family | 0.782, 29, 42, 9/9 | 0.782, 29, 51, 9/9; differs 0 | 0.744, 27, 44, 0/9 |

Read plainly: on W-A every held reader a task met missed tens of its demo cells, so the own reader held all the weight
and the vote was the answer; the region task C was not composed (the held readers alone vote A's colours: 0.575 of
cells, no exact grid; weights per candidate cannot put A on the border and B inside, section 6 item 2). Within a
carried family (W-B) held readers nearly fit and carry weight (the scored reader's weight down to 0.346); the vote
moved attempt 1 on one test grid of 360, which became exact (119 against 118); its attempt 2 (3.4) gave 4 fewer
grids with either attempt on recolour and 9 more on left-neighbour.

Open (for the owner, rung C or the next design; not built):
1. Whether a vote may answer is rung C's gate (G10). What answering would change, on these toys: attempt 1 on 1 test
   grid of 660.
2. Composition by region needs weights per cell (a gate, Jacobs et al. 1991) and the data to fit one (section 6).
3. The own reader's count is in-sample (3.6); a leave-one-demo-out count would weigh it out of sample, at a refit per
   demo.
4. Attempt 2 where no cell is contested is a rule with no opinion behind it (3.4); whether the vote's attempt 2 should
   fall back to the top-weight reader's own is a choice this row did not make.
5. Builder F's solved predicate: the counts read `_reproduced`, so a change of it moves the weights with it; the vote's
   own demo check reads its attempt 1 (an argmax), not a margin.

## Merge onto 3be1d7fc (Dec 21, the follow-up merge, branch claude/grid-margin-vote-1221)

This row's commits (9c4c604a r0, cbea3959 build) were made on d5e7d724. They are merged onto 3be1d7fc, PR 108's
reviewed head (grid-held-rebind-DESIGN-1221.md "Review folds": the N-5 `source` stamp on kept records, carry from the
scored stream only, a rebind skipping unstamped records, the live-home refusal, the census rows), after builder F's
grid-margin (merged first, 9a1f62ed; grid-margin-DESIGN-1221.md "Merge onto 3be1d7fc"). Conflicts were resolved by
intent, both sides kept.

Conflicts (git: two hunks in `engine/brain.py`, four in `readout/grid_answer.py`; all keyword plumbing):
1. `Brain.answer_grid_task(..., augment=False, source=None, vote=False)`: PR 108's `source` (the stamp carry needs)
   and this row's `vote`, both passed on (`source` first: PR 108's interface was reviewed first).
2. `answer_grid_task(..., augment=False, source=None, vote=False)`, and the views' hand-off
   `_answer_with_views(..., source, vote)` passes both to its inner call.

What the merge changes in the vote (open item 5 above, and the source rules):
1. The counts read grid-margin's predicate. A candidate's count m is its demo cells short of MARGIN, read by
   `_shortfalls` in `_vote_weights` (before: through `_reproduced`, then the argmax): grid-margin section 3 makes one
   predicate of every reader of "reproduces", and this row's 1.2 defines the count by that check. 3.2's forecaster
   still holds exactly: the Hedge allocation over the candidates, with loss 1 for a candidate whose lead in a cell falls
   short of MARGIN, is Theorem 2.2's setting (the loss is linear in the allocation, with values in [0, 1]), so the
   rate stays sqrt(8 ln N / T); and the vote's colour shares lose 1 - q(y) = (the weight on wrong colours), at most
   the allocation's loss in every cell (a candidate whose colour is wrong is short of the margin too), so the bound
   carries to the vote against the best candidate's margin count. No constant is added.
2. The vote's own check reads the predicate too. Before, it read the vote's attempt 1 against the demo outputs: "the
   brain's own check, read on the vote" while that check was the argmax. The vote has no lead of its own (its shares
   are hard colour votes), so the predicate is read on its candidates: the vote reproduces a demo cell when the
   candidates that reproduce it hold more than half the weight, the weighted majority (Littlestone & Warmuth 1994,
   cited in section 2) of their verdicts under the brain's check. Both sides' properties hold: one candidate gives its own
   check (W7: a vote of one is its reader; on R3 its `short` is the answer's 2 while its attempt 1 misses 1 cell); a
   candidate that reproduces every demo cell with more than half the weight makes the vote reproduce them all (3.3,
   W9); and where the vote reproduces a cell its attempt 1 is the demo colour (the candidates at the margin name it,
   with more than half the weight). The half is 3.3's majority (and grid-margin 2.2's), not a new number. Not taken:
   the margin read on the vote's log shares (a vote of one would pass every cell its reader colours right however far
   short of the margin, and 3.3's half would become nine tenths); the attempt-1 check kept (an argmax "solved" beside
   the margin's in one result, which grid-margin section 3 refuses).
3. The colour each candidate casts stays its answer, the argmax (ties to the lower colour), as `answer` gives it
   (grid-margin leaves `answer` unchanged); `_vote_grid`'s docstring no longer says "as `_reproduced` reads it".
4. The source rules. The candidates are `HeldSet.bound`'s list as before: bound to this binding, read at its width,
   superseded marks honoured, less the reader this task kept. Decided: unstamped readers vote. The vote is a report,
   and select and the warm start read every bound record, stamped or not (the rebind design's review folds, not-folded
   item 2; exam ruling E3 gates what a rebind restores, not what answering reads), so the vote reads what select
   reads. They are named: the block gains `"unstamped"`, the labels of the held candidates whose records are not
   stamped from the scored stream (no stamp or another stream: `_scored`, the rule of the rebind's `unstamped`
   report). The own reader is never listed (it is this task's reader). Through the Brain's carry every record kept
   is stamped "scored", so there the list is empty unless the lake holds older, unstamped records.
5. `carry` needs the stamp since 3be1d7fc, so the Brain's vote is reached through a stamped carry (W10).

Tests changed (`tests/test_grid_vote.py`, one reason each):
- W5: the warm start is held 4, not held 0: the margin ranks warm starts by cells at the margin (held 4 has 116 of
  A2's 144 demo cells there, held 0 80, though held 0 answers all 144 right and would have been selected before the
  margin). The candidate list, the red's point, is unchanged.
- W7: + `unstamped == []`; on R3 the vote's `short` is the answer's 2 while its attempt 1 misses 1 demo cell, so the
  red now shows the check is not the attempt.
- W9: the by-hand counts read leads >= MARGIN computed in the test, and the by-hand check is the weighted majority of
  those verdicts; the attempts, confidence, rate and weights by hand are unchanged.
- W10: the carry calls pass a scored toy stamp; + `unstamped == []`.
- New W12 (two cases): a held copier at a lead of 1 answers every demo cell of an identity task right and reproduces
  none: its count is every cell and the own reader holds the weight; at a lead of 3 it is selected, the one candidate.
- New W13: an unstamped and a dev-stamped held reader are candidates and are named in `unstamped`; the scored one is
  not.
19 reds in all (16 + 3). The toy read was run once more on the merged code (`grid-vote-1221/RESULTS.md`, "Merge
read"; its script's held-only check moved to the merged definition): the vote's attempt 1 equals the scored one on
every test grid of both toys, and its demo check reads 8/9 on W-B recolour where the scored answer reads 9/9.

Plants on the merged code (each applied alone to the merged files by a scratch harness that restored them byte for
byte, sha256-checked; the nine grid files run with `-n 3 --dist loadgroup -m "not timing and not pool"`, then the
module self-check). This row's, re-planted: their reds as section 8 records, plus the merge's new ones.

| plant | reds |
|---|---|
| P1 the vote's attempts written into the answer | W1, W10 |
| P5 weights rise with the count | W4, W9, W12 (lead 1) |
| P6 candidates: every record on the binding, marks and width ignored | W5 |
| P11 the Brain drops the keyword | W10 |
| M1 the counts read the argmax (the merge's first change undone) | W7 (conflict, 3 arms), W9, W12 (lead 1) |
| M2 the vote's check reads its attempt 1 (its check before the merge) | W7 (conflict, 3 arms) |
| M3 unstamped candidates not named | W13 |
| M4 unstamped held readers left out of the vote | W3, W5, W12 (2), W13 red; W1, W2, W4, W6, W8, W9 error (a select hit with no candidate left) |

Self-check green under every vote plant (it does not read the vote). Builder F's re-planted faults and their reds in
this file are in grid-margin-DESIGN-1221.md "Merge onto 3be1d7fc".

Runs on the merged tree: the eight existing grid files and this one (213: answer 28, augment 41, engine_route 14,
held_rebind 32, margin 26, place_map 7, reading 21, size 25, vote 19), `test_sleep_fault_report` (21),
`test_ci1_store_audit` (3), `test_instrument_guard` (30), `test_eligible_circuit_census` (52) and `test_g9live_apply`
(8): 327 passed (321 with `-n 3 --dist loadgroup -m "not timing and not pool"`, then the 6 pool ones serially). Every
gate of the brief is green (ruff check, ruff format --check src tests tools, gradient_claim_gate, dormancy_gate and
import_manifest `--assert`, p4c_ratchet, red_reachability and doc_command_guard `--assert`, citation_guard, the module
self-check, the census self-check).

The interface pin moves again (the rebind design's review folds, not-folded item 6): `readout/grid_answer.py`'s blob
482274636a524828c66ecf78b6eae4f755a4262e (3be1d7fc) to 3c417a069271a007b4762677022b5ce77c3ab882, and the sha256 of
`getsource(Brain.answer_grid_task)` a4c31023144e0a26b7b71d51dee4c7eff5fb9affc4d86ddbaf11e39cb7b99154 to
33fd739ec12db7fe599275f266c1b2b9d01eedc830a1e021a575ffad3fd9c42f; the A0/A1 prereg's section 17 pin is the exam
thread's to re-pin before any counted read.

Open (none built here):
1. The vote's `demo_solved` is now stricter than its attempt 1 (W-B recolour task 9: short 1 at the margin, every demo
   cell's colour right). Which of the two rung C reads as the vote's fit, if a vote ever answers, is rung C's.
2. Unstamped readers vote because select reads them; if a further ruling makes select skip them (the rebind design's
   review folds, not-folded item 2), the vote, which reads select's list, should follow. `unstamped` makes them
   visible meanwhile.
3. Items 1-4 of this design's open list stand; item 5 is closed by this section (counts and check read the margin).

## Review folds (reviewer D on PR 152, f81b7fb4; CONFIRM WITH CHANGES)

1. Owed guard, built: red W14 (`tests/test_grid_vote.py`) scans `src/` and `tools/` for any read of a result's
   `"vote"` (subscript, `.get`, `.pop`, `.setdefault`) and pins the allowed files to `readout/grid_answer.py` alone.
   A scorer cannot pick the vote up quietly; the first caller that reads it (rung C) arrives as its own design and adds
   itself to `VOTE_READERS` there. Planted `tools/_plant_vote.py` reading `["vote"]`: W14 red; removed: green.
2. Low: `_vote_weights` divides by the demo cell count; its docstring names the precondition (at least one demo cell;
   `answer_grid_task` refuses a task with no demos).

## Removed, 2027-01-02 (reviewers A and B, 2027-01-01)

The vote and its `vote` keyword are out of the code, with the views (`grid-augment-DESIGN-1221.md`, last section). It
went because nothing used it, not because it failed: it only reported, and only its own tests read it. Its toy read
(section 8) stands as written. Answers without the keyword are the same to the bit. The use that could bring it back is
G10's rung C, whose gate decides whether a vote may answer. To take it back, or to rerun the toy read: commit
9b4c304701a9016f3e3ffc2b858b5857ec2cb8c3, the last one that holds it.
