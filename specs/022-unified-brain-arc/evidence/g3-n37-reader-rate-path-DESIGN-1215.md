# N37.0 setting path: the 2b rate reaches the posed actor's reader learner (G3 row, design r0, 2026-12-15)

Asked by G10 (prereg sec 26 N37.0, docs PR 92 436ab5998): the one writable 2b setting, `readout.learning_rate`,
reaches only the CHAT learner (`Brain.adopt_harness_settings`, brain.py:5120). Under N37.1 the examinee is the
posed actor, whose reader learner is built by `OwnedPartDReader` (`cells._learner(labels, PD_H, seed)`, the
constructor's default rate) and whose `m_r` is pinned at bind: `factory["m_r"] == reader_d1(reader.learner)`
(posed_problem.py:2205-2208; `reader_d1 = lr x |phi|^2`). Until a path exists, with a red, the cap4d stream is
BLOCKED. Nothing here is a measurement. No edit to plasticity_rule_stack.py, no brainstem file.

## 1. Rule
1. **One bind-time field.** A posed bind factory may carry `reader_lr` (finite float > 0). `PosedActor.__init__`
   sets the reader learner's rate and every reader neuron's rate to it right after the `OwnedPartDReader` is
   built and BEFORE the `m_r` check, so `m_r == reader_d1(learner)` is judged at the bound rate. Absent: no change
   (every existing bind and journal row is byte-identical in behaviour).
2. **One source, never a hand value.** Only the Brain's door writes `reader_lr`, on a NEW bind in live mode
   (`_g9_trace_marker`'s stamping site, brain.py:~8375: "journal replay never passes here"): when this boot's
   harness settings (`self._harness_settings`) carry `readout.learning_rate`, the door stamps that value. A
   caller-supplied `reader_lr` is REFUSED unless it equals the stamped value (READER_LR_SOURCE); a `reader_lr`
   with no harness rate on this boot is REFUSED. Replay reads the journaled factory as written.
3. **`m_r` is reconciled, not relaxed.** The caller still supplies `m_r` (the factory row, as today) and it must
   equal `reader_d1` at the bound rate; a helper `bound_m_r(labels, seed, reader_lr)` gives the value. The pin
   at posed_problem.py:2205 is unchanged in text and stays exact.
4. **One-way per actor.** A bound actor is never re-rated: a later setting change reaches only actors bound
   after it (its `m_r` pin is part of the bind). On the G10 path every sitting binds a fresh id on its own copy
   ((m) point 7, N37.7), so each sitting's examinee is bound under the setting in force for that sitting. On a
   carried home (TRAIN) actors bound under an earlier rate keep it: disclosed in every report that reads them.
5. **Restore.** The bind factory is journaled with `reader_lr`; replay and fresh-process restore rebuild the actor
   at that rate before its saved learner state loads (which itself carries `lr`): both must agree, else
   READER_LR_RESTORE refusal.
6. **Live home.** `adopt_harness_settings` already refuses the live home, so no live bind is ever stamped; the
   field has no live caller (dormant, P3 disposition: trigger = first G10 cap4d sitting; expires 2026-12-31).
7. **Scope.** Only `readout.learning_rate` (the only 2b setting; `growth.batch_size` stays off the menu). A new 2b
   setting needs its own path row; a red pins the 2b menu to this one name so a new setting cannot pass silently.

## 2. Reds (intents before the build)
- R0 absent `reader_lr`: reader rate == constructor default; `m_r` and every pinned posed red unchanged.
- R1 harness rate 0.37 on a scratch home: a new bind is stamped `reader_lr` 0.37; reader learner lr and every
  neuron lr == 0.37; the bind's `m_r` must equal `bound_m_r(..., 0.37)` (the default-rate m_r refuses).
- R2 caller `reader_lr` != harness rate refused; `reader_lr` without a harness rate refused.
- R3 replay and fresh-process restore of a stamped actor: rate and m_r equal; a saved learner lr that disagrees
  with the factory refuses (READER_LR_RESTORE).
- R4 a bound actor keeps its rate after the setting changes at a later boot; an actor bound after takes the new.
- R5 the chat learner's path is byte-identical (adopt_harness_settings untouched).
- R6 the 2b menu (g10_arms) names exactly `readout.learning_rate`; a second name reds here.

## 3. Questions for the lenses
- Q1: stamp at the door (one source) vs `bind_engine` passing it (two callers)? Recommended: the door.
- Q2: refuse vs ignore a caller-supplied equal `reader_lr`? Recommended: accept only if equal.
- Q3: is "a carried actor keeps its bind rate" acceptable for N37, or must TRAIN actors be re-rated (which would
  break the one-way m_r pin and needs its own amendment)? Recommended: keep, disclose.

## r1: lens round 1 (A and B, Opus subagents, 2026-12-15, both CONFIRM WITH CHANGES) folded. Rules where r0 differs.
- F1 (A1, B6). The stamp is UNCONDITIONAL on every live bind, beside the READER_RULE checks in `_g9_trace_marker`
  (not inside the `"trace" not in f` branch), and the value returned carries it. `float(rate)` is stamped and
  compared (as adopt coerces). `posed_source`'s exact factory field set gains `reader_lr` (float, finite, > 0): a
  one-way door, older builds refuse the row. R1 gains a caller factory that already carries `trace`.
- F2 (A3, B8). **What the lever is on the posed reader (stated plainly, sent to G10).** Under label_margin_v1 and
  pa1_band_v1 the label deposit is `_deposit(y, code, tau/lr)` scaled by lr inside the neuron, so lr CANCELS in the
  step; the rate acts only through `m_r = lr x |phi|^2`: the margin floor, hence the loss and the loss-limited step
  `tau = min(C, loss / (2|phi|^2))`, whose band cap C does not depend on lr (above some rate the step saturates at
  C). On readers without a gated rule, and on answer/out_v1 actors' grown-unit out deposits (`_out_deposit`), lr
  scales the step directly. So "readout.learning_rate" means a different thing on the posed examinee than on the
  chat learner; 2b's range (0.01-0.41) and LIVENESS E6.4 were set for the chat learner's meaning. G10 decides what
  N37 reads of it. Behaviour red R7: the same served teach at two rates leaves different reader weights (gated
  rule: different margin floor), and at a rate above saturation equal steps (reported, not a bar).
- F3 (A2). **Per-sitting witness.** The examinee's bound `reader_lr` is a field on every sitting receipt the (m)
  examinee writes (`examinee_reader_lr`; absent rate -> None). The comparison with the values in force (refuse or
  VOID the seed when they differ, or when it is absent while RATE is set) is G10's binder check (`_sit`), owed to
  the G10 lane (PR 100) with this row; until it exists N37.8 is not met.
- F4 (A6, B3). **Every 2b setting reaches something or refuses.** At the stamp, a harness setting other than
  `readout.learning_rate` (chooser values `selfbuild.*` excepted) refuses the posed bind (SETTING_UNREACHED): a
  setting in force that reaches no posed learner cannot pass silently. The chat path (adopt) is untouched (R5).
- F5 (A4, B1). tests/test_g10_read_sites.py's static rate red (a G10 DECIDED red) gains posed_problem.py with its
  reason, pinned to ONE site (`PosedActor.__init__`, under `reader_lr`); the field-assignment red is unchanged (the
  stamp reads `_harness_settings`, never assigns it). This and 2b's text ("nothing adapts a label neuron's rate";
  "never saved") need G10's dated line: asked through the coordinator. dormancy_gate.py:1279-1281 and brain.py:779
  ("no consumer but adopt") are updated to name the stamp (B2).
- F6 (A5, B5). Re-pose: `bind_engine` compares the restored factory with `==` and never passes the door, so a
  carried actor re-posed after a rate change keeps its OLD rate and must echo it; passing the current rate gives
  G9_ENGINE_CONFIG_DRIFT. R4 tests exactly this path.
- F7 (B4). `bound_m_r(labels, seed, reader_lr)` takes the rate from the Brain's stamped value (accessor
  `Brain.posed_reader_lr()` = float of the harness rate or None), never a constant. Red: a caller using the
  constructor's rate under a harness rate is refused on m_r.
