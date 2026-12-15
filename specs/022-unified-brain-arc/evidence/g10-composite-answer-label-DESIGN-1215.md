# A composite whose label is built from its parts' answers: design r0 (2026-12-15, DRAFT, pre-data)

Owner: G10 rung C (composition). Asked by G5 D2 (PR 95 `4aaac10f`, design 7j/7k) through the coordinator.
Nothing here is built or run. It needs new problem code (G2's problem contract) and a G3 ruling on the budget.

## 1. Why c1d cannot carry an answer-specific return

c1d's label is `p ^ q` over its OWN words (`taught_problems.COMBO_FAMILIES["c1d"]`). The parts ii.xor and ii.twin are
read on their own episodes, paired with Q's episode by index (`g5_part_d2._teach_q`, `_part_answers`). Which answer
arrives therefore carries no information about Q's label. 7k measured the consequence on 9902: all four delivered
keyed weights ended at 0.141151, and every answer swap changed Q's drive by 0. Any return a counted PD-R4 read finds
on c1d is a delivery-count effect, not a taught one.

## 2. The proposal: `cq.and`, a composite whose label is the AND of its parts' TRUE labels

**Items.** One item = a pair (x, t): x an ii.xor item and t an ii.twin item, each in `inseparable_problem.UV`. There
are 16 pairs.

**Q's own turn carries no label information.** Q's probe text is one fixed cue of two reserved words. No other
problem or actor uses them, and they are the same on every item. Everything Q can learn about its label must then
come through the delivered part answers (B's "empty or reserved cue" line, Dec 7).
- The cue words are picked by the same first-fit rule as c1d's words (`taught_problems` R0, 2026-10-04): outside
  (i), (ii), A_ii, C1-d, A_c1d and the capacity families' vocabularies. They are recorded with a red that none
  collides.

**Label.** `GOAL` iff `label_xor(x) == GOAL` and `label_twin(t) == GOAL`, else `GREET`. It is built from the parts'
LABELS (truth), not their answers, so teaching never depends on a learner. When the parts are released (G5's (a),
(b), (d)), their answers equal their labels on every item, and Q's label is a function of what is delivered.

**Why AND.** One output unit can carry it: the alpha route's (2,2) polytope with role AND (`composite_polytope_misses`,
role "AND"). The row (b) re-run (seeds 50118-50125) showed it LEARNABLE 16 of 16 with a planted vote. XOR of the two
answers needs two units, which the composite's Q_UNITS = 1 does not have. Both answers matter: a swap of either part
changes the label on some item.

**Balance (teach split).** AND holds on 4 of 16 pairs, so a constant GREET answer scores 0.75. The splits are drawn so
that every split is balanced:
- teach: all 4 AND-true pairs plus 4 AND-false pairs (8, like c1d's teach count);
- validation and future: the remaining 8 AND-false pairs are too many to balance against no fresh AND-true pairs,
  so validation and future are never-taught PRESENTATIONS of the 8 teach pairs (4 passes each, as the same-items
  problems do). This is disclosed: `cq.and` has no novel-combination split, so it measures learning a function of
  the delivered answers, not generalisation to new pairs.
- The 4 AND-false teach pairs are drawn per seed by `random.Random(f"g2.cq.and-split:{seed}")`, rejecting any draw
  that leaves some xor or twin item outside the teach pairs.

**Part pairing.** Q's episode for pair (x, t) is taught and read with `part_turns` = the label-free episodes of x (to
ii.xor) and t (to ii.twin). The door fills `delivered` from the parts' cold held reads, as today. This replaces the
by-index pairing that c1d uses.

## 3. What G5's PD-R4 gains, and the arms that guard it

- An answer-specific return is now learnable: the delivered `ii.xor:GOAL` and `ii.twin:GOAL` rows should rise and
  the `GREET` rows fall. A red on the planted control checks this (section 4).
- **Null twin (registered beside it, report only).** `cq.null`: the same items, cue and pairing, with the label drawn
  from `random.Random(f"g2.cq.null-label:{seed}")` once per pair. It is a composite whose label does not depend on
  the answers, like c1d, but on the same population. A PD-R4 MET on `cq.and` with a NOT MET on `cq.null` is the
  contrast G5 wants. Whether G5 makes `cq.null` a co-primary or report-only is G5's call.
- TSHUF on `cq.and` permutes which answer is delivered. It now changes Q's label truth as well as the delivery, so
  TSHUF material + INTACT != TSHUF reads as "Q uses which answer arrived".

## 4. Reds and the positive control (before any seed)

1. `cq.and`'s label is the AND of the parts' labels on all 16 pairs; the cue is constant; the cue words collide
   with no registered vocabulary.
2. Splits: teach is balanced 4/4, and covers every xor item and every twin item.
3. Planted positive control (dev, fixture seeds only): parts planted to answer their labels
   (`read_held(parts=...)`, as 7d's posed-channel control). Q must reach the exact (2,2) AND polytope and answer
   every teach pair right. The delivered GOAL weights must exceed the GREET weights for both parts. If this fails,
   the design returns to the lenses before anything else is built on it.
4. `cq.null` planted the same way must NOT separate GOAL from GREET weights by more than the A/A-style floor
   (fixed when the control is run, before any counted seed).

## 5. Where the code goes, and who rules

- **G2's problem contract** (`readout/taught_problems.py`, frozen at `5e3c2f6e`): a new kind `"compose"` and the two
  ids. The contract's own rule is "counts only go up" (ruling 12). A new problem kind is an amendment to the G2
  pre-registration, owed with this design's r1.
- **G3's composite budget** (PR 23 `1c769d9b`, `growth_loop.open_composite`): `cq.and` must be a registered taught
  problem, and `n_codes` for Q is 8 (its teach pairs). **Asked of the G3 runners thread:**
  - Q1. May `open_composite("cq.and", [(ii.xor, n), (ii.twin, n), (cq.and, 8)])` stand under the seven conditions
    as written, or does a constant-cue Q change any of them?
  - Q2. Is a Q whose text is constant (its reader's features never vary) acceptable on the posed path? The reader
    can only learn a label prior, and Q's answer comes from its unit's out (`answer` out_v1).
  - Q3. `cq.null` as a second composite on the same ledger is refused today ("one composite per ledger until
    amendment (h) sets beta"). The rec is that each runs on its own Brain and ledger. Does G3 agree?
- **G10:** this file. The composite factory (`posed_problem.composite_sources`, offsets (2,2), `unit_error_v1`,
  `out_v1`) is used unchanged.

## 6. Questions for the lenses (r0)

- L1. AND over XOR: is one unit and a 0.75 constant baseline acceptable, given the balanced teach split?
- L2. No novel-pair split: acceptable for PD-R4 (a return-materiality read), with the disclosure above?
- L3. Is the null twin needed, or is c1d itself the null (different population and words)?
- L4. Labels from truth rather than answers: agreed that release is then a precondition (parts' answers = labels)?

## 7. Not claimed

This makes no composition claim for rung C: Q is told which part stands for what by its teaching, the cue is
constant, and the parts are taught apart. The record's label is "an answer-dependent composite for the return
read".
