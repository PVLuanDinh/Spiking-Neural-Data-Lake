# FREEZE: joined vs kept feed-only contrast (T117a), 2026-12-05

- Frozen file: docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md, sha256 `a7c830b1467159f59e9c9eaae538f26ce9942a5e31302f3f819b0c184d85b427` (r1 + r2 DECIDED text + wording folds +
  pre-pilot band rule + seed claims).
- Confirmed for freeze: reviewer C (read at 7837ec2, 09:20Z) and reviewer D (read at 8ed4105, 09:18Z, freeze allowed once
  the seed-gate widening, the two wording lines and the deciding claim were in), relayed by the coordinator; decided under
  Luan's standing debate rule of 2026-12-05 08:39Z.
- Seed claims: pilot 9960-9967 (SEEDS.md line 54), deciding 772000-772063 (SEEDS.md line 56).
- Built before the freeze (fixture reds only): `feed_readout.join_contrast_reading`, `permuted_row`, `ARMS`,
  `inherited_encoder_row`, the seed-gate widening `JOIN_CONTRAST_DECIDING`, the leave infrastructure.
- Not yet built: the arm driver (population for A, the transaction copy, B teaching). No pilot or deciding seed has run.

## Amendments A1 + A2 FROZEN, 2026-12-05 (before any pilot seed)

- Frozen file state: docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md at 9e78a87, sha256
  `47ebcc32388bc14fe3d5dacc1735090e26d9f05c81d6135dd1031f2754f664a2` (A1, A2, first and second condition folds).
- Confirmed: reviewers C and D (A1/A2 at 7e37514 with conditions; folds at 395ecdd and 4ebd3c9 acked; G3 amendment (d)
  r2 at c393a312 confirmed on every point), relayed by the coordinator 09:46Z-09:56Z, under Luan's standing debate rule.
- FEED-only pilot commit: the driver research/join_contrast_feed_pilot.py and the law code in
  src/snn_data_lake/growth/feed_readout.py as at 9e78a87 (unchanged at this record's commit). Candidates come from the
  landing branch's ordinal-keyed grown_source (R-KEY-UNIQUE, merged at 44dc3ec). Invocation, per pilot seed 9960-9967:
  `run_feed_seed(seed, feed_column=feed_readout.join_law_feed_column, return_rows=zero_return_rows,
  problem_a=PROBLEMS["ii.twin"], problem_b=PROBLEMS["ii.xor"])`, epochs 400, the driver's default site.
- The deciding block 772000-772063 does NOT run from this commit: its commit must carry both the ordinal keying and
  G3's seed gate (amendment (e), 9b5bc603) with a red that neighbouring seeds share no candidate stream (coordinator
  conditions 1-2, 09:56Z).

## FEED-only pilot, attempt 2: pinned build (2026-12-05, before any result)

- Attempt 1 (9ab2dba) aborted pre-data on every seed (learner deepcopy / RLock); recorded in the prereg's dated
  disclosure section. No result written or opened; seed status unchanged (C and D, 10:04Z).
- Run commit: this record's commit on claude/project-thread-a4e6s9. The population-building code is pinned to PR 23
  head **dda8fe07**: src/snn_data_lake/growth/growth_loop.py, capacity_certificate.py, grown_feed.py and placement.py
  are byte-identical to dda8fe07 there (deepcopy fix, "frozen-only licence" label, named seed block on the landing
  ordinal keying). Under the pilot rules (prereg, C and D 10:00Z) the deciding run executes the same population commit,
  or this pilot's sizing is void and the pilot re-runs on the same seeds.
- Driver: `feed_readout.run_feed_pilot_seed` (moved from research/ for the P4c ratchet at 64f5aa6, logic unchanged),
  per seed 9960-9967: `run_feed_pilot_seed(seed, feed_column=join_law_feed_column, return_rows=zero_return_rows,
  problem_a=PROBLEMS["ii.twin"], problem_b=PROBLEMS["ii.xor"])`, epochs 400, default site (density =
  DENSITY_FIXTURE_PER_MM2). Each seed in a fresh `home.throwaway_home()`; attempt 1's homes are not reused.
