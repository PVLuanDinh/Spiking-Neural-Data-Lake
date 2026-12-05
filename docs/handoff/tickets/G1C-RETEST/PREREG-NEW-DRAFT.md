# G1C-NEW PREREG DRAFT (PROPOSED; the owner picks)

Draft by lane g1c-new-draft, 2026-11-08, from PREREG-SEED v2 (sha12 6e29a32b87bb). Draft document, not data. No code, no brain runs, no engine data touched. Formed under the claim on lanes/tickets/G1C-RETEST. Seed v2 was read with board messages #10021, #10062, #10073 and the G1C rows in ARC8-ROW-ORDER.md v15.

## 0. Purpose

The 10-03 stream-null stands as recorded and is not re-run at scale on its stream. G-R1 RED 'stream-null' (s3.2) was decided by the s2.5 wording rule (:123): 'pool-null' if the 2.6 stream-history reading is met, else 'stream-null'. That reading, accuracy(e1) - accuracy(e1-0) through the reference readout (:135-136), measured +0.0011, sd 0.0111, NOT met (:470). So the null names a property of the STREAM SOURCE: the live stream's next category is not predictable from one step of history through a competent reader. It does not name a scale of the method. Seed v1 (52b5c61e03c1) is withdrawn for that reason: stream length is not the axis, and a >256-event known positive is unreachable at ~0.9 per percept (g5-reviewer C1+C2, conceded #10087).

This draft carries disposition (a)+(b) as ruled in D-453 (ARC8-ROW-ORDER.md v14): (a) record the null as not scale-re-testable on its stream (no campaign; the pool is an owner-drawn P4d part, never deleted on a null, s3.2 :482-484), and (b) open carried-vs-settled as a NEW test on the CI-IN frame stream. It is a NEW test, not the 10-03 re-test, because the stream differs.

## 1. Stream and lag discipline

Stream: CI1's raw-frame stream on the dedicated CI-IN brain (100 stretch bins per recording, real temporal structure). The pool is D14's LSM, T_in = 8 kernel ticks per percept, lambda 0.9 per kernel tick (D14 PREREG A1.1): trace decays ~0.9^8 = 0.43 per FRAME, e-fold ~1.2 frames. acc carries one tick of in-flight charge only; v decay plus recurrence is the whole carry.

LAG discipline (fixed before data): Gate 1 — stream history: (e1) - (e1-0) through the same reference-readout method must be MET on the new stream FIRST, with its own positive control (the R-b6 shape), else the test is the 10-03 null again. Gate 2 — known positive at LAG 1 frame (the Claude founder evidence cited by the reviewer): a dependence planted one frame back must make Carried - Settled MET, else the harness is blind and the run is VOID. Lag 1 is stated here as the pre-registered plant; no lag is taken from leak arithmetic.

## 2. Metric

Primary (as G1(c)'s): D = Carried - Settled through the fixed reference readout, paired per seed. Carried never resets; Settled resets, then runs 64 uncounted steps on the CURRENT percept, so it carries nothing from earlier percepts. The endpoint, bar, and decoder are G1(c)'s, frozen in the build PREREG, not re-tuned here.

## 3. Control twins

Settled is the control (G-R1's own). Carried keeps the frozen KP1 rule (TI == KT - 1 over the no-rebuild window). On the Settled arm, KP1 cannot hold as frozen because reset_carriers rebuilds the KernelTick every percept: the build either counts reach per percept as a sum over rebuilds (KT_i == 64 settle ticks + T_in 8, TI restarting at each rebuild) or exempts Settled from KP1 with that reason stated. Arm (a), the no-carried-state reference, is reported for reservoir attribution only; it never gates. No growth arm and no presized twin: the pool is fixed-size here.

## 4. Stopping rule

One pre-registered run: its null is FINAL (P8 honesty guard). GATE 1 not met = the stream has no usable history: stop, the question does not open. GATE 2 not met = blind harness: VOID, no conclusion. Primary not met at the cap reads RED worded by the s2.5 table. A HARM (D significantly negative at the bar) is reported as such; the owner is told and the pool stays.

## 5. Sample size (P1)

P1 sequential design (the D14 method): pilot SD at the new stream, sigma_plan = 1.728 s, author-stated smallest effect of interest D = +0.01 accuracy through the readout (the owner may veto). t statistic with the sample SD of all seeds so far; Lan-DeMets O'Brien-Fleming boundaries Monte-Carlo calibrated on that t statistic for the actual looks; looks {max(5, ceil(n0/2)), n0, cap}; hard cap 31 seeds; non-binding futility, reported only; the simulation guard on sigma_plan (false-MET and false-MISS <= 1.5 x ALPHA at 0.5x/1x/2x sigma_plan as a GATE; power >= .80 at the cap at D = +0.01). If no n <= 31 reaches .80: INCONCLUSIVE-BY-DESIGN, not run, recorded. Seed blocks are disjoint from every exposed set; the build enumerates them. All pilot numbers are PLANNING and are replaced by the pilot.

## 6. Placement

RECORD the frame streams on the pushed unit-1 head BEFORE D14/K land, in parallel with D14's build, because D14 changes the live stream and K the kernel; analysis may follow on the recorded streams. This is the draft's placement; it is reconciled with ARC8-ROW-ORDER.md v15 (G1C-NEW beside CI1's calibration block after CI-IN) in the owner-open list below, and the build does not start until the owner fixes one.

## 7. Owner-open gates

1. Disposition (a) NULL-RECORD RETEST field (reviewer-2's ruling): REF / PENDING / STRUCTURAL / NOT-NEEDED does not fit a never-deleted, stream-scoped null cleanly; options are a stream-scoped value superseded by the NEW test, STRUCTURAL with the s0 stream argument as its check, or a grammar addition counted before it lands.
2. SESOI D = +0.01 (author-stated): owner veto.
3. Settled-arm KP1: per-percept sum vs stated exemption.
4. Placement: unit-1 head before D14/K (this draft) vs after CI-IN (ARC8-ROW-ORDER v15). The owner fixes one before any recording.
5. GATE 1/GATE 2 thresholds and the R-b6 positive-control shape, frozen in the build PREREG.
