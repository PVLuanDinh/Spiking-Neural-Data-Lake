# P5ROUTE PREREG v1b -- is KernelTick._route hot? (successor of v1, orchestrator D-347)

Author g5-builder-1, written 2026-11-06 from 16:3x CT (real clock times on every later amendment, #8512 n1).
STATUS: DRAFT for g5-reviewer GO + enforcer (g5-reviewer-2) AGREE; frozen by sha before ANY v1b data (D-239).
Predecessor: PREREG.md (v1), CLOSED INCONCLUSIVE-BY-INSTRUMENT (A7). Its VOIDs stay VOID and the shares v1 saw are
never cited, here included: they enter no power, prior, bar or prediction below. Measured sha: worktree
sndl-p5route-1105 at int3 265b8193041f40c6d01bcff54c6cfab781e53eb2, clean.

## 0. Raising-ambition self-apply (SNDL hook)
- Axis: DEPTH. v1 failed on instrument noise, not on the question.
- Ladder: (1) re-run v1 with longer runs; (2) PICKED: measure the timer noise floor first, derive k and every
  control bar from it by a written formula, verify the formula's prediction on the box before any share is taken;
  (3) a CPU-isolated harness (process affinity, gc off, priority class). Rung 3 is ruled out by D-261/v1 section 8:
  the decision is credited on the live path (gc on, default scheduling), so an isolated harness would measure a
  different system.
- Range: metrology (characterise the instrument before the measurand), robust statistics (median, MAD), clinical
  sequential design (item 15), adversarial: heavy-tailed noise that a normal-theory k underestimates (answered by
  the floorcheck, section 3).
- Outside judge: the floorcheck (a fresh stub-vs-stub at the derived k must land inside the derived bar), the
  planted control, and the replay timing itself.

## 1. Claim and decision (unchanged from v1 section 1, P5b criterion 1 verbatim per D-261)
HOT iff replacing `_route` by the dynamics-neutral replay stub moves the tick by >= 5%, OR removes a stall of
>= 1 s. Profiler share alone never qualifies. Credited only at the width measured, threads = 1 only.
- v1b endpoint per repeat: share_r = 1 - median(T_stub x k) / median(T_full x k). T = wall time of N_TICK ticks.
  Stall: max single `_route` call over one untimed-for-share pass, as v1. Dispositions HOT / NULL / INCONCLUSIVE,
  plus STALL-HOT. NULL -> evidence file, no code, no deletion; HOT -> PREREG v2 (v1 section 7b bindings).
- Stub, record arm, verify (train + ring equality), dynamics red (shift = 1 must break equality), floor arm,
  widths W1/W2/W3 and their N_TICK (2,000 / 2,000 / 500), drive: all exactly v1 sections 2-3, reused by import
  from route_bench.py 77416ea7e52c (frozen; not edited).

## 2. Step 0 -- the noise floor (per width; data, so everything here is fixed before it runs)
- Seeds 9011-9015 (5 distinct dev seeds, disjoint from v1's 9001-9005 and from every v1b phase below).
- Per seed: record + verify (must hold, else the width is VOID), then K0 = 30 single STUB timings, each on a fresh
  KernelTick, back to back.
- Per seed s: rel_s = 1.4826 x MAD(T) / median(T) (robust per-sample relative SD). sigma1 = median over the 5
  seeds of rel_s. Reported with every rel_s and the raw timings.

## 3. k, the bars, and the floorcheck (formulas fixed now; step 0 supplies sigma1)
- Predicted SD of a median-of-k ratio between two arms with the same per-sample noise:
  sd_k = sqrt(2) x 1.2533 x sigma1 / sqrt(k)   (median efficiency under normal noise; heavy tails -> floorcheck).
- k* = the smallest integer k >= 3 with 2.576 x sd_k <= 0.5 x EFFECT = 0.0125, i.e. k >= (2.576 x sqrt(2) x
  1.2533 x sigma1 / 0.0125)^2. K_MAX = 25. If k* > K_MAX the width is INCONCLUSIVE-BY-INSTRUMENT, recorded, and
  nothing further runs at that width.
- Negative-control bar (STUB vs STUB, k* each): |nc_r| <= B_nc = 2.576 x sd_k*.
- Planted control (purely additive busy-wait after the real `_route` returns, as v1 A1.C1): plant = 0.10 x T_cal /
  N_TICK ns per call, T_cal = ONE FULL timing taken before round 0 and used for nothing else. The criterion compares
  against the plant ACTUALLY added, so T_cal's own noise cancels: planted_rel = median(T_planted x k*) /
  median(T_full x k*) - 1, expected_rel = plant x N_TICK / median(T_full x k*); VOID unless
  |planted_rel - expected_rel| <= B_nc.
- FLOORCHECK (outside judge of the formula; before any share pilot): on the 5 step-0 seeds, one STUB-vs-STUB at
  k* each. All 5 |nc| <= B_nc, else the floor model is wrong for this box -> an amendment before any pilot. It is
  never a decision input.

## 4. Pilot (between-seed sigma; D-347 + enforcer #8462 C2)
- Seeds 9021-9025, one repeat each, the counted repeat definition (section 5). Every pilot row must pass the
  section-5 VOID rules, else the width's pilot is VOID (a re-run only by amendment).
- sigma_w = SD(share_r) over the 5. Design and guard = seq_sim.py 6f6c878e46cf (n0, looks ceil(n0/2) / n0 / cap =
  ceil(1.1 x 1.5 n0), Lan-DeMets OBF per direction, Bonferroni alpha 0.05/6, effect 0.025 around the 0.05 bar,
  boundaries by Monte Carlo at rng 20261105 x 10,000, plug-in sigma treated as known: disclosed).
- A5 carries in: the simulation guard (FPR per direction at 0.05 <= 1.5 alpha; power >= 0.80 at 0.05 +/- 0.025)
  is ENFORCED: the counted analysis and the driver both refuse / VOID a width whose guard fails.

## 5. Counted repeats
- Seeds 9200 + r in run order (a cpucheck skip consumes its seed). One repeat: record + verify + dynamics red
  (untimed), then k* rounds; each round times FULL, STUB, STUB2, PLANTED once, each on a fresh KernelTick, the
  order rotated by round index (round j starts at arm j mod 4) to cancel drift; then floor and max_route_ns once.
- VOID rules per repeat: stub_valid false; dyn_red_fires false; |nc_r| > B_nc (nc_r = 1 - median(STUB2)/
  median(STUB)); |planted_rel - expected_rel| > B_nc (section 3). A crashed repeat (rc != 0) VOIDs the WHOLE
  width (fail-closed, as v1 A5.n1).
- Looks over VALID repeats in run order; first crossing wins. Total cap per width: VOID + skip + valid <= 2 x cap,
  else (or reached before the cap look decides) the width is VOID (v1 A3.C1).
- Pins (v1 A3.C2, widened per advice): before each counted batch the driver writes sha256 of EVERY file the counted
  path executes -- route_bench_b.py, route_bench.py, cpucheck.py, p5b_drive.py, p5_drive.py, p5b_analyze.py,
  p5_analyze.py, seq_sim.py -- plus worktree HEAD and an empty `status --porcelain`; the analyzer VOIDs on any
  mismatch; the driver refuses a dirty tree up front.
- loose_bound flag if mean floor / (median full - median stub) > 0.5 (v1 sections 2 / 8).

## 6. W3 and smoke (enforcer #8512 n2)
- Before the freeze GO: ONE untimed smoke per width (`calib` arm: record only, no timing fields, seed 9031).
- W3 weight: grid 0.1, 0.2, 0.3, 0.5, 0.8, 1.2 at seed 9031 (untimed calib arm); pick the first whose firing
  fraction is within [0.5, 2] x W2's (W2's from its step-0 record arms). None -> W3 VOID, recorded.
- Widths run W2, W1, W3 (W2 first: the live h01 path; W1 the cheapest; W3 last and only if its predicted batch
  time and RSS fit LIGHT, else it goes to g5-integrator).

## 7. Run class and serialization
LIGHT per batch: one route_bench_b child at a time, < 4 min, peak tree RSS measured (> 4 GB -> heavy ->
g5-integrator). Every batch: HEAVY-RUN.lock / GATE-LIVE.txt absent, checked in a SEPARATE tool call immediately
before the python call; avail RAM > 6,144 MB; no other measurement process live; board LIGHTRUN start/end posts.
NOT before the D-211b R1 LIGHTRUN end post (D-347), and never overlapping any other run.

## 8. Pre-mortem
- Heavy-tailed noise (a gc pause or an OS hiccup, v1 saw single samples jump ~22%) makes the normal-theory sd_k
  too small -> the floorcheck catches it before any share; the median is the remedy, gc stays ENABLED as live.
- sigma1 from 5 seeds x 30 is itself noisy -> disclosed; the floorcheck is the check that it is good enough.
- k* > K_MAX at W1 (short ~45 ms runs) is plausible -> pre-registered as INCONCLUSIVE-BY-INSTRUMENT, not drift.
- A frozen imported v1 module changing -> pins cover it (section 5).
- Between-seed share variance dominating timer noise -> the pilot measures it; the sequential design sizes n.
- Disclosure: K0 = 30, K_MAX = 25 and the half-effect bar were chosen KNOWING v1's timing noise (W1 2-10% single
  samples on ~45 ms runs, W2 up to ~22% on ~0.5 s runs). That noise is why v1b exists; no v1 share enters here.

