# G10 X1 B5: board block and screen table (2026-12-21)

**Dated pin line (2026-12-21, G10 thread):** X1 `hx.draw` design g10-heldout-exam-DESIGN-1215.md FROZEN at PR 106
head cee1e4571 (design blob e54cac16c, incl. sec 5 amendment 852d39c27); board block SEEDS.md line 188 = 9830-9853
inside G3's SEED_BLOCK (read 9830-9841, reserve 9842-9853, nothing run); counted assignment = `hx_exam.assign`
over the read seeds; screen table b5-screen-table.json (hx_exam blob 1e13559e5, taught_problems blob df7c2411d).
Any later change to the design, the rule set, the block or the screen is post-pin and goes back to the lenses.

**Screen (learner-free, scorer side):** read seed 9840 (NOT_X_OR_T) screens out: TSHUF cannot be told apart, so it
is NOT READ ("tshuf_screen", never opened by serve) and NOT_X_OR_T needs a reserve to reach 2 read seeds. The other
11 read seeds pass. Reserve seeds that pass under NOT_X_OR_T: 9842, 9843, 9845, 9846, 9847, 9848, 9849, 9851,
9852, 9853 (9844 and 9850 screen out under it). Reserve use follows sec 12 A-3 (a reserve takes the rule of the
seed it replaces; order of use is owed to the run's driver, smallest unused passing reserve first is proposed).

Reds: tests/test_hx_exam_b5.py (block pinned, disjoint, inside SEED_BLOCK; each rule twice; rule_for on the
block; committed table equals a recompute).
