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
