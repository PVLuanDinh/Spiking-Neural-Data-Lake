# G10 held-out exam (ARC-style, at the brain's own scale) -- DESIGN r1, 2026-12-15

Status: DESIGN DRAFT r1 (r0 read by lenses A and B, both CONFIRM WITH CHANGES; folds in section 11, which governs where it differs from sections 0-10).
Status: No run, no seed claimed, nothing toward main. Text only.
Asked by Luan 2026-12-15 21:05Z ("How about using an AGI test to test the brain's learning"), 21:05:54Z ("Start that design").

## 0. What this is, in one paragraph

A small exam that copies ARC's core idea and nothing else: each task has a rule the brain was never taught, a few
labelled examples ("demos"), and a held-out set it never sees labelled. It is scored only on the held-out set, exact
match, pass or fail per task. The rules are built from problems the brain has already solved. **At today's scale the
first rung (X1) is rule fitting with a leak guard, not held-out generalisation** (section 11, A1): real held-out
generalisation starts at X2. A pass is reported BESIDE G10 rung C, not as rung C's read (section 11, A2). Real ARC grids are not
used: the brain reads short word sequences through a 52-rank code and answers from two labels; it cannot read a grid.

## 1. Relation to what exists (P2: no second apparatus)

| Existing piece | Where | How the exam uses it |
|---|---|---|
| G10 rung C criterion (combine earlier solutions; select first, grow only if needed) | `g10-composition-criterion-DRAFT-2026-12-06.md` (main), PR 28 | Reported BESIDE rung C, not as its read (section 11, A2). Rung C has no held-out split; X2 onward adds a real one. Rung C's co-primary 4 (grow only if needed) is reported per task (section 6). |
| G2 compose kind: `cq.and`, `cq.null`, `cq.projx/projt/nand` | `readout/taught_problems.py` on PR 95's base (G2 2.19/2.20) | Exam tasks are new `compose` problems over the same parts (`ii.xor`, `ii.twin`), same constant cue, same pairing. Today every compose split returns the 8 teach pairs (2.19.7 item 5); the exam needs a real held-out split (section 3). |
| G5 `compose_dev` and its arms INTACT / NEUTER / RESET / TSHUF, planted control | `instruments/g5_part_d2.py`, PR 95 | Same arms, inside a compose examinee adapter (section 12). Adds CONST and a held-out read. |
| G10 cq.and design r3 (Q unit, born-out symmetry breaker, label_1a, out step x2, T240) | `g10-composite-answer-label-DESIGN-1215.md`, PR 92 | The exam inherits these pins unchanged for every rule. The born-out direction is one constant for all rules, so it carries no task information (section 4.3). |
| `sealed_exam.py` (scorer process holds labels; examinee gets pipes only) | main (but main's copy imports `instruments.taught_problems`, which has no compose kind: builds on the PR 95 branch's `readout/taught_problems.py`, section 13) | Needs a compose wire extension, a placeholder id resolved by a scorer-side draw, and a compose examinee adapter (section 11, B-H1). |
| G3 composite budget (`open_composite`), R-PART-CHANGE retention rule | PR 23 / PR 89 | Unchanged: a task's growth is charged by G3's ledger; parts must stay solved (section 5). |
| `tools/arc_score.py` (real ARC, 400 eval tasks; 18/400 = 4.50% library off, 2026-08-03, `docs/coverage/Gf.md`) | main, `docs/coverage/Gf.md` | **Not this exam.** It scores the symbolic `ArcExpert` program search, not the engine's learned neurons. It stays a report-only far rung (section 8). |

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
~~(b) parts on untaught combinations~~ (struck r2: vacuous, section 11 A1); (c) any leak, if a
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
| CONST (was FRESH; section 12 B-4) | same Q, stub parts with constant delivery | fails |
| PLANTED (positive control) | parts planted to answer their labels, Q as INTACT | must solve, or the seed is NOT READ (apparatus, not brain) |

### 4.2 Construction checks (learner-free, run before any brain)

- C-1 raw memoriser (sealed_exam's rote examinee, keyed on the pair's two texts): 8/8 demos, 0/8 held-out answered.
- C-2 every rule in the set: both labels in the held-out set; demos cover all 4 cells; no pair in both splits.
- C-3 the rule draw is a function of the seed only and is reproduced by the scorer, never by the examinee.
- C-4 a constant answerer and a uniform random answerer: 0 tasks passed (random passes a task with p = 1/256).

### 4.3 Why the inherited symmetry breaker is not a leak