- Disclosed (prereg dated section): growth past the first admission is licensed by the frozen-only certificate;
  population sizes are upper bounds; each seed records `admission_batches_a` and report-only `certificate_with_units_a`.

## FEED-only pilot, attempt 3: pinned build (2026-12-05, before any result)

- Attempt 2 (7a507ad, frozen-only licence) finished: A solved on 0/8 seeds, 0 admissions, every seed ended
  LEARNING_RULE_DEFICIT; record docs/handoff/join-contrast-pilot/. Superseded for sizing (A and B).
- RE-LABEL (2026-12-06, A+B on PR 23 9df4b061 / design row 0295aebf): the attempt 2 and 3 readings
  (LEARNING_RULE_DEFICIT with certificate SEPARABLE) and the A3 screen rows, lift witnesses and pick
  are each a "certificate on the chat learner (not the taught learner); see PR 23 design row, gate 10"; details in docs/handoff/join-contrast-pilot/README.md. Outcomes unchanged.
- Run commit: this record's commit. Population build pinned to PR 23 **9e00246c**, the **frozen + grown segment
  licence**: growth_loop.py and capacity_certificate.py byte-identical to 9e00246c (grown_feed.py and placement.py
  unchanged from dda8fe07, identical at 9e00246c). Same driver call and seeds as attempt 2, each in a fresh
  `home.throwaway_home()`; the deciding run executes this same population build.

## FEED-only pilot, attempt 4 (the one attempt, A3 r2): pinned build (2026-12-05, before any result)

- A = c1d, B = ac1d (A3 r2 screen at 705bc9a, record f84b064). Population build = PR 23 **6213f824** (A and B
  confirmed): growth_loop.py byte-identical; capacity_certificate.py, grown_feed.py, placement.py identical there.
  Run commit: this record's commit. Driver `feed_readout.run_feed_pilot_seed(seed, feed_column=join_law_feed_column,
  return_rows=zero_return_rows, problem_a=PROBLEMS["c1d"], problem_b=PROBLEMS["ac1d"])`, epochs 400, seeds
  9960-9967, each in a fresh throwaway home. One attempt only (A3 r2 item 6); 772000-772063 untouched.

## Pre-data line: A/B pick unverified on the taught learner (2026-12-06 ~02:10Z; C+D decided, A+B consistent)

The A = c1d, B = ac1d choice above rests on the A3 r2 screen (705bc9a), whose premise (CAPACITY with a
lift witness on all eight seeds) was read on the 52-input chat learner, not on the learner this contrast
teaches (RE-LABEL above). So NO counted (confirmatory) join-contrast seed runs on this freeze until c1d
and ac1d are RE-SCREENED by the same A3 r2 rule on the taught learner (the posed actor's own Part D
learner on its reservoir fork), which needs gate 10's real binding (PR 23 design row 0295aebf), and with
the reader the readout-encoding row adopts (the T131 carry; D). If the re-screen agrees (c1d CAPACITY
for the taught learner, ac1d eligible as B), the freeze stands with the re-screen cited; if not, the A/B
choice goes back to C+D by its own amendment. The join reading never claims "a capacity problem for the
actor's learner" from the screen; if that premise is needed it comes from the run's own no-join arm
failing (A). Independent support, noted and not a substitute: the C16 port control read c1d CAPACITY
8/8 on the arm path (B); T131 found reader R solves c1d on 0 of 320 (D). Losing position, recorded:
C's option (b), keep the pick and read a null as INCONCLUSIVE.

## Hold note: pool size (2026-12-11, C+D)

The contrast's feed column (A2, `feed_readout.join_law_feed_column`) keeps A4's coin, 2/(N+1), now
named `_feed_p`; the join coin was rescaled on 2026-12-11 (JOIN-COIN-RESCALE-AMENDMENT-1211.md) and no
longer matches it. Under COL's 8:1 mix the sign-matched share drifts with N, which moves
`expected_out_degree` (A2's floor guard) as well. So the contrast cannot run on any pool above 256
units without its own dated amendment, signed by C and D.
