# G6 (e) REM v2 adoption screen: RESULT (counted read, 2026-12-21)

Prereg: docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md, r2, FROZEN at b04479c1b (A+B confirmed). Seeds 50640-50647
(SEEDS.md lines 191 + 193, counted, single use; read once, here). Record: record.json beside this file (driver
blob 4793efd2e, staged_sleep_bout blob 644b96313, aii_confirm blob 62e862139). Wall time 50 s, cloud.
Reds for the read: all four held on all 8 seeds (v1 twice byte-equal, deposits on >= 1 and off every deposit
stubbed, plans differ only in the REM name, fixture disjointness); no phase capped.

## Verdicts (by the frozen rule)

- Branch R (#2565 retention): NOT ADOPTED (noise-limited).
- Branch L (latest answer only): NOT ADOPTED (noise-limited).
- Both branches fail, so the outcome does not wait on Luan's conflict ruling: v2 is NOT an adoption candidate.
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
v2_off raises A (.3125-.5) but drops C_priv to .0625-.625 on 7 seeds.

## Reading (descriptive; the verdict above is the rule's)

- v2 is below v1 on B_priv on 8 of 8 seeds (by 2-6 codes), more than the twin's largest move (3 codes). So
  the "noise-limited" label is the frozen rule's and must not be read as "no cost seen": every-row REM relax
  costs the older no-conflict task in a real night.
- v2 raises A a little on 5 seeds; in branch L terms 4 of those (50640-50643) are lost corrections (B_shared
  down). No seed had its ring free of B, so no gain could be labelled "outside the ring".
- Expectation miss, recorded: r2 expected the ring to hold only C. C reached stable in ONE epoch (16 entries),
  so the ring still held B on every seed. Also C's one epoch already lowered B_priv before the night
  (.4375-.875 vs stable 1.0) despite disjoint early synapses. Seed 50647 is unusual: B stable in one epoch,
  ring holds all four sets.

## What follows (by the prereg)

Not adopted: a dated line adds `rem_v2` to `NEW_PLANS_REFUSED` (new plans refused, held plans still decode and
redo); no second attempt on these seeds. Proposed to reviewers A+B with this result before the line lands.
