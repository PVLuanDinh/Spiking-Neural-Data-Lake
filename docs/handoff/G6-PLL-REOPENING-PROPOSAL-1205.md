# G6 part (a), P-LL: proposal for the one allowed reopening (2026-12-05; PROPOSAL, not yet an amendment)

For reviewers A and B. Nothing here has been read on any seed: the argument below is from the benchmark's
construction (`sleep/lifelong_consolidation.py`), not from data. Terms already agreed: a dated amendment
written in full and confirmed by both reviewers before any read; fresh dev seeds; one attempt; a second
REFUSED is final for G6. It runs only after the store fix's final landing head and P-DP's fresh dev read.

## Why the first attempt could not separate the twin (from the code, no data)

- Each class has two prototypes ("modes"): a 4-wide window in the class's own 6-wide block, the second
  shifted by one. By the benchmark's own docstring: within a class the modes are close (cosine about 0.8),
  different classes are far (about 0.28), and "pruning a class's redundant SECONDARY mode does not lose
  the class". The benchmark was BUILT so that dropping either mode is harmless to the class label.
- The budget (6) is one unit per class. The live pruner keeps each class's higher-utility unit (in
  practice the frequent primary mode); the highest-utility-first twin keeps the other one. Both end with
  one prototype per class.
- The held-out set is mode-balanced (`TEST_PER_MODE = (10, 10)`). So live and twin are mirror images:
  live is at cosine 0.98 on the primary-mode items and 0.8 on the secondary-mode items, the twin the
  reverse. On a balanced set their expected scores are EQUAL at every noise level.
- Consequence for reviewer B's form (same construction, cut 108, a longer noise ladder): more noise
  lowers both arms together. The twin can be pushed under 108, but live goes with it, R2 (live > twin)
  stays degenerate in expectation, and the one attempt is spent on a set that cannot separate them.
  B's precondition (live not at the floor) would be met or not, but it does not create a difference.

## Proposed form: reviewer A's (a different construction), carrying B's cut and precondition

1. **Construction.** Held-out items drawn at the TRAINING mode mixture instead of evenly: per class 15
   primary-mode and 5 secondary-mode items (the training ratio 12:4), so 40 per task and 120 in all
   (DELTA 1/120 unchanged). Same prototypes, same generator, the instrument's own stream. Rationale: a
   held-out set from the distribution the learner was trained on; it is the mode balance of the frozen
   set, not its size or classes, that hides the twin.
2. **Difficulty.** The same sample-noise ladder as amendment F, extended by its last step (0.10) for a
   fixed three levels: 0.06, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50, 0.60, 0.70, 0.80.
3. **The read that chooses** (unchanged in kind): only the highest-utility-first twin, standalone, on the
   fresh dev seeds; the easiest level where the twin is at or under 108 of 120 on every seed.
4. **B's precondition, as a second gate read after the level is fixed:** at that level the live arm is
   above the floor on every fresh dev seed, floor = 60 of 120 (two classes per task, chance one half).
   If not, REFUSED, final.
5. **Fresh dev seeds:** 12041-12048 (inside G6's registered block 12001-12999, outside every part's dev,
   confirmatory, reserve and reds rows of the plan's seed table). To be claimed on SEEDS.md before use.
6. **One attempt.** No level, cut or construction is changed after the choosing read.

## What a pass would and would not mean (to be stated in the amendment)

- It would make R2 readable: the instrument can then see a prune that keeps the wrong prototype.
- It does not promise a verdict for P-LL. Against OFF (12 units, both modes kept) the live arm loses the
  5 secondary-mode items' advantage per class, so R4 (non-inferiority at 1/120) may fail under noise; the
  dev read already shows live does half of OFF's work, so "RETIRE-OR-EXEMPT" and "KEEP (efficient)" are
  both live outcomes. That is the campaign's to read on its own seeds.
- The confirmatory held-out set would differ from the brain's own `_ll_retention` read (which stays
  mode-balanced); the amendment must say the G6 read is the instrument's set, not the brain's number.

## Losing form, recorded with its strongest case

Reviewer B's ladder-only form keeps the frozen construction, which is the smaller change to the plan, and
is the right call if the reviewers judge that a held-out set at the training mixture is itself a new
instrument rather than a harder version of the old one. The symmetry argument above is why the builder
does not recommend it: it predicts REFUSED again.
