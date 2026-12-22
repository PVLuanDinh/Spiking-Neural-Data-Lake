# G6: how the mask search proposes only closed masks (choice for reviewers, 2026-12-17)

Row: `grown_cascade.SILENCING_SITES["instruments/joint_mask_search.py::_masked"]` (False today). Rule
(reviewers C+D, 2026-12-05, GROWN-CASCADE-DESIGN-1205 section 7): "A search proposes only such closed
masks." `apply_mask` and `save_winner` already refuse an open mask (PR 116, 70ddf3706), so today an
open proposal inside a G6 search would abort the instance. No linked unit is admitted, so every mask is
closed today and neither option changes a current result. Either option is a dated pre-data amendment to
A13's arms (nothing has been read on a linked population).

## Option P (recommended): project every proposal to its downward closure

`close(mask)`: every unit reachable from an off unit through active readers is turned off. It is applied
inside each arm's proposal step, before `cost` and `evaluate`; the closed mask is the one costed,
evaluated, digested, judged and saved. Properties: idempotent, monotone (only turns bits off), cheap (one
reader walk). Greedy's single removal of a root becomes removal of its subtree, and its result is
attributed to that subtree with its size reported (exactly the rule's wording). SA flipping a reader ON
under an off root is projected back off: a counted no-op proposal. Random draws are projected, so every
draw is closed.

- For: satisfies "proposes only closed masks" literally; no budget is spent on masks that can never be
  applied; the subtree attribution the rule asks for falls out of greedy for free.
- Against: one flip can change many bits (a non-local move for SA's temperature calibration: |delta C|
  grows with subtree size); random's kept fraction q is no longer the effective one (projection lowers it).
  Both are disclosed, not hidden: the projected mask is what every row records.

## Option R: an open proposal is infeasible (rejected, counted against B)

The meter refuses an open mask before any refit runs and returns infeasible; the proposal is charged to the
budget (uncharged rejections could loop forever in `arm_random`).

- For: arms keep their moves unchanged; greedy naturally goes leaf first (the root's removal is infeasible
  until its readers are removed in an earlier pass).
- Against: the search still PROPOSES open masks (only rejects them), which reads against the rule's text;
  random draws over a linked population are mostly open, so random's budget is wasted roughly in proportion
  to linking; SA rejects every root-first move, biasing toward leaves.

## Recommendation

P, with the projected mask recorded everywhere and the subtree size reported beside every removal. The
builder flips `_masked` to True in the same commit as `close` and a red per arm (an open proposal is never
costed or evaluated).