r3 plants Q's out born toward GREET for `cq.and`. In the exam the same born direction is used for every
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

**Dated amendment 2026-12-15 ~23:30Z (joint A+B recommendation, G10 problem-set thread, settled under the owner's
Dec 11 rule; relayed by the coordinator).** A part unsolved on its pre-read is a precondition failure, not a task
result: the sitting ends before Q's first teach and the seed is NOT READ (reason `parts_pre_unsolved`), replaceable
by one reserve like a screened-out or abandoned seed. NOT READ seeds are reported per rule and per reason, and
section 12 A-3's rule (any rule with fewer than 2 read seeds, the rung is NOT READ) applies. At X1, where parts are
planted, any pre-unsolved part is also an apparatus red that returns the design to the lenses. Why: report-only would
be a false-pass hole (`read_row` still sets `intact_passed` from solved, and P4b cannot be judged), and FAIL would
blame Q for a part fault. Mechanics (G10): serve ends the sitting right after `part_reads.pre` fails; `pre_unsolved`
is a third reserve reason (still one reserve per read seed); the A-3 cap is unchanged.

## 6. Scoring

Per seed: **task passed** = PLANTED solves (else NOT READ) AND INTACT is stable on the demos within the cap AND
INTACT answers all 8 held-out pairs right AND no P4b red.

Per rung X1 (MET rule, the G5 D2-CQ precedent): MET when INTACT passes on all 12 read seeds (section 12 A-3) and NEUTER, TSHUF and CONST
pass the held-out read on none. NOT READ rule: section 12 A-3.

Reported beside (never bars): per-rule pass counts; cost (presentations at stable start) INTACT vs PLANTED; units
grown during the task from G3's ledger (rung C co-primary 4: select first, grow only if needed); the withheld-cell guess.

## 7. What a "new rule" can be at this scale, and what a zero means

Expressible today: Boolean functions of the answers of solved two-label problems over 4-word sentences. That is a
real but very small space (8 rules in X1). Not expressible: rules over grids, counts, colours, objects, more than two
answer labels, or input the 52-rank code cannot separate (FEASIBILITY PROBE: later words dominate the rank code).

A zero is readable because each failure sits on a different control:
- PLANTED fails -> the apparatus or Q's learning rule, not the brain's knowledge. Seed NOT READ.
- Release holds, PLANTED passes, INTACT differs -> a red (should be impossible given release; section 11 A5).
- INTACT solves the demos but fails held-out -> leaked state only: a red (section 11 A1).
- NEUTER or TSHUF passes -> leak red. FRESH passing: see section 12 B-4 (constant delivery).
A zero would NOT mean "the brain cannot reason". It would mean this one route (parts -> door -> one Q unit) failed at
this rule set, and which step failed.

Expected today, said before data: AND is MET 8/8 at these pins (D2-CQ) and NAND passed as a control-block arm (D2-CQ-CTL; taught items, no RR
cell). The other 6 rules have never been run. The born-GREET breaker may favour some rules (section 11, A4).

## 8. The far rung: real ARC

`tools/arc_score.py` keeps scoring the symbolic ArcExpert on the 400 ARC evaluation tasks (18/400 = 4.50% library off, 2026-08-03). It is
reported beside the exam, never as the engine's score. The engine reaches real ARC only after a grid perception tier,
many-valued answers and rungs X2-X3; none is on today's plan.

## 9. What must be built, and by whom (proposed; the coordinator assigns)

