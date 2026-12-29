# G2 2.22 (proposed): a wide C1-d with 256 / 512 teach items per id, for O2 earned credit (DESIGN r0, 2026-12-21)

Status: r1: lenses A+B CONFIRM WITH FOLDS, folded (folds 1-10, 2026-12-21). r1 amendment (build finding): the
Q-interval word clause (sec 3), confirmed by lenses A+B on PR 140 (2026-12-21), build-review folds 1-5 folded. r0 was text only, for lens A and lens B. G10 thread. Code read at PR 112 head
2bd73b594 (worktree t6o4).

Asked by: G4 T2 r6's handoff `O2-FOR-G10-LARGER-SET-1218.md`. On c1d's 32 teach items, the only label-informative
witness relay fires on 8 items, which O2 cannot tell from chance. The lever is a problem with many more teach items.
Sized by `/mnt/project-files/g10/larger-set/LARGER-SET-SIZING-O2-1221.md` r2 (item-level null, 200k independent
decoys):
- A unit firing on 1/4 of N items clears O2's chance bound from N = 256 (worst 8.0e-5 at m = 64), and at N = 512
  (1.5e-4 at m = 128).
- It fails at N <= 128.
- Power is not measured; that is G4's run.

## 1. Constraints read off the code

- **Codes.** The encoder serves 44 usable codes, buckets 8-51 (`problem_generator_pure.py:56-58`, `MIN_BUCKET`,
  `N_CODES`). A text is at most `T_POST` = 6 words (`inseparable_problem.py:28`). B1 checks ranks by position and
  the empty-bucket fillers (`delayed_cue.py:269-281`).
- **B1 disjointness.** B1 keeps every G2 family's buckets disjoint from every other family's
  (`delayed_cue.py:307-330`, `_others`). Only bucket 39 is free; 46 went to c1d.lead's `egg` (2.21.5). The other 39 are used by
  (i), (ii), A_ii, c1d and ac1d. 2.21.1 (`g2-taught-problems.md:962+`) then took 10, 12 and 36 for the `if` fillers.
  So **no new family of more than 2 words can be B1-disjoint.** This is the binding constraint.
- **Distinct items.** Distinct items are distinct texts. With at most 6 words and at most 44 codes, the word-slot
  grammar of C1-d (`taught_problems.py:88-126`) is the cheap way to multiply items:
  - c1d = P(2) x Q(2) x R1(4) x R2(4) = 64 texts.
  - The teach split is 8 distractor combos x 4 PQ = 32 items (`SPLIT_SIZES`, :106).
- **Inseparability (the CAPACITY side).** For EVERY distractor combo, the four core codes are additive
  (`check_b2_combo`, `delayed_cue.py:398-412`), so the union of all splits is inseparable: one combo's Farkas
  witness, 0 elsewhere. `float_separability_lp` (:415) measures the same fact in float. Any wider form must keep
  this.

## 2. The kind

**Family `c1dw`** (C1-d wide). Same grammar and label as c1d, with one more distractor slot and wider slots:
- Text: `P[p] Q[q] R1[a] R2[b] R3[c]`, 5 words (<= T_POST).
- P(2), Q(2), R1(8), R2(8), R3(3): 192 distractor combos, so 768 texts.
- Buckets: 2 + 2 + 8 + 8 + 3 = 23.
- Label: `p ^ q`, as c1d (`taught_problems.py:91`).

The label is C1-d's frozen rule, not a new one picked for any benchmark (Luan, Dec 15). The bare readout cannot
learn it: XOR of the two core words, with every distractor combo additive. Growth can learn it: a unit that detects
a (p, q) cell carries the label.

**Ids (two, one family, the same 192 combos):**

| id | teach combos | teach items | validation | future | future_d |
|---|---|---|---|---|---|
| `c1dw.t64` | 64 | 256 | 16 combos (64) | 24 (96) | 24 (96) |
| `c1dw.t128` | 128 | 512 | 16 (64) | 24 (96) | 24 (96) |

- The partition is c1d's (`combo_partition`, :133). It is a shuffled 192-combo order from
  `random.Random(f"g2.c1dw-split:{seed}")`, with sizes per id.
- It is rejected and redrawn if teach misses any R1, R2 or R3 word. `_covers_teach` (:129) is generalised to three
  slots.
- Ruling 12, "counts only go up", holds against c1d.
- *(r1, fold 6.)* Shuffled order is validation, future, future_d, then teach. t64's teach is a prefix of t128's.
  Held-out evaluation splits are identical across ids.

