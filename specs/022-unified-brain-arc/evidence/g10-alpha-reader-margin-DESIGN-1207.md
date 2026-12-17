# G10 alpha READER MARGIN + CONTINUED-TEACHING CHECK: DESIGN r0 (draft, 2026-12-07, G3; no build until A+B)

Asked by A+B (relay 04:10Z) after the feed-path run (PATH SHOWN 16/16, thin margins: per-run minimum over the four
combos 0.0019-0.0162). Owed before any retention or live claim on composites: (B) a margin-gated reader form and
(A) a held read after continued teaching. One design, one run.

## 1. Facts (build d7bb5efc; record g10-alpha-feed-path-run-50134)

- F1. The gate today: `out_arm_d("1a", li=target, d=+1, target, answer)`: a right answer deposits nothing, so
  learning stops at zero errors and leaves whatever margin the last wrong answer left (0.0019 at the smallest).
- F2. One label step (`interact(features, label)` with the answer already right) adds lr x |phi|^2 = 0.06 x 3.52
  = 0.211 to the target's drive on that code, and about 0.06 x 3.38 = 0.203 on the other combos' codes (cosine 0.96,
  probe on spent 50110). The margin difference it makes between GG and the others is about 0.008 per step.
- F3. Every per-run minimum margin of the feed-path run (0.0019-0.0162) is below 0.031.

## 2. (B) Margin-gated reader form

- Rule (no new rule, P2): the same helper and the same label step. An answer COUNTS AS RIGHT only if it is right
  AND its margin (the target's drive minus the top other label's, out term excluded; the read has none here) is
  >= m_r. The call becomes `out_arm_d("1a", li=target, d=+1, target, answer=counted)`, with counted = the answer
  index when right by m_r, else a sentinel that is never the target. So: wrong -> the existing label step (+1
  target, -1 the wrong answer); right but thin -> the existing label step, which then deposits +1 on the target only
  (the answer is the target, so `interact` depresses nothing); right by m_r -> nothing.
- Marker value: `"reader_teach": "label_1a_margin"` with `"m_r"` on the composite factory (one-way door: the d7bb5efc
  build refuses both by factory field set). `label_1a` stays as built.
- m_r: options for A+B.
  - (i) m_r = 0.031, the same number as row (b)'s m (asked for "like row (b)'s m"). Binding: F3. Recommended for
    being the asked value. Disclosed: it is in reader-drive units, not the unit's threshold units, so the number is
    shared but its scale is not derived.
  - (ii) m_r = 2 x 0.008 = 0.016 from F2 (two steps of the GG-vs-others difference). Derived, but from a
    spent-seed probe.
- Expected dynamics (pre-data): a thin item's +1 target step raises the same label on the other combos too (F2), so
  thin GG steps shrink the others' GREET margins and the reverse. With m_r small against F2's 0.211 step, each
  floor deposit overshoots its own item by about 0.2 and moves the others by about 0.2. Risk named: oscillation
  between items whose margins cross. Pre-written stop: if any item is still below m_r at epoch 40, the run is NOT
  SHOWN (no retune, no extension).

## 3. (A) Held read after continued teaching

- After the judged epoch 40, teach N = 40 more epochs (the same order rule, epochs 41-80), then read all 4 combos.
  PASS-HELD = still right on all 4 (argmax over all labels) and, under (B), every margin >= m_r.
- Honest scope: under either gate, once every item clears its floor nothing deposits on the reader, and row (b)
  stops at its own margin. So the check tests that NOTHING ELSE drifts under continued teaching (return rows, the
  pool fork, the feed), plus the dips seen in the feed-path run (6/16 went <= 0 on GG and recovered). It is not a
  test of retention under other problems' teaching (parts are planted and only read). That is a separate owed check
  before any retention claim.
- Also read at epoch 40 and 80: both parts' held digests unchanged (R-PARTS-HELD), and Q's carrier digest at 80
  equal to 40 when no deposit happened in 41-80 (a red for the "nothing else drifts" claim).

## 4. The run

- Fixture: the feed-path run's (should-fire planted, no answer marker), both starts judged.
- Arms on the same 8 fresh seeds: PRIMARY `label_1a_margin` with m_r per A+B; BESIDE `label_1a` (as built), so the
  margin change is read against the same seeds. 32 runs.
- Tiers per run: PATH SHOWN-HELD (right x4 with every margin >= m_r at 40 AND right x4 at 80, margins >= m_r under
  (B)); PATH SHOWN, NOT HELD (right at 40, not at 80); UNIT LEARNABLE, PATH NOT SHOWN; NOT SHOWN. Overall per arm =
  the weakest over 16.
- Beside: per run, the minimum margin over all four combos at 40 and at 80 and where it sits (GG / others); the GG
  margin trajectory; reader deposits per epoch (41-80 expected 0 once floors clear).
- Prediction (pre-data): (B) every run reaches margins >= m_r by epoch 40 and holds at 80; `label_1a` holds at 80
  (no deposits after its last error) with its thin margins unchanged.
