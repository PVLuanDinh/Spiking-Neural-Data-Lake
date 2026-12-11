# Owed row: copy-invariant fixture plant, and a guard red on a composite that computes (r0)

Date: 2026-12-10. Owner: G3 runners thread (PR 23). Status: DESIGN r0, nothing built. Test code only
(tests/), no src/ change, no reach-pinned function edited, no seed spent.

Source of the debt: posed-sleep-install-DESIGN-1207.md sec 15, A (2): "owed row, a copy-invariant
fixture plant. Until it lands, every guard result on this fixture carries the label 'fixture plants by
live identity'", and A's confirm (00:26Z Dec 8): the row also covers "a composite whose unit actually
reads", so the guard is shown once on a computing composite. The counted re-cut (50190-50197) carried
the label in full (GUARD_LABEL in tests/unit_source_recut.py).

## 1. What is wrong today (read from the code)

- The alpha fixtures (tests/alpha_retention_port.py `_instrumented.planted`, tests/unit_source_recut.py
  `respond`, tests/alpha_retention_forced.py) patch `SpikingInteractionLearner.respond` and return the
  planted label when `self is brain._g9_actors[pid].reader.learner`: the plant is keyed on the LIVE
  learner object.
- A codec copy (`Brain._g9_copy_slice`, `PosedActor.restore` of a deep-copied state) has a new learner,
  so it reads xor's real answer. The re-cut driver patched one copy path (`admitted_onto`, by a side list
  of staged learners); `_g9_copy_slice` and a fresh-process restore are not covered. That is why attempt
  2's GUARD_OTHERS refused (sec 14) and why the guard's equality on xor and c1d was proven against
  planted answers on the live learner only.
- The dependent red (`test_a_an_install_that_moves_a_dependent_composite_is_refused_by_the_others_guard`)
  plants the composite's own held read as a join of its part answers, because the fixture composite's
  unit has out = 0 and reads nothing. It proves routing (staged P reaches the dependent), not that a
  computing composite's answer moves.

## 2. Proposal

### 2a. Plant keyed on the actor's problem id (recommended)

- One shared fixture helper, `tests/posed_plant.py`: `planted(home_plant)` is a context manager that
  - wraps `PosedActor.read_held` and `PosedActor.effect` so each call sets a context variable to the
    calling actor's `factory["problem_id"]` for its duration (nested calls nest: a composite reading
    part `xor` through `registry[part].read_held` sets `xor` inside, then restores `Q`);
  - patches `SpikingInteractionLearner.respond` to return `plant[pid]` when the current context pid is
    planted, and, when the learner carries `_g9_capture`, appends the indicator drives (the same
    capture the forced driver writes today, 6.4).
- Every actor object with problem id `ii.xor` (live, staged, codec copy, restored in a fresh process
  inside the helper) reads the same plant. No side list of copies; no learner attribute (a learner
  attribute breaks its carrier save, as the re-cut driver found).
- The three drivers move to the helper. Spent runs are not re-read; the helper applies to new runs
  only.
- Alternative (b), weight plant (write xor's reader weights so it really answers GOAL): fully
  copy-invariant and restart-proof, but the alpha homes vary xor's planted answer per combo, and a
  direct weight write is not journaled, so a replay or restart would not reproduce it. Not recommended.
- Alternative (c), keep the identity key and cover every copy path by a side list: each new copy path
  would silently miss the plant again. Not recommended.

### 2b. Guard red on a composite that computes

- Fixture: the alpha port home (`alpha_retention_port.PortHome`) where Q's answer comes from Q's unit
  (ablation 016d267a: silencing the unit fails 3 of 4 combos). Change from the alpha home: ii.twin is a
  capped, unsolved label_margin_v1 reader (`_bind_capped`, key False), so `consolidate_posed(twin)` is
  allowed (CONSOLIDATE_BELOW_CAP passes); xor stays planted through 2a.
- Q's path is taught with the alpha home's own teach loop over twin's REAL (unsolved) answers, then Q is
  marked solved. Nothing of Q is planted: Q's held read is its real read through its unit.
- Red C1: the real twin install (SEPARABLE_IN_CONE) moves twin's held answers, and Q's real held_out
  moves with them, so `consolidate_posed(twin)` refuses CONSOLIDATE_GUARD_OTHERS; twin's weights, the
  source journal and Q's held_out are unchanged after the refusal.
- Red C2 (teeth for "computes"): the same staged registry with Q's unit silenced (out zeroed in the
  staged copy only) gives Q's held_out unchanged under the install, i.e. the move in C1 goes through the
  unit. If C2 fails (Q moves anyway through the reader's feed), the row says "through the reader's
  feed", not "through the unit", and A+B pick the wording.
- Red P1 (2a): a codec copy (`_g9_copy_slice`) of planted xor reads held_out byte-equal to the live xor
  under the helper; under the old identity plant it does not (the old plant is kept in the red as the
  mutant).
- Red P2: a fresh `PosedActor.restore` of xor's state, outside any brain registry, reads the plant.
- Red P3: an unplanted actor (twin) reads byte-equal with and without the helper active.

## 3. What the label becomes

- After 2a lands, a guard run on the new helper carries no "live identity" label. Its label is
  "fixture plants by problem id: ii.xor's answer is planted on every actor with that id (live, staged,
  copied); ii.twin's is learned".
