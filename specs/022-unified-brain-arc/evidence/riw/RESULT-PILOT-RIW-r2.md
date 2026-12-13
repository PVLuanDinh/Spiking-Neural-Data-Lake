# RIW r2 pilot result (seeds 52000-52009, ridge instrument) -- 2026-12-13

Frozen prereg: PREREG-RIW.r2-DRAFT.md sha256 69446a0930a2b754 (matches FREEZE-RIW-r2.md). Harness riw_r2.py a6eae1e2a9c9,
code sha 043413709 (claude/riw-r2-315), Python 3.15.3t, numpy 2.5.5. Calibration evidence: CAL-R2-HASHES.txt (out_r2_315b).
Pilot evidence: pilot/R2P-HASHES.txt (180 arm JSONs + 40 self-checks in out_r2p). Arm means beyond the reds were not read.

## Reds (s3) -- ALL FIRE, row continues
| cell | IDENTITY - WIDTH-COPY mean / SD | UB95 (<= 0.02) | LB95 (>= -0.01) | pass chance @ bias 0 | leak mean (>= 0.02), min |
|---|---|---|---|---|---|
| 64_256 | +0.0016 / 0.0058 | 0.0050 | -0.0018 | 1.000 | 0.0812, 0.0510 |
| 64_2048 | +0.0004 / 0.0054 | 0.0035 | -0.0027 | 1.000 | 0.0796, 0.0510 |
| 700_2048 | +0.0183 / 0.0029 | **0.01996** | 0.0166 | 1.000 | 0.0677, 0.0502 |
| 700_256 | n/a (REF = INPUT-ONLY) | | | | 0.0607, 0.0447 |

- DETERMINISM red: rerun on 52000 byte-equal (exit 0); planted online-probe mutant FAILED it (exit 1, red fired).
- Lambda edges: no decided arm hit an edge on any seed (180/180 interior). One control edge: LEAK at (64_256) seed 52002
  (positive control only, decides nothing).
- t(0.95, 9) = 1.833113; pass chance = P(UB <= 0.02 and LB >= -0.01) with the mean drawn N(0, SD/sqrt 10).

## Unprompted disclosure (P8)
- (700, 2048) IDENTITY red passed by 0.000035 (UB 0.019965). IDENTITY sits a stable +0.018 above WIDTH-COPY there (SD
  0.003), the dev-seed risk disclosed at freeze. The rule's pass chance is computed at bias 0 as frozen; at the OBSERVED
  bias it would be about 0.5, so a rerun of the pilot could have stopped the row. Effect on the decided contrast: the
  reference at that cell is the stronger copy, which makes P(700,2048) conservative, not inflated.

## Decided-contrast SDs (input to the frozen n0 simulation, sim_riw_r2.py f1c79b9ac2e9, seed 52100)
| cell | SD(POOL - REF) | SD(POOL - POOL-FF) |
|---|---|---|
| 64_256 | 0.0199 | 0.0098 |
| 64_2048 | 0.0159 | 0.0169 |
| 700_2048 | 0.0050 | 0.0070 |
| 700_256 (REF INPUT-ONLY) | 0.0111 | 0.0134 |

## Next
1. sim_riw_r2.py runs as soon as the combined battery's GATE-LIVE marker clears (waiter run_sim_r2_after_gate.sh).
2. n0 <= 30: confirmatory looks from seed 52010 go to the battery-owed queue under the heavy lock. n0 > 30: owner decides.
3. Bridge (64, 2048) online vs ridge: 20 runs, resumes after the combined battery; report-only.

## n0 (2026-12-13, after the combined battery)
sim_riw_r2.py (f1c79b9ac2e9, seed 52100) -> n0 = 6 (sd_P 0.0159, sd_A 0.0169). Looks 6/9/12/15/18, cap 18 <= 30:
reachable, no owner branch. Confirmatory look 1 = seeds 52010-52015. Bridge (report-only) moved behind look 1.

## Disclosure: arm files recomputed at 12:19-12:21 CST (launcher resume bug)
run_pilot_r2.sh's skip check omitted the "_ridge" suffix, so its 12:19 resume rewrote all 180 arm JSONs in out_r2p
(the 40 self-checks were untouched: they still match R2P-HASHES.txt). This readout was taken at 10:58 from the first
copies, which are gone; only their hashes survive (R2P-HASHES.txt). The rewrites all came from the feature cache
(cache_hit 180/180) through the deterministic ridge solve. Re-deriving every figure above from the rewritten files
gives identical values to the 4 places reported: all reds, edges, and all eight SDs. n0 was simulated on the rewritten
files. The result stands. New arm hashes: R2P-HASHES-recomputed-1221.txt. The confirmatory launcher run_conf_r2.sh
has the corrected skip check.
