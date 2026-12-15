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
