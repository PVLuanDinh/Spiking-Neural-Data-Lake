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

## 8. r1: A+B union folds (22:56Z), written before any build

r0 CONFIRMED FOR FURTHER WORK. These folds replace the r0 text where they differ.

- Q1: P-OUT is the JUDGED path. P-FEED is reported beside it, as LP separability only. Red R-SEAM-ONE-IMPL: on a
  fixture where both can be computed (a unit whose `w_in` reads the 52-input rank code, the chat learner's own
  code), the seam's grown term equals `chat_grown_drives` exactly. This replaces R-OUT-PATH-ONE-IMPL.
- Q2: B1, learned and not seeded. Both reviewers expect out[GREET] to lead from S-high (the target mix is 3 GREET
  to 1 GOAL). So:
  - SHOULD-FIRE (replaces row (b)'s `out[y] > 0` for actors carrying the out_v1 marker): should = out[y] is the
    unit's LARGEST out, by a margin `out[y] - max_{k != y} out[k] >= m_out`, and out[y] > 0. No credit while no
    out is positive (B1). m_out is a fixture choice, set before data in the row's intents. Red R-SHOULD-LARGEST:
    out[GREET] > out[GOAL] > 0 gives "should not fire" on a GG teach (label GOAL).
  - Row (b) without the marker keeps `out[y] > 0` (planted re-run unchanged).
  - ROLE-AWARE VERDICT. Both polytopes are written now, with m = 0.031, at the exact (2, 2) (re-run amendment 1;
    the nine shifts beside, labelled "not robust to +/-1 delivery timing"), theta 1.0, tau 8, window 12, b(t) = 0,
    and the same LP tolerance 1e-9:
    - AND (the unit's role = a GOAL vote, i.e. out[GOAL] largest): GG fires; GR, RG, RR silent at every step; each
      single arrival silent (as INTENTS r2 section 3).
    - NOT-AND (role = a GREET vote, out[GREET] largest): GG silent at every step; GR, RG, RR fire at f = 3; each
      single arrival silent. Feasible: e.g. w_G = 0.40, w_R = 0.80 gives GR = RG = 1.059, RR = 1.412 >= 1.031;
      GG = 0.706, single arrivals <= 0.706 <= 0.969.
    - Each run is judged on the polytope of the role its out learned (read at the end). The role is reported. The
      end-to-end Q read (out on the posed read) must agree with the unit's role and spikes on every combo; any
      disagreement is an INSTRUMENT FAULT. Code: `composite_polytope_misses(x, role=...)` with "AND" the default
      (byte-identical for current callers), built with this row; its red pins both feasible points and both
      starts.
  - R-DEADLOCK-SIGNS: the first-epoch sign table predicts "out[GREET] leads" from S-high (GR and RG fire and
    are taught GREET; GG fires and is taught GOAL; 2 GREET-taught firings to 1 GOAL-taught per epoch).
  - R-DEADLOCK-ORDER becomes report-only: if out[GOAL] never turns > 0 first, the order check never triggers;
    that is reported, not a failure.
  - S-low = "learning needs a firing start".
- ONE DEPOSIT RULE (B, medium): out learns by S1's chosen arm with the band ON, not today's
  `chat_grown_deposit` deposit (which runs away). The seam calls that arm's rule. If S1 picks neither arm, this row
  returns to A+B. Red R-OUT-RULE-IS-S1: the out delta on a planted step equals S1's arm's delta; static: no other
  out writer on the posed path.
- Q3: the row (b) re-run (intents c625bae5 + d262a335) goes FIRST, once S1 is read. This row's own re-run comes
  after, with its own intents and fresh seeds.
- No build until A+B confirm r1.

## 9. Build piece 1: choices and red intents (own commit before the reds run, B; A+B 22:57Z confirmed r1)

FINDING (blocks the out deposit, piece 2): S1's arms (PR 44 46094d50, `g10_selection_s1.Rule`) transform the d
of `chat_grown_deposit` under LABEL feedback: the learner deposits +1 on the TARGET and -1 on a wrong answer, and
1a drops the +1 when the answer was already right. Q's posed reader (arm RSTDP_BRAIN) learns by a REWARD on the
ANSWERED neuron (the producer factor), with no target deposit. Carried over literally, 1a zeroes every rewarded
(right-answer) deposit, so out never turns positive and B1 never leaves "no credit": the deadlock comes back.
Also, Q's reader in the fixture has no stack, so `label_band` is None and "band ON" cannot hold. Piece 1 therefore
builds everything EXCEPT the out deposit: an out_v1 actor is read, never taught (OUT_RULE_OWED), until A+B rule
the posed mapping of S1's pick and the band source.

Piece 1 build (PR 23, after this commit):
- Factory keys `"answer": "out_v1"` + `"m_out": float > 0`, together, on a composite factory carrying the row (b)
  credit marker only. Not added by the door (opt-in; m_out comes from the row's intents, never a code default).
- `posed_problem.out_role(out, m_out)`: the largest out's index if positive and ahead of every other by >= m_out,
  else None. Row (b) credit on an out_v1 actor: should = (role == y), None = NO credit
  (`GrownReturnPort._credited` returns the weight unchanged).
- Posed read: an out_v1 actor installs `(units, ranks, t_post_g, afferents)` on its reader learner for the event
  only (`learner.__dict__["_g9_posed_out"]`, popped in a finally; never carried, never in a state dict), and
  `_argmax_label` adds `posed_problem.grown_drives(...)`: the ONE expression, which `chat_grown_drives` now calls
  (byte-identical).
- `composite_polytope_misses(x, role=, exact=, tol=)` (defaults byte-identical: checked on 3,003 points against the
  previous build) + `composite_polytope_margin` (achieved margin).

Red intents (tests/test_g10_unit_answer_path.py):
- R-SEAM-ONE-IMPL: static (chat_grown_drives and the posed branch both call grown_drives; interaction_learning has
  no segment_psp); planted: the posed out term equals grown_drives on the event's ranks and afferents, and the
  chat read equals grown_drives on the chat code.
- R-SHOULD-LARGEST: out[GREET] > out[GOAL] > 0 -> should False on a GOAL-taught unit.
- R-TIE-NO-CREDIT: two outs within m_out -> None -> keyed rows unchanged (planted firing unit).
- R-BOOTSTRAP-NO-CREDIT: out all 0 -> None -> keyed rows unchanged.
- R-OUT-READ: a firing unit with out[GOAL] planted large makes the out_v1 read answer GOAL where the same actor
  without the marker answers otherwise; the attribute is gone after the event.
- R-OUT-TEACH-OWED: an out_v1 teach is refused (OUT_RULE_OWED).
- R-OUT-FACTORY: answer without m_out, m_out <= 0, answer without credit, answer off composite: refused.
- R-OUT-DOOR: the 0f4803f0 build refuses the factory keys ("factory fields").
- R-ROLE-POLYTOPE: AND and NOT_AND feasible points inside at exact (2, 2) (NOT_AND w_G 0.40 / w_R 0.80, margin
  0.059); both starts outside both roles; defaults byte-identical on the pinned points.

## 10. Piece 1 build record (2026-12-06, G3)

- Built as section 9. Reds: tests/test_g10_unit_answer_path.py, 14 pass. The read red plants the parts' held answers
  GOAL (on-demand form) so the GG pair is delivered and the unit fires; the vote then decides the out_v1 read and
  not the plain read.
- Regression: 809 related tests pass (incl. test_online_readout); 3 fail, the same 3 that fail at HEAD (routed).
- Piece 1 is read-only (OUT_RULE_OWED), accepted by A+B 23:03Z. Piece 2 (the out deposit) follows their Q1/Q2
  ruling of 23:03Z.

## 11. Piece 2, the out deposit: A+B ruling (23:03Z), build choices, red intents (own commit before reds)

Ruling (A+B agree): Q1 = (i), Q2 = the canonical stack's w_max. Recorded:
- The out deposit is an OUT-ONLY target deposit keyed on the posed event's TAUGHT label with LABEL-FEEDBACK d,
  then S1's picked arm: d = +1 on the taught label; if the answer is not the taught label, d = -1 on the answer.
  The answer is that event's PRE-TEACH posed read, out term included. Q's reader neurons keep their reward path
  unchanged; the deposit writes out only.
- If S1 picks neither arm: the plain label-feedback deposit is reported as the baseline and the row returns to A+B.
- B's revised prediction (for the row's intents): under 1a expect the GOAL role (an AND unit): at out = 0 the read
  answers GREET, so GG is wrong and out[GOAL] rises. The role-aware verdict covers either outcome.
- Band: the canonical stack's `_w_max` (the source `label_band` uses), recorded in the composite factory at bind.
  Q's reader gets NO stack. DISCLOSURE (A): Q's reader has no stack, so the shared-scale reason does not strictly
  apply, and PSP versus feature scale is not measured. A separate composite band comes only by a pre-data line.

Build choices:
- Shared core (P2): `posed_problem.grown_out_deposit(units, li, ranks, tau, t_post_g, afferents, eligible, neuron,
  reward, band)` = today's `chat_grown_deposit` body after `_chat_context`; `chat_grown_deposit` calls it
  (byte-identical). The posed out deposit calls the same core with the event's ranks and afferents and Q's reader
  neuron `li`'s own (a_plus, tau_plus, lr).
- S1's arm: `posed_problem.out_arm_d(arm, *, li, d, target, answer, stats)`, arms "1a", "1b", "plain" (plain = the
  neither-arm baseline). It is a line-for-line copy of `g10_selection_s1.Rule.d` (PR 44 46094d50), because PR 44
  is not in PR 23's history. Disclosed P2 debt: when PR 44 and PR 23 meet, Rule.d imports this function (one
  implementation). Red R-ARM-EQUALS-S1 compares the two on a table of (li, d, target, answer) sequences, loading
  Rule from `git show 46094d50` when the object is present, and SKIPPING with the reason named when it is not
  (a fresh clone without PR 44's objects); the table itself is pinned either way.
- 1b's per-label running sums are actor state: carried in the factory as `"out_stats": {label: [sum, n]}`
  (present only for arm 1b), updated per teach, replayed in event order (P4b: replay re-executes the same
  deterministic effect).
- Factory keys with `"answer": "out_v1"`: `"m_out"`, `"out_rule"` in {"1a", "1b", "plain"} (set by the row's
  intents after S1 is read), and `"out_w_max"` (added by the live door at bind = `label_band` of
  `PlasticityRuleStack(len(labels), seed)`, the canonical stack). The actor refuses a factory whose out_w_max
  differs from that value (OUT_BAND_MISMATCH).
- OUT_RULE_OWED is removed: an out_v1 teach runs the deposit.

Red intents (tests/test_g10_unit_answer_path.py, piece 2):
- R-OUT-CORE-ONE-IMPL: static (chat_grown_deposit and the posed deposit both call grown_out_deposit; no other
  writer of `out` on the posed path: the actor's write-back is the only assignment of units' out there).
- R-OUT-TARGET-DEPOSIT: planted firing unit, plain arm: taught GOAL, answer GREET -> out[GOAL] += core(+1), out[GREET]
  += core(-1); answer GOAL -> only out[GOAL] += core(+1).
- R-ARM-1A: answer == taught -> no deposit on the target; R-ARM-1B: causal mean (the current d excluded), state
  carried and restored.
- R-ARM-EQUALS-S1 (above).
- R-READER-UNCHANGED: Q's reader neuron weights after an out_v1 teach equal those after the same teach with the
  out deposit stubbed out; the deposit changes out only.
- R-PRE-TEACH-ANSWER: the answer the deposit uses is the pre-teach posed read with the out term (planted vote).
- R-OUT-BAND: factory out_w_max == label_band(canonical_incumbent(seed)); a mismatched value is refused; the
  ratchet clip holds at out_w_max (planted over-band prior stays, no step above).
- R-OUT-DOOR-2: the 7a951ce3 build refuses `out_rule` / `out_w_max` / `out_stats` by factory field set.
- R-OUT-REPLAY: a fresh restore re-applying the journaled teach rows reproduces out (and out_stats) exactly.

## 12. Piece 2 build record (2026-12-06, G3; A+B 23:12Z folds included)

- Code: `grown_out_deposit` (the one deposit body; `chat_grown_deposit` calls it, byte-identical);
  `out_arm_d` (1a, 1b, plain); `canonical_out_w_max` (label_band of `PlasticityRuleStack(len(labels), seed)`, cached);
  `PosedActor._out_deposit` (out-only target deposit, label-feedback d, S1 arm, Q's reader neuron constants, the
  canonical band) run after the reader's unchanged reward path on an out_v1 teach; row (b) roles read BEFORE the
  deposit; OUT_BAND_MISMATCH; OUT_RULE_OWED removed (its piece 1 red retired with it).
- Fold 1: golden table tests/fixtures/s1_rule_d_golden_46094d50.json (54-row grid, arms 1a / 1b / plain, generated
  once from 46094d50's `Rule.d`) is matched with no git; the reference source hash 159be61d... is pinned. The copy
  is a function, not a method, so its own source cannot hash equal; the hash pins the REFERENCE. The git show
  extra ran in the cloud (PR 44 objects fetched). The live home refuses `out_rule: plain` at bind
  (OUT_RULE_PLAIN_DEV_ONLY); throwaway homes take it (dev baseline).
- Fold 2: learned state moved out of the factory. `out_stats` (1b sums) AND the learned out itself (`out_table`)
  are carrier keys of an out_v1 actor, in the held digest (out via the units, out_stats appended) and the
  snapshot; restore types them, Dale-checks the table and applies it over the bind units. FOUND while building:
  writing learned out into `factory["units"]` breaks a constructed actor's restore (its port provenance is derived
  from the factory's units at bind), so the factory keeps the bind-time units. Reds: restore mid-stream then
  continue == continuous run (out, out_stats, held digest), and a fresh-process boot reproduces Q's carrier,
  out_table and out_stats byte for byte.
- Census reds updated to the moved body (dated lines): test_grown_output_band BAND_BOUNDED now names
  grown_out_deposit, BAND_EXEMPT adds restore's recorded out_table; test_return_port_trace caller 2 is
  grown_out_deposit.
- Reds: tests/test_g10_unit_answer_path.py 29 pass (piece 1 13 + piece 2 16).
- Regression: 822 related pass before the census update; the 2 census reds then pass (51 in their files); 3
  routed failures as before.
- Open note: an out_v1 actor published to the chat context would let the chat deposit write factory units; no path
  publishes a composite today (not exercised).

## 13. A+B 23:26Z folds (piece 2 confirmed), build record (2026-12-06, G3)

- PUBLISH_COMPOSITE_REFUSED: `actor_context` refuses any actor whose factory holds "composite" (no chat context
  of a composite); `Brain._g9_actor_context` returns None for a composite actor, so no chat pair is published;
  backstop in `sync_actor_context` after `actor = actors[pid]` refuses a composite or out_v1 actor. This closes
  the sec 12 open note (chat deposit writing factory units).
- Red: test_r_publish_composite_refused... (a plain part publishes; after a composite event the context is None;
  actor_context and the sync backstop on a planted context naming Q both refuse).
- Red: test_r_out_table_the_posed_read_and_the_role_read... (A: bind units planted with a GREET vote, out_table
  with a GOAL vote; the out_v1 read answers GOAL and row (b)'s role credits the GOAL side).
- Disclosure: these two reds' intents are written here in the same commit as the reds (B's own-commit rule not
  kept for this fold; the reds were run before this record).
- Reds: tests/test_g10_unit_answer_path.py 31 pass. Regression: 826 related pass, 3 routed failures as before.
- PR 45 note (23:29Z): PR 45's grown_out_deposit calls the cascade-aware latencies once, keyed by unit_id. The S1
  golden covers only out_arm_d (unaffected). The census reds need grown_out_deposit to keep `e = [0.0]` and the
  band clip, and to stay named in BAND_BOUNDED; check when the branches meet.
