# G10 red 7: the multi-pass family and its one-pass proof form (DESIGN r1, 2026-12-21, G10 thread)

Not a pre-registration (2026-12-23): this file is a design; it registers no run, seed or counted read. Red 7 is owed by g10-prereg-DRAFT.md, which registers the reads.

Status: r1, text only. Nothing built, no seed claimed. r1: lens B REJECT r0 -> folded (B1-B5); lens A CONFIRM WITH
FOLDS folded (A1-A3); open questions 1-5 ruled (section 7). A scratch feasibility probe (no counted seed) is
reported in section 8.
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
  one deposit pair with a sign fixed by its label. The deposit direction is e(code) with e_i = a_plus * PSP_i
  (`_deposit`, `reward_deltas`). After E passes over the teach items, IF NO CLIP IS POSSIBLE (below), the
  reader's weights lie in
  `R_E = { w0 + sum_teach_items sum_{k<E} c_{i,k} * e_i : each c_{i,k} in the rule's per-episode box }`.
  Order does not enter: each item deposits once per pass whatever the order, so R_E holds for EVERY seed order.
- **pa1_band_v1** (posed_problem.py:2944-2971): per episode, +tau*phi on the label y and -tau*phi on the
  competitor, 0 <= tau <= C = band / |phi| (line 2961). With two labels (GOAL, GREET) the box is exact:
  c in [0, C] on y, [-C, 0] on the other.
- **The ratchet (B1).** `_reader_ratchet` (interaction_learning.py:365) clips each synapse separately to
  max(band, |prior|), so the applied deposit is s_i * tau * e_i with a separate s_i in [0, 1] per synapse. That
  is not a scalar multiple of e, so clipped weights can leave R_E. The ratchet scales each synapse separately, so
  R_E is sound only where no clip is possible: checked exactly, |w0_{n,i}| + sum_items C * |e_{item,i}| <= band
  for every neuron n and synapse i over E passes. Where that fails, the ORC uses the sound per-synapse box
  w_{n,i} in [w0 + sum(neg), w0 + sum(pos)] intersected with [-max(band, |w0_i|), +max(band, |w0_i|)], and the
  report says which form certified. The fallback box may be too loose to certify anything; the cheaper checked
  no-clip form comes first.
- **label_margin_v1** (posed_problem.py:1429, 2914-2942): a deposit only on a wrong or thin answer, through
  `learner.interact` (+1 on the target, -1 on the wrong answer, scaled by lr and the item's eligibility). Its
  per-episode bound is owed at build as a pure function of the learner's constants, with a red that a real
  `interact` never exceeds it (largest observed deposit <= bound on fixtures).
- **One-pass certificate (ORC).** An id is ONE-PASS-UNSOLVABLE at start state w0 if the LP
  "exists c in R_1's box such that z_y - z_r >= 0 (weak) for every read constraint" is infeasible (B2:
  `solved` is plain argmax with ties to the lowest index, taught_problems.py:420, `_argmax_label`; no margin).
  A weak-system infeasibility implies no argmax/tie-rule solution. The LP only FINDS a dual (Farkas) witness; it
  is accepted only after an exact `Fraction` check by a NEW function `check_orc_farkas(rows, w0, box, lam, mu)`
  (B4): capacity_certificate's `check_farkas` (line 85) checks the homogeneous separability system and is not
  reused, because the ORC system has an offset (w0) and bounds.
- **Columns and rows (B3).** Deposit columns = e(code) of each TEACH item; constraint rows = PSP(code) of each
  READ-split item (`_episodes`; for combo ids these are held-out items, not the teach items), with codes from
  `posed_keys` digests taken before and after the pass. Unequal digests void the certificate.
- **Per seed (B5).** Neuron weights start at rng.uniform(+-0.05) per seed and each seed has its own teach order,
  so D_lb is per (id, seed). The ORC (learner-free) is computed and committed for each counted seed's w0 before
  that seed's claim block. Red 3 fixes w0 and varies only the order.
- **Depth lower bound (A3).** D_lb = ceil(t*), where t* comes from one LP minimising the scale t with
  w - w0 in t * Z (Z = one pass's box); valid only where B1's no-clip check holds for E - 1 passes. The FAMILY
  (A1) = {ids with 1 < D_lb <= cap} under the part (a) learner's rule and start state. Ids with D_lb = infinity
  (no reader solution at any scale) are listed separately: the re-posing arm cannot leave the floor on them. This also gives section 4's "passes used
  against problem depth": depth is D_lb, a proven lower bound, not a fitted number.

## 2. Growth inside the pass (ruled: OFF)
The single-pass arm runs with growth OFF, and red 7's floor sentence says "one pass of the no-growth reader".
Reason (lens A, Q1): under PA1 the held read has no out term (PA1_OUT_TERM), and a unit admitted at pass end
changes the read codes through `port.context` afferents, so it cannot be modelled as an out_w_max column.

## 3. Candidate ids (existing kinds only)
- The ORC is only informative on ids the frozen readout can separate at some weights (SEPARABLE). CAPACITY ids
  (i.*, c1d, ii.*, cap4r/cap4d, c1dw) need growth, which changes the features, so a frozen-feature ORC cannot
  bound them; they are out of the family (Q2). Which separable ids enter is decided by computing D_lb.
- `aii` is labelled separably (taught_problems.py:160-162) and is the first candidate: compute D_lb(aii).
- `U` / `U_S` are excluded: U's label flips each pass (taught_problems.py:166-170) and U_S is a coin, so neither
  has a fixed target for a one-pass bound.
- **Control id (one-pass solvable, fires (ii)).** The ORC proves the floor; the control proves the arm can leave
  it. Its candidate is an id with D_lb = 1 among the same kinds. If no registered id has D_lb = 1 at the part (a)
  start state, the control is the same id with a start state planted one pass from a solution (w0 moved inside
  R_1 of a separator), and the red says so.

## 4. The reds (when built)
1. ORC soundness: on a fixture where a real single pass is run, the ORC never certifies an id the pass solved
   (a falsification red on every candidate id and fixture seed). Plus (A2) an exact membership red: the real
   post-pass weights lie inside the certified set.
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

## 7. Rulings on r0's open questions (lenses A+B)
1. Growth OFF (section 2).
2. Separable ids only; the sentence reads "one pass of the no-growth reader".
3. Part (a) is restricted to pa1_band_v1: `interact` adds memory and eligibility paths whose per-episode bound
   is not derived. label_margin_v1's bound is out of scope for red 7.
4. Planted start: yes, with conditions. It is labelled planted, has |w0_i| <= band, and red 5 still runs the real
   pass (feasibility does not mean PA-I reaches the solution).
5. Yes, with a red. Each read is cold (pool reset, port emptied, posed_problem.py:2494-2507) and item and label
   are fixed per pass (except U/U_S). One constraint per distinct code suffices, but the red requires equal key
   digests over the 4 presentations. Identical codes with different labels send the id straight to CAPACITY.
6. Confirmed by lens B: under PA1 the reader has no stack or naca, so homeostatic / consolidation steps never act;
   the warm pass makes no deposit; one deposit pair per teach event and two labels; the neuron mask only shrinks
   the deposit; sleep install is gated at teach_cap, so it is unreachable in one pass.
