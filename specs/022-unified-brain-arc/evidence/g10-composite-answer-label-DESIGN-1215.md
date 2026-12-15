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
- ~~The 4 AND-false teach pairs are drawn per seed by `random.Random(f"g2.cq.and-split:{seed}")`, rejecting any draw
  that leaves some xor or twin item outside the teach pairs.~~ Superseded by r1 item 1 (cells pinned, stream `g2.cq-split`).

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
- ~~TSHUF on `cq.and` permutes which answer is delivered. It now changes Q's label truth as well as the delivery.~~
  Superseded by r1 item 10 and r2 item 2: TSHUF breaks the match between the delivery and the label; Q's label is
  unchanged.

## 4. Reds and the positive control (before any seed)

1. `cq.and`'s label is the AND of the parts' labels on all 16 pairs; the cue is constant; the cue words collide
   with no registered vocabulary.
2. Splits: teach is balanced 4/4, and covers every xor item and every twin item.
3. Planted positive control (dev, fixture seeds only): parts planted to answer their labels
   (`read_held(parts=...)`, as 7d's posed-channel control). Q must reach the exact (2,2) AND polytope and answer
   every teach pair right. The delivered GOAL weights must exceed the GREET weights for both parts. If this fails,
   the design returns to the lenses before anything else is built on it.
4. ~~`cq.null` planted the same way must NOT separate GOAL from GREET weights by more than a floor fixed when the
   control is run.~~ Deleted (r1 item 5); the null is judged on mechanism (r2 item 4).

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

- L1. AND over XOR: is one unit acceptable? (The 0.75 constant baseline is gone: r1 balances every read 4/4.)
- L2. No novel-pair split: acceptable for PD-R4 (a return-materiality read), with the disclosure above?
- L3. Is the null twin needed, or is c1d itself the null (different population and words)?
- L4. Labels from truth rather than answers: agreed that release is then a precondition (parts' answers = labels)?

## 7. Not claimed

This makes no composition claim for rung C: Q is told which part stands for what by its teaching, the cue is
constant, and the parts are taught apart. The record's label is "an answer-dependent composite for the return
read".

## 8. r1: lens A and B round 1 (both CONFIRM WITH CHANGES) and G3's reading, folded (2026-12-15)

Where r1 and sections 1-7 differ, r1 governs.

**G3 (runners thread, 04:36Z; a reading of existing rules at PR 23 `1c769d9b`, no new ruling).**
- Q1: yes. `open_composite("cq.and", [(ii.xor, n), (ii.twin, n), (cq.and, 8)])` stands under the seven conditions,
  once `cq.and` is registered in `taught_problems.PROBLEMS` (`growth_loop.py:339-344`). n for each part comes from
  pose_taught's seed.
- Q2: Q cannot be grown through G3's path. It is not canonical, and a constant cue fails the complete-item-set
  check. Q's units are born by the instrument through the admission door, as `_bind_q` does. Q's spend counts in
  the composite's summed baseline, and `composite_bind_check` still applies. The posed reader's side belongs to the
  posed-path owner.
- Q3: agreed. `cq.and` and `cq.null` each run on their own Brain and ledger. No pooling, and neither is ever an (h)
  seed.

**The cells.** Delivered answers fall in four cells: GG (both GOAL), GR, RG, RR. AND-true pairs are xor items
{(0,1),(1,0)} x twin items {(1,0),(1,1)} = GG's 4 pairs (lens B, checked).

**1. The teach split is pinned by cell (A1 HIGH, B F3).** Teach = 4 GG + 2 GR + 2 RG + 0 RR. The pairs inside GR and
RG are drawn per seed from `random.Random(f"g2.cq-split:{seed}")`, rejecting any draw that does not cover every xor
item and every twin item. The two GR pairs then cover both twin-GREET items, and the two RG pairs both xor-GREET
items.
- Red: on the teach pairs, flipping either part's answer changes the label on at least one pair, so no one-part
  rule fits teach.
- Disclosed: RR is never taught or read, and AND and "GOAL iff not exactly one GREET" agree on what is read. The
  read claims the function on the three cells it sees.
- The split stream is keyed `cq`, not by id, so `cq.null` gets the same pairs (B F4).

**2. Release means every item exact (A2 HIGH).** This is added to G5's (a), (b), (d) per seed: each part's cold held
read equals its label on all 4 of its items. It is read before Q's first teach and again at Q's read. A seed that
fails is NOT READ (reported, never NOT MET, never re-rolled). Labels stay truth-based (L4): Q's target never depends
on a learner.

**3. Q's unit sees no text (B F1 HIGH).** `_bind_q` builds Q's unit with `w_in = 0.1` on all 52 lines. A text's rank
code is a permutation of 0..51, so the text drive is identical on every event (latency 9 with no arrivals, measured
by lens B). Q's unit then fires on any text, and the AND polytope's silent lines cannot hold. Fix (pre-data lever,
disclosed): `w_in = 0` on Q's unit, as `_bind_planted_q` does, and the polytope read with `theta = u.threshold`. The
same finding may explain 7k's "Q answers GREET in every arm" on c1d; it is sent to G5 as a finding, not decided here.

**4. The driver pairs by item (B F2 HIGH).** `teach_epochs` and `episodes` return turns without items, and a
constant cue makes all 8 episodes identical. Needed:
- an item-returning variant on the same rng streams (`items_in_order(seed, split)`);
- `part_turns` built from each part's own label-free episode of x and t;
- `D2_PROBLEM` as a parameter, not hard-coded c1d;
- a red that the pair delivered with each Q event is that event's item.

**5. MET needs direction and the null (A3 HIGH).** Delivery counts differ by cell (xor:GOAL is delivered on GG + GR,
twin:GOAL on GG + RG), so weights can drift on counts alone, which is c1d's mechanism. Two clauses are added to G5's
MET r1 (7k):
- **Directional, per seed.** INTACT accuracy is above both NEUTER's and TSHUF's, and for both parts the sign of
  w[part:GOAL] - w[part:GREET] is positive (the unit votes GOAL, role AND).
- **Co-primary null.** `cq.null` is run under the same rule on the same seeds. "Answer-specific" is claimed only with
  MET on `cq.and` and NOT MET on `cq.null`. Otherwise the label drops to "changes".
- Red 4's post-hoc floor is deleted (A5): the null is judged by the same MET rule, not a floor.

**6. The null is balanced inside every cell (A4, B F4).** On the shared teach pairs, `cq.null` labels are GOAL on
exactly half of each cell (GG 2/4, GR 1/2, RG 1/2), drawn from `random.Random(f"g2.cq.null-label:{seed}")`, so the
delivered cell carries zero information about the label. Red: mutual information between cell and label on teach is
0. Its TSHUF effect and answers are reported, not gated (it will often be immaterial).

**7. The planted control runs at the counted pins (A6, B F9).** Red 3 uses Q_W0, Q_M_OUT, Q_TEACHES and Q_UNITS = 1 as
pinned, with w_in 0. It must show Q's ANSWER flip with the delivered cell on every teach pair, and must show the out
term beating Q's reader's label prior. Weights alone do not pass it.

**8. Contract edits (B F5).** The `"compose"` kind adds branches to `_items`, `_episode`, `label` and
`n_union_codes`; today `_items` falls through to `im.UV`. Registry-wide reds (`check_b11`, the 8-epoch taught-text
red, construction reds) take in the new ids; each is re-run.

**9. Counted D2 moves problem (A7).** G3's 5c ruling put counted D2 on c1d. Moving it to `cq.and` is G5's dated
amendment; G3's 04:36Z reading covers the budget side only.

**10. Counts and wording (A8, B F6-F8).**
- `cq.and`'s 8 codes are its own teach pairs (c1d's `n_teach_codes` is 32: 8 combos x 4).
- Future is 4 identical cold reads of 8 inputs, so the effective n is 8, and accuracies are reported over 8. G3's
  validation "solve" is teach recall.
- The cue words are bucket-disjoint from every G2 family and word-disjoint from the generator and capacity worlds,
  with B1 (distinct buckets >= 8, firewall `reject`) as the red. The generator world takes every bucket >= 8; the
  free buckets are 10, 12, 36, 39 and 46 (B F7).
- TSHUF does not change Q's label. It breaks the match between what is delivered and the label.

**What a MET licenses (A).** "Q's posed re-attempt uses WHICH grown-part answers arrive, through a taught cross-actor
return, on born-constructed Q units, memorising 8 pairs." It makes no claim about generalisation to new pairs, about
c1d, or about D.6's own-actor return. "Next answer" is NOT APPLICABLE.

## 9. r2: lens A and B round 2 (both CONFIRM WITH FOLDS), folded (2026-12-15)

Where r2 and earlier sections differ, r2 governs. Stale text in sections 2-6 is struck above.

**1. The split (A).** The cell pins plus coverage leave exactly 4 x 4 = 16 admissible splits (lens B counted: of 36
GR x RG draws, 16 cover every item, and all 16 pass the flip red). Per seed, the GR pairs are a matching onto both
twin-GREET items and the RG pairs onto both xor-GREET items. A MET licenses the function "on the three cells taught"
(GG, GR, RG); AND and XNOR agree on those cells.

**2. TSHUF on `cq.and` (A HIGH).** 4 passes of 8 pairs make an n//2 shift over 32 events the identity at item level.
So:
- TSHUF shifts over the 8 DISTINCT pairs in their read order, by 4, and the same shifted pairing is used on every
  pass.
- NOT READ precondition: the AND of the shifted delivered answers differs from the true label on at least one pair.
- The TSHUF contrast is 7e's positive form: INTACT's answers equal the true labels' pattern, and TSHUF's answers
  equal the AND (by role, item 3) of the shifted delivered answers, on every pair. A Q that reads which answer
  arrived follows the shift. A Q that answers by count or prior does not.

**3. Direction by role (B HIGH).** A correct single unit may be AND (votes GOAL) or NOT_AND (votes GREET). Its role
comes from `out_role` (`posed_problem.py:2851-2853`) and is learned by out rule 1a. GREET rows never go negative
(`clip_to_sign`, `grown_code.py:208`), so a NOT_AND unit's difference w[part:GOAL] - w[part:GREET] is negative.
- The sign clause is: the sign is +1 if Q's unit's recorded role is AND, -1 if NOT_AND, on both parts.
- A seed whose unit never takes a role is NOT READ, not NOT MET.
- The MET clause contrasts INTACT with NEUTER, RESET and TSHUF (G5 7k r1), not NEUTER and TSHUF only (A).

**4. The null is judged on mechanism (A HIGH).** With zero information between cell and label, `cq.null`'s INTACT
accuracy is 4/8 for any cell-reading Q, so a MET rule can never hold there: as a co-primary under the MET rule it
tests nothing.
- Instead, `cq.null`'s Q is read for the two signatures a count- or delivery-driven Q would also show on
  `cq.and`. One is the AND answer pattern (answers equal the role's AND of the delivered cell on every teach pair).
  The other is the role-consistent weight sign on both parts.
- "Answer-specific" is claimed only if `cq.and` is MET AND `cq.null` shows neither signature. Both runs share the
  pairs and so the delivery counts, so count drift would show on the null too.
- The null's labels are drawn by shuffling a fixed balanced label list inside each cell (GG [G,G,R,R], GR [G,R], RG
  [G,R]) with `random.Random(f"g2.cq.null-label:{seed}")` (B), which gives exact balance.

**5. The planted control (A, B).** Red 3 at the counted pins, Q_UNITS = 1:
- the unit's out is LEARNED by the counted rule (1a), and its role is recorded;
- the parts are planted to answer their labels;
- it must show, on every teach pair, Q's answer flipping with the delivered cell; TSHUF's answers following the
  shifted delivery (item 2); NEUTER's answers differing from INTACT's on at least one pair; the out term beating the
  reader's label prior;
- if no role is learned on the planted control, the design returns to the lenses before the driver is built.

**6. Margins (B).** The AND polytope is feasible at Q's threshold 0.5, tau 8, offsets (2,2): best margin 0.165, over
the nine shifts 0.138; RR is forced silent by the three taught cells' lines. The start w0 = 0.3 sits at margin
-0.029 (every taught cell fires). m = 0.031 absolute is 6.2% of theta 0.5, twice the theta-1 rows' relative margin;
disclosed, not changed.

## 7. r3 (2026-12-15, DRAFT r0, for lenses A and B): red 3 failed; the role needs a symmetry breaker

**What happened.** G5's compose_dev (PR 95 `39b557b3`, exposed 9901-9902) read NOT READ on every seed: Q's unit took
no role. A scratch planted control, with parts planted to answer their labels and Q bound and taught by G5's own
`_bind_q` / `teach_q_compose` at G5's pins, reproduces Q's values bit for bit. So this is red 3 failing; red 3 had
not been run before the driver. Under r2 item 5 the design returns here. Label carried on the dev rows: "NOT READ
(Q's unit took no role); dev only; run before red 3; red 3 FAILED at the current pins; no counted pin frozen."

**Cause (lens B, 2026-12-15).**
1. **A symmetric fixed point.** At w0 0.3 every delivered cell peaks at 0.5295 against theta 0.5, so the one unit
   fires on GG, GR and RG alike. The out deposit (`posed_problem.py:2965-2978`) therefore sees only label frequency,
   which 2.19 made 4:4. Under 1a the target deposit is zeroed when the answer is right, so the out is driven back to
   the tie. `out_role` needs a lead of m_out (3.7 deposits) and never gets one; with no role there is no credit
   (`grown_code.py:744`).
2. **A deadlock.** Credit fires only on the 1-4 teaches where a role exists for a moment. Its single step (0.053) is
   larger than the start's firing margin (0.0295), so it silences the cells that share the depressed row. The out
   deposits only on a spike, so silence is permanent.
3. **Out-of-task answers.** Q's reader has no `reader_teach`, so the ungated teach's -1 on the learner's own answer
   rotates the argmax through all 12 labels (`interaction_learning.py:678-684`). The POSED-READER RULE row
   (`label_margin_v1` for every posed problem) is enforced only on the live home.
4. **What a role buys.** With a planted role (out born GREET 0.1) the unit separates within 40 teaches on all three
   seeds (dw -0.159 on both parts, the role's sign), so credit works once a role exists. With `label_1a` and 160
   teaches, 2 of 3 seeds read 8/8. On 9902 the out term had not yet overtaken the reader's flips.
5. **Levers that do not work alone** (scratch, planted parts, 9901-9903): more teaches (160/320), m_out 2s, and
   restricting answers to GOAL/GREET. That restriction is also unlicensed by 2.19 and needs none: the null LEAK cap
   of 4/8 holds for any function of the cell.

**r3.1 The symmetry breaker (the choice; recommendation P).**
- **P (rec.): role planted, vote learned.** Q's out is born on GREET at a pinned value above m_out, so the unit's
  role is NOT_AND from the first teach. The delivered row weights (the vote) and the out's size are then learned by
  the counted rule. This departs from r2 item 5's "out LEARNED" and needs this dated line. Every result is labelled
  "role planted, vote learned". The design's claim is unchanged: Q learns which delivered answers carry the label.
  Only the role's direction is supplied. It is the one option with evidence (item 4).
- **I: teach-label imbalance** (add RR pairs; a 2.19 amendment). The alpha precedent learned its role from a 3:1
  label frequency, but under 1a only 2 of 8 seeds did. It also changes the null's balance.
- **F: a role-free credit rule.** New mechanism; the longest path.

**r3.2 Q's reader rule: `label_1a`** (answer-gated, out term included).
- `label_margin_v1` / `label_1a_margin` count the reader's margin with the out term excluded. On a constant cue with
  w_feed 0 the features never change, so the margin can never hold on both labels and the reader ping-pongs.
- `label_1a` is licensed by the existing posed-reader rows. It needs only G5's dated pin line and a line that Q is
  the documented exception to `label_margin_v1` (constant cue).
- No answer restriction.

**r3.3 The start must fire with room to learn.** w0 is pinned so that the start's firing margin on every taught cell
is at least 2 credit steps (about 0.11 above theta). The value is chosen on the planted control's fixture seeds,
never on 9901-9903. A deadlock red: the unit fires on at least one taught cell at every epoch end.

**r3.4 Red 3, committed, before any dev seed.** A planted-control driver on 8 fixture seeds from the admission block
(never board seeds, never 9901-9903), at the pins it fixes. It passes only if all 8 seeds pass every check:
- the role is non-None from the first teach and never flips;
- from epoch 2, every pre-teach answer is GOAL or GREET, and the reader's prior equals the silent cell's label;
- the unit fires on at least one taught cell at every epoch end;
- INTACT reads all 8 pairs right;
- TSHUF's answers follow the shifted delivery;
- NEUTER differs from INTACT on at least one pair;
- the out term beats the reader's prior on the firing cells.

Q_TEACHES and the out step / m_out are frozen only after red 3 passes. If no pin set passes on all 8 seeds, the design
returns here again, and option I or F is drafted.

**r3.5 Order.**
1. r3 to the lenses.
2. Red 3 driver built and passing (G10 builds it on a branch off G5's PR 95; G5 reviews the binding).
3. G5's dated pin line.
4. compose_dev on 9901-9902 again, dev only, `cq.and` and `cq.null`.
5. The counted amendment.

The null's mechanism judgment (item 4) is unchanged. A planted role lies under both `cq.and` and `cq.null`, so the
role-consistent sign signature still separates count drift from answer-specific learning.
