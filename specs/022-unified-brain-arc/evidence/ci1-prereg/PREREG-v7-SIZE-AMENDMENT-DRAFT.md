# CI1 PREREG v7 = frozen v6 (sha256 1ee6d48e50df0f220097ed7d404306450c2cb4df11ba092e4d257a7d4de1d408) + this SIZE amendment only

Owner ruling, verbatim, 2026-12-04 16:41Z (thread reply to the three-option cost card): "1".
Option 1 as posted: "Shrink the test. About 100 recordings per task instead of ~494, and score on a fixed 300 of the
1,787 held-out recordings." v6 s9 already reserves "hard cap on seeds, per-seed cost" to ORCHESTRATOR/OWNER; this
amendment is the owner using that knob on per-task size. No rule, claim, effect, arm, seed block or planted red of v6
changes; every v6 line not named below stands byte-for-byte.

## Why (measured BEFORE any calibration datum; no CI1 outcome was seen)
Timing probe and cProfile on seed 741_001 E_SCOPED task 1, truncated (lanes scratch, not counted, not calibration):
- 20 recordings + 40 dev: 810 s. 10 recordings + 10 dev, profiled: 528 s at ca02ab8d, 434 s at 342cdc05 (math.sumprod).
- At 342cdc05: about 0.42 s per fed frame (whole-brain tick incl. sleep, nightly skills, arm loop, world model, lake
  logging; the grower is not the cost) and about 1.16 s per dev recording scored.
- Frozen size: ~49k frames + 1,787 dev per task = ~6.4 h per task, ~64 h per arm, calibration (24 arm-runs) ~4-5
  machine-days before any counted seed.

## The amendment (s2 data, s3.2 test set, s9 cost)
A1. Per task, the learner stream is the FIRST TASK_CAP // 2 = 50 recordings of EACH of the task's two classes in v6's
    seeded task order (ci1_stream.task_recordings; TASK_CAP = 100). Same list for every arm of a seed (paired), as v6.
    Arm R's equal-count rule (A-section J2) applies to the capped list.
A2. The dev score at every boundary uses a FIXED, seed-independent subset of the v6 DEV split: 15 recordings per class
    (DEV_CAP = 300) chosen by a permutation seeded with crc32(b"ci1_dev_subset"), the first 15 per class in that
    order (ci1_stream.dev_recordings(speakers, labels)). Every arm, seed and boundary scores the same 300.
A3. The front-end fit (PROJ N and c, task 1) reads the capped task-1 list (100 recordings).
A4. Arm R's store: M = 20 per class, sampled from the 50 per class it saw (v6's M unchanged).
A5. Expected cost at 342cdc05: ~1.3 h per task, ~13 h per arm; calibration ~26 h wall with the four seeds side by side
    (E_SCOPED first per seed). The calibration block re-measures this; s9's cap row still binds.

## Disclosed consequences (unprompted, P8 item 4)
- Per-boundary ACC is a mean over 15 recordings per class, not ~89: binomial SE at ACC 0.5 grows from ~1.2 pp
  (n = 1,787) to ~2.9 pp (n = 300). Arms are paired on the same 300, so the arm-difference variance is smaller than the
  sum, but the 3 pp EFFECT is now closer to the per-seed noise floor. The mde printed beside every verdict (v6 s6/s7)
  will be larger; an mde above 3 pp makes a null INCONCLUSIVE, never a refutation (v6 rule, unchanged).
- Arm R's live handicap arrives early (reviewer A): 60 live + 40 replay at task 2 and 50 + 50 from task 3, against E's
  100 live; its store keeps 40% (20 of 50) of each past class, not ~8% as at the frozen size.
- D1 (reviewer B): the cap does NOT apply equally to R. Under v6 the equal-count cut cost R about 8% of live data at
  task 2; under v7 it costs 40% at task 2 and 50% from task 3, and the store keeps 40% of each past class against ~8%.
  So E-vs-R and M2's VOID floor (R - P_NAIVE) shift. M = 20 is KEPT DELIBERATELY: it is a v6 rule (reviewer-4 rulings
  1-2), and changing it is a rule change the owner did not make. Direction, disclosed: a larger replay share makes R a
  stronger baseline, so the claim rule g (E reaches half of R's advantage) gets harder and the VOID (R - P_NAIVE < 3 pp)
  less likely; neither is relaxed. M ~ 4 (v6's ratio) stays available to the owner as a separate rule change.
- The seed CI covers these 300 dev recordings only, never the full dev split. The projected mde at the seed cap is
  printed after calibration, before any counted seed (reviewer B note).
- Every accuracy is reported as "on the fixed 300 dev subset".
- The learner sees ~1/5 of the frozen per-task data, so absolute ACC is expected lower for every arm; the claim is a
  paired arm comparison, which the cap applies to equally.
- The sumprod speedup (342cdc05) can move a sum's last bit versus ca02ab8d (extended precision); the A-section re-pins
  the build head, so no seed ever mixes the two.

## Code (build branch claude/project-thread-gseyoc, local)
- 342cdc05 perf: math.sumprod in _mathutils.dot, growing_learner._cosine, EncoderInput.apply (projection).
- c5b0cd06 ci1_stream TASK_CAP/DEV_CAP + _per_class_head; ci1_driver scores dev_recordings(speakers, labels);
  tests/test_ci1_stream.py::test_v7_caps_are_class_balanced_and_the_dev_subset_is_fixed.

Owes: both reviewers' acks on this file's sha, then the A-section r3 re-pin, BEFORE the first calibration seed.
