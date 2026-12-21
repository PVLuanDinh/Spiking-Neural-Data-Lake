# Gate 2 residual: desk measures and design note (Dec 11, r0, for C+D)

Asked by C+D at 07:18Z after the desk diagnostic (forcing-gate2/DESK-DIAG-1211.md, 36434fdd). Everything
here is report-only, on the same three seeds (50410, 50412, 50413), multi stream, gain 0.1, law
0fcf0918, re-run deterministically. No gate was read and no seed was spent. Limit stays 1,024, joins
off, coin held, no amendment in effect.

Files (forcing-gate2/): desk_corr.py -> corr-*.json; desk_drive.py -> desk-drive-*.json;
desk_two_null.py -> desk-two-null-*.json.

## 1. C's two measures (asked)

(a) Recurrent input variance over ticks, var(Σ w·s(t-1)), per unit, median by group, and its ratio
to the independent-pres sum Σ w² var(s_pre) (1.00 = pres add as if uncorrelated).

(b) Mean pairwise spike-count correlation among each unit's distinct pres (self excluded), counts in
10-tick bins (60 bins). Pairs with a silent pre are undefined and skipped. Only 13-27% of pairs are
defined at gain 0.1, because the median pre is silent.

Born vs depth-8+ joiners at 4,096 (born / BASE / MAG_RMS / PRES):

| seed | input var (median) | var ratio | pre corr (median) |
|---|---|---|---|
| 50410 | .0092 / .0140 / .0028 / .0111 | 1.00 / 1.02 / 1.01 / 1.00 | .168 / .202 / .207 / .208 |
| 50412 | .0094 / .0132 / .0025 / .0107 | 1.00 / 1.02 / 1.01 / 1.00 | .169 / .195 / .196 / .186 |
| 50413 | .0087 / .0131 / .0026 / .0105 | 1.00 / 1.02 / 1.01 / 1.00 | .177 / .186 / .194 / .181 |

Under both candidate rules, the deep band's input variance is at born's level (PRES, +.002) or far
below it (MAG_RMS, about 0.3x). The variance ratio is 1.00-1.01, so correlated pres add no variance.
Pre correlation is higher in the 8+ band by only .004-.040. The pattern is the same at 1,024 and
2,048 (corr-*.json).

**Reading: the stated test is not met.** C's rule was "both higher in 8+ under both rules". Input
variance is not higher under MAG_RMS, and the ratio shows no correlation-driven variance under
either rule. D's spread mechanism (correlated variance along joiner-to-joiner chains) is not what
drives the residual on these seeds.

## 2. What the measures turned up (not asked; one extra desk check each)

At gain 0.1 the rate is set mostly by the encoder drive, not by recurrence. Deep joiners' recurrent
mean input under MAG_RMS is below born's at the 90th percentile (.068-.088 vs .082-.111). Yet their
rate p90 is still above born's. So the excess comes from the drive side.

- **Encoder drive** (desk-drive-*.json): at the 90th percentile, joiners' mean drive is higher than
  born's on all three seeds and in every arm (+.012 to +.026). The arms share one encoder law, so the
  difference is the same under all of them.
- **Encoder rows.** Joiner encoder rows have the same law as born rows. Mean row-sums over 3,840
  joiners are .017 / .011 / -.007; their SD is .99-1.01. The 256 born rows on these seeds read
  -.029 (SD .94), .007 (SD .995) and -.125 (SD 1.01). On 50413 the born mean sits 2 standard errors
  low (SE of a 256-row mean ≈ .062).
- **Two-sample null** (desk-two-null-*.json). The gate-2 overall null and the desk diagnostic's
  size null hold born p90 fixed: they resample only the joiner side, from born's 256 rates. Born p90
  is itself a 256-unit sample of the same law, and joiners are fresh draws of it. Resampling both
  sides (n from born, and 256 from born) gives this 97.5th percentile:

| seed | one-sample (768 / 1,792 / 3,840) | two-sample (768 / 1,792 / 3,840) |
|---|---|---|
| 50410 | .036 / .030 / .022 | .067 / .067 / .062 |
| 50412 | .048 / .043 / .042 | .090 / .088 / .083 |
| 50413 | .043 / .028 / .015 | .079 / .073 / .070 |

