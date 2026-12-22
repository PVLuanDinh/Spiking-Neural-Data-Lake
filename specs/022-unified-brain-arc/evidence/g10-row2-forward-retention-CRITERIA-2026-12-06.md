# G10 row 2 (LIMITED) forward retention read: criteria r1 (Dec 6), written before anything is run

r1 folds A+B's confirmations: commit form (re-anchor through `adopt_structural`) and margin reading accepted by
both; four folds below.

Ordered by reviewers A+B after the cumulative part-off read (PR 28 3ffe5ef0, signed PARTIAL ei+cons.off).
Fixture seeds 7 / world 0 and 8900 / world 1 (the 24 screen sittings), continued through every later
problem. Labels are written before any data. Fills no rung. The candidate is a fixture-side switch on the
instrument's own learner; nothing here reaches the live chat learner or the live brain (Luan's own yes).

## Candidate (`row2`) against FULL (`combined`)

The stream is amendment 4's stream B with its forms (`A4_FORMS`, problems 0-16: 0-12 with the same answers,
13-16 the later four, including the switched and return problems), sat under `combined` (FULL) and under
`combined` plus the candidate (`row2`). One rule, two halves:

- E/I half: at the start of every sitting, the E/I controller's state fields `_ctrl` and `_t` are set in place
  to a fresh learner's initial state. E/I acts as built within the sitting.
- Consolidation half (deferred to solve, not weakened): while the current problem is unsolved, consolidation's
  step is skipped on that problem's free lines F. On those lines the deposit's weight stands, and that line's
  cascade and reference weight are left as they were. Consolidation runs as built on every other line,
  including every held line and every solved problem's lines. At solve, on the occasion the testbed writes the
  freeze row (`hold`), the problem's F lines are committed in one step. From then on they run as today.
- Commit form, author's proposal for A+B: re-anchor each F line's cascade at its current weight through the
  existing `adopt_structural` (equilibrium start, the reference weight set to the weight). The weights do not
  move, so solved answers cannot change at commit, and no new mechanism is added (P2). The alternative, one
  ordinary consolidation step at solve, moves the fast beaker and so the weights; it would have to meet the
  byte-identical bar below by measurement. A+B choose.
- Disclosure on the commit form (both reviewers): re-anchoring settles F's cascade at once, at equilibrium at
  the current weight, where FULL's solved lines are only partly settled by then. Row 2's solved lines are
  therefore at least as stable as FULL's, the safe direction for never-forget, but it is a design choice, not
  "what FULL would have done".
- Named: the suspected mechanism is put-back's write into `cons._prev` (consolidation sees each restore as its
  new baseline).

## Bar (both seeds, every later problem; written before data)

- Zero earlier solved items lost, at the end and at the worst epoch of every sitting (problems 1-16), on both
  seeds. Losses also no more than FULL's anywhere (FULL has 0 on these streams).
- Held margins: no held item's margin falls by more than the save margin (1e-9 x output scale, or 10 x the
  largest repeat-read difference if larger; the 2(b) design's pin) below its value at the moment it was held,
  read before every sitting. This is the author's reading of "held margins do not shrink below the save margin",
  for A+B to confirm.
- Commit: every solved item's answer and every weight are byte-identical just before and just after each
  commit step (hold); only F's cascades and reference weights change. Kept as a red although it holds by
  construction (A).
- E/I rebase (B): held margins are read before every sitting AND again just after the E/I rebase. From code:
  the E/I controller acts only inside the deposit's stabilizer (`PlasticityRuleStack.stabilize`, and the
  self-check's `learning_step`); route reads (forward drive) never call it, so a read cannot move across the
  rebase. A margin that moves across the rebase by more than the save margin reads ROW 2 HARMS RETENTION for
  the E/I half.
- Cost: reported beside FULL's and fresh's on every problem, and against the route line (at most 2x fresh on
  problems 1-12). Cost decides nothing here.
