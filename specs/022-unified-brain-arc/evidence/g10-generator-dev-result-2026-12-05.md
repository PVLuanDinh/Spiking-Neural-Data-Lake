# G10 generator, dev read: result (2026-12-05)

> **A dev read. Nothing here fills a rung or enters a claim sentence.** UNCERTIFIED; no battery run.
> Rules: `g10-prereg-DRAFT.md` section 8d and its amendment, written, confirmed by reviewers A and B and
> committed before any result was opened (PR 28 at `c27b7e5`, `2b18661`, `feb7062`; reading code `39b1a9e`).

- Instrument: `instruments/g10_generator_dev.py`, on the bare incumbent learner in one process (no Brain, no
  lake, no home), cloud container. Seeds 48226-48233 (board line 69), world = the seed's position, 0 to 7.
  Reserve 48234-48241 unused.
- 18,528 sittings in the main run; 2,448 in the across-world run (learner seed 48226 on all eight worlds).
- The computed reading is `g10-generator-dev/reading.json`. The row files are not committed (4.5 MB and
  0.6 MB); they rebuild exactly from the instrument, and their sha256 are `4e2b8ab2...3e7dfb` (main) and
  `37f23eee...431974` (across-world).
- Opened once, after both runs ended.

## Sample size (P1)

Eight seeds, the claimed block and its cap, fixed before the run; not sized for power. No measured SD
existed for generated problems before this read. One look, so no spending function. The effect looked for in
the shift reading was a sign change with a target of two standard errors in each phase; futility was the
written outcome table. The P4 and P4b lines are permutation quantiles (2,000 permutations, 0.95).

## The pass lines

| reading | 2 items (`sep3`) | 4 items (`sep4`) | line | verdict |
|---|---|---|---|---|
| P1 positive control, sat slots, share solved at the best rate (0.02) | 1.000 | 1.000 | >= 0.875 | PASS |
| P1 on generations 12 to 16 | 1.000 | 1.000 | >= 0.875 | PASS |
| P1t positive control, TRAIN slots | 1.000 | 1.000 | >= 0.875 | PASS |
| P2 floor, sat slots: share of fresh sittings solved at the first read | 0.054 | 0.077 | < 0.5 | PASS |
| P2t floor, TRAIN slots | 0.037 | 0.051 | < 0.5 | PASS |
| P3 late generations: share of carried sat sittings at the first read | 0.048 | 0.029 | < 0.5 | PASS |
| P4 block effect inside each world (statistic against its permutation line) | 44,241 vs 20,854 | 69,500 vs 38,641 | at or below the line | **FAIL** |
| P4 plants: cap plant caught; smallest multiplier caught | yes; 1.25 | yes; 1.25 | cap plant caught | check valid |
| P4b world effect, learner seed 48226 | 4,549 vs 1,619 | 7,697 vs 2,981 | at or below the line | **FAIL** |

Solved share per seed was 1.000 on every seed and every generation at rates 0.02 and 0.06. At 0.20 the pooled
share fell to 0.995 (2 items) and 0.901 (4 items).

**Shift.** In both families (`sep34`, `sep43`) the best rate was 0.02 before generation 8 and 0.02 from it. No
crossover; two chances were read (3 rate pairs, 2 phases, 2 families). By the written rule TUNED-FIXED reads
INCONCLUSIVE on v1. The written expectation (2 items favours the high rate) was wrong: the lowest rate was
cheapest for the carried learner at both item counts.

Mean EXAM cost of the carried arm, presentations:

| family | phase | 0.02 | 0.06 | 0.20 |
|---|---|---|---|---|
| `sep34` | 2 items (before) | 20.5 | 23.3 | 47.2 |
| `sep34` | 4 items (after) | 39.6 | 44.4 | 76.2 |
| `sep43` | 4 items (before) | 27.6 | 33.6 | 75.2 |
| `sep43` | 2 items (after) | 22.1 | 26.8 | 46.4 |

## What the outcomes mean, by the written rules

1. **Both levels are usable as problems.** The learner solves them, they are not free, and late generations
   still cost something. This is what stage 0 could not show on the registered problems.
2. **Exchangeability FAILED, on both levels and both forms.** A fresh learner's cost depends on which unmet
   codes a problem uses. By the amended rule this does not by itself force the three-generation private-codes
   design: one crossed check on the reserve comes first, by dated amendment. Until that check passes, **the
   conveyor may not carry an EXAM reading.** P4b rests on one learner seed and says only: for seed 48226,
   worlds differed (mean cost per world at rate 0.02 ran from 10.5 to 22.0 presentations on 2 items, 18.2 to
   31.0 on 4). The check was sensitive: a block made 1.25 times dearer was caught.
   Author's hypothesis, NOT tested: the learner starts with seeded weights per input code, so which codes are
   easy differs by learner seed (a seed-by-code interaction) and there may be no code that is hard for every
   seed. P4 cannot separate these (world and seed are the same thing in this block) and P4b has one seed. The
   crossed check is the test of it.
