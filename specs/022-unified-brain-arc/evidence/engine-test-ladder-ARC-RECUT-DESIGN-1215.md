# Recentring the engine test ladder on ARC-AGI -- DESIGN r2, 2026-12-15

Status: DESIGN DRAFT r1 (r0 read by lenses A and B, both CONFIRM WITH CHANGES; folds in sections 8-9, which govern where they differ; r1 confirmed with changes in round 2, folded).
Status: No run, no seed, no plan row changed. Text only.
Asked by Luan 2026-12-15 21:22:01Z: "Can we recenter the build test on ARC-AGI tests". Builds on
`engine-test-ladder-DESIGN-1215.md` (r3) and `g10-heldout-exam-DESIGN-1215.md` (r3), PR 106. The ladder
pre-registration draft r0 (`engine-test-ladder-PREREG-DRAFT-1215.md`) does not freeze until this re-cut is settled.

## 0. The proposal in one paragraph

Real ARC-AGI becomes the target the ladder climbs toward. A new **A-track** of ARC-shaped levels grows from tiny
single-rule grids to public ARC tasks, all in ARC's own format and scoring (demo pairs, a held-out test input, exact
grid match, two attempts). The existing L-track (G0-G11 engine mechanics: learn, grow, never forget, sleep, recall,
combine, scale) is kept, re-labelled as the **gates** each A-level needs. A real-ARC number for the learning brain is
reported at every milestone, even while it is zero. Today the learning brain cannot take an ARC task at all: it has
no grid input, its answers are one of 2 labels (9 intents at most), and an ARC answer is a grid of up to 900 cells
with 10 colours each. Three new pieces are needed before the first A-level can run (section 1).

## 1. What the learning brain needs to take an ARC task at all

| Need | Today | What it implies | Plan row |
|---|---|---|---|
| N1. Grid input (up to 30x30 cells, 10 colours) | Words only: 52-rank PSP code (`instruments/inseparable_mapping.py:72` N_IN 52; the rank code favours later words). A percept path exists for event frames: N-MNIST 34x34x2 e-prop encoder (`sensorimotor/eprop_nmnist.py`), CI-IN encoder, 700-wide grower | A grid percept channel: one ARC grid -> spikes, colour as channels (10 one-hot channels on the 34x34 sensor = 11,560 inputs, or colour coded in latency), position kept. Feeds the reservoir and grower like any percept, under G3's encoding contract ("added features get a separate latency mapping"). The word code cannot carry 900 cells. | NEW row (proposed GA), under G1/G3's encoding contract |
| N2. Output richer than a label | Posed readers answer GREET/GOAL; chat learner 9 intents | A per-cell readout: for each output cell, a 10-way colour answer conditioned on position, plus an output-size answer (or early levels restricted to same-size tasks). A posed problem with 10 labels touches G5's reader rule for shared label sets (d2.8 K1 / P9b). Exact match needs every cell right: with per-cell accuracy p over n cells the task passes with p^n (100 cells at p 0.99 -> 0.37). | NEW row (proposed GB), with G5 |
| N3. ARC task contract | G2 contract: taught items with labels, splits, `solved`; `sealed_exam` scorer; `reasoning/arc_bench.py` loads ARC JSON and scores exact match pass@2 | A G2 kind `arcgrid`: a task's demo pairs = the teach split (presented as many epochs as the budget allows: the solver's own compute), test inputs = future, never labelled; scored by `arc_bench.score_task` semantics inside `sealed_exam` (scorer holds test outputs). Each task opens its own problem and G3 budget; growth per task is G9's loop. | NEW G2 amendment (proposed GC) |
| N4. Few demos | Today a two-label rule needs 40-240 teaches | Repetition of 2-5 demos is allowed (ARC limits demos, not passes). Per-cell readouts see ~n cells per demo, so local rules (recolour, copy, shift) are within reach of per-cell learning; object rules are not until composition works. | none new |
| N5. Carry across tasks | G10 compounding / rung C; one composite per ledger (amendment (h)) | Knowledge from earlier tasks reused on later ones without forgetting: the ARC version of G10's goal. Blocked where G10 is blocked. | G10 (existing) |

Adding GA, GB and GC changes the plan's rows: Luan's call (section 6).

## 2. The A-track: ARC-shaped levels, smallest first

Every A-level uses ARC's format: demo pairs, one or more held-out test inputs, exact grid match, 2 attempts. Unlike
today's X1, the held-out read here is REAL: test grids are new inputs, not re-presentations of demos.