- Reported, deciding nothing (A): later-problem cost split by whether the problem's lines overlap earlier
  committed F lines, beside the overall cost (deeper anchoring could slow later problems that reuse F).

## Labels

- RETENTION HELD ON FIXTURES: every bar met on both seeds. This opens only a board-seed run sized for the
  never-forget bound (59 seeds for 5%), with its own pre-registration, before any claim.
- ROW 2 HARMS RETENTION: any earlier solved item lost, any held margin falling past the save margin, or any
  answer changed at commit, on either seed. This is a P8 harm, not a null. It ends the consolidation half; the
  E/I half may then be tried alone under its own criteria.
- CHECK FAILED (REFUSED, with why): FULL does not reproduce amendment 4's fixture behaviour on these seeds
  (0 lost; problems solved as FULL solves them), a held line moves under put-back, or the E/I reset changes
  anything but `_ctrl` and `_t`.

## Reds (before any run)

E/I reset touches only `_ctrl` and `_t`. Deferral: on F lines during an unsolved sitting the consolidation
cascade and reference weight are unchanged after every deposit, and every other line consolidates exactly as
FULL would from the same state. Commit: weights and answers byte-identical across the commit (re-anchor form).
Held lines exactly 0.0 under put-back. The label rule on planted rows.

## Order

Criteria to A+B (commit form and margin reading to confirm); build with reds; build sha to A+B; run once on
both seeds; result note; nothing to Luan before A+B sign.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: any loss (zero bound). target: 2 fixture seeds x
16 later problems. looks: one. spending: none. futility: any loss reads HARMS RETENTION. cap: 2 seeds; the
claim needs the 59-seed board run.

## Build (PR 44 b6cbd366), not run

Cell `row2` (= `combined` plus `_defer_consolidation`: the consolidation step on the deferred lines is wrapped
on the instrument's own learner; commit at hold through `adopt_structural`); `row2_before` (margins, E/I
rebase through the cumulative read's `part_off_arm("ei.reset")`, margins again, deferral armed on F);
`row2_row`, `row2_reading`; CLI `row2run OUT SEED WORLD`, `readrow2 ROWS`. `carried_rows` gained one call
after `hold`: `learner._fixture_commit(pid)` when the learner has it (no other cell has it). If a problem stays
unsolved at the cap, its deferral is simply replaced at the next sitting, with no commit (stream B problems all
solved under FULL in amendment 4). Save margin = 1e-9 x the largest absolute drive at that read (reads are
deterministic, so the repeat-read term is 0). Reds run on seed 11 (not a run seed): deferral leaves F's
cascades and reference weights alone and consolidates the rest exactly as built; commit moves no weight or
answer and only F's cascades; margins do not move across the rebase and held lines stay put over five
problems; the label rule on planted rows; the static `_prev` site list (the deferral's save and restore
added). One row (two arms through 17 problems plus fresh) takes about 16 s.

## Folds before the run (A+B, confirmed for run; PR 44 6c48b786)

1. Per-line check (from code): `_BennaFusiConsolidation.consolidate` (plasticity/plasticity_rule_stack.py
   lines 233-238) updates each line k from that line's own cascade `cas[k]`, `weights[k]` and `prev[k]`
   only: `s.deposit(weights[k] - prev[k]); s.diffuse(1); out.append(s.weight)`. `BennaFusiSynapse.deposit` and
   `.diffuse` (plasticity/benna_fusi.py lines 122-142) touch only that synapse's own beakers. The only
   row-level pieces are the call counter and `_ensure` (first sight only). There is no cross-line
   normalisation or coupling, so skipping F per line is a true skip. The red now compares the non-F lines
   after the wrapper against a FULL step taken from the same state, byte for byte: weights, cascades and
   reference weights.
2. Replaced deferrals: each arm counts deferrals of an unsolved problem that were replaced at the next sitting
   with no commit (expected 0) and lists them with the problem. A returning problem that later solves commits
   at that solve like any other.
