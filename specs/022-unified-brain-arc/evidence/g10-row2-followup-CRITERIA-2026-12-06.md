# G10 row 2 follow-up (form Z): criteria r0 (Dec 6), written before anything is built or run

Ordered by reviewers A+B after signing the row 2 forward read (PR 28 f0d1518e, folded at e4ac9b15: "RETENTION
HELD ON FIXTURES ... No cost gain shown over the full stream"). Both picked the merged form Z. Losing
positions, recorded: A's two-arm diagnostic that could promote straight to a board run; B's stop with an
optional why-look. Row 2 as specified (re-anchor commit) is STOPPED at "retention held, no cost gain shown".
This is one cheap fixture run. It adopts nothing and fills no rung. Every arm is a fixture-side switch on the
instrument's own learner; nothing reaches the live chat learner or the live brain (Luan's own yes).

## Run

Fixture seeds 7 / world 0 and 8900 / world 1. Amendment 4's stream B with its forms (`A4_FORMS`, problems
0-16). Four arms, each a fresh build of the stream, the same carried path as the forward read:

- FULL = `combined` (the forward read's FULL; its rows must reproduce byte for byte, see Checks).
- (i) `r2.ei`: `combined` plus the E/I reset alone. At the start of every sitting `_ctrl` and `_t` are set in
  place to a fresh learner's state (the forward read's `part_off_arm("ei.reset")`). No deferral, no
  consolidation change.
- (ii) `r2.none`: (i) plus row 2's deferral on the unsolved problem's free lines F, with NO commit operation.
  At solve the deferral simply ends and F returns to ordinary consolidation. Nothing is written at solve.
- (iii) `r2.step`: (i) plus the deferral, with ONE ordinary consolidation step at solve. On the hold occasion,
  each output row's F lines take one step of the stack's own `consolidate` (deposit of `weights - prev` on
  that line, `diffuse(1)`, weight := the cascade's weight). Lines outside F are not touched by this step.
  This moves F's weights at solve, before the held set captures them.

## A code reading the run will check (author's, for A+B; decides no label)

Under `combined`, a solved problem's lines join the held set at hold, and `put_back` restores each held line's
weight, its `cons._prev` and its cascade after every later deposit. Only `consolidate`, `relax` (used by no
arm here) and `adopt_structural` read a cascade (plasticity_rule_stack.py lines 218-251, 373-378), and
consolidation is per line (lines 233-238). So after hold the commit form cannot reach any weight: arm (ii)
should reproduce row 2 as run (PR 28 f0d1518e rows) byte for byte in every cost and every weight. If it does,
the re-anchor commit did not cause row 2's later penalty, and the signed reading's "fits deeper anchoring at
commit slowing reuse" is ruled out on these fixtures; what is left is the E/I reset and the in-sitting
deferral, which arm (i) separates. Arm (iii) differs from (ii) only by the step at solve. The run reports
whether (ii) equals row 2 and where it first differs if not. It is reported beside the table and decides no
label; A+B may drop arm (ii) as redundant before the run if they accept the reading.

## Retention bar (every arm, both seeds, every sitting; written before data)

The forward read's bar, unchanged, checked by measurement on every sitting for every arm (A: arms (ii) and
(iii) can move weights at or after solve):

- 0 earlier solved items lost, at the end and at the worst epoch of every sitting (problems 1-16), and at the
  worst boundary.
- Answers of every solved item read before every sitting; for (iii) also just before and just after the step
  at solve (reported, and any answer that changes there counts as a loss of that item).
- Held margins: no held item's margin falls by more than the save margin (1e-9 x the largest absolute drive at
  that read) below its value when it was held, read before every sitting; and no margin moves across the E/I
  reset by more than the save margin.
- A loss or a margin breach reads HARMS RETENTION for that arm (a P8 harm, not a null). It ends that arm only.

## Cost pin (B's, the only number proposed; written before data)

An arm LOWERS COST ON FIXTURES if, on BOTH seeds, its mean cost (presentations to solve) over problems 1-16 is
lower than FULL's by at least 4 presentations (one pass), with the retention bar met. Reported beside it for
every arm: mean cost over problems 1-12 and over 13-16 separately, the per-problem costs (the shape), and
fresh's costs.

