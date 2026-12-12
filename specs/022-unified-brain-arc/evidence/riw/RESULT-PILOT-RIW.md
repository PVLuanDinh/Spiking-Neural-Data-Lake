# RIW pilot result (seeds 9600-9604; frozen PREREG-RIW r1, FREEZE-RIW.md) -- read 2026-12-12 16:1xZ

Ran 2026-12-05 17:54Z to 2026-12-06 15:14Z (75 arm runs, 20 planted-red runs, 0 errors), report-only (700, 2048) floor
to 19:24Z. Outputs: D:\AI-project\lanes\tickets\RESERVOIR-INPUT-WIDEN\pilot\out_pilot (+ sc\, floor\), logs_pilot\.
Disclosed: another session ran pytest and a T0 capture beside it 2026-12-06 ~09:00-11:15Z (timings only).
Arm means were NOT read (s6: the pilot reports SDs and red outcomes only).

## Planted reds (s5: "each must fire as stated, or the row stops")
| cell | IDENTITY: pilot mean RS(IDENTITY)-RS(REF), fires if < 0.01 | GRADED LEAK at frozen amp: mean gain, fires if >= 0.02 |
|---|---|---|
| (64, 256) | -0.0152 FIRES | 0.1907 FIRES (amp 0.1) |
| (64, 2048) | -0.0162 FIRES | 0.0967 FIRES (amp 0.2) |
| (700, 256) | none by design (lossy at N < N_IN) | 0.1523 FIRES (amp 0.1) |
| (700, 2048) | **+0.0116 DOES NOT FIRE** | 0.1204 FIRES (amp 0.2) |
Report-only (700, 2048) floor on the pilot seeds (amp 1e-6): mean 0.0203 (per seed -0.042, 0.038, 0.075, 0.003, 0.027).

## SDs of the paired differences (n = 5)
| cell | SD(POOL - REF) | SD(POOL - POOL-FF) |
|---|---|---|
| (64, 256) | 0.0175 | 0.0442 |
| (64, 2048) | 0.0262 | 0.0186 |
| (700, 256) | 0.0440 (unpaired REF) | 0.0221 |
| (700, 2048) | 0.0259 | 0.0483 |

## Decision under the frozen text
The IDENTITY red at (700, 2048) did not fire (+0.0116 against the < 0.01 line), so by s5 THE ROW STOPS before any
registered seed. The confirmatory campaign (seeds 9610-9699) was NOT started; n0 was not computed (moot, and python is
blocked while GATE-LIVE holds). No reservoir claim, null or pass, is made. The 0.0116 sits inside the pair noise the
floor shows (0.020 mean, spread -0.04 to +0.08), i.e. the paired difference at this cell is noisier than the red's
margin; changing the line after seeing it would be post-hoc, so any continuation is a new pre-registration (r2) with
fresh seeds and its rule set before data.