- Order (B's 04:10Z ask): design -> A+B; build -> sha to A+B BEFORE any run; intents in their own commit; seeds
  claimed by G3 (board line via the coordinator); driver after the claim; one run.

## 5. Reds (intents in their own commit before the build's reds run)

- R-READER-MARGIN: right with margin < m_r -> one label step, +1 on the target only; right with margin >= m_r ->
  nothing; wrong -> as `label_1a`.
- R-READER-MARGIN-ONE-HELPER: static: the gate is the one `out_arm_d("1a", ...)` call; `label_1a` unchanged
  (R-READER-1A still passes).
- R-READER-MARGIN-DOOR: d7bb5efc refuses `label_1a_margin` and `m_r`; `m_r` only with that value, finite, > 0.
- R-NOTHING-DRIFTS: on a fixture where every item clears m_r, 10 further teaching epochs leave Q's carrier digest
  and both parts' held digests unchanged.

## 6. Not claimed

No composition claim (vote planted, parts presented in this process, delivery pinned). No live use; the owed
trial-path line and a retention check under other problems' teaching come before any.

## 7. r1: A+B CONFIRMED FOR BUILD after a debate round (relay 2026-12-07 04:13Z). Union, written before the build

- m_r: TWO arms on the same seeds, each judged alone. PRIMARY (iii) m_r = the largest change in any other item's
  margin from one +1 label step = lr x max over item pairs with DIFFERENT codes of phi_i . phi_j. Derivation
  (pre-data; probe on spent 50110, same script, the four end codes): phi_GG . phi_GG = 3.5208; phi_GG . phi_R =
  3.3818 for R in GR, RG, RR (GR, RG, RR share one code: the unit is silent on all three, same Q text); lr = 0.06;
  the reader's eligibility is a_plus x exp(-(t_post - t)/tau_plus) with a_plus 1.0 and tau_plus = tau = 8, so one
  step changes a drive on code j by lr x phi_i . phi_j exactly (no stack on Q's reader). m_r(iii) = 0.06 x 3.381797
  = 0.2029078. BESIDE (ii) m_r = 0.016 (2 x 0.008, the GG-vs-others difference per step; same probe). BESIDE
  `label_1a` (read-only baseline). 8 seeds x 2 starts x 3 arms = 48 runs.
- Prediction (B, pre-data): a step moves every item about 0.19-0.20 while separation grows about 0.008 per step,
  so (iii) may not clear by epoch 40. If not, the finding is "cosine 0.96 codes cannot give held composite answers
  at a margin that survives one step". Under (ii) many repairs are expected (B: "because of the reward drift"; see
  the CORRECTION below).
- CORRECTION from the code (d7bb5efc), against A+B's expectation: with `reader_teach` on, Q's reward-on-own-answer
  path does NOT run. `_effect_read_teach` takes the `reader_teach` branch INSTEAD of the producer branch: the
  producer is not called, `interact` is called only with the label (or not at all), and `reward` stays 0.0 (Q's
  port rows are all composite keyed rows credited by row (b), which does not read reward). So there is no reward
  drift on Q's reader under any `label_1a*` arm. Red R-REWARD-PATH-OFF pins it. Whether this changes B's (ii)
  prediction is A+B's to say; the prediction stays as written.
- R-NOTHING-DRIFTS covers the label step only; the epoch-80 read is its partner. Reported: the count of corrections
  (label steps) in epochs 41-80. Many corrections = "kept by repair", not "stable".
- Wording: only an arm that reaches its floors with few repairs may say "held"; only (iii) may say "held against one
  own step". N = 40. Every result carries "retention under other problems' teaching owed separately". No retune.
- Build sha goes to A+B BEFORE the run; G3 claims fresh seeds and sends the board line.

### 7.1 Added red intent

- R-REWARD-PATH-OFF: with `reader_teach` (either value) on a Q teach, the reader's producer is never called and
  `interact` never receives a float.

## 8. Build record (2026-12-07, G3)

- Code (posed_problem.py): READER_TEACH_MARGIN = "label_1a_margin"; factory key `m_r` (finite float > 0, only with
  that value; d7bb5efc refuses both by factory field set). `_reader_label_1a`: on the margin value a right answer
  counts as right only if the target's drive leads every other label's by m_r (learner drives, out term excluded);
  otherwise `counted` = -1 (never the target), so the one `out_arm_d("1a", ...)` call returns +1 and the existing
  label step runs (+1 on the target only, since the answer is the target). label_1a unchanged.
- Reds: tests/test_g10_feed_path.py 23 pass (13 feed-path + 10 margin: R-READER-MARGIN, one helper, 4 refusals,
  door, R-REWARD-PATH-OFF x2, R-NOTHING-DRIFTS). Put-back: with the margin test removed (counted = target),
  R-READER-MARGIN fails.
- Regression: 849 related pass; 3 routed failures as before.
- NOT RUN: the 48-run read waits for A+B on this sha (B, 04:10Z).
