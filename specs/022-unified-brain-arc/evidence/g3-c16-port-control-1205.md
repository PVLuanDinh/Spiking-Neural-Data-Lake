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

## 5. Result (run 2026-12-05 at ee69f29c, after this note was pushed; data `evidence/g3-c16/rows.jsonl`, 144 rows)

| problem | verdict | WITNESS | MASKED | INCAPABLE | NONE | DECOY (reported) | WITNESS_STACK (reported) |
|---|---|---|---|---|---|---|---|
| c1d | **PASS** | 8/8 solved + future, 17-29 epochs | 0/8 | 0/8, certificate CAPACITY 8/8 | 0/8 | embedding refused 8/8 | 8/8 solved + future, 14-24 epochs |
| i.S0C1 | **PASS** | 8/8 solved + future, 49-73 epochs | 0/8 | 0/8, certificate CAPACITY 8/8 | 0/8 | 1/8 solved (254 epochs, future solved), 7/8 unsolved | 8/8 solved + future, 37-47 epochs |
| ii.xor | **REFUSED** | embedding refused 8/8 | refused | refused | 0/8 | refused 7/8, unsolved 1/8 | refused |

Reading. On C1-d (primary) and S0C1 the port carries a planted solution to the learner: handed the two
witness units it reaches stable-10 and solves future on every fixture seed, and it stays unsolved with the
units silenced, with single-slot units of equal count and norm, and with no port. On (ii) C16 has NO reading:
the witness cannot be written as a first-crossing unit, so a growth null on (ii) is unreadable under 2.11.

Things the run shows that a reader should know:
- One random decoy pair solved S0C1 (seed in rows.jsonl). The row foresaw this (comparator, never a red).
- The certificate reads UNRESOLVED, not SEPARABLE, on the witness-augmented code (it has no grown-segment
  separator reader). So in a growth arm the loop cannot tell "now separable" from "cannot say" after a good
  admission; the learner's own solve is the only evidence. Logged as a G3 item, not changed here.
- With the plasticity stack ON the witness cell also solved on all 8 seeds of both problems. That is a
  reported cell; it does not speak to G2's open stack repair on problems without planted units.
- G4 Part D's draft (r2, Q2) picks (ii) XOR for its positive control through this port. This result says that
  choice reads REFUSED at C16 as built; sent to the G4 thread through the coordinator.

Owed: reviewers A and B on readings R1-R8 and the pass rule; the final full battery (logged in
BATTERY-OWED-PR23.md).

## 6. Reviewers' ruling and folds (2026-12-05 09:27Z relay; written BEFORE the horizon run of fold 3)

Reviewers A and B CONFIRMED C16 at ca8377e6: readings R1-R8 accepted, the every-seed pass rule stays. Both
rule that G3 may NOT confirm on (ii) without a C16 reading: (ii) stays unread, neither a pass nor a null
(dated note appended to `g3-growth-loop.md`); G3 confirms on C1-d (primary) and S0C1. Reading (ii) later needs
a witness a first-crossing unit can express (a G2 contract change with its own amendment).

**Fold 1 (A+B), the certificate after an admission.** Every place the loop reads the certificate once a unit
may have been admitted (`growth_loop.GrowthLoop.run`, PR 18's file, not changed here):
- `kind = learner.diagnose()` at the top of every loop turn (gated arms). DATA -> CONTRADICTORY (terminal).
  CAPACITY / STATE / STATE+CAPACITY -> one more batch if the budget gate allows. Anything else (SEPARABLE,
  UNRESOLVED) -> no growth, one attempt, an idle count.
- At `idle >= A_MAX` (3 consecutive no-growth attempts): terminal `LEARNING_RULE_DEFICIT` if the last reading
  was SEPARABLE, else terminal `UNRESOLVED`.
- `ArmLearner.diagnose` -> `capacity_certificate.diagnose`: with grown units present it can return only DATA,
  a growth kind (the lift witness fires) or UNRESOLVED; SEPARABLE is unreachable with a segment (no
  grown-segment separator reader).
Read against the condition: UNRESOLVED never triggers growth and is never read as CAPACITY (true as built).
But two dispositions are NOT what the condition asks: (a) after an admission, three unsolved attempts under
UNRESOLVED END the run with terminal state UNRESOLVED, so the certificate reading together with the attempt
cap, not the solved predicate alone, closes the problem; (b) `LEARNING_RULE_DEFICIT` depends on a SEPARABLE
reading, which cannot occur once a unit is admitted, so that disposition is unusable for grown segments until
the missing reader exists. Both are reported to the reviewers and the landing thread; no loop code is changed
here. Until ruled, a G3 arm's terminal UNRESOLVED after an admission is reported as "attempt cap reached,
separability not readable", never as a certificate verdict.

**Fold 2 (A).** The verdict is bound to the learner it ran on: canonical incumbent, plasticity stack OFF.
When G2's stack repair lands C16 is re-run on that configuration before any confirmatory seed. (The
WITNESS_STACK cell is today's stack, not the repaired one.)

**Fold 3 (A), horizon.** One confirmatory loop run can teach at most (5 + 6 x A_MAX) x E = 23 x 400 = 9,200
epochs (`C16_HORIZON`). The three reds on c1d and i.S0C1 are re-read at that horizon on 9900-9907; rule fixed
now: every red cell must be UNSOLVED at 9,200 epochs on every seed, else that problem's C16 turns RED. Data:
`evidence/g3-c16/rows-horizon.jsonl`. INCUMBENT's exposure in a confirmatory family (V6: the targeted arm's
total) is bounded by the same number.

