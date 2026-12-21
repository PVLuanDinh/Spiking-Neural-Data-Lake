# Rung 5a confirmatory read (seeds 48400-48442, run 17:35-17:57Z, 2026-12-05)

- Run code: d11e0c59, pre-data line confirmed by C and D. Reader: read.py at d11e0c59, frozen.
- Rows: confirm-d11e0c59.jsonl, one host line first per seed, identical on all 43 seeds. Output:
  reading.json. About 80 s per seed, 4 in parallel.

## Result

| stream | gate | H (JOIN mc_born - BASE, n 43) | label |
|---|---|---|---|
| rank1 (margin 0.0224) | READ (precondition -0.164 HARM; plant (i) 100% HARM) | -0.0059 [-0.0159, +0.0041] | **NO-HARM** |
| multi (margin 0.0348) | READ (precondition -0.093 HARM; plant (i) 100% HARM) | -0.0005 [-0.0091, +0.0081] | **NO-HARM** |

- No guard breach at any seed or gain.
- **rank1 at gain 1.0 alone: d -0.031 [-0.056, -0.006]**, an interval excluding zero, about 10% of
  BASE's capacity at that gain. It is one of ten report-only per-gain cells, so a chance finding of
  this kind has about a one-in-five probability. The five-gain mean hides it. It is made a
  co-primary in the m = 320 read and replicated there at m = 32 on fresh seeds.
- D (C+D confirmed this reading 17:52Z): born capacity at m = 320 moved -0.004 / -0.001, no worse
  than at m = 32.
- As stated up front, this reads only as: **32 joins cost less than 10% of capacity on two
  synthetic streams.** On multi the gate cannot exclude a loss of half the recurrent entries into
  born units; rank1 carries the gate.
- **The m = 320 read is still owed before any live-join ask. No outcome here licenses the live
  join, which stays Luan's own yes.**

## Report-only

- **H per gain:**
  - multi is NO-HARM at every gain.
  - rank1 is NOT SHOWN at gains 0.1, 1 and 3 and NO-HARM at 0.3 and 10. At **gain 1.0 rank1 has
    d -0.031 [-0.056, -0.006]**: a loss whose interval excludes 0 and reaches past the margin.
    The five-gain mean hides it (C+D's dilution point, item 7). It decides nothing; logged for
    the m = 320 read.
- **C1, JOIN - ISOLATED on MC:**
  - rank1 +0.008 [-0.002, +0.018], detectable effect 0.0145: NULL (powered).
  - multi +0.011 [+0.002, +0.021]: DIFFERENT. Joining the units into the wiring adds a little
    capacity over the same units left unwired.
- **C2, JOIN - BASE:** rank1 -0.008 [-0.018, +0.002], multi -0.003 [-0.012, +0.007].
- **C3, JOIN - BORN_LARGE:** rank1 +0.001 [-0.010, +0.012], multi +0.005 [-0.009, +0.019].
- **BORN_LARGE swing vs BASE:** rank1 -0.009, multi -0.008.
- **Plant (ii) floor at n = 43:**
  - rank1: 50% reads HARM; 12.5% and 25% NOT SHOWN.
  - multi: only 100% reads HARM.
- **Plant (iii):** MC rises with scale. rank1 +0.19/+0.54/+0.68, multi +0.10/+0.35/+0.56 at
  x4/x16/x64. This is the weak-coupling lead for the reservoir/criticality owners.
- **m = 320 (spread for the owed sized read):**
  - JOIN mc_born - BASE: rank1 -0.004 (SD 0.037), multi -0.001 (SD 0.039).
  - JOIN - ISOLATED: rank1 +0.031 [+0.022, +0.040] (SD 0.029), multi +0.039 [+0.027, +0.051]
    (SD 0.039).
