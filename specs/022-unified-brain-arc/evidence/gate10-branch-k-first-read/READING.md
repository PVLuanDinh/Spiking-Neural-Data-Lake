# Gate 10 branch K: FIRST READ (A+B GO 2026-12-07 05:26Z), report-only, dev, brain seed 0, no seeds

Script tests/branch_k_first_read.py; fixture parts as the alpha fixture binds them (constructed, feed 0),
read at bind (w0) on the posed keys, teach mask all free (held 0, so C is exact on the mask).
Build 66669793 + MASK_NOT_THREADED (e76a8c83 red, 0fd12e5e) + one fix found by this read (below).
Predictions (B and A, under RSTDP_D, recorded before): ii.xor CAPACITY_IN_CONE, ii.twin SEPARABLE_IN_CONE.

| part | arm | kind | decided by | margin (no band / band) | D1 = threshold | max|w| | real read | why |
|---|---|---|---|---|---|---|---|---|
| ii.xor | RSTDP_D | UNRESOLVED | step 1 | 0.0 / - | - | - | not reached | Farkas candidate failed the exact check |
| ii.xor | RSTDP_BRAIN | UNRESOLVED | step 1 | 0.0 / - | - | - | not reached | same |
| ii.twin | RSTDP_D | SEPARABLE_IN_CONE | step 2 | 1.0 (cap) / 0.5079 | 0.2112 | 4.0 (= w_max) | reached, right x4 | - |
| ii.twin | RSTDP_BRAIN | SEPARABLE_IN_CONE | step 2 | 1.0 (cap) / 0.5079 | 0.2112 | 4.0 (+4e-12, LP tol) | reached, right x4 | - |

Predictions: ii.twin SEPARABLE_IN_CONE under RSTDP_D HELD. ii.xor CAPACITY_IN_CONE NOT HELD: UNRESOLVED.

Why ii.xor is UNRESOLVED (tests/branch_k_xor_degeneracy_probe.py): the paired items' psp rows differ by
1.5e-5 (1~4) and 1.1e-5 (2~3), but their G columns (E . psp) differ by only 1.2e-10 and 9.0e-11, below
the LP tolerance (1e-9), and the base drive gaps GOAL-GREET differ inside pairs by ~6e-7. Step 1's LP
reads margin 0 at tolerance; in exact arithmetic the strict system is feasible, but only with |c| of order
1e3-1e4 / 1e-10, far outside any band. So the exact Farkas check correctly REFUSED a CAPACITY reading
(soundness held). The honest reading: "xor is not separable at any usable margin inside this rule's cone,
but exact infeasibility is not shown: numerically degenerate". Step 2 was not reached, so no needed |w|
is reported for xor; a step-2 read on this case would need the step-1 tolerance case routed to step 2.

Fix found by this read (disclosed, before the reported rows): under RSTDP_BRAIN's free signs the band LP
returned HiGHS status 4 (unboxed free variables) and the code read it as margin 0 (UNRESOLVED, gap). Now
the band step boxes c at READER box (1e4; the SEPARABLE side only, a box only shrinks the set) and any
non-zero LP status reads UNRESOLVED naming the status. First rows kept: rows-read1-before-band-box.json.

Notes:
- (B) RSTDP_BRAIN uses free signs: a weaker CAPACITY, so its UNRESOLVED on xor is not evidence against
  the prediction.
- ii.twin reads SEPARABLE_IN_CONE under RSTDP_BRAIN although that arm never learns twin (why-look:
  exploration). That is exactly "in cone at band margin; reachability not shown": growth stops and the
  failure is a learning-rule deficit, which matches the why-look.
- Owed (A+B 05:26Z) before any masked read or any SEPARABLE stopping growth outside dev: thread the
  teaching mask into the LP, with a red that held neurons stay fixed.
- Proposed follow-up for A+B: when step 1 reads margin <= tol but the exact check fails, run step 2 too
  and report the needed |w| (so a degenerate case shows how far outside the band it is).
