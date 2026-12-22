# Grid "solved" by a margin, and a plateau that reads the margin deficit -- DESIGN r0, 2026-12-21

Owner request (Luan, 2026-12-21 06:19Z, relayed in the build brief BRIEF-1221): build the owed items and the /webgrab
research suggestions, all versions. Standing rules: "Do not train the brain for the benchmark but rather refine a
solution using the engine to help it solve problems dynamically" (2026-12-15); no constant, rule or pin chosen by
fitting ARC or ARC-shaped task scores (N-2); never forget (P4b): a held reader is never moved or deleted.

Builds the two open questions of grid-reading-DESIGN-1221.md section 7 that are the teach rule's own:
1. "PATIENCE = 2 ... the toy shows two-flat-pass swaps one pass short of a solve ... The principled alternative is a
   finer progress signal than the count: the summed margin deficit of the wrong cells (research Q3: learning progress,
   Oudeyer 2007 ...), which moves during a flat count."
2. "The 'solved' stop ends teaching at zero margin, and generalisation then trails the 40-pass pilot on every arm. A
   margin solved predicate (research Q3 row 4) with P1's case (a) fixed point on a normalised output ... changes
   'solved' (select, keep), so it is its own design."

Research: `/mnt/project-files/grid-io/research-owed-1221.md` Q3 (margin-based stop: Novikoff 1962, Freund & Schapire
1999, doi 10.1023/A:1007662407062; learning progress: Oudeyer, Kaplan & Hafner 2007, doi 10.1109/TEVC.2006.890271;
patience: Prechelt 1998, doi 10.1007/3-540-49430-8_3; running baseline: Frémaux & Gerstner 2016,
doi 10.3389/fncir.2015.00085).

Scope: `readout/grid_answer.py`: the solved predicate (what "reproduces a demo cell" means) and the plateau's progress
measure, and every reader of them: select, refine's count, keep, `short` / `demo_solved`, leave-one-demo-out, the
rebind (its select-first, keep and logs) and the views' admission. Not touched: `_features`, the frame code,
FEATURE_SCHEMA and the binding, `answer` (attempts and confidence), the size rules, the conflict proof (`_refuted`),
PATIENCE, MAX_PASSES, the delta rule (`OnlineReadout`, MU), `brain.py`.

## 1. What

