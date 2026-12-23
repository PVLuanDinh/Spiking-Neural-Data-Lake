# Replay-coverage pilot: result (2026-12-11, never counted, unlabelled)

Seeds 48483-48486 (SEEDS.md line 140, board e3853d0), DEV only, run from a detached checkout at
4690c149 (text r1 82bf6d31). Arms COIN, NOCOIN, HALFPERM (on NOCOIN) at the 1,024 mark. Margins: the
dose read's, sha 8914df0f (rank1 0.0212, multi 0.0444). Reader `read.py cov`, output `READING.json`.

## Checks

- No seed is void: f = 1 reproduces the refit read exactly, NOCOIN is exact, law_met holds.
- **HALFPERM gate: FAILS on rank1.** HARM on multi; rank1 reads "LOSS BEYOND MARGIN, NOT SHOWN" (mean
  below -margin, but at 4 seeds the 0.025/10 bound does not cross). By the reader's rule the read is
  VOID (PLANTS_DID_NOT_FIRE) and unlabelled. It is the same 4-seed power pattern as the refit pilot's
  PERMUTE check; C+D rule how the check moves.

## Pilot values (unlabelled; five-gain mean, n = 4)

| cell | COIN-REFIT(f) - NOCOIN-FROZEN | NOCOIN-REFIT(f) - NOCOIN-FROZEN (data-only) | COIN-REFIT(f) - NOCOIN-REFIT(f) (join-only) |
|---|---|---|---|
| rank1 f 1.0 | -0.005 | 0.000 | -0.005 |
| rank1 f 0.9 | -0.018 | -0.014 | -0.004 |
| rank1 f 0.5 | -0.147 | -0.148 | +0.000 |
| rank1 f 0.25 | -0.134 | -0.134 | -0.000 |
| rank1 f 0.1 | -0.150 | -0.144 | -0.006 |
| multi f 1.0 | -0.037 | 0.000 | -0.037 |
| multi f 0.9 | -0.058 | -0.020 | -0.038 |
| multi f 0.5 | -0.206 | -0.192 | -0.014 |
| multi f 0.25 | -0.257 | -0.263 | +0.006 |
| multi f 0.1 | -0.250 | -0.272 | +0.023 |

Recovered fraction, median (minimum): rank1 0.99 (0.65) at f 1.0, 0.83 (0.62) at 0.9, and negative from
0.5 down; multi 0.73 (0.49) at 1.0, 0.59 (0.40) at 0.9, and negative from 0.5 down.

## What the pilot shows (not a claim)

Below f 0.9 the refit loses far more than the join did, and almost all of it comes from refitting on
fewer rows: the no-join refit at the same f loses the same amount. At f 0.5 and below the training rows
(at most 150) are fewer than the features (257). In this overfit regime a partial-replay refit is worse
than keeping the frozen readout, whether or not a join happened. The join-only part stays small at
every f.

## Sizing (fixed at f 0.5, fold 2)

On the upper 80% SD bound: rank1 n 77 (sd 0.038), multi 21, so n = 77, ABOVE cap 64. Goes back to D
before any claim (r1 section 5). Plain SD: 27 and 9.
