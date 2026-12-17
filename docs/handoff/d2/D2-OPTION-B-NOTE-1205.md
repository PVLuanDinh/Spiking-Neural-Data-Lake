# D2 option (b): weight-scale or gain lever, owner question note (2026-12-05)

RULING D-355 holds option (b) back for the owner until option (c) has nulled. It now has: D2 was signed NULL,
not reached at 256 units, mask only (`specs/022-unified-brain-arc/evidence/d2-criticality-mask-null-record.md`,
PR 34).

## What the lever changes

Today the reservoir sits at a damage branching ratio of about 0.3 to 0.6. The band is 0.95 to 1.02, the
"edge of chaos" where theory expects the most separation and memory. Rewiring alone does not move the pool
there. Two settings do:
- the recurrent weight scale w (today 0.25 against a threshold of 1.0);
- the input gain g (today 4).

The supercritical witness (k 32, w 1, g 8) reads 1.06, so somewhere between today's values and the witness the
pool crosses the band. Both settings belong to TUNED, `carried_state_campaign.TUNED`, which is the result of the
G1(b) tuning campaign and is the live reservoir's config (`PD_POOL_CONFIG`).

## What it risks for the tuned pool

- **Earlier results.** TUNED was chosen for the readouts' tasks. A pool nearer criticality can separate inputs
  better or can blur them: noise spreads further and activity can run away. G1(b), G1(c), the G5 D1 binding
  (pool CRC pins), E1 and D3's "constant 1.0 stays" were all measured at TUNED, so a change re-opens what they
  claim.
- **Saved reservoir records.** A new w or g changes the pool's `params_crc`, so every saved reservoir record
  refuses to restore under the new law. The live default can only move with a migration, and the first live
  restart on it is the owner's own yes.
- **Never-forget (P4b).** The lever touches nothing stored in the lake. The risk is only to what the pool's
  readers have learned on TUNED features.

## What it costs to measure (no live change)

1. **Pilot, task-free, CPU minutes.** Run the same instrument (`d2_sweep.py`'s estimator, the same reds, the
   same reader rules) over a w grid at k 8 (for example 0.25 to 1.0) and a g grid. It finds where the pool
   enters the band and how wide the band is. That is about 1 s per pool, so minutes on 8 dev seeds from the
   board.
2. **Memory read, CPU hours.** At the in-band setting against TUNED, read E1's wiring-visible streams rank1 and
   multi (the D3 harness, pool level), sequential and powered. The wake MC is not memory evidence.
3. **Engine read, later.** Posed problems only on those the PR 31 census labels REACHES ANSWERS, three arms at
   equal budget. Changing TUNED itself would then need its own pre-registered campaign and the owner's yes.

## Options

| option | what happens |
|---|---|
| 1. Measure only (recommended) | Run the pilot and the memory read off the live path. TUNED and the live pool stay unchanged. A change to TUNED comes back to Luan only if the in-band pool beats TUNED on memory. |
| 2. Not now | D2 stays parked on its null record, with the 2,560-unit re-test inside D3's campaign. The lever question returns after that re-test. |
| 3. Change TUNED now | Not recommended: it re-opens G1(b), G1(c), G5 D1 and E1 with no evidence that it helps, and it breaks restore of saved reservoir records. |

**Recommendation: option 1.** It costs CPU minutes for the pilot and hours for the memory read, and changes
nothing live. It answers the one question the null leaves open: whether criticality helps this pool's memory at
all. That answer matters more as the brain grows, because the same lever is set again at every size. The
predicted 2,560-unit re-test is not expected to answer it.

**Outcome (2026-12-05 23:21Z, C+D signed).** Luan chose option 1 (measure only).
- At 256 units, the pool at w 0.8125 holds more E1 memory than TUNED beyond its firing rate
  (WG-MEASURE-PREDATA-1205.md, sections 10-10b).
- The curve read then showed memory still rising, or flat, past the criticality band up to w 2.0. That weakens
  this option's premise (tune toward the band): the band is not a memory target for this pool.
- Next is a weight-scale memory and stability read at N = 2,048 (WG-CURVE-PREDATA-1205.md, row (b)).
- TUNED is unchanged.
