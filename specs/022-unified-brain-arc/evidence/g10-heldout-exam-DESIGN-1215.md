# G10 held-out exam (ARC-style, at the brain's own scale) -- DESIGN r0, 2026-12-15

Status: DESIGN DRAFT r0. No run, no seed claimed, nothing toward main. Text only.
Asked by Luan 2026-12-15 21:05Z ("How about using an AGI test to test the brain's learning"), 21:05:54Z ("Start that design").

## 0. What this is, in one paragraph

A small exam that copies ARC's core idea and nothing else: each task has a rule the brain was never taught, a few
labelled examples ("demos"), and a held-out set it never sees labelled. It is scored only on the held-out set, exact
match, pass or fail per task. The rules are built from problems the brain has already solved, so a pass means "it
combined earlier knowledge to solve something new", which is Luan's Dec 6 goal for G10 rung C. Real ARC grids are not
used: the brain reads short word sequences through a 52-rank code and answers from two labels; it cannot read a grid.

## 1. Relation to what exists (P2: no second apparatus)

| Existing piece | Where | How the exam uses it |
|---|---|---|
| G10 rung C criterion (combine earlier solutions; select first, grow only if needed) | `g10-composition-criterion-DRAFT-2026-12-06.md` (main), PR 28 | **The exam is rung C's held-out read**, not a new row. Rung C defines what composition means; it has no held-out split. This adds one. Rung C's co-primary 4 (grow only if needed) is reported per task (section 6). |
| G2 compose kind: `cq.and`, `cq.null`, `cq.projx/projt/nand` | `readout/taught_problems.py` on PR 95's base (G2 2.19/2.20) | Exam tasks are new `compose` problems over the same parts (`ii.xor`, `ii.twin`), same constant cue, same pairing. Today every compose split returns the 8 teach pairs (2.19.7 item 5); the exam needs a real held-out split (section 3). |
| G5 `compose_dev` and its arms INTACT / NEUTER / RESET / TSHUF, planted control | `instruments/g5_part_d2.py`, PR 95 | Same driver and arms. Adds FRESH and a held-out read. |
| G10 cq.and design r3 (Q unit, born-out symmetry breaker, label_1a, out step x2, T240) | `g10-composite-answer-label-DESIGN-1215.md`, PR 92 | The exam inherits these pins unchanged for every rule. The born-out direction is one constant for all rules, so it carries no task information (section 4.3). |
| `sealed_exam.py` (scorer process holds labels; examinee gets pipes only) | main | The scorer holds the drawn rule and the held-out labels. The examinee is never told the rule id. |
| G3 composite budget (`open_composite`), R-PART-CHANGE retention rule | PR 23 / PR 89 | Unchanged: a task's growth is charged by G3's ledger; parts must stay solved (section 5). |
| `tools/arc_score.py` (real ARC, 400 eval tasks, 3.0% with library on) | main, `docs/coverage/Gf.md` | **Not this exam.** It scores the symbolic `ArcExpert` program search, not the engine's learned neurons. It stays a report-only far rung (section 8). |

## 2. What ARC idea is borrowed, and what is not

Borrowed:
1. A task = few demos + held-out test inputs; scored on the held-out inputs only; exact match; an incomplete answer is wrong.
2. Novelty: the rule is never taught as such; it is built from priors the solver already has. ARC's priors are
   "core knowledge"; here they are the parts the brain has already solved.
