# G3 context-keyed witness target (unit-source row): DESIGN r1 FROZEN, 2026-12-08

Status: r1 folds A (e3235ff8) and B (on 9ddfea236), both CONFIRM WITH CHANGES 17:50Z; D1 settled = TEXT-level
first, episode-level `trace_train` only as fallback if a red or the dev gate fails. (Debate outcome 17:48Z: this row first; the reader multi-constraint row waits until
this row leaves a gap, B's order). Report-only until signed. Nothing built; when built, ships dormant
(`source_form` unchanged unless the new marker is bound).

## 1. Why (learnability look, Round 3)
- On cold keys GROWTH 50193 stalls on items 0 and 7: same probe 'oak owl', opposite labels, different context.
  Their reader features differ by |dphi| = 0.0596 (3% of R = 1.876). A separator exists (planted: 8/8, lead 0.289)
  but at about +0.0055 per epoch the rule needs about 1,700 epochs, 4x the cap. The lever is a feature that
  separates the pair (B), not a different first-order rule.
- No admitted GROWTH unit separates a conflicting pair (0 of 32, 8 seeds): today's witness target is per TEXT
  (`tests/unit_source_recut.py::draw`: `target = +1 on the witness item's probe text, -1 on every other own text`),
  so the unit fires on the probe text, which both members of the pair share. Of the SHAM runs whose units
  separate the pairs, 4 of 7 learned in the teach phase; none of the 9 runs without separation did.

## 2. The one change
The witness target is keyed on the witness item's CONFLICTING PAIR, not on its probe text:
- witness item x (picked as today by `gl.witness_item(support, key, ordinal)`), its partner x' = an item of P's
  OWN support with the same probe text and a different label (A: solved actors' held items are never targets;
  ties: lowest index; none: fall back to today's target, counted);
- over P's own texts t: target(t) = +1 if t is in x's context and not in x''s; -1 if t is in x''s context and
  not in x's; -1 on the shared probe text; -1 on every other own text (as today).
Everything else unchanged: `gl.trace_train` (one source), the seeded w0, eta, epochs, clamp, negatives, sign, the
licence, the admission door, install, the reader, held silence, the exact door check.

**Why a context text can reach the key (B HIGH).** `PosedActor._turn_features` drives every turn of the episode in
order through the same pool, feeding each turn's grown-unit PSP (`segment_psp`) into it; `posed_keys` resets the
pool once per EPISODE, not per turn, and `g5_readout_cells.pool_features` says "the caller owns episode-boundary
resets". So a unit crossing on an earlier (context) turn changes the pool state the probe turn is read from.
Empirical half (feature measure, learnability look Round 3): SHAM's units raise the hard pair's key separation from
0.0596 to 0.35-0.90 on 8 of 8 seeds, and the pair shares its probe text, so the difference comes from context turns.
The premise holds; D1 stays TEXT-level. R5 is still built as a red.

D1 (settled): this is the TEXT-level form (the unit still reads one text at a time). The episode-level
form (a target on the whole cold episode key, the unit integrating across turns) is a bigger change to
`trace_train`; r0 proposes the text form first because the pair check shows text-level firing differences are
what separates pairs in SHAM.

## 3. Pre-registration sketch
- Teach on cold keys (`teach_key: cold_v1` bound on P). Dev evidence only from cold-key replays (the counted
  learned outcomes were warm).
- Endpoint: SOLVED-LEARNED inside the teach cap, installs off or counted apart; `counted_solve` as a guard.
- Arms: CONTEXT (this target) vs TEXT (today's target, same everything else) = the control that is not the method.
  SHAM report-only.
- Installs settled pre-data (A): the teach phase runs with no nights; nights only after the cap.
- Reported per run: lead change on items outside the pair; admits minus k* (A); door refusals with reason and draws
  per admit, per arm (B: context texts are more often shared with solved actors); how often the chosen partner is
  the actually stuck pair (the pair holding the lowest cold lead) (B).
- Dev gate on cold 50193 at the same pin as the cold replays; it reports the unit's share of the pair's |dphi|
  beside the binary "fires differently" (A, B).
- Pre-data acceptance (B's scope): the new unit raises the stuck pair's |dphi| to >= 0.35, and no other pair falls
  below its no-unit value. Rule: the smallest hard-pair separation among SHAM runs that learned in the teach phase
  (50193: 0.3508); the second clause from SHAM 50191, whose units collapsed an easy pair to 0.0068.
  Folded 18:07Z (A, B): 0.35 is chosen at the smallest SHAM learner (50193, 0.3508), not derived. It is a
  mechanism gate, not a success gate; adoption stays with SOLVED-LEARNED. The learner/non-learner labels behind it
  come from the warm-key counted run, so 0.35 is a necessary-looking floor from dev data, not a predictive
  threshold (3 SHAM runs passed 0.82 without learning). The cold-50193 dev gate is the first evidence on the
  right keys.
- Build deviation, disclosed: the partner is taken from all of P's own items, not the certificate support. On
  50193 the support is [0, 1, 5, 6], so the stuck pair's partner 7 would otherwise be excluded.
- Sized by simulation before any seed claim; power < 0.8 closes UNSIZED. Anchors disclosed (A): CONTEXT 4/7 (the
  SHAM proxy), TEXT 0/8 read cold; the TEXT anchor is updated if the 50191/50193/50196 cold runs show TEXT learning.
- Scale cost: targets grow with conflicting pairs, at most one per witness item; per problem <= n_items / 2
  pairs (4 here). Named, not hidden.
- Reds: R1 a fixture with no conflicting pair: byte-identical to TEXT. R2 a pair whose contexts are identical
  (no separating text): the fallback fires and is counted, never a silent TEXT draw. R3 the new unit fires on a
  solved actor's held text: the existing door refuses it. R4 CONTEXT with the marker absent is today's draw byte
  for byte. R5 (B): a unit firing only on a text in x's context changes x's cold key and leaves x''s key
  byte-equal. R6 (A): a partner whose context is a strict superset of x's gives no +1 text; the fallback fires
  and is counted.

## 4. Order
Feature measure done, r1 frozen -> build dormant -> dev gate on cold 50193 ->
power sim -> counted run. First live use is Luan's.

**Dated line 2026-12-23 (reviewers A and B): CLOSED.** This row was built dormant and stopped at its dev gate (cold seed
50193, red on both clauses; g3-learnability-look-1208.md, "Context-witness dev gate"). Its counted run never ran and no
seed was claimed for it. The filtered-births row followed it.
