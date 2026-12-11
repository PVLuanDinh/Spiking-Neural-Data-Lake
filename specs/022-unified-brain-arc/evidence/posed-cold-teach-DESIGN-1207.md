# Posed teach on the certified (cold) key: dated amendment to the posed-problem definition

Dated 2026-12-07. Design r0, NOT BUILT, dormant when built. Author: G3 thread (PR 23). Ruled by A+B
(relayed by the coordinator 19:32Z, under Luan's standing delegation): option (b) "teach as certified";
(a) "certify as taught" rejected, because it would license growth from a measurement artefact.

Evidence: `label-margin-v2-diag/README.md`, last section (PR 23 70d422a6). On dev seed 0's staged state, the
reader was taught on 9 distinct warm codes and only 1 matched a held-read key. The held keys alone certify
SEPARABLE_IN_CONE (0.377). Held keys plus the taught codes certify CAPACITY_IN_BAND (0.177).

## 1. The amendment (definition)

A posed **teach** deposits on its item's **cold held-read features**. The key comes from the same function the
held read uses. "Solved on the held read" then measures what was taught. Today the teach deposits on the warm
episode code, which carries return arrivals, while the certificate and the held read use the cold code
(ruling H).

- Plain actor: the teach's reader answer and its reader deposit use the features computed under the cold
  context that a `read_v: 2` read uses. That context is: a fork reset as for any event, the port with
  pending/pre/post empty, and the port and actor clock restored afterwards. Features come through
  `_turn_features`, the read's one implementation.
- Composite actor (ruling H): the parts' cold held reads feed the cold teach read. The door's `delivered`
  fill comes from `compose_held_read` (owed line (a), already built). The composite teach then reads cold
  exactly as `read_held(turns, parts=...)` does.
- One implementation. The cold block in `_effect` (now gated on `read_v == 2`) moves into one helper,
  `_cold_context()`. `read_v: 2` reads and `teach_v: 2` teaches both call it. `posed_keys` keeps its body;
  the byte-equal red (section 4) pins that the two agree.

## 2. What a cold teach changes, and what it does not (Q1)

Recommended (i), "reader cold, rest as today". On a `teach_v: 2` event:
1. Pass 1, cold: the reader's pre-teach answer and the reader deposit (`_reader_label_1a`, or the
   arm's `interact`) use the cold features. The port is restored after, as for a cold read.
2. Pass 2, warm (today's body, unchanged): the port's return-row learning, the unit credit (row (b)) and the
   out deposit (path piece 2) run on the warm episode as journaled today. The reader is not touched in
   this pass. Its respond still runs, because the out_v1 term and the `_g9_capture` seam read it, but its
   answer is not used for the reader step.

Alternative (ii), "all cold": the port and unit learning also move to the cold read. This is smaller code, but
it changes the return-path learning, which has its own signed results. Not recommended in this row.

## 3. Doors and dormancy

- Opt-in factory marker `teach_key: "cold_v1"`. It is set at bind only, immutable for the actor's life,
  and refused at a join whose value differs (as `out_band`). Without it, teaches are warm, byte-identical
  to today.
- Per-event field `teach_v: 2` on a teach, like `read_v: 2`. The live door requires `teach_v: 2` on a
  teach exactly when the actor carries `teach_key: "cold_v1"`, and refuses it otherwise.
- One-way door for replay. A journaled teach without `teach_v` replays warm, with the semantics it was
  journaled under. Replay never upgrades a v1 teach. An actor whose journal holds a `teach_v: 2` teach
  refuses any later warm teach.
- Dormant: `COLD_TEACH_LIVE`. A live home with `teach_key` is refused by name, as READER_BAND_LIVE is. Live
  use needs Luan's yes (it joins the live-restart ask).
- Not on any `_reach_path()` function (PR 59 pin). The helper extraction touches `_effect` and `_pose` only.
  If the build finds that a pinned read-path function must change, it stops and asks (R-B/R-C re-run plus a
  REACH_PATH_PIN bump).

## 4. Reds (own commit, before the build)

1. **Teach key == held key, byte-equal, every item, plain.** On a port actor with grown units and queued
   return arrivals (a warm state, so the red cannot pass vacuously), for every held item:
   `learner.encode(features)` captured at the `teach_v: 2` reader step must be byte-equal to
   `posed_keys(episodes)["keys"][k]` and to the code the `read_held` read encodes.
2. **Same, composite.** On an L3-style composite (AND), the teach key captured with parts delivered from
   `compose_held_read` must be byte-equal to the key of `read_held(turns, parts=cold part answers)`.
3. **Warm control (teeth).** The same fixture without the marker: the teach key differs from the held key
   on at least one item. Otherwise reds 1-2 prove nothing.
4. **Dormant byte-identity.** Without the marker, a teach run is byte-identical to the pre-build head:
   state_dict, journal rows, held_out.v1.
5. **Rest unchanged under (i).** Port rows, unit credit and out deposit after a `teach_v: 2` event equal
   those after the same warm teach. Only the reader neurons differ.
6. **Doors.** The marker is immutable; a mismatched join is refused; `teach_v` without the marker is
   refused; a marker actor is refused a warm teach; replay of a v1 teach stays warm; a live home is
   refused (COLD_TEACH_LIVE).
7. **Port restored.** After a `teach_v: 2` event, pending/pre/post and the clock after pass 1 equal those
   before it.

## 5. Clean re-test (after the build is confirmed; dev, report-only; before any fourth rule)

- Fresh reader (bind-time weights, teach count 0), taught through the built `teach_v: 2` path, not a dev
  patch. Rules: v1, centred, v2 (c), in the minimality order as before. Band on, registered cap, 400 epochs.
- Fixtures:
  - dev seed 0's staged units (PR 58 rows cut after draw:2, P = i.S1C0);
  - ii.twin (L1);
  - the L3 composite AND, on the spent stage A dev seeds 50182-50189.
- Report per run: the verdict, the held-read min lead, the share of items ahead by D1, the epoch first
  solved, and max |w| and on-band count.
- Rule: a fourth rule is drafted only if all three rules fail there. Seeds 50190-50197 stay unread until the
  re-test passes. After that, the unit-source counted run goes ahead by dated amendment.

## 6. Earlier results

Stage B, the label_margin_v1 run, the feed-path and margin results and other posed results stay valid as
recorded, labelled **"taught on warm keys"**. Any of them used for a claim after this amendment is
re-checked under cold teaching first.

## 7. Separate engine finding (A), its own row, not fixed here

The warm teach path collapses the inputs to few codes (9 on dev seed 0's staged state), and those codes
drift away from the cold keys. The live brain answers in warm context. So "solved on the held read" is not
yet "answers correctly live". This row is owed by the encoding and teach-path owner. It is listed in
`docs/handoff/ENGINE-BATTERY-OWED.md` (PR 21) through the coordinator.

## 8. Scale line

Under (i), a cold teach adds one extra read pass per teach event. Cost is about 2x the reader's read per
teach. It is linear in the turns and lines, with no new state beyond one port snapshot per event; the
cold read already pays the same.

## 9. Questions for A+B

- Q1: (i) reader cold, rest warm (recommended), or (ii) all cold?
- Q2: Should the gate of the gated rules use the cold pre-teach answer? Recommended yes: the step is gated on
  what is certified.
- Q3: The marker is set at bind only and is immutable. Is a re-bind needed for existing actors? This is
  recommended, as no actor in a live journal carries it.
- Q4: `posed_keys` reads with `neutered=True`; `read_held` reads with `return_neutered` (default False)
  after `reset_context`. Red 1 checks that they agree on the fixture. If they do not, which one defines the
  key? Recommended: the held read's.

## 10. r1 (A and B confirmed r0 for build, 19:35Z, relayed; their combined answers folded, pre-data)

### 10.1 Q1 principle (B, with A's addition)

Every learned term that enters the cold held read learns on cold features. Anything the cold read zeroes may
stay warm. The deposit sites, read from the code at 7446de9a:

| site | what it learns | enters the cold held read? | key under `teach_v: 2` | why |
|---|---|---|---|---|
| reader step (`_reader_label_1a`, gated rules) | reader neurons | yes (the answer) | cold `learner.encode(features)` from `_turn_features` under the cold context | principle |
| out deposit (`_out_deposit`, composite `out_v1`) | grown units' `out` | yes (`_g9_posed_out` term on the read) | cold ranks + cold afferents (delivered only) | principle (A) |
| unit credit on keyed rows (`_unit_credit` -> `port.apply`, composite) | delivered (keyed) return rows | yes: `GrownReturnPort.context` adds `delivered` rows' weights on a cold read | cold pre (delivered offsets), cold target latencies | principle: delivered rows are NOT zeroed by the cold read |
| read-RPE on other return rows (`port.apply`) | non-delivered return rows | no: arrivals from `pending` are zeroed on a cold read | warm (unchanged) | may stay warm. Under every gated reader (the only readers the marker allows, 10.5) the reward is 0.0, so these rows take no step at all; recorded, not changed |
| unit-source witness training (`trace_train`, `gated_v1`, PR 58) | candidate `w_in` before admission | yes (unit crossings on the read) | `ip.ranks(text)` with no afferents | ALREADY the cold key function: `_turn_features` computes each turn's unit input as `ip.ranks(text)` with the event's afferents, and a cold plain read's afferents are all empty. Red 10 pins the held-read side here; PR 58's driver (`draw`) uses `ip.ranks(text)` and `latency(..., afferents)` default none |

PR 58's SHAM arm reads `p` from `certificate_keys` (posed_keys). Under Q4, `posed_keys` now fails closed when
it disagrees with the held read, so that path inherits the check.

### 10.2 How the build does it (no pinned function changes)

`_effect` and `_effect_read_teach` are on PR 59's `_reach_path()` pin, so the build does not edit them.
- A new `PosedActor.effect(value, *, event_id)` routes a `teach_v: 2` teach to `_cold_teach` and everything
  else to `_effect` unchanged. Its two callers move to it: `PosedActor.apply` (owner path) and the Brain's
  staged effect (`brain.py` ~6534, live and replay). Other `_effect` callers (growth_loop held reads,
  joint_mask_search) never carry `teach_v`. `validate_effect` refuses `teach_v` reaching `_effect` outside
  `_cold_teach`.
- `_cold_teach`:
  1. **Cold pass.** Snapshot the port's episode half (`PORT_EPISODE_KEYS`) and the actor clock and last
     event. Clear `pending`, `pre` and `post`: these are the same three clears as `_effect`'s `read_v == 2`
     block, and static red 11 pins them token-equal. Run `_pose(value)`. This gives the reader step, the
     out deposit and the keyed-row credit, all on cold features, with the gate on the cold pre-teach answer
     (Q2). Restore the episode half and the clocks. The learned half (port weights, reader neurons, units'
     `out`, `out_stats`) is kept.
  2. **Warm pass.** Run `_pose(value)` with a pass flag that makes `_reader_label_1a` and `_out_deposit`
     return at once, and `_unit_credit` return None. The pass flag is only consulted in those three unpinned
     helpers. The episode advances exactly as a warm teach does today: pending arrivals, traces and clock.
     That is the warm context the live brain answers in. `teaches` counts once: the warm pass's increment is
     undone.
- The key capture seam `_g9_key_capture`, in `_pose`, which is unpinned: when present on the learner, it
  appends `(encode(features), ranks, afferents)` for the event. It is read only by the reds, by `posed_keys`'
  Q4 check, and by the re-test. It changes no answer or state.

If A or B prefer one physical implementation inside `_effect`, the build changes pinned functions. That needs
an R-B/R-C re-run and a REACH_PATH_PIN bump on PR 59, routed through the coordinator. Not chosen here.

### 10.3 Q4: the held read defines the key; KEY_MISMATCH

`posed_keys` keeps its body. It then runs `read_held(turns)` per episode with the capture seam and compares
the codes. Any difference refuses as `GATE10_REFUSED: KEY_MISMATCH`, naming the episodes, and the certificate
reads UNRESOLVED through its existing refusal path. It is never re-keyed. It is recorded as a finding in the
re-test. `posed_keys` restores `last_held_afferents` after.

### 10.4 Q3: re-bind and the teach cap

The marker is set at bind only, and actors re-bind to adopt it. A re-bind starts the reader's teach count at
0. So a re-bind could get round TEACH_CAP_V1. Recorded:
- The re-test binds once per run, never re-binds, and reports teach events per bind.
- Any later live use counts teaches across all binds of one problem. That is a line in the live-restart ask
  and is not built here.
- Results from warm-bound actors keep the "taught on warm keys" label.

### 10.5 Scope limit (disclosed)

`teach_key: "cold_v1"` is refused at bind unless `reader_teach` is a gated rule (READER_TEACH_GATED). That
covers v1 (`label_margin_v1`), centred and v2 (c) for the re-test. The reward-path arms (RSTDP_*) keep warm
teaching. Their reader step runs inside the pinned `_effect_read_teach`, and they are out of this row.

### 10.6 Reds (replace section 4; own commit before the build)

1. Plain actor with a port and queued arrivals (warm): for every held item, the teach key captured in the
   cold pass is byte-equal to the `read_held` key.
2. Composite (L3-style AND, delivered from cold part answers): the same.
3. Teeth: the same fixture without the marker. At least one item's teach key differs from its held key.
4. Without the marker, a teach is byte-identical to the pre-build head (state_dict, answer).
5. Out term: in the composite cold pass, the (ranks, afferents) given to `_out_deposit` equal those of the
   item's held read.
6. Keyed rows: in the cold pass, the delivered rows' pre times and target latencies equal those of the held
   read. Non-delivered rows' weights are unchanged by a `teach_v: 2` event under a gated reader.
7. Episode: after a `teach_v: 2` event, the port's episode half and the actor clock equal those after the
   same event's warm pass alone, applied to the post-cold learned state.
8. Doors: the marker is immutable; a mismatched join is refused; `teach_v` without the marker is refused;
   a marker actor gets no warm teach; `teach_v` reaching `_effect` directly is refused; replay of a v1 teach
   stays warm; the live home is refused (COLD_TEACH_LIVE); a marker on a non-gated reader is refused.
9. Q4: a planted disagreement (a held read whose key differs) makes `posed_keys` refuse with KEY_MISMATCH.
   Without the plant it passes.
10. `gated_v1` key: on the plain fixture, every turn's captured unit input in `read_held` is `ip.ranks(text)`
    with all-empty afferents. Each unit's held-read crossing equals `latency(unit, ip.ranks(text), tau)`,
    the training's function.
11. Static: `_cold_teach`'s clears are token-equal to `_effect`'s `read_v == 2` block. `_cold_teach` gets
    features only through `_pose` -> `_turn_features`.
12. The teach count goes up by exactly 1 per `teach_v: 2` event.

### 10.7 Re-test additions (section 5)

- Per problem: how many items' `posed_keys` (neutered=True) and `read_held` (return_neutered False) codes
  differ, and why neutered and unneutered keys differ at all. This goes in section 7, beside A's finding.
- Teach events per bind, with one bind per run (10.4).

## 11. Build record (dormant)

The reds were committed first, at 88821501. The build makes all 20 cases pass (`tests/test_posed_cold_teach.py`).
Across 33 related posed, G9, G10, gate 10 and certificate files, 444 tests pass and 1 fails. That failure,
`test_stack_on_certificate::test_r_form_the_derived_rule_forms_are_unchanged`, also fails on the
pre-build head (stash check).

Built as section 10.2 specifies. No `_reach_path()` function was edited; the PR 59 pin is unchanged.
- `posed_problem`: `TEACH_KEY_COLD`, `COLD_TEACH_V`; `teach_key` bind field, one value, gated readers only
  (TEACH_KEY_GATED); `teach_v: 2` teach rows; `validate_effect` TEACH_V pairing; `PosedActor.effect`,
  `_cold_teach`, `_cold_pass_only`, `_warm_pass_only`; `_teach_pass` flag consulted in `_reader_label_1a`,
  `_out_deposit` and `_unit_credit`; key capture seam and the TEACH_V guard in `_pose`; `posed_keys` Q4
  check (KEY_MISMATCH).
- `brain`: replay calls `actor.effect`; `PosedActor.apply` calls `self.effect`; `learn_part_d_episode`
  stamps `teach_v: 2` on a marked actor; COLD_TEACH_LIVE (first in the door); TEACH_KEY_MISMATCH at a
  composite bind over a bound part with another key.
- `interaction_learning._state_attrs`: `_g9_key_capture` is excluded from learner state. It is a
  session-only seam, like `_g9_reader_clipped`.

Red fixes after the intents commit, all disclosed. Each one keeps its red's assertion.
- r4 and r7 drive off-journal events, so each now rolls the actor back at the end. The teardown guard
  otherwise refused the save.
- r5's spy records only non-warm calls. The warm pass returns before depositing, and r7 checks that.

Mutant: with the three clears removed from `_cold_pass_only`, five cases fail: r1 for both problems, r5, r6
and r11. r2 does NOT fail under that mutant. On this fixture, one planted arrival does not move Q's code,
so r2's byte-equality has no teeth of its own. The composite's cold context is covered by r5
(the out deposit's afferents equal the held read's) and r6 (the cold pass sees no pending arrival).

## 12. A+B GO for the sec 5 dev re-test (19:50Z, relayed), with conditions

### 12.1 Bars, written before any re-test row is read (A)

1. **dev seed 0's staged units, fresh reader.** The bar is **8/8 held items ahead by D1** (the floor), with
   |w| inside the band and the teach count within the cap, by epoch 400. Reported per rule (v1, centred,
   (c)): the held-read min lead and the share of items ahead by D1. Cosine is not used.
2. **ii.twin (L1) and the L3 composite AND on spent dev seeds 50182-50189.** These are compared with Stage B's
   signed numbers: L1 SOLVED-HELD by 360 on 16/16, and L3 16/16. Any drop is reported as a **cost of
   cold teach**.
3. **KEY_MISMATCH counts per problem**, beside the section 7 finding. This includes how many items'
   `posed_keys` (neutered) and `read_held` codes differ, and why.
4. **Decision rule.** If a rule reaches bar 1 on dev seed 0, it goes to its own intents on fresh seeds. If
   none does, a NEW KIND of rule is justified, not another variant of these three.

### 12.2 Fix (a) (B, MEDIUM; closed before the L3 AND arm reads)

Before this fix, `_cold_teach` returned the warm pass's answer, and that answer was post-teach. Teach
answers are recorded (`_g9_record_answer`) and can feed composites through the alpha route.
- Now the **warm pass runs first**. The returned and recorded answer is the pre-teach warm read, as a
  warm teach's packet is.
- The cold pass then runs, with the actor's and port's last event ids set back to those before the event,
  and the post-warm episode half and clock restored after.
- The cold read does not depend on the actor clock. Pending is cleared, delivered packets sit at relative
  offsets, and the pool is reset per event; the clock only stamps the port's interval.

New reds:
- **r13** pins the answer the event returns and the Brain records: it is the pre-teach warm read. Mutant
  check: putting the cold pass back first fails r13.
- **r14** is B's red, owed before signing. The warm pass alone leaves the learned half byte-equal: port
  weights (every row), the reader's state_dict, the units' out and the out_stats. It covers a plain
  actor and a composite out_v1 actor. Teeth: the whole event does move the learned half. On the
  composite, that needs a planted wrong pre-teach answer, because 1a deposits nothing when the answer is
  right.

Disclosed red edits for the new order: r1 and r2 now expect the passes in the order ["warm", "cold"] and
read the cold row second; r6's apply calls are warm then cold; r7 compares the whole event with the warm
pass alone. 23 cases pass.

### 12.3 Owed

- Before any counted run or live claim (A and B): an r2 composite fixture where an arrival moves Q's code,
  and where removing `compose_held_read` fails r2 on its own.
- Scale line (section 8): `posed_keys` now also runs one `read_held` per episode for the Q4 check. That
  roughly doubles its cost.
- The `test_stack_on_certificate` form-hash failure predates this build. It goes on the battery-owed list
  (through the coordinator).

## 13. Re-test set-up (before any re-test row is read)

- **TEACH_KEY_MISMATCH narrowed.** A composite bound under `teach_key` may now sit over a part on a
  reward-path arm (one with no gated `reader_teach`). Such a part cannot carry the key, because of
  TEACH_KEY_GATED, so it keeps warm teaching; any result labels it. A gated part with another key is
  still refused (r8). A new red shows a cold composite over reward-path parts binds. This was found
  because the L3 job's parts are unmarked. The exemption is my edit to my own r0 "join" line, not an A+B
  ruling. Disclosed.
- **L1/L3 driver** `tests/posed_cold_teach_retest.py`. It is stage B's driver with ONE change: every
  gated bind also carries `teach_key: cold_v1`. The L1 tail adds the KEY_MISMATCH count and the actor's
  key. It runs on spent seeds 50182-50189 and is report-only. A dev smoke of L3 on seed 0 read PATH
  SHOWN-HELD in 47 s; that is not a result.
- **dev seed 0 runner** `label-margin-v2-diag/l2_v2dev.py.txt`, mode `builtcold`.
  - It runs in a scratch merge of PR 58 02f46ea5 into this head.
  - The reader is fresh, and the marker is set on the bind-time factory. That equals a re-bind with the
    key (disclosed).
  - The teach stream is unchanged and taught through the built path. The built warm-pass guard wraps
    whichever rule body runs (v1, centred, (c)).
  - It counts cold teach keys that are not a held key, and warm ones.
  - The first launch stopped on the runner's own pass-order assertion, which counted read rows. Fixed
    (it now filters teach passes) and relaunched. Nothing was read.
  - The hook's `posed_keys` passed the Q4 check at dev seed 0's checkpoint, so KEY_MISMATCH = 0 there.

## 14. Owed r2 teeth red built (2026-12-10, G3 runners thread)

Owed by 12.3 (A and B): an r2 composite fixture where an arrival moves Q's code, and where removing the
compose fill fails r2 on its own.
- Red `test_r2b_composite_an_arrival_moves_the_warm_code_and_the_cold_key_still_equals_held`, intents
  commit 287f0f4db; the fixture was then fixed before its mutant checks (disclosed below).
- Fixture: r2's three cold actors; parts' cold held answers planted GREET GREET, so Q's AND unit does
  not fire on what is delivered. Two pending GOAL arrivals on Q's port: one at clock + 2 (due in the warm
  pass; it moves the warm code), one at clock + SPAN + 2 (due in the cold pass; only the clears stop it).
  SPAN = 257, one composite teach event's clock span here, asserted in the red.
- Dev probe finding (scratch, nothing counted), why the intents-commit fixture had no teeth for the
  clears: an arrival due inside the warm pass's span is stale by the time the cold pass runs (the cold
  pass runs at the post-warm clock), so removing the clears changed nothing. The second arrival fixes
  that.
- Asserts: warm code != held code (teeth); cold code == held code with parts GREET GREET.
- Mutants (manual source edits, reverted; r2 and r2b run under each):

  | mutant | r2 | r2b |
  |---|---|---|
  | all three clears removed from `_cold_pass_only` | pass | FAIL |
  | only `pending.clear()` removed | pass | FAIL |
  | only `pre.clear()` and `post.clear()` removed | pass | pass |
  | the door's on-demand fill takes "GOAL" instead of the part's `read_held` | pass | FAIL |

- So r2b has teeth for the pending clear and for the compose fill. The pre/post trace clears are not
  exercised by r2b (r5 and r6 cover the cold context: the out deposit's afferents and no pending
  arrival). r2 is kept as it is.
- tests/test_posed_cold_teach.py: 26 pass.

### 14.1 A + B follow-ups (2026-12-10 09:02Z, relayed): the literal 12.3 mutant, r2c, pre/post clears

- r2c `test_r2c_composite_only_the_fill_makes_the_unit_fire_and_the_cold_key_follows_it` (intents
  a0215e710): parts planted GOAL GOAL, no pending arrival (asserted), so only the door's fill fires Q's
  unit. Asserts: cold code == held code with GOAL GOAL; and that code != the held code with GREET GREET
  delivered. Disclosed edit after the intents commit: the intents compared against a held read with NO
  parts, which `read_held` refuses by name ("composite held read needs the parts' answers"), so the
  teeth compare a fill that does not fire the unit.
- Mutant table (manual source edits, reverted; r2, r2b, r2c under each):

  | mutant | r2 | r2b | r2c |
  |---|---|---|---|
  | M3 fill REMOVED (door delivers no packets) | refused | refused | refused |
  | M3b fill not from the parts' reads, "GREET" constant | FAIL | pass | FAIL |
  | M2 fill not from the parts' reads, "GOAL" constant (sec 14) | pass | FAIL | not run |
  | pending clear removed (sec 14) | pass | FAIL | not run |

  "refused": the literal removal cannot reach the cold pass; the composite pose validator refuses the
  event by name ("composite pose: two part events or part reads, two delivered (source, offset)
  packets, and part_solved on a teach"), so every composite teach red fails by that refusal, not by an
  assertion. The well-formed removals (M3b, M2) are the ones that reach the key; between r2b and r2c
  each fails under one of them.
- Pre/post clears removed (A + B item 2): r5 and r6 PASS. Over tests/test_posed_cold_teach.py,
  tests/test_posed_reader_pa1.py and tests/test_posed_sleep_install.py (77 cases) the only failure is
  the static r11 (the cold pass's clears equal the read_v2 block). Dev probe (scratch, nothing counted):
  on the per_event cold composite, planted pre/post traces stamped inside the cold pass's window leave
  the port weights and the unit's out byte-equal with and without the clears. Reading of the code
  (grown_code `apply`): a per_event actor pairs only times >= the event's start, and the cold pass
  overwrites `pre` for delivered rows and `post` for firing targets before any pairing, so a stale or
  planted trace does not reach the learned half here. Behavioural teeth for the pre/post clears are not
  reachable on this fixture; r11 is the only red that pins them. Asked of A + B: accept r11 as their pin
  (the clears kept as the read_v2 block's equality), or name a fixture where a trace reaches.
- tests/test_posed_cold_teach.py: 27 pass.

### 14.2 12.3 closed (A + B 2026-12-10 09:10Z, relayed); dated line and the pairing-mode refusal

- DATED LINE (2026-12-10): the cold pass's `pre.clear()` and `post.clear()` are DEFENSIVE. They have
  no reachable effect on per_event posed actors (dev probe sec 14.1: planted traces inside the cold
  window leave the learned half byte-equal; a per_event actor pairs only times at or after the event
  start, and the cold pass overwrites `pre` for delivered rows and `post` for firing targets before any
  pairing). Their pin is the static red r11. The pending clear has behavioural teeth (r2b).
- Other pairing modes in the tree: one, the DECAY mode of a pre-marker port actor (factory without
  `trace`: `decay_eligibility` over `tau_e`, pairings across events; `stale_trace_learner`). The live
  door adds `trace: per_event` to every live bind, but a trial bind or a replayed factory as written
  could carry `teach_key cold_v1` without it, and no check refused that. Built (B's first option):
  bind validation refuses `teach_key` without `trace: per_event` by name, TEACH_KEY_PER_EVENT; red r15
  (intents 816a18fa4, before the refusal; it failed before the build). So no cold teach can run in the
  decay mode, and no decay-mode fixture is possible (A's ask, answered by the refusal). Any future
  pairing mode that wants cold_v1 needs this refusal lifted by its own row, with a behavioural red for
  the trace clears first.
- A + B accepted as built: the validator refusing the literal fill removal by name; r2c with its
  disclosed edit; r11 as the pin of the pre/post clears.
- Disclosed red fix after the intents commit: r15 took `_bind`'s own factory, which lacks the
  `teach_key` the bind hook adds, so it never exercised the check; it now takes the bound actor's
  factory. Verified both ways: r15 passes with the refusal and fails with it removed. With the refusal
  in, 102 other cases pass (cold teach, PA-I, sleep install, plant, re-cut nights).
- Replay check (A + B 2026-12-10 09:29Z; checked 2026-12-10): no committed fixture, home, journal or
  spent-run home holds a bind with `teach_key` and no `trace: per_event`, so nothing starts refusing at
  replay. Searched: every tracked file (`git grep teach_key`: code, reds, design notes, the dev scripts
  l2_v2dev.py.txt and tests/posed_cold_teach_retest.py, no data file), every tracked .gz/.json/.jsonl/
  .bin decompressed, and the shared spent-run rows under /mnt/project-files/g3/ and /r2/ (no hit). The
  dev scripts and the retest driver bind through the live door on private brains, which adds the marker;
  the 103 posed reds pass with the refusal in. No intended TEACH_KEY_PER_EVENT refusal exists today.
