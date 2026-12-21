# G10 red 7: the multi-pass family and its one-pass proof form (DESIGN r0, 2026-12-21, G10 thread)

Status: r0, text only. Nothing built, nothing run, no seed claimed. Lenses A+B owed.
Owed by: prereg section 7 red 7, N42 r1 item 3 (section 31), section 8b row "the multi-pass family proven on
the generator" (this thread). Code read at PR 112 head 2bd73b594 (worktree t6o4).

## 0. What red 7 needs (from N42 r1 item 3)
- A FAMILY of ids that one pass provably cannot solve, where "one pass" is the single-pass arm: each teach item
  presented once, learning as in teaching, no pose / step / self-check, then ONE read scored by the contract's
  `solved` (`taught_problems.solved`, taught_problems.py:420-429: every presentation of the split answered right).
- A one-pass PROOF form. Not the capacity certificate: that proves the FROZEN code cannot separate the items at
  any weights (capacity_certificate.py:1-26), which says nothing about how far one pass can move the weights.
- Firing: (i) a planted re-posing arm leaves the floor on the family; (ii) the single-pass arm solves a control id.

## 1. Choice: depth by reachable set (no new kind)
The family is defined by a computed lower bound on passes, not by a new problem kind.
- **Pass-reachable set R_E.** For the posed reader under its bound teach rule, every teach episode makes at most
  one bounded deposit with a sign fixed by its label. After E passes over the teach items, the reader's weights
  lie in
  `R_E = { w0 + sum_items sum_{k<E} c_{i,k} * phi_i : each c_{i,k} in the rule's per-episode box }`.
  Order does not enter: each item deposits once per pass whatever the order, so R_E holds for EVERY seed order.
- **pa1_band_v1** (posed_problem.py:2944-2971): per episode, +tau*phi on the label y and -tau*phi on the
  competitor, 0 <= tau <= C = band / |phi| (line 2961). With two labels (GOAL, GREET) the box is exact:
  c in [0, C] on y, [-C, 0] on the other. The band ratchet (projection) only shrinks the set, so ignoring it is
  sound (R_E is a superset).
- **label_margin_v1** (posed_problem.py:1429, 2914-2942): a deposit only on a wrong or thin answer, through
  `learner.interact` (+1 on the target, -1 on the wrong answer, scaled by lr and the item's eligibility). Its
  per-episode bound is owed at build as a pure function of the learner's constants, with a red that a real
  `interact` never exceeds it (largest observed deposit <= bound on fixtures).
- **One-pass certificate (ORC).** An id is ONE-PASS-UNSOLVABLE at start state w0 if the LP
  "exists c in R_1's box such that every read presentation is answered right by margin" is infeasible. As in the
  capacity certificate, the LP only FINDS a dual (Farkas) witness; it is accepted only after an exact `Fraction`
  check (capacity_certificate.py:22-25, `farkas_witness` line 157). Features are the frozen read features of
  each item (the cold held-read features the teach deposits on, TEACH_KEY_COLD, posed_problem.py:1439).
- **Depth lower bound.** D_lb(id) = the smallest E with R_E's LP feasible (E = 1, 2, ..., cap). The FAMILY =
  ids with D_lb >= 2 under the part (a) learner's rule and start state. This also gives section 4's "passes used
  against problem depth": depth is D_lb, a proven lower bound, not a fitted number.

## 2. Growth inside the pass
The single-pass arm learns "as in teaching", which may admit grown units at the epoch-end trigger. Proposed:
a unit admitted at the end of the single pass enters the ORC as an adversarial column whose contribution to each
read is bounded by its born out weight (|out| <= out_w_max, posed_problem.py:914-920). The robust LP stays sound
(a superset again). Units cannot be admitted mid-pass (growth is evaluated at epoch end). If the lenses prefer,
the simpler form is: the single-pass arm runs with growth OFF and red 7's floor sentence says so.

## 3. Candidate ids (existing kinds only)
- The ORC is only informative on ids the frozen readout can separate at some weights (SEPARABLE). On CAPACITY
  ids (i.*, c1d, ii.*, cap4r/cap4d, c1dw) R_infinity is already infeasible for the reader alone; there the
  multi-pass solve comes from growth, and the ORC with section 2's adversarial columns bounds what growth inside
  one pass can add. Both are in scope; which ones enter the family is decided by computing D_lb, not by choice.
- `aii` is labelled separably (taught_problems.py:160-162) and is the first candidate: compute D_lb(aii).
- `U` / `U_S` are excluded: U's label flips each pass (taught_problems.py:166-170) and U_S is a coin, so neither
  has a fixed target for a one-pass bound.
- **Control id (one-pass solvable, fires (ii)).** The ORC proves the floor; the control proves the arm can leave
  it. Its candidate is an id with D_lb = 1 among the same kinds. If no registered id has D_lb = 1 at the part (a)
  start state, the control is the same id with a start state planted one pass from a solution (w0 moved inside
  R_1 of a separator), and the red says so.

## 4. The reds (when built)
1. ORC soundness: on a fixture where a real single pass is run, the ORC never certifies an id the pass solved
   (a falsification red on every candidate id and fixture seed).
2. Exactness: every accepted witness passes the `Fraction` check; a perturbed witness is refused.
3. Order-freedom: D_lb is identical over 8 shuffled teach orders (fixture seeds).
4. Firing (i): the planted re-posing arm (the same learner taught for D_lb..cap passes, i.e. the ordinary taught
   path) reaches `solved` on at least one family id; else red 7 cannot fire and the family is empty.
5. Firing (ii): the single-pass arm solves the control id on its single read.
6. Floor: on every family id, the single-pass arm's single read is not `solved` (red 7 itself).

## 5. Seeds
Fixture seeds only, from the board's exposed fixture range via the coordinator: 8 for reds 1, 3, 4, 5 and 6.
No counted seed. The family list (ids, D_lb, witness digests) is committed before any part (a) claim block.

## 6. Not tuned for the benchmark
Every value (rule constants, start state, cap) is the part (a) learner's own, fixed before the computation.
Family membership is a proof outcome. Under Luan's Dec 15 rule nothing here trains toward an exam score.

## Open questions for lenses A+B
1. Section 2: adversarial columns for end-of-pass units, or growth OFF in the single-pass arm?
2. Is "SEPARABLE ids only" (reader depth) enough for part (a)'s sentence ("problems that one pass provably
   cannot"), or must the family include CAPACITY ids solved by growth over passes?
3. label_margin_v1's per-episode bound: derive from `interact`'s constants, or restrict part (a) to pa1_band_v1?
4. Control: planted start state acceptable if no registered id has D_lb = 1?
5. Reads count PASSES = 4 presentations per item (taught_problems.py:297): the LP must require every
   presentation right; confirm presentations of the same item give identical frozen features (then one
   constraint per item suffices).