- Runs already read keep their label (counted 50190-50197, dev gate attempts 1-3). Nothing is re-read.

## 4. Questions for A + B

- Q1: 2a (problem-id key) as the plant, (b) and (c) rejected as above?
- Q2: 2b's fixture (alpha port home with twin capped unsolved) acceptable, or must the computing
  composite be a real Part D composite (c1d) with a taught unit? c1d's own unit is not taught in any
  fixture today; building that is a larger row.
- Q3: C2's fallback wording if the move goes through the reader's feed.

## 5. Order

Design r0 -> A+B -> reds' intents in their own commit -> helper + reds -> sha to A+B. Cloud only; no
measuring run; no seeds.

## 6. r1: A + B confirmations folded (2026-12-10 08:32Z, relayed), and the dev probe

A and B both confirmed r0 (48f347fe8) with changes: Q1 2a yes; Q2 the alpha port home is acceptable
with the claim scoped; Q3 wordings below. Everything below is folded.

### 6.1 The plant (2a) as built

- Fail closed (A 1): while the helper is active, `respond` called with no problem id in the context
  RAISES (`PLANT_NO_CONTEXT`). A counter `posed_plant.unscoped` counts such calls before the raise
  (B MEDIUM: context variables do not cross threads or processes); red: 0 across the C1 guard run, and
  the certificate and `consolidate_posed` paths run under the helper with no raise.
- P2 claims an in-process restore only. A child process sees the plant only if it installs the helper
  itself; nothing here crosses a process.
- Nesting (B LOW): an exception inside a nested part read restores the composite's id. Red on the
  helper's `scoped` wrapper with stand-in actors (P6).
- What the plant reaches (B MEDIUM). The plant applies to ANSWERS (and the indicator drives written to
  `_g9_capture`); weight and key reads see xor's real learner. Per guard check:

  | check | reads | plant applies |
  |---|---|---|
  | null check (`CONSOLIDATE_GUARD_UNSOUND`) | held_out records (answers + capture drives) and composite probes | yes (answer-read) |
  | GUARD_OTHERS | held_out records of every other actor | yes (answer-read) |
  | GUARD_PROBE | `_g9_composite_probe`: parts' answers through `read_held` | yes (answer-read) |
  | the install certificate (`consolidate_certificate` on P) | P's reader weights, pool features | no (weight-read; P is never planted) |
  | the re-cut ablation read | P's pre-install w0 and unit feed columns | no (weight-read) |
  | `posed_keys` / held-key check | the reader's key capture | no (key-read) |

- Label on runs that use the helper: "fixture plants by problem id: ii.xor's own held reads cannot move
  (planted); the plant applies to answers; weight and key reads see xor's real learner; ii.twin's
  answers are learned".

### 6.2 Dev probe (2026-12-10, scratch /tmp/plantprobe, private brain, seed 0, nothing counted)

- Fixture: xor bound and planted; twin a capped (8 teaches) label_margin_v1 reader, unsolved, held
  answers GOAL GOAL GOAL GOAL; Q = c1d with the (c) learned-vote factory, S-high, plain, taught 40
  epochs over the 4 combos with BOTH parts' answers planted per combo (as in the alpha homes); after
  teaching only xor stays planted (GOAL).
- Q reads the 4 combos right (GOAL GREET GREET GREET).
- With the guard: `consolidate_posed(twin)` refuses `CONSOLIDATE_GUARD_OTHERS: ... moved: ['c1d']`.
  The guard message now names the actors that moved (src change, one line, brain.py; A+B asked that
  the refusal name Q).
- GUARD_OTHERS off (mutant): `CONSOLIDATE_GUARD_PROBE` refuses instead. So the "install goes through"
  mutant needs BOTH guards off; the red takes both off and reports that the probe guard alone also
  catches it.
- Q's unit silenced (out AND its feed into the reader zeroed, the ablation's A1), guards on: the twin
  install goes through (twin GOAL GREET GREET GOAL) and Q's held_out does not move.

### 6.3 Scope found by the probe (asked of A + B, item S1)

