# Band-keyed growth stop: DESIGN r0 (2026-12-06, G3 thread; for reviewers A+B)

Owner: G3 runners thread, PR 23. Asked by: G10 rung C (PR 28 3c6c19d7 / 17317c20, A+B confirmed), section 2a and
section 8 item 6a ("the loop's decision rule on band_margin"), order step 1. Owner goal (Luan, 2026-12-06 19:18Z):
pick existing neuron sets first; grow only when the existing ones cannot solve the problem. Code read at PR 23
327fcfae. Status: UNCERTIFIED design, nothing built.

## 0. What the code does today

- `GrowthLoop.run` (growth/growth_loop.py ~856-884): each pass reads `kind = learner.diagnose()`. DATA ends the run
  (CONTRADICTORY). A kind in `GROWTH_KINDS = ("CAPACITY", "STATE", "STATE+CAPACITY")` grows (budget permitting).
  Any other kind (SEPARABLE, UNRESOLVED) attempts without growth, and after `A_MAX` idle passes ends the run
  LEARNING_RULE_DEFICIT (SEPARABLE) or UNRESOLVED.
- SEPARABLE here is the BOX certificate: `grown_separator` with grown outputs free up to the 1e4 LP box. N-A/N-B
  found the box separator in contact with the box on 29 of 42 lift runs, i.e. a separator the learner cannot reach;
  the loop stopped there and solved 2 of 42.
- `band_margin` (built on PR 23, row (b), A+B confirmed) is a separate report-only LP in `grown_separator`: inputs
  and grown outputs bounded by w_max, free margin. Its log carries `margin`, `normalised`, `separable`
  (margin >= floor and the accepted read is all right), `usable` (False on NO BAND, a stack/accessor w_max mismatch,
  a fixed over-band output that fires, or a BINDING box contact on the label cone), and `label`.
- The band exists only on a stacked learner: `grown_code.label_band` returns the stack consolidation's `_w_max`, else
  None, and `band_margin` then reads `{"why": "NO BAND"}`. Branch 4 (no grown units: frozen-only
  `separating_witness`) and the posed bound path (`diagnose_posed`, Part D) compute no band read at all.
- No loop adapter passes `band_margin=True` today (ArmLearner.diagnose, CanonicalGrowthAdapter.diagnose).

## 1. The rule (opt-in; default unchanged)

`GrowthLoop(..., stop_rule="box" | "band")`, default `"box"` = today's rule, byte for byte. With `"band"`, the loop
asks the adapter for the band read (section 2) and maps each pass's certificate to a BAND KIND:

| certificate (box) | band read | band kind | loop action |
|---|---|---|---|
| DATA | - | DATA | CONTRADICTORY (unchanged) |
| CAPACITY / STATE / STATE+CAPACITY | - | unchanged | grow (a box CAPACITY implies CAPACITY in band) |
| SEPARABLE | usable, `separable` True | SEPARABLE_IN_BAND | no growth: attempts; after A_MAX, LEARNING_RULE_DEFICIT (as today) |
| SEPARABLE | usable, `separable` False | CAPACITY_IN_BAND | grow (added to the growth kinds for this rule only) |
| SEPARABLE | absent or not usable | BAND_UNREAD | no growth licensed; after A_MAX, UNRESOLVED with reason "band not read: <why>" |
| UNRESOLVED | - | UNRESOLVED | unchanged |

- SEPARABLE_IN_BAND is the "a selection from existing units suffices" read of rung C 2a; CAPACITY_IN_BAND is
  "existing units cannot". The loop's selection then rests on the readout learning the selection (rung C's next row);
  this row changes only WHEN the loop grows.
- BAND_UNREAD is fail-closed (no growth, no SEPARABLE claim): falling back to the box read is exactly the N-B failure.
  Losing option, for A+B (Q1): fall back to the box rule with the row marked.
- Every diagnosis row the loop already writes gains `stop_rule` and `band_kind`, plus the band log's `margin`,
  `normalised`, `usable`, `why`. The terminal row's `reason` names the band kind. The default rule writes neither
  field (byte identity).
- A learner already over band (`label` = BAND_OVER_LEARNER) is usable; its read is labelled as today and the row says
  so (Q3).

## 2. Where the band read comes from

- `capacity_certificate.diagnose(..., band_margin=True)` already returns it in `log["band_margin"]` on the grown
  segment path. Adapters gain one keyword, `diagnose(band_margin=False)`, passed through: ArmLearner and
  CanonicalGrowthAdapter's unbound path. `GrowthLoop` calls `diagnose(band_margin=True)` only under `"band"`; an
  adapter without the keyword is refused at loop construction under `"band"` (never silently box).
- Not covered (they read BAND_UNREAD, so no growth on a box SEPARABLE): branch 4 (no grown units) and the posed
  bound path (`diagnose_posed`). A fresh learner on a rung C target reads CAPACITY (proof 1), so branch 4 is not on
  rung C's path; the posed path is owed its own band read before any posed use of this rule (owed line).
- Learners without a stack have NO BAND, so under `"band"` they never stop on a box SEPARABLE and never grow on it
  either (BAND_UNREAD). Q2 for A+B: does rung C's learner carry the stack? If not, the stack-OFF w_max needs its own
  row (one constant, R-BAND-ONE-CONSTANT applies), and this rule waits for it.

