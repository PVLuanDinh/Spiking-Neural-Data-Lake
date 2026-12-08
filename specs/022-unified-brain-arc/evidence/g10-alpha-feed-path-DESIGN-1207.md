# G10 alpha FEED-PATH step (Q's reader learns the unit through the feed): DESIGN r0 (draft, 2026-12-07, G3)

Asked by A+B (relay 03:49Z) after the path run (g10-alpha-path-run-50126, PATH NOT SHOWN): pick (2), the feed-path
step. Draft only: no build, no seed, until A+B confirm.

## 1. Conditions (A+B union, 03:49Z)

- C1. The unit's spike enters Q's reader as a feature through the EXISTING feed, under the reader's EXISTING rule,
  no second rule (P2).
- C2. A red that the band and the out rules are unchanged.
- C3. Explain why the reader sits 5-6 deep toward GREET on GG; predict whether one extra feature can overcome it;
  pre-write the needed margin.
- C4. Own intents, fresh seeds, the same two starts, tiered labels; verdict = end-to-end read on all 4 combos.
- C5. Retention: every part held through Q's teaching (masks + the owed trial-path line before any live use).
- C6. The reader's GG margin trajectory reported beside the verdict.

## 2. Facts

Code (PR 23 19e18cfc):
- F1. C1 already holds today. `_turn_features` adds `w_feed x segment_psp(units)` (256 rows x 1 unit, 0.5 each)
  into the pool. Q's reader (`SpikingInteractionLearner`, 256 inputs) reads the pool features as a rank-order code;
  `_drive` = sum_i w_i x exp(-(t_post - rank_i)/tau), t_post 256, tau 8. Nothing new is needed for the spike to
  enter the reader.
