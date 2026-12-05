# G1(c) after its 2026-10-03 'stream-null': PREREG SEED v2 (PROPOSED; the owner picks)

Seed v2 by reviewer-4, 2026-11-07, drafted during the unit-1 HEAVY window (text only, nothing run). v1 (sha12 52b5c61e03c1, the
24,000-tick stream-length re-test) is kept as PREREG-SEED.v1.52b5c61e03c1.md and is WITHDRAWN: g5-reviewer #10078/#10079 C1 + C2,
conceded in round 1 (#10087); g5-reviewer AGREED in round 2 (by message, (A) NULL-RECORD gap and (B) kernel items folded below).
Kernel correction to the known positive: reviewer-3 (by message), refined by g5 (B1). Facts are from
`specs/022-unified-brain-arc/evidence/g1c-carried-state.md` at int3 53895374.

## 0. What the 10-03 null named (re-derived, file:line)
- G-R1 RED worded "stream-null" (s3.2). The wording is s2.5's rule (:123): "pool-null" if 2.6's stream-history reading is met, else
  "stream-null". That reading is accuracy(e1) - accuracy(e1-0) through the reference readout (:135-136), measured +0.0011,
  sd 0.0111, NOT met (:470).
- So the null names a property of the STREAM SOURCE: the live stream's next category is not predictable from even one step of
  history through a competent reader. It does not name a scale of the method.
- The forms (:67): Carried never resets; Settled resets, then runs 64 uncounted steps on the CURRENT percept, so it carries
  nothing from earlier percepts. The G1(c) pool decays its trace by about lambda = 0.9 per percept at T_in 1 (:64): e-fold
  ~9.5 percepts, 1e-3 after ~66.

## 1. Why v1 is withdrawn (g5-reviewer C1, C2)
- C1: a longer stream adds scored percepts (precision) and live-brain drift, not carry span, so stream length is not the axis.
- C2: v1's known positive (a dependency more than 256 events back) is unreachable at 0.9 per percept (0.9^256 ~ 2e-12), so it
  would fire blind.
- No scale of the method (stream length, N, lambda, window) is the axis of a STREAM-null: a carry of any span cannot beat
  Settled on a stream with no usable history.

## 2. What is recorded instead of a P8 10x campaign
- The P8 amendment's "deletion waits for one 10x re-test" does not bind: the pool is an owner-drawn P4d part and is never deleted
  on a null (s3.2 :482-484; the reservoir stays, only G-R9 can claim or refuse it).
- The 10-03 null stays as written: it refuses "carried state helps prospective prediction through this fixed decoder ON THIS
  STREAM" and nothing else. It is NOT re-tested at scale on this stream, and that is stated in the record, not left open.
- NULL-RECORD GAP (g5-reviewer round 2 (A); for reviewer-2 to RULE): `git grep` at 53895374 finds NO 'NULL-RECORD:' line in
  g1c-carried-state.md (instrument positive: the same grep finds them in 5 other evidence files, e.g. d9-copy-init-structural-null.md);
  null-scale-triage.md cites g1c only at :19. The 10-03 null predates the 2026-10-23 P8 amendment, so null_scale_gate never sees it.
  P8 amendment item 4 says owner-drawn parts 'still get a NULL-RECORD'. Proposed record fields: units 256 (the pool), ticks 2,400 per
  recording, seeds 31, mde from sd 0.0191 (one-sided .05, power .8). The RETEST field is the ruling: none of the existing values
  (REF / PENDING / STRUCTURAL / NOT-NEEDED: harm) fits a never-deleted, stream-scoped null cleanly. Options for reviewer-2: a
  value naming 'stream-scoped; superseded by the NEW test on a stream with history (s3)', or STRUCTURAL with the stream argument
  (s0) as its stated check, or a grammar addition counted before it lands (gate-before-rule).

## 3. The question moves to a stream WITH history (a NEW pre-registered test, reviewer-3's rule)
- Candidate stream: CI1's raw-frame stream on the dedicated CI-IN brain (100 stretch bins per recording, real temporal structure).
  It is a different stream, so this is a NEW test of carried vs settled, not the 10-03 re-test.
- GATE 1 (the stream has history, else it is the same null again): the stream-history reading (e1) - (e1-0) through the same
  reference-readout method must be MET on the new stream FIRST, with its own positive control (the R-b6 shape).
- GATE 2 (a REACHABLE known positive inside the carry span; reviewer-3's kernel correction): on the CI-IN brain the pool is D14's
  LSM with T_in = 8 kernel ticks per percept and lambda 0.9 PER KERNEL TICK (D14 PREREG; A1.1), so the trace decays ~0.9^8 = 0.43
  per FRAME (e-fold ~1.2 frames; lag 2 = 0.18; lag 5 = 0.015). That leak is only a LOWER bound on the carry span (g5-reviewer round
  2 (B1)): the pool is R_B3 (k 32, w 1.0, LSM_THRESH 1.0, V_RESET 0, REFRAC 0), where one presynaptic spike can fire a target, so
  recurrent reverberation may carry a trace past one frame. The planted lag therefore comes ONLY from a PRE-REGISTERED
  IMPULSE-RESPONSE measurement on that brain (the pool's response to a single planted input, its trace length measured before any
  data, with the threshold for 'trace present' stated before the measurement), never from arithmetic (not lag 1, not lag 5). With
  the plant at the measured lag, Carried - Settled must be MET, else the harness is blind (VOID). acc carries one tick of in-flight
  charge only (A1.1); v's decay plus recurrence is the whole carry.
- KP1 ON THE SETTLED ARM (g5-reviewer round 2 (B2)): Settled resets every percept (reset_carriers -> _start rebuilds the KernelTick),
  so D14's frozen KP1 rule (TI == KT - 1 over a no-rebuild window) cannot hold on it. Fixed before data: the Settled arm's reach is
  counted PER PERCEPT as a sum over rebuilds (per percept KT_i == 64 settle ticks + T_in 8; TI restarts at each rebuild), or the
  Settled arm is exempted from KP1 with that reason stated. The Carried arm keeps KP1 as frozen.
- PRIMARY, CONTROL, decision: as G1(c)'s (D = Carried - Settled through the reference readout, Settled as control), with a P1
  sequential design (pilot SD at the new stream, sigma_plan = 1.728 s, an author-stated smallest effect of interest the owner may
  veto, the D14-method t-sequential design with a hard cap and the simulation guard as a gate).
- Placement: AFTER CI-IN exists (its brain and frame source), beside CI1's calibration block. No recording before D14 is needed
  any more (v1's placement question is gone).

## 4. Owner pick
Adopt this disposition: (a) record that the 10-03 stream-null is not scale-re-testable on its stream (no campaign), and (b) open the
carried-vs-settled question on the CI-IN frame stream as a NEW test after CI-IN, gated by GATE 1 and GATE 2. Or decline (b) and keep
only (a).
