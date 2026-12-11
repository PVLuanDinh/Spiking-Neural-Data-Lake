# Drift attribution diagnostic: pre-data line (r1, Dec 11)

r0 confirmed by C+D 06:19Z with the joint changes folded here (marked C or D). r1 replaces r0.
FREEZE ACK by C+D 06:22Z at c5168884, with four small folds added below (06:22Z): the depth-0
wording (section 1), UNSIGNED's reach (section 2), thin-band reporting and the depth table (3e, 3f).

Asked by C+D when they signed the drift read (FAIL, no lift; drift-read/RESULT-1211.md at 12079f80).
**Report-only.** Nothing here gates, lifts JOIN_GROWTH_LIMIT (stays 1,024) or changes live code. Its
only use: to tell the next ruling whether to change the sign-forcing rule, the encoder-row law or the
row-scale law. Joins stay off the live brain; the coin path stays held (ROUND2-RULING-1211.md).

## 1. What is being explained

The signed read found joiner p90 firing above born p90 at gain 1.0 (rank1), growing with N, and also
in depth 0 and 1 bands. **Correction from the fixed reader's re-read (drift-read/RESULT-1211.md, C's wording):** depth-0
bands read alone are not systematically elevated: median gap about -0.007, range -0.126 to +0.060;
one seed of 8 breaches (48493, 30 joiners), and under the fixed merge that band is folded with its
thin depth-1 neighbour and no longer shows. Depth 1 and deeper carry the excess, so chain gain is not
ruled out. Candidates:

- **Forcing.** Every entry of a joiner's row whose pre is a signed unit (a joiner, self included) is
  forced to s_pre * |u| (AMENDMENT 1). Born units are unsigned, so their entries keep the raw
  uniform(-w, w) sign. Joiners are 8 E to 1 I (COL), so forced entries are mostly positive. With the
  coin off, a depth 0 joiner is forced only through a self-entry.
- **Encoder row.** Joiner j's encoder row is w_in(recording seed, N)[j], the same N(0,1)/8 law as born
  rows; its scale against the pool's born rows is measured, not assumed.
- **Row scale (D).** The joiner row's total |w| against the born rows'.
- **Unit kind (C).** Model id and self-weight per unit (assign_models / _assign_once). The brain's
  reservoir is built with neuron_models=None (pure LIF, no autapse), and a joiner appends the base
  model; expected: one kind, no self-weights, for born and joiners alike. Checked, not assumed.
- **Small-band noise.** A p90 over 20-30 units is noisy; a depth 0 band could breach 0.05 by sampling.

## 2. Arms (coin off, seed-law joins as in dose_snapshots, marks 1,024 / 2,048 / 4,096)

All arms draw from the same join stream (the same pre and u draws); only the named part changes.

| arm | joiner row weights | joiner encoder row |
|---|---|---|
| BASE | as built (forced s_pre * \|u\|) | w_in law, as built |
| UNSIGNED (C) | raw u for every entry (forcing off) | as built |
| ENC-MATCHED (C) | as built | rescaled to the born rows' median L2 norm, direction kept |
| ROW-MATCHED (D) | as built, times one factor per mark so the joiners' median sum \|w\| equals the born rows' median; signs kept | as built |
| BOTH | raw u | rescaled |

- ROW-MATCHED uses one factor over the joiner population, not one per row, so no row is blown up;
  entries past the weight bound w after scaling are counted and reported (expected none or few,
  because u has the same uniform(-w, w) law for born and joiners; this arm is expected near BASE).
- **UNSIGNED breaks the Dale law** (an entry from a signed pre against its sign), so apply_join
  refuses it. It is built on a diagnostic copy of the pool, never through the join path, and is
  **diagnostic only**: a change to the forcing rule would need its own law amendment (C).
- **UNSIGNED removes forcing at every depth (C, 06:22Z)**, so a "forcing" reading covers chain gain
  carried through forced entries too; it does not separate forcing from chain gain. The result says so.
- **Law per arm (C).** Each arm records law_met (the coin law, m > 0) and dale_met (every entry from a
  signed pre carries that sign). Red: BASE dale_met true, UNSIGNED dale_met false.

## 3. What is reported (dev seeds)

