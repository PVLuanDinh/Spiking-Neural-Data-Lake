# Synthetic ARC task generator for A1-A2 (plan row GC) -- DESIGN r2, 2026-12-15

Status: DESIGN DRAFT r2 (r0 + lens A/B round-1 folds in section 9 and round-2 folds in section 10, which GOVERN where it differs from sections 1-8). Text only, nothing built. Serves plan row GC (T145, PR 106) and the A-track of
`engine-test-ladder-ARC-RECUT-DESIGN-1215.md` (sections 8, 9, 12 govern). Luan's ruling 2026-12-15 21:33:40Z
("ARC as target, keep engine gates"); details under the Dec 11 rule.

## 1. What it makes

Seeded ARC-format tasks (`{"train": [{"input", "output"}...], "test": [{"input", "output"}]}`, the same JSON
`reasoning/arc_bench.py` loads), from program templates built on the repo's DSL (`reasoning/arc_solver.py` `_BASE`
:542-604 and the fitted colour map `_fit_colormap` / `_apply_map` :713/:730; P2: no second DSL). The program of every
task is held by the SCORER only: the module lives scorer-side, and a static red forbids the examinee adapter from
importing it (as exam C-6).

## 2. Families (program templates) per level

| Level | Family | Template | Grid | Primitives |
|---|---|---|---|---|
| A1 | colour map | out = map(in), map a random injective map on the colours present, at least 2 colours changed | 2x2-3x3 | `_apply_map` |
| A2 | geometric | out = g(in), g in {rot90, rot180, rot270, flip_h, flip_v, transpose} | 3x3 | `_rot90` :210, `_rot180`, `_rot270`, `_flip_h` :222, `_flip_v`, `_transpose` :230 |
| A2 | shift | out = in shifted by (dr, dc) in {(0,±1), (±1,0)}, vacated cells filled with background 0 | 3x3 | `_shift` private to `arc_task_gen`, scorer-side; NOT added to the DSL (section 9, B-1) |

Defaults: 3 demo pairs, 1 test input per task; colours 0-9; background 0 at least 30% of cells for A2 (so shifts and
flips are visible); grids drawn uniformly otherwise.

## 3. Acceptance rules for one generated task (all checked by the scorer, in this order)

1. **Determinacy.** The demos pick out the program uniquely within the level's family set AND among depth <= 2
   compositions of the A1-A2 primitives: any other candidate that fits all demos must give the same test output, else
   redraw. (For A1: every colour in the test input appears in some demo input.)
2. **No identity.** Test output != test input, != every demo output; no test input is invariant under the program.
3. **Memorisation guard.** The test input contains at least one (position, colour) pair absent from all demo inputs.
4. **Baselines.** The fixed set (echo, constant = first demo output, demo colour map, most-common-colour fill, random
   from the demo palette with 2 attempts) is run; their solve rate is recorded on the RAW draw; a task any of them
   solves is dropped (re-cut section 9: k is set against the pre-drop rate with floor k/n >= 0.5).
5. **Program equivalence dedupe.** Two tasks whose programs agree on every grid of both tasks count as one family
   member (e.g. rot180 == flip_h then flip_v).
6. Redraw cap 10,000 per task; a cap hit is a named refusal, never a silent skip.

## 4. Teach vs scored separation

- Streams: teach tasks `random.Random(f"arc.gen.teach:{level}:{seed}")`, scored tasks
  `random.Random(f"arc.gen.scored:{level}:{seed}")`. Scored seeds come from the board and are never used for teaching.