- F2. Q's reader learns by REWARD ON ITS OWN ANSWER (arm RSTDP_BRAIN with a producer): `interact(features,
  reward)` deposits only on the neuron that answered (`_deposit(pred, code, reward)`). A label that is never answered
  is never deposited on.
- F3. All four combos present the SAME Q text, so the reader's codes differ only by the unit's feed.

Probe (report only, SPENT seed 50110, row (b) re-run fixture with the should-fire planted, S-high, 40 epochs;
script and outputs /mnt/project-files/g10/feedpath-probe/; not a result, changes no intents):
- P1. At the AND end point the unit fires on GG only. The feed changes 248 of the 256 ranks between GG and the other
  combos, but in PSP space |delta phi| = 0.527 against |phi| = 1.876: the GG code and the others' codes have cosine
  0.96.
- P2. End drives on GG: GREET 7.672, GOAL 2.099, the 7 others 2.048-2.204 (top other: ARM 2.204). On GR/RG/RR,
  GREET 8.455, GOAL 2.088. The feed already lowers GREET on GG by 0.78, but GOAL does not move.
- P3. GOAL's drive on GG is 2.099 at EVERY GG teach of all 40 epochs (never answered, so never deposited on: F2).
  The GREET-minus-GOAL margin on GG grows steadily: 0.12 (epoch 1), 1.13 (6), 2.29 (16), 3.80 (26), 4.94 (36),
  5.48 (40), about +0.13 per epoch with no turn.

## 3. Why the reader is 5-6 deep toward GREET on GG (C3)

B's reading holds, made exact. The reader answers the majority: 3 of 4 teaches are GREET, and they are rewarded on
GREET. Because the GG code is 96% the same as the others (P1), each rewarded GREET teach raises GREET on GG as well.
The one GG teach per epoch punishes GREET (wrong answer), but that is outweighed 3 to 1 at cosine 0.96. GOAL is
never answered, so under reward-on-answer it is never raised (P3). The margin therefore grows (P3), not shrinks.

## 4. Prediction and the needed margin (C3), written before any data

- Needed: GG read right iff drive_GOAL(GG) > max over k != GOAL of drive_k(GG), and on GR, RG, RR GREET is top. At
  the probe's end the GG deficit is 5.573 to GREET and 0.105 to ARM (GOAL must also beat 6 other labels that sit
  within 0.11 of it).
- Prediction under C1 as written (existing feed, existing rule): NOT OVERCOME, at any E. GOAL can only win GG
  after GREET AND every other label have each been answered and punished below 2.099 on GG, while the GREET
  margin grows about +0.13 per epoch (P3). One extra feature does not overcome it under reward-on-answer. A
  feed-path run under C1 as written is predicted NOT SHOWN, with the GG margin diverging.
- What the feature itself allows: the codes are separable (|delta phi| = 0.527 > 0), so a linear reader exists. The
  failure is the rule's exploration (GOAL never answered), not the feature's size.

## 5. Options for A+B (C1 binds the rule; each option says what it keeps)

- O1. Run C1 as written, to test the section 4 prediction (NOT SHOWN, margin diverging). Cheap. Shows the mechanism
  and closes the feed path under reward-on-answer. Builds nothing.
- O2. Teach Q's reader through the learner's existing LABEL path (`interact(features, label)`: +1 on the taught
  neuron, -1 on a wrong answer; the arm the reader already has for producer-less arms). No new rule, but a
  different existing mode for Q. Arithmetic from P1 says it still diverges: per epoch on GG, GOAL +0.211 and
  GREET +0.398 (3 x 0.203 from the uncentred GREET teaches, minus 0.211 from the GG punishment). Predicted NOT SHOWN.
- O3. Error-gated label teaching on Q's reader (S1's 1a form through the ONE helper `out_arm_d`, P2: no deposit when
  the answer is right). From P1: each GG teach moves the GG margin by 0.422 (GOAL +0.211, GREET -0.211) while right
  answers deposit nothing, so the 5.57 deficit closes in about 13 epochs, then GR/RG/RR errors pull back along delta
  phi, as in a perceptron on separable codes. Predicted to separate within E = 40. It CHANGES the reader's rule for
  an opt-in composite reader, which C1 forbids as worded; only A+B can allow it, and S1 showed no movement for 1a in
  selection (a different place).
- G3 recommends O1 first (it is the C1 test, and its prediction is falsifiable), with O3 drafted beside for A+B's
  ruling. O2 is listed because it is the only other existing mode; its arithmetic says it fails.

## 6. The run (whichever option): intents outline (C4-C6)

- Fixture: the row (b) re-run's (should-fire planted, out OFF the read: no "answer" marker; P-OUT stays opt-in and
  unused). Same two starts (S-high judged as in the path r1, S-low "learning needs a firing start").
- Fresh seeds (8, a board claim after A+B confirm the intents). E = 40 unless A+B set it from section 4.
- Verdict = Q's end-to-end read on all 4 combos (tiered labels: PATH SHOWN = the unit's polytope + spikes pass AND
  the read is right x4; UNIT LEARNABLE, PATH NOT SHOWN; NOT SHOWN).
- Beside: the reader's GG margin trajectory (GREET - GOAL and top other - GOAL, at every GG teach), GOAL's GG drive
  per epoch, and |delta phi| per epoch.
- Retention (C5): every part is only READ during Q's teaching (parts' held digests checked before and after Q's
  teaching on every run; any change = INSTRUMENT FAULT). Masks as in the path run. Before any live use, the owed
  trial-path line (composite teaching through the trial path) is still required.

## 7. Reds

- R-BAND-OUT-UNCHANGED (C2): `label_band`, `canonical_out_w_max`, `grown_out_deposit` and `out_arm_d` sources hash
  equal to 19e18cfc, and the S1 golden table still matches.
- R-FEED-EXISTING (C1): Q's read with the unit firing equals the pool read with the feed added by `_turn_features`
  (no new term); static: no new writer of the reader's weights.
- R-PARTS-HELD (C5): parts' held digests equal before and after a Q teaching epoch.
- O3 only: R-READER-1A (no reader deposit on a right answer; one helper, `out_arm_d`).

## 8. Not claimed

No composition claim. No live use. The probe is report-only on a spent seed.

## 9. r1: A+B CONFIRMED the diagnosis, PICKED O3 (relay 2026-12-07 03:54Z). Union, written before any build

- PROBE FINDING (report only, SPENT 50110): "C1 as worded predicted NOT SHOWN: reward on the reader's own answer
  cannot learn a never-answered label here (exploration failure)". O2 (the existing label mode, uncentred) is
  recorded as a second predicted failure. O1 rejected (no fresh seeds spent on a predicted failure).
- DATED PRE-DATA AMENDMENT to C1 (2026-12-07): no new rule. The one helper `out_arm_d` (arm "1a") gates the
  composite Q reader's LABEL teaching: on a teach, d_target = out_arm_d("1a", li=target, d=+1, target, answer); if
  it is 0 (the answer is right) the reader is not touched; otherwise the learner's existing label step runs
  (`interact(features, label)`: +1 on the taught neuron, -1 on the wrong answer = out_arm_d("1a") on the answer's
  d = -1). DISCLOSED: the probe on spent seed 50110 informed this change.
- SCOPE: opt-in marker `"reader_teach": "label_1a"` on a COMPOSITE factory only (refused otherwise), set at bind.
  Only that Q actor's own reader changes. Every other reader is byte-identical (red); parts' readers are never
  touched (R-PARTS-HELD). The reward path (producer) is not called on a marked Q teach.
- P4b / scale: one-way door (the cd1664b2 build refuses the key by factory field set). The reader's deposits are
  re-executed in journal order on replay, as every posed teach is (red: a fresh process reproduces Q's reader
  weights byte for byte). Cost: no extra work (one helper call per teach).
- HONEST CLAIM: a result holds WITH error-gated label teaching on Q's reader, never "under the brain's reward
  rule".
- RUN: own intents with the ~13-epoch prediction pre-written (sec 5 O3 arithmetic); verdict = argmax over ALL
  labels on every combo (GG: GOAL must top every other label, ARM included); beside: Q's GG margin trajectory
  (GOAL minus the top other label, every GG teach), its first-positive epoch and its end margin. Nothing turned by
  epoch 40 = NOT SHOWN, no retune, no extension. C4-C6 accepted; fresh seeds (G3 claims; the board line goes
  through the coordinator).

### 9.1 Red intents (own commit before the reds run, B)

tests/test_g10_feed_path.py:
- R-READER-1A: on a marked Q, a teach whose pre-teach answer is right leaves the reader's weights unchanged; a wrong
  answer equals one `interact(features, label)` step (+1 target, -1 answer).
- R-READER-GATE-GOLDEN: the reader call site's gate equals the S1 golden table's "1a" outputs on every grid row
  with d = +1 and li = target (the reader call site's slice of R-ARM-EQUALS-S1); static: the gate calls
  `out_arm_d("1a", ...)` and no other gate exists.
- R-READER-OPT-IN: without the marker, a Q teach takes the reward path (interact with a float), byte-identical to
  the cd1664b2 build's reader weights after the same teaches.
- R-READER-TEACH-REFUSED: the marker on a non-composite factory, or with any value but "label_1a", is refused.
- R-READER-DOOR: the cd1664b2 build refuses the key ("factory fields").
- R-PARTS-HELD: both parts' held digests are equal before and after a marked Q teaching epoch.
- R-BAND-OUT-UNCHANGED: sources of label_band, canonical_out_w_max, grown_out_deposit and out_arm_d equal the
  cd1664b2 sources; the S1 golden table still matches.
- R-FEED-EXISTING: static: `_turn_features` is the only place the feed enters Q's features (no new term).
- R-READER-REPLAY: a fresh process booted from the journal holds Q's reader weights byte-equal after marked teaches.

## 10. Build record (2026-12-07, G3)

- Code (posed_problem.py): READER_TEACH = "label_1a"; factory key `reader_teach` (composite only, value
  label_1a; door "factory fields" refuses it on cd1664b2); `PosedActor._reader_label_1a` = the gate
  (`out_arm_d("1a", li=target, d=+1, target, answer)` == 0 -> nothing) then the learner's existing
  `interact(features, label)` under the event's neuron mask. On a marked teach the producer is not called and
  `reward` stays 0.0 (Q's port rows are all composite keyed rows, credited by row (b), which does not read reward).
  The out_v1 deposit still runs for a marked out_v1 actor (not used in the feed-path run).
- Reds: tests/test_g10_feed_path.py 13 pass (9.1 intents, own commit 5e5d6600). Put-back: with the gate removed,
  R-READER-1A and R-READER-GATE-GOLDEN fail.
- Dated amendments of two 9.1 intents (written before the reds ran green, disclosed): R-READER-OPT-IN shows
  byte-identity by the unmarked path never reaching the gate (a planted raise) and taking the reward path, plus the
  unchanged posed suites, instead of loading the cd1664b2 build; R-READER-1A compares the learner's weights only
  (row (b) moves the port rows in the same teach); R-READER-REPLAY compares the full state mark.
- Regression: 839 related pass; 3 routed failures as before.
