# G3 C16: the grown-segment port's positive control. Build note and run rule (2026-12-05)

Status: UNCERTIFIED build note on draft PR 23. Written and pushed BEFORE the 9900-9907 run. For reviewers A and B.
Frozen source: `g3-growth-loop.md` 2.9 row C16 (line 420), 2.11 (line 524), the C16 note at line 1165.
Code: `instruments/growth_campaign.py` (`c16_embed`, `c16_units`, `c16_cell`, `c16_verdict`, `c16_campaign`).

## 1. What the row asks

The bare learner, reading G2's `witness_units(problem)` through the port, learns B to G2's solved predicate
(stable-10 on validation, future read once, learning OFF at evaluation) on fixture seeds 9900-9907. Reds: the
same units masked off; provably incapable units of equal count and norm, certified by the lift certificate
before the run. Null: the port None. Decoys are a reported comparator, never a red.

## 2. Readings taken (each is a place the row leaves open)

R1. **Embedding.** A witness is a static unit (`w . phi > theta` on the code read at t_post). A grown unit
fires at the FIRST step in 1..window whose drive reaches threshold, so drive at earlier steps counts. The
embedding keeps the witness's `w`, sets window = the learner's t_post (6), and sets the threshold at the
midpoint between the lowest peak drive of a taught text the witness fires on and the highest peak drive of
one it does not (label-free: it uses the witness's own fire pattern). If no such gap exists the cell is
REFUSED, never approximated. Thresholds come from TAUGHT texts only; validation and future texts are not read
to build a unit.

R2. **Which B.** The row says "B (XOR or S0C1)"; the later text (line 1099) makes C1-d primary and ii / S0C1
secondary. The instrument runs `c1d`, `i.S0C1` and `ii.xor`. On `ii.xor` the embedding REFUSES (the witness
has mixed-sign weights, and a firing text's peak, 0.18, lies below a non-firing text's, 0.88: a first-crossing
unit cannot copy that static read). So (ii) has no C16 reading through this port; that is reported as
REFUSED, not as a pass or a red. Whether G3 may confirm on (ii) without a C16 pass is a question for the
reviewers (my reading: no; ii stays unread until a unit kind can express its witness).

R3. **Bare learner.** `taught_problems.canonical_incumbent(seed)` with the plasticity stack off (the same
fixture choice the arm-runner tests make; the stack is G2's open repair). The stack-on run is reported as
WITNESS_STACK, not part of the verdict.

R4. **Masked.** The same embedded units with `active = False` (no spike, no contribution), through the port.

R5. **Incapable.** Two units, equal count; unit i has ONE non-zero weight, on the i-th synapse the witness
reads, scaled to the witness's L2 norm, firing iff that word is present. Its incapacity is the certificate
reading CAPACITY on the augmented code before teaching; a different reading makes the problem RED.

R6. **Port None.** `learner._g9_context = None` (the incumbent itself). `ArmLearner.segment` now reads an
absent port as an empty segment.

R7. **Sign and outputs.** Both planted units are E (+1) with output weights starting at zero; outputs learn
through the port under the Dale clip.

R8. **Decoy.** `delayed_cue.decoy_units(taught texts, 2, seed)` embedded the same way. Note: that function is
not norm-matched although the row calls it so; reported as built, comparator only.

## 3. Pass rule (fixed before the run)

Per problem: **PASS** iff WITNESS is solved on validation AND future on EVERY seed 9900-9907, MASKED,
INCAPABLE and NONE are UNSOLVED (no stable-10 in 400 epochs) on every seed, and every INCAPABLE certificate
reads CAPACITY. **REFUSED** iff the witness embedding is refused. Anything else is **RED**. One attempt of
E = 400 per cell. No seed outside 9900-9907 is read (`c16_cell` refuses it).

I chose "every seed" over the 6-of-8 rule (`min_solving_seeds`) because a positive control that misses on a
seed is itself a finding. Reviewers may rule 6 of 8 instead; the rows are kept either way.

## 4. Disclosure

While building, seed 9900 was run on all three problems (all cells) to check the code. Seen: c1d and i.S0C1
WITNESS solved (21 and 57 epochs) with future solved, all three reds unsolved, ii.xor refused. Seeds
9901-9907 were not run before this note was pushed. The rule in section 3 was written after seeing seed 9900
and before any other seed.

## 5. Result

(to be appended after the run; data in `evidence/g3-c16/rows.jsonl`)