**Fold 4 (A), embedding agreement.** `c16_agreement(problem, seed)`: per split, how many (unit, text) pairs
have the embedded unit spiking exactly where the static witness fires, on validation and future probe texts.
Reported in section 7; a disagreement is a finding, not a red (thresholds stay taught-only).

**Fold 5.** The frozen row calls `decoy_units` norm-matched; as built it is not (N(0,1) weights on all 52
synapses, no norm rule). Dated note appended to `g3-growth-loop.md`. On C1-d every decoy embedding was refused,
so C1-d's specificity evidence is the INCAPABLE arm alone; there is no decoy comparator there.

## 7. Fold results (run after section 6 was pushed at 4c576476)

- **Fold 3, horizon.** All 48 red cells (MASKED, INCAPABLE, NONE x c1d, i.S0C1 x seeds 9900-9907) are UNSOLVED
  after the full 9,200 epochs; every MASKED and INCAPABLE certificate reads CAPACITY. Data:
  `evidence/g3-c16/rows-horizon.jsonl`. C16 stays PASS on c1d and i.S0C1 at the confirmatory horizon.
- **Fold 4, embedding agreement.** Summed over the 8 seeds and both units: c1d validation 512/512, future
  768/768; i.S0C1 validation 512/512, future 512/512. The embedded unit spikes exactly where the static
  witness fires on every validation and future text.
- **Fold 1 ruling (A+B, 09:36Z):** no loop change; see `g3-growth-loop.md` addendum 2026-12-05 (f).

## 8. Dated hold and instrument-limit line (2026-12-05, relay 17:35Z; reviewers C and D's finding, PR 33 at cd4a1ec5, docs/handoff/phase-b/widening/RESULT-1205.md)

**Hold (ruled, reversible).** No confirmatory seed block is spent through the posed learner until the new
readout encoding row decides. G3's confirmatory block 9400-9407 (reserve 9408-9415) is held by this line.
Dev and fixture work continues, with the caveat that a problem may be unsolved because of the read window.

**Which reader C16 used (read from the code, P8).** C16 did NOT read the reservoir. It ran on the arm
path: `taught_problems.canonical_incumbent` (stack off for C16), a `SpikingInteractionLearner` over 52
input lines fed by `text_features` (each word hashed to one of 52 lines, value 1 + 0.1 x position + 0.01 x
length: GRADED on the 2 to 4 lines a text touches, exactly zero on every other line), rank-coded, tau 8,
t_post 6. Grown units read the same rank code with window 12, tau 8, and reach the label neurons at
t_post_g 13.

**Instrument-limit line.** The same tie mechanism exists here in a smaller form. A text orders only its
own 2 to 4 word lines; the 48 to 50 silent lines are one tie, broken by line index (`rank_code` is a
stable sort: the LOWEST-index silent lines come first). With t_post 6 a label neuron therefore reads the
text's word lines plus the 2 to 4 lowest-index silent lines, the same lines on almost every text of every
problem (the "filler lines" of the retention fixture, one-grower-t6-fold-1205.md sections 21 and 23); a
grown unit's window of 12 reads 8 to 10 of them. C16's verdicts (c1d PASS, i.S0C1 PASS, ii.xor REFUSED)
are readings THROUGH this reader: a pass says the port carries a witness expressible in it; an unsolved
or refused cell may reflect the read window and the tie order, not the problem. Whether C+D's finding
(binary reservoir features, 12 to 13 lines carrying 95 percent of the drive) changes any C16 verdict is
not shown by anything run here. The screen that picked c1d and ac1d is G2's; which reader it used is for
G2's record to state.
