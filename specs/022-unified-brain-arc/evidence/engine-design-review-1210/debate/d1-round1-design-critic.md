<!-- Debate round 1 on engine-design-2026-12-10.md (d1, commit b5289081d). Reviewer: design critic (egm design,
     read-only). Asked six questions: (a) is the mean reader different from the tested arms; (b) are its
     predictions right, and which inputs break it; (c) does the 3x2 offline check tell its factors apart;
     (d) is rule B decided, and what does it leave unguarded; (e) can knot K2 fail growth, with the strongest
     case for dropping growth and for the comparison being wrong; (f) what is overstated. A first launch of this
     reviewer was stopped by the model's safeguards (its brief asked for unedited notes); this is the relaunch
     with a plain brief. Returned 2026-12-10 14:49 CST. Saved verbatim below; nothing edited. -->

# Design critic report: engine-design-2026-12-10

All nine files were read in full. Nothing was run; code, plan and policy were not read. "Mine" marks my arithmetic. Source claims at D:186-189 are unchecked.

- D: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-2026-12-10.md`
- TF: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-TAIL-FIX-DESIGN-DRAFT-1206.md`
- BR: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-TAIL-FIX-BLOCK50070-RESULT-1210.md`
- GR: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-GROWTH-ROW-PREDATA-DRAFT-1206.md`
- LL: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\g3-learnability-look-1208.md`
- FB: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\g3-filtered-births-DESIGN-1208.md`
- AP: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\A-sign-pool-births-counted-1209.md`
- AG: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\A-sign-filtered-guard-counted-1210.md`
- EX: `D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-other-branches-1210.md`

## (a) Mean reader

**Minor. D:171-177.** Different as rule text (TF:21-37), but it normalises by label count as F1 does, uncapped, and on the twin repeats Fa's signed outcome (b1).

## (b) Predictions

1. **Blocker. D:195 ladder.** Wrong (mine). The twin re-teaches the same texts with reversed labels (TF:231-235). With equal epochs and constant deposits (TF:10-11, 25), the lead after t reversal epochs is (60-t)/(60+t) of the old lead, so B is not learned: Fa's outcome (TF:355-357, 369-371), and NOT READ is not a pass (TF:225-226). A correction needs a deposit on the old label's neuron, which change (1) forbids (D:167). Blocks (b)'s entry under D:15-16.
2. **Major. D:197 `three`.** Cannot fail. A mean ignores order (D:200) and `inter` uses the same items and epochs (TF:158-161), so end states match and `inter`'s 0.95 floor caps the drop at 0.05. D:199 and D:201 also hold by construction, which D:203 refuses.
3. **Major. D:196 `inter`.** No number, and two exits: pass or VOID. Four arms pass this control 20/20 (TF:335; BR:32), so a fail is the rule's deficit and should read FAIL. Minor (mine): for independent binary lines the estimate is high by sqrt(2), and three rivals compete.
4. **Minor. D:198 `threes`.** Probably true, but judging on task C' needs a VOID first (TF:197-203).
5. **Major. D:200 same-size pool.** False once lines are added: earlier labels have no mean on later lines (GR:61-62), which D:169-170 itself patches.
6. **Major. D:204-205.** The certificate asks whether separating weights exist (D:50-53), not whether means separate. A problem in that gap is never grown (D:77-78) and never learned by (b). Cold GROWTH 50193 is SEPARABLE_IN_CONE (LL:247-249), yet its stuck pair needs a weight difference of 7.1 (LL:276-281), beyond a mean at unit gain (mine).

**Breaking inputs (mine):** the teeth twin; a later task reusing labels C/D for new random items (recall falls as items per label grow); a later label denser on shared lines (original lines have no baseline).

## (c) The 3x2

**Major. D:207-211.** No. Without the minus, labels C/D must grow larger to win their own items, so "still lost" may be competition F2 never had; only "kept" is readable. E.S1's rows say nothing: C is never learned (TF:139, 335). What would: re-run with snapshots under a dated line (TF:98-103), then read one trained state four ways: old weights from before or after task 3, by new neurons in or masked out.

## (d) Rule B

1. **Blocker. D:39, D:55-57.** Not decided. Harm 0 holds by construction (FB:143-144, 159); the row shows that the filter "costs no solves" (LL:545-546). The door judged births on P alone, and no usable cross-problem read exists (LL:464-466; AG:17-18). D:312 lists the question as Luan's open decision 2, against D:19.
2. **Major. Unguarded writes (D:39).** Reader teaching on shared lines, where every T131 loss occurred (TF:10-14; BR:33); joins (D:312), which save a different object than was judged (EX:128-135); the retention read and out-of-trial deposit guard, unbuilt on 12-06 (EX:280-283).
3. **Major. Refusal (D:91-93).** Learnable births are broad (LL:427-431, three runs), so held silence refuses what works. Problems then stay open: the engine keeps but cannot learn, as E.S1 does (TF:141-144).
4. **Major. Byte-equal (D:180-181).** Too strict: it refuses corrections and any platform change (EX:236-237; LL:556). Too weak: the counted held read covers the eight taught episodes (LL:129-134), and keeping taught items is not keeping the rule (TF:360-361). Better: re-run each solved test with its margin floor, plus an unread escrow set.

## (e) K2

1. **Blocker. D:229-232.** T1 cannot fail growth. A tie deletes (D:231-232), a null never deletes (D:43), and Luan picks a reading "when the result is in" (D:311). Internal to D; it breaks D:15-16.
2. **Major. D:240-246, escape hatches.** Economy: a growing pool wins unit-ticks by arithmetic, and guard costs are left out (D:284-287). No advance size: the failing case names no sizing rule or stream length. Selection is testable, but a fixture chosen so random births fail (D:248-249) cannot double as the owed independent fixture (AG:17-18).
3. **Drop growth, strongest case (D:223-232).** The per-text target scored 0 of 24 (LL:477). Every working form equals its report-only SHAM control (AP:12-13; AG:14-15). Growth creates the guard, join and teach-versus-read problems (LL:183-187).
4. **Wrong comparison, strongest case (D:230).** Births are fitted to a target on the problem's own texts (LL:42; FB:15; inferred from wording), so no advance pool holds "such units". D:224-226 omits that the presized control must not solve S1C0 plain, which explicit history solves in one epoch (EX:12-19, 29); the counted fixture is i.S1C0 by name (AP:9).

## (f) Overstated

- **Major. D:214-219.** A g1 pass "closes" K1 and a fail means growth "does not rescue". The row's own ruled sentences bar both readings (GR:135-140, 198-199).
- **Major. D:330-331, section 7.** A mean failing `inter` does not show that no rule change works: Fa passes the bar (TF:336).
- **Minor. D:154.** 0.465 is the smoke seed; the signed block value is 0.502 (TF:265, 360).

## Changes

**K1.** Compute (b)'s cells in closed form from exposed codes first. Correct the ladder row and say how (b) takes a correction. Read an `inter` fail as FAIL. Replace by-construction rows with the breaking inputs, and the 3x2 with the masked read. Use the reader thread's own g1 readings.

**K2.** Luan fixes the binding tie reading before data. Add history-in-key and blind block growth as rivals. Measure total cost. Name the sizing rule and stream length. Keep replication and selection fixtures separate.
