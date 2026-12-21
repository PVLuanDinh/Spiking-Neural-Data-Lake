# RESERVOIR INPUT WIDENING: ROW PROPOSAL r1 (PROPOSED; text only; nothing built; no pre-registration yet)

2026-12-01, thread "Finish SNDL Engine". Owner, verbatim: "Go with that" (to: average 4 projections now in CI-IN, and
open the reservoir input-widening row next as the scale step). Owner standing goal: the brain grows to millions,
potentially billions, of neurons; every design choice is weighed against that scale.

## 1. Why this row exists (measured, not assumed)
- The landed D14 reservoir takes exactly N_IN = 64 inputs (`reservoir/recurrent_pool.py` module constant N_IN = 64;
  `Brain._drive_reservoir` refuses any other width; `make_reservoir` refuses an encoder not N_IN wide). Base cefb75a6.
- CI-IN r4 pilot (seeds 9100-9104, whole-recording readout; FREEZE-CI-IN-PROJ-r4.md): two random 700 -> 64 projections
  disagree by SD 0.046 in accuracy, and projection-only loses about 0.083 against raw frames (pilot, descriptive only).
  Both are expected symptoms of a 64-wide bottleneck: random-projection distortion falls roughly as 1/sqrt(width).
- At the owner's target scale the reservoir's input must grow anyway; a hard-coded 64 is a scale wall in the same
  family as the dense 1M x 1M connectivity already measured impossible (P5 record).

## 2. The question
On the dedicated CI1 brain only, does widening the reservoir's input (N_IN) reduce projection-draw noise and
information loss, and does it raise what the pool adds over its own input?

## 3. Scope of the change (proposed, for the pre-registration to fix)
- Make the pool's input width a construction parameter, default 64, so the default brain stays byte-identical (its
  percept is the 64-wide `encode_multimodal` output) and the D14 record schema is unchanged for default brains; a
  widened pool writes its width into its own record binding (new field only when width != 64, P4b).
- `_drive_reservoir` and `make_reservoir` check against the pool's own width instead of the module constant.
- Arms (proposed): N_IN in {64, 256, 700}; at 700 the projection becomes square (700 x 700) so the information-loss
  question can be separated from the width question. Pool size N stays 256 in this row; growing N (and sparse
  connectivity) is the next scale row, named here so the two axes are not confounded.
- Endpoint: the CI-IN r5 RS readout (whole-recording, segment means, post-hoc local probe), unchanged, so results are
  comparable.

## 4. What it owes (P1 amendment, P8)
- A reachable red: a wider input that does not beat N_IN 64 on RS by a pre-set DELTA (substantive, fixed before data)
  is a measured null at the named scale (N 256), with one 10x re-test on the named axis before any deletion.
- Controls: the 64-wide arm (the landed incumbent); an AA pair of independent projections at each width (noise floor
  per width; the row's secondary claim is that it shrinks with width).
- Operating range: the TUNED pool (k 8, w 0.25, g 4, T_in 1) was tuned at 64 inputs; the g map's 1.73 mean-norm target
  is kept, and a scale arm per width checks the pool is not driven out of range.
- Pilot SDs from a disjoint seed block; the sample-size rule and simulation guard as CI-IN r3.1 sec. 7.

## 5. Order and dependencies
- Runs after the CI-IN r5 pilot reads (so the 64-wide reference uses the same instrument).
- Touches `reservoir/recurrent_pool.py` and `engine/brain.py` (not the five brainstem/ files).
- Nothing is built before a frozen pre-registration and two independent reviews.
