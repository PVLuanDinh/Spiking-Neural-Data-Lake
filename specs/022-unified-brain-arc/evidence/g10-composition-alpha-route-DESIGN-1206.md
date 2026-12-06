# G10 rung C, alpha route (cross-problem composition): DESIGN r0, draft only, no build (2026-12-06)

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
- Feasible w_G at m = floor, w_R = 0, frozen-code drive 0 (G3's arithmetic, for A+B to check against B's "about
  0.58-1.10 at (1,1)"):
  - exact at (2,2): `(1+m)/(2 e^{-1/8}) <= w_G <= (1-m)/e^{-1/8}`, i.e. 0.571 to 1.124;
  - with the nine shifts: the fire-step drive is weakest at a 2-tick spread, so the lower end is
    `(1+m)/(e^{-1/8}+e^{-3/8})` = 0.642, giving 0.642 to 1.124.
  - The difference from B's figure is not resolved here. The build pins the interval that A+B confirm.
- Frozen-code drive: a real born unit also has `w_in . psp(ranks)` from Q's fixed cue (`_drive` base term). The gate
  set it to 0. The row requires the recorded base drive `b(t)` of the actual target unit on Q's cue to be folded
  into the interval (fire: `b(3) + 2 w e^{-1/8} >= 1+m`; silent: `max_t b(t) + w psp(t-2) <= 1-m` and
  `max_t b(t) <= 1-m` with no arrival), computed before the learnability run. If no interval is left, alpha is
  refused for that unit.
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
include the delivered packets (owed: gate 10 has no composite key today, so a composite actor's posed diagnosis is
refused until that is designed).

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
- Pass, on EVERY fixture seed: both target rows inside the A+B-confirmed feasible interval for (2,2) (section 3,
  base drive folded); every non-target row <= 0 (on + sources: exactly 0). Seeds come from a board line (G3 never
  proposes numbers). Intents get their own commit before the run (B, 20:07Z).
- Open choice for A+B (Q1): (L1) every K-label row exists and learning must keep the non-target rows at 0 (the
  learnability claim covers label choice), or (L2) a wiring predicate creates only the `p:GOAL` rows (planted label
  choice; only magnitude is learned). G3 recommends L1: under L2 the composition's label is given, not learned.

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

- Q1: L1 or L2 (section 7).
- Q2: the pin (2,2), or another cell with nine in-range shifts.
- Q3: the feasible interval. G3 gets 0.571-1.124 exact and 0.642-1.124 with shifts at (2,2); B gave about
  0.58-1.10 at (1,1). Which constraint set is binding?
- Q4: the composite gate-10 key. Is refusing posed diagnosis on composite actors acceptable until it is designed?
