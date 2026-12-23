# G10 rung C, alpha route (cross-problem composition): DESIGN r1, draft only, no build (2026-12-06)

r0 b6c658df CONFIRMED WITH CHANGES by A+B (20:56Z): Q1 = L1, Q2 = pin (2,2), Q4 = refuse composite posed
diagnosis (fail-closed). r1 folds items 1-8 (section 10); the sections below are edited in place where marked.

Owner: G3 thread (PR 23). Input: the signed alpha timing gate, PR 28 ae85d6a8
(`g10-composition-alpha-gate-RESULT-2026-12-06.md` + `grid.json`, A+B 20:41Z). Code facts are from PR 23 at
fe7020af unless named. Nothing here is built; the first Brain use, any live path and any claim each need their
own gates (section 9).

## 0. What alpha is, in one paragraph

Three posed problems: part A, part B and the composite Q (fixed cue). Today an answer's return packet lands only in
its own actor's episode view, and every judged read starts cold (ruling H), so nothing A or B answers can reach Q
(G3 answer to A+B, 2026-12-06 20:20Z). Alpha adds ONE route: the answers of Q's own composite episode's A and B
events are held in a buffer and delivered into Q's event at pinned offsets inside the target unit's window. The
mechanism the gate found is two-arrival coincidence on the GOAL row: one GOAL arrival's PSP stays below theta,
two cross it; GREET (any non-target answer) must not excite.

## 1. Buffered delivery (requirement 1: a route change, not a reset change)

Form (ii) (no clear at event start) is dead at 0 of 60 cells, so alpha does NOT touch `reset_context`, the cold
read or the t_post timing. Instead:

- Composite episode: a journaled record naming the problem ids (A, B, Q) and, once they exist, the event ids of the
  A event and the B event whose answers feed this Q event. A and B events come first in the journal; the Q event
  row names them.
- Packet buffer: when the A (or B) event of an open composite episode emits its packet (today
  `packet = (answer, clock + t_post)`, posed_problem.py `_pose`), the route also records `(part, answer)` in the
  composite episode's buffer. The time of the packet is NOT carried: only which answer was given.
- Delivery: Q's event starts from the cold port (ruling H as amended, section 4) and then receives, for each part p,
  one arrival per return row whose source is `p:answer` at RELATIVE offset `a_p` (section 2). The offset is stored
  and handed to `context` as a relative value, never as `start + a_p` (absolute floats would round at large clocks;
  red R-OFFSET-EXACT: the context entry equals `a_p` byte for byte at a clock of 2^40).