3. A sealed evaluation set: the scorer, not the examinee, holds the rule and the labels (`sealed_exam`).
4. Efficiency (ARC-AGI-3's idea): cost to solve is counted (taught presentations at the start of the stable run,
   `sealed_exam`'s own counter) and compared with the planted control's cost.

Not borrowed:
- pass@2. With two labels, two attempts always include the right one. One attempt only.
- Grids, colours, objects, many-valued outputs. Not expressible at this scale (section 7).
- Human baselines. The reference is the planted control and a fresh brain.

## 3. Tasks

### 3.1 Rung X1 (first): a new rule over two solved parts, few demos

- Parts: `ii.xor` and `ii.twin`, each solved first on the exam's own copy (their solved status is a precondition, as G5's release check).
- Universe: the 16 pairs (x, t), x and t each one of the 4 texts. Each pair falls in one cell GG / GR / RG / RR named by the parts' TRUE labels.
- Rule: one of the 8 linearly separable two-input functions of the cell that use both parts:
  AND, OR, NAND, NOR, G-and-not-G' (x AND NOT t), (NOT x) AND t, x OR NOT t, NOT x OR t.
  Excluded: constants, the 4 projections/negated projections (one part only, already G2 2.20 controls), XOR and XNOR
  (need two units, rung C's C2 form, blocked on the composite gate-10 key; they go to rung X3).
- Rule draw: by the scorer only, `random.Random(f"g10.hx-rule:{seed}")` over the 8, never on a command line, never logged
  to the examinee. A rule already taught on that home (for example `cq.and` or `cq.nand` from G5 blocks) is skipped by the draw.
- Demos (teach split): 8 pairs, 2 per cell, drawn per seed so that every part item appears (same admissibility as `cq_teach_pairs`).
  Every cell is shown, so the rule is fully determined by the demos.
- Held-out (future split): the other 8 pairs, 2 per cell. Never presented with a label. Both labels appear in it for every rule in the set (each rule is non-constant and every cell has 2 held-out pairs).
- Episode: the constant cue `CQ_CUE`; Q sees no text (`Q_W_IN 0`); the parts' answers arrive through the alpha-route door, as `cq.and`.

**Honest note on the held-out pairs.** With `Q_W_IN 0`, Q sees only the delivered part answers, so two pairs in the
same cell look the same to Q. Generalising from demo pairs to held-out pairs is therefore automatic WHEN the parts
answer right; it is not something Q learns. What the held-out read does measure: (a) that the answer comes from the
parts and not from a pair memory (a raw-text memoriser scores 0 on every held-out pair: construction check C-1);
(b) that the parts still answer correctly on pairs whose combination was never taught together; (c) any leak, if a
later build gives Q text input. What Q itself must learn is the **unknown rule from 8 demos**: that is X1's real content.

### 3.2 Rung X2 (after X1): reuse a solved rule on new parts

The rule of a task already passed is posed again over a different pair of parts (for example `ii.xor` with an
`i.*` delayed-cue cell). The claim is efficiency: the carried brain reaches the stable solve in fewer presentations
than a FRESH Q (ARC-AGI-3's efficiency idea, Luan's "all previous knowledge should culminate"). Needs a composite
whose part is a solved composite, which `compose_preflight` refuses today (`as_part`). Owed, not designed here
beyond this paragraph.

### 3.3 Rung X3 (later): depth two

XOR / XNOR over two parts, and rules over three parts (8 cells). Needs rung C's C2 (linked units), blocked on the
composite gate-10 key.

### 3.4 Report only: the withheld-cell guess

A variant where one cell has no demo. The demos then do not determine the answer on that cell, so it cannot be a
pass/fail item. The brain's answer on the withheld cell is reported (what does it guess?), never scored.

## 4. Arms, controls and the read

### 4.1 Arms (one throwaway Brain each, on a copy of the home, discarded after: `sealed_exam` limit 5)

| Arm | What | Expected if the brain composes |
|---|---|---|
| INTACT | parts solved, answers delivered | solves |
| NEUTER | delivery cut | fails |
| TSHUF | deliveries shifted across pairs (the `cq` TSHUF form) | fails |
| FRESH | same Q, parts never taught (constructed unsolved) | fails: shows the earlier knowledge is what carries the task |
| PLANTED (positive control) | parts planted to answer their labels, Q as INTACT | must solve, or the seed is NOT READ (apparatus, not brain) |

### 4.2 Construction checks (learner-free, run before any brain)

- C-1 raw memoriser (sealed_exam's rote examinee, keyed on the pair's two texts): 8/8 demos, 0/8 held-out answered.
- C-2 every rule in the set: both labels in the held-out set; demos cover all 4 cells; no pair in both splits.
- C-3 the rule draw is a function of the seed only and is reproduced by the scorer, never by the examinee.
- C-4 a constant answerer and a uniform random answerer: 0 tasks passed (random passes a task with p = 1/256).

### 4.3 Why the inherited symmetry breaker is not a leak

r3 plants Q's out born on GREET (role NOT_AND) for `cq.and`. In the exam the same born direction is used for every
rule, so it tells Q nothing about which rule it faces. It may still suit some rules better than others (rules whose
GREET cells are one cell vs three); results are therefore reported per rule as well as pooled.

### 4.4 The read

`sealed_exam` sitting: teach epochs over the demos up to the inherited effort cap (T240 teaches), each followed by a
label-free read of the demos; stable solve per `solves_stably`. Then ONE label-free read of the 8 held-out pairs.

## 5. Never forget (P4b)

Before the task and after its held-out read: a cold, label-free read of each part on its own validation split
(G3's R-PART-CHANGE form). A part solved before and unsolved after makes the task FAIL whatever the held-out read
says, and is reported as a P4b red. At the end of a multi-task sitting (X2 onward), every earlier exam task is
re-read on its held-out set.

## 6. Scoring

Per seed: **task passed** = PLANTED solves (else NOT READ) AND INTACT is stable on the demos within the cap AND
INTACT answers all 8 held-out pairs right AND no P4b red.

Per rung X1 (MET rule, the G5 D2-CQ precedent): MET when INTACT passes on all 8 read seeds and NEUTER, TSHUF and FRESH
pass on none. Fewer than 8 read seeds after the reserve = NOT READ.

Reported beside (never bars): per-rule pass counts; cost (presentations at stable start) INTACT vs PLANTED; units
grown during the task from G3's ledger (rung C co-primary 4: select first, grow only if needed); the withheld-cell guess.

## 7. What a "new rule" can be at this scale, and what a zero means

Expressible today: Boolean functions of the answers of solved two-label problems over 4-word sentences. That is a
real but very small space (8 rules in X1). Not expressible: rules over grids, counts, colours, objects, more than two
answer labels, or input the 52-rank code cannot separate (FEASIBILITY PROBE: later words dominate the rank code).

A zero is readable because each failure sits on a different control:
- PLANTED fails -> the apparatus or Q's learning rule, not the brain's knowledge. Seed NOT READ.
- PLANTED passes, INTACT fails on the demos -> Q cannot learn this rule from the parts' real answers (part answers noisy, or credit fails).
- INTACT solves the demos but fails held-out -> parts answer wrong on untaught combinations, or a pair memory (should be impossible at Q_W_IN 0: a red).
- INTACT passes and FRESH or NEUTER also passes -> the answer does not come from the earlier knowledge: a leak red, not a pass.
A zero would NOT mean "the brain cannot reason". It would mean this one route (parts -> door -> one Q unit) failed at
this rule set, and which step failed.

Expected today, said before data: unknown. `cq.and` was learned 8/8 with these pins; whether the same pins learn the
other 7 rules has never been run. The born-GREET breaker may favour some rules.

## 8. The far rung: real ARC

`tools/arc_score.py` keeps scoring the symbolic ArcExpert on the 400 ARC evaluation tasks (3.0%, 2026-07-30). It is
reported beside the exam, never as the engine's score. The engine reaches real ARC only after a grid perception tier,
many-valued answers and rungs X2-X3; none is on today's plan.

## 9. What must be built, and by whom (proposed; the coordinator assigns)

| # | Piece | Owner (proposed) | Depends on |
|---|---|---|---|
| B1 | G2 2.22: compose problems `hx.<rule>` with a real held-out split (demos 2 per cell, held-out the other 8), the rule table, C-1..C-4 | G2 / G10 problem-set thread | none |
| B2 | Scorer-side rule draw and held-out labels in `sealed_exam` for compose sittings | G10 | B1 |
| B3 | `compose_dev`: FRESH arm, held-out read, per-rule report | G5 | B1 |
| B4 | Pre/post part reads (reuse R-PART-CHANGE) wired into the exam sitting | G3 | B3 |
| B5 | Seed block (8 + 8 reserve, in G3's SEED_BLOCK) and a dated pin line freezing this design | coordinator + G10 | B1-B4, two lenses |
| later | X2 composite-as-part; X3 linked units | G10 / G3 | rung C C2, gate-10 key |

Nothing in this design touches the five brainstem safety files or the live lake.

## 10. Open questions for the lenses

- Q1. Is MET at all 8 seeds the right bar for X1, or should per-rule pooling (8 rules x 1 seed) replace per-seed? (Recommend per seed, rules drawn, per-rule reported.)
- Q2. Should rules already taught by G5 be skipped by the draw, or kept as a "seen rule" reference arm?
- Q3. Is the held-out pair read worth keeping given it is automatic at `Q_W_IN 0` (section 3.1 note)? (Recommend keep: leak guard and part check, cheap.)
- Q4. Does the X1 cap (T240) need its own pin per rule, or is one cap for all rules right? (Recommend one cap: a per-rule cap is task information.)

## Sources

ARC-AGI-3 design and efficiency scoring: https://arxiv.org/abs/2603.24621
