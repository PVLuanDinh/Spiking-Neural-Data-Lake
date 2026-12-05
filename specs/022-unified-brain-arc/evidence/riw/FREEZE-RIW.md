# FREEZE: PREREG-RIW r1 (reservoir input widening and pool growth)

Frozen 2026-12-05 by 17:37Z (pushed as eaacd2a4 at 17:37:34Z; an earlier draft of this line said ~17:45Z, corrected on reviewer B's note) by the thread "Widen the reservoir input" as its own act, before any pilot seed. Basis:
Luan's option 1 (2026-12-03 17:30Z, verbatim "I pick option 1"); Luan's standing rulings (2026-12-05: "I approve all
as recommended"; research/debate rule for stuck choices); text drafts a0-a7 reviewed by two local reviewers (A design,
B implementation) and two cloud reviewers, each CONFIRM with 0 blocking items on a6/a7 (REVIEW-*-RIW-r1-a6.md, cloud
notes relayed 2026-12-05 05:06Z), the a7 folds being their own notes. Not an owner freeze; typing "hold the freeze"
in the thread undoes it before the pilot.

| item | value |
|---|---|
| pre-registration | PREREG-RIW.r1-DRAFT.md, sha256 f0f4cb21b728fc4af737a521237ae9f660462c45dd4ae22249cb05e02c979b12 |
| code | 9df8384d760fa557b3c3de6f3f647246c17a64ba (claude/project-thread-gbg03i; local checkout pinned there) |
| harness | pilot/riw.py sha256 32b3d3df448a2410a877e1eab79178a179aa5fb9d66d4cf1b75f29cc3f554f90 |
| pilot launcher | pilot/run_pilot.sh sha256 763b2fb189f0e028f124f91b19ee1c85d9a358bccd1c6fdb22faab519afdf1d7 |
| sample-size sim | pilot/sim_riw.py sha256 ae334f3020ec345f920a1700d394d901e8588548d934c5f32ce2a28dfab1ead4 |
| amp picker | pilot/pick_amps.py sha256 ae0be61c622760d28df7b026c818c786a8a48519ba8c0e049fb7cb2f97578359 |
| leak amps (s5 rule, dev seed 9599) | 64_256 0.1 (gain 0.271, next 0.531, floor 0.015); 64_2048 0.2 (0.113, 0.400, floor 0.026); 700_256 0.1 (0.060, 0.352, floor 0.020); 700_2048 0.2 (0.104, 0.366, floor 0.056); leak_amps.txt sha256 db691bc5... |
| sensitivity labels (s4 a7) | 64_256 and 700_256 needed amp 0.1, the 2048 cells 0.2; 700_2048 has the largest paired floor (0.056) |
| cost rule (s10, measured) | arms 111,029 CPU-s/seed; reds 6,823 + 27,030 + 10,900 + 27,087 (700_2048 MEASURED); pilot 5 x 182,869 / 12 = 21.2 wall-h < 24: N 2048 stays |
| dev checks | DEVCHECKS-9599.md (probe-draw SD ~0.04; paired identity -0.010); disclosed only |
| 700_2048 lower amps | 0.01-0.05 not run at 700_2048 (killed early, below the registering range at 700_256); the pick is the smallest qualifying amp among those run (disclosed) |
| harness versions in out_s1 | first timing runs 30852e1aac03; WIDTH-COPY, stubs and the probe check 32b3d3df448a; every stub amp pair from 32b3d3df448a |
| exception disclosed | probe_calibration_rs (INPUT-ONLY RS on 9599 under 4 probe draws) is the only RS written on the dev seed |
| owner-pick record | the prereg header's owner line could not be edited to quote "I pick option 1" (an edit was refused by the session's safety check on 2026-12-03); it is recorded here instead |

Pilot: seeds 9600-9604, bash pilot/run_pilot.sh (15 arms + reds per seed), then python pilot/sim_riw.py for n0.
