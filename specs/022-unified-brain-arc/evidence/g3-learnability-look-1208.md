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

- **(C1) The error gate is silent on the stuck item.** dw is exactly zero on the stuck item's steps. Eligibility
  cannot be zero: B notes that the rank-code ||phi|| is constant at 1.876, so only the error gate could be silent.
- **(C2) The clamp binds first.** This covers only the 5 creeping or capped seeds (A). It cannot explain the 3
  frozen seeds, whose max |w| stays below 4.0.
- **(C3) Margin scale.** GROWTH's witness target (+1 on one text, -1 on the rest) produces units that lift at the
  band edge. The report-only check is below.
- **(C4) An exact cycle between items (A and B).** The stuck item's step is undone by a rival item's step each
  epoch, so the 25-epoch rows cannot tell it from zero updates. The PA-I gate already showed items 5 and 6 trading.
  B thinks C4 fits the frozen seeds better than C1.
- **(C5) Feature mismatch (A).** The reader may learn on a different input than the certificate reads. Log the
  stuck item's reader input beside its certificate key, and check that the cold-teach key equals the held key.
- **(C6) Newborn units are frozen at birth (Luan, 16:05Z: "Especially when neurogenesis exists").** In the brain,
  adult-born neurons help learning during a plastic, hyperexcitable window of weeks (Schmidt-Hieber 2004; Ge 2007).
  Here `GrownUnit.w_in` is fixed at admission. Logged in the same replay with the output label "unit silent on the stuck item".
  B: that label is NOT a cause until a separate plasticity test. A's condition on any C6 fix: a plastic newborn window is its own pre-registered row. That row
  re-reads the certificate and re-checks held silence every time a young unit's w_in moves, and it closes the
  window before the unit counts toward a solve (never-forget). B adds an exact held_out guard on every solved
  actor during the window, plus dated amendments to the freeze set, PORT-ADMIT-SHARED held silence, the reach
  filter skip proof and staged retention. None of this goes inside the reader-rule fix.

## C3 check (report-only, no run; B's (R/gamma)^2)

R = 1.876 (B). gamma is the lifting re-certificate margin.

| arm | gamma | (R/gamma)^2 | outcome |
|---|---|---|---|
| GROWTH, 8 seeds | 0.289-0.377 | 24.8-42.0 | 0/8 learned |
| SHAM, 7 lifted seeds | 1.647-2.995 | 0.4-1.3 | 4/7 learned |

The predicted step ratio is about 20-100 times, as B expected. But the bound for every GROWTH seed (at most 42
mistakes) sits far under the 400 epochs x 8 items = 3,200 cap, so **margin scale alone does not explain the
stall.** A perceptron-like rule at these margins should have converged within the run.

Caveat: the bound assumes an unclamped perceptron-type update on the certificate's own key. The clamp (C2), a
different input (C5) or a non-perceptron step can each void it. C3 is therefore demoted to a contributing factor;
the replay decides between C1, C4 and C5, and C2 covers the creeping seeds.

## Replay plan (r3, CONFIRMED by A and B 2026-12-08 16:07Z, all changes folded)

1. **Reproduction first.** Replay seed 50193 GROWTH and its BARE twin from the pinned tree. At the first post-admit checkpoint,
   `right`, `min_lead` and `max |w|` must equal the stored row byte for byte, else the replay is VOID (INSTRUMENT FAULT) and stops.
2. **Logging.** Per teach STEP (not per epoch), for at least 2 epochs past that checkpoint, per item:
   - the reader's input beside the certificate key (C5);
   - eligibility and error per output;
   - dw before and after the clamp;
   - a full weight-vector digest;
   - whether the item's text drives the admitted unit (C6).

   A state-digest red shows that the logging overlay changes nothing.
3. **Classification of each frozen seed:**
   - **C1** when dw is zero on the stuck item's steps;
   - **C4** when dw is nonzero but sums to zero over each epoch, with the partner item and the period named;
   - **C2** when the band clip is what stops the step.
4. **Controls.** The main control is SHAM on the same seed 50193. BARE 50193 is the second control.
5. **Reds.**
   - A planted item whose correct output is forced silent must show zero update.
   - A planted item with nonzero error must show nonzero dw before the clamp (A).
   - A planted two-item conflict must read as C4, with its period (B).
6. **Scope.** Exposed seeds only, report-only, no code change. Any fix becomes its own pre-registered reader-rule
   row, because the rule is e-prop-governed. If C4 holds, the candidate fix is the multi-constraint step B listed as "not tried" on Dec 7.
