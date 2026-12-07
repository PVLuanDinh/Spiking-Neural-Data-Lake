# Branch K exact-LP read with warm start (tool 19075922, read driver at the same sha; GO A+B 07:54Z)

Each system starts from HiGHS's float basis, which is built and checked exactly in Fractions. The rows record
which start decided each LP (start1 = step 1, start_band = band LP), the pivot count and the seconds.
The cap is unchanged at 3600 s per system. Two earlier cold reads (/tmp/bk3, /tmp/bk4) were killed by container
restarts before their caps. Per the ruling, those kills are not readings.

| system | kind | start1 / start_band | pivots | s |
|---|---|---|---|---|
| ii.twin RSTDP_D (control) | WITNESS_IN_BAND -> SEPARABLE_IN_CONE (real read right); exact m_band 0.50793157... (matches 0.5079) | verified / dual_simplex | 78 | 1.3 |
| ii.xor RSTDP_D | see the signed label below | dual_simplex / - | 40 | 0.2 |
| ii.xor RSTDP_BRAIN | running at commit time (free signs: an IN_CONE there is weaker evidence) | | | |
| ii.twin RSTDP_BRAIN | after it | | | |

## xor RSTDP_D, SIGNED by A+B (08:05Z, relayed by the coordinator)

"CAPACITY in band on the exact data and on all 7 one-ulp psp perturbations tested: 6 by their own exact bounded
Farkas check, 1 (random_1) because it stays cone-infeasible. Cone infeasibility holds only at the exact data and
1 of 7 neighbours (knife-edge), so it is not claimed. Only psp was perturbed, by 1 ulp. Band borrowed; Part D
itself unclipped."

- Label: CAPACITY_IN_BAND. IN_CONE is disclosed as knife-edge. Beside it (B): the 4-ulp CAPACITY_AT_RESOLUTION
  rule (capacity_certificate CONE_RESOLUTION_ULPS = 4) exists so that a future read never quotes the exact-data
  sign alone.
- Support (A): all 4 xor items against their opposite labels:
  - item 0 "dog cat sky sun" GREET vs GOAL;
  - item 1 "cat dog sky sun" GOAL vs GREET;
  - item 2 "cat dog sun sky" GREET vs GOAL;
  - item 3 "dog cat sun sky" GOAL vs GREET.
  These are word-order swaps whose codes differ by one-tick shifts. That is what a selective unit must tell
  apart.
- Evidence: `xor-RSTDP_D-sensitivity.json` (tests/branch_k_xor_sensitivity.py at a36b0c58).
- No admission licence: CONE_ADMISSION_WITHHELD until held-silence exists. The unit-source row uses this verdict.
- Predictions: B's IN_BAND prediction matches the robust reading and missed the exact-data sign. A's earlier
  guess is not credited as proof.
- Lesson (A): near-collinear support amplifies perturbations, so check sensitivity rather than estimate it.
