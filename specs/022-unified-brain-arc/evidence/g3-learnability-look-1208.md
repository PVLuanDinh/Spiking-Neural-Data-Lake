# G3 learnability: why grown neurons do not help the reader learn (report-only look, 2026-12-08)

**Status:** a report-only look at the EXPOSED counted run 50190-50197 (unit-source re-cut, rows already
published). No brain was built, nothing was run, and no seed was claimed. Its purpose is to say what the next row
should measure. Luan asked for this row on 2026-12-08. Reviewer B proposed it in the survival-draw closing record
(g3-survival-draw-DESIGN-1208.md sec 11).

**Source:** the per-checkpoint teach rows `[right, min_lead, max |w|]` and the certificates in
`unit-source-recut-counted/<seed>-<arm>.json`, read every 25 epochs over 400 epochs.

## What the rows show

1. **GROWTH: the reader stops at 7 of 8 right after the lifting admit, on every seed.** The certificate reads
   SEPARABLE at margin 0.29-0.39 (T = 0.211), so an in-band solution exists. The night installs it and solves the
   problem, while the reader's own rule never reaches it: GROWTH learned 0/8.
2. **Two stall shapes in GROWTH, both visible in the rows:**
   - **Frozen (3 of 8: 50191, 50193, 50196).** From the first checkpoint after the admit to epoch 400, `min_lead`
     is constant to 2 decimals (-0.70, -0.73, -0.69) and `max |w|` is constant (2.48, 1.88, 1.88), below the 4.0
     clamp. One item stays wrong and the rule makes no visible weight change for 350 epochs.
   - **Creeping or capped (5 of 8).** `max |w|` rises to the 4.0 clamp (50190, 50194) or creeps toward it (50192,
     50195, 50197) while `min_lead` stays between -0.1 and -0.6.
3. **SHAM: the reader learns only when the admitted unit gives a wide margin, and fast.** Lifting admits landed at
   margins 1.65-2.99, about 6-10 times GROWTH's. Four seeds learned within 25-75 epochs of the lift (50192, 50193,
   50195, 50196). Each solved before `max |w|` reached 4.0, and one (50196) at 1.75. The three that did not learn
   hit the 4.0 clamp and stalled:
   - 50190 was then installed;
   - 50194 and 50197 lost their licence (UNRESOLVED) while capped.
4. **BARE never learns.** It wanders between 4 and 7 right with max |w| at 4.0. The fixture without growth is not
   learnable by the rule, as the certificate (CAPACITY) says.

## Reading (a hypothesis, not a claim)

The reader's rule finds a solution when the grown unit makes the problem separable by a wide margin. It does not
find one at the band edge where GROWTH's one-item witness units put it. Three named causes, each testable on
exposed seeds before any counted run:

- **(C1) No update signal on the stuck item.** The frozen seeds show exactly zero movement while an item is
  wrong, which points to an eligibility or error gate that is silent on that item. One example is the output that
  should fire never spiking, so the rule has no trace to change.
- **(C2) The clamp binds first.** The narrow-margin solution may need a direction that the rule's path reaches only
  after weights saturate at w_max = 4.0.
- **(C3) Margin scale.** GROWTH's witness target (+1 on one text, -1 on the rest) produces units that lift at the
  band edge. Wide-margin units (SHAM's) are learnable; narrow ones are installable only.

- **(C4) Newborn units are frozen at birth (added after Luan, 16:05Z: "Especially when neurogenesis exists").**
  In the brain, adult-born neurons help learning during an immature window of weeks: they are hyperexcitable,
  they have a lower LTP threshold, and their inputs keep rewiring (Schmidt-Hieber 2004; Ge 2007). Here
  `GrownUnit.w_in` is fixed at admission, so the new unit cannot adapt toward the item the reader keeps missing.
  Only the reader's weights move. Testable in the same replay by logging whether the stuck item's text drives
  the admitted unit at all.

## Proposed next step (for A and B, then Luan)

Report-only again, with exposed seeds only. Replay one frozen GROWTH seed (50193) from its stored rows to the
first post-admit checkpoint. Per teach step, log the per-item update the reader's rule computes: eligibility and
error per output, per item, and the weight change before and after the clamp. Use the BARE twin as the control.

- **Reachable red for C1:** a planted item whose correct output is forced silent must show zero update.
- **If C1 holds,** the fix is in the reader's learning rule, not in the draw. That is a separate pre-registered
  row, because the rule is e-prop-governed.

No change to any code in this look.
