# G10 blocker 4: how one problem reads one chosen neuron set (r2, 2026-12-24)

**Status: design text for reviewers A and B. No code until both sign. No run, no seed, no claim.**
**Owner:** the thread "Build a larger G10 problem set". G3's thread owns the files it touches (`posed_problem.py`, `growth_loop.py`, and the posed part of `brain.py`).
**Serves:** the signed exam, composition criterion amendment 4 r8 (called "the exam" below), sections 4.3 to 4.7, and G3's signed shared-brain design (`g3-five-word-shared-home-DESIGN-1223.md`, sections 3 to 5).
**Read from:** PR 174 at 9f2516056 and PR 172 at 37a418ba8. Statements about today's code come from reading it. Reviewer A read it too, and ran the return-weight update alone (section 2, gap 1). r2 folds A's points; section 13 lists them.

## 1. The proposal in short
- Every grown unit carries a list of the problems that may read it. G3's family gives each new unit a list with its owner alone.
- **Giving a set to Q means adding Q to the list of every unit in that set, in one step.** Nothing else moves: no unit, no feed, no return weight, no other reader.
- **Each try is a trial on a copy.** The copy gives Q the set, teaches Q once, and runs the exam. A failed try is recorded and thrown away.
- **Only the try that passed is kept.** Its gift and its lessons are written to the saved brain together, or not at all. So the saved brain never gives Q a set that failed.
- One saved problem reads one set. Growth stays refused until every failed exam is on record.

## 2. What exists today
| Piece | Today |
|---|---|
| A unit's list (`scope`) | written at birth, saved in the carrier, and used to zero the unit's column for every reader not on it |
| Widening a list (`unit_scope_grant`) | the name is reserved and every use is refused as "not built"; to a solved reader it is refused for good (`SOLVED_SCOPE_FROZEN`) |
| Rebuilding lists from the record (`replay_scopes`) | written and tested, but nothing in `src` calls it. A restart takes the lists from the saved carrier. A and I found no check that they agree with the record |
| Trial on a copy, then all-or-nothing commit | built, for the operations teach, read and admit |
| Failed exams on record (`exam.v1`) | built; counts failures back to the last batch and wants 4. Refused beside solved problems (`EXAM_HELD`), which G3's design already says must change |
| Fresh copy of a reader, taught and read with nothing recorded | built (`four_refits`); the ranking can use it |

**Three gaps this reading found. The design closes each one:**
1. **Nothing states that Q's lessons must leave other sets' return weights alone.** Every lesson is sent with all return rows open. The only protection is for units that fired on a solved problem's *taught* texts.
   **With the reader this family uses, no return weight moves today**: its lessons (`label_margin_v1`) carry reward 0, and the update is rate x reward x trace. A checked it with 20 lessons: open rows at reward 0 stayed unchanged, open rows at reward +1 or -1 moved, closed rows stayed unchanged.
   With a reader whose lessons carry a reward, a unit of an earlier set could be changed, and the exam's test 4 ("no earlier unit, byte for byte") would fail. So this is a guard, not a repair. (r1 said the weights could move, without this limit.)
2. **The saved lists are not checked against the record** (table above). An altered carrier could widen a list unseen.
3. **A reader's state digest (`held_digest`) leaves the lists out.** It covers the raw feed, so the same reader with and without a set has one digest.

## 3. The new operation
`{"op": "grant", "problem_id": Q, "from": P, "unit_ids": [...], "v": 1}`

- `unit_ids` is exactly P's set as it stands (its whole segment), sorted. The record names the units, so a replay never has to work them out.
- **Effect:** Q joins the list of each named unit. The population keeps one copy of the lists, so there is one place to change.
- **A list never loses a problem.** There is no operation to take a set back. Trying sets on copies is what makes that safe.
- It joins the operations a trial accepts. The live door refuses it outside a commit, so a set can only be given together with the lessons that passed.

**Refused, each by its own name:**

