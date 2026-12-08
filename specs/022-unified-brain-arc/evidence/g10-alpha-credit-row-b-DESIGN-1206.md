# Alpha route row (b): unit-own, two-sided credit on composite keyed rows (DESIGN r0, draft only, 2026-12-06)

A+B union, 22:12Z (via coordinator). It sits on the fixed port: eligibility row r1, 23e4154e, confirmed. Nothing
is built until A+B confirm this text. Live stays off.

Evidence:
- The learnability result (NOT SHOWN, 946ba9a5) and the why-look (f9b2362a).
- The positive control under the fix (6a75c45f). On a clean trace, S-high drifts ANTI-AND, x end
  [0.535, 0.584, 3.039, 2.990]. The third factor is the READ's RPE, the read answers GREET, so the trials that
  deliver a GREET row are rewarded.
- S-low never fires and never learns.

## 1. The rule (1a's form, at the unit)

For a composite teach with taught label y, and Q's target unit u:

- **Should fire** (credit is the unit's own; never wiring, never the read):
  - `should(u, y) = u.out[y] > 0`, the unit's own out-weight toward the taught label.
  - The unit's out row is its vote; its sign is fixed by Dale and its learning (or its plant).
  - A unit whose out[y] is 0 has no opinion, so no return-row credit flows to it (stated, not hidden).
- **Fired** (margin-gated, so the rule pushes into the polytope's interior):
  - `fired_m` = the unit's peak drive in its window is >= theta + m.
  - `silent_m` = the peak drive is <= theta - m.
  - m = 0.031 is the polytope's own margin (INTENTS r2 section 3). It is not a new constant.
  - Inside the band (theta - m, theta + m), BOTH halves count as an error toward the side the unit should be on.
- **Error-gated, two-sided** (1a: credit only when the unit is wrong):
  - DEPRESS: the unit fired (not silent_m) and should not.
    - delta_k = -lr x e_k on each eligible delivered row k.
    - e_k is this event's causal eligibility (pre in this event, post = the unit's crossing).
    - If the unit reached theta - m but did not cross, the post side is the reference time below.
  - POTENTIATE: the unit did not fire_m and should.
    - delta_k = +lr x e_k, with e_k = a_plus x exp(-(t_ref - pre_k) / tau_plus) for each row k delivered in this
      event.
    - **Post side when there is no spike:** t_ref = start + the step of the unit's PEAK DRIVE in its window,
      ties to the earliest step. This is the moment the unit came closest; it is computed from the same
      `_drive` the crossing uses.
    - Q1 for A+B: peak-drive step (r0) or window end.
  - Correct (fired_m and should, or silent_m and should not): no change.
- Magnitude: lr, a_plus and tau_plus come from the port rule (existing). The read's RPE no longer reaches keyed
  rows.
- The readout neurons' own deposit and the parts are unchanged.
- Rows not delivered in the event get nothing: the trace is per event (eligibility row).

Why this answers both failures:
- S-low: GG at 0.40 is silent, and should fires (out[GOAL] > 0 on the AND unit), so the GOAL rows potentiate
  from the pre trace until GG fires with margin.
- S-high: GR, RG and RR fire, should not, and get depressed on the rows they delivered, which are the GREET rows
  and the single GOAL row. GG, when silent, potentiates.
- The fixed point is the polytope's interior, by the margin gate.
- Prediction, recorded now: both starts enter the polytope within E = 40 on most seeds. A start that oscillates
  across the band edge shows as "inside at 40 but not stable": reported, not tuned.

## 2. One source (P2)

- The rule is drafted in S1 1a's form (error-gated deposit, the selection row, PR 28).
- The final rule on return rows FOLLOWS S1's pick:
  - S1 adopts 1a: this row stands as written.
  - S1 adopts 1b, or neither arm moves: the row RETURNS to A+B before any build.
- No second error-gating mechanism is added. The code is one helper shared with S1's 1a deposit, if S1 adopts 1a.
  Otherwise this row is re-drafted.

## 3. (a) Guard line only: a w_max band on composite keyed rows

- The ratchet clip `|w_new| <= max(w_max, |w_old|)` after Dale's sign, the grown-output band's rule (PR 52),
  applies to composite keyed rows. w_max comes from `label_band(Q's learner)`. If that is None (no stack
  consolidation), the guard is OFF and every result says "keyed rows unbounded (no band)".
- The guard is scale safety, not learning.
- Prediction recorded: (a) alone, on today's read-RPE rule, fails. The anti-AND drift stays and is only capped at
  w_max.

## 4. Scope line

- r0 recommends COMPOSITE KEYED ROWS ONLY.
  - Non-composite return rows keep R-STDP x read RPE on the fixed port.
  - Reason: rung C needs only keyed rows. Changing all return rows moves every posed problem's learning and needs
    its own retention check on solved held reads.
- If A+B pick ALL return rows instead, the row adds:
  - a retention read (every solved fixture's held reads before vs after);
  - a pin scan as in the eligibility row, section 5;
  - for non-composite rows, should(u, y) uses the same out-weight rule.
- Q2 for A+B: the scope.

## 5. Marker, replay, door

- The rule is selected by a composite factory field `"credit": "unit_error_v1"`. It is present only on composite
  actors and set by the door at a live composite bind.
- Replay recomputes through the same effect body. A composite actor without the field keeps the RPE rule and is
  byte-equal.
- Older builds refuse the field by the exact factory field set (R-CREDIT-DOOR).

## 6. Reds (intents are committed on their own before the build)

1. R-CREDIT-OWN: the third factor ignores the read. Planted readout answer right vs wrong with the same unit
   outcome gives identical keyed-row deltas.
2. R-CREDIT-SIGN: should() comes from u.out[y] only. Planted wiring changes (row sources and signs) leave it
   unchanged; flipping out[y] flips the half.
3. R-DEPRESS: the unit fires and should not, so the delivered rows depress and others are untouched.
4. R-POTENTIATE: the unit is silent and should fire, so the delivered rows potentiate from the pre trace at the
   peak-drive step. Silent and should-not: no change.
5. R-MARGIN: a peak inside (theta - m, theta + m) counts as an error on both sides.
6. R-CORRECT-NO-CHANGE.
7. R-GUARD (a): with a band, no keyed row exceeds max(w_max, its start). Without one, the result is labelled.
8. Put-back: without the field, keyed rows follow the RPE rule (byte-equal to 23e4154e on a composite fixture).
9. R-CREDIT-DOOR (git show).
10. R-START-FAILS (re-run amendment): neither start already passes the polytope under the new rule's fixture (the
    8f2305e6 red, re-asserted at the amendment's fixture).

## 7. The re-run (a dated amendment to the INTENTS, after this row is built and confirmed)

- Fresh board seeds (8), the same two starts (S-high 0.80, S-low 0.40), the same 4D polytope and verdict table.
- E = 40, and the parts are planted as before.
- Fixture change, pre-data and disclosed: unit 40 gets out[GOAL] = +1.0 and every other out = 0.0, its AND vote.
  It was all 0 in r2, which would leave should() empty.
- Q3 for A+B: the planted vote vs the unit's own learned out. A learned out needs the readout's deposit on grown
  outputs and is the selection row's business, so r0 plants it.
- Read once. Spent seeds stay spent. Live stays off.

## 8. Scale

- Per teach, the cost is O(delivered rows) plus one peak-drive scan of the target unit's window (12 steps). That
  is the same order as today.
- No new state: should() is read from the unit row, and peak drive is recomputed from this event's afferents.

## 9. r1: A+B CONFIRMED FOR BUILD (22:15Z, union). Folds (own commit, before the reds run)

- Q1: t_ref = the PEAK-DRIVE step, ties to the EARLIEST peak step. Red R-TREF-TIE. With no arrival in the event
  on a row, that row's e is 0 (no pre >= start, so nothing pairs). This is stated here and has its own red,
  R-NO-ARRIVAL-ZERO.
- Q2: COMPOSITE KEYED ROWS ONLY. DATED OWED LINE (2026-12-06): bare (non-composite) return rows keep the read-RPE
  credit fault. There is NO live use of bare return-row learning until its own row lands, with a retention read
  and a pin scan.
- Q3: the vote is PLANTED for the re-run.
  - Every result is labelled "output map planted": given the unit's GOAL vote, return rows learn the AND.
  - It is a component check, never "composition learned". The vote is disclosed.
  - OWED before any composition claim: a learned-out arm with its own short design (start rule, deadlock check), as
    a named report-only cell.
- ORDER (B): build now. The RE-RUN WAITS for S1's reading, and the rule used follows S1's pick (P2). Re-run seeds
  are claimed only after S1 is read.
- lr is the existing port rule dict's `lr` (taken from the reader's neurons at bind, posed_problem port rule;
  RSTDP default r_stdp.LR = 0.1). It is cited, not tuned. a_plus and tau_plus come from the same dict.
- Red R-NO-RPE: the read RPE never reaches keyed rows by any path, including `reward_deltas`. Keyed-row deltas are
  identical for reward +5, 0 and -5.

Build choices (G3, disclosed):
- `posed_problem.COMPOSITE_MARGIN = 0.031`. A red pins it equal to `composite_polytope_misses`' default m.
- The marker is the composite factory field `"credit": "unit_error_v1"`, added by the live door at a composite
  bind. It is refused on a non-composite factory.
- The actor computes, per target unit: should = out[y] > 0, where y is the taught label's index in the factory
  labels; the peak drive and earliest peak step over 1..window, from the same `_drive`, ranks and afferents as the
  crossing (last turn of the event). It passes them to `GrownReturnPort.apply(unit_credit=...)` with the keyed
  row indices, m, and the band.
- (a) guard: band = `label_band(Q's learner)`, applied to keyed rows as the ratchet `clip_to_sign(band=,
  prior=)`. None means the guard is off; results say "keyed rows unbounded (no band)".
- Non-keyed rows on a composite actor keep the RPE rule. Reads (learn off) change nothing.

## 10. Build record (2026-12-06, G3)

- Code: `GrownReturnPort.apply(unit_credit=)` + `_credited` (grown_code.py); `PosedActor._unit_credit`, factory key
  `"credit"`, `COMPOSITE_CREDIT`, `COMPOSITE_MARGIN` (posed_problem.py); live door adds `"credit"` at a composite
  bind in `Brain._g9_trace_marker` (brain.py). Credit needs the per-event trace (refused otherwise).
- Reds: tests/test_alpha_credit_row_b.py, 14: margin == polytope default; R-NO-RPE (reward +5 / 0 / -5 identical,
  reward_deltas included); DEPRESS; POTENTIATE; MARGIN (inside the band = no change); CORRECT; R-NO-ARRIVAL-ZERO;
  GUARD (ratchet at band, None = off) with put-back; credit refused without per_event; marker composite-only;
  R-CREDIT-SIGN with R-TREF-TIE (earliest peak step); R-CREDIT-DOOR (older build 1fe0fd7e refuses the field).
- Regression: 752 related tests pass; 3 fail, all failing at HEAD before this build (test_import_direction allowlist,
  test_fcc_e5 h5py, test_g9live_live_home ledger; owners named in the eligibility design sec 13).
- NOT run: the learnability re-run. It waits for S1's reading; seeds are claimed only after that. Results will be
  labelled "output map planted" (component check, never "composition learned"). A result with the guard off
  (label_band None) also carries "guard OFF" beside it (B 22:29Z).
- DATED LINE (2026-12-06, B 22:29Z): the bare (non-composite) return rows' read-RPE credit fault stays OWED. This
  row does not fix it; no live use of bare return-row learning until its own row lands.
- Routed reds kept listed (A+B 22:29Z): test_import_direction allowlist, test_fcc_e5 (h5py), test_g9live_live_home
  ledger. All three fail at HEAD before this row.
- Dev control on spent seed 50110 (A 22:29Z, report only): g10-alpha-rowb-control-50110/READING.md.
- Owed (unchanged): learned-out arm design; bare return rows' own row; owed lines (a) on-demand fill and (b)
  composite teaching through the trial path; Windows GOLDEN.

## 11. Dated amendment (2026-12-07 00:19Z, A+B ruling after S1 was read and signed)

- S1 was read and signed by A+B: NO MOVEMENT SHOWN for both arms, at a control floor (0/64 solved in every arm).
- Section 2's rule ("neither arm moves: the row RETURNS to A+B") was applied: the row went back to A+B, and both
  ruled that row (b) KEEPS ITS OWN RULE (`"credit":"unit_error_v1"`, sections 1 and 9 as built at 5786bdc9).
- Correction of section 2: the P2 tie to S1 was the shared helper only (one error-gating mechanism, no second
  one). S1's null does not touch row (b). Row (b)'s support is its own control (g10-alpha-rowb-control-50110,
  c8f320e1), not S1.
- The re-run may go ahead under the frozen intents (g10-alpha-learnability-RERUN-INTENTS-1206.md, c625bae5 +
  amendments d262a335). Seeds: 8 fresh from the board (claim by the coordinator; board line copied into the
  intents). Driver edits come after the claim.