3. **No shift candidate.** The item count does not change which rate is best. TUNED-FIXED is INCONCLUSIVE.
4. **The named floor negative appeared, as pre-written.** The carried learner was SLOWER than a fresh one on
   the same problems, on both labels:

   | carried minus fresh, presentations (at 0.02) | TRAIN | KEEP | EXAM |
   |---|---|---|---|
   | 2 items | +5.2 | +3.6 | +3.9 |
   | 4 items | +14.9 | +4.0 | +3.6 |

   Per label the differences ran from +4.1 to +8.0 on 2 items and +4.2 to +16.8 on 4 items; neither label
   escaped. By the written rule this reads "the stream's context words interfere"; it fills no rung and is not
   a finding about the brain.
5. KEEP cost minus EXAM cost by generation (report only) swung between about -14 and +15 presentations with
   no trend.

## What was learned beyond the written lines (descriptive, not tested)

- **The readout learning rate is a one-sided knob on this stream.** For the carried learner 0.02 beat 0.06
  beat 0.20 everywhere (mean sat cost on 2 items 20.4 / 23.6 / 44.0; on 4 items 29.2 / 34.8 / 73.4). 0.02 is
  the END of the pinned range. A selector over this one setting can only walk to the floor of its range and
  stay; a fixed tuning finds the same value. So on v1, as built, "tunes its readout learning rate" cannot
  beat TUNED-FIXED even in principle. The range may narrow by dated amendment but never widen after a read.
- For a FRESH learner the middle rate was cheapest (2 items 16.7 / 15.0 / 26.3; 4 items 25.3 / 20.3 / 38.6). So
  the best rate does differ between a learner that carries weights and one that does not; that is a
  carried-versus-fresh difference, not the planted shift.
- This read was on the bare learner in one process. Prices, ticks and the engine path are the stream pilot's.

## A disclosure that arrived AFTER the result was opened

G2's author's disclosure 2 (contract r2.2, section 2a) was relayed at 11:41Z; this read's result had been
opened at about 11:40Z. It was therefore NOT written before opening, and is stated here as a post-hoc
caveat, not a pre-registered rule. In the 2-item shape the context word's own label is fixed by slot (EXAM 0,
KEEP 1 0, KEEP 2 1, TRAIN 0). What it touches in this read:

- R1 (KEEP cost minus EXAM cost, 2 items): pools KEEP 1 with KEEP 2 and compares with EXAM, so it carries the
  asymmetry. It was report-only and showed no trend; it should not be read as "KEEP and EXAM cost the same".
- P4 (2 items): every interior block is sat once in each of the three sat slots, so the slot asymmetry is
  balanced across blocks and cannot by itself produce a block effect; the first and last blocks are not
  balanced. P4's verdict (FAIL) is unchanged in direction by this, but the crossed check must balance slots.
- P1, P2, P3 pool slots against a fixed line; their verdicts do not depend on it. The 4-item shape is not
  affected.

## Settled by both reviewers (round 1, relayed 2026-12-05 11:46Z)

1. The reading stands as written. The late disclosure does not weaken the P4 fail; it is a caveat on R1 only.
2. **v1 carries NO rung.** It stays the engine-path shake-down and price read. No further effort is spent to
   rescue a rung on v1.
3. The rate's range may not be widened downward after this read.
4. **In plain words: rung 1's sentence, "a brain that kept what it learned solved later problems from fewer
   presentations", is currently FALSE IN SIGN on the bare learner.** On these problems the learner that
   carried its weights needed more presentations than a fresh one, on every role and both labels.
5. Both reviewers tie that to the shared-weights finding on PR 23: teaching a second problem on one learner
   erases the first through shared filler lines, common label neurons and a whole-row stabilizer rescale.
   v1 is to be reused as the cheap testbed for that mechanism; that use fills no rung, and its shape is still
   in the reviewers' round 2.

## Decided by both reviewers (three rounds, both signed 2026-12-05 11:47Z)

1. **The crossed check is NOT run on v1.** Exchangeability FAILED on v1; the conveyor carries no EXAM reading
   on v1; this is final for v1. It is a WAIVER of the second chance, never a pass.
2. The reserve 48234-48241 stays unspent and claimed, usable only by dated amendment.
3. The seed-by-code explanation stays labelled UNTESTED: P4b cannot tell "a code hard for every seed" from
   "which codes are easy depends on the seed".
4. Before ANY stream's EXAM reading rides the conveyor (the growth stream first), a crossed check is required
   and pre-written: each seed sits two worlds, each world is sat by two seeds, slots balanced, the statistic
   and its permutation line fixed, both outcomes and what each allows stated. "Code difficulty cancels in
   paired contrasts" is argued then, with its own check. If the outcome is "hard for every seed", the cause is
   found before any private-codes fallback is built (the filler lines are the first suspect).
5. v1's reuse: the testbed for the shared-weights mechanism, planned in
   `g10-shared-weights-testbed-PLAN-2026-12-05.md`. It fills no rung.

## What this leaves open

Nothing on v1's rungs: there are none. Open work: the shared-weights testbed (its own plan and dev block), and
the engine-path shake-down and price read, which waits for the engine binder's re-merge.