| A | Tasks | Grid | Needs (gates from the L-track and new rows) | Pass (per level, exploratory until each level's own prereg) |
|---|---|---|---|---|
| A0 | Plumbing: grid in, grid out. Controls: echo (copy input), constant, random | 1x1-3x3 | GA, GB, GC; L0 | Controls score 0 on a task set where the answer is never the input; the brain's own output path is deterministic |
| A1 | One global colour map (each colour -> another), same size | 1x1-3x3 | A0; L1 (learn a taught rule) | Held-out test grids exact on >= k of n tasks; echo and constant at 0 |
| A2 | One position rule: flip, rotate, transpose, shift | 3x3 | A1; L3 (growth where weights can't: position rules are not one-cell maps) | as A1; growth only if the ungrown twin fails (G3 certificate) |
| A3 | Two-cell / neighbourhood rules (fill, outline, majority of row) | 3x3-5x5 | A2; GB (section 8) | as A1 |
| A4 | Compositions of solved A1-A3 rules never seen together (recolour then flip) | 3x3-5x5 | A3; L9 (reuse a solved rule; carried vs amnesic twin) | as A1, AND carried cost < fresh cost (compounding) |
| A5 | Synthetic core-knowledge tasks: objects, counting, gravity, size change | 6x6-10x10 | A4; L10-L11 | as A1; output size answered |
| A6 | Real ARC-AGI-1 training tasks with grids <= 10x10 and same in/out size (a fixed filtered list, frozen before any read) | <= 10x10 | A5; L12 (scale) | pass@2 exact, reported per task |
| A7 | ARC-AGI-1 evaluation, all 400 | <= 30x30 | A6 | the real score |
| A8 | ARC-AGI-2 public evaluation | <= 30x30 | A7 | the real score |
| (report) | ARC-AGI-3 interactive games | - | none | report only (`research/arc_agi/` harness exists) |

Gates at EVERY A-level (not trade-offs, P4b): (G-a) never forget (committed levels only, section 8): every task solved at lower committed levels is re-solved cold
on its test input after the level; any loss fails the level. (G-b) grow only if needed: growth counted per task;
a task solved with growth must fail on the ungrown twin. (G-c) sealed scoring: the scorer process holds test outputs.
(G-d) controls: echo, constant and identity-plus-colour-map baselines reported beside; a level passes only above the
echo baseline on its task set (many ARC outputs resemble the input). (G-e) sleep and restart: at each milestone
(A2, A4, A6) a fresh process re-solves all earlier tasks from the lake with no reteaching (L5's E-RET form).

Synthetic tasks for A1-A5 come from a seeded generator built on the repo's ARC DSL primitives
(`reasoning/arc_solver.py`, P2: reuse, no second DSL), with each generated task's program kept by the scorer only.
Train/test separation: generator families used for teaching at a level never supply that level's scored tasks.

## 3. How the existing ladder and the X1 exam fit

- The L-track stays, unchanged in substance, as the gate list (design r3 sections 1-9). Its pre-registration becomes
  "L-track gates" and freezes after this re-cut is settled.
- X1 (held-out rule over two solved word problems) stays as the earliest composition gate before A3/A4; its builds
  (B1, B3a, B0) are small and already assigned. Choice point C6 below.
- The real-ARC number for the learning brain is `arc_bench.score` with the engine as solver, run at A0, A2, A4, A6
  and every later level (A6b replaces A6 as the counted point). Today it cannot run (no N1-N3), so it is recorded as "not runnable", never as 0%.
- The repo's ARC number (19/400 = 4.75% evaluation, re-derived 2026-09-02 at 4f20a7e8, `docs/DEPTH_CEILINGS.md:83`) is the symbolic `arc_solver` program search. It stays reported
  beside, labelled "symbolic solver, not the learning brain", and is never credited to the engine.

## 4. What stays as is (frozen pre-registrations and POLICIES)

- Frozen records are not rewritten: G2 contract (freeze commit on main 6bc97430, freeze recorded incomplete at its 2.18; `arcgrid` is a new kind by dated amendment), G5
  readout variants (freeze commit on main 66abb0a1; GB is a new row), G1(b)'s selection, CI-IN/CI1 v6/CI0 v3, G3's amendments, D2-CQ,
  G9's re-cut amendment, G10's prereg records.
- P4b never-forget is a gate at every A-level, never traded for score. P2: reuse `arc_bench`, `sealed_exam`, the G2
  contract, the percept path and the DSL; no second apparatus. P4c: a benchmark result is not a disposition.
  P8: a criterion with no reachable red is deleted, not weakened.
- Safety: scratch homes only, live lake never opened, brainstem files untouched, seeds through the board.
- The plan's goal rows (G0-G11 over design d2.8, the ultimate goal) are unchanged by this document.

## 5. Honest cost, and what counts as progress while the real score is 0

Cost (estimates, not measured):
- Three new rows (GA grid channel, GB per-cell 10-way readout, GC task contract) before A0 can run. In this
  project's cadence each is a design + two lenses + build + reds: days to weeks each, and they queue behind the held
  engine landing batch (G3 oracle fix row) and G3's F5 feed lift for anything that needs growth.
- Compute: a 10x10 output is 100 readout decisions per answer; a 30x30 is 900. G11's cost slopes are unmeasured, so
  the per-task compute of A6-A8 is unknown.
- Expect the real ARC-AGI-1 score of the learning brain to be 0 for a long time (months, likely more). ARC-AGI-2's best
  competition score in 2025 was 24% with large systems.

Read as progress while it is 0 (each reported against the echo baseline):
1. The highest A-level passed and its break point (grid size, rule count).
2. On real ARC tasks: share of tasks with output size right, share of cells right beyond the echo baseline, tasks
   exactly solved (likely 0).
3. Tasks solved by carry vs fresh (compounding), and cost per task falling over the stream.
4. Never-forget: earlier tasks still solved after every level and restart (any loss is a fail, not a cost).
5. Growth used only where the ungrown twin fails.

## 6. Choice points (Luan's; recommendations marked)

- C1. How far to recentre: (a) ARC as the target, A-track as the yardstick, L-track kept as gates (RECOMMENDED);
  (b) replace the L-track with A-levels only (loses the mechanism checks that tell why a level fails); (c) keep ARC as
  the far rung only (today's design).
- C2. Grid input: a percept channel on the existing event-frame encoder path with colour channels (RECOMMENDED) vs
  grids as words through the 52-rank code (cannot hold 900 cells).
- C3. Add rows GA (grid channel), GB (per-cell 10-way readout) and GC (ARC task contract) to the plan (RECOMMENDED yes;
  this changes the plan's rows, so it is Luan's call).
- C4. First real milestone: A6b, ARC-AGI-1 small-grid EVALUATION subset (A6 training subset is development only), then ARC-AGI-1 evaluation, then ARC-AGI-2;
  ARC-AGI-3 report only (RECOMMENDED).
- C5. Synthetic tasks from the repo's DSL primitives (RECOMMENDED) vs an outside generator.
- C6. Keep the X1 word-problem exam builds running as the early composition gate (RECOMMENDED: small, assigned) vs
  pause them in favour of the A-track.

## 7. Questions for the lenses

- Q1. Is the per-cell 10-way readout (GB) the right minimum, or must output size and per-object answers be designed in
  from A0?
- Q2. Are the A-level gates (G-a..G-e) enough to stop a pass for the wrong reason (echo-like tasks, generator leaks)?
- Q3. Is anything here a rewrite of a frozen record or a POLICIES conflict?

## Sources

- ARC-AGI-2 format and pass@2 scoring: https://arcprize.org/competitions/2026/arc-agi-2 ; https://arxiv.org/abs/2505.11831
- ARC Prize 2025 technical report (24% top private score): https://arxiv.org/abs/2601.10904
- ARC-AGI-3 design: https://arxiv.org/abs/2603.24621

## 8. r1 folds (lenses A and B on r0, 2026-12-15; both CONFIRM WITH CHANGES)

**Code facts corrected (B).** Word code: `instruments/inseparable_mapping.py:72`, learner `engine/live_brain.py:152`.
ARC number: 19/400 = 4.75% (2026-09-02, 4f20a7e8), scored path `arc_solver.make_solver` (`tools/arc_score.py:29`);
`arc_score.py` ignores its library argument. G2/G5 freeze commits on main: 6bc97430 / 66abb0a1; G2's
freeze is recorded incomplete, so `arcgrid` is appended as a dated amendment that says so. No ARC data on the cloud
box (`data/` gitignored): "not runnable" records data presence; the frozen A6 lists carry a data hash.

**N1 re-based (B-4, B-5, HIGH).** The pluggable input path is `Brain(percept_source=..., input_map=...)` with
`EncoderInput` (`engine/brain.py:450, 476-480`; flat frame of declared width, d_in = 9,000 for 30x30x10); the
N-MNIST encoder is a fixed checkpoint, a model only. Every percept reaches the reservoir at width 64
(`reservoir/recurrent_pool.py:77`; `_drive_reservoir` refuses others, `brain.py:2904-2922`). Per-cell answers cannot
pass through a 64-dim percept, so GA/GB must state where per-cell state lives (a cell-indexed readout off a wider layer)
and carry a bottleneck red. Owned by the thread "Make the brain read and produce grids".

**N2 re-based (B-3, HIGH).** The posed-reader path refuses any label set but the 9 intents
(`readout/posed_problem.py:326-330, 488`). GB is a NEW reader class with its own 10-colour label set and a dated G5
amendment; it is not a posed reader. Output-size interface designed into GB from A0; until A5 size = input size is
supplied by construction and recorded (A Q1).

**N3 re-based (B-2, HIGH).** `sealed_exam` re-reads the split each epoch and needs 10 stable reads, one answer per
probe (`sealed_exam.py:184-195`). GC specifies: epoch reads on DEMO pairs only; the test input read ONCE, learning
off, two attempts, scored by `arc_bench` semantics in the scorer; problems resolve through `problem_generator`
(`sealed_exam.py:149-151`). The wire's string field carries grids in ArcExpert's existing text form
(`reasoning/reasoning_cortex.py:295-296`; P2).

**Chance and trivial solvers (A-1, HIGH).** A fixed baseline set: echo, constant (first demo output), demo colour
map, most-common-colour fill, random from the demo palette with 2 attempts; symbolic `arc_solver` at DSL depth 1 as
a ceiling reference only. The scorer DROPS any generated task a non-symbolic baseline solves. Each level: n >= 20
tasks; k set in advance by a one-sided binomial test against the best baseline's measured rate.

**Second attempt (A-2, HIGH).** Attempt 2 comes from the brain's own readout by a rule fixed in advance (flip the
least-confident cell); never a baseline's output. pass@1 reported beside pass@2.

**Memorisation guard (A-3, HIGH).** Every scored test input contains at least one (position, colour) pair absent
from its demos; the test output differs from the test input and from every demo output.

**G-a defined (A-4, HIGH).** "Re-solved cold" = the task's demos shown again with learning OFF, then the test input
read once (no stored task cue assumed). A-levels are marked committed (A0-A2: learning stays on the sitting brain)
or fork (A3+, one composite per ledger until amendment (h)); the cumulative re-read covers committed levels only.

**Generator (A-5, B-8, MEDIUM).** New build work: no task generator exists (only 3 hand-built tasks,
`arc_solver.py` ~964); the DSL lacks shift and row-majority. A family = a program template; teach and scored tasks are
separated by program instance and seed, with the scorer drawing scored seeds the brain never sees; duplicates removed
by program equivalence; the demos must pick out the program uniquely among DSL programs up to depth k. Primitive
set per level named at that level's pre-registration (e.g. A1 `_fit_colormap`/`_apply_map` :713/:730; A2 `_rot90`
:210, `_flip_h` :222, `_transpose` :230 plus a new shift). `arc_solver`'s score on each generated set is reported:
it searches the same DSL and solves them by construction.

**A6 leak (A-6, MEDIUM).** The DSL was built looking at ARC-AGI-1 training tasks, so A6 is labelled DEVELOPMENT.
New **A6b**: the same size filter on the EVALUATION split, frozen with a data hash before any read = the first counted
real milestone, before A7.

**Mapping and blockers (A-7, MEDIUM).** A3 (neighbourhood rules) needs A2 and GB, not L7-L8. A4 needs L9, blocked on
amendment (h). Added "blocked by": A0-A1 by GA/GB/GC (not built); A2+ also by G3's F5 lift and O4 where growth is
needed; A4 by amendment (h). Honest expectation: the A-track does not pass A0 until GA, GB and GC are built.

**Planted positive control at A0 (A-10).** A planted readout writing the known answer must score 100%, else the read
does not count.

**Progress metrics (A-9).** "Output size right" reported beside "output size = input size"; cell accuracy beside the
echo baseline and labelled "not the ARC score".

**New choice points (A-8).**
- C7. How the symbolic `arc_solver` counts: engine alone / symbolic alone / both together, all three reported.
  P4c/P6 treat every build as part of the brain; the recommendation is to report all three and make the LEARNING
  path's own number the yardstick, because the goal is that the brain learns, not that a hand-written search scores.
- C8. A fixed per-task compute cap (demo epochs and ticks), set per level in advance (RECOMMENDED), so runs compare.
- C9. Attempt-2 rule as above (RECOMMENDED).

## 9. r2 folds (round 2, lenses A+B combined, CONFIRM WITH CHANGES; applied)

- **k not degenerate (HIGH).** The best baseline's rate is measured on the generator's draw BEFORE the drop, per
  level, and k is set by the one-sided binomial test against that rate AND a pre-set floor k/n >= 0.5 (whichever is
  higher), n >= 20, for A1-A5.
- **G-e limited (HIGH).** The fresh-process restart re-solve covers committed levels only (A0-A2), like G-a. A
  learning-OFF demo replay is allowed in both G-a and G-e; "no reteaching" means no learning, not no demos.
- **Section 1 pointers.** N1's "feeds the reservoir like any percept" on the N-MNIST path and C2's encoder
  recommendation are superseded: C2 now reads "a grid percept on `percept_source` + `EncoderInput`
  (`sensorimotor/eprop_shd.py:434`), with a cell-indexed readout off a wider layer (section 8)". N2's "a posed problem
  with 10 labels" is superseded by GB = a new reader class.
- **Section 2 alignment.** G-d's baseline list = section 8's fixed set. Train/test separation is by program instance
  and seed (section 8), not by family, so A1's single family can be taught and scored.
- **Attempt 2.** The least-confident cell (lowest top-1 minus top-2 margin; ties broken by row-major order) takes its
  second-ranked colour. When the predicted size is wrong, attempt 2 uses the second-ranked size with each cell's
  top colour.
- The "library deleted" remark is narrowed to: `arc_score.py` ignores its library argument (`DEPTH_CEILINGS.md:83`).

## 10. Dated note 2026-12-15 21:32Z: the grid interface as planned (grid thread, branch claude/project-thread-ajo5rg)

Planned names (sha to follow): `readout/grid_answer.py` `grid_frame(grid, r, c)` (one percept per cell: one-hot of
the cell and its 4 neighbours, 55 lines, through an `EncoderInput` 64x55 selection, so it enters the reservoir at
width 64); `Brain.answer_grid_task(demos, test_inputs, *, arm="reservoir")` -> attempt 1, attempt 2, per-cell
confidence, learning off on tests; `GridReader` (own class, OnlineReadout's delta rule); output shape v1 = input
shape if every demo keeps it, else the one shared demo output shape, else refused; attempt 2 = section 9's rule;
arm "percept" (reader on the 64-wide percept, no reservoir) as a control.

Consequences for the A-track (recorded before any A-level read):
- Every A-level reports BOTH arms. A level passed only by the percept arm credits the grid reader, not the reservoir;
  the reservoir is credited only where the reservoir arm passes (P3/G1 neuter logic).
- The grid thread's dev finding (toy 3x3 recolour, 5 demos: reservoir arm 49% cells, 0/20 exact; percept arm 98%
  cells, 17/20 exact; the reservoir state decodes 100% with 1000 samples) predicts the reservoir arm fails A0/A1 today
  as a few-shot reading gap, not an interface bug. Stated here as the pre-data expectation.
- Its neighbourhood percept (cell + 4 neighbours) makes A1 colour maps and some A3 neighbourhood rules local; A2
  position rules (flip, rotate, shift) need information from distant cells and are not local to that percept, so A2
  is where the percept arm is expected to stop.

## 11. RULING 2026-12-15 21:33:40Z (Luan, decision card): C1 = "ARC as target, keep engine gates"

The option's text as Luan read it: "ARC-shaped levels (3x3 grids up to real ARC) become the yardstick; the engine
checks stay as gates; three new plan rows for grid in, grid out and the ARC task format." So C1 (a) and C3 (add rows
GA, GB, GC) are ruled. C2, C4-C9 proceed as recommended (section 6, 8, 9) under the Dec 11 rule. Next: dated plan lines
for GA/GB/GC (via the coordinator), the L-track gates pre-registration, then A0/A1's pre-registration pinned to the
grid interface's sha.

## 12. Dated correction 2026-12-15 ~21:40Z: grid input does not use `percept_source`

Section 8 (N1) and section 9 (C2) said the grid enters through `percept_source` + `EncoderInput`. Superseded by the
grid thread's design (`grid-io-DESIGN-1215.md` r1): a new `input_map`-shaped schema `grid.cell5.v1` (64 wide) feeds
a COPY of the brain's reservoir directly; not `percept_source` and not the wake tick (the wake path discards the
reservoir state the reader needs and would count grid cells as wake percepts). Plan row GA reworded to match.

