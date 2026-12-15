# Posed event reader (E.S1): pre-data line r1 (Dec 15)

Status: r1, folds of lenses C+D on r0 (both NOT CONFIRM; their lists are folded below). Nothing here runs before they
sign. Seeds for any counted run are claimed by the coordinator on SEEDS.md; this line proposes no numbers.
Build: draft PR 93, branch claude/posed-event-reader-1215, src tree of head 9f116a8cf (later heads add docs/tests).
Design: /mnt/project-files/t131/POSED-READER-INFORMATIVE-DESIGN-R0-1215.md (r0 + r1 joint lens ruling).

## r1 scope change (why the line splits)
Existing evidence says E.S1 would fail the multi-task bar: on block 50070 (T131-TAIL-FIX-BLOCK50070-RESULT-1210.md,
PR 46 1c166d2e) every event-code arm, replay store included, lost A and B when a task of new labels C/D was taught on
shared lines (three-task 0/20; A drops 0.70-1.00, held-out A to 0.00-0.22). E0 (E.S1 as pinned, no store) was not run
in that cell; it has no mechanism to do better. Building a counted no-loss driver now would spend a block to confirm
"G5 part reader only". So r1 splits:
- **Part 1 (now): release E.S1 as G5's flagged part reader**, bars 1, 3, 6 below. No live default changes.
- **Part 2 (deferred): E.S1 or a successor as the live posed default.** Bars 2 and 5 are kept as the skeleton, to be
  completed (problem list, driver hash, seeds) only once a reader passes the three-task cell on spent seeds.

r0's bar 4 is withdrawn (lens D): posed readers carry no plasticity stack in either arm (`_reader_learner` builds with
stack None; posed_problem.py "Q's reader gets no stack"), and the frozen never-forget driver (cf30e0f4) runs the chat
learner `canonical_incumbent` on hashed text features, which E.S1 refuses (inputs must be exactly 0/1). The Dec 11
stack finding is the chat learner's and is out of this line's scope. Posed forgetting for E is bar 5. The frozen
never-forget pre-data text and its amendments are not changed.

## Part 1 claim
"E.S1, bound through `reader_code = event.v1/raw`, passes the stricter release check on fixture seed 9901 and serves
G5 D2's parts as a flagged part reader." Fixture evidence only: the check's thresholds were set on 9901 itself, and
E's ii.xor accuracy there is exactly 12/16, so bar 1 reproduces the probe; it is not evidence of a general effect.

### Bar 1, release check (run by G5's instrument, PR 91 composite_dev / q_gate, with the parts bound with reader_code)
Pinned to parts ii.xor and ii.twin at 60 epochs, fixture seed 9901, per part over the held read events (n >= 16):
(a) >= 2 distinct answers; (b) accuracy >= 12/16; (c) the same reader taught on shuffled labels (a label shuffle, not
G5's RSTDP_BRAIN_SHUF timing shift) <= chance + 0.125, with its distinct-answer count reported; (d) median top-two
margin >= 0.05. Plant: R under the same check must fail at least one part (it does on the probe: one answer on every
event in 7 of 12 cells). Part (d) alone does not separate R from E (R's median margins 0.03-2.4 on the probe); (a)-(c)
carry the check. G5 owes the shuffle and margin clauses in q_gate.

### Bar 3, door parity (built: tests/test_posed_event_reader_door.py; of the 57 door reds, 54 pass unchanged with the marker, 1 (behaviour change) re-runs with E.S1's own drive rule doubled, 2 are excluded by name with reasons)
The G9 posed door reds (tests/test_g9_posed_actor.py) that bind a plain actor are run with the marker on as well
(parametrized). Reds whose bind form the marker refuses by construction (reader_teach, teach_key, composite,
composite_port, reader_band, return-row delay > 0) are excluded by name and listed in the record. Low (lens D): the
admit op appends return rows with projection delays and nothing re-checks delay 0 on a marked actor; no Part 1 bar
admits units, and that gap is owed before Part 2.

### Bar 6, P4b (built: tests/test_posed_event_reader.py::test_held_answers_and_drives_are_bit_equal_after_a_restart; a 1e-12 weight change breaks it)
A red that reads the held events before and after a real restart and compares the marked actor's answers and label
drives (float hex) exactly; plus the existing pre-append refusal red (no journal entry for a refused percept).

## Part 2 skeleton (deferred; not run under r1)
- Bar 2, no-loss vs R, counted seeds, per posed problem (the 11 ids of taught_problems.PROBLEMS, epoch budget pinned
  in the driver): d = acc(E) - acc(R) per seed, d' = d + 0.05, exact rational ties dropped; a problem fails if
  P(X >= #(d' < 0)) <= .05, X ~ Bin(m, 1/2); m < 5 = NOT MEASURABLE = fail. Plant: E-SHUF scored as E fails bar 2 on
  every problem R solves. n sized for this test at true difference 0, power >= 0.8, SD from PR 46's no-loss rows.
  R at return delay 0 (as E must be) and once at its live delay, disclosed. Named-problem losses are report-only.
- Bar 5, multi-task: one reader over A, B, C label sets with new labels on shared lines (the block 50070 three-task
  form, incl. held-out A as defined there); pass only if each earlier task drops <= 0.05 per seed. Red: the block
  50070 configuration replayed must fail.
- A driver on the pinned tree that binds R or a marked actor through bind_part_d_reader on a private brain, with a
  label-shuffle option and per-part held reads with top-two margins; hash pinned. Not built under r1.

## Outcomes (Part 1)
- Bars 1, 3, 6 pass: E.S1 is released as G5's flagged part reader; READER_CODE_LIVE stays (no live bind).
- Bar 1 fails: not released; G5 is told parts_informative is not met under E.S1.
