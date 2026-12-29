# Owed for the slow-leak mask on the brain's reservoir (G5, dated 2026-12-24)

The mask gives a quarter of the pool's units a decay of 0.99 (`slow_units` in engine/brain.py). It is OFF: nothing in the
engine passes `slow_units`. The evidence and both reviewers' rulings (A and B) are in
specs/022-unified-brain-arc/evidence/g5-leak-live-pool-DESIGN-DRAFT-1221.md, sections 16 to 20, with the scripts and rows in
g5-d1-cg-1215/leak-live-pool-row/ beside it. Those files are copies from draft PR 25, which stays unmerged.

| # | Owed | Status | Owner | When |
|---|---|---|---|---|
| 1 | A no-harm read for R (the rank-code reader) with the mask on, on a multi-turn problem that R solves | NOT TESTED, PARKED 2026-12-24. Never "met", "no harm" or a null result | the G5 thread | before any home has both the mask and an R bind; decided again by 2027-02-28, not renewed silently |
| 2 | Two refusals, each with a failing test first: (a) the mask is refused while a reader without its own no-harm pass is bound; (b) such a bind is refused while the mask is on | not built | whoever writes the commit that first lets a live home turn the mask on | in that same commit |
| 3 | Both slow-leak results for vrls read again with vrls160: the gain at 64 fillers and no-harm at 16 fillers | **MET 2026-12-28 for vrls160, signed by A and B** (g5-leak-vrls160-1228/BLOCK-RESULT-1228.md; seeds 261401-261416, 480 lessons): 64 fillers 0.654 to 0.936; 16 fillers 0.984 to 1.000. One problem (i.S1C0), 256 units, on batch 14's code; on main 0b5926467 all 27 practice and fixture rows repeat byte for byte. The mask stays off. Before that: the results of 2026-12-24 (64 fillers 0.613 to 0.941; 16 fillers 0.996 to 1.000; seeds 261051-261066, 240 lessons) were read with the old start, P = I, and stand for that reader only. Landing vrls160 first departs from the reader benchmark plan's section 7, where a row passes with the winner before the old reader goes (ruled by A and B, 2026-12-27) | the G5 thread | done |

Readers without their own no-harm pass today: R, event.v1/raw, ticks2, ticks4 beyond its two one-turn problems (ii.xor and
ii.twin), and the grid readers. vrls had one with its old start, on i.S1C0 with 16 fillers and a 256-unit pool
only; vrls160 has one there too (row 3) and is not live. Turning the
mask on also needs its own ask to Luan.

Added 2026-12-29 (reviewer B), row 3: 0.936 is for four filler words at one fixed length. With 24 filler words it is 0.822 in practice (g5-leak-vrls160-1228/BLOCK-RESULT-1228.md).

Corrected 2026-12-25 (reviewer A): row 1 called R "the rank-code reader a live bind carries". At main ff35cfead a live home can
make no new posed bind with any reader: READER_RULE_LIVE asks for label_margin_v1, and READER_RULE_DORMANT refuses it there.
What is owed does not change.

## For whoever chooses the live reader
On the brain's own pool with NO mask, R taught by label_margin_v1 does not reliably solve i.S0C0, whose answer is in the last
turn, once 16 or 64 filler words come first: best mean score 0.85, and at most 3 of 8 seeds solved, up to 400 epochs. This is
practice on 8 used seeds, not evidence. It is a limit of R, not of the mask (section 19.6 of the design).