| Case | Why |
|---|---|
| Q is solved | its reader is fixed (`SOLVED_SCOPE_FROZEN`, already reserved) |
| P is not solved, or P is Q | only a solving set may be picked; this also shuts out units of failed tries (the exam's test 12) |
| the units are not exactly P's whole set | a part of a set was never ranked or tried |
| Q already has a set, or has units of its own | one set per problem |
| a named unit has no list | every later problem reads it already, so "only this set" would be false |
| P or Q is a composite, or any problem is refused | not needed here, and never tested |
| outside a trial or its commit; several-problems mode off; the setting off | see above |
| the live home | signed by A and B in both texts |

**The setting** is a new optional field in Q's pose, named in the build (working name `pick_sets`). Without it, every record is byte-identical to today's. An older build refuses the unknown operation and the unknown field, so it cannot load such a brain and misread it.

## 4. Lessons may only change Q's own units (gap 1)
- With the setting on, each of Q's lessons opens return rows only for units whose list is **Q alone**. For steps 0 to 6 that is none.
- The mask is already written in every lesson's record, so a replay needs nothing new. The door refuses a lesson that opens any other row (`GRANT_FOREIGN_ROW`).
- **What this costs: nothing with today's reader.** It tunes no return weight for anyone, Q's new units included. A borrowed set is never tuned, whatever the reader (A).

## 5. One run of Q, step by step
**5.1 Rank.**
- For each of the six sets, a scratch copy of Q's reader is given that set, taught three quarters of Q's taught texts from its start weights, and read on the fourth: 24 refits. Nothing is written to the brain.
- The quarters and lesson orders are the same for every set. A quarter that breaks a word group, or holds a word the other three do not teach, is refused.
- **One record, `set_rank`, is written before the first try:** the rule (`refits`, `random` or `given`), the quarters' digest, each set's score and margin, and the order. Each later try must follow that order.
- RANDOM-PICK writes the same record with its seed and no scores. On a covered Q, GIVEN puts the right set first and the others after it in PICK's order. An uncovered Q has no right set, so GIVEN is not run there (A).
- A restart reads the record and does not rank again. If the solved sets are no longer the ones it names, the run stops.

**5.2 Try.** Steps 0 to 6, up to four tries each. One try is one trial:
1. Write a start row (step, try number, lesson block, code commit), then open a trial (a copy). A start row with no result after it is how a restart knows that this try crashed.
2. Give Q this step's set. Step 0 gives none.
3. Teach one fit from the start weights, in the lesson order for this try.
4. Run the exam: all 128 texts, learning off.
5. **Any answer wrong:** write the failed attempt, then throw the copy away. The row holds the step, the set, its unit count, the try's number, its lesson block, the exam's size and each wrong answer.
6. **All right:** commit the gift and the lessons as one bracket (section 5.3).

**Lesson orders.** The 28 tries use their own numbered blocks, apart from the growth attempts' blocks. The next block is the number of failed attempts on record. Today's cursor counts lessons kept in the reader, so it would go back to zero with each thrown-away copy and repeat one order.

**What counts as a failed exam.** Only a try whose exam was read to the end, with at least one wrong answer, and with no fault in the trial. A crash or a fault writes no attempt, and that try runs again with the same block. **One crash per run is allowed:** a second crash anywhere in one run (one seed, one arm, one problem) on the same code ends it, which the exam counts as not passed. It never becomes a failed exam. So a thrown-away trial alone is never a failure (G3's test 9).

**5.3 Keep the try that passed.**
- The commit runs the same operations again on the saved brain's staged copy and compares the result with the trial's, digest for digest. This is today's commit with one more operation.
- **A mismatch keeps nothing, and closes all learning in that brain,** not only this run. That is today's rule and it stays. It is a fault, not a failed exam.
- **The passed exam travels inside the commit.** The bracket's closing record already carries a report, and a restart already writes a missing commit row from it. The missing attempt row is written the same way. The exam's size, step, set and lesson block go into that report. So a crash after the commit loses nothing, and no second exam is needed.
  A crash before the closing record leaves an abandoned bracket: Q has no set, and the try runs again under the rule in 5.2.
- The solved row follows as today.

**5.4 Grow (step 7).**
- Refused until the record holds four failed attempts for each of the seven steps, in the ranked order, with 28 different lesson blocks. In FRESH, which has no sets, it is step 0's four rows and four blocks.
- This check replaces "4 since the last batch" for the **first** batch of a pose with the setting on. Later batches keep G3's rule.
- New units get Q alone on their list. Q was never given a set on the saved brain, so its reader gets exactly zero from all six.

**5.5 The report-only arms.**
- **ALL** gives Q all six sets, and **"new units plus the best earlier set"** gives new units and one old set. G3's design allows this only on a copy that is never saved.
- They need a second value of the setting (working name `report_only_many`), accepted only on a home marked as scratch. It lifts "one set per problem" and "Q has units of its own", and nothing else. The judged read refuses any brain that carries it.

## 6. After a restart
- The lists are rebuilt from the birth rows plus the grants, in recorded order, with `replay_scopes`. **If the carrier's lists differ, the population is refused** (gap 2).
- **Compared at the same moment:** the carrier against the record up to the carrier's own checkpoint, or both after the later events are replayed. Otherwise a healthy brain with newer events would be refused.
- **Left out of the rebuilt lists:** units that were removed, and births in abandoned brackets.
- **It runs when the record or the carrier has any list.** A carrier stripped of its lists would let every reader read every unit, so an empty carrier is a difference, not a reason to skip.
- It covers every such brain, not only those with a grant. If one of today's saved test brains fails it, that goes to A and B, and the check is not narrowed.
- A grant counts only inside a completed commit. One left in an abandoned bracket gives nothing.
- `held_digest` gains the lists that name the reader, but only for a reader that was given a set (gap 3). All other digests stay as they are.
- A unit read by Q stays protected with Q: removing a unit already re-reads every solved problem of the shared population first. A test pins that for a borrowed unit.

## 7. What must stay true for earlier problems
- **At the commit:** each earlier reader's state digest, every unit, the feed and every return weight are identical before and after, and the lists differ only by Q's name. Compared as bytes. Any difference refuses the commit.
- **By reading:** every taught, exam and held-out answer of the six is read before and after the run, by the exam's harness. The engine's own guard reads taught texts only. Exam and held-out texts must not reach it.

## 8. Tests to write first
| # | Test | Serves |
|---|---|---|
| 1 | Growth is refused with 27 failed exams, with 28 where one step has only three, with rows out of the ranked order, with a lesson block used twice, and without a rank record | exam 1 |
| 2 | An exam or held-out text in a refit or a lesson is refused | exam 2 |
| 3 | With a set given, Q's reader gets exactly zero from every other set, before and after a restart. Leaking one column makes it fail | exam 3, G3 6 |
| 4 | A commit with a grant changes no other reader, unit, feed column or return weight, byte for byte | exam 4, G3 7 |
| 5 | A unit of an earlier set, silent on its owner's taught texts and firing on one of Q's: its return weights do not move. **Uses a reader whose lessons carry a non-zero reward,** because with this family's reader it would pass on today's code. It must fail there first | gap 1 |
| 6 | Each refusal in section 3 has its own case, and leaves the brain and the record unchanged | exam 7, 12; G3 5 |
| 7 | After a failed try, the saved brain is byte-identical, and exactly one start row and one attempt row were added | G3 9 |
| 8 | A crash at each point of 5.2 and 5.3 (before the exam ends, after the attempt row, inside the commit, before the solved row) resumes to the same result as a run without a crash, with one exam per try. A second crash ends the run and adds no failed exam, both in the same try and in a different one | restart |
| 9 | A carrier with one list widened, narrowed or missing is refused, and so is one stripped of all lists. A healthy carrier is let in with events after its checkpoint, with a removed unit, and with a birth or grant in an abandoned bracket, which gives nothing | gap 2 |
| 10 | The 28 tries use 28 different lesson blocks, and a repeated try uses its own again | 5.2 |
| 11 | A planted right set ranked first is solved at step 1, and ends with one grant on record. One ranked third ends with one grant and eight more failed rows than that | exam 5 |
| 12 | After growth, Q's reader gets exactly zero from each of the six earlier sets | exam 11 |
| 13 | A ranking with a broken quarter, or with different quarters for two sets, is refused | exam 10 |
| 14 | With the setting off, every record and digest is byte-identical to today's | exam 7, G3 10 |
| 15 | The judged read refuses a brain with the report-only setting | 5.5 |
| 16 | Removing a unit that Q reads is refused when Q would lose an answer | section 6 |

Exam tests 6, 8 and 9 and the split half of 12 belong to the harness, not to this operation.

## 9. What I considered and dropped
| Other way | Why not |
|---|---|
| Give each set on the saved brain, and take it back if it fails | lists would have to lose names, which both signed texts forbid. Six gifts would leave Q reading everything, which is the crowding that failed |
| Copy the chosen set's units into new units owned by Q | doubles units, and the audit could no longer tell picking from growing |
| Choose with a mask in Q's reader | a second place that says who reads what; the lists already say it |
| Try sets on the light copies the ranking uses, then teach the saved brain again | two teaching paths would have to agree. The trial's commit already checks that they do |

## 10. Cost, not measured
- Every try copies the shared population, and the try that passes is taught twice. With six earlier sets a brain may hold well over a thousand units.
- The build reports, before any practice: seconds per trial copy, per fit and per exam on such a brain, and the total for 24 refits plus 28 tries. If copying dominates, that comes back to A and B before anything is made faster.

## 11. Order of work
1. A and B sign this text; G3's thread agrees to the changes in its files and to who builds them.
2. It waits for PRs 172 and 174 on main, and for G3's budget rule, without which a second problem may not grow and a problem with 128 texts cannot open.
3. The tests of section 8, then the code, reviewed by C and D. Off by default.
4. Then the practice with sets the brain grew itself, under its own plan.

This design clears no blocker by itself. Blocker 4 clears when the build passes these tests and is on main.

## 12. Questions
| Question | A | B |
|---|---|---|
| Q's lessons never tune a borrowed set | yes | open |
| growth checks the 28 rows by step, order and lesson block | yes | open |
| GIVEN: the right set, then PICK's order; not run on an uncovered Q | yes | open |
| the restart check covers every brain with lists | yes | open |

## 13. What changed from r1
| Point | Asked by | Where |
|---|---|---|
| gap 1 narrowed: today's reader moves no return weight; test 5 needs a reader with a reward; no cost | A | 2, 4, test 5 |
| the restart check: same moment, what is left out, stripped carriers | A | 6, test 9 |
| lesson block in each row, 28 different ones; one crash per run | A | 5.2, 5.4, tests 1 and 8 |
| a mismatch closes all learning; the commit carries the passed exam | A | 5.3, test 8 |
| GIVEN on covered problems only | A | 5.1 |
