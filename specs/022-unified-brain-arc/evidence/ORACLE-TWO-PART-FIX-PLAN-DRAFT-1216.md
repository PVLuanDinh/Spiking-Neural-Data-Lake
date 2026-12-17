# Oracle loss: two-part fix plan, DRAFT (2026-12-16 ~01:50Z, before the win32 attribution data)

Status: plan only, nothing built. Used ONLY if the attribution read (tests/oracle_attrib3_win32.py,
sha f34b7878..., seeds 54100-54115) names more than one carrier, or names oldtie. Written before
that data so the fix cannot be chosen on it. Lenses A (statistics) and B (code as built) drafted it.

## Parts (lens B, code as built at f0ea04b74)
1. Stop rule: NGSNN stop_rule="a3" changes only `_stop_reached` / `yc_norm`, never stops earlier
   than "absolute", leaves draw, score and select_block alone (O5 determinism holds). Smallest
   scoped build: a `stop_rule="absolute"` argument on NeurogenesisSelfImprove, passed through
   `_refit_once` and the restore path, recorded in the restart-state config; only the percept
   engine's caller passes "a3". A blanket change would move memory_diagnostic, online_readout,
   g5_readout_cells and many win32 pins. The 2026-12-05 P3 disposition in ng_snn.py ("a3 has no
   live caller", adoption = owner) must be rewritten; under Luan's 2026-12-11 rule this settles on
   both lenses' recommendation and is reported to Luan after.
2. T5 commit (only if t5off still shows a cost under a3): in grower.commit_percept, a candidate
   whose top beta category is absent from its slice stays PENDING (sibling of the existing
   `max(y) >= n_out` skip). Keeps O-C, guard 1, retention probe and the full_history rescue. Two
   reds (absent -> pending, no rows written; present -> judged). NOT taken: raising
   MIN_VERDICT_SLICE (recorded "fixed before data"; raising it now is tuning); a dormant T5 flag
   (turns O-C off) unless option 2 fails on dev seeds.
Cloud direction (spent seeds, exploratory only): landing + a3 with T5 on read 0.830 vs main 0.811.

## Evidence (lens A)
- ONE confirmatory block, combined fix vs main 697c0961b, same oracle cell, margin -0.03,
  one-sided 95% LB, same outcome logic. A block per part would leave the other cost in place
  (part-alone d ~ -0.01 to -0.015). This departs from the ~01:10Z "each route on its own fresh
  block" and needs its own dated line signed by both lenses before block seed 1.
- n = 64 fresh seeds claimed on the board, disjoint from 54000-54115 (sd 0.075: power 94% at true
  d = 0, 69% at d = -0.01; pass needs mean d > -0.0145).
- Report only: a3-only, T5fix-only, landing-none, units gap, CAP1 DEAD, sign test. Separate claims
  per part only by fixed sequence (combined first, then Holm), expected underpowered at n = 64.
- Tuning firewall: nothing read off 54000-54047; a3 has no parameter; T5 option chosen only on dev
  seeds 54100-54115 plus at most 32 newly claimed dev seeds, by the rule "most rare-category prunes
  removed with units toward main", ties to the parameter-free option. Code sha + driver sha dated
  before block seed 1; dev seeds never pooled into the block. Fewer than 64 paired seeds = INCOMPLETE,
  re-run missing seeds only on the same sha.
- Stop and take the revert route (3) when: attribution names oldseed; on dev seeds the combined fix
  closes < 50% of the units gap or its mean d vs landing-none <= 0; the block gives C (no re-tune,
  no third block, no pooling, no margin move); a3 breaks O5 determinism or the win32 floors.

## Addendum 2026-12-16 ~02:00Z (still before the win32 attribution data)
Prune-step thread (cloud, SPENT seeds 54000-54047, exploratory; PR 114,
evidence/oracle-t5-commit-cloud-diagnosis-1216.md there): only runs on the real data path
(`unified` true, encoder files present) match the PC; earlier `unified` false cloud runs under-read
T5. Real path vs main: landing -0.0226 (units 3.85 vs 4.58); T5 off -0.0093 (4.60); a3 +0.0009
(5.90); a3 + T5 off +0.0074 (8.04). It tried part 2's category-coverage gate: accuracy as T5 off but
units balloon (mean 7.4, up to 50; uncovered candidates stay pending and protected), so part 2 as
written needs a pending-unit cap first. Consequences for this plan, disclosed now: (i) the T5 option
order becomes dormant flag first (no free parameter, PR 114's T5_COMMIT_LIVE = False with a dated
P3 row and a strict-xfail red), category gate only with a pending cap and only if chosen on dev
seeds; (ii) a3 alone reading non-inferior on spent seeds is a direction, not evidence: the choice
between a3-only and a3 + T5 flag is still made on dev seeds by the rule above, and both lenses read
the unit counts (a3 + T5 off grows to 8.04 units vs main 4.58) before a block is drafted.