## 13. Dated amendment 2026-12-15 ~22:00Z: in-family baselines are ceilings (generator design r1, lens A F1)

Section 8's "The scorer DROPS any generated task a non-symbolic baseline solves" and section 9's "best baseline's
rate" are narrowed: a baseline whose program lies inside the level's own family set is reported as a CEILING, never a
drop reason and never the rate k is set against. At A1 this is "demo colour map" (it is A1's program, so the drop rule
would otherwise remove every A1 task). k at each level is set against the best NON-ceiling baseline's pre-drop rate
(measured on draws that passed determinacy, no-identity and memorisation rules), with the floor k/n >= 0.5 unchanged.
Details: `arc-task-generator-DESIGN-1215.md` section 9.

## 14. Dated amendment 2026-12-15 ~22:10Z: generator wording (generator design r2, lens A round 2)

Section 8's generator paragraph is narrowed in three places: (1) "the demos must pick out the program uniquely among
DSL programs up to depth k" now reads "uniquely within the checker's candidate set C" (`arc-task-generator-DESIGN-1215.md`
section 10); (2) "plus a new shift" and "it searches the same DSL and solves them by construction" now read: the
shift is a private scorer-side primitive, NOT added to the DSL, so `arc_solver` has no shift and misses A2 shift
tasks (known gap, reported); (3) the ceiling "symbolic `arc_solver` at DSL depth 1" now reads "full-DSL symbolic
ceiling, `make_solver(time_budget=None)`".

