# F5 v1 reach read: does a grown unit's v1 feed column reach another problem's reader? (pre-registration draft p0, 2026-12-15)

Owner: G3 (PR 102). The coordinator ordered it at 22:31Z, ahead of exam B4, after the v2 gain design was HELD
(f5-feed-gain-v2-DESIGN-1215.md sec 7). PRE-DATA: nothing has run. The seeds are claimed on the board by the
coordinator before any run. Constraint in force (Luan, 21:58Z): "Do not train the brain for the benchmark but rather
refine a solution using the engine to help it solve problems dynamically". This read chooses no parameter. It decides
only whether a gain design is needed at all.

**For the owner:** We built feed columns so that what one problem grows can reach another problem's reader. One test
pair showed no reach; another lens saw reach on two other pairs. This read checks all six pairs on fresh brains, once,
with a "columns switched off" arm beside every number. It is not a claim that carry helps solve anything.

## 1. What is measured

- **Fixtures.** Only the three problems the posed path accepts: ii.xor, ii.twin, c1d
  (growth_loop.CANONICAL_PROBLEMS). The cells are all six ordered pairs P -> R. ii.xor -> ii.twin is the "seen" cell:
  F5-NULL-CARRY was found there at BRAIN_SEED. It is reported, but it does not count toward the decision rule
  (sec 4). Overlap is disclosed: ii.twin is in g10_stage0 KEEP and c1d is G10-alpha's Q. The read tunes nothing and
  scores no task.
- **Per seed s and cell P -> R:**
  - One fresh brain, `make_brain(seed=s, persist=True, multi_problem_port=True)`, on a throwaway scratch home. The
    path is pytest-free: no PYTEST env and SNDL_LIVE_HOME_GUARD=1. The factory seed is the brain seed.
  - P is posed UNSCOPED on join_law_ordinal.v1 columns (`apply_feed_law`) and run to its end state.
  - PLANTED, declared: `taught_problems.solved -> True` and BETA = 4, as in every carry red. The read is about
    reach, not about learning P.
  - R is then posed bound and NOT run (unsolved).
  - A P with zero births makes R's bind refuse ("unit-less join"). That seed and cell is counted as ZERO_BIRTHS. It
    is reported and is not a reach read.
- **Arms on the SAME births (claim narrowed: "v1 columns on fixed births").** Arm V1 is R's posed read as bound.
  Arm ZERO is the same read with every P-unit column zeroed in R's feed at read time. The swap is the pinned
  finding red's (`test_f5_null_carry_is_sub_threshold_drive_not_silence`). Nothing is re-grown.
- **Reads.** All are on R's first teach epoch at seed s (`teach_epochs(s, 1)`), cold, label-free, under posed_keys'
  conditions (deep-copied fork, carriers reset, empty arrivals). For each episode:
  - (a) whether R's feature vector differs, V1 vs ZERO, and the count of differing lines;
  - (b) R's cold answer (the reader's argmax over its lines' features), V1 vs ZERO.
  - Per seed: phi, the PSP of each P unit on R's texts (max and number > 0); P's birth count; the v1 per-line drive
    g * sum|col| / THR at phi = 1 (max).

## 2. Seeds

8 fresh brain seeds from G3's SEED_BLOCK (9000-9999). Each seed runs all six cells, each cell on its own fresh home:
8 x 6 = 48 runs. Excluded: 9001 and 9002 (used by the lens-B probe), BRAIN_SEED, and everything spent or claimed on
the board. The coordinator names the 8 values. A crash re-runs the SAME seed and cell, never a new seed.

## 3. Report (all figures beside the ZERO arm)

Per cell, the following figures, each with the ZERO arm's value beside it (equal by construction for (a) and (b), so
a ZERO-vs-ZERO re-read is run once per cell as the instrument check: it must be byte-equal, else the cell is
INSTRUMENT FAULT):
- REACH = seeds where (a) differs on at least one episode;
- ANSWER = seeds where (b) differs on at least one episode;
- the median and maximum differing-line count;
- phi: seeds with any P unit firing on R's texts. A seed with phi = 0 everywhere counts as NO REACH and is listed.
- ZERO_BIRTHS seeds.

## 4. Decision rule (fixed now)

- Over the five unseen cells: if REACH holds on at least 4 of the 8 seeds in at least 3 of the 5 cells, v1 reaches
  and NO gain is designed. G10 uses v1 with the corrected label (F5 record sec 7.1) and the zero arm beside every
  figure.
- Otherwise reach at v1 is rare, and a gain design r2 is drafted, carrying every fold of v2 r1 (sec 7 there). It is
  confirmed on seeds disjoint from these.
- Either way: no benefit claim. Features or answers moving is reach. Whether carry helps a solve is G10's read.
- The seen cell and phi = 0 seeds are reported and never rescored.

## 5. Runner and reds (before any run)

- Runner `tests/f5_v1_reach_read.py` (a driver, not a test module), one JSON per seed and cell in an out dir, plus a
  `--read` mode run ONCE after all 48 rows. Its sha is pinned in the record before the first seed.
- Reds:
  - the ZERO-vs-ZERO self-check;
  - planted solves declared in every row;
  - the runner refuses any seed outside the claimed list;
  - the runner refuses a live home;
  - the answer read is the reader's own argmax (no new decision rule).
- Cost estimate: about 20-40 s per run (one P growth plus reads), about 30 min in all. Cloud dev platform, stated in
  each row.

## 6. Questions for the lenses

- Q1 Is the 4-of-8 in 3-of-5 rule a fair "reach is not rare" bar, and is it fixed before any data?
- Q2 Is planting acceptable for a reach read, given the claim is reach on fixed births and not learning?
- Q3 Is (b), answer moving, the right second read, or should it be the held_out.v1 drive vector?
- Q4 Anything that would let this read be cited as carry benefit or as retention evidence?