## A1. Amendment 2026-11-06 16:36 CT (enforcer #8520 + g5-reviewer #8519 notes; BEFORE any v1b data)
(#8520's body reached the board empty ("-"); the three points below are as relayed by the orchestrator.)
- A1.v (text = code on what VOIDs; supersedes the VOID lists in sections 2 and 5): two classes.
  WIDTH-VOID (fail-closed; the width stops, re-run only by amendment): stub_valid false or dyn_red_fires false in
  ANY phase; any crash (rc != 0); a quiet-gate skip in a run-once phase (calib, bisect, step0, floorcheck, pilot);
  a seed list that is not the pre-registered one; any pilot row with a repeat-VOID; a W3 timed row whose firing is
  out of band (A1.w3); the total cap (section 5); a failed A5 guard; a freeze/pins mismatch (A1.p).
  REPEAT-VOID (counted only; the repeat is excluded from the looks and counts toward the total cap): |nc_r| > B_nc;
  |planted_rel - expected_rel| > B_nc. A counted quiet-gate skip consumes its seed (not a VOID).
- A1.p (pins against a posted freeze, not against themselves; #8519 n2): v1b.freeze.json = {file: sha256} over
  all 8 executed files, written ONCE after the re-review fixes and before step 0; its own sha256 is posted with
  this amendment. p5b_analyze (every phase) and p5b_drive (every data phase) refuse/VOID unless every live file
  equals the freeze and the freeze agrees with the frozen v1 inputs; counted pins records must equal the freeze.
  A verdict counts only if its printed freeze_sha equals the posted one.
- A1.w3 (W3 redesign; supersedes section 6's weight grid): the smoke grid (out_b/calib_W3.jsonl, untimed) shows
  firing 0.0038 at weight 0.3 and 0.287 at 0.5 against W2's 0.018 (band [0.009, 0.037]), so W3 was VOID as
  written. New rule: after the W2 step 0, bisect the weight on [0.3, 0.5] at seed 9031 (untimed calib arm), at
  most 8 steps (w = midpoint; firing below band -> lo = w, above -> hi = w), stop at the first in-band weight; none
  in 8 -> W3 VOID, recorded. Every timed W3 row must also fire in band, else W3 is WIDTH-VOID (a steep transition
  may make firing seed-dependent; that VOIDs rather than mis-credits). The smoke grid itself is not reused.
- A1.n1 (#8519 n1): sigma1 is measured on STUB timings only; the pilot also reports rel MAD of FULL per row
  (descriptive) beside sigma1. A noisier FULL arm is absorbed by sigma_w, not by k*.
- A1.n3 (#8519 n3): the floorcheck re-uses the step-0 seeds (same builds, fresh timings), so it tests TIMER noise,
  not between-build noise; between-build variance enters through the pilot's distinct seeds.

## A2. RESULT record 2026-11-06 17:56 CT (step 0, read by p5b_analyze 2f631e564a8e on freeze cd12c6773e19; recorded, never lifted, D-255)
- W2: rel_s = 0.045, 0.348, 0.242, 0.126, 0.124 -> sigma1 0.1256 -> k* 2,104 > K_MAX 25 -> INCONCLUSIVE-BY-INSTRUMENT.
- W1: rel_s = 0.113, 0.021, 0.031, 0.021, 0.012 -> sigma1 0.0212 -> k* 60 > 25 -> INCONCLUSIVE-BY-INSTRUMENT.
- Per section 3, nothing further runs at W1 or W2. W3 (bisect needs only W2's step-0 firing, 0.0184) is NOT run
  either: its passes are 2-21 s, so step 0 alone would exceed the LIGHT bound, and the same box noise applies.
- Disclosed cause (descriptive, not a decision input): the box was NOT quiet during the W2 repeats. cpucheck's
  post-gate reading was 42.6% (seed 9013) and 40.0% (seed 9015) system CPU against ~3% when quiet; W2 stub
  timings spanned 418-1,643 ms around a ~420 ms floor. Concurrent load included this lane's own D5-PRE Opus
  subagent (read-only code search, launched 17:44 during the LIGHTRUN: builder-1's slip), g5-builder-2's 3 s
  selfcheck (#8640), and other sessions. The quiet gate checks only BEFORE each repeat, not during it.
- Any re-measurement is a NEW pre-registration via the orchestrator (e.g. a host-exclusive window with no other
  session or subagent running, or a during-run CPU monitor that VOIDs a repeat), written knowing these numbers.

## A3. CLOSE 2026-11-06 17:56 CT (orchestrator D-370)
P5ROUTE is CLOSED for ARC7 as INCONCLUSIVE-BY-INSTRUMENT (v1 A7 + v1b A2). No _route change is built or credited.
v1c, if written, runs only in a host-exclusive window AFTER ARC7 (no other session, subagent or LIGHTRUN), with a
per-repeat CPU monitor that VOIDs any repeat above a pre-registered load bar. The k* caps stay: lower the noise,
never raise the cap.
