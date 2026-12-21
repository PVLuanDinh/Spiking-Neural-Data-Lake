# G3 arm path: one learner's grown port holds several problems' units (design r0, 2026-12-21)

Builder: branch `b-armport` (worktree on PR 102 head d4829a963). PRE-DATA: no seed is read for this; nothing here
sets `taught_problems.BETA` or `POSED_PATH_CHECK` (both stay None). Asked by the G3 thread to unblock the CARRIED
half of amendment (h)'s check (g3-growth-loop.md, amendment (h) points 5, 6, 8 and 11). Lens reviews: the builder
has no tool to start independent reviewers; lenses A and B are owed (the owner runs them).

## 1. What exists today (code at d4829a963)

- `growth_campaign.ArmLearner` (growth_campaign.py:474-696) keeps ONE problem's grown units in
  `learner._g9_context`. `__init__` refuses a learner whose port holds ANOTHER problem's non-empty segment
  (record one-grower-t6-fold-1205.md section 18 line 2); a port of the same problem is free and is wiped.
  `_install(units)` rewrites the whole context with this arm's units only. `segment` = every unit in the context.
- The context's shape is checked by `posed_problem._chat_context` (keys exactly {problem_id, units, afferents,
  t_post_g, out_eligible} + optional out_band; afferents in unit order; one mask row per unit). The chat read
  (`chat_grown_drives`) and deposit (`chat_grown_deposit`) take every unit in it; the deposit honours
  `out_eligible` per unit and label.
- Guard 2 (`grower._taught_mismatch`) compares `loop.learner.segment` with the ledger's births FOR THAT PROBLEM;
  `_guard_taught` rolls a refused batch back with `learner._install(before)`.
- `capacity_certificate.grown_separator` refuses a diagnosis whose units are not exactly the context's units, and
  keeps an output with `out_eligible` False fixed at its current value in its LP.
- `sequence_outcome` (growth_campaign.py:1107) already routes a second arm that carries the first arm's learner
  through `run_held_arm("C1", ...)` (7e668ab7c), but such an arm is refused at construction when the first
  problem solved with grown units ((h) point 11). `run_held_arm` builds `targeted_source`, whose unit ids start
  at 0, so on a carried ledger its first batch would repeat born ids (`Ledger.record_units` refuses them).
- The Brain's posed multi-problem port is built separately (brain._g9_port_join, GrownPopulation.frozen_by): a
  posed deposit writes only the actor's own units (S6, `PosedActor._out_deposit`); with the port on, chat deposits
  are off (R-CHAT-OFF). This design does not touch posed_problem.py or brain.py.

## 2. Decisions (numbered for the lenses)

