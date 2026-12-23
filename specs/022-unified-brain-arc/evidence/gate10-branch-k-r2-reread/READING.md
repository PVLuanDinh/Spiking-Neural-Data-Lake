# Gate 10 branch K r2 RE-READ (A+B GO 2026-12-07 05:43Z), report-only, dev, brain seed 0, no seeds

Script tests/branch_k_r2_reread.py on build ac01c7c3 + reporting commit 9a281c5d (adds: which y licensed,
support size, LP statuses in the log, needed_w beside every bounded-check reading; no decision changed).
Same fixture as the first read (constructed parts, w0 at bind, teach mask all free, 9 labels, 4 items).
Prediction on record (A+B and G3, 05:37Z): ii.xor CAPACITY_IN_BAND, needed |w| ~1e4; ii.twin
SEPARABLE_IN_CONE at band edge.

| part | arm | kind | decided_by | LP status step 1 / band / needed_w | needed_w | band_edge | licensing y |
|---|---|---|---|---|---|---|---|
| ii.xor | RSTDP_D | UNRESOLVED | bounded check | 2 / 2 / 2 | none (status 2) | - | none |
| ii.xor | RSTDP_BRAIN | UNRESOLVED | bounded check | 2 / 2 / 2 | none (status 2) | - | none |
| ii.twin | RSTDP_D | SEPARABLE_IN_CONE | step 2 | 0 / 0 / - | - | True (max\|w\| 4.0) | - |
| ii.twin | RSTDP_BRAIN | SEPARABLE_IN_CONE | step 2 | 0 / 0 / - | - | True (4.0 + 4e-12) | - |

xor: step 1 "Farkas candidate failed the exact check" (as in the first read), routed to step 2 (r2 sec 13.2);
band margin 0 vs T = D1 = 0.21125; why "band LP status 2; bounded exact check found no certificate".
twin: margin 0.5079 vs 0.21125, real read right x4, at band edge.

Predictions: ii.twin SEPARABLE_IN_CONE at band edge HELD (both arms). ii.xor CAPACITY_IN_BAND NOT HELD:
UNRESOLVED on both arms; no needed |w| figure (the no-box needed_w LP also reads status 2).

What the float LPs say vs what is certified (companion tests/branch_k_r2_xor_repair_probe.py, report only):
- Every float LP on xor reads infeasible (status 2), including step 1 (margin >= 0, no box) and the no-box
  needed_w LP. So HiGHS at tol 1e-9 sees even the UNBOUNDED cone as infeasible; the first read's "feasible
  only at huge |c|" was an estimate, never verified. Whether xor is CAPACITY_IN_CONE (unbounded cone
  infeasible) or only CAPACITY_IN_BAND is therefore OPEN.
- S_B auxiliary LP: status 0, b.y = -0.21125 (= -T), but neither the raw y nor its 10^6/10^9/10^12 snaps
  pass the exact check (S_B: 4,640 rows x 36 coordinates).
- A dev repair (not in the build): fix the item-row multipliers, cancel the exact residual on each label's
  coordinates with band rows on nc independent lines (exact Gauss). It FAILED: b.y turned +0.039 (support
  10); the chosen E columns are near-collinear, so the repair multipliers are large.
- Reading: the float data are near-degenerate in the same one-tick-shift directions as 13.1; float
  certificates cannot be rounded into exact ones here. The exact checks held soundness (no label issued
  without a certificate).