- F8 (B9). READER_LR_RESTORE: one helper after `reader.load_state_dict` in `PosedActor.restore` compares the
  factory's `reader_lr` (when present) with the learner's and every neuron's lr. (In-process copies are equal by
  construction.) `PosedActor.__init__` sets `learner._syn_delta = None` with the rate (A7, B7).
- F9 (A8). P3 disposition aligned with 2b: dormant until the first cap4d sitting; ends with G10's result.
- F10 (A9). "Byte-identical" holds when no harness rate is set; on a harness-booted throwaway home every new bind
  is stamped.
- Q3 (A). Keep and disclose, with: every row records the bound rate (F3); reads that RE-TEACH a carried actor after
  a rate change (TRAIN retention guard, sleep replay/consolidate of carried posed actors, LIVENESS or a positive
  control that moves the rate on a carried home) are labelled "carried actors at bind rate"; CARRIED vs AMNESIC
  and TRANSPLANT contrasts disclose mixed bind rates on carried homes; no sentence credits carried TRAIN growth to
  "the setting in force". The chat learner is re-rated every boot; the posed reader never is.
- Not here (B10): the N37.1 posed examinee itself is (m)'s build; it binds after `apply_settings`.
- F2 CORRECTION (author, checked in code before the reds, 2026-12-15): lr cancels only under **pa1_band_v1**
  (`_pa1_step`, posed_problem.py ~2773: deposits tau / lr, |phi|^2 = D1 / lr). Under **label_margin_v1**
  (`_reader_label_1a`) a wrong or thin answer runs `learner.interact`, the learner's own lr-scaled step, so there
  the rate scales the step AND sets the m_r floor. Pins: tests/test_g3_n37_reader_rate.py.

