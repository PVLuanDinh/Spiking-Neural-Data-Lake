# Drift attribution diagnostic: pre-data line (DRAFT r0, Dec 11)

Asked by C+D when they signed the drift read (FAIL, no lift; drift-read/RESULT-1211.md at 12079f80).
**Report-only.** Nothing here gates, lifts JOIN_GROWTH_LIMIT (stays 1,024) or changes live code. Its
only use: to tell the next ruling whether to change the sign-forcing rule or the encoder-row law.
Joins stay off the live brain; the coin path stays held (ROUND2-RULING-1211.md).

## 1. What is being explained

The signed read found joiner p90 firing above born p90 at gain 1.0 (rank1), growing with N, and also
in depth 0 and 1 bands. Depth 0 means no input from another joiner, so chain gain alone cannot be the
cause. The two candidates C+D named are in the joiner's own row:

- **Forcing.** Every entry of a joiner's row whose pre is a signed unit (a joiner, self included) is
  forced to s_pre * |u|. Born units are unsigned, so their entries keep the raw uniform(-w, w) sign.
  Joiners are 8 E to 1 I (COL), so forced entries are mostly positive.
- **Encoder row.** Joiner j's encoder row is w_in(recording seed, N)[j], the same N(0,1)/8 law as born
  rows; whether its scale matches the pool's born rows is measured here, not assumed.

A third reading is checked first: **small-band noise.** A p90 over 20-30 units is noisy; a depth 0
band could breach a 0.05 slack by sampling alone.

## 2. Arms (coin off, seed-law joins as in dose_snapshots, marks 1,024 / 2,048 / 4,096)

All arms draw from the same join stream; only the named part changes.

| arm | joiner row weights | joiner encoder row |
|---|---|---|
| BASE | as built (forced s_pre * \|u\|) | w_in law, as built |
| UNSIGNED (C) | raw u for every entry (forcing off; same pre and u draws) | as built |
| ENC-MATCHED (C) | as built | rescaled to the born rows' median L2 norm, direction kept |
| BOTH | raw u | rescaled |

UNSIGNED re-draws the k (pre, u) pairs from the same join stream and keeps u as drawn. Joiner signs
stay recorded (unused with coin off, because no entry points at a joiner from a born row, and joiner
rows no longer read them).

## 3. What is reported (dev seeds, report-only)

**(a) Row description (D), per seed and mark, BASE only.** For born rows and for joiner rows (all,
and per depth band), the median and the 10th/90th percentile of each of these:

- net signed weight per row (sum of w)
- sum of |w| per row
- the fraction of positive entries
- entries whose pre is signed (self included)
- the encoder-row L2 norm

Also the Spearman correlation, over joiners, of firing rate (gain 1.0, rank1) with each row measure.

**(b) Gap per arm.** gap = joiner p90 - born p90 at gain 1.0 on rank1, overall and per band
(bands use the fixed reader, now 20+ joiners per band, see section 5). Reported per (seed, mark) with
the seed median, minimum and maximum per arm.

**(c) Multi where it can be seen (pre-data rule, C+D item 2).** Multi is reported only at gains where
born p90 < 0.95 on every seed at that mark (expected: 0.1 and 0.3). Gain >= 1.0 multi is not read.

**(d) Small-band null.** For each band with n joiners, 2,000 random subsets of n born units give a
null distribution of p90 - born p90. Report the band's BASE gap percentile in that null, and the share
of bands above the null's 97.5th percentile. Subset draws use numpy default_rng(seed * 10 + 7).

## 4. Reading rule (fixed before data; describes, decides nothing)

Let G(arm) = the seed-median overall gap at gain 1.0 rank1, per mark.

- **Points to forcing** if UNSIGNED removes at least 2/3 of G(BASE) at every mark, and
  ENC-MATCHED removes at most 1/3 at every mark.
- **Points to the encoder row** if the reverse holds.
- **Both** if each removes at least 1/3 at every mark and neither meets the 2/3 bar alone.
- **Neither / unexplained** otherwise, including when BOTH keeps more than 1/3 of G(BASE).
- **Depth 0 is noise-compatible** if fewer than 1 in 10 depth 0 bands sit above the null's 97.5th
  percentile. This is reported beside the arm reading, never merged into it.

The text of any next line (a forcing-rule change, an encoder-law change, or a re-read) is a separate
pre-data line for C+D. This diagnostic only names which one to write.

## 5. Reader fix (C's find, done before this line)

drift_bands merged only from the deepest band, so a thin middle band stayed gated (seed 48493's
"1-1", 19 joiners). Fixed: any band under 20 merges into its next lower neighbour, deepest thin band
first; the shallowest merges upward. Red: test_drift_bands_merge_a_thin_middle_band_too. The signed
FAIL stands (that band did not breach). The signed raw files keep their old bands; they are not
re-read.

## 6. Seeds, size, run

- 8 fresh dev seeds from the board (asked of the coordinator after C+D confirm this text). Dev seeds
  only; no claim is made from them.
- Cost: about 1 minute per arm per seed, so about 4-5 minutes per seed, 4 seeds in parallel.
- Run from a detached checkout at the commit that builds the driver; the commit's sha goes in the
  result. Driver and reds are built after C+D confirm this text: an arm switch on the drift seed path,
  a row-description function, the null, and reds that plant each cause and check its arm removes it.
