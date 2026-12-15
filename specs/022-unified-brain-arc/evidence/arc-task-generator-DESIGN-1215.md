# Synthetic ARC task generator for A1-A2 (plan row GC) -- DESIGN r0, 2026-12-15

Status: DESIGN DRAFT r0. Text only, nothing built. Serves plan row GC (T145, PR 106) and the A-track of
`engine-test-ladder-ARC-RECUT-DESIGN-1215.md` (sections 8, 9, 12 govern). Luan's ruling 2026-12-15 21:33:40Z
("ARC as target, keep engine gates"); details under the Dec 11 rule.

## 1. What it makes

Seeded ARC-format tasks (`{"train": [{"input", "output"}...], "test": [{"input", "output"}]}`, the same JSON
`reasoning/arc_bench.py` loads), from program templates built on the repo's DSL (`reasoning/arc_solver.py` `_BASE`
:542-605 and the fitted colour map `_fit_colormap` / `_apply_map` :713/:730; P2: no second DSL). The program of every
task is held by the SCORER only: the module lives scorer-side, and a static red forbids the examinee adapter from
importing it (as exam C-6).

## 2. Families (program templates) per level

| Level | Family | Template | Grid | Primitives |
|---|---|---|---|---|
| A1 | colour map | out = map(in), map a random injective map on the colours present, at least 2 colours changed | 2x2-3x3 | `_apply_map` |
| A2 | geometric | out = g(in), g in {rot90, rot180, rot270, flip_h, flip_v, transpose} | 3x3 | `_rot90` :210, `_rot180`, `_rot270`, `_flip_h` :222, `_flip_v`, `_transpose` :230 |
| A2 | shift | out = in shifted by (dr, dc) in {(0,±1), (±1,0)}, vacated cells filled with background 0 | 3x3 | NEW primitive `_shift` (owed; added to the DSL by dated line, appended, never reordered, so `arc_solver`'s own number is unaffected until it is re-scored) |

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