1. **Named held arms.** `ArmLearner(learner, problem, seed, ..., held_arms=())`. Each named held arm is an
   `ArmLearner` on the SAME committed learner (its fork's `committed is learner`, no trial open), for another
   problem; no problem is named twice. Anything else refuses (ValueError) before any write.
2. **Ownership is bookkeeping (point 6).** Each arm keeps the unit ids it wrote at its last `_install` (`_own`).
   `segment` = the port's units whose ids it owns, in id order. Nothing at read time consults it. It lives in the
   arm, not in the learner (the context shape and the learner's codec are unchanged); the ledger's birth rows
   (`problem_id`) stay the durable record of who posed each unit, and on the arm path a restart rebuilds the
   learner (record section 25 point 2), so nothing needs to survive a process.
3. **Construction.** Every unit already in the port must be owned by a named held arm, or construction refuses
   (nothing written). An arm that names NO held arm keeps today's rule byte for byte: a port holding units of
   another problem refuses (message now says to name the held arms); a port of the SAME problem is free and its
   units are dropped (g4_part_d's copy arms at :659 and :922 rely on this). Held units and a different `t_post_g`
   refuse (the held problems' read time would move).
4. **Provenance.** `problem_id` stays a str. A port holding only the writing arm's units carries its id, as today.
   A port holding held units carries the sorted ids of the writing arm and of every held problem with a unit in
   the port, joined by "+" (e.g. "i.S0C1+ii.xor"). Nothing selects by it (point 6). Reason: decision 3's same-
   problem rule compares it with the new arm's id; with a single id, an arm for p2 built WITHOUT naming p1's arm,
   on a port last written by a p2 arm that held p1, would drop p1's units silently. A joined id never equals one
   problem's id, so that arm is refused instead.
5. **The one port write (`_install(units)`).** This arm's units become `units`; every unit a named held arm owns is
   copied unchanged except its `out_eligible` row (decision 7); units, afferents and masks in one unit_id order.
   A port unit owned neither by this arm nor by a named held arm REFUSES (never dropped, never adopted). An id a
   held arm owns refuses (ids are lake-unique). So guard 2's rollback `_install(before)` restores this arm's
   units and leaves every held unit in place, and a trial discard needs nothing: the committed learner never saw
   the trial's units, and a stale id in `_own` matches nothing (born ids are never reused).
6. **Every unit drives every read.** `diagnose` hands the certificate the whole port (units and afferents from
   `_chat_context`); own-only would be refused by `grown_separator`. The reader, `held_read`, `retention_read`,
   `commit_report` and the trace rows already read the whole context. `segment` (own) is what guard 2, the loop's
   admit check, `_finish_trials`, the size columns and `_max_abs_out` read.
7. **Q1: held outputs FROZEN (recommended).** While a later arm teaches, no held unit's output synapse is
   eligible: its `out_eligible` row is all False from the moment a later arm names its owner. Reasons: (a) the A+B
   default for the multi-problem port, record section 24 ("once a problem is solved, a row freezes the output
   synapses and return rows of every unit its held texts read through; later teaching deposits nothing there;
   reuse only by a new unit reading the old one"); (b) the posed port as built (S6: a deposit writes only the
   actor's own units); (c) the certificate then keeps held outputs fixed, so the diagnosis matches what teaching
   can move. Reuse stays read-only: held units still drive the new problem's reads. Wider than freeze_set (every
   held unit, not only those firing on held texts): it is S6's rule. Stated cost: the plan's "shared collaborating
   batches" (G3 column contract; debate round1-zoom-out F2) cannot adapt held outputs; changing that is its own
   dated design. `hold_outputs` (SHAM) holds the arm's OWN rows; held rows are False either way.
8. **Q2: no new silence check (recommended).** Never-forget is protected by the retention commit: zero item loss
   of every held problem at every commit, read on the trial (sections 22, 24, 34). The admission assertion already
   exists on this path: the grower's backstop (`Held(..., assert_silent=True)`, before any birth row) and
   `silent_source` (cells F, a, b, L); C1 switches it off by name as the plan's route control. A port-level check
   would duplicate the backstop and contradict C1. `sequence_outcome` stays on C1 (wired and reviewed at
   7e668ab7c). Which candidate rule (h)'s check half should use is the retention fresh block's adoption question,
   for its own dated amendment before any check-half read. Stated risk: on the seed-9000 fixture, teaching a second
   problem through the shared frozen readout loses held items (record sections 18, 21), so a carried C1 run may end
   "blocked by retention": a miss under (h) point 1, never a false pass.
9. **Lake-unique ids from the real source.** `targeted_source(..., first_id=0)`; `run_held_arm` builds it with
   `first_id=ledger.next_unit_id()`. Byte-identical where the ledger holds no births (the retention fresh block's
   held problem is solved by the frozen code). `run_arm` is unchanged (its callers' ledgers and pinned streams).
   Stated: a never-born losing candidate of the first problem may share its stream key `g3:candidate:<seed>:<uid>`
   with a later problem's candidate (grown_source's ponytail note says the same); admitted units never share an id.
10. **Wiring.** `run_held_arm(..., source=None)`: fixtures only, as `run_arm`'s; refused for any cell but C1 (their
    source is the cell). So `sequence_outcome(**run)` hands both runners the same arguments. `run_held_arm`
    refuses a `held_arms` list that leaves out an arm the grown arm named at construction (its units drive every
    read, so its items must be read at every commit). The carried path's `make_arm(second_id, first_arm)` names
    `held_arms=(first_arm,)`. Docstrings that say the carried reading is blocked are updated.
11. **Records.** (h) point 12, dated: what was built, what stays open, BETA stays None.

## 3. Reds (written first, own commit)

R1 a second arm naming the first is accepted, keeps the first's units, and reads with them (the reader and the
certificate see them); R2 an orphan unit refuses (construction and install), and a legacy arm cannot drop a held
port (decision 4); R3 guard 2 sees only own units and its rollback keeps the held units; R4 a trial discard keeps
ownership right (and a later arm naming both arms is accepted); R5 `sequence_outcome`'s carried path constructs and
runs the second arm through C1 (planted fixture arms, beta planted in the ledger values, never in source); R6
held outputs are frozen while the next problem teaches, own outputs learn, SHAM holds its own; R7 held port +
different t_post_g refuses; an id a held arm owns refuses; R8 `run_held_arm` starts its source past the ledger's
births and refuses a held list missing a named arm; R9 the single-problem write is byte-identical to the old form.
The old refusal test (test_one_grower_retention.py) is updated: its refusal still holds for an arm that names no
held arm, and the replacement (naming the arm is accepted, units kept and frozen) is asserted.

## 4. Not built

The Brain's posed port and `wiring=` (the arm path has no return port: its afferents are empty). (h) point 4's
owed items (G2's repair and C16 re-run, the O1 contest, the retention read) and draft r3 sec 13's posed-path check.
A held arm cannot write the port once a later arm holds it (its `_install` refuses the later units as unnamed):
e.g. C9's silencing read on a held arm after a later problem grew is refused (stated limit, fails closed).

## 5. Questions

Lens A (claim integrity, P4b first): A1 decision 7 (frozen) as the section-24 default, with the column-contract
tension left to its own design? A2 decision 8 (no new check; C1 stays until the fresh-block adoption amendment),
and point 12 saying a carried C1 run may read "blocked"? A3 point 5 named this port "one design with the wiring=
hook, built by the owner of posed_problem.py": is "the arm path's learner port, built here; the posed side is
separate and untouched" an honest reading? A4 decision 4's joined provenance as the closure of the silent drop?
A5 in-memory ownership (decision 2) instead of segments derived from birth rows?
Lens B (code as built): B1 does any caller write a port and then install through an arm that does not own those
units (decision 5 refuses)? B2 `first_id` in `run_held_arm` only? B3 `source=` restricted to C1? B4 the legacy
same-problem drop kept? B5 `segment` is now own ids: a context written directly (g10 `direct_admit`) reads as an
empty segment through an arm (only `attempt`'s size column on one g10 test path); acceptable?

## 6. r1 as built (2026-12-21, builder)

Decision 2 changed in the build: `_own` is every unit id the arm EVER wrote (not only at its last `_install`).
Reason: a trial that takes a committed own unit out and is then discarded would otherwise leave that unit an
orphan of its own arm (red R4 covers it). Ids are lake-unique, so a stale id matches nothing. The module
docstrings that said the carried reading is blocked are updated; no other decision moved. Lenses A and B: still
owed (the builder cannot start them).
