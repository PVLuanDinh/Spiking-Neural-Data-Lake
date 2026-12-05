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