## 3. Reds (with the build)

- R-STOP-BOX-IDENTICAL: default `"box"`: every existing loop fixture's ledger rows byte-identical (no new field).
- R-STOP-BAND-GROWS: planted learner, box SEPARABLE with band `separable` False and usable -> one admission.
- R-STOP-BAND-HOLDS: band `separable` True -> zero admissions; after A_MAX, LEARNING_RULE_DEFICIT.
- R-STOP-UNREAD: NO BAND, binding box contact, over-band fixed output -> no admission, UNRESOLVED, reason names why.
- R-STOP-ADAPTER: `"band"` with an adapter lacking the keyword is refused at construction.
- R-STOP-ROW: every diagnosis row under `"band"` carries `stop_rule`, `band_kind` and the band fields.
- Census: no other loop decision reads `band_margin` (static scan of growth_loop.py and the adapters).

## 4. Cost and scale

One extra LP per SEPARABLE diagnosis (two more when the label cone touches the box: the 10x re-solve and the
labels-held bound), the same size as the certificate's own LP. CAPACITY reads add nothing. No per-unit cost beyond
the certificate's.

## 5. Order, merge and P3

- Order (rung C section 9): (1) this row, built on PR 23 after A+B confirm; (2) the band build merged into the G10
  stack (PR 23 -> the G10 branch: which branch and who merges is the coordinator's routing).
- P3: `stop_rule` is an opt-in switch with a dated expiry 2026-12-31 (re-panelled then: adopt as default, or delete).
- Live: no live loop runs `"band"` without Luan's yes.

## 6. Not in this row

- The selection-learning step (rung C section 9 item 3). The w_max value. Turning `out_band` on. The posed-path band
  read. Any change to the box certificate itself.
- With `out_band` OFF a learner can still learn outputs above w_max, so a CAPACITY_IN_BAND read means "no separator
  inside the band", not "no separator the rule could ever reach". Growing there is the rung C rule as written
  (disclosed, not argued away).

## 7. Questions for A+B

1. BAND_UNREAD: fail-closed (no growth; recommended) or box fallback, marked?
2. Stack: is rung C's learner stacked? If not, a stack-OFF w_max row comes first.
3. Over-band learners (BAND_OVER_LEARNER): usable for the stop (recommended, labelled), or BAND_UNREAD?

## 8. A+B confirmation and build (2026-12-06)

A+B CONFIRMED r0 for build (relay 19:26Z). Union of conditions, all built:
- Q1 fail-closed: BAND_UNREAD licenses no growth and ends UNRESOLVED with reason "band not read: <why>"; the running
  BAND_UNREAD count rides on every attempt and state row (A).
- Q2: rung C's learner is stacked (w_max 4.0 on every N-A/N-B row); no stack-OFF w_max row. Under "band" a stack-OFF
  learner is REFUSED at construction ("band stop needs a band"; A's form, the coordinator's pick, either reviewer may
  object). diagnose_posed and branch 4 stay owed.
- Q3: usable, labelled "band read on an over-band learner"; `over_band_current` reported per read (B).
- Pairing (B, A's same point): `stop_rule="band"` requires the population's `out_band` ON (read from the learner's
  `_g9_context["out_band"]`, the key the deposit side reads), and a bound-ON learner requires "band"; both mismatches
  refused at construction.

Build (growth_loop.py, growth_campaign.py): `GrowthLoop(stop_rule=)`, `_check_stop_rule`, `_diagnose`, `_band_row`;
`record_attempt(**report)` (fields no fold reads, written only under "band"); `diagnose(band_margin=False)` on
ArmLearner and CanonicalGrowthAdapter (unbound path; the bound posed path computes no band read). Reds:
tests/test_band_keyed_stop.py (16): box rows equal to the 280da1fa module loaded from git, grows / holds / unread
(x3, count rises), row fields, pass-through kinds, five construction refusals, census of band_margin readers,
ArmLearner pass-through, P3 expiry. Ran: that file + test_growth_loop, test_growth_campaign, test_grown_output_band,
test_canonical_adapter_problems/ready (189 pass, parallel), growth_loop self-check, ruff. Not run: pool-marked tests,
the full battery, any band-stop run on a real learner (rung C's own plan).
- Folds (A+B CONFIRMED the build b03ebb34, two lows, relay 19:33Z): (A) under "band" the bound posed path is refused
  at construction ("band read not built on this path") until its band read exists; (B) the stop/out_band pairing is
  re-checked at every pass AND right before every admission (`_grow`), so a population switched ON after construction
  is refused before its first admission. Reds: test_band_stop_refuses_the_bound_posed_path,
  test_pairing_is_rechecked_at_every_pass (box loop, population switched ON during the first pass: refused, zero
  admitted). 191 pass in the same groups.

- 2026-12-06 (A+B 20:07Z), correction to section 4: the labels-held re-solve is deleted (`margin_labels_held`,
  row (ii) 4c23eca5), so a box contact costs ONE more LP (the 10x re-solve), not two.

- 2026-12-31 (A+B): RETIRED with the `out_band` switch it was paired with (each refused to run without the other). No run used it
  but G10 S1. `GrowthLoop` has no `stop_rule` argument any more. Code that still has it: main 1124af875.