- A scored task's (program, every input grid) never equals a teach task's of the same level (checked).
- Separation is by program INSTANCE and seed, not by family (so A1's single family can be taught and scored).
- n >= 20 scored tasks per level per seed set.

## 5. Reported beside every generated set

`arc_solver`'s score on the set (it searches the same DSL, so it is expected to solve most of them; this is the
symbolic ceiling, never the engine's number); each baseline's pre-drop rate; redraw counts per rule.

## 6. Reds (before any use)

(a) determinism: same seed -> byte-identical task JSON; (b) every accepted task passes rules 1-5 re-checked
independently; (c) a planted ambiguous task (two programs fit the demos with different test outputs) is refused;
(d) a planted echo-solvable task is dropped; (e) teach/scored overlap planted -> refused; (f) the examinee adapter
importing this module fails the static red; (g) `_shift` round-trip and edge fill.

## 7. Build owner and order

This thread builds `instruments/arc_task_gen.py` after the lenses confirm, stacked on PR 106's branch. A0 uses
hand-checked fixtures from A1's family; A1/A2 pre-registrations name the generator sha.

## 8. Questions for the lenses

- Q1. Is depth <= 2 enough for determinacy at A1-A2?
- Q2. Is the 30% background floor right for A2, or should it be a dial?
- Q3. Should A1 include non-injective maps (two colours to one)?

## 9. r1 folds (lens A design, lens B code-as-built, round 1 on r0; both CONFIRM WITH CHANGES; applied)

**DSL untouched (B-1, blocker).** `_shift` is NOT added to `arc_solver._BASE`. Appending a primitive changes
`synthesize`'s breadth-first search under its shared `node_budget=4000` (`_pool` :758, search :771-858, cut :827),
so solved sets on `arc_bench` and the governed consumer `reasoning_cortex.py:338` could move, and the `_BASE` comment
(:538-540) and `docs/GF_PERCEPTION_INDUCTION_RESEARCH.md:86-88` forbid hand-authored additions. `_shift` (and the
checker-only wrap shift below) are private to `instruments/arc_task_gen.py`, scorer-side. Known gap, stated in
section 5's report: `arc_solver` has no shift, so its ceiling misses A2 shift tasks. Any `_BASE` change is its own
design with a before/after `arc_bench` score. Cites corrected: `_BASE` :542-604; `_rot180` :214, `_rot270` :218,
`_flip_v` :226. `_apply_map` applies any dict (colours outside the map unchanged); `_fit_colormap` returns None for an
identity map, matching rule 2.

**A1 family baseline is a ceiling, not a drop (A-F1, HIGH).** The "demo colour map" baseline IS A1's program, and
rule 1 guarantees every test colour is in a demo, so it solves every A1 task and the drop rule would empty A1. Rule:
a baseline whose program lies inside the level's own family set is reported as a CEILING (like `arc_solver`), never a
drop reason and never the rate k is set against. For A1 that is "demo colour map"; for A2 none of the fixed set is
in-family. Recorded as a dated amendment line in the re-cut design (section 13 there).

**Counting (A-F2, HIGH).** A2 has 6 geometric + 4 unit-shift programs. Rule 5 canonicalises programs (by their
outputs on a fixed set of 16 seeded probe grids, stream `arc.gen.probe`) for REPORTING only; n counts task instances
(n >= 20), and per-program counts are reported beside the score.

**Teach/scored separation at grid level (A-F3, HIGH).** Replaces section 4's tuple check: no scored input grid (demo
or test) and no scored test output appears anywhere in the same level's teach tasks, under any program (red (e)).

**Rule order and the pre-drop rate (A-F4).** Rules run 1, 2, 3, 5, 4, 6. The "pre-drop rate" of re-cut section 9 is
each non-ceiling baseline's solve rate on draws that passed rules 1-3. The random baseline is seeded per task
(`arc.gen.baseline:{level}:{seed}:{task}`) and the seed recorded.

**Determinacy, exactly (A-F5, A-Q1).** Candidate set C, enumerated and its size recorded: compositions of up to 3
steps from {identity, the 8 symmetries of the square, unit shifts (0,±1),(±1,0) with fill 0, unit WRAP shifts
(checker-only distractor, never a family program)}, each with an optional fitted colour map before or after. Depth 3
covers diagonal and 2-step shifts (symmetries + colour maps are closed under composition). A task is accepted only
if every candidate fitting all demos gives the same test output. The wrap distractor catches demos where the exiting
edge is all background ("fill" and "wrap" look the same). Wording: this is determinacy WITHIN C, not within the whole
DSL; `arc_solver` searches 60 base primitives plus fitted/minted ones, so other programs (`mirror_*`, `gravity_*`)
may fit the same demos. The reported `arc_solver` number is labelled "full-DSL symbolic ceiling".

**Visibility (A-Q2).** The 30% background floor stays fixed, pre-registered, not a dial. Added check: the program's
effect is visible in every demo (shift: some non-background cell leaves the grid; symmetry: demo input not invariant
under it; colour map: every changed colour present).

**Rule 2 (A-F6).** Reads: test output != test input; test output != every demo output; every demo pair has
output != input.

**A1 maps (A-Q3).** Injective only at A1. Non-injective maps, if wanted, come later as a dated A1b family.

**Reds (A-F5, B-5).** (b) re-checks rules 1-5 with a SECOND, independent implementation of the primitives in the test
file (plain nested lists), so a shared bug cannot pass both. (f) the static examinee-import red is NEW work (no such
check exists on main; `sealed_exam.py` has none, and "exam C-6" is not on main). (h) NEW: an A1 task is never dropped
for the in-family baseline.

**Gate edits the build makes (B-4).** `"arc_task_gen"` added to REGIONS in `src/snn_data_lake/__init__.py` beside
`problem_generator` (:323) and `sealed_exam` (:410); a `gates/dormancy_gate.py` EXEMPT `"permanent"` row with a RETIRE
CONDITION, modelled on `sealed_exam`'s (:1219); `tests/test_g8_move_gate.py:263` `len(S._MOVED)` bumped from the
branch's value (364 today) by one, with a dated comment line. Nothing pins `_BASE`'s length (the :1016-1023
self-check compares a prefix; `arc_diagnostic` is not on main, so the :540 comment is stale): no test breaks, but B-1
stands on search and policy grounds.

**Shape (B-6).** Task JSON matches `arc_bench.score_task` (:72-73); the scorer calls `score_task(make_solver(), task)`
directly; files only when `load_tasks` needs `<id>.json` in a split dir.

