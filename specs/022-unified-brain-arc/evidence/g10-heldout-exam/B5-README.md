# G10 X1 B5: board block, screen table and reserve order (2026-12-21)

**Dated pin line (2026-12-21, G10 thread; lens A+B folds applied):** X1 `hx.draw` design
g10-heldout-exam-DESIGN-1215.md FROZEN at PR 106 head cee1e4571 (design blob e54cac16c, incl. sec 5 amendment
852d39c27). B0 (planted 6-rule pre-estimate, fixture seeds 9901-9903 + 9991): read 24/24, no rule fails, all 6 rules
kept, signed by two reviewers at 70d0fb779 (branch claude/g5-exam-b3a-1215,
specs/022-unified-brain-arc/evidence/hx-b0-1215/B0-READ.md). Board block SEEDS.md line 188 = 9830-9853 inside G3's
SEED_BLOCK (read 9830-9841, reserve 9842-9853, nothing run). Counted assignment = `hx_exam.assign` over the read
seeds. Screen table b5-screen-table.json (TSHUF_SHIFT 4, per-seed sent-map digests). **Reserve order (pre-data):**
replaced read seeds are taken in seed order for screen-outs (fixed now), then later NOT READs (abandoned,
parts_pre_unsolved) in the order their closed rows land; each takes the smallest reserve seed in 9842-9853 that has
no opened row in the store under any tag and passes the screen under the inherited rule; a reserve screened out
under one rule stays available to other rules; a reserve is never itself replaced; a pairing once opened sits
again under any tag without re-checking the order; when the replaced read seed due next has no passing reserve left,
it blocks every later replacement (its rule stays short, so per A-3 the rung is NOT READ). Fixed now: 9840 -> 9842
(NOT_X_OR_T). Enforced by `hx_exam.reserve_due` in `sealed_exam.serve`. B5 head = PR 129's merge head. Any later
change to the design, the rule set, the block, the assignment, the screen, the reserve order, `TSHUF_SHIFT` or the
held-out split stream is post-pin and goes back to the lenses.

**Screen (learner-free, scorer side):** read seed 9840 (NOT_X_OR_T) screens out: TSHUF cannot be told apart, so it
is NOT READ ("tshuf_screen", never opened by serve) and NOT_X_OR_T needs a reserve to reach 2 read seeds. The other
11 read seeds pass. Reserve seeds that pass under NOT_X_OR_T: 9842, 9843, 9845, 9846, 9847, 9848, 9849, 9851,
9852, 9853 (9844 and 9850 screen out under it).

**Provenance:** the json's `code` blob shas are the pin commit's, recorded for provenance and not checked. The red
is the recompute (tests/test_hx_exam_b5.py), which fails only when the table, the shift or a sent map changes.

Reds: tests/test_hx_exam_b5.py (block pinned, disjoint, inside SEED_BLOCK; each rule twice; rule_for on the block;
committed table equals a recompute with shift 4; reserve order 9840 -> 9842 and later NOT READs in landing order;
serve refuses counted 9840, reserves 9844/9850 and an off-order 9843, accepts 9842 up to the open; default tally
counts 9840 NOT READ on the screen; C-6 catches a read of the screen table).