## As built (reds 7a5bdcad1, build 83c3cc321) and the as-built lens round (A and B, CONFIRM WITH CHANGES), folded
- A1/B1: SETTING_UNREACHED now runs whenever harness settings exist (a non-rate setting alone refused the bind
  silently before). Red added.
- A4/B2: `set_reader_rate` callers pinned to `PosedActor.__init__` and `bound_m_r` (AST red); the static rate red
  pins its `.lr =` lines inside the helper. `setattr(n, "lr", ...)` is outside the regex (known limit).
- B4/A5: READER_LR_RESTORE red runs through `PosedActor.restore` (green at its intents commit: the wiring was
  built; the earlier red called the helper only). One way only: a carrier without `reader_lr` is not checked
  against the constructor's rate; gated binds are caught by the m_r pin, ungated ones need a tampered carrier.
- A2/B3 F6 STRUCK as a tested claim: no red runs `bind_engine`'s re-pose of a carried actor (the engine
  taught-binding fixture fails pre-existing at 248df83f4). Both lenses read the mechanism from code
  (growth_loop.py `==` on the restored factory, no door): a re-pose must echo the old `reader_lr`; the current
  rate gives G9_ENGINE_CONFIG_DRIFT. Red OWED once that fixture is fixed.
- A3: R6 (a 2b menu pin) is replaced by F4's runtime refusal (SETTING_UNREACHED), now unconditional.
- A6: R7 shows different weights at two rates through `MarginTeacher` (label_margin_v1's `interact` step scales
  with lr, so this does not isolate the m_r floor); pa1's "lr only through m_r" is a source pin only; the
  saturation report is NOT produced. B8: a bind made before `adopt` in the same boot is unstamped.
- F3 witness (`examinee_reader_lr`) is (m)'s build; G10's `_sit` check is G10's. N37.8 stays unmet until both.

## N38 witness and the N38.7 ruling at 7b5b31280 (2026-12-15; lenses A and B, both CONFIRM WITH CHANGES)
- Built: reds 3f93a2c8e, build 7b5b31280. `posed_problem.bound_reader_lr(actor)` returns the factory's stamped
  `reader_lr` itself (never recomputed, reads no settings; None when the bind carried none) and refuses
  READER_LR_WITNESS when the learner or any label neuron no longer holds it. `engine_generation.reader_witness(actor)`
  = `{"examinee_reader_lr": that}`. Both lenses ran G10's `check_reader_rate` (0298979cc) on its JSON output: 0.1+0.2
  passes exactly, None without a rate passes, None on a `cap4d` id refuses. Mutants (return learner.lr, check one
  neuron, recompute from m_r, constructor rate when unbound) fail the reds.
- Facts at 7b5b31280: (iv) BUILT; (v) BUILT (stamp journaled with the factory, replay re-enters `__init__`,
  restore checked; no path re-rates a bound actor); (iii) NOT BUILT AS WORDED: the helper has no caller, and
  `examinee_session` still answers through the chat learner with no witness field. The writer, and a red that every
  receipt carries the key (None included) and that it comes from the answering actor, are (m)'s. Fails closed until
  then (G10 voids a `cap4d` receipt without the key). The 7b5b31280 subject's "writes" means "returns".
- RULING (A and B): the path (door stamp, `bound_m_r`, READER_LR_RESTORE, one-way per actor) MEETS N37.0 and the
  `m_r` reconciliation WITH CONDITIONS: (a) the F6 re-pose red once its fixture is fixed; (b) (m)'s pose builds m_r
  with `bound_m_r(labels, seed, brain.posed_reader_lr())` (no production caller yet; a mismatch refuses) and a
  per-arm parity red (`bound_m_r` builds `cells._learner`, not the actor's own reader) before use; (c) (m) states
  which actor a receipt witnesses and whether each sitting binds fresh: a carried actor bound at an older rate, or
  a bind made before `adopt` in the same boot, gives a witness unequal to the rate in force and G10 VOIDs the seed
  (fail-safe; N38 should say this VOID is by design, so carried `cap4d` sittings cannot run after a rate change);
  (d) N38.6's G10-side red covers a sitting that binds nothing under an off-menu setting (G3 refuses at bind only).
- LOW, disclosed: `posed_reader_lr` floats a bool (G10's settings validation must refuse it upstream); N38.5's
  "one site" = one helper with two callers (`__init__`, `bound_m_r`'s throwaway learner); the read-sites comment no
  longer says PENDING (this commit); 83c3cc321's "reaches the posed reader" holds for binds after `adopt` only.