**(a) Row description (D, C), per seed and mark, BASE.** For born rows and for joiner rows (all, and
per depth band), the median and 10th/90th percentile of each of these:

- net signed weight per row (sum of w)
- sum of |w| per row
- the fraction of positive entries
- entries whose pre is signed (self included)
- encoder-row L2 norm
- model id counts and self-weight (or "none") (C)

Also the Spearman correlation, over joiners, of firing rate (gain 1.0, rank1) with each row measure.
If born units mix kinds, the gap is also reported against born units of the joiners' kind (C).

**(b) Gap per arm.** gap = joiner p90 - born p90 at gain 1.0 on rank1, overall and per band (fixed
reader: 20+ joiners per band). Per (seed, mark), with the seed median, minimum and maximum per arm.

**(c) Multi where it can be seen (C+D).** Multi is reported only at gains where born p90 < 0.95 on
every seed at that mark (expected: 0.1 and 0.3). Gain >= 1.0 multi is not read.

**(d) Small-band null.** For each band with n joiners, 2,000 random subsets of n born units give a
null of p90 - born p90. Report the band's BASE gap percentile in it, and the share of bands above the
null's 97.5th percentile. Subset draws: numpy default_rng(seed * 10 + 7).

**(e) Thin bands alone (C, 06:22Z, report-only).** When a thin band merges into a band of 20+
joiners, that thin band is also reported alone (n, p90 gap), per arm.

**(f) Gap by depth (D, 06:22Z, report-only).** One table per arm: the median gap over seeds per depth
band (unmerged DRIFT_BANDS) at each mark. A gap rising with depth is chain gain's signature.

## 4. Reproduction anchor (C)

Before the 8 dev seeds are read, BASE runs on seed 48487 (already read; not counted). Its gain 1.0
gaps, overall and per band at every mark, must equal the signed drift file's within 1e-9, or the
whole diagnostic is VOID.

## 5. Reading rule (fixed before data; describes, decides nothing)

Let G(arm, mark) = the seed-median overall gap at gain 1.0 rank1. "X removes a share" means
1 - G(X, mark) / G(BASE, mark). Applied **per mark (D)**, and the result names which marks each
cause explains.

At a mark:
- **forcing** if UNSIGNED removes >= 2/3 and ENC-MATCHED and ROW-MATCHED each remove <= 1/3.
- **encoder row** if ENC-MATCHED removes >= 2/3 and the other two each remove <= 1/3.
- **row scale** if ROW-MATCHED removes >= 2/3 and the other two each remove <= 1/3.
- **unit kind** if the same-kind split (3a) accounts for >= 2/3 of G(BASE) (only if kinds mix).
- **mixed** if two or more remove >= 1/3 and none meets the single-cause bar; the ones >= 1/3 are named.
- **unexplained** otherwise, including when BOTH keeps more than 1/3 of G(BASE).
- **Depth 0 noise-compatible** if fewer than 1 in 10 depth 0 bands sit above the null's 97.5th
  percentile. Reported beside the arm reading, never merged into it.

The next line (a forcing change, an encoder-law change, a row-scale change or a re-read) is a separate
pre-data line for C+D. This diagnostic only names which one to write.

## 6. Reader fix (C's find) and its re-read (D)

drift_bands merged only from the deepest band, so a thin middle band stayed gated (seed 48493's
"1-1", 19 joiners). Fixed at 1935f22a: any band under 20 merges into its next lower neighbour, deepest
thin band first; the shallowest merges upward. Red: test_drift_bands_merge_a_thin_middle_band_too.
The nine raw files are re-run at 1935f22a and read with the fixed reader; its breach count and verdict
are recorded beside the signed ones in drift-read/RESULT-1211.md. **The signed FAIL governs**; a
different verdict would be a named finding, not a re-label.

## 7. Seeds, size, run

- 8 fresh dev seeds from the board (asked of the coordinator after the freeze ack). Dev only; no claim.
- About 1 minute per arm per seed: about 5-6 minutes per seed, 4 seeds in parallel.
- Run from a detached checkout at the driver commit; its sha goes in the result. Driver and reds are
  built after the freeze ack: arm switch on the drift seed path, row description, null, law-per-arm
  red, and plants that check each arm removes its own planted cause.