A. MARGIN SOLVED. A demo cell is reproduced when its taught colour's score leads every other colour's score by at
least MARGIN = ln(COLOURS - 1) = ln 9 nats (held at the scores' own precision, float32: 2.1972246, section 5.3).
Today it is reproduced when the taught colour is the argmax (a lead of 0; a tie goes to the lower colour). One
function reads the predicate (`_shortfalls`: for each row not reproduced, how far its lead falls short of MARGIN), and
every reader of "reproduces" calls it (section 3).

B. FINER PLATEAU SIGNAL. The teach loop stops "solved" at the first pass where no demo cell falls short; else "plateau"
when the MARGIN DEFICIT, D = the sum of the shortfalls over the demo cells, has not fallen below its own running best
for PATIENCE = 2 consecutive passes (today: the count of reproduced cells has not risen above its best); else "cap" at
MAX_PASSES. D is zero exactly when every demo cell is reproduced, so the solved stop and the plateau read one quantity.
The "conflict" stop is unchanged (the demos refute the map: proved, the reader still taught to the plateau or the cap
for the answer).

C. THE RULE CHANGE IN THE LOGS. `SOLVED = "grid.solved.margin-ln9.v1"` names the predicate. An unsolved rebind's teach
key gains `"solved": SOLVED`; a covered rebind entry gains `"solved": SOLVED`; each counts (the task is not retried on
that binding) only under the current predicate. Held-set schema `grid.held.v4` (a covered entry may carry `solved`);
v3, v2, v1 records are read as they are. Held readers kept before the change stay bound and are re-checked by select
under the new predicate (section 4).

## 2. Why the margin is ln(COLOURS - 1), from the readout's own properties

2.1 Units: a lead is a log-odds of the reader's normalised output. The reader's answer is the softmax of its ten
scores; the softmax reads only score differences, and z_c - z_k = ln(p_c / p_k). So a lead in score units is a
dimensionless log-odds on a normalised output: a fixed lead is a fixed point on a normalised output (P1 case (a)), the
form P4d gives the solved predicate. The NLMS step keeps every arm in these units: one update on (s, c) moves that
cell's own scores by MU * rho * (e_c - p), rho = |s|^2 / (|s|^2 + 1), so the cell's lead over rival k rises by
MU * rho * (1 - p_c + p_k), which is positive and below 2 MU on every arm and width (|s|^2 = 3 on the reservoir arm, 2
on the frame arm, 5 on the percept arm, about 47 on the phi arm; rho 0.75 / 0.67 / 0.83 / 0.98). A raw score's scale
differs across arms; a lead in nats does not, so one MARGIN serves all four arms and every reservoir size.

2.2 The number: the least lead at which the taught colour holds the majority whatever the other scores. The target is
the one-hot e_c over COLOURS outputs: all of the output on the taught colour. Argmax (today's predicate) asks only for
a plurality, which at ten colours holds at p_c just above 0.1. The one threshold on a probability that needs no number
is the majority, p_c >= 1/2: the taught colour outweighs all its rivals together, so the answer would stand against
any merge of the rivals into one colour, and it means the same at any number of outputs. As a lead m over the
runner-up, p_c = 1 / (1 + sum over k != c of e^-(z_c - z_k)) >= 1 / (1 + (COLOURS - 1) e^-m), with equality when the
nine rivals tie at the runner-up: a lead of ln(COLOURS - 1) guarantees the majority however the other eight scores
fall, and no smaller lead does. At COLOURS = 2 it is ln 1 = 0, argmax: the margin makes a ten-way answer as decided as a
two-way answer at zero lead. It reads no task, no score and no pass count (N-2).

N-2 disclosure (reviewer D, PR 152): the value ln 9 is derived above, not picked on grid data; the decision to add a
margin at all was prompted by a toy observation (section 1: generalisation trailing the 40-pass pilot on every arm);
no alternative margin was tried on any grid. Behaviour change, beside it: on the toy, demos solved fall from 8/10 to
2/10 on the left-neighbour frame row (section 10.5), so fewer readers are kept and select hits fewer held readers.

2.3 Not taken, with reasons:
- The majority itself (p_c > 1/2) as the predicate: with the other eight rivals far below, it passes a runner-up at
  any lead above 0, so the runner-up's margin (the research's Novikoff form) is not bounded, and the predicate turns on
  the eight scores that do not compete. ln 9 is the majority's worst case made a margin on the runner-up.
- A geometric margin (the lead divided by |beta_c - beta_k|, Novikoff's normalisation; the (R / gamma)^2 bound of
  Freund & Schapire 1999): it is the perceptron's guarantee for separable data, needs the data's radius R and the best
  separator's margin, neither of which a few demos give, and |beta| grows with the width. The softmax already
  normalises what is read, the scores' differences.
- A lead tied to one NLMS step (for example "more than one interfering update can undo"): the step's size depends on
  |s| (the arm) and on the overlap of two cells' features (the task), so it would differ across arms and be read off
  tasks.
- Any other probability (P1's example p >= 0.3, or 0.9): a number no engine or readout property fixes.

## 3. One predicate for select, keep, rebind and views

- Select must read keep's predicate. Keep stores a reader because it reproduces its demos; select asks whether a held
  reader reproduces a task's demos. If select were stricter than keep, a solved task asked again would not select its
  own reader (grid-engine-route E1 red) and the held set would fill with re-solved copies; if looser (argmax while keep
  reads the margin), select would answer "solved" at 0 passes with a reader the brain's own teach would not have
  stopped at, and "solved" would mean two things. With one function, select on a kept task's own demos re-reads
  keep's check on the same float32 bytes (`_reader_from` rebuilds them exactly), so a reader kept at the margin cannot
  fail select on its own demos.
- Refine: the best held reader is the one that reproduces the most demo cells under the same predicate (earliest on
  ties), as before; a reader none of whose demo cells reach the margin is not a warm start (start "zero"), as a reader
  reproducing no cell was not before.
- Keep: the teach's "solved". `short` counts the cells short of the margin, so `short == 0` exactly when
  `demo_solved`.
- Leave-one-demo-out: a left-out demo counts when the refit reproduces it under the predicate: P4d's solved is a
  predicate on a normalised held-out score, read on data the fit did not see. (The record key stays `exact`.)
- Rebind: its select-first (a live reader covers a task when it reproduces every stored demo cell) and its keep read
  the predicate; its teach runs to it, with no plateau (unchanged).
- Views: a view is admitted when its teach stops "solved" (the predicate). Property 4a of grid-augment-DESIGN-1221.md
  (the product reproduces every demo) carries over: an admitted view leads by at least MARGIN over every rival on each
  of its demo cells; the product's per-cell scores are the summed log-softmax, whose differences are the summed leads,
  so the product leads by at least (views) x MARGIN >= MARGIN. `demo_solved` True and `short` 0 stay true for a views
  answer.
- Unchanged: the conflict proof reads frames, not scores; `answer` reads the argmax and the softmax as before.

## 4. Held readers kept before the change, and the logs

- Readers: a held reader's binding (the reservoir's plus FEATURE_SCHEMA) names what it reads, which this design does
  not change, so every held reader stays bound, is never moved, and is read by select under the new predicate. A
  reader kept at zero margin whose leads on a task's demos fall short of MARGIN is not selected; refine can start from
  it (a copy) and the new reader is kept beside it.
- Unsolved entries: the teach key is the rule a re-fit was tried under, and the predicate is part of it (it is where
  the teach stops), so `_teach_key()` gains `"solved": SOLVED`; every entry logged before lacks it, so it counts under
  no current key and is retried once on its binding (as a changed PATIENCE or MAX_PASSES already retries).
- Covered entries: a covered entry is the rebind's cached SELECT verdict ("a live reader here reproduces this task's
  stored demos"), and under the stricter predicate it can turn false. So it carries the predicate it was read under and
  counts only under the current one (with its covering reader live, as before); an entry without it is read again by
  the rebind's select-first: a select, no teach, when a live reader still covers the task at the margin.
- Records: a reader of the task on the binding (kept by the wake loop or a rebind) still counts as done for the
  rebind; a record is itself a reader, and select re-checks it whenever its task is met (named limit, section 9).
- Readers kept under the argmax predicate (a PR 108 v4 set, or any set written before this design) stay bound and are
  re-checked by select at the margin, so some old keeps that select hit before may now miss it (reviewer D, PR 152);
  they are kept, never moved, and refine can still start from them.
- `grid.held.v4`: a covered entry may hold `solved`. v3, v2 and v1 records are read as they are; nothing is moved.

## 5. The plateau's progress measure: the margin deficit

5.1 Why it moves when the count cannot. A delta-rule update at a cell raises that cell's lead over every rival by
MU * rho * (1 - p_c + p_k) > 0 (section 2.1). A cell climbing toward its runner-up, or toward the margin, lowers D at
every pass while the count waits for the crossing: that drop is the learning progress of Oudeyer, Kaplan & Hafner 2007
(the decrease of the error over time), read on the solved predicate's own error. Measured on the fixtures named in
grid-reading-DESIGN-1221.md (fixtures, not a selector): D6's frame-arm task 0, flat at 35 of 36 for passes 4-6 under
argmax, has D falling 33.0, 24.0, 16.5 there; the toy's recolour task 6 on the reservoir arm, stopped at pass 4 with 44
of 45, has D falling at every pass to its solve.

5.2 Why PATIENCE = 2 stays and no constant is added. (i) D is the predicate's own residual: the plateau and the solved
stop read one quantity, and the plateau compares D only with D's own running best (P1's running-baseline form,
Frémaux & Gerstner 2016; Prechelt 1998's patience), as it compared the count with the count's: any new low is progress,
with no tolerance, rate or window. (ii) The schedule argument of grid-reading section 3 transfers word for word: a pass
whose D did not fall lowered some cells' shortfalls and raised others' at least as much (a swap); a cell raised by
updates later in the pass gets its own update in the next pass, so the next pass is the first that can show the swap
as a new low, and 2 is the smallest patience that gives it that re-teach. (iii) MARGIN is section 2's, the same
constant as the predicate's: the deficit adds no number.

5.3 It still stops where no reader can reach the margin, and the arithmetic is exact. Two demo cells that read one
frame get bit-identical float32 scores. Once their two colours lead the rest, their leads are exact negatives (m and
-m: a difference of two float32 numbers is exact in float64), and with both within MARGIN their shortfalls sum to
2 MARGIN; when every other cell's lead passes MARGIN (shortfall 0), D is constant and the plateau stops two passes
later. For the constant to hold to the bit, MARGIN is held at the scores' precision (ln 9 rounded to float32, which
rounds up, so the predicate still guarantees the majority) and D is summed with `math.fsum`: each shortfall is then a
sum of float32 numbers, exact in float64 (unless their exponents differ by more than 29), and D is that exact sum
rounded once, whatever the row order. Measured on the bottleneck fixtures (grid-io R3 on the percept arm,
grid-engine-route E3's BAD on the reservoir and frame arms; teach replayed by hand): D settles to exactly 2 ln 9 on BAD
(passes 8 and 16), so the plateau would stop at 10 and 18; on R3, D falls to its low at pass 13 and then rises
(consistent cells lose margin to the conflict pair's swing), a stop at 15. The stop stays "conflict"; only the pass the
answer's reader is taught to moves.

5.4 Named limit, not hidden: an identity that holds in real numbers but not in the float32 scores. On the percept
arm the XOR fixture's four frames satisfy s1 + s4 = s2 + s3, so four leads sum to a constant in real arithmetic, but
the float32 scores round and D moves at about 1e-7 there; a move down is read as a new low. The XOR stops at pass 25
(one such low at pass 23). No tolerance is added: it would be the constant 5.2 refuses. MAX_PASSES bounds the case,
and a result that reaches it says "cap".

5.5 The cost, disclosed: passes. A task the count would have stopped on the plateau runs on to its solve (the
near-solves: the gain) or, where D keeps falling without reaching zero, to MAX_PASSES; and a solve now ends at the
margin, later than the first reproduction. The toy read reports passes and stops per arm.

## 6. Fixed before any data

| value | source |
|---|---|
| MARGIN = ln(COLOURS - 1), at float32 | the majority's worst case on the runner-up (2.2); units by the softmax and NLMS (2.1) |
| one predicate for select, refine, keep, short, LOO, rebind, views | section 3 |
| plateau: D = summed shortfalls, a new low against its running best | section 5; PATIENCE 2 and MAX_PASSES 40 unchanged |
| `SOLVED` in the unsolved teach key and in covered entries; held schema v4 | section 4 |
| old readers stay bound, re-checked by select; records count as done | section 4 |
| the toy protocol (section 8) | read once, after the reds and the build; it chooses nothing |

No value was chosen on ARC or ladder tasks. The fixtures in sections 5.1 and 5.3 were read to check that the rule does
what it says (it moves and it stops); none of them chose a value, and no test grid's answer was read before the build.

## 7. Reds (tests/test_grid_margin.py unless named)

- G1 the predicate: a reader at zero lead (two colours tied, the taught one the lower: argmax counts it) reproduces
  nothing; a copier reader on the percept arm (score w on the cell's own colour) on an identity demo answers every cell
  right at w = 1 and reproduces none, and reproduces every cell at w = 3; MARGIN is ln(COLOURS - 1) at float32 and the
  softmax there gives the taught colour more than half with the nine rivals tied.
- G2 one predicate (each case an argmax plant must turn red): SELECT, planted copier held readers on the reservoir arm
  (lead 1 is bound but not selected; lead 3 is selected at 0 passes); KEEP, a kept reader leads by MARGIN on every
  demo cell, and its teach ran past the first pass whose argmax reproduces the demos; SHORT, counted at the margin;
  REBIND, a live reader on the new binding that answers the stored demos at lead 1 does not cover the task: it is
  taught and the rebound reader leads by MARGIN; VIEWS, a view whose reader answers its demos at argmax but short of
  the margin is not admitted.
- G3 the finer plateau: on two near-solve fixtures (the toy's recolour task 6, reservoir arm; D6's task 0, frame arm),
  the count plateau replayed by hand under the same predicate stops unsolved, and the build runs past it to "solved";
  at every pass the count was flat, D fell. On the bottleneck (R3 percept, BAD reservoir and frame) the stop is
  "conflict" before MAX_PASSES, and the replayed D shows PATIENCE passes without a new low at the stop; the XOR stops
  "plateau" before MAX_PASSES.
- G4 determinism: the same tasks twice give the same results on all four arms and the same held record; D does not
  depend on the row order.
- G5 the logs: `_teach_key()["solved"] == SOLVED`; an unsolved entry logged under the key without it is retried, one
  under the current key is not (no frame read); a covered entry carries `solved`, and one without it is read again by
  the rebind's select-first (covered again, nothing taught); a v4 record round-trips and a v3 one is read.
- G6 old readers: a reader kept before the change (lead 1, the current binding) is bound (not counted unbound), not
  selected, never moved, and a new reader is kept beside it.
- Existing reds updated where the behaviour changes on purpose (said in section 10 as built): the replays of D5, D6 and
  D9 read D instead of the count; fixtures whose planted readers lead by 1 (D9's held case) lead by 3; pass counts
  pinned under the argmax predicate (rb16, rb17) move.

## 8. Toy read protocol (labelled toy, one pool seed; read once after the build; a report that chooses nothing)

grid-reading-DESIGN-1221.md section 4's toy: rules recolour (v + 3 mod 10) and left neighbour (identity reads as
recolour there), 10 tasks a rule, task t = 5 demos and 20 test grids, 3 x 3, colours from `random.Random(t)`; pool
`make_reservoir(0)` deep-copied per task; arms reservoir, frame, percept, phi. Rows: BEFORE (d5e7d724's
`grid_answer.py`, loaded from git), AFTER (as built), and attribution rows computed in the same run: the margin
predicate with the count plateau (the progress signal's own share), and 40 fixed passes (no stop: the grid-io pilot's
schedule). Read: test cells right (of 1800), exact test grids (of 200), demos solved (of 10, each row under its own
predicate), mean passes, stops, and NEAR-SOLVES LOST: tasks stopped on the plateau that the same predicate, taught on
without a plateau to MAX_PASSES, solves (BEFORE, AFTER, and the count-plateau attribution row).

## 9. What it does not do (named limits and owed)

1. The sleep rebind does not re-fit a held task whose reader on the binding was kept under the old predicate and
   falls short of the margin: select re-checks that reader whenever the task is met, and the waking loop refines from
   it and keeps a new reader then (section 4).
2. No tolerance on D: a rounding low can count as progress where a real-number identity is broken by the float32
   scores (5.4); MAX_PASSES bounds it.
3. Refine still ranks held readers by the count; ranking warm starts by D (finer, the same quantity) is owed.
4. `tools/arc_score.py --engine` names the feature schema in its score line, not the solved predicate, although an
   engine score now depends on it (answers are read after the teach stops); owed with the next score-line change.
5. PATIENCE, MAX_PASSES, MU, the frame, the features, the size rules, the conflict proof and the answer's attempt
   rules are unchanged; nothing runs on the live brain (a default brain holds no set, E8).

## 10. As built

2026-12-21, after the reds (watched failing: 18 of the first 24 red on d5e7d724's code; the other 6 were 2 positive
controls and 4 determinism guards that hold on both codes), the build and the plants. Sections 1-9 stand as r0.

10.1 Files.
- `src/snn_data_lake/readout/grid_answer.py`: `MARGIN = float(np.float32(math.log(COLOURS - 1)))` (2.1972246170043945)
  and `SOLVED`; `_shortfalls` is the one reader of the predicate (float64 leads from the float32 scores) and
  `_reproduced` counts through it, so select, refine's count, keep (the teach's "solved"), `short`, leave-one-demo-out,
  the rebind's select-first and keep, and the views' admission (a view's teach stops "solved") all read it;
  `_teach_rows` stops "solved" at no shortfall and "plateau" when `math.fsum` of the shortfalls has made no new low for
  PATIENCE passes; `_teach_key()` gains `"solved": SOLVED`; a covered entry is written with `solved` and counts only
  under SOLVED with its covering reader live; `HELD_SCHEMA = "grid.held.v4"`, v3 read (`HELD_SCHEMA_V3`); a covered
  entry may carry `solved` (a string). Docstrings: the module's stop text, `_teach_rows`, `_teach_key`, the rebind.
  `brain.py` and `tools/arc_score.py` are untouched.
- `tests/test_grid_margin.py` (new, 26): section 7's G1-G6. Two were added while planting (10.3): G2 SHORT on both
  paths (P4 sat on the held path, which the first version did not read) and G3's conflict pair at any float32 lead
  (P1b, a float64 MARGIN, turned only the pin red; this red shows why the pin matters: 63 random pairs, D = 2 MARGIN
  to the bit at float32, 16 misses at float64 in the probe).
- `specs/022-unified-brain-arc/evidence/grid-margin-1221/`: `toy_read.py.txt` and `RESULTS.md` (10.5).

10.2 Existing tests changed on purpose (16 failed on the build, each where this design changes the behaviour).
- `tests/test_grid_reading.py`: the replays read D (`_replay` returns it; `_first_flat_run` reads D). D5 keeps the
  percept XOR only: its reservoir fixture (the toy's recolour task 6) now runs on to the margin solve and is G3's
  near-solve; no non-refuted toy task (500 searched) stops the reservoir arm on the deficit plateau. D6's frame task 0
  runs on to its solve (pass 21). D9's three conflict cases read D; D9's held case plants its reader at lead 3 (lead 1
  no longer reproduces a cell).
- `tests/test_grid_held_rebind.py`: `_key()` carries `solved` (RB6, rb17); RB1 and the round trip read v4; RB8's and
  rb24's covered entries carry `solved`; RB9's colour-0 reader leads by 3 (an untaught reader says 0 by the tie rule
  only, a lead of 0); rb16: recolour task 6 now solves when answered (pass 13, short 0), so the plateau case sets
  PATIENCE to 0 (a test-only rule: the answer stops on the plateau at pass 1) and the rebind still runs to its solve
  (pass 13, LOO 0 of 5 as before); rb17's comment names pass 13.
- `tests/test_grid_augment.py` V9 [frame]: the scale-down views (rot180, anti_transpose) reach MAX_PASSES short of the
  margin ("cap", D still falling), so the frame arm admits none of them; reservoir and percept unchanged.

10.3 Plants (each alone on the built module, in a scratch copy, restored by sha256; "margin" = reds in
`tests/test_grid_margin.py`, "other" = reds in the seven grid suites besides it, `-m "not slow"`; self-check = the
module's own). Every plant turned at least one red; each main red has at least one plant.

| plant | margin | other | self-check |
|---|---|---|---|
| P1 MARGIN = 0 (the argmax predicate back) | 12 | 5 | red |
| P1b MARGIN at float64, not the scores' float32 | 2 | 0 | green |
| P2 select reads the argmax | 1 | 1 | green |
| P3 the teach stops "solved" at the argmax (keep at zero margin) | 9 | 26 | red |
| P4 `short` at the argmax, held path | 1 | 1 | green |
| P4b `short` at the argmax, no held set | 5 | 4 | green |
| P5 the rebind's select-first reads the argmax | 1 | 0 | green |
| P6 views admitted at the argmax | 1 | 1 | green |
| P7 the plateau reads the count, not D | 9 | 25 | red |
| P8 no plateau on waking answers | 4 | 8 | red |
| P9 an unseeded row order in the teach | 13 | 38 | green |
| P10 the unsolved teach key without `solved` | 1 | 2 | green |
| P11 covered entries count under any predicate | 1 | 0 | green |
| P12 covered entries written without `solved` | 1 | 2 | green |
| P13 SOLVED in the binding (old readers unbound) | 4 | 11 | green |
| P14 v3 records refused | 1 | 0 | green |

P1 and P1b were re-run after the any-lead red was added (12 and 2 margin reds); the rest ran on the 25-test file. The
plant runner is not kept (it rewrites the module); each plant is one line of the list above.

10.4 Runs. The brief's command (`test_grid_answer.py`, `test_grid_engine_route.py`, `test_grid_margin.py`) and all
eight grid suites pass (187); `test_sleep_fault_report.py`, `test_ci1_store_audit.py` and `test_instrument_guard.py`
pass. Gates: `ruff check .`, `ruff format --check src tests tools`, `gradient_claim_gate`, `dormancy_gate` and
`import_manifest` (`--assert`), `p4c_ratchet`, `red_reachability` and `doc_command_guard` (`--assert`),
`citation_guard`, and the module self-check (the bottleneck stops on the conflict, taught to pass 15, 6 short; the
XOR on the plateau at pass 25, 4 short; the views self-check admits rot180 and anti_transpose) all exit 0.

10.5 Toy read (labelled toy, one pool seed; read once after the build; it chose nothing): `grid-margin-1221/RESULTS.md`.
Test cells (of 1800) before -> after: recolour reservoir 1089 -> 1427, frame 1217 -> 1551, percept 1358 -> 1604, phi
881 -> 1085; left-neighbour 709 -> 869, 781 -> 949, 840 -> 972, 602 -> 695. Exact recolour grids (of 200): 6 -> 29,
7 -> 53, 18 -> 75, 1 -> 2. Near-solves lost: before 6, after 0; the margin predicate with the count plateau would lose
25 (of its 33 plateau stops; 10 at pass 3, where the count of cells at the margin is still flat at 0). Every after row
stays at or below 40 fixed passes (recolour percept 1604 against 1660). Cost: mean passes 3 to 5 times before's
(left-neighbour frame 8.6 -> 39.5: 8 of 10 tasks reach the cap short of the margin, as they do under 40 fixed passes,
and read demos solved 2/10 where the argmax read 8/10). The deficit plateau stopped no toy task (0 of 80 runs).

10.6 Open (owed; none chosen here):
1. D creeps where no reader reaches the margin and nothing refutes the map: the frame and reservoir XOR fixtures and 8
   of 10 left-neighbour frame toy tasks run to MAX_PASSES with D still falling. A stop that reads where D is heading
   (its rate, as learning progress is a rate in Oudeyer, Kaplan & Hafner 2007) without a new constant is owed.
2. The answers still trail 40 fixed passes on every toy row: ln 9 is the majority's margin, not a generalisation
   bound; what would ground a later stop is open (not a number read off these rows, N-2).
3. Section 9's items stand: the rebind does not re-fit readers kept under the old predicate; refine ranks by the
   count, not D; `tools/arc_score.py --engine`'s score line does not name SOLVED.
4. The frame arm's V9 views now cap short of the margin: views on the frame arm are admitted less often.

10.7 On 3be1d7fc (the merge below): no red that 3be1d7fc added (rb25-rb31, the census rows, the live-reader census)
changed its expectation under the margin; they pass unedited apart from the held schema's name (v5, below), because
none of them pins a lead, a pass count or an argmax-only reproduction.

## Merge onto 3be1d7fc (Dec 21, the follow-up merge, branch claude/grid-margin-vote-1221)

Builder F's commits (265fff1a design r0, 9abd01c3 build) were made on d5e7d724 and are merged onto 3be1d7fc, PR 108's
reviewed head, which folded reviewer D's and the exam ruling's asks (grid-held-rebind-DESIGN-1221.md "Review folds":
the N-5 `source` stamp on kept records, held schema v4, carry from the scored stream only, the rebind skipping
unstamped records, the live-home refusal, the census rows). Every conflict was resolved by intent: both sides'
behaviour is kept and neither side was picked.

Conflicts (git: three hunks in `readout/grid_answer.py`, one in `tests/test_grid_held_rebind.py`):
1. `HELD_SCHEMA`. Each line had named its own bump `grid.held.v4` (PR 108: + `source` per reader; this design:
   + `solved` on a covered entry). Merged: `grid.held.v5` = PR 108's v4 + `solved` on a covered entry (written by
   every rebind select-first, as section 4 says); `HELD_SCHEMA_V4` names PR 108's v4 and is read, as are v3, v2, v1.
2. `_rebind_work`'s docstring: both sentences kept (unstamped records reported, exam ruling E3; a covered entry counts
   only under SOLVED with its covering reader live).
3. `rebind`'s docstring: both kept (the new record copies its original's stamp and unstamped records are reported;
   a covered entry is logged under SOLVED).
4. RB1's schema line: v5.
The code beside the hunks merged cleanly and was read: `_teach_key` (+ `solved`), `_LOG_KEYS` (covered entries with
or without `solved`; the comment now says v3's and v4's lack it), `_entry_ok`, `_shortfalls` / `_reproduced`,
`_teach_rows` and `from_record` (+ `HELD_SCHEMA_V4`). `brain.py` is PR 108's (F touched none).

The schema decision, F's v4. F's `grid.held.v4` is not read as a format of its own, and v5 names only PR 108's v4.
No record was ever written by it outside a test: branch grid-f-margin-1221 was never pushed (no remote branch
contains 9abd01c3) nor merged to main; its carry ran only in persist=False brains and in children under a scratch
NORD_HOME (tests), no `grid_readers.json` exists on this machine, and the live lake holds no held set (carry on the
live home is refused in code since 3be1d7fc, and was the owner's own yes, E8, before). So there is nothing to read.
It also costs nothing that such a record would load: the loader checks keys per reader and per log entry, not per
schema string, and an F-v4 record is v3-keyed readers (read as unstamped: held, never rebound, E3) plus covered
entries carrying `solved` (a v5 shape). Checked once by a scratch run, not pinned by a red (it is not a format): F's
code wrote a record with a covered entry; the merged loader refused nothing, read the readers unstamped, counted the
covered entry (no frame read) and wrote the set back as v5 with every reader byte-identical and the logs as prefix.

What a PR 108 v4 record means under v5 (section 4's rule, unchanged): its readers keep their stamps; its covered
entries carry no `solved`, so they count under no predicate and are read once more by the rebind's select-first (a
select, no teach, when a live reader still covers the task at the margin); its unsolved entries' teach keys lack
`solved`, so each is retried once on its binding. The flush's append-only check (lens B L2) holds: every restored
entry stays at the head of its log.

Tests changed by the merge (one reason each):
- `tests/test_grid_held_rebind.py`: RB1, the record round trip, RB13's lake and rb25 read `grid.held.v5`, the merged
  schema; rb25 also loads its record relabelled `grid.held.v4` (PR 108's) with both stamps.
- `tests/test_grid_margin.py`: G2's rebind red and G5's two log reds keep stamped records (a scored toy stamp,
  `SCORED`): since 3be1d7fc a rebind restores only records stamped from the scored stream (E3), so an unstamped
  record would be reported in `unstamped` and never taught; G5's round trip reads v5 and loads the record relabelled
  v4 and v3.
- No margin-driven change to a 3be1d7fc red (10.7).

After builder G's vote was merged on top (grid-vote-DESIGN-1221.md "Merge onto 3be1d7fc": the vote's counts and its
own check read `_shortfalls`), four of 10.3's plants were re-planted on the merged code, each alone, by a scratch
harness that restored the files byte for byte (sha256-checked); the nine grid files were run with `-n 3 --dist
loadgroup -m "not timing and not pool"`, then the module self-check. "margin" and "other" read as in 10.3; "vote" =
reds in tests/test_grid_vote.py (new beside this design).

| plant | margin | other | vote | self-check |
|---|---|---|---|---|
| P1 MARGIN = 0 (the argmax predicate back) | 12 | 5 | 4 (W5, W7 x3) | red |
| P7 the plateau reads the count, not D | 9 | 25 | 4 (W7 x3, W12 lead 1) | red |
| P12 covered entries written without `solved` | 1 | 3 (RB8, rb24, rb28) | 0 | green |
| P13 SOLVED in the binding (old readers unbound) | 4 | 11 | 4 (W5, W12 x2, W13) | green |
| M5 PR 108's v4 not read (the merge's schema) | 1 (G5) | 1 (rb25) | 0 | green |

The margin and other counts are 10.3's own; P12 gains rb28 (3be1d7fc's: covered entries that do not count leave the
pending count up). Runs on the merged tree: 327 passed (the eight grid files, test_grid_vote.py and the five other
files the merge brief names); every gate of the brief is green (listed in the vote design's merge section). The toy
read (10.5), re-run once on the merged code with d5e7d724's module as BEFORE, printed every row of
`grid-margin-1221/RESULTS.md` unchanged (3be1d7fc touches no path without a held set); no file was rewritten.

## Review folds (reviewer D on PR 152, f81b7fb4; CONFIRM WITH CHANGES)

1. N-2 disclosure added under section 2: ln 9 is derived; adding a margin at all was prompted by the toy's
   generalisation gap; no alternative margin was tried on any grid; the behaviour change (toy demos solved 8/10 -> 2/10
   on the left-neighbour frame row, so fewer keeps and select hits) is stated beside it.
2. Low: section 4 now says readers kept under the argmax (a v4 set's old keeps) stay bound and are re-checked by select
   at the margin, so some may now miss select; they are kept and refine can start from them.