## Labels (per arm)

- HARMS RETENTION: any loss or margin breach on either seed.
- LOWERS COST ON FIXTURES: retention bar met and the cost pin met on both seeds. Such an arm may only be put to
  A+B as a new candidate in its own round, never straight to board seeds.
- NO COST GAIN SHOWN: retention bar met, cost pin not met.
- If no arm reads LOWERS COST ON FIXTURES, the row 2 line closes.
- CHECK FAILED (REFUSED, with why): FULL does not reproduce the forward read's FULL rows byte for byte, a held
  line moves under put-back, the E/I reset changes anything but `_ctrl` and `_t`, or the step at solve touches
  a line outside F.

## Reds (before any run; on seed 11, not a run seed)

E/I reset touches only `_ctrl` and `_t` (reuses the forward read's red). (ii): at solve nothing is written
(weights, cascades and `cons._prev` byte-identical across the solve occasion) and the deferral is empty after
it. (iii): the step at solve changes only F lines; on each F line the new weight equals one `consolidate` step
taken from the same state on a copy. The label rule on planted rows. The static `_prev` site list.

## Order

Criteria to A+B; build with reds; build sha to A+B; run once on both seeds; result note; nothing to Luan before
A+B sign. Row 3 (distance half) criteria are drafted in parallel and run only after this run is read.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: 4 presentations (one pass) per problem on the
mean over 1-16, and any loss for retention (zero bound). target: 2 fixture seeds x 16 later problems x 3 arms.
looks: one. spending: none. futility: no arm meets the pin closes the row 2 line. cap: 2 seeds; any candidate
goes to its own round before board seeds.

## Build (PR 44 b7643a7c), not run

Cells `r2.ei` (`combined`; the E/I reset comes from `row2_before`, which arms no deferral on a learner without
one), `r2.none` and `r2.step` (`combined` plus `_defer_consolidation(learner, "none" | "step")`; `row2` keeps
"anchor"). `followup_row(seed, world, prior_full_costs)` sits FULL, `row2` (for the code-reading check only,
reported as `none_equals_row2`: costs, a digest of the final weights, first differing problem) and the three
arms, plus fresh's costs; `followup_reading(rows)` applies the labels above. CLI: `followz OUT SEED WORLD
PRIOR_ROWS` (PRIOR_ROWS = the forward read's rows.jsonl; FULL's costs must equal its FULL costs) and
`readfollowz ROWS`. Each commit reports `wrote_nothing`, `moved_lines`, `answers_same`; an answer changed at
the step counts as harm, a moved line outside F fails the check. Reds on seed 11: `r2.ei` resets E/I before
every sitting and arms no deferral; `r2.none` leaves weights, cascades and `cons._prev` byte-identical across
the solve occasion; `r2.step` moves only F lines, each to one `consolidate` step taken from the same state on a
copy, with non-F cascades and reference weights unchanged; the label rule on planted rows; the static `_prev`
site list (two sites added: `state`, `step`). One seed takes about 37 s (timed on seed 11; nothing printed).

## Folds for the run (A+B confirmed r0 with these, Dec 6 00:27Z; built at PR 44, see the commit after b7643a7c)

1. Arm (ii) `r2.none` stays, as the empirical check of the code reading. If `none_equals_row2` holds byte for
   byte, "deeper anchoring at commit" is ruled out on these fixtures and recorded plainly (it was A's own
   explanation). If (ii) differs from row 2 at all, the code reading is wrong; that is recorded and the row 2
   cost reading reopens.
2. Arm (iv) `r2.defer`: the deferral alone (re-anchor commit as row 2), with no E/I reset. With (i) it splits
   row 2's two halves, row 2 being their joint. Same retention bar on every sitting, same labels, same pin.
3. Arm (iii): the row reports `step_vs_snapshot`: "before" if the stepped F values are what the held lines kept
   through every later sitting (the step lands before the snapshot put_back restores to, B's reading), "after"
   otherwise (A's expectation: equality with row 2). From code: `hold` only adds lines to the held set, and
   put_back takes its snapshot at the start of each later deposit, so the author expects "before".
