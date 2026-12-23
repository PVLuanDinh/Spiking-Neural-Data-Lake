# Refit-recovery read: confirmatory result (2026-12-11)

Seeds 50278-50333 (56, SEEDS.md line 139, board df96618), read once. Run from a detached checkout at
e8739c2e (the confirmatory line), all four arms. Margins: the dose read's, sha 8914df0f (rank1 0.0212,
multi 0.0444). Reader `read.py refit`, output `READING.json`.

## Checks (confirmatory line items 1-2): all hold

No seed is void. NOCOIN frozen and refit equal the born read exactly. PERMUTE: frozen read HARM against
unpermuted COIN-FROZEN at 512 on both streams; refit equals COIN-REFIT within 1e-9 everywhere.
HALFPERM: HARM against NOCOIN-REFIT at 512 on both streams. The read is not void.

## Result: the refit RECOVERS (NO-HARM in all four cells)

COIN-REFIT - NOCOIN-REFIT, born lines, five-gain mean MC, n = 56:

| cell | mean | lower bound (0.025) | upper bound (0.025/4) | label | frozen loss (dose form) |
|---|---|---|---|---|---|
| rank1 @ 512 | -0.005 | -0.013 | +0.006 | NO-HARM | -0.101 |
| rank1 @ 1,024 | -0.002 | -0.011 | +0.010 | NO-HARM | -0.121 |
| multi @ 512 | +0.013 | +0.002 | +0.027 | NO-HARM | -0.093 |
| multi @ 1,024 | +0.009 | -0.003 | +0.023 | NO-HARM | -0.116 |

Recovered fraction (seeds with frozen loss below the margin excluded by name):

| cell | n (excluded) | median | quartiles | minimum | seeds below 0.5 |
|---|---|---|---|---|---|
| rank1 @ 512 | 56 (0) | 0.94 | 0.74-1.15 | 0.36 | 3 |
| rank1 @ 1,024 | 56 (0) | 0.93 | 0.80-1.16 | 0.48 | 1 |
| multi @ 512 | 53 (3: 50282, 50304, 50331) | 1.12 | 0.88-1.55 | 0.27 | 2 |
| multi @ 1,024 | 54 (2: 50330, 50331) | 1.01 | 0.86-1.33 | 0.53 | 0 |

Refit gain (report only, no credit for re-pointing): 24-34 seeds per cell have COIN-REFIT above
NOCOIN-REFIT. All-lines refit (report only, overfit-confounded): -0.004 to +0.010 at 512 and 1,024.

Input gain 1.0 alone (report only, kept beside the primary): COIN-REFIT - NOCOIN-REFIT is rank1 +0.002
/ -0.007 and multi -0.006 / +0.015 at 512 / 1,024 (97.5% lower bounds -0.021 / -0.034 and -0.034 /
-0.017).

## Claim, in scope

After seed-law joins with the re-pointing coin (five-gain mean over input gains 0.1-10), refitting Z's
readout on the born lines from the stream's own training half wins the frozen readout's loss back to
within the margins at 512 and 1,024 units, on E1's rank1 and multi streams. C's sentence, word for word:
"a recovers result makes the coin's retention cost refit-dependent, conditional on replay coverage and
a per-readout refit at sleep; it does not by itself make the coin cost-free."

Caveats that bind it:
- Gain 1.0 (C's text, verbatim, replacing the confirmatory line item 4 sentence on C+D's signature):
  "At the brain's own input gain 1.0 (report-only, not sized), multi reads −0.006 at 512 and +0.015 at
  1,024, with lower bounds −0.034 and −0.017, inside the 0.044 margin. The pilot's −0.10 to −0.13 at
  gain 1.0 (4 seeds) did not repeat."
- The refit sees the same training data the born fit saw (best case for a replay refit), and every refit is
  in an overfit regime (256 features plus bias on 299 rows): fair as a paired contrast, not as absolute
  levels.
- Seed-law joiners, not grown units; no bound for grown joiners.
- One readout per stream; whether a refit costs other readouts on the same lines is not measured.

Signed by C and D (2026-12-11 ~01:27Z) as RECOVERS, NO-HARM in all four cells; both recomputed the
cells, and D checked the instrument checks from READING.json.

## Note for Luan

- **Refit-dependent.** Recovery needs a per-readout refit at sleep plus replay coverage, so the cost
  moves from "lost" to "must be refit".
- **The tail.** Minimum recovered fraction 0.27; up to 3 seeds per cell below 0.5.
- **Scope.** Seed-law joiners, born lines, best-case refit (the born fit's own training data),
  overfit regime.

D's one-line trade: re-pointing toward seed-law joiners costs a fitted readout a third to half of its
memory until it is refit, and a best-case refit at sleep brings it back within margin. The open
question for live use is replay coverage, which is unmeasured.

The live coin stays OFF (REPOINT_RULE).