**The 1/4 feature.** A (p, q) cell detector fires on exactly 1/4 of the teach items (64 of 256, 128 of 512), and the
cell fixes the label (XOR). This is the structure of c1d's informative relay (8 of 32, one cell), scaled up.
- Both sit at the first passing m (N = 256: m = 48 fails at 1.1e-3, m = 64 passes at 8.0e-5; N = 512: m = 96 fails
  at the edge 3.7e-4, m = 128 passes at 1.5e-4). t64 is the O2 id without a held-out half. t128 is the id with one,
  and its half equals t64's N, m. *(r1, fold 5.)*

**Held-out half for credit (if G4 adopts it).**
- Within `t128`'s teach combos, a seeded split `random.Random(f"g2.c1dw-half:{seed}")` gives halves A and B of 64
  combos each, each half covering every distractor word.
- Both halves are taught. O2 judges a unit grown on half-A episodes by its spikes on half-B items: 256 items, and the
  cell unit is m = 64.
- That half is back at the null's edge. If G4 wants margin with a held-out half, the id is `t256`. 256 teach combos
  is more than 192, so R3 = 5 (320 combos, 25 buckets) to leave 64 non-teach combos. Not registered now. *(r1, fold 7.)*

## 3. The B1 question (for the lenses)

c1dw cannot be disjoint from the other families: it needs 23 buckets and 1 is free. Two routes:

- **(S) Solo-home kind (recommended).**
  - c1dw is B1-checked against itself only: distinct buckets, ranks, fillers, firewall kind `reject`. It reuses
    buckets the other families use.
  - In exchange it is refused on any home that holds another registered problem, and any other problem is refused
    on a home that holds c1dw. *(r1, fold 2.)* The solo-home refusal sits at teach admission (`grower.py` near
    1676 and `g10_engine_binder` admission), with one red each way, plus a red in `same_home`.
  - Its use is G4's single-problem selective readout and O2. It is never in a G10 carried stream. A stream needs
    dense reuse, which cap4d already does (a separate analysis, not this kind).
- **(R) Shrink to 2 free buckets.** Extending c1d's own words with an R3 of {39, 46} gives c1d x 2 = 32 combos =
  128 items. That fails the null (N <= 128). **Rejected.**

Words: first fit over `pg.WORDS` (`problem_generator_pure.py:84-106`), under a fixed rule written before any word is
seen. Slot order is P, Q, R1, R2, R3; each slot takes the next free distinct bucket >= 8 not used by an earlier
c1dw slot. Every word must be firewall kind `reject`. No data picks words.
*(r1, fold 9.)* A word is skipped if `firewall_kind(word) != "reject"`. If any of the 768 texts fails B1, the build
stops; no words are swapped by hand.
*(r1 amendment (build finding), 2026-12-21; lenses A+B accepted it as structural and pre-data on PR 140.)* The rule
is no longer plain first fit: a Q word is also skipped if the Q pair's bucket interval would interleave the P pair's
(a P bucket strictly between the Q buckets, or the reverse). The clause depends only on the encoder's bucket order.
Why: plain first fit gives P {ace 50, act 36}, Q {add 11, age 42}; the intervals interleave, and B2(b)'s exact rank
additivity then fails with rank deviation 1 on every one of the 192 combos (worst entry 1, e.g. combo (0, 0, 0);
re-measured 2026-12-21; the build record's "2" was wrong). The deviation sits only in the rows of the absent buckets
between the P and Q words, where the code is exactly 0.0, so the float code stays additive and the float LP stays
infeasible. That is not enough for CAPACITY under sec 4, which binds the certificate to C1-d's proof form (exact
rank additivity on every combo plus a Farkas witness); the clause restores that form.

## 4. Code changes (build, after the lenses)

