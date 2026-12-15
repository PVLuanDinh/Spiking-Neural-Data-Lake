# Recentring the engine test ladder on ARC-AGI -- DESIGN r0, 2026-12-15

Status: DESIGN DRAFT r0. No run, no seed, no plan row changed. Text only.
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
| N1. Grid input (up to 30x30 cells, 10 colours) | Words only: 52-rank PSP code (`readout/inseparable_problem.py` N_IN 52; the rank code favours later words). A percept path exists for event frames: N-MNIST 34x34x2 e-prop encoder (`sensorimotor/eprop_nmnist.py`), CI-IN encoder, 700-wide grower | A grid percept channel: one ARC grid -> spikes, colour as channels (10 one-hot channels on the 34x34 sensor = 11,560 inputs, or colour coded in latency), position kept. Feeds the reservoir and grower like any percept, under G3's encoding contract ("added features get a separate latency mapping"). The word code cannot carry 900 cells. | NEW row (proposed GA), under G1/G3's encoding contract |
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
| A3 | Two-cell / neighbourhood rules (fill, outline, majority of row) | 3x3-5x5 | A2; L7-L8 (combine solved parts) | as A1 |
| A4 | Compositions of solved A1-A3 rules never seen together (recolour then flip) | 3x3-5x5 | A3; L9 (reuse a solved rule; carried vs amnesic twin) | as A1, AND carried cost < fresh cost (compounding) |
| A5 | Synthetic core-knowledge tasks: objects, counting, gravity, size change | 6x6-10x10 | A4; L10-L11 | as A1; output size answered |
| A6 | Real ARC-AGI-1 training tasks with grids <= 10x10 and same in/out size (a fixed filtered list, frozen before any read) | <= 10x10 | A5; L12 (scale) | pass@2 exact, reported per task |
| A7 | ARC-AGI-1 evaluation, all 400 | <= 30x30 | A6 | the real score |
| A8 | ARC-AGI-2 public evaluation | <= 30x30 | A7 | the real score |
| (report) | ARC-AGI-3 interactive games | - | none | report only (`research/arc_agi/` harness exists) |

Gates at EVERY A-level (not trade-offs, P4b): (G-a) never forget: every task solved at lower levels is re-solved cold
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
  and every later level. Today it cannot run (no N1-N3), so it is recorded as "not runnable", never as 0%.
- The repo's 4.5% (18/400, library off, 2026-08-03) is the symbolic `ArcExpert` program search. It stays reported
  beside, labelled "symbolic solver, not the learning brain", and is never credited to the engine.

## 4. What stays as is (frozen pre-registrations and POLICIES)

- Frozen records are not rewritten: G2 contract (frozen 5e3c2f6e; `arcgrid` is a new kind by dated amendment), G5
  readout variants (frozen 500d3f58; GB is a new row), G1(b)'s selection, CI-IN/CI1 v6/CI0 v3, G3's amendments, D2-CQ,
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
- C4. First real milestone: ARC-AGI-1 small-grid training subset (A6), then ARC-AGI-1 evaluation, then ARC-AGI-2;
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
