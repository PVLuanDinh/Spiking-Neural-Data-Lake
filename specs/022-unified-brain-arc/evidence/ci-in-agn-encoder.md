# CI-IN AGN encoder (class-agnostic e-prop front end for CI1): null record

Pre-registration: lanes/tickets/CI-IN-RAW-FRAME-INPUT/PREREG-CI-IN-AGN.r1-DRAFT.md (frozen sha256 0b24d0d0b83b...), A-section
417024e12098 (both reviewers acked). Result: RESULT-CI-IN-AGN-LOOK1-1203.md (same folder). Owner: "Train a class-agnostic encoder for C1".

At look 1 (n 10 seeds, alpha 0.01 per look) the contrast AGN - UNT (the trained label-free encoder against its untrained twin) was
decided null by the registered futility rule: mean -0.0014 RS, 98% bounds [-0.0321, +0.0293], mde 0.040 RS (below MARGIN 0.05).
AGN is not adopted; CI1's front end is the fixed projection. The scale axis is encoder training passes (30 epochs); the one 10x
re-test (300 epochs, same endpoint, bar and control) is owed before AGN is deleted. Nothing is deleted on this null: the per-step
target option of the one e-prop step stays (it is reached through eprop_grads, the live trainer), and AGN was never in the brain.

Re-test axis CHANGED by the panel (P8 amendment item 2), 2026-12-03: author proposal, reviewer A (RULING-A-AGN-RETEST-AXIS.md) and
reviewer B (RULING-B-AGN-RETEST-AXIS.md) both ACCEPT encoder UNITS (64 -> 640 hidden) over training passes. Ground: the training-target
curve only (next-frame category accuracy 0.032 at init, 0.164 after 1 epoch, 0.171 after 30; majority 0.129): a plateaued learner
cannot charge with 10x passes. Conditions both accept: the re-test runs inside or after the reservoir input-widening row with EVERY
arm at width 640 (AGN-640 and a 640-unit untrained twin, same pool width; no new 640 -> 64 map); its own short pre-registration,
same endpoint, bar (AGN vs twin), MARGIN, alpha and looks, 30 epochs, fresh seeds; the 640-unit encoder's own-target accuracy is
reported beside RS over several seeds, and if it still stalls near 0.17 the null is recorded as TARGET-limited and scale is not
claimed exhausted. The units field below is the axis value (64).

## Sample size (P1)

As pre-registered in PREREG-CI-IN-AGN r1 sec. 4 (sequential, P1 amendment). Measured SD source: the pilot (seeds 9395-9399,
SDs only): SD(AGN - PROJ) 0.031, SD(AGN - UNT) 0.022 (pilot/sim_agn.json). Effect / target: MARGIN = 0.05 RS (one chance unit),
power target 0.8 per contrast. Looks: n0 = 10 from the simulation, then 15, 20, 25, 30; spending: Bonferroni, alpha 0.05 / 5 =
0.01 per look (no O'Brien-Fleming or Pocock boundary). Futility: a contrast whose upper bound (same per-look alpha) is below
MARGIN while its lower bound is not above 0 is decided null. Cap: 30 seeds; undecided at the cap is INCONCLUSIVE. Observed at
look 1: SD 0.046 (a) / 0.034 (b), mde 0.053 (a) / 0.040 (b); (b) decided null by futility.

NULL-RECORD: ci-in-agn-encoder | units=64 | ticks=30 | seeds=10 | mde=0.04000 | retest=PENDING since ce73e828f009b4a8cea068e0a63bc0e182c89044

Retest owed (dated 2026-12-07, split by reviewers C+D option B): this file and the per-step option it
judges moved off the CI-IN landing branch to `claude/agn-perstep-640`, which lands only with the
640-unit RETEST-RECORD (prereg `ci1-prereg/agn-retest640/PREREG-CI-IN-AGN-RETEST640-DRAFT.md`, r4,
not frozen). The NULL-RECORD above is unchanged. State on 2026-12-07: the pre-freeze range check
HALTED (both arms in band, UNT 0.228 / AGN 0.221 vs band [0.115, 0.458]; the x0.1 planted red left the
band, the x10 red did not: rate 0.432, saturating below the top), so the prereg owes a fold of that red
before freeze; the 1-epoch timing probe took 1,118 s (UNT) and 1,154 s (AGN). Still owed: that fold,
the ceiling check, both reviewers' acks on the frozen sha, then the scored seeds from 9420.
