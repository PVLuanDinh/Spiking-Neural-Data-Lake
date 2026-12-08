# G3 context-keyed witness target (unit-source row): DESIGN r0, 2026-12-08

Status: DRAFT for A and B (debate outcome 17:48Z: this row first; the reader multi-constraint row waits until
this row leaves a gap, B's order). Report-only until signed. Nothing built; when built, ships dormant
(`source_form` unchanged unless the new marker is bound).

## 1. Why (learnability look, Round 3)
- On cold keys GROWTH 50193 stalls on items 0 and 7: same probe 'oak owl', opposite labels, different context.
  Their reader features differ by |dphi| = 0.0596 (3% of R = 1.876). A separator exists (planted: 8/8, lead 0.289)
  but at about +0.0055 per epoch the rule needs about 1,700 epochs, 4x the cap. The lever is a feature that
  separates the pair (B), not a different first-order rule.
- No admitted GROWTH unit separates a conflicting pair (0 of 32, 8 seeds): today's witness target is per TEXT
  (`tests/unit_source_recut.py::draw`: `target = +1 on the witness item's probe text, -1 on every other own text`),
  so the unit fires on the probe text, which both members of the pair share. Every SHAM run whose units separate
  the pairs is where all 4 teach-phase learners are (4 of 7); none of the 9 runs without separation learned.

## 2. The one change
The witness target is keyed on the witness item's CONFLICTING PAIR, not on its probe text:
- witness item x (picked as today by `gl.witness_item(support, key, ordinal)`), its partner x' = the held item
  with the same probe text and a different label (ties: lowest index; none: fall back to today's target, counted);
- over P's own texts t: target(t) = +1 if t is in x's context and not in x''s; -1 if t is in x''s context and
  not in x's; -1 on the shared probe text; -1 on every other own text (as today).
Everything else unchanged: `gl.trace_train` (one source), the seeded w0, eta, epochs, clamp, negatives, sign, the
licence, the admission door, install, the reader, held silence, the exact door check.

Open (D1 for A and B): this is the TEXT-level form (the unit still reads one text at a time). The episode-level
form (a target on the whole cold episode key, the unit integrating across turns) is a bigger change to
`trace_train`; r0 proposes the text form first because the pair check shows text-level firing differences are
what separates pairs in SHAM.

## 3. Pre-registration sketch
- Teach on cold keys (`teach_key: cold_v1` bound on P). Dev evidence only from cold-key replays (the counted
  learned outcomes were warm).
- Endpoint: SOLVED-LEARNED inside the teach cap, installs off or counted apart; `counted_solve` as a guard.
- Arms: CONTEXT (this target) vs TEXT (today's target, same everything else) = the control that is not the method.
  SHAM report-only.
- Pre-data acceptance (B's scope): a minimum pair separation (unit share of |dphi|) set from the feature-level
  measure now running on 8 GROWTH and 8 SHAM counted runs, before any seed is drawn.
- Sized by simulation before any seed claim; power < 0.8 closes UNSIZED.
- Scale cost: targets grow with conflicting pairs, at most one per witness item; per problem <= n_items / 2
  pairs (4 here). Named, not hidden.
- Reds: R1 a fixture with no conflicting pair: byte-identical to TEXT. R2 a pair whose contexts are identical
  (no separating text): the fallback fires and is counted, never a silent TEXT draw. R3 the new unit fires on a
  solved actor's held text: the existing door refuses it. R4 CONTEXT with the marker absent is today's draw byte
  for byte.

## 4. Order
Feature-level measure (running) -> fold A and B on r0 -> freeze -> build dormant -> dev gate on cold 50193 ->
power sim -> counted run. First live use is Luan's.