## 15. Dated amendment 2026-12-15 ~22:30Z: A0-A1 are "stateless" as built (A0/A1 prereg r1)

The grid interface (grid branch d62db105e) teaches a fresh reader per task on a reservoir copy and keeps nothing.
Section 8's "committed (A0-A2)" is narrowed: A0-A1 are STATELESS; G-a and G-e are not applicable to them and their
passes are labelled "(stateless, G-a/G-e N/A)". They join the cumulative re-solve set by dated line once a kept grid
reader lands (P4b owed by the grid thread). A2 keeps its committed status until its own prereg.

## 16. Dated amendment 2026-12-15 ~22:05Z: no training for the benchmark (Luan's direction)

Luan 2026-12-15 21:58:55Z: "Do not train the brain for the benchmark but rather refine a solution using the engine to
help it solve problems dynamically." Reading (coordinator's and this thread's, not Luan's words): ARC stays the
yardstick; nothing in the brain is fitted to it. The brain works each task out at test time from that task's own
demos, using the general engine (select existing units first, grow only if needed, compose, never forget).

Rules added (they govern every A-level, every pre-registration under this design, and the generator):

- **N-1. No teach stream.** No generator task, ARC task or ARC-like fixture is ever presented with learning on, except
  a task's OWN demos while that task is being answered. The generator's `teach` stream (section 8 A-5, section 9
  "Train/test separation", generator design section 4) is RETIRED: it is never used to teach the brain. Section 2's
  line "generator families used for teaching at a level never supply that level's scored tasks" is replaced by N-1.