- `taught_problems.py`:
  - `COMBO_FAMILIES["c1dw"]` with an `R3` key. `combo_text` and `combo_items` handle the optional third slot.
  - `combo_partition` takes the family's combo list and per-id sizes. `_covers_teach` gets three slots.
  - *(r1, fold 1.)* c1dw ids live in `DEV_PROBLEMS` outside PROBLEMS, resolved by `tp.resolve`. They are not in
    B11, the digest, CANONICAL_PROBLEMS or CAP_SCOREABLE. The G4 arm sets its own budget. (Registering them in
    PROBLEMS would fail B11: `open_budget` raises when FIRST_BUDGET 52 < 256/512 teach codes; and it would move
    `test_g10_engine_binder`'s `TRAIN(g)` and `test_problem_generator.py:47`.)
  - `n_union_codes` reads the family's combo count, not `COMBOS` (:294).
- `delayed_cue.py` (*build deviation, lens B fold 4:* these checks live only as pytest reds in
  `tests/test_c1dw_large_item_kind.py`, not in `delayed_cue.py`'s own battery, which never sees c1dw):
  - B1 for c1dw against its own buckets only (route S).
  - B2(b) additivity over all 192 combos.
  - The LP on the 768-text union, expecting "infeasible".
  - B13 split checks for the new sizes.
- The solo-home guard at teach admission plus one red each way and a red in `same_home` (fold 2).
- **Capacity:** c1dw must be certified CAPACITY for the frozen readout before any G4 use. Record it in the capacity
  certificate as C1-d's proof form (per-combo additivity + Farkas), not a new form. `instruments/capacity_family.py`
  holds the cap families only; c1dw stays out of `pg.CAPACITY` and `CAP_SOURCES`, so no capacity-table regen.
- **CAPACITY record (lens A fold 2, 2026-12-21).** c1dw is CAPACITY for the frozen readout by C1-d's proof form:
  exact rank additivity on all 192 combos (`test_b2b_additive_on_every_combo`: rank deviation 0, float deviation
  within `ADDITIVITY_TOL`, four codes distinct) and the float LP on the 768-text union infeasible
  (`test_union_float_lp_infeasible`), both in `tests/test_c1dw_large_item_kind.py` on PR 140. The record is kept
  here, not in `growth/capacity_certificate.py`, which is a CAP_SOURCES file (a write there regenerates the
  capacity table).
- **Reds:** text count 768; every text 5 words with distinct buckets; additivity on every combo; LP infeasible on the
  union; partition covers every distractor word in teach; t64 / t128 sizes; the cell-feature fact (each (p, q) cell =
  exactly 1/4 of teach items, label constant on it); the solo-home refusals.

## 5. Cost

- A combo episode is one probe turn (`_episode`, :220-231).
- Teach epoch: 256 turns for `t64`, 512 for `t128`. c1d is 32, so 8x and 16x per epoch.
- Validation and future reads: PASSES (4, :180) x 64 / 96 items.
- **Per-turn time is owed** (measure at build). Lens B's routing-record measurement (posed actor, 45 units, pool 256)
  gave 7.3 ms of features per episode. On that scale a t128 epoch is about 4 s plus learning. O2 needs a 4T = 256
  turn warm-up plus a window of 64 spikes; the cell unit gets those in one t128 epoch. Affordable on 4 cloud cores.
- The cost that grows is G4's power run over seeds, not the kind.
- *(r1, fold 10.)* A dev read logs wall time per epoch with growth on, and the epochs to STABLE. There is a pre-set
  cap on epochs. (Lens B: 512 teach turns plus a 256-turn validation read per epoch; 7.3 ms/episode is features only.)

## 6. What O2 then needs (G4's, not built here)

- **P_MAX** = 0.01 / (L x windows), where L is the reader's label count O2 sweeps (9 under PC-X in the r6 null), not
  this kind's 2. Recompute it for the arm it runs in.
- **The item-level null at N = 512** (and at 256 if the held-out half is used), with b in the sweep and at least 200k
  independent decoys. The r2 probe's cells are the template.
- **A power run.** A real cell unit at N = 512 must reach theta in its window. It is G4's fixture read on dev seeds.
- **Before any counted O2 use, a growth check.** Whether growth actually produces a cell detector (not per-item
  detectors, which c1d growth tends to give) is an empirical question. A G4 dev read reports the grown units'
  distinct-item counts.
- *(r1, fold 8.)* The kind, the null at N, P_MAX (L x windows) and the floor are fixed before any growth read on
  c1dw. If growth yields per-item or distractor-conjoined units (m ~ N/32), the result is LIMITED, not a redesign
  trigger. The distinct-item counts are reported whatever they are. p^q is C1-d's frozen label and 1/4 is the cell
  share of any balanced 2-bit XOR: the brain is not trained toward O2.

## 7. Open questions for the lenses

1. Route S (solo-home, B1 against itself only) vs any other way to fit 23 buckets. Is a solo-home kind acceptable in
   G2, given B1's disjointness was set for carried homes?
2. The `t128` recommendation vs `t64`, and whether `t256` (R3 = 4) should be registered now so the held-out route
   doesn't need a second amendment.
3. Whether XOR with an extra distractor slot keeps C1-d's B2(b) proof exactly. *(r1, fold 4.)* Ranks are P 4, Q 3,
   R1 2, R2 1, R3 0, and the filler is bucket 0 at rank 5. The core shifts from c1d's ranks 3-2 to 4-3. B2(b) on all
   192 combos and LP infeasibility on the 768 texts are reds. (Lens B: CAPACITY holds; one combo's Farkas witness
   works for the union.)
4. Whether `c1dw` ids may be scored by the sealed scorer (CAP_SCOREABLE is per cap family) or are G4-dev only.
5. The word rule in sec 3: first fit, fixed slot order. Any objection to the words being drawn from `pg.WORDS`, which
   the generator families also use, given the kind is solo-home?

## 8. r1 rulings on the open questions (lenses A+B, 2026-12-21)
1. Route S accepted, with folds 1 and 2. 2. t64 and t128 as dev ids, nested (fold 6); t256 deferred (fold 7).
3. The proof carries over; it is a red (fold 4). 4. Not sealed-scorer: G4-dev only (fold 1). 5. pg.WORDS accepted
with fold 9.

## 9. Build record (2026-12-21, draft PR into claude/project-thread-47j6si-t6o4, code b1edc66cb)
- **Finding, word rule (for lenses A+B).** Plain first fit (sec 3) gave P {50, 36}, Q {11, 42}: the Q pair's
  bucket interval interleaves the P pair's, and the ranks of absent buckets then break B2(b)'s exact rank
  additivity (deviation 1 on all 192 combos, re-measured; first written as 2; the float code stays additive and the LP stays infeasible). c1d's own words have
  disjoint P/Q intervals. The build adds one structural clause to the rule, fixed before any data: a Q word is
  skipped if the Q pair's interval would interleave P's. Words: P ace act; Q add ape; R1 arc ark art ash axe
  bag bar bed; R2 beg bet big bin bit bow bud cub; R3 cue dam den. A red re-derives them by the rule.
- `pg` (`problem_generator_pure.py`) is a capacity-table source (CAP_SOURCES), so `same_home` is untouched
  (lenses A+B accepted). *(Build-review fold 1.)* `sealed_exam.serve` refuses any `tp.DEV_PROBLEMS` id inside its
  refusal block, as `Unsealed`, before any row is written; the red drives `serve` itself (code fabae00ab). Solo-home is enforced at `Grower.pose_taught` and
  `EngineBinder._ids` (reds each way).

## 10. Exact CAPACITY certificate (2026-12-28, G4 thread; text and tests, for lenses A+B)
- **Claim.** No setting of the frozen reader's weights answers all of c1dw's taught texts, at either id, at any
  seed. Shown in exact arithmetic, by the growth trigger's own check (`capacity_certificate.check_farkas`).
- **Why the section 4 record was not enough.** It gives exact rank SUMS plus a float LP. Equal sums do not imply
  equal pairs ({1, 4} and {2, 3} sum alike), and the certificate is defined on the (synapse, rank) one-hot lift.
- **Witness.** For one distractor combo, multiplier 1 on each of its four texts against the other label, 0 on every
  other text. It cancels exactly on all 192 combos: on every line, the two GREET texts hold the same two ranks as
  the two GOAL texts. So it holds for any PSP kernel and any read time.
- **Every split.** A split is a set of whole combos, so any split holds at least one combo's four texts. The other
  seven responses of the incumbent do not matter: the witness uses only the GREET / GOAL constraints.
- **Reds.** A separable label (p alone) admits no witness. The plain first-fit words that section 3 rejects break it.
- **Scope, three limits.**
  1. The 52-line frozen rank code of the canonical incumbent (`canonical_incumbent`), the reader G4's arm uses,
     before any unit is grown.
  2. NOT the posed reader's 256-wide code: there c1dw is separable (`g10/red7-probe/c1dw/RESULT-C1DW.md`), so no
     posed run may say that c1dw needed growth.
  3. It says a unit is needed. It does not say that growth finds one, or that O2 can credit it.
- **On the arm itself.** `ArmLearner.diagnose()` (the growth trigger) reads CAPACITY for both ids on spent fixture seed
  10580, stack off, no grown unit.
- **Tests.** `tests/test_c1dw_large_item_kind.py`: `test_exact_farkas_witness_on_every_combo`,
  `test_exact_farkas_reds`, `test_exact_ranks_are_the_canonical_learners`.
