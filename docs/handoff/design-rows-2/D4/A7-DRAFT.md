## A7. Amendment 2026-11-07 14:03 CST by the system clock (W2 SAMPLING only; D-239; append-only, BEFORE any counted W2 sample; DRAFT for acks, not yet appended to PREREG.md)

Author: builder-1 (terminal group, Sonnet relaunch). Answers orchestrator D-416 (2) #9322. Design review: g5-reviewer + reviewer-3
(#9323 positions (a)-(e)). Acks owed: reviewer-3, g5-reviewer, reviewer-2.

### A7.1 Trigger (disclosed; it is the instrument, not an outcome)
Run1 (`tickcost_out\run1`, verdict.json sha256 78a3541fe7a3, analyzer b5b901ca040d) at the A6.4 freeze:
- PD9101 and PD9102: PASS (cost 1.34% / 1.49%, bar 5%).
- W2: step-0 sigma1 = 0.01906 -> k* = max(3, ceil((365.27 x sigma1)^2)) = 49 > K_MAX 25 -> INCONCLUSIVE-BY-INSTRUMENT.
  Decided at step 0: NO counted W2 round ran, so NO W2 endpoint value (cost, nc, planted, WRAPPED0) exists.
  Fixing W2's sampling is therefore not selection on a result.
- overall = VOID (section 7 names PD and W2). Phase A's cost claim is NOT met. K does not move.

### A7.2 The change (W2 sampling only)
- W2 ticks 2,000 -> 8,000, passed as `--ticks W2=8000` on the driver CLI (the argument exists since A5; ticks flow to child, pins,
  plant_ns = PLANT_FRAC x T_cal / ticks, expected_rel, and the identity assert). NO frozen byte changes: driver 54ce06289be3,
  child 35b372c8039f, analyzer b5b901ca040d, README 4132ddfd63f7 stay the A6.4 set. DEFAULT_TICKS in the driver is NOT edited, so the
  README's "W2 2,000" default line is superseded for run2 by this A7.2 only.
- Reason: same rule as A1 (a longer loop averages per-sample noise; PD got 16,000 for that). Whether W2's noise averages down is NOT
  assumed. If the spread were independent per tick, sigma1 would fall ~2x to ~0.0095 (k* ~12); that is an expectation to be
  checked by step 0, not a claim. Step 0 recomputes sigma1 and k* fresh.
- Cost, disclosed: a W2 sample is ~4x longer (~2.0 s instead of ~0.5 s); the child's pre-quantized drives are 8,000 x 14,215 int64
  = ~0.91 GB (was ~0.23 GB), under the 4 GB LIGHTRUN cap; run1 wall was 1,619 s for all three widths, so run2 is longer (W2 share
  not separately logged; plan a window of about 60 min, not a measurement).

### A7.3 Unchanged (named so nothing else moves)
K_MAX 25; bar 5%; B_nc rule; PLANT_FRAC; arms HEAD / D4 / HEAD2 / PLANTED / WRAPPED0 (+ PARENT); the A6.1 HEAD rule; the planted
window and the red read through the endpoint; VOID rules; CPU monitor and caps; PD ticks 16,000; the analyzer; the endpoint
cost = median(D4)/median(HEAD) - 1 <= 5%. Raising K_MAX after an INCONCLUSIVE would be a post-hoc rule change and is refused.

### A7.4 Run2 scope (supersedes reviewer-3 #9323 (c)'s combine proposal, per D-416 (2))
Run2 re-measures ALL THREE widths (PD9101, PD9102 at 16,000; W2 at 8,000) into a NEW --out `tickcost_out\run2`. Run1's PD
verdicts are descriptive and are NOT pooled with or substituted for run2. A PD FAIL or VOID in run2 stands against run1's PASS.
No analyzer change, so no combine logic. The arms follow D-416 (3): HEAD = the int3 head at run2 time (A6.1 rule), D4 = K
re-replayed onto that int3 with '=' re-acks; the run script pins those shas at that time (a new s7_run2.ps1, same refusals as
s7_run.ps1 with the new shas, `--ticks W2=8000`). Same quiet window rules; integrator only.

### A7.5 Disposition, fixed now (before any run2 datum)
- W2 step-0 k* <= 25 at 8,000 ticks: the counted W2 round proceeds under A5/A6 unchanged; verdict by the endpoint as written.
- W2 step-0 k* > 25 again: W2 is recorded INCONCLUSIVE-BY-INSTRUMENT. NO third try, NO tick increase, NO K_MAX change.
  Phase A is then NOT landed in ARC7 (recorded, not a null; D-416 (2)).
- W2 counted and cost > 5%: A5.4's one redesign applies (bind callables, drop the cur copy), re-measured into a NEW --out.
- Any later change to a frozen file or to this A7 re-freezes with a new A-section and new acks, before data.

### A7.6 Known weakness (disclosed)
8,000 ticks could leave the spread unchanged if it is run-level (process / cache / allocation), not per-tick. The disposition in
A7.5 handles that without further tuning. This amendment cannot make W2 pass; it only lets W2 produce a counted reading or a
second, final INCONCLUSIVE.
