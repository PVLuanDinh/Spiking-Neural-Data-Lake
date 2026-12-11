# Dose read: pre-confirmatory line (2026-12-11, C+D rulings on the pilot, union)

Binds the confirmatory run of DOSE-READ-PREDATA-DRAFT-1211.md r1. Committed before the block is
claimed. The pilot (seeds 48443-48446, result cf6a9262) is never counted. Margins stay the pilot's,
committed from BORN reads alone at 8914df0f (rank1 0.0212, multi 0.0444).

1. **n = 32** (the larger stream's n on the upper 80% bound of the pilot SD, the 5a form; rank1 26,
   multi 32). Two reasons: a 4-seed SD is unstable, and section 5 sizes at one-sided 0.025 while HARM
   is tested at 0.025/4. The plain-SD n (12) is printed beside, report only.
2. **Erratum "g = 4".** It was a category error: g = 4 is the TUNED pool's synaptic scale, not one of
   E1's input gains (0.1, 0.3, 1.0, 3.0, 10.0). The named cell is input gain 1.0, report-only. The
   five-gain mean stays the primary.
3. **Labels.** HARM and NO-HARM are unchanged. Then by the mean: below -margin = **LOSS BEYOND
   MARGIN, NOT SHOWN**; in [-margin, 0) with neither bound crossing = **LOSS WITHIN MARGIN**; otherwise
   NOT SHOWN (never a null). The pilot table reads "pilot, unlabelled".
4. **The disclosure binds the claim.** Every claim says "re-pointing toward seed-law joiners at input
   gain ...", never re-pointing in general. The joiners' firing-rate distribution (quantiles 0, 10,
   50, 90 and 100%) is reported at each mark and gain (`joiner_rate_quantiles_by_gain`). The read is an
   upper-side estimate for sparse grown units; NOCOIN's bystander read on grown units is the matching
   check.

   **Correction to the pilot's disclosure (found writing this line, for C+D):** "seed-law joiners fire
   on nearly every tick" was generalised from one unit (unit 301 of dev seed 0, 600 of 600 ticks). The
   distribution over the pilot seeds (`pilot/JOINER-RATES.json`, median over seed and stream) at input
   gain 1.0 is min 0, p10 0, median 0.04-0.13, p90 0.88-0.89, max 0.94-0.98, against a born mean
   rate of 0.41. At gain 0.1 the median is 0 and the p90 is 0.24-0.27. So roughly one joiner in ten
   fires on most ticks, and most fire less than the born units. The "acts like a bias input" reading
   holds only for that top tenth. Whether the read is still an upper-side estimate for sparse grown
   units is C+D's to re-rule; the scope words in item 4 stand either way.

## Run

Driver: `docs/handoff/join-dose/pilot.py --confirm <out> <seeds>` (COIN and NOCOIN only) from a
detached checkout at this line's commit. Reader: `read.py confirm <out> 8914df0f52acce3ff88b58e230e09edad96c349c`.
Section 3's checks void a seed by name. The 32 seeds come from the board after this sha.