| # | Piece | Owner (proposed) | Depends on |
|---|---|---|---|
| B1 | G2 2.22: one compose problem `hx.draw` (section 11) with a real held-out split (demos 2 per cell, held-out the other 8), the rule table, C-1..C-4 | G2 / G10 problem-set thread | none |
| B2 | Scorer-side rule draw and held-out labels in `sealed_exam` for compose sittings | G10 | B1 |
| B3 | see section 12 (superseded) | G5 | B1 |
| B4 | Pre/post part reads (reuse R-PART-CHANGE) wired into the exam sitting | G3 | B3 |
| B5 | Seed block (12 read + 12 reserve, section 12, in G3's SEED_BLOCK) and a dated pin line freezing this design | coordinator + G10 | B1-B4, two lenses |
| later | X2 composite-as-part; X3 linked units | G10 / G3 | rung C C2, gate-10 key |

Nothing in this design touches the five brainstem safety files or the live lake.

## 10. Open questions for the lenses

- Q1. (Answered: section 11 A Q1, section 12 A-3.) Is MET at all 8 seeds the right bar for X1, or should per-rule pooling (8 rules x 1 seed) replace per-seed? (Recommend per seed, rules drawn, per-rule reported.)
- Q2. Should rules already taught by G5 be skipped by the draw, or kept as a "seen rule" reference arm?
- Q3. Is the held-out pair read worth keeping given it is automatic at `Q_W_IN 0` (section 3.1 note)? (Recommend keep: leak guard and part check, cheap.)
- Q4. Does the X1 cap (T240) need its own pin per rule, or is one cap for all rules right? (Recommend one cap: a per-rule cap is task information.)

## Sources

ARC-AGI-3 design and efficiency scoring: https://arxiv.org/abs/2603.24621

## 11. r1 folds (lenses A and B on r0, 2026-12-15; both CONFIRM WITH CHANGES)

**A1 + B-M1 (HIGH): X1 is rule fitting, not held-out generalisation.** Given release (each part exact on all 4 items,
all items in the demos) and `Q_W_IN 0`, a held-out pair gives Q exactly the input of a demo pair. A held-out pass adds
no generalisation evidence beyond the demos. Claim (b) of 3.1 is dropped (vacuous). X1 is retitled **"rule
acquisition from 8 labelled demos over delivered part answers, with a held-out leak guard"**. Real held-out
generalisation at this scale needs X2 (a solved rule on new parts) or a Q that reads text (`Q_W_IN > 0`, owed design,
not in this row). The held-out read stays as a leak and part-stability guard; "solves demos, fails held-out" can only
mean leaked state and is a red.

**A2 (HIGH): not rung C's read.** Inherits cq.and section 7's disclaimer: no composition claim for rung C. A pass is
worded "learned a rule unnamed to the examinee over delivered part answers; Q's out born toward GREET (same for all rules); parts supplied by the
door; no selection", reported beside rung C. Rung C's certificate (fresh needs growth, every part necessary,
distractors, sham union) is not part of X1.

**A3 (HIGH): no rule identity on the examinee's side.** One opaque problem id `hx.draw`; the label function exists
only in the scorer. The TSHUF label screen runs on the scorer's side and is committed per seed before any run. Red: no
string, pin or ledger key on the examinee's side varies with the rule.

**B-H2 (HIGH) + A Q2: the draw.** AND ran at these pins (D2-CQ counted MET 8/8); NAND ran as an arm of the D2-CQ-CTL control block (CONTROL-MET 8/8, not a counted MET). The home-dependent skip is
dropped (it broke C-3). The counted draw is over the **6 unseen rules** (OR, NOR, x AND NOT t, NOT x AND t,
x OR NOT t, NOT x OR t); AND and NAND run as a report-only "seen rule" reference arm.

**A Q1 + A7: stratified.** Counted block = 6 seeds x 1 rule each plus a second pass (12 read seeds, each rule twice),
assigned by a scorer-side seeded permutation. MET = every read seed passes and no NEUTER/TSHUF/FRESH seed passes the
held-out read. Per-rule results reported.

**A4 (HIGH): planted pre-estimate across rules before any seed.** The PLANTED control runs all 6 rules on fixture
seeds at the inherited pins (born 0.3, out step x2, w0 0.35, label_1a). Any rule failing returns the design to the
lenses; no per-rule retuning (a per-rule pin is task information). RR is a new cell for every rule (cq.and never
taught RR): reported per rule.

**B-H1 (HIGH): `sealed_exam` cannot serve compose as-is.** The wire carries `(text, role, label)` and a compose
episode is the constant cue, so the examinee cannot know the pair. B2 now means: (a) a wire extension sending each
part's label-free episode with the Q episode; (b) `hx.draw` resolved by the scorer's seeded draw; (c) a compose
examinee adapter around `compose_dev`'s Q. C-1 is restated: the rote memoriser keys on cue + both part texts.

**B-M3: read regime.** Demos = `validation` split, held-out = `future` (`episodes()` refuses `teach`). T240 was 240
teaches then one read; `sealed_exam` reads after every epoch and needs `solves_stably` (10 stable epochs). The cap is
re-justified by the planted pre-estimate (A4) under the stable-read regime, one value for all rules.

**B-M2: TSHUF.** Carries over D2-CQ's "follows the shift" rule and the learner-free label screen (`cq_seed_met`
NOT READ when the shifted labels equal truth), per rule. `CQ_SIGNATURES` gets entries for the 6 rules (mixed signs:
x AND NOT t gives dw_x < 0, dw_t > 0).