Against the two-sample null, every candidate overall gap on the failing seeds is inside, at every mark
(largest: 50413 MAG_RMS .058 vs .070 at 4,096). BASE stays above it at 2,048 and 4,096 on all three
seeds (.075-.112 vs .062-.088), so the BASE-must-fail control would still hold.

The one-sample null shrinks as n grows, while born's own sampling error stays fixed at n = 256. That
alone makes a fixed seed-level offset look like "real, and growing with N". This is how the desk
diagnostic's reading (1) was reached.

**Correction to DESK-DIAG reading (1):** "real at 2,048 and 4,096" holds only against a null that
treats born p90 as exact. With born's sampling error included, the candidates' residual on these three
seeds is inside reference noise. The fixed .025 bar is smaller than that noise (two-sample 97.5th
pct .062-.090 at n = 3,840).

This is a desk reading on three seeds chosen because they failed. It is not a re-read, and it
changes no signed result: gate 2 stays FAIL as signed.

## 3. Options (C+D's order), each with its law, reds and scale line

Today's longest chains are 29 / 43 / 59 at 1,024 / 2,048 / 4,096, about +14 per doubling. Carried to
10^6 units that is about 170; to 10^9, about 310.

**(a) Joiner-to-joiner cap (D).** Bound the share of a joiner's pres that are other joiners, so each
keeps at least m of its k born pres.
- Amends: draw_join's row law (G3's owner signs).
- Reds: Dale, law, bound, born rows byte-equal, coin-off top eigenvalue = born.
- What it does: it lowers the weight of joiner chains geometrically, by (1-m/k) per hop. It does not
  bound depth, because one joiner pre still extends a chain.
- Scale: born is 256 units. At 10^6 joiners with m ≥ 1, each born unit feeds about 4,000+ joiners,
  and at 10^9 about 4×10^6. Born out-degree then grows linearly with N, and born spikes dominate the
  whole pool. To scale, "born" would have to become "an older generation", which is a new law.
- Evidence: section 1 shows no chain-variance mechanism for it to act on.

**(b) D3 adaptive threshold row (PR 34), first among homeostatic options (C).**
- Its two rules are NULL at 256 (signed). A re-test at ≥ 2,560 units is already owed in the D3/D2
  campaign; this residual could ride that campaign as a report-only cell.
- Amends: the pool threshold (constant 1.0 today; the live pool refuses thr_* by design).
- Reds: the existing D3 reds, and the static red that the live pool equals main's constant.
- Scale: per-unit, O(N) per tick, no growth in fan-in or fan-out.
- It acts on rate, not on the drive offset in section 2. A new sleep-time rescale is not proposed:
  the D3 rule covers the same need.

**(c) Early-join law and inhibitory unit parameters.**
- No support. Early-join descendants are 84-99% of joiners, so early joins cannot be separated out.
  E and I joiner p90 differ by ≤ .02.
- Inhibitory parameters wait on Phase B models= wiring. Neither option has a scale line worth stating
  before it has evidence.

## 4. Recommendation

Build none of (a)-(c) now. The measures do not show a dynamics residual for them to fix. Section 2
points at the instrument: the overall cell compares fresh joiners to one 256-unit sample of the same
law, with a bar below that sample's own noise.

Proposed next, as a pre-data line for C+D (not drafted until you say go):

1. **Reference fix (preferred): shadow born units.** Per seed, draw n extra units under the born law:
   encoder row, k born pres, unsigned uniform(-w, w), keyed apart from every join key. They read
   born spikes and feed nothing back, so born rates and every red are unchanged. Gate the joiners'
   p90 against the shadow p90 at equal n. This removes the 256-sample error with no loss of power,
   and it scales with n, not with born size.
2. **Fallback (C's item 5, amended).** Overall slack = max(.025, two-sample null 97.5th pct), fixed
   before data. This is simpler, but the bar becomes .06-.09, which is weak.
3. **Fresh seeds and a new frozen line.** The gate-2 data are not re-read under either rule. BASE
   must still fail and the x3 plant must still fire on both candidates. Bands keep the existing
   bootstrap null and binomial count, plus the same shadow reference if 1 is chosen.

If C+D still want a chain mechanism tested, (b) as a report-only cell in the owed ≥ 2,560-unit D3
campaign costs no new line.
