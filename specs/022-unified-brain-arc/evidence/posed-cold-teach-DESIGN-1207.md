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