**A5: the zero ladder, restated.** Release fails -> part fault, NOT READ. PLANTED fails -> Q's rule at these pins for
this rule. INTACT differs from PLANTED given release -> red (should be impossible). PLANTED's value: it runs before
parts are solved.

**A6 + B-M4: FRESH.** ~~withdrawn by section 12 B-4 (now CONST)~~ Built as unsolved stub parts (`_bind_stub_part`), exempt from release. Its part answers are
logged; a FRESH pass with exact parts is "part-luck", otherwise "untaught parts encode the rule". FRESH is mainly the
efficiency reference for X2.

**B-H3: one composite per ledger.** `open_composite` refuses a second composite and any composite after a
positive-spend solve (`growth_loop.py:373-376`, amendment (h) beta). Section 5's multi-task re-read and X2 are blocked
on amendment (h) (and on `COMPOSE_PARTS`, which pins the parts to `ii.xor`/`ii.twin`). X1 runs one task per throwaway home.

**B-L2: demo split stream.** New stream `random.Random(f"g2.hx-split:{seed}")`, 2 pairs per cell, redraw until every
part item appears in both positions (1016 of 1296 sets admissible, lens B count).

**A8 lows:** C-4 names the whole conjunction (stable on demos AND 8/8 held-out; random rate about 0). Section 6 reads
"NEUTER, TSHUF and FRESH pass the held-out read on no seed".

**Build list after folds:** B1 `hx.draw` problem + split stream + 6-rule table + C-1..C-4 (G2/G10); B2 wire extension,
scorer draw, compose examinee adapter (G10); B3 FRESH stub arm, held-out read, CQ_SIGNATURES for 6 rules, per-rule report
(G5); B4 pre/post part reads (G3); B0 the planted 6-rule pre-estimate on fixture seeds (G10 + G5), run before any block
is claimed; then the dated pin line and two lenses.

## 12. r2 folds (lenses A and B on r1, 2026-12-15; both CONFIRM WITH CHANGES). Governs where it differs.

