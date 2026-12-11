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
   50, 90 and 100%) is reported at each mark and gain (`joiner_rate_quantiles_by_gain`). Scope sentence,
   amended wording (C+D, 2026-12-11 ~00:51Z, D's sentence) replaces "upper-side estimate for sparse
   grown units":

   "Seed-law joiners fire unevenly at input gain 1.0. The median joiner fires on 4-13% of ticks and
   the top tenth on 88-98%, against a born mean of 0.41 (pilot/JOINER-RATES.json). Grown units'
   rates on this pool are not measured, so this read gives no bound, upper or lower, on the cost for
   grown joiners. The NOCOIN arm's bystander read on grown units is the check."

   Background: the pilot's first disclosure ("fire on nearly every tick") was generalised from one
   unit (unit 301 of dev seed 0, 600 of 600 ticks); the pilot distribution is above. C's optional
   report-only split by joiner rate (above or below p90) is NOT added: MC is a pool-level read, and
   no split was defined before the run.

## Run

Driver: `docs/handoff/join-dose/pilot.py --confirm <out> <seeds>` (COIN and NOCOIN only) from a
detached checkout at this line's commit. Reader: `read.py confirm <out> 8914df0f52acce3ff88b58e230e09edad96c349c`.
Section 3's checks void a seed by name. The 32 seeds come from the board after this sha.