- **N-2. Pins are not fitted to ARC-shaped data.** No interface or engine value (reader rule, reservoir form, pass
  cap, shape rule, thresholds) is chosen, tuned or re-tuned by its score on generator tasks, ARC tasks or ARC-like
  fixtures. Values are fixed on engine grounds before any A-level read. Disclosed exception, already made: the grid
  thread chose "carriers reset before every cell" from a one-seed pilot on three toy rules (grid-io-DESIGN-1215.md
  section 3). It stays frozen as built and is labelled "chosen on a toy grid pilot (disclosed)"; it is never re-tuned,
  and no A-level stream overlaps the pilot's grids. Any later change to a pin goes through a dated amendment that
  states its engine reason, and all A-level reads before it are reported as a separate block.
- **N-3. No sweeps on the yardstick.** Dial sweeps and break points belong to the L-track (engine problems). A-levels
  are read once per pre-registered stream; no A-level result is used to pick a setting.
- **N-4. ARC training split is a report, not development.** Section 8's A-6 "A6 labelled DEVELOPMENT" now reads:
  A6 is read once and REPORTED; it is never used to choose or change anything. A6b (evaluation split) stays the first
  counted real milestone. The ARC-AGI-2 and evaluation splits are never read before their own frozen pre-registration.
- **N-5. Carry only what the brain built itself.** Where later levels carry knowledge across tasks (A4 composition,
  G-a, G-e), the only knowledge carried is what the brain built while answering earlier tasks from their own demos at
  test time (no test outputs, no labels beyond demos, no offline pass over a task set). Every carried read is
  reported beside a no-carry twin on the same tasks.