**A-1 + B-2 (HIGH): rule identity on the examinee side.** Everything rule-keyed moves to the scorer: the `hx.draw`
label function (NOT in the shared `taught_problems` module, because a compose `Problem.label` calls
`labelling(seed, item)` and any importer could recover the rule; B: `taught_problems.py:324-325`), CQ_MAPS /
CQ_SIGNATURES entries, the TSHUF label screen and "follows the shift" check, and all per-rule tallies, joined by seed
after the sitting. Teaching labels reach the examinee only on the wire. Construction checks added: **C-5** the
examinee side run under two different rules is byte-identical apart from wire labels; **C-6** a static red that the
compose examinee adapter never calls `.label` / `labelling` / `PROBLEMS[...]` for `hx.draw` (`_plant_parts` and
`compose_dev`'s in-process teaching do today, `g5_part_d2.py:1546-1550`, so the adapter cannot reuse them as is).

**B-1 (HIGH): arms through the sealed exam.** B2 adds a multi-arm read in one sitting: one taught Q, then label-free
reads of the held-out set under INTACT / NEUTER / RESET / TSHUF delivery (read-time changes, as `compose_dev`). The
examinee also reports a diagnostics record (role, dw signs, parts_exact, release items). These are
**examinee-reported, not sealed**; only answers are scorer-judged. Signature clauses of `cq_seed_met` stay reported
beside the scored answer verdict.

**A-3: seed counts and reserve.** 12 read seeds (each of the 6 rules twice, scorer-side permutation) + 12 reserve. A
reserve seed takes the same rule as the seed it replaces. NOT READ when any rule has fewer than 2 read seeds after the
reserve.

**A-4 + B-6: B0, the planted pre-estimate, in numbers.** 4 fixture seeds per rule (24, from the board's exposed fixture
range, disjoint from the block). A rule "fails" when PLANTED misses the stable demo solve or any held-out item on more
than 1 of its 4. B0 also MEASURES each rule's CQ_SIGNATURES (the dw-sign line in section 11 B-M2 is a prediction).
Any change to the rule set after B0 (dropping a rule) needs a new lens round and is labelled post-data.

**B-3: split routing (B1).** `_items`, `_episodes`, `presentations` and `items_in_order` route teach -> demos,
validation -> demos, future -> held-out for `hx.draw` (today all three return the teach pairs for compose,
`taught_problems.py:297, 383, 394`). Demos are taught through `teach_epochs` and read on validation.

**B-4: FRESH as built is a constant-delivery control.** `_bind_stub_part` is one silent unit with zero weights
(`g5_part_d2.py:1831-1834`), so FRESH gives Q a constant input. It is relabelled **CONST** (constant delivery); it must
fail, and it says nothing about efficiency. A FRESH with truly untaught grown parts (the X2 efficiency reference) is
owed design. The A6 "part-luck / untaught parts encode" split is withdrawn.

**B-5, B-8: B1/B3 completeness.** `hx.draw` registers with `kind="compose"`, `parts=CQ_PARTS` (so `_compose_parts`
and the `COMPOSE_PARTS` guard apply, `growth_loop.py:305-312`); `compose_preflight` probes it; the new
`open_composite` caller is added to the allow list of `test_c9_open_composite_has_no_caller_outside_the_allow_list`
(`tests/test_g3_composite_budget.py:172`) by the G3 owner; `cq_tshuf_screen` reads hx's real held-out split (today it
hard-codes cq.and's pairs, `g5_part_d2.py:2028-2031`).

**Line citations corrected:** ledger refusals are `growth_loop.py:372-376`; `COMPOSE_PARTS` 367-371.

**Build list (supersedes sections 9 and 11):**
| # | Piece | Owner (proposed) |
|---|---|---|
| B0 | Planted 6-rule pre-estimate on 24 fixture seeds; measures signatures | G10 + G5 |
| B1 | `hx.draw` registration, split routing, `g2.hx-split` stream, C-1..C-6 | G2 / G10 |
| B2 | Scorer: rule draw + label function + rule-keyed maps/screens/tallies; wire extension; compose examinee adapter; multi-arm read; diagnostics record | G10 |
| B3 | CONST arm, held-out multi-arm read inside the adapter | G5 |
| B4 | Pre/post part reads (R-PART-CHANGE) | G3 |
| B5 | Board block 12 + 12, dated pin line, two lenses | coordinator + G10 |

## 13. r3 folds (lenses A and B on r2, 2026-12-15; both CONFIRM WITH CHANGES; the changes below are applied)

- **B-1 (HIGH): code base.** The compose kind exists only on `claude/g5-d2-es1-1215` (PR 95,
  `readout/taught_problems.py`); main's `sealed_exam` imports `instruments.taught_problems`, which has none. New first
  build item **B-1: PR 95's compose path lands** (or B1/B2 build on that branch until it does).
- **B-2 (HIGH): registered `hx.draw` vs the sealed label.** `serve` resolves labels through
  `pg.resolve -> teach_epochs -> Problem.label -> labelling` (`problem_generator.py:218-222`). So the registered
  `hx.draw` carries a `labelling` that RAISES if called, and B2 swaps the drawn rule into a scorer-only copy of the
  Problem. C-6 also forbids the adapter from importing the scorer's draw module. Disclosed: the draw uses a public
  seed, so the separation is by process and convention (as `sealed_exam` limit 1), not cryptographic.
- **B-3 (MED):** split routing also covers `items_in_order`'s hard-coded `items(seed, "teach")` (`taught_problems.py:340, 349`).
- **Stale text** (A-1, A-2, B-4): section 6's MET bar now reads 12 read seeds and CONST; the FRESH arm row is now CONST;
  section 11 A6 struck; Q1 marked answered.
- **Dependencies of the section 12 build list:** B-1 -> B1 -> B0 (needs B1's split routing and the 6 label functions, held
  by the scorer copy) -> B2, B3, B4 -> B5.

## 14. Dated note 2026-12-15 ~23:35Z: no co-budget; X2 path (G3 growth runners thread, relayed)

G3's co-budget option (a) (several separately scored composites opened at `first` on one ledger) is WITHDRAWN, nothing
built (PR 102 544c8c60b, `g3-co-budget-DESIGN-1215.md` section 6; lens A: it is pre-opening under (h) point 9, has no
consumer, and "grew only if needed" cannot be read against a flat `first` budget). One composite per ledger stays.
Consequences here:
- Section 5's end-of-sitting re-read is cold and writes no ledger row, so it needs no co-budget; it is unaffected.
- X2 and every multi-task sitting (several scored composites on one learner) wait on amendment (h) OR on option (b):
  a reuse-only Q over already-solved parts, with NO growth, recorded by G3 as the X2 follow-on.
- Owed by this thread: the X2 composite-as-part design for option (b) (Q's parts include a solved composite; reuse
  only; G3's one-composite rule respected because no second composite is opened). Nothing assumes several composites
  per ledger until (h) lands.