## 10. r2 folds (lens A and lens B, round 2 on r1; both CONFIRM WITH CHANGES; applied)

**Leakage covers everything learned before the read (A-1).** No scored test input or test output equals ANY grid
presented with learning on before that read: teach tasks, earlier scored tasks' demos, lower committed levels, and the
A0 fixtures. Red (e) plants each of the four and requires refusal.

**C written exactly (A-2, B-5).** C = `map_after ∘ word ∘ map_before`, where `word` is up to 3 moves from 16 base
moves (the 7 non-identity symmetries of the square, 4 unit fill-0 shifts, 4 unit wrap shifts, plus identity, with
the anti-transpose and the wrap shifts private to the checker, distractors only), and each map is absent or the unique
map fitted cell-wise on all demos. A fitted map undefined on a test colour = ambiguous, redraw. |C| is recorded.

**Grid types (B-2).** `_flip_v` returns a list, the others tuples. Every grid is normalised with `arc_solver._tup`
(:86) before any compare, hash or JSON dump. New red (i): a flip_v identity task (symmetric input) is refused by rule 2.

**Ceiling is machine-independent (B-1).** The `arc_solver` ceiling is reported with `make_solver(time_budget=None)`
and the node budget recorded (as its own determinism check at :1055).

**Visibility inside rule 2 (A-5).** The section 9 visibility check is part of rule 2, so it runs before the pre-drop
rate is measured.

**Not a second DSL (A-6, B-6).** Section 1's "P2: no second DSL" holds because `_shift`, the wrap shift, the
anti-transpose and red (b)'s second implementation are scorer-side checker primitives: the engine never sees or uses
them, and they are never a solving vocabulary.

**Red (c) adds fill-vs-wrap (A-7).** A planted shift task whose exiting edge is all background in every demo is
refused as ambiguous.

**A2 program mix (A-8).** Stratified: the 10 A2 programs are drawn in a seeded round-robin (stream
`arc.gen.scored:A2:{seed}`), so n = 20 gives 2 tasks per program; per-program results reported.

**A1's k is the floor (A-4).** With the colour-map ceiling set aside, the other A1 baselines score near 0 (echo and
constant fail by rule 2; random about 1%), so k = 10 of 20 comes from the floor k/n >= 0.5. A1's pre-registration
says so and prints the 100% ceiling beside k.

**Import (B-7, info).** A top-level `from ..reasoning import arc_solver` needs no import-manifest row (only
exception-swallowed imports are flagged).

## 11. Built 2026-12-15 (dated note)

`instruments/arc_task_gen.py` + `tests/test_arc_task_gen.py` (13 reds incl. the independent re-implementation for red
(b)). C is computed as distinct position maps of words of up to 3 of the 16 moves: |C| = 57 (2x2), 208 (2x3, 3x2), 405
(3x3). The free fill symbol of a shift inside C stands for map_before (its colour is fitted). Gate edits: REGIONS,
`run_selfchecks.py`, dormancy EXEMPT row, move gate 365. "17 base moves" in section 10 corrected to 16 (identity, 7
other symmetries, 4 fill shifts, 4 wrap shifts).

Build folds (lens A + lens B code reads on 03f623bc0, both CONFIRM WITH CHANGES; applied):
- Leakage within a call: each accepted task's demo grids join `learned` as the call proceeds (lens B measured 11 of
  60 sets repeating an earlier demo before the fix); red (e) plants teach, earlier scored, lower-level and fixture
  grids; new red checks 30 seeds x 2 levels.
- Pre-drop hits are counted on draws passing rules 1-3, before the leak check (as section 9 says).
- A2 programs come in seeded shuffled blocks of 10 (stream `arc.gen.order:...`); the examinee view carries an opaque
  id (`task-<crc32>`), never the level, seed or index.
- `predrop_rate(level, stream, seed, draws)` is the p0 draw of the A0/A1 prereg (draws passing rules 1-3, no drop).
- `symbolic_ceiling(tasks)` = full-DSL `arc_solver` with `time_budget=None`, node budget recorded (A2 seed 1: 12 of
  20, the 8 shift tasks missed as expected).
- Baselines: most-common-colour fill restored (design rule 4); random draws from the demo OUTPUT colours; baseline
  seed `arc.gen.baseline:{stream}:{level}:{seed}:{draw}` recorded per task.
- Reds: (a) compares JSON bytes; (b) 10 tasks per level plus a raw-draw agreement check of C against the second
  implementation; (d) asserts exactly one baseline redraw; (f) AST-scans every module outside `instruments/`.

## 12. Dated note 2026-12-15 ~22:05Z: no teach stream (re-cut section 16, N-1)

Following Luan's direction 21:58:55Z ("Do not train the brain for the benchmark ..."), no stream of this generator is
ever used to teach the brain. Section 4's teach stream is retired as a teaching source; `generate` refuses the stream
name "teach" except under the leakage red, which needs a set of grids to plant. Scored and p0 streams only.
