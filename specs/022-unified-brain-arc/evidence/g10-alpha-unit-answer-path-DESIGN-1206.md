# G10 rung C alpha route: UNIT-TO-ANSWER PATH row, DESIGN r0 (draft, 2026-12-06, G3; no build until A+B confirm)

Asked by the coordinator (22:51Z) for Luan's goal (composition): no composite read can be judged until the unit's
spike reaches Q's answer. This row merges the owed learned-out arm (row (b) r1 Q3) with "Q's reader learns the
unit's feed" (re-run amendment 2, named owed step). It comes before owed line (b).

## 1. Facts (code at PR 23 35b12bcb; dev control g10-alpha-rowb-control-50110/READING.md)

- F1. On the posed path a unit reaches Q's answer ONLY through the pool feed: `_turn_features` adds
  `w_feed x segment_psp(units)` into the pool, and Q's reader learner (`SpikingInteractionLearner`) reads the pool
  features. `u.out` is not read (posed_problem.py `_turn_features`; `_argmax_label` adds grown drives only when
  the learner has `_g9_context`, which the posed reader never has).
- F2. The chat path already has the learned-out pair: `chat_grown_drives` (read: sum over units of
  `out[k] x psp(t_post_g - latency)`) and `chat_grown_deposit` (learn: the trial-local R-STDP deposit on the out
  synapses, Dale clip, ratchet band when ON), both keyed on `ixn._g9_context` = `actor_context(actor)`.
- F2a. CAVEAT for reuse: the chat pair is called with the CHAT learner's 52-input rank code
  (`segment_psp(units, code, ...)`, units' `w_in` is 52-wide on ranks). Q's posed reader learner reads POOL
  features, a different code. So P-OUT cannot simply hand the posed reader a context: the grown term must be
  computed from the posed event's own ranks and afferents (the ones `_turn_features` and the crossing use) and
  added to the reader's drives; the deposit must pair on the same. That needs a small seam (the posed read passes
  ranks + afferents to the two functions instead of the reader's code), not a second rule.
- F3. Row (b)'s should-fire is `out[taught label] > 0`. With out all 0 (the born value) should-fire is False for
  every label, so row (b) only depresses: a unit that fires is pushed silent, and a silent unit never gives `out`
  a post spike to learn from. That is the bootstrap DEADLOCK this row must break.
- F4. Dev control: with out[GOAL] planted +1, row (b) reaches the exact (2, 2) polytope from both starts by epoch
  4; Q's reader still read GREET x4 after 40 epochs (feed path unlearned).

## 2. Options

- P-FEED: Q's reader learns the unit through the feed (its own teaching; nothing new). Cost: none to build. Risk:
  the unit is one of 256 x 1 feed rows into a 2,048-wide pool read by tempotron neurons; whether "unit fired"
  is separable in Q's reader features is unmeasured, and F4 says 40 epochs did not learn it.
- P-PLANT: a planted component feed (fixed map: unit fires -> GOAL). Component check only, never learned; it
  cannot serve Luan's goal (the brain must learn the answer), so only as a positive control.
- P-OUT (recommended): put `out` on Q's posed read with the chat path's own pair (P2: one implementation). For a
  composite actor carrying the factory marker `"answer": "out_v1"`, Q's reader learner gets a context of Q itself,
  so `_argmax_label` adds the `chat_grown_drives` term and its learning step calls `chat_grown_deposit` (F2), both
  computed on the posed event's ranks and afferents through the F2a seam. Opt-in per
  composite factory; every other actor's read is byte-identical (no fingerprint moves).

## 3. Bootstrap and deadlock (P-OUT)

- B1 (recommended): two-sided should-fire becomes "defined only when out has a sign". While `max(out) == 0` for a
  unit, row (b) gives that unit's keyed rows NO credit (they keep their values); `out` learns first from the
  unit's firing at the start state (S-high fires on GG, GR, RG), by `chat_grown_deposit`'s rule (reward from the
  read, which is the chat path's existing rule). Once out[y] > 0 for some y, row (b) credit runs as built.
- Deadlock check (pre-data, analytic, a red): (i) a start where the unit never fires (S-low) learns nothing on
  either side: stated as "learning needs a firing start", not tuned; (ii) from S-high, out[GOAL] gets a positive
  deposit only on rewarded GG reads and depression on GR/RG reads that answered GOAL wrongly: we write the sign
  table for the 4 combos before data and red that the first epoch's out deltas match it on a planted fixture;
  (iii) a 2-cycle check: row (b) depressing GR/RG while out[GOAL] is still small must not drive the unit silent
  on GG before out[GOAL] > 0 (the margin gate keeps GG potentiation when should = True; we red the order on the
  planted fixture).
- B2 (alternative): seed out at a small positive value toward every label (not derived; a fixture choice). Rejected
  as recommended because it plants the vote it is meant to learn.

## 4. Reads and verdict impact

- With P-OUT, the judged item check of the re-run (amendment 2: the unit's own spike) stays the judged check for
  the return rows. A NEW judged read is possible only after this row: Q's posed read with out on. The re-run
  reports it beside ("answer path: out_v1").
- P-FEED is reported beside on the same runs as a measurement: is "unit fired" separable in Q's reader features
  (exact LP over the four combos' features, report only; gate-10 keys stay refused for composites).

## 5. Reds (intents in their own commit before the reds run)

- R-OUT-PATH-ONE-IMPL: Q's read with the marker adds exactly `chat_grown_drives(Q's reader, code)`; static: no
  second drive/deposit implementation.
- R-OUT-OPT-IN: an actor without the marker reads byte-identically (pins of the posed suites unchanged).
- R-BOOTSTRAP-NO-CREDIT: out all 0 -> row (b) changes no keyed row (planted firing unit).
- R-DEADLOCK-SIGNS: the pre-written sign table of first-epoch out deltas on the planted S-high fixture.
- R-DEADLOCK-ORDER: on the planted fixture, the unit still fires on GG at the epoch out[GOAL] first turns > 0.
- R-OUT-DOOR: an older build (35b12bcb) refuses the marker by factory field set.
- R-OUT-REPLAY: out deposits are recomputed on replay from the journaled teach exactly as the chat deposit is
  (same rule; byte-equal state after a fresh-process boot).

## 6. Scope, scale, not claimed

- Composite actors only; one unit per Q in the fixture; Dale clip and the out band (when ON) as on the chat path.
- Cost: one grown-drive term per unit per label per read, as the chat path (O(units x labels)).
- Not claimed: composition. This row makes a judged composite read possible; the learnability claim still needs
  its own re-run on fresh seeds.

## 7. Questions for A+B

- Q1: P-OUT (recommended) vs P-FEED vs both (P-FEED measured beside)?
- Q2: bootstrap B1 (no credit until out has a sign; recommended) vs B2 (seeded out)?
- Q3: does the re-run (intents c625bae5 + d262a335) wait for this row, so it can report the out_v1 read beside,
  or run first as amended (rows only) once S1 is read?
