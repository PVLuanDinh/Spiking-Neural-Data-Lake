# RULING-B: AGN 10x re-test axis (P8 amendment item 2 panel review) (2026-12-03)

Reviewer B, read-only. This rules on the author's proposal to change AGN's NULL-RECORD re-test axis from "encoder
training passes" (30 -> 300 epochs) to "encoder units" (64 -> 640 hidden), keeping the same target, endpoint, bar and
control. Evidence: seed 9400's next-frame category accuracy on 200 learner recordings outside task 1, read 0.032 at
epoch 0, 0.164 at epoch 1 and 0.171 at epoch 30, against a majority baseline of 0.129.

## Ruling: ACCEPT the units axis, with three conditions. Passes is the wrong axis

Why: P8 amendment item 2 says the axis is the one "the mechanism scales with: units for a capacity mechanism, ticks for a
learning rule". Training plateaus after ONE pass (0.164 -> 0.171 over 29 more epochs), so ten times more passes has
nothing left to buy. A re-test on passes would almost certainly reproduce the null for a reason the record already
shows. It would spend 300 epochs and settle nothing. A 64-unit layer stalling at 0.171 is consistent with a capacity
limit, and a capacity limit is the thing units scale. Units is therefore the defensible scale axis.

## Conditions (all must be stated in the NULL-RECORD and in the re-test's pre-registration)

1. **Keep the endpoint at the same interface.** A 640-unit encoder emits u in [0, 1]^640, but the pool has N_IN 64 and
   PROJ is 64 wide. "Same endpoint" (RS through the pool and the frozen-recipe probe) cannot be met by inserting a new
   640 -> 64 map: that would test a different method. Pick one and register it:
   - (a) Run the re-test after the reservoir input-widening row lands, with pool N_IN 640 for EVERY arm. UNT becomes the
     untrained 640-unit twin (the control stays "AGN's net at its initial weights", at 640). PROJ becomes 700 -> 640.
   - (b) Restrict the re-test to contrast (b) only, at N_IN 640 in a harness-only pool, stating that the RS level is not
     comparable to look 1's.

   Either way, the AGN − UNT contrast at 640 must use the same pool width for both arms.
2. **Report the target ceiling at 640.** Read the same next-frame accuracy, on the same 200 recordings and over several
   seeds rather than one. If AGN-640 also stalls near 0.17, the limit is the TARGET, not capacity. Record the re-test's
   null as target-limited, which is a structural argument about the method, not a scale result. Do not then claim scale
   was exhausted.
3. **Keep the same training.** Use 30 epochs (the plateau shows they are enough), the same seeds rule, bar, MARGIN,
   alpha and look plan as r1. State the 10x factor as 640 / 64 = 10.

The record keeps the registered axis (passes) until the panel rules. This ruling is one panel vote. The axis changes
when the author and the other reviewer concur and the change is recorded in the NULL-RECORD evidence file, with
null_scale_gate --assert green.

Nothing edited, nothing pushed.
