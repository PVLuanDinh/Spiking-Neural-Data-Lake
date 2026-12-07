# REVIEW A ruling on the AGN null's re-test axis (P8 amendment item 2, panel review)

2026-12-03. Reviewer A, design lens, independent of reviewer B. Read only; nothing else edited.
Proposal: change the re-test axis from "encoder training passes" (30 -> 300 epochs) to "encoder units" (64 -> 640 hidden),
keeping the same target, endpoint, bar and control.

## RULING: ACCEPT the change to encoder units, on four conditions

### Why the change is right
- The registered axis would make the re-test a null by construction. AGN's own-target accuracy (seed 9400, 200 learner
  recordings outside task 1) is 0.032 at epoch 0, 0.164 after 1 epoch and 0.171 at epoch 30 (majority 0.129). The learner
  plateaued after one pass. Ten times more passes of a plateaued learner is very likely another null, and under P8 item 3
  that second null would license deletion. A re-test that cannot charge is not a re-test.
- A plateau well above the majority baseline that does not move with passes is the signature of a capacity limit, and P8
  item 2 says a capacity mechanism scales with units. The change is therefore allowed by item 2's own rule ("a disputed
  axis is decided by the author with a panel review"), not a way around it.
- The evidence for the change is the training-target learning curve, not the decision endpoint. It does not use look 2,
  or any RS reading, to redesign the re-test, so my earlier condition holds. Condition 3 keeps it that way.

### Conditions (all before any re-test data)
1. **Say how 640 hidden units reach a 64-wide pool.** The pool's input is N_IN = 64. AGN's features are its hidden spikes
   mapped by g, so a 640-unit encoder no longer fits the pool as it stands. Name the bridge, and apply it identically to
   AGN and UNT. Two clean options:
   - (i) a fixed, seeded, label-free 640 -> 64 map (the r5 PROJ recipe), drawn per seed and shared by the AGN and UNT
     arms;
   - (ii) run the re-test inside the reservoir input-widening row once N_IN >= 640, where units is the native axis.
   Either way, UNT is a 640-unit untrained twin, so contrast (b) stays twin vs twin.
2. **Write the re-test as its own short pre-registration.**
   - Endpoint: RS on validation speakers {6, 9} through the same probe recipe.
   - Bar: contrast (b), AGN - UNT, lower bound > 0 at its pre-set alpha.
   - Control: the UNT twin.
   - Training: 30 epochs, unchanged.
   - Seeds: a fresh block.
   - Statistics: sample size from the look-1 SD of (b).
   It is ONE run (P8 item 2). A second null is final unless a new mechanism-level argument is itself pre-registered.
3. **The axis decision cites only the training-target curve.** Neither look 2's (a) reading nor any RS value may be cited
   for the axis, the width or the bridge.
4. **Record the dispute in the NULL-RECORD.** Its evidence file keeps the registered axis ("training passes") until both
   panel reviewers rule. It then records the change, the curve that justified it, and this ruling. null_scale_gate must
   still pass on the amended record.

### Disclosed, not a condition
The plateau may also mean the next-frame channel-group target carries little word-identity information at any scale.
That would be an objective limit, not a capacity limit. The units re-test can distinguish the two: if a 640-unit encoder
learns its target better but RS still does not move off UNT, the objective is the cause. Report the 640-unit encoder's
own-target accuracy beside RS for exactly that reason.