- **N-6. Symbolic number stays a ceiling.** `arc_solver` (written by looking at ARC-AGI-1 training tasks) is reported
  as the full-DSL ceiling only; never the engine's number, never mixed into the engine's answer path (C7: all three
  reported, the learning path's own number is the yardstick).

Compliance of what exists today:

| Part | Status under N-1..N-6 |
|---|---|
| Grid interface as built (fresh reader per task, learns only that task's demos, answers with learning off) | complies (this IS "solve dynamically") |
| A0/A1 prereg r2 (stateless, no teach tasks, planted controls, p0 draw on a separate stream) | complies; adds N-2's disclosure label and N-1's red |
| Task generator (scored stream, p0 stream, leakage guard) | complies except the `teach` stream name: kept only as a leakage test input, never a teaching source (N-1) |
| Reservoir form "reset per cell" | disclosed exception under N-2, frozen |
| L-track engine gates (G2 taught problems, G5/G10 problems) | comply: they are engine problems, not ARC-shaped |
| Section 8 A-5 teach/scored split, section 2 separation line, section 8 A-6 | changed by N-1 and N-4 above |

## 17. Section 16 folds (lenses A and B on section 16; both CONFIRM WITH CHANGES; applied) + Luan 22:00:47Z

Luan 2026-12-15 22:00:47Z: "The goal is for the brain to be a step towards true AGI and Recursive Self Improvement
using the SNDL Engine." This restates the final goal: the A-levels measure the engine's general abilities and are
not an end in themselves. Every rule below serves that reading.

- **N-7. The real-ARC number is read once per split (A-1, HIGH).** Section 3's "run at A0, A2, A4, A6 and every later
  level" is withdrawn. Until A6b, the real-ARC number is "not run". Each real split (training for A6, evaluation for
  A6b/A7, ARC-AGI-2 for A8) is read ONCE, under its own frozen pre-registration. `tools/arc_score.py` is asked
  (grid thread) to refuse the evaluation split without a `--prereg` file.
- **N-1 exemption, by name (A-2, HIGH).** The A0/A1 reservoir-arm plumbing control (ridge and capped teach on demos
  plus the test pair) runs on a DISCARDED reservoir copy in the scorer's process, never on the answer path, and never
  informs a pin; red (j) whitelists it by name. It is a check of the instrument, not teaching.
- **N-8. No development by proxy (A-3, HIGH).** An A-level is re-read only after an engine change that turned an
  L-track red green (an engine reason, e.g. G5 few-shot reading), recorded by dated line. A per-level reads ledger is
  kept and its count is reported beside every A-level result. An A-level FAIL alone never starts a change.
- **N-2 tightened (A-4, B-3, B-5).** The reset-per-cell pilot used "recolour v+3 mod 10", an A1-family rule, so
  disclosure alone is not enough. The choice is RE-MADE on an engine ground, by the grid thread: a cell's percept must
  not depend on the arbitrary scan order (red: a permuted scan order gives identical answers); the pilot numbers stay
  as disclosure, with the pilot's grids and seed committed. Every interface value's source is listed in grid-io-DESIGN
  section 6 under N-2: MAX_PASSES = 40 (source owed), the 4-neighbour frame (decode pilot on random cells, not
  ARC-shaped), `MU = 1.0` (laminar's value, online_readout.py:63), `PD_POOL_CONFIG` (G5 Part D engine tuning), the
  shape and attempt-2 rules (hand-set ARC-format conventions, never scored).
- **N-5 tightened (A-5).** (a) What is kept from a task is chosen by the brain's own demo-solved check, never by the
  scorer's verdict (that would leak test outputs). (b) Every task carried from is itself a scored read; no unscored
  warm-up tasks. (c) Pending Luan's card (below): whether carry from generated ARC-shaped tasks may reach the real-ARC
  headline.
- **`arcgrid` (A-6).** G2's `arcgrid` problems only ever use the per-task answer path; the L-track's engine problems
  stay non-ARC.
- **Teach refusal by allow-list (B-1, B-4).** `arc_task_gen` accepts only streams ("scored", "predrop", "selfcheck");
  "teach" only inside the leakage red. Both `generate` and `predrop_rate` check it; reds cover "Teach", "teach ",
  "train", "dev". A guard at the brain's teach calls refusing generator-marked grids is owed with the A-level runner.
- **ArcExpert on the live chat path (B-2, MEDIUM).** LiveBrain's reasoning bridge (on by default, live_brain.py:104,
  :880) routes chat through the reasoning cortex to ArcExpert (reasoning_cortex.py:292, :338, :1016), so a chat line
  starting "arc:" gets a symbolic `arc_solver` answer from the brain. Under N-6 an A-level refuses any answer from that
  source (the runner calls only `Brain.answer_grid_task`); whether ArcExpert stays on the default chat roster is routed
  to the coordinator (not this thread's code).
- **N-6 by structure (B-6).** `tools/arc_score.py` moves its top-level `make_solver` import into the non-engine
  branch (grid thread).

Open for Luan (decision card): whether the headline real-ARC number may come from a brain carrying what it built on
generated ARC-shaped tasks (A1-A5), or must come from a brain carrying nothing from ARC-shaped tasks with the carried
number beside it. Recommended: the latter (a clean measure of general ability); the carried gain is reported as the
self-improvement measure.

## 18. RULING 2026-12-15 22:14:47Z (Luan, decision card): "Clean score first, practice beside"

Card text: the headline ARC number comes from a brain that carries nothing from the generated ARC-like puzzles; the
score after practising on them is reported beside it as the self-improvement gain. So N-5 (c) is settled: every
real-ARC read (A6, A6b, A7, A8) runs a CLEAN arm (a brain with nothing carried from any ARC-shaped task; engine-problem
learning from the L-track is allowed, it is not ARC-shaped) as the headline, and a CARRIED arm (keeping only what it
built itself on scored A1-A5 tasks under N-5 (a)-(b)) reported beside; carried minus clean = the self-improvement gain.

## 19. Dated amendment 2026-12-21: a "dev" generator stream (R3 lens folds)

Section 17's allow-list widens by one stream: `arc_task_gen` now accepts ("scored", "predrop", "selfcheck", "dev").
"dev" exists only so a development read of the A-level runner never exposes a scored draw (the first DEV read on
2026-12-21 drew A1 from "scored" seed 0; that seed is DEV-EXPOSED and can never be counted). It is not a teaching
source: N-1 stands, no stream is taught, and the runner refuses any task whose id is not from the level's own source
(A0 fixtures; A1 "dev" for a development read, "scored" for a counted one; red (j)). The section 17 refusal reds now
cover "Teach", "teach ", "train", "Dev"; a new red shows the "dev" and "scored" draws share no task at seeds 0 and 7.
Still owed: the guard at the brain's teach calls refusing generator-marked grids.

## 20. Dated proposal 2026-12-21 ~10:30Z: the grid rebind under N-1/N-5 (reviewer D's read of PR 108 d5e7d724)

`Brain.rebind_grid_held(limit)` (grid-held-rebind-DESIGN-1221.md) re-teaches held grid readers from their STORED demos
when the reservoir binding changes: in sleep's night block (REBIND_PER_SLEEP per night) and after any step that
changes the reservoir. It runs outside any sitting, on ARC-shaped demos. Proposed ruling:

- **Allowed as N-5 upkeep, on N-1's allow-list by name.** Rebind teaches nothing new: it restores what the brain
  already kept under N-5 (a set it built itself, kept by its own demo-solved check, from a scored task), using
  exactly that task's own stored demos and size rule, never a test output, never another task's demos, never a
  generator stream. It is the same "learn only from a task's own demos" act N-1 allows inside a sitting, repeated
  so a kept skill survives a reservoir change (P4b: never forget). Conditions: (a) only sets admitted under N-5 are
  ever rebound; (b) records are append-only and every rebind is logged (`state()["grid_held_rebind"]`); (c)
  answering never triggers it; (d) a rebind is not a sitting and never produces a score.
- **The CLEAN arm never rebinds.** A CLEAN brain holds no grid set (it carries nothing from ARC-shaped tasks;
  section 18), so `_grid_held` is None and rebind is a no-op. Enforced twice in R3: the runner refuses a counted
  (CLEAN) read whose brain home holds any `grid_readers*.json`, and the examinee refuses if the constructed brain
  holds a grid set (red added).
- **The CARRIED arm** rebinds as upkeep; its sitting records the binding it answered on and whether any held set was
  still pending (`state()["grid_held_pending"]`). A pending set at sitting time is reported beside the CARRIED
  score, never fixed during the sitting.
- **N-2 for the grid pins.** SIZE_RULES (the 6-rule menu), PATIENCE 2 and MAX_PASSES 40 must be stated in the grid
  design, with its sha, as fixed by design reasoning before any A-level or ARC-shaped read; the grid thread is adding
  that line and A0/A1 prereg section 18 will cite it at the next re-pin (PR 108's head is expected to move once more).
  Until then the label "interface moved after an A1-family toy" (prereg section 18) stays on every A-read.

## 21. Section 20 folds (lenses A and B on 47fec4ed9, both CONFIRM WITH CHANGES; these lines win over 20)

- **Condition (a) is not checkable today, so rebind is allowed only on stamped records.** `HeldSet.keep` stores no
  source (stream, level, seed, sitting, ledger row), and `Brain.answer_grid_task(carry=True)` is open to any caller
  (dev reads, fixtures, play, chat). So N-5 (b) ("carried only from scored reads") is not enforced. Ruling: rebind
  counts as N-5 upkeep ONLY for held records stamped with their source and admitted from a scored stream. Owed by
  the grid thread (routed): a source stamp on every kept record; carry refuses any task not from the scored stream;
  rebind skips and reports (never deletes) unstamped records; a red showing a "dev" draw can never be carried. Until
  that lands, no held set may enter a CARRIED sitting, so no CARRIED read can run.
- **Not quite "the same act".** Per the grid lens fold H2, a rebind teaches without the plateau stop, so it can keep
  a reader a waking answer would have stopped short of (rb16). It stays upkeep of the task's own demos, but the
  difference is stated, and a rebound reader's later CARRIED answers are labelled "rebound (no plateau)".
- **Where the held set lives.** It is a named-state record `grid_readers.json` inside `<home>/brain_lake.bin` (refused
  records `grid_readers.refused.*` likewise), not a file. R3's CLEAN guard now reads the lake with an explicit path
  (no sidecar rename) plus any unimported `<home>/grid_readers.json` sidecar; the earlier file glob could never
  fire. The examinee's `_grid_held` check is a tripwire only: CLEAN is guaranteed by `persist=False` (no held set
  restored) plus `carry=False` (nothing kept during the sitting).
- **CLEAN vs CARRIED is explicit.** R3's counted reads are the CLEAN arm only; the guard is named as CLEAN's. A
  CARRIED arm needs its own amendment and runner argument and is blocked by the first bullet.
- **(d) red owed:** a sitting reports pending sets but never rebinds, and no night block runs mid-sitting. (b) is held
  by the grid flush rules (head-exact); (c) by the grid red RB11.
