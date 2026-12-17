# Checks of the connection-picking note (PR 65 acef352fa, r2.1), 2026-12-11

Report only. Code is PR 31 at 91f36d0f; dev fixture (`tests/test_recurrent_pool.py` `_born`, `_join_to`,
the test's COL 8:1 sign mix, JOIN_SEED). Nothing here is a claim seed, and nothing touches the live brain.

## D2: the coin under the 8:1 mix leaves the drawing law (CONFIRMED)

The coin moves each existing entry whose weight sign matches the joining unit's sign. Amendment 1 forces
entries that point at joined (signed, mostly +) units to that unit's sign. So the + share of entries grows
with N, and a + join re-points about 2k * (+ share) entries, not k.

| pool N | + share of entries | entries re-pointed at the new unit (seeds) | law N*k/(N+1) | 64-seed tolerance |
|---|---|---|---|---|
| 511 | 0.553 | 8.94 (64) | 7.98 | 1.41 |
| 1023 | 0.653 | 10.44 exact expectation (5,346 matched x 2/1024); 9.88 and 10.16 on two 256-seed draws, 9.30 on the test's 64 | 7.99 | 1.41 |

At 1,023 the expected count, 10.44, sits 2.45 above the law, outside the test's 1.41. The test's own 64
seeds happened to read 9.30, inside tolerance by luck (about 3 standard errors low). So
`test_join_pre_law_matches_fresh_draw_at_n_plus_1` run at 1,024 would not be a reliable red today. Scripts:
`coin_law_check_1211.py`, `coin_law_check_1211b.py`.

## D5/D6: the spectrum past 512 (CONFIRMED, with one correction)

| N | mean abs J, coin as built | top eigenvalue, coin as built | top eigenvalue, coin off |
|---|---|---|---|
| 512 | 0.0122 | 0.421 | 0.410 |
| 1,024 | 0.0377 | 0.522 | 0.410 |
| 2,048 | 0.0595 | 0.619 | 0.410 |
| 4,096 | 0.0743 | 0.694 | 0.410 |

Lines: drift 0.051 (crossed between 1,024 and 2,048), outlier 1.5 x bulk = 0.612 (crossed by 2,048).
With the coin off the top eigenvalue stays at the born bulk, so the outlier comes from re-pointing.
Correction to the note's reading: the mean weight is the SAME with the coin on or off (re-pointing keeps
weights), so the drift-line crossing comes from Amendment 1's sign forcing under the 8:1 mix, not from
re-pointing. Script: `spectrum_check_1211.py` (about 2.5 min on 4 cores).

## R6: how the join transaction works today (feed_readout.join_in_transaction, as built)

- (i) The retention check is per join, before and after: each judged reader's held items are read on a
  copy before the join and on a staged copy after it. Any item right before and wrong after is a loss,
  and the join is held. Nothing is compared against a score taken at save.
- (ii) A held join is retried only when its retry key changes: the before-read, any reader's
  `state_mark`, or the staged params. The draw is keyed by (unit id, N). So a retry at the same N
  draws the same join, and a retry after the pool has grown draws a new one.
- (iii) Refusals are not reported per pool size. A `join_hold` row carries the params fingerprint, not
  N. This is owed (one field, `n`).
- (iv) There is one transaction per unit. When one sleep joins several units, each join is read
  against the pool as left by the joins before it, so only the join whose own read loses an item is
  held. The order is the caller's, and no live caller is wired (joins are off).
