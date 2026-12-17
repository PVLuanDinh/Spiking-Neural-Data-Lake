# Refit-recovery pilot: result (2026-12-11, never counted, unlabelled)

Seeds 48479-48482 (SEEDS.md line 138, board 1af4aa0), DEV only. Run from a detached checkout at
38e8574c (the pre-pilot line's commit; build 9ade6213). Arms COIN, NOCOIN, PERMUTE (on COIN's pools),
HALFPERM (on NOCOIN's). Margins: the dose read's, sha 8914df0f (rank1 0.0212, multi 0.0444). Reader:
`read.py refit`, output `READING.json`.

## Instrument checks

- NOCOIN-FROZEN and NOCOIN-REFIT equal the born read exactly on every seed, mark and gain. Coin moves
  the read at 512 and law_met holds. No seed is void.
- **HALFPERM gate (pre-pilot line item 1): PASSES.** HARM against NOCOIN-REFIT at 512 on both streams.
- **PERMUTE:** the refit equals unpermuted COIN-REFIT within 1e-9 on every cell (the refit recovers
  what it should). The frozen fall below unpermuted COIN-FROZEN at 512 reads HARM on multi, but on rank1
  only "LOSS BEYOND MARGIN, NOT SHOWN": the mean is below -margin, but at 4 seeds the 0.025/4 bound
  does not cross. Under r1 section 4 as clarified ("read as HARM"), this half of the check FAILS on
  rank1. It is an underpowered pilot cell, not an instrument fault. C+D rule whether the read runs.

## COIN - NOCOIN at each mark (five-gain mean; in brackets input gain 1.0, report)

| mark | rank1 frozen | rank1 REFIT | multi frozen | multi REFIT | REFIT-ALL r1 / multi (report) |
|---|---|---|---|---|---|
| 320 | -0.072 | -0.012 (-0.017) | -0.055 | -0.000 (-0.043) | +0.002 / -0.004 |
| 384 | -0.071 | -0.024 (-0.041) | -0.074 | +0.005 (-0.029) | -0.030 / +0.010 |
| 512 | -0.096 | -0.013 (-0.016) | -0.095 | +0.017 (-0.100) | -0.020 / -0.010 |
| 768 | -0.103 | -0.002 (+0.014) | -0.104 | -0.019 (-0.130) | +0.010 / +0.008 |
| 1,024 | -0.111 | -0.006 (-0.015) | -0.113 | -0.017 (-0.105) | +0.026 / +0.043 |

Recovered fraction (512 / 1,024; no seed excluded): rank1 median 0.89 / 0.93, minimum 0.60 / 0.68;
multi median 1.13 / 0.84, minimum 0.57 / 0.28. Refit gain (report only, no credit): 1-2 seeds per cell,
up to +0.083. The refit's means sit inside the margins at the five-gain mean. At input gain 1.0, multi
still loses about 0.10-0.13 after the refit (report only).

## Sizing (r1 section 5)

Upper 80% SD bound at 1,024: rank1 n 49, multi n 56, so n = 56 (under cap 64). Plain SD: 18 and 20.
Sized at a true difference of 0, as the text says; multi's pilot mean at 1,024 is -0.017.

Disclosures (pre-pilot line item 2): all refits are in an overfit regime (256 features plus bias on 299
rows); the all-lines refit is overfit-confounded and report-only.