- P4b: the Q event row records the delivered `(source, offset)` list; replay applies the recorded list and never
  recomputes it from A's or B's replayed answers (red R-DELIVERY-REPLAY: a planted change to A's replayed answer
  leaves Q's replayed delivery unchanged and is reported).
- One buffer per composite episode, cleared when Q's event consumes it or the episode is reset. A Q event with a
  missing part is refused, not read with one arrival (red R-PART-MISSING).

## 2. Pinned delivery offset (requirement 2)

- PIN: `(a_A, a_B) = (2, 2)`. Every one of its nine +/-1 shifts lies inside 1..10 x 1..10 (the gate's PASS set);
  robust normalised margin 0.0701 (9.0x the floor 0.00775), exact 0.0833 (grid.json). Equal ticks make the read
  order-free by construction: which part answered first does not change the offsets.
- Not (1,1): its best margin (robust 0.0765) is checked on only 4 shifts, because offset 0 lies outside the gate.
- The +/-1 margin is kept: the build carries R-SHIFT, a planted-witness check at all nine shifted offsets.
- Window: the gate used a window of 12. Offsets 11 (fragile) and 12 (no witness) are window-edge arithmetic, so the
  pin holds only for a target unit with window 12. Any other window re-runs the gate script for that window before
  use (cheap, planted LP).

## 3. Witness, label count and code pins (requirements 4, 6, 7)

- Witness: Q's composite target unit u has return rows `A:GOAL -> u` and `B:GOAL -> u` with weight w_G, and every
  other source row `p:L -> u` (L != GOAL) at w <= 0. The unit fires at step `max(a_A, a_B) + 1 = 3` only when both
  GOAL arrivals are delivered.
- Feasible w_G at the floor, w_R = 0, frozen-code drive 0. The gate's verdict tests m / W_MAX >= 0.031/4, so the
  ABSOLUTE margin is m = 0.031:
  - upper end (binding: a single GOAL arrival silent at its peak, step a+1): `w_G e^{-1/8} <= 1 - m`, so w_G <= 1.098;
  - lower end, exact (binding: GG fires at step 3): `2 w_G e^{-1/8} >= 1 + m`, so w_G >= 0.584;
  - lower end with the nine shifts (binding: GG at the step after the later arrival, worst shift (1,3)/(3,1)):
    `w_G (e^{-3/8} + e^{-1/8}) >= 1 + m`, so w_G >= 0.657.
  - Interval at (2,2): 0.584-1.098 exact, 0.657-1.098 with shifts.
  - CORRECTION (dated 2026-12-06, r1, A+B item 1): r0 printed 0.571-1.124 / 0.642-1.124. Those figures used 0.00775
    (the normalised floor) as an absolute margin. Superseded by the figures above.
- Frozen-code drive: a real born unit also has `w_in . psp(ranks)` from Q's fixed cue (`_drive` base term). The gate
  set it to 0. The row requires the recorded base drive `b(t)` of the actual target unit on Q's cue to be folded
  into the interval (fire: `b(3) + 2 w e^{-1/8} >= 1+m`; silent: `max_t b(t) + w psp(t-2) <= 1-m` and
  `max_t b(t) <= 1-m` with no arrival), computed before the learnability run. If no interval is left, alpha is
  refused for that unit.
- (r1, A+B item 3) The pin is RE-DERIVED after b(t) is folded in: the gate's nine-shift check runs again at (2,2)
  with the unit's recorded b(t). If (2,2) then fails the floor, the gate re-runs for that unit (frozen grid). The
  offset is never nudged by hand.
- Label count (6): with K answers, the row covers only the AND of ONE shared target label (GOAL). An OR, or a
  different label per part, needs its own gate row first. Today every source has one Dale sign
  (`source_signs`); a + source can never go below 0 (`clip_to_sign`), so "<= 0" on a + source means exactly 0.
- Code pins (PR 44 e1ba3a34 = PR 23 lines): `_psp` is 0 for dt <= 0 (grown_code.py 69-70), `_drive` adds
  afferents as `w * psp(t - arrival)` (78), `latency` fires at the first t in 1..window with drive >= threshold
  (83-85). Alpha changes none of them; if any changes, a red is owed (R-CODE-PINS: the planted witness fires at
  step 3 exactly and is silent on one arrival).

## 4. Ruling-H amendment (requirement 3), proposed wording

"A judged read starts from an empty-arrival port. A judged COMPOSITE read then receives exactly its own composite
episode's recorded buffered packets at the pinned offsets, and nothing else; no teaching carry enters it. Held reads
of solved non-composite actors stay cold, unchanged. A held read of a solved composite problem is composed of cold
held reads: the parts' held answers (learning off, `read_held` each), delivered to Q's cold held read at the pinned
offsets." Gate 10's `posed_keys` stays on empty arrivals for non-composite actors; a composite actor's key must
include the delivered packets.
- RULED (A+B Q4): posed diagnosis on a composite actor is REFUSED (fail-closed) until a composite gate-10 key is
  designed (owed design row). Consequence (r1 item 7): rung C's C2 (grow only when needed) stays blocked until that
  key exists. The route build and the learnability check may go ahead without it.

## 5. Problem-keyed sources and the shared clock (requirement 3, earlier facts)

- Sources become `problem_id:label` for composite rows. Today `_join` requires one bare-label source vocabulary per
  population. Proposal: composite rows live in the composite actor's own factory under keyed sources; bare-label rows
  keep today's meaning (own actor's answer). A join that would mix a keyed row with a bare row of the same label on
  the same target is refused.
- Shared clock: not needed for this route. The offsets are relative to Q's start, and order comes from the journal
  (A and B events before Q's event). The earlier "shared clock" fact (20:20Z answer) is superseded for alpha by this
  line; it still applies to any route that carries packet TIMES across actors.

## 6. Return-weights retention (requirement 3; owed line fe7020af)

- Composite rows are keyed to `A:` and `B:` sources and target Q's unit, so only Q's composite teach events deliver
  arrivals on them. No other actor's teaching can train them (its packets carry other sources).
- When Q is solved, its freeze set holds u, and `_pose` already masks rows whose target is frozen.
- A's and B's own held reads stay cold and never pass a composite row. This answers fe7020af for composite rows.
  It does NOT answer it for bare-label rows, where that owed line stands.
- u is a population unit and drives every read through the pool feed (2d-i R-ALL-DRIVE). The existing admission
  check GATE10_HELD_SILENCE (u must be silent on every solved actor's taught items, cold) applies at its admission
  unchanged.

## 7. Learnability check (requirement 5): before any claim, pre-data

- Fixture: planted parts A and B with recorded answer streams (no learning in the parts), Q with one target unit u
  of window 12 and its recorded base drive, rows for every source `p:L` (K labels each). Q's label = GOAL iff both
  parts answered GOAL (one shared target label, 3).
- Teaching: Q composite episodes over the four answer combinations, R-STDP on the return rows only (the existing
  rule and third factor; no new constant), a fixed epoch count named before the run.
- PASS RULE (r1, A+B item 2): on EVERY fixture seed, the learned (w_G, w_R) pair lies inside the joint feasible
  polygon at m = 0.031 with the nine shifts. The polygon is written pre-data, drawn after b(t) is folded in
  (section 3). "Non-target rows exactly 0 at every teach step" is REPORTED as a fact; it is not a pass condition.
  If a non-target row is ever above 0, the report gives its largest value and, as a separate fact, whether the
  learned pair stayed inside the polygon (B, 20:56Z).
  Starting values for all K rows are pinned in the intents commit. Seeds come from a board line (G3 never proposes
  numbers). Intents get their own commit before the run (B, 20:07Z).
- Any family with K > 2 needs its own polygon, one axis per non-target row, before any claim.
- RULED (A+B 20:56Z, Q1): L1. Every K-label row exists, and learning must find the label (the alternative L2, a
  wiring predicate that creates only the `p:GOAL` rows, is not used).

## 8. Scale and restore compatibility (requirement 3)

- Scale: per composite problem, rows = parts x K x targets (2 x 9 x 1 = 18 on the fixture). The buffer holds O(parts)
  entries per open episode, and delivery adds O(parts x K x targets) context entries per Q event. Rows exist only for
  declared compositions, so at a population of millions of units the cost grows with compositions, not with
  population size. The episode view is already sparse (SparseRows).
- Restore: the composite episode record and buffer are new carrier fields under a new actor schema version
  (`g9.posed.actor.composite.v1`). An older build refuses the new schema; a new build reads every old carrier with
  an empty buffer and no composite rows (red R-RESTORE-OLD: today's carriers restore byte-identical). A carrier
  saved mid-composite-episode restores its buffer; a buffer naming events the journal lacks is refused.

## 9. What this row does not license

- No Brain use, no live path, no claim until the gates below are met. The first Brain use of composite delivery
  needs Luan's yes.
- Gates: the ruling-H amendment confirmed by A+B; the learnability check passing; the composite gate-10 key
  designed, or posed diagnosis refused on composite actors; R-OFFSET-EXACT, R-DELIVERY-REPLAY, R-PART-MISSING,
  R-SHIFT, R-CODE-PINS and R-RESTORE-OLD green.
- The end-to-end claim (Q's READER answers correctly from u's firing through the pool feed) belongs to the rung C
  criterion, not to this row. Alpha shows only that the return port can carry an AND once re-timed, and that its
  weights can be learned.

## Questions for A+B

All four answered by A+B 20:56Z: Q1 L1; Q2 (2,2); Q3 corrected in section 3 (absolute m = 0.031); Q4 refuse.

## 10. r1 folds (A+B 20:56Z), the items not edited in place above

- Item 4, composite retention: the solved composite's held digest includes each part's held digest. Any part change
  (retire, re-pose, refused trial) triggers a composite held check. Red R-PART-CHANGE: a planted part change is
  caught by the composite held check. The retention claim is stated as "Q rows masked + every part retained",
  never Q alone.
- Item 5, the delivered answer is the label the part's readout ACTUALLY selected in that episode (`learner.respond`
  -> the packet's answer, the same value `_pose` emits today). Red R-NO-EXPECTED-LABEL: a static scan plus a planted
  case show that no code path can deliver the part's expected label (`turns[-1][2]`, `shifted_label`) or any
  teaching target.
- Item 6, one-way door: an older build refuses a `g9.posed.actor.composite.v1` row by its exact field set (not by a
  version string alone). Red R-COMPOSITE-DOOR: an older-build reader, loaded through `git show`, refuses it.
- Item 8, scope: 2 parts, AND, one shared target label, window 12. Anything else needs its own gate cells first.
- Item 8, scale: the cost per composite read is O(sum of the parts' cold held reads), recursive for nested composites.
  Keyed rows number parts x labels x targets per composite. Bare rows outside composites stay under the owed line
  fe7020af.

## 11. Build, piece 1 (2026-12-06, A+B 20:57Z: route + learnability intents confirmed for build)

Cloud scratch only. No live path, and no composite row written to any live home (that is Luan's call, r1 cond. 3).
- `grown_code.GrownReturnPort`: `context(..., delivered=())` adds each delivered packet as `(float(offset), w)` on
  every row of its source, relative, exact; `apply(..., delivered=())` sets those rows' `pre = start + offset`
  before this event's post, so a crossing pairs causally (R-STDP on the delivered rows only). Code-pin lines
  69-85 unchanged.
- `posed_problem`: `COMPOSITE_SCHEMA`, `COMPOSITE_OFFSETS = (2, 2)`, `COMPOSITE_WINDOW = 12`, `composite_sources`.
  The bind factory takes an optional `composite = {parts, offsets}`. The offsets must equal the pin, the parts must
  be two distinct other registered problems, every unit must have window 12, and the actor may not join a shared
  population (r1 build scope). `source_signs` covers the own labels plus every keyed `part:label`. A composite
  pose carries `part_events` + `delivered` together; `validate_effect` requires exactly one packet per part, keyed,
  at the pinned offset, and refuses `delivered` on a non-composite actor. `read_held(parts=)` delivers the parts'
  answers. `posed_keys` refuses composite actors (Q4). The carrier schema is `g9.posed.actor.composite.v1`.
- `Brain`: `_g9_composite_fill` (live door only; trial and bracket refused) builds `delivered` from
  `_g9_answers` (the answers the parts SELECTED, recorded live after `apply` and on replay after `_effect`; the
  last 4,096 events are kept). A caller-supplied `delivered` is refused. `compose_held_read` = the parts' cold held
  reads delivered into Q's cold held read. `learn_part_d_episode` / `read_part_d_episode` take `part_events=`.
- Reds: `tests/test_g10_alpha_route.py` (22): R-OFFSET-EXACT (clock 2^60), R-SHIFT (all 9 shifts), R-CODE-PINS,
  refused packets, R-PART-MISSING, R-NO-EXPECTED-LABEL (planted readout answer ARM + static), R-DELIVERY-REPLAY
  (static + planted answer book), the H amendment (planted carry does not reach a judged composite read; port left
  as found), the composite held read, the gate-10 refusal, non-composite schema unchanged, composite carrier
  round trip, R-COMPOSITE-DOOR (1404bca4 refuses the bind by factory fields, the pose by pose fields, the carrier
  by schema), R-STDP pairs only the delivered rows. Regression: 173 posed/port/band tests and 29 pool-marked port
  goldens pass.
- Disclosed limits of piece 1:
  - R-COMPOSITE-DOOR: the older build refuses a carrier by its schema string, not by an exact field check. Older
    builds cannot be changed; the exact field-set door holds for the bind row and the pose rows.
  - A composite event may name only part events whose answers this process saw, live or replayed after the last
    checkpoint, within the last 4,096. Otherwise it is refused (COMPOSITE_PART_MISSING), never guessed.
  - OWED piece 2 before any composite retention claim: R-PART-CHANGE. The solved composite's held digest includes
    the parts' held digests, and a part retire, re-pose or refused trial triggers a composite held check.
  - R-RESTORE-OLD is covered by the unchanged suites above. It is not a separate byte test.
- Piece 1 CONFIRMED by A+B (21:12Z). Owed lines (dated 2026-12-06, A+B 21:12Z):
  - (a) Before first live use, the door fills parts from `compose_held_read` on demand, not from the last seen
    event. Until then every composite result states "parts presented in this process", and the scale line names
    the restart-tail refusal (a part event older than the last checkpoint, or outside the last 4,096, is refused).
  - (b) No composite teaching on a live brain until the trial path supports composite actors (today only the masks
    and the freeze protect earlier problems). Together with R-PART-CHANGE, this is a precondition for any retention
    claim.
  - (c) DONE in `test_r_composite_door...`: the older build's `PosedActor.restore` checks the schema string first
    ("complete actor carrier") and raises before any actor is staged, so it restores nothing (git-show reader,
    1404bca4).
- `composite_polytope_misses` (posed_problem.py): the INTENTS section 3 inequalities as code, plus a red that the
  symmetric slice reads 0.657-1.098 and that both starts fail (S-high: GR/RG fire; S-low: GG does not fire).

## 12. Piece 2, R-PART-CHANGE: build choices and red intents (committed before the reds run, B 20:07Z)

Build (on PR 23, after this commit):
- `Brain.composite_held_digest(q)` = sha256 of [Q's `held_digest()`, [[part, part's `held_digest()`] per part]].
  Any part change moves it (sec 10 item 4).
- `Brain._g9_composite_probe(q, copies)`, the composite held check. A fixed probe set: each episode i of Q's
  first teach epoch at Q's seed; part p reads its own first teach epoch's episode i mod its length, labels
  stripped, cold (`read_held`); Q reads cold with those answers delivered.
  - It compares ANSWERS, not correctness: Q's taught label is not the AND of the parts' planted answers in general,
    so any changed answer counts. This is stricter than the retire guard's "held then lost".
  - `copies` puts staged part actors in place of the live ones.
  - DISCLOSED CHOICE: the pairing "episode i with episode i mod len" is G3's, for A+B.
- Triggers:
  - Retire: `retire_posed_unit` on a part of a SOLVED composite runs the probe live vs staged (the part's retired
    copy; on a shared population, the staged population's part actors). Any changed answer is REFUSED with a
    `retire_refused` row "composite held items changed", naming the composite and the changed indexes. No field
    is added to the accepted retire row (schema unchanged).
  - Re-pose and refused trials: growth reaches a part only through the trial path. `_g9_trial_open` therefore
    REFUSES a trial whose slice holds a part of a solved composite: "COMPOSITE_PART_TRIAL". This stays until owed
    line (b) adds composite actors to the trial's held set. It is fail-closed: a refused or discarded trial then
    cannot occur on such a part at all.
  - Teach: a solved part takes no teach (G9_SOLVED_FROZEN).
  - OPEN for A+B: an UNSOLVED part under a solved composite can still be taught directly. r0 does not refuse it.
    The proposal is to refuse a composite `solved` op unless every part is solved (not built).

Red intents (tests/test_g10_alpha_route.py):
1. R-PART-CHANGE-DIGEST: the composite digest changes when one part's `held_digest` changes, and is equal when
   nothing changed. Q's own digest alone does not move in that case.
2. R-PART-CHANGE (planted, sec 10 item 4):
   - Fixture: a SOLVED composite. The parts answer GOAL live (planted on the instance), and Q's held read is
     planted as the AND of the delivered answers.
   - Change: a part retire whose staged copy answers GREET.
   - Expected: REFUSED "composite held items changed", the unit kept, a `retire_refused` row naming Q.
   - Same fixture with the staged copy answering the same: the retire is accepted.
   - Mutant: with `_g9_solved_composites_of` returning [], the planted change retires (the red depends on the
     check).
3. R-COMPOSITE-PART-TRIAL: a trial open on a part of a solved composite is refused. On a part of an UNSOLVED
   composite it opens, and is then discarded.
4. The probe is read-only: the live actors' state_dicts and port states are equal before and after a probe.
- BUILT (2026-12-06): brain.py `composite_held_digest`, `_g9_solved_composites_of`, `_g9_composite_probe`, the
  retire hook and the `COMPOSITE_PART_TRIAL` refusal. Reds 1-4 pass (6 cases). Retire fixtures use a BORN part A
  (a constructed control retires nothing) and a constructed part B. Regression: 45 pass across the alpha route,
  2d-ii, trial door and t6c retire.

### 12a. Piece 2 folds (A+B CONFIRMED d78f568d, 21:46Z), BUILT

- **Solved rule.** A composite is marked solved only when EVERY part is solved at that moment
  (`Brain._g9_composite_solved`, live door). Otherwise it is refused: `COMPOSITE_PARTS_UNSOLVED: [parts]`.
  Posing and teaching with unsolved parts stays allowed; only the mark is refused.
  - The solve row carries `composite_solved = {parts: {p: {solved, digest}}, probe: [answers]}`, its baseline,
    recorded and never recomputed. `_effect` stores it in the actor factory (carried in every carrier). posed_source
    types it.
  - The learnability fixture (tests/alpha_learnability.py) marks NOTHING solved, neither parts nor Q. It never
    emits a solved row, so the rule is not exercised there (disclosed).
- **Retire compare as ruling F** (union):
  - Refused if any probe answer after the retire differs from the solve baseline OR from the live probe just
    before it.
  - A baseline answer already changed live is a RETENTION LOSS FOUND: its own `retention_loss_found` field on the
    refusal.
  - No baseline (solved with no composite solve row) is refused: "no solve baseline".
  - As before, it compares answers, not correctness.
- Reds (tests/test_g10_alpha_route.py, all pass):
  - the planted change: wrong to another wrong on a part item. The part's own guard passes and the composite
    check refuses. The no-change case retires;
  - mutant;
  - loss-found;
  - no-baseline;
  - unsolved part never marked solved, naming the part, with the baseline digests equal to the parts' held
    digests;
  - A's owed red, posed leg: a solved part refuses posed teach and the digest holds.
  The retire fixtures now solve through the door.
- OWED (A): the chat / sleep / bout legs of "plain teaching on a solved part". They teach the chat learner, not
  the posed actor. The red is owed: the composite digest unchanged across a chat turn, a sleep replay and a bout,
  when those paths are wired to posed actors.

## 13. Owed line (a): on-demand part fill, DESIGN r0 (draft, 2026-12-06, G3; no build until A+B confirm)

Problem: today a composite teach/read names part EVENT ids, and the door fills `delivered` from `_g9_answers`
(answers seen in this process, last 4,096). After a restart, or past 4,096 events, the event is refused
(COMPOSITE_PART_MISSING). Owed line (a) asks the door to fill on demand from the parts' cold held reads, as
`compose_held_read` already does for the held read.

Proposal (smallest change; no new journal field, so no new schema door):
- New live form: the caller passes `part_turns` (one label-free episode per part, in part order) through
  `learn_part_d_episode` / `read_part_d_episode(part_turns=...)`. `part_turns` is an API argument, not a pose
  field. The live door (`_g9_composite_fill`, live only, as today) runs `self._g9_actors[q].read_held(turns)` for
  each part (cold, learning off, no event, every carrier rolled back), then writes the pose's existing fields:
  - `delivered` = [[f"{q}:{answer}", offset] ...] (as today);
  - `part_events` = [f"held:{q}:{sha256(turns)[:16]}:{held_digest(q)[:16]}" ...]: provenance (which episode,
    which part state), checked as a non-empty str exactly as today.
- Replay applies the recorded `delivered` and never re-reads the parts (P4b, as today). The provenance string is
  not looked up on replay.
- The event-id form stays for dev drivers (the learnability driver uses it) and keeps its label "parts presented
  in this process" and its restart-tail refusal. Results from the on-demand form drop that label.
- Refusals: labels in `part_turns` must be None (R-NO-EXPECTED-LABEL); exactly one episode per part; a part that
  is itself composite is refused (COMPOSITE_PART_COMPOSITE: r1 scope, one level); passing both `part_turns` and
  `part_events` is refused.

Reds (intents in their own commit before the run, B):
- R-FILL-HELD: the delivered answers equal each part's `read_held(turns)` answer, for planted part answers.
- R-FILL-COLD: each part's `held_digest`, `snapshot()` and port episode view are byte-equal before and after the
  fill; no journal row and no `_g9_answers` entry come from the fill reads.
- R-FILL-RESTART: after a restart (save, new Brain over the same home), an on-demand composite teach succeeds,
  where the event-id form names a pre-restart event and is refused (both in one test).
- R-FILL-REPLAY: replay of a journaled on-demand row applies the recorded `delivered`; a planted part whose
  answer changed after the row is NOT re-read (the replayed delivered stays the recorded one).
- R-FILL-REFUSED: labels present, wrong episode count, composite part, both forms.
- R-FILL-EQUALS-COMPOSE: for a solved composite, the on-demand judged read's answer equals
  `compose_held_read(q, part_turns, turns)` on the same state.

Cost line: two extra cold part reads per composite event (each = one held read: reservoir fork + one episode).
At scale this is O(parts) reads per composite event; no table grows with history (the 4,096 answer table is not
used by this form).

Questions for A+B:
- Q1: keep the event-id form for dev drivers (recommended), or retire it live and move the driver to `part_turns`
  (that would change the learnability driver after its intents)?
- Q2: provenance in `part_events` (recommended, no new field) vs a new `part_turns` pose field (full audit of the
  part inputs, but a schema door and an older-build refusal red)?
- Q3: should an UNSOLVED part be allowed to feed a composite teach on demand (today's event-id form allows any
  recorded answer)? Recommended: allowed for teaching (learning needs it), with the part's solved status recorded
  in the provenance; a composite SOLVE already needs every part solved (piece 2).

## 13a. Owed line (a): A+B union (22:36Z) folds, build choices and red intents (own commit before the reds run, B)

Census of `part_events` readers (Q2 condition 1), at PR 23 d262a335:
- `posed_problem.posed_source` (current and every older composite build, 49b735a0 on): shape only (two non-empty
  str). It never resolves a value.
- `Brain._g9_composite_fill` (live door, current): resolves each value as an event id in `_g9_answers`.
- `PosedActor.read_held` (current): writes `"held:<q>"` values on its own internal, never-journaled read.
- Replay (`_g9_replay_event` -> `_effect`): applies the recorded `delivered`; never resolves `part_events`.
- FINDING: an older composite build (49b735a0 .. 5786bdc9) would ACCEPT a held-form value in `part_events`
  silently (shape only). So under the Q2 condition the on-demand form takes a NEW FIELD, not `part_events`.

Build choices:
- On-demand form: pose field `part_reads` = [[q, sha256(json(turns))[:16], held_digest(q)[:16]], ...] in part
  order, travelling with `delivered`, instead of `part_events`. A composite pose carries `delivered` plus EXACTLY ONE
  of `part_events` (dev event-id form) / `part_reads` (on-demand form). Older builds refuse `part_reads` by their
  exact pose-field set ("pose fields").
- Every composite TEACH row also carries `part_solved` = [bool per part], filled by the door from
  `self._g9_actors[p].reader.solved is not None` (the solved state), never from a label. Required on composite teach
  rows; refused on reads and on non-composite rows. Older builds refuse it by field set (one-way door; no live
  composite rows exist, census 0).
- LIVE HOME (resolved by `substrate.home.assert_not_live_home(home())`, a persisting brain only; a brain whose
  home check raises counts as live, fail-closed): the event-id form is refused (COMPOSITE_EVENT_FORM_DEV_ONLY), and
  a composite teach with any unsolved part is refused (PART_UNSOLVED: [parts]). Elsewhere (dev drivers, throwaway
  homes) both are allowed; dev results with an unsolved part carry "unsolved parts fed" and are reported split by
  "parts solved" / "some part unsolved" (read from `part_solved`).
- A `held:` value passed in `part_events` to the door is refused by name (COMPOSITE_HELD_IN_EVENT_FORM), never
  looked up as an id. `read_held`'s internal `held:<q>` values never reach the door.
- `part_turns` labels must be None; exactly one episode per part; a composite part is refused
  (COMPOSITE_PART_COMPOSITE); `part_turns` with `part_events` is refused.
- Scale line: one level only, nesting refused. Cost = 2 cold part reads per composite event. If nesting is ever
  allowed, the cost becomes section 8's recursive sum.

Red intents (tests/test_g10_alpha_fill.py):
- R-FILL-HELD, R-FILL-COLD, R-FILL-RESTART, R-FILL-REPLAY, R-FILL-REFUSED, R-FILL-EQUALS-COMPOSE (sec 13).
- R-EVENT-FORM-LIVE: on a home that `assert_not_live_home` refuses (planted), the event-id form is refused by name;
  on a throwaway home it is accepted.
- R-PART-UNSOLVED-LIVE: on the planted live home, a composite teach with an unsolved part is refused
  (PART_UNSOLVED); on a throwaway home it is accepted and its row carries `part_solved` with False.
- R-PART-SOLVED-FROM-STATE (static + planted): the door's `part_solved` reads `reader.solved` only; a part whose
  answer matches its expected label but is unsolved records False.
- R-HELD-NEVER-ID: a `held:` value in `part_events` at the door is refused by name; static: the door's id lookup
  is behind that refusal.
- R-OLD-BUILD-REFUSES: the 5786bdc9 posed_source (git show) refuses a row with `part_reads` and a row with
  `part_solved`.

## 13b. Owed line (a): build record (2026-12-06, G3)

- Code: `Brain._g9_on_live_home` (shared guard `assert_not_live_home(home())`, persisting brain only, any raise =
  live); `Brain._g9_composite_fill` rewritten (on-demand `part_turns` -> cold `read_held` per part -> `part_reads` +
  `delivered`; dev event-id form behind the live-home refusal and the `held:` refusal; `part_solved` on every
  composite teach from `reader.solved`; PART_UNSOLVED on the live home; COMPOSITE_PART_COMPOSITE);
  `learn_part_d_episode` / `read_part_d_episode(part_turns=)`; `posed_problem.posed_source` accepts exactly one of
  `part_events` / `part_reads` with `delivered`, and `part_solved` on composite teach rows only;
  `posed_problem.label_free_episode` (the label refusal sits in a helper so the existing static red
  R-NO-EXPECTED-LABEL keeps its scan of the fill unchanged; the helper only refuses labels, disclosed).
- Reds: tests/test_g10_alpha_fill.py, 18 (the 11 named in 13a, R-FILL-REFUSED split in 5 cases, plus the
  live-home reading red). Mutant check: removing the two live-home refusals fails R-EVENT-FORM-LIVE and
  R-PART-UNSOLVED-LIVE.
- Disclosed fixture choices: the "live home" in the door reds is planted on `brain._g9_on_live_home` (planting the
  shared guard for a whole teach also refuses the throwaway home's own writes); the guard reading itself has its
  own red with the guard planted only around the reading. R-FILL-RESTART is an in-process restart (close, new
  `make_brain` over the same throwaway home), not an OS restart. R-FILL-EQUALS-COMPOSE runs on an unsolved
  fixture.
- Regression: 785 related tests pass; 3 fail, the same 3 that fail at HEAD (routed). Pool-marked posed/trial
  goldens: 29 pass (serial).
- Results from the on-demand form drop "parts presented in this process"; the event-id form keeps it. The
  learnability driver keeps the event-id form (dev).
- Folds (A+B 22:51Z, owed line (a) CONFIRMED at 882db535): red that `_g9_on_live_home` agrees with
  `assert_not_live_home` on the throwaway home and on the throwaway planted as the live home (planted on
  `home._default_live_home`, only around the reading); OS-restart red: a fresh process boots from the journal,
  holds Q byte-equal and scans the same `delivered` and `part_reads` byte for byte. 20 reds in the file.
