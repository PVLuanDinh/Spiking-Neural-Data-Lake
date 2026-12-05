# A grown unit's posed-path feed column: options for the debate (B2), 2026-12-05

Draft, cloud thread "Build the join-fed unit live caller". UNCERTIFIED. Nothing ruled.

## The gap

`CanonicalGrowthAdapter.admit` (growth_loop.py:1155) installs a grown unit only if the binding's
`config["projections"][str(unit_id)]` holds its `"feed"` column (one weight per pool unit, 256 today) and its
`"return"` rows; the projections are frozen at bind time, so every unit the source can emit needs its column before
growth starts. No repo text says how that column is drawn. The tests use zeros. A zero column makes a fed unit
invisible to the pool (`feed_drive` = w_feed @ segment_psp), so growth on the posed path cannot help, and the
joined-vs-feed-only contrast (frozen, JOIN-CONTRAST-PREREG-DRAFT-1205.md) has no FEED arm that can solve problem A.
The G3 plan (g3-growth-loop.md 2.10) says only "projects into the G1 reservoir through declared input synapses" and
names a norm-matched random-feed control.

## Options

- **(a) Declared random column, norm-matched.** Column j = |N(0, 1)| x sign(unit) from
  `numpy.random.default_rng(stream(unit_id))`, scaled to a fixed L2 norm. Recommended norm: the born encoder rows' mean
  L2 norm (`recurrent_pool.mean_row_norm(pool.w_in)`), so one fed unit's full PSP drives the pool about as hard as one
  percept input row. Dale-signed by construction (`check_feed` passes). Same shape as `grown_feed.random_feed`, so G3's
  random-feed control is the same law with another stream. Cost: the column carries nothing the unit learned; the
  learner's readout must find the unit's effect in the pool.
- **(b) Derived from the unit's trace-trained 52-row.** For example, pool unit i takes the unit's input weights
  projected through the pool's encoder (w_in[i, :52] . w_in_unit), clipped to the unit's sign. It ties the column to
  what the unit learned, but it is a new learned-looking map with no reviewed rule, and it couples the feed to the
  encoder that PR 14 may swap.
- **(c) Zero.** What the tests do. Growth is inert on the posed path; the contrast cannot run.

## Recommendation

(a), with the stream keyed by unit_id inside the seed's own block (so a fed unit's column is fixed by its identity,
never redrawn) and the norm rule above. It is the simplest rule that makes growth act, it is already the G3 control's
law, and it does not depend on the encoder swap. To settle in the debate: whether the norm should instead be matched
to the pool's recurrent row norm, and whether the column is a G9 binding value (the G9 re-cut thread) rather than this
contrast's.
