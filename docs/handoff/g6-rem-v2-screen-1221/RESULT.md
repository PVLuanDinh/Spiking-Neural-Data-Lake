# G6 (e) REM v2 adoption screen: RESULT (counted read, 2026-12-21)

Prereg: docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md, r2, FROZEN at b04479c1b (A+B confirmed). Seeds 50640-50647
(SEEDS.md lines 191 + 193, counted, single use; read once, here). Record: record.json beside this file (driver
blob 4793efd2e, staged_sleep_bout blob 644b96313, aii_confirm blob 62e862139). Wall time 50 s, cloud.
Reds for the read: deposits on >= 1 and off every deposit stubbed, plans differ only in the REM name, and
fixture disjointness held on all 8 seeds; no phase capped. CORRECTION (reviewer A): the "v1 twice byte-equal"
red was NOT run on the counted seeds (the counted run passed no rerun, and `read_reds` then reported True by
default); it held where the prereg asks for it, in the driver's test on smoke seed 61000. `read_reds` now
records None when there is no rerun (red in tests/test_g6_rem_v2_prereg.py; driver changed after the read).

## Verdicts (by the frozen rule)

- Branch R (#2565 retention): NOT ADOPTED (noise-limited).
- Branch L (latest answer only): NOT ADOPTED (noise-limited).
- Both branches fail, so the outcome does not wait on Luan's conflict ruling: v2 is NOT an adoption candidate.
  Reviewer A recomputed from record.json: R fails clause 2 (B_priv below v1 by more than one code on 8/8);
  L fails clauses 1 and 2 (B_shared below on 6 seeds; lost corrections 50640-50643).
- "Noise-limited" is the frozen label: the v1 twin moved B_priv and B_shared by more than 1/16 on 3 seeds each.

## Per seed, replay-on arms (A, B_priv, B_shared, C_priv)

| seed | ring at bout start (A / B overlap / B_priv / C) | v1 | v2 | v1 twin |
|---|---|---|---|---|
| 50640 | 0 / 25 / 23 / 16 | 0, .9375, .9375, .9375 | .1875, .625, .375, .9375 | 0, .9375, 1, .9375 |
| 50641 | 0 / 23 / 25 / 16 | 0, .875, .8125, 1 | .125, .75, .4375, 1 | 0, .8125, .9375, 1 |
| 50642 | 0 / 25 / 23 / 16 | 0, .9375, .9375, 1 | .0625, .8125, .75, 1 | 0, .9375, .9375, 1 |
| 50643 | 0 / 24 / 24 / 16 | 0, 1, .875, .9375 | .0625, .75, .5625, .9375 | 0, 1, .5, .9375 |
| 50644 | 0 / 25 / 23 / 16 | 0, 1, .9375, 1 | 0, .75, .75, 1 | 0, .875, .9375, 1 |
| 50645 | 0 / 24 / 24 / 16 | 0, .75, 1, 1 | 0, .5625, .8125, 1 | 0, .9375, 1, 1 |
| 50646 | 0 / 23 / 25 / 16 | 0, .8125, .9375, 1 | .0625, .4375, .9375, 1 | 0, .875, .5625, 1 |
| 50647 | 16 / 16 / 16 / 16 | .4375, .625, .25, .9375 | .4375, .25, .25, 1 | .75, .875, .25, 1 |

Deposits-off arms (reported, decide nothing): v1_off ends B_priv = B_shared = 0 and C_priv = 1 on 7 seeds;
v2_off raises A (.3125-.5) on 7 seeds and lowers C_priv on all 8 (to .0625-.625; 50647 .375 to .125).

## Reading (descriptive; the verdict above is the rule's; corrected per reviewer A)

- Descriptive, not tested by the frozen rule: v2 ended below v1 on B_priv on all 8 seeds (2-6 codes), while
  the twin moved both ways (3 up, 2 down; largest 4 codes, on 50647; on A the twin's largest move is 5, on
  B_shared 6). v2's drop exceeds 4 codes on only 3 seeds. From the pre-night value, the v1 and twin nights
  raised B_priv on 7 seeds and the v2 night lowered it on 4. Whether every-row relax costs an older task needs
  its own prereg. No cost claim is made here.
- v2 raises A a little on 5 seeds; in branch L terms 4 of those (50640-50643) are lost corrections (B_shared
  down). No seed had its ring free of B, so no gain could be labelled "outside the ring".
- Expectation miss, recorded: r2 expected the ring to hold only C. C reached stable in ONE epoch (16 entries),
  so the ring still held B on every seed. C's one epoch already lowered B_priv before the night on 7 of 8
  seeds (50647 stayed 1.0) and B_shared on 6, despite disjoint early synapses.
- Deposits off: v2_off lowers C_priv on 8 of 8 seeds (50647: .375 to .125).
- For the ring row: on 50647 the ring held old A entries, and v1's own night lost the correction (A 0 to
  .4375, B_shared 1.0 to .25; the twin the same way). One seed, but exactly the case a latest-answer ring key
  would remove.

## What follows (by the prereg)

Not adopted: a dated line adds `rem_v2` to `NEW_PLANS_REFUSED` (new plans refused, held plans still decode and
redo); no second attempt on these seeds. Proposed to reviewers A+B with this result before the line lands.