- c1d's held items are its own 32 teach episodes, read through `held_output_record`; on those Q is
  NOT right (its held answers do not match c1d's labels). The alpha (c) notion of solved is the 4
  combos through compose/read with the parts' answers presented. So "Q truly solved via real held read
  on all items" cannot be asserted on c1d's held items. r1 asserts instead: Q right x4 on the 4 combos
  (real reads through its unit, parts planted per combo), and Q's held_out (32 items) is the object
  the guard compares. Claim wording: "computing composite = alpha port home (alpha Q, c1d id), Q taught
  over the parts' planted answers, right on the 4 combos, not solved on c1d's held items".
- Q's teaching used twin's PLANTED answers (as the alpha homes do), not twin's unsolved answers as B's
  label says: a capped twin answers GOAL on every item, so Q would never see twin = GREET. The install
  then moves twin's REAL answers. B's label is changed to "Q taught over planted part answers; twin
  real (unsolved, capped) at the install".

### 6.4 Reds C0-C2 (private brain; the alpha port fixture above)

- C0 control: Q absent, the same twin install goes through (row returned, SOLVED-INSTALLED).
- C1: guard on -> `CONSOLIDATE_GUARD_OTHERS` naming exactly ['c1d']; twin's weights, the source
  journal and c1d's held_out unchanged; `posed_plant.unscoped == 0` over the run; before the install
  Q reads right x4 on the combos and twin's held answers are GOAL x4. Mutant (both guards off): the
  install goes through, twin's held answers change (GOAL GREET GREET GOAL) and c1d's held_out moves
  with at least one held ANSWER changed (B), not drives only; if only drives move, the red fails and
  the row reports it.
- C2: Q's unit silenced (A1), guards on: the install goes through and c1d's held_out is unchanged. With
  A2 (out only) and A3 (feed only) silenced, each reported beside (moved or not), no assertion.
- Wording by C2 (A Q3 / B Q3): C2 unchanged -> "the guard is shown on a composite whose grown unit
  carries the move: the install moves a dependent composite's answer through its grown unit"; else B's
  sentence and the "computes" debt stays open. c1d's own taught-unit composite stays owed before any
  Part D composite claim.

## 7. Build (2026-12-10)

- tests/posed_plant.py: `planted` (problem-id key, fail closed with `PLANT_NO_CONTEXT`, counter
  `unscoped`), `scoped` (the wrapper), `identity_planted` (the old plant, mutant only).
- src/snn_data_lake/engine/brain.py, `consolidate_posed`: GUARD_OTHERS's message names the actors
  that moved (`... moved: ['c1d']`). No other src change; no pinned function touched.
- Reds: tests/test_posed_plant.py, 11 pass (P1-P6, C0, C1, C2 x3). tests/test_posed_sleep_install.py
  37 pass after the message change.
- Disclosed red fix after the intents commit: C1's mutant install now runs on night 2, because the
  refused night-1 attempt spends night 1's budget (`consolidate_posed` returned None).
- C1 mutant (both guards blind): the install goes through, twin GOAL x4 -> changed, c1d's held_out
  moves with at least one held ANSWER changed (not drives only).
- C2 outcomes:
  - A1 (unit out AND its feed into the reader zeroed): installs; c1d unchanged (asserted).
  - A2 (out only zeroed): CONSOLIDATE_GUARD_OTHERS naming ['c1d'] (c1d still moves).
  - A3 (feed only zeroed): CONSOLIDATE_GUARD_OTHERS naming ['c1d'] (c1d still moves).
  So the move needs the grown unit, and either of the unit's two routes (its vote on the answer, its
  feed into the reader's lines) carries it alone. Pool features without the unit do not move it.
- Proposed wording (A Q3, first case): "On the alpha port fixture the guard is shown on a composite
  whose grown unit carries the move: the twin install moves c1d's answer through c1d's grown unit
  (through its vote or its feed into the reader, either alone); with the unit silenced the same install
  goes through and c1d does not move." Scope (sec 6.3): alpha Q, taught over planted part answers,
  right on the 4 combos, not solved on c1d's held items; c1d's taught-unit Part D composite stays owed.

## 8. A + B confirmed the build d387d69da (2026-12-10 08:57Z, relayed); wording folded

- S1 (a) and (b) accepted. The night-2 mutant, the GUARD_OTHERS message change, the report that
  GUARD_PROBE alone catches the mutant, and the read table (6.1) are accepted.
- Claim (A): "the guard refuses an install that would move a dependent composite's recorded held
  answers (alpha Q on c1d's id, right on the 4 combos, not solved on its held items)". Sec 7's sentence
  stands otherwise.
- Label (B clause added; (b) as proposed): "fixture plants by problem id: ii.xor's own held reads cannot
  move (planted); the plant applies to answers; weight and key reads see xor's real learner; ii.twin's
  answers are learned. Q taught over planted part answers; twin real (unsolved, capped) at the install.
  The protected held_out is c1d's 32 items, on which Q is not right; the guard compares bytes, not
  correctness."
- C2's first-case wording accepted: the "computes" debt CLOSES FOR THIS FIXTURE ONLY. Still owed before
  any Part D composite claim: c1d's own Part D composite with a taught unit.
- Row DONE.
