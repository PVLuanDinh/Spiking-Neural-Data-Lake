# G10 blocker 4: how one problem reads one chosen neuron set (r4, 2026-12-24; r5 of 2026-12-28 = section 14)

**Status: design text, signed by reviewers A and B on 2026-12-24 (r4). G3's thread agreed to the changes in its files the same day. No code until its base is built (section 11). No run, no seed, no claim.**
**Owner:** the thread "Build a larger G10 problem set". G3's thread owns the files it touches (`posed_problem.py`, `growth_loop.py`, and the posed part of `brain.py`).
**Serves:** the signed exam, composition criterion amendment 4 r8 (called "the exam" below), sections 4.3 to 4.7, and G3's signed shared-brain design (`g3-five-word-shared-home-DESIGN-1223.md`, sections 3 to 5).
**Read from:** PR 174 at 9f2516056 and PR 172 at 37a418ba8. Statements about today's code come from reading it. Reviewer A read it too, and ran the return-weight update alone (section 2, gap 1). r2 and r4 fold A's points and r3 folds B's; section 13 lists them.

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

- **A set is the units born for one solved problem and still in the brain.** A problem that borrowed its set, or needed no units, has none to offer. `unit_ids` is exactly P's set, sorted. The record names the units, so a replay never has to work them out.
- **Effect:** Q joins the list of each named unit. The population keeps one copy of the lists, so there is one place to change.
- **A list never loses a problem.** There is no operation to take a set back. Trying sets on copies is what makes that safe.
- It joins the operations a trial accepts. The live door refuses it outside a commit, so a set can only be given together with the lessons that passed.

**Refused, each by its own name:**

| Case | Why |
|---|---|
| Q is solved | its reader is fixed (`SOLVED_SCOPE_FROZEN`, already reserved) |
| P is not solved, or P is Q | only a solving set may be picked |
| P's set is not one of the offered sets (section 5.0) | shuts out a try that passed its exam with a wrong held-out answer. With the row above, this covers all units of failed tries (the exam's test 12) |
| the units are not exactly P's whole set | a part of a set was never ranked or tried |
| Q already has a set, or has units of its own | one set per problem |
| P or Q is a composite, or any problem is refused | not needed here, and never tested |
| outside a trial or its commit; several-problems mode off; the setting off | see above |
| the live home | signed by A and B in both texts |

**The setting** is a new optional field in Q's pose, named in the build (working name `pick_sets`). Without it, every record is byte-identical to today's. An older build refuses the unknown operation and the unknown field, so it cannot load such a brain and misread it.

**The pose with this setting is refused if any unit in the brain has no list.** Every problem reads such a unit, so it would reach Q at step 0, in the ranking and at step 7, not only with a gift.

## 4. Lessons may only change Q's own units (gap 1)
- With the setting on, each of Q's lessons opens return rows only for units whose list is **Q alone**. For steps 0 to 6 that is none.
- The mask is already written in every lesson's record, so a replay needs nothing new. The door refuses a lesson that opens any other row (`GRANT_FOREIGN_ROW`).
- **What this costs: nothing with today's reader.** It tunes no return weight for anyone, Q's new units included. A borrowed set is never tuned, whatever the reader (A).

## 5. One run of Q, step by step
**Dated line, 2026-12-27 (amendment 5, 5.8; before anything is built):** five sets, not six. Steps 1 to 5 end at their second failure. An attempt's lesson order is tied to the set's place in the start and the attempt's number, never to its rank or step. Where the steps below say otherwise, this line counts.

**5.0 Which sets are offered (A).** The exam keeps an earlier problem only if its check passed **and** all its held-out answers are right. One that passed with a wrong held-out answer is posed again with another split. To the engine it is solved, so its units are a set, and such a brain has seven sets or more.
In the recount this happened on 1 of 48 tries with 135 units and 8 of 48 with 45, so it will come up.
- **Before any arm runs, the harness writes one start record, `set_offer`:** the six sets offered, and every other solved problem with units, each left out with its reason. **The only reason allowed** is "a held-out answer was wrong, so this kind was posed again". There is one record per saved start, the same for every arm that starts from it (B). It names problems and units only, no held-out text or answer.
- The ranking, the gift and growth use the offered sets.
- **Offered plus left out must be exactly the brain's own solved sets.** Otherwise the pose is refused. So the harness cannot forget a set. FRESH starts from a brain with no earlier sets, so both its lists are empty.
- **This uses truth the brain does not have.** Leaving a set out is a rule of the exam, not something the brain can do. Outside the exam it would offer every solved set.

> **Dated line, 2026-12-28 (reviewers C and D found it; signed by A and B):** a combined group (a problem with `composite` in its factory, such as a night's combined skill) has **no set to offer**. Its neurons hear the answers of its two parts, not words, so they can't serve another problem, and the engine refuses to give them. Offered, such a "set" would end a learnable problem for good. A group is therefore **neither offered nor listed as left out**. "The brain's own solved sets" in this section means: solved, with units of its own, and not a group. The sets of its two parts are offered as before. The last bullet's sentence reads: "Outside the exam it would offer every solved set, groups excepted." Offer and check use one function (`_g9_solved_sets`, batch 24 at 98a75824e, not run yet), so they can't disagree. This changes nothing in G10's counted runs, whose starts hold no group.

> **Dated line, 2026-12-29 (signed by A and B; this thread confirmed that the exam is untouched):** on a **practice list** each new problem gets its own offer: `{kind: "set_offer", v: 2, problem_id, offered}`, every solved problem's own set, none left out. The exam's record (`v: 1`, one in a home) keeps its form, its check and its rule. A home holds one kind only, and `require_judged` refuses a home with the new one, so nothing in it counts for a claim. Until the problem's first pose a record that no longer fits is replaced by one that names it. After that, a set solved later is no error and is not offered to this problem; an offered set whose units changed ends the problem by name; a giver refused at a restart makes it wait. A result says "each set offered at its first pose failed", never "no old set helped". There is no limit on the number of sets, so this can't carry a large brain: a limit or a cheaper ranking gets its own text by 2027-02-28, before any longer list. Full text: OFFER-PER-PROBLEM-r2.md, sha af77d44671e9. Built in draft PR 292 (8b9d4cc06), tests passed in the cloud 2026-12-29, scripted verdicts only. Limit: two new problems on one list must come from different blocks of texts, and the one of block q must be last, as gs homes already require.

**5.1 Rank.**
- For each of the six sets, a scratch copy of Q's reader is given that set, taught three quarters of Q's taught texts from its start weights, and read on the fourth: 24 refits. Nothing is written to the brain.
- The quarters and lesson orders are the same for every set. A quarter that breaks a word group, or holds a word the other three do not teach, is refused. The harness finds these when it deals the texts, before any brain runs, and redraws them as in the exam's section 4.3. The refusal here is only a backstop.
- The refits use section 4's rule for return rows, so ranking and tries stay alike.
- **One record, `set_rank`, is written before the first try:** the rule (`refits`, `random` or `given`), the quarters' digest, each set's score and margin, and the order. Each later try must follow that order.
- RANDOM-PICK writes the same record with its seed and no scores. On a covered Q, GIVEN puts the right set first and the others after it in PICK's order. An uncovered Q has no right set, so GIVEN is not run there (A). GIVEN takes PICK's scores from the same saved start and does not rank again (B).
- A restart reads the record and does not rank again. If the offered sets are not the ones it names, the run stops.

**5.2 Try.** Steps 0 to 6, up to four tries each. One try is one trial:
1. Write a start row (step, try number, lesson block, code commit), then open a trial (a copy). A start row with no result after it is how a restart knows that this try was stopped.
2. Give Q this step's set. Step 0 gives none.
3. Teach one fit from the start weights, in the lesson order for this try.
4. Run the exam: all 128 texts, learning off.
5. **Check that the try was real** (next table). A check that fails ends the run by name: an end row, and no attempt.
6. **Any answer wrong:** write the failed attempt, then throw the copy away.
7. **All right:** commit the gift and the lessons as one bracket (section 5.3).

**Was the try real?** (B) A gift that did nothing, or lessons that taught nothing, also give a wrong exam. Without these checks, 28 empty tries would open growth. All are read on the copy, after the exam and before any row:

| Check | Name if it fails |
|---|---|
| the units whose column reaches Q are exactly this step's set (none at step 0), and each of those columns equals the raw feed | `TRY_SET_NOT_READ` |
| the lessons given are exactly one fit of this try's block, and Q's reader differs from its start weights | `TRY_NOT_TAUGHT` |
| at least one unit of the set fired on Q's taught texts (steps 1 to 6). In this family none firing means a fault | `TRY_SET_SILENT` |
| the exam's size and text digest are the registered ones (128) | `TRY_EXAM_CHANGED` |
| `trial_fault` is clear | today's names |

**The attempt row holds:** the step, the set and its unit ids, how many of them fired on Q's taught texts, the try's number, its lesson block, the exam's size and digest, and each wrong answer.

**Lesson orders.** The 28 tries use their own numbered blocks, apart from the growth attempts' blocks. The next block is the number of failed attempts on record. Today's cursor counts lessons kept in the reader, so it would go back to zero with each thrown-away copy and repeat one order.

**What a thrown-away copy means:**

| What happened | Counts as | The run |
|---|---|---|
| exam read to the end, a wrong answer, every check above holds | **a failed exam**, the only kind | goes on. It does not count toward today's stop after two refused trials in a row |
| all right, but the commit's checks find an earlier problem's answer or state changed | a fault, not a failed exam | ends |
| a check above fails | a fault, not a failed exam | ends |
| a crash, a machine fault or a stop | its own row, or a start row with no result; never a failed exam | see below |

**After a crash, a machine fault or a stop the run goes on.** Today a second start under one budget makes one attempt and pauses with growth frozen, before it reaches the exam loop. **With the setting on, that rule is replaced:** the run continues at the first step and try with no result, with the same block, and growth is allowed or refused by section 5.4 alone.
- This holds for the ranking (it starts again if its record is missing), for the tries, and for step 7. After units were added, step 7 continues with the attempts that batch still owes.
- The budget is not refilled. Every other pose keeps today's rule.
- **What each word means (dated line, 2026-12-24, at A's request; the definition of G3's amendment (p) 9 point 6, signed by A and B).** Before this line, any start row with no result was a crash, so two kills from outside would have made Q "not passed".
  - **Crash:** an error the program raised between the start row and the end, written as a row, then raised again. If the row can't be written, the start counts as a stop. **The second crash in one run (one seed, one arm, one problem) on the same code ends it,** and the exam counts that as not passed.
  - **Machine fault:** `MemoryError`, and `OSError` with `ENOSPC`, `EDQUOT` or `ENOMEM`. A closed list. Its own row, no crash.
  - **Stop:** the program ended without such a row, or by a keyboard interrupt or an exit. Listed, no crash.
  - **Refusal:** no crash. The checks above and the ends by name below keep their own names.
  - **Hold:** after five stops or machine faults in one run, it is not started again until A and B have seen the list. That is no end and not a failure. The seed stays in the count, is not replaced, and the exam is not read until the run has gone on to its end.
    If A and B find that a held run can't go on, they end it by name, "held, could not be finished". It counts as not passed and is not replaced.
    What A and B see of a held run is the list of stops alone: no answers, no exam results, no arm or kind of Q, and no other run's result. The furthest lesson each start reached may be printed beside it, because it shows whether the stops come at one place.
    After a hold the run goes on with the same code, Python and libraries, and is held again after five more. If a batch was lost to a stop, the result says how many units, as in (p) 9 point 8 (B).
- The ranking and step 7 write a start row too, not only the tries. The build uses the code G3's base has for this and does not write a second one. That code also ends a problem after two starts without progress: **this end is switched off for Q,** because outside kills must not count against the brain (A, B).

**An end by name is final (A).** Each of these writes an end row with its name: a failed check, a changed earlier answer, a commit mismatch, a rank or offer record that no longer fits, a second crash, and "held, could not be finished". **A run with an end row never starts again.** Without the row, a restart would take the open start row for a stop and carry on.
- The row goes to the grower's own record, which a commit mismatch does not close. The build shows this with a test.
- That seed and arm stay in the count as not passed. They are listed with the end's name and never dropped or replaced (A, B).

**Dated line, 2026-12-28: a stop from outside during the first 99 units** (A 13:30Z, B 13:38Z). `floor99.v1` ends such a problem for good, as "first growth undone" (amendment (p) 14, point 6). **In the home where it happened that holds.** The exam's run goes on by starting that arm's Q again from the saved copy of the start, with the same seed, code, libraries and lesson blocks. Every result row from before the stop must come out equal, start rows and times aside; a difference is a fault and goes to A and B before anything more is read.
1. Only for this one name, and only when the stop came from outside: signals 1, 2, 9 and 15, full memory or disk, a lost machine. A crash of the program counts as a crash as above: after the first one the same fresh start is allowed, the second ends the run as not passed. If the record doesn't tell the cause, it is the brain's.
2. Stops, faults and crashes are counted on from the stopped home. After five stops or faults the run is held.
3. Every fresh start is listed with its seed, arm, kind of Q and cause, and the result says how many there were in which arm. While a run is held, A and B see only the list of stops.
4. A run that can't be finished is "held, could not be finished": not passed for PICK, never a help to the claim in another arm, never dropped or replaced.
5. The stopped home is kept until the result is signed. G3's thread sees this line before the exam is frozen.

**5.3 Keep the try that passed.**
- The commit runs the same operations again on the saved brain's staged copy and compares the result with the trial's, digest for digest. This is today's commit with one more operation.
- **A mismatch keeps nothing, and closes all learning in that brain,** not only this run. That is today's rule and it stays. It is a fault, not a failed exam.
- **The passed exam travels inside the commit.** The bracket's closing record already carries a report, and a restart already writes a missing commit row from it. The missing attempt row is written the same way. The exam's size, step, set and lesson block go into that report. So a crash or stop after the commit loses nothing, and no second exam is needed.
  One before the closing record leaves an abandoned bracket: Q has no set, and the try runs again under the rule in 5.2.
- The solved row follows as today.

**5.4 Grow (step 7).**
- **The sets are worked out from the brain, not from the rank record:** at growth time, the brain's own solved sets must still equal offered plus left out (section 5.0), and the rank record must name exactly the offered ones. Otherwise growth is refused.
- Then the record must hold tries 1 to 4, each once, for step 0 and for each offered set, in the ranked order, with every lesson block different: 28 rows for six sets.
- FRESH needs four rows because its brain has no sets, not because its record says so.
- This check replaces "4 since the last batch" for the **first** batch of a pose with the setting on. Later batches keep G3's rule.
- New units get Q alone on their list. Q was never given a set on the saved brain, so its reader gets exactly zero from all six.

**5.5 The report-only arms.**
- **ALL** gives Q all six sets, and **"new units plus the best earlier set"** gives new units and one old set. G3's design allows this only on a copy that is never saved.
- They need a second value of the setting (working name `report_only_many`), accepted only on a home marked as scratch. It lifts "one set per problem" and "Q has units of its own". ALL's growth then needs step 0's four rows and 24 rows that name all six sets. Nothing else changes. The judged read refuses any brain that carries it.

## 6. After a restart
- The lists are rebuilt from the birth rows plus the grants, in recorded order, with `replay_scopes`. **If the carrier's lists differ, the population is refused** (gap 2).
- **Compared at the same moment:** the carrier against the record up to the carrier's own checkpoint, or both after the later events are replayed. Otherwise a healthy brain with newer events would be refused.
- **Left out of the rebuilt lists:** units that were removed, and births in abandoned brackets.
- **It runs when the record or the carrier has any list.** A carrier stripped of its lists would let every reader read every unit, so an empty carrier is a difference, not a reason to skip.
- **A difference switches off every taught problem in that brain.** So before it lands, the check is run on all saved test brains and on a copy of the live lake (B). That copy is on the owner's PC, so this step waits until PC work resumes.
- It covers every such brain, not only those with a grant. If one of today's saved test brains fails it, that goes to A and B, and the check is not narrowed.
- A grant counts only inside a completed commit. One left in an abandoned bracket gives nothing.
- `held_digest` gains the lists that name the reader, but only for a reader that was given a set (gap 3). All other digests stay as they are.
- A unit read by Q stays protected with Q: removing a unit already re-reads every solved problem of the shared population first. A test pins that for a borrowed unit. **Its limit:** that re-read covers taught texts only. A borrowed unit that matters only for Q's exam texts could still be removed. The exam removes no units, so this is stated here and not solved.

## 7. What must stay true for earlier problems
- **At the commit:** each earlier reader's state digest, every unit, the feed and every return weight are identical before and after, and the lists differ only by Q's name. Compared as bytes. Any difference refuses the commit. This comparison is taken before Q's solved row: that row freezes every active unit that fires on Q's taught texts, whatever its list says, so later more units of earlier sets can be frozen (G3's thread). No weight or answer changes by that.
- **By reading:** every taught, exam and held-out answer of the six is read before and after the run, by the exam's harness. The engine's own guard reads taught texts only. Exam and held-out texts must not reach it.

## 8. Tests to write first
| # | Test | Serves |
|---|---|---|
| 1 | Growth is refused with 27 failed exams, with 28 where one step has only three, with rows out of the ranked order, with a lesson block used twice, without a rank record, and with a rank record that names five of the six offered sets, or none. All of this also on a brain with seven sets (test 21) | exam 1 |
| 2 | An exam or held-out text in a refit or a lesson is refused | exam 2 |
| 3 | With a set given, Q's reader gets exactly zero from every other set, before and after a restart. Leaking one column makes it fail | exam 3, G3 6 |
| 4 | A commit with a grant changes no other reader, unit, feed column or return weight, byte for byte | exam 4, G3 7 |
| 5 | A unit of an earlier set, silent on its owner's taught texts and firing on one of Q's: its return weights do not move. **Uses a reader whose lessons carry a non-zero reward,** because with this family's reader it would pass on today's code. It must fail there first | gap 1 |
| 6 | Each refusal in section 3 has its own case, and leaves the brain and the record unchanged | exam 7, 12; G3 5 |
| 7 | After a failed try, the saved brain is byte-identical, and exactly one start row and one attempt row were added | G3 9 |
| 8 | One crash, and one stop, at each point (in the ranking, before an exam ends, after an attempt row, inside the commit, before the solved row, and in step 7 before and after units are added) goes on, growth included, with one result per try. **A stopped run ends as the same run without a stop: same exams, rows, units and weights. The one exception is a batch lost with its trial: it is spent and named.** (The wording of G3's amendment (p) 9, as A asked. Start rows are the other difference: the repeated try has two.) A second crash ends the run and adds no failed exam, both in the same try and in a different one. **Two stops, or two machine faults, at the same point of the run do not end it; five at that same point hold it, and a held run is not counted as failed.** (Stops at different points would pass with the "no progress" end still on.) A crash whose row can't be written counts as a stop. A pose without the setting keeps today's retry rule | restart |
| 9 | A carrier with one list widened, narrowed or missing is refused, and so is one stripped of all lists. A healthy carrier is let in with events after its checkpoint, with a removed unit, and with a birth or grant in an abandoned bracket, which gives nothing | gap 2 |
| 10 | The 28 tries use 28 different lesson blocks, and a repeated try uses its own again | 5.2 |
| 11 | A planted right set ranked first is solved at step 1, and ends with one grant on record. One ranked third ends with one grant and eight more failed rows than that | exam 5 |
| 12 | After growth, Q's reader gets exactly zero from each of the six earlier sets | exam 11 |
| 13 | A ranking with a broken quarter, or with different quarters for two sets, is refused | exam 10 |
| 14 | With the setting off, every record and digest is byte-identical to today's | exam 7, G3 10 |
| 15 | The judged read refuses a brain with the report-only setting | 5.5 |
| 16 | Removing a unit that Q reads is refused when Q would lose a taught answer | section 6 |
| 17 | **Empty tries, each written to fail first:** a gift that changes nothing, a gift with one unit too few or too many, a fit that teaches nothing, half a fit, a set that never fires, an exam of 127 texts, and a trial fault raised after the exam. Each ends the run by its name, and none leaves a row that counts. **After each, and after a changed earlier answer, a commit mismatch and a second crash, a restart does not start the run again.** A crash or stop between a failed check and its end row: the restart repeats the same try with the same block, ends with the same name, and adds no failed exam | 5.2 |
| 18 | Three failed exams in a row do not trigger the stop for refused trials. A pass that changes an earlier answer ends the run and is not a failed exam | 5.2 |
| 19 | The pose is refused when one unit in the brain has no list | section 3 |
| 20 | A solved problem that borrowed its set, or has no units, is not offered as a set | section 3 |
| 21 | A brain with a seventh set, from a pass with a wrong held-out answer: growth opens after the 28 rows; giving that set is refused; leaving it out of the start record refuses the pose, and so does any other reason | 5.0 |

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
1. Done 2026-12-24: A and B signed this text, and G3's thread agreed to the changes and proposed the split below.
2. **G3's thread builds the base,** once PRs 172 and 174 are on main and A and B have signed the budget rule's dated amendment: the shared five-word family with its lists, the budget rule, and `exam.v1` beside solved problems. There a failed exam's trial is committed, so it needs no row for a thrown-away copy.
3. **This thread builds the rest on top of it:** the gift, the start and rank records, the 28 tries with their blocks and checks, the failed attempt's row written before a copy is thrown away, the end rows, the rule for return rows, and the restart check. The tests of section 8 come first. G3's thread reads the change in its files, then C and D review. Off by default. The two builds never edit the same files at once.
4. Then the practice with sets the brain grew itself, under its own plan.

This design clears no blocker by itself. Blocker 4 clears when the build passes these tests and is on main.

## 12. Questions
| Question | A | B |
|---|---|---|
| Q's lessons never tune a borrowed set | yes | yes |
| growth checks the 28 rows by step, order and lesson block | yes | yes |
| GIVEN: the right set, then PICK's order; not run on an uncovered Q | yes | yes |
| the restart check covers every brain with lists | yes | yes |

## 13. What changed from r1
| Point | Asked by | Where |
|---|---|---|
| gap 1 narrowed: today's reader moves no return weight; test 5 needs a reader with a reward; no cost | A | 2, 4, test 5 |
| the restart check: same moment, what is left out, stripped carriers | A | 6, test 9 |
| lesson block in each row, 28 different ones; one crash per run | A | 5.2, 5.4, tests 1 and 8 |
| a mismatch closes all learning; the commit carries the passed exam | A | 5.3, test 8 |
| GIVEN on covered problems only | A | 5.1 |

| r3: point | Asked by | Where |
|---|---|---|
| what replaces the retry rule after a crash | B | 5.2, test 8 |
| a try must be shown to be real before it counts as failed | B | 5.2, test 17 |
| growth counts the brain's own sets | B | 5.4, test 1 |
| units with no list refused at the pose | B | 3, test 19 |
| what each thrown-away copy means | B | 5.2, test 18 |
| the restart check first runs on a copy of the live lake | B | 6 |
| what a set is; broken quarters found at the deal; the limit of the removal check; start rows for ranking and step 7; same mask in the ranking; GIVEN reuses PICK's scores | B | 3, 5.1, 5.2, 6 |

| r4: point | Asked by | Where |
|---|---|---|
| the exam offers six sets, and the brain may hold more; a start record names both kinds | A, B | 3, 5.0, 5.4, test 21 |
| an end by name writes a row and is final; the seed stays counted as not passed | A, B | 5.2, test 17 |

| after r4, dated 2026-12-24 | Asked by | Where |
|---|---|---|
| crash, machine fault, stop and hold as in G3's amendment (p) 9, signed by A and B; no "no progress" end for Q | A, B | 5.2, tests 8 and 17 |
| wording for a stopped run | A, G3's thread | test 8 |
| build split | G3's thread | 11 |

## 14. r5 (2026-12-28): the first piece may be built; section 5 fitted to `exam.v2`
A (09:04Z) and B (09:03Z) said yes to building the first piece now. **All of section 14 is signed by A (09:15Z) and B (09:14Z); their lines are in.** Where this section and an earlier one differ, this one counts.

### 14.1 The first piece: sections 3, 4 and 6, as a draft, off by default
- **Base:** batch 17's head bd37e13ea, on top of the small PR that removes the join (`join_solved`, `pool_lines`), with PR 220 taken in before C and D read. Owner: this thread's row, 2027-02-28. No seat in a batch before the held result is released. Planted sets and fixture seeds only, none of the 14 seeds.
- **More refusals,** each by its own name, each leaving brain and record unchanged:

| Case | Why |
|---|---|
| Q already hears one of the set's units, by a grant or in any other way (`HEARD_TWICE`) | a unit counts once for a reader (B). The join's own guard goes with the join, so the grant carries this check itself |
| P or Q is a group (`pairs.v1`) | never tested here (B) |
| a unit of the set hears a unit that has a list without Q after the gift | `scoped_afferents` would silently drop that input, for P as well (A). No unit hears a unit in this family today |
| there is no `set_offer` record, or the set isn't in it | the record's form of 5.0 and this refusal are built together, on planted records (A) |

- **A gift puts a NEW `scopes` object on the population.** Neither the old map nor a list in it is changed in place, or the check that looks once for each population (`once_for`, PR 220) keeps its old answer. Test: that check runs again after a gift (A, B).
- **Every place that keeps a solved problem's answers or states reads again after a gift** (batch 17's; PRs 247, 258 and 260 when they come). Test: no answer kept from before is used for Q, and the owner's reads are the same (B).
- **The restart check of section 6 is a commit of its own,** because it is not off by default: it judges every brain that has lists (A). Before any landing it runs on all saved test brains and on a copy of the live lake. The grant's own fixture in the guard across problems (PR 232, section 4) comes before any live grant (B).
- G3's thread reads the change in its files, then C and D.
- Tests of section 8 that belong to this piece: 3, 4, 5, 6, 9, 14, 16, 19, 20, and the refusal half of 21.

### 14.2 The steps
Five offered sets. Steps 0 to 5, then growth.

| | Step 0 (no set) | Steps 1 to 5 (one set each, in ranked order) |
|---|---|---|
| run by | growth's own loop, its level without units | the new code |
| ends | after four attempts | at the second failed attempt, or when it passes |
| passes | 3 of 4 right, the fourth among them | **at attempt 4, if it is right and at most one before it failed. If only the fourth failed, at attempt 5, if that one is right** |

- So a second failure always ends a step, and the attempt that passes a step is always its last. A step has two to five attempts.
- **An attempt** is a new reader from the start weights, one fit (25 epochs, or fewer where `quiet.v1` ends it), then the exam of 128 texts. "One fit" in the check `TRY_NOT_TAUGHT` means up to its own end: 25 epochs, or one whole epoch without a busy lesson, and nothing else. Half a fit is still refused. The attempt's row holds how many epochs ran (B). "Right" means what `exam.v2` calls right.
- **Its lesson order** comes from the block (place, attempt). Place is the set's place among the start's solved problems, 1 to 5; attempt is 1 to 5. Never the rank, the step, or a count of failed rows. Step 0 keeps growth's own order. ALL uses (its step, attempt) in a block range of its own. A repeated attempt after a stop uses its own block again. **These blocks lie in a range that growth's own numbers can't reach,** step 0 and the attempts after a batch included (B).
- **The ranking** (5.1): 5 sets, 20 refits.

### 14.3 What is kept, and what each attempt writes
Every attempt is one trial on a copy. The checks of 5.2 ("was the try real") are read on each of them, right or wrong.

| Attempt | Row, written before anything else | The copy |
|---|---|---|
| wrong | failed attempt: step, place, attempt, set, unit ids, block, exam digest, each wrong answer | thrown away |
| right, but not the one that passes the step | **right attempt, not kept:** the same fields. It is no failed exam and no solved row, and gives no set | thrown away |
| right, and passes the step | none before the commit: its report travels inside the bracket (5.3) | **its gift and its lessons are committed.** This reader is the one kept and read for "solved" |

- No row of the engine holds anything about held-out texts, "right, not kept" included. Only the harness reads those, and only on the kept reader (B).
- The bracket's report also names the step's earlier attempts, so the solved row shows on its own that the step passed by rule.
- The commit runs again only the kept attempt's operations.
- After a stop, the step goes on at the first attempt without a result. The rows before it decide with it whether the step ends.
- A kept attempt that fails a commit check is a fault, as in 5.2. The step is not tried again.
- "Two refused trials in a row" stays off for these trials, for wrong and for right ones.

### 14.4 When growth opens (replaces "28 rows" in 5.4)
Growth's first batch is allowed only when all of this is on record, worked out from the brain's own sets as in 5.4:
1. Step 0 has four attempts and did not pass. **Three right and only the fourth wrong is "not passed" for the engine, and it goes on. The exam judges it otherwise:** its text, 5.9.
2. **Each offered set has a step that ended at its second failure,** in ranked order. No step is missing, none is there twice, and none passed.
3. In each of those steps the attempts are numbered from 1 without a gap, each with the block that belongs to its place and number. No block is used twice.

- No fixed count of rows is asked for. With five sets it is 4 plus two to five for each step.
- FRESH needs only point 1, because its brain has no sets.
- ALL: point 1, and five steps that each name all five sets, each ended at its second failure.
- After the batch, G3's rule for `exam.v2` holds. New units are Q's alone.

**Tests that change:**

| Test | Now |
|---|---|
| 1 | growth is refused with a step missing, a step with one failure, a step that passed, a gap in the numbers, a wrong or repeated block, steps out of order, no rank record, or one that names four of the five sets. It is allowed with steps of two, three, four and five attempts that ended by the rule |
| 7 | also for a right attempt that is not kept: the saved brain is the same but for its start row and its attempt row |
| 8 | also a stop between a right attempt and the next one |
| 10 | no two attempts of a whole run with growth share a block, growth's own included; the same set gives the same block in every arm but ALL |
| 11 | the right set ranked first is solved at attempt 4 or 5 of step 1, with one grant on record. Ranked third: one grant, after two steps that ended at their second failure |
| 17, 18 | the count of failed attempts is per step |
| 21 | with a sixth set left out by the start record, growth opens after the five offered steps |
| new, 22 | every order of right and wrong over five attempts: the step ends, passes and keeps exactly as the table in 14.2 says. The test makes all 32 orders itself and holds the exam's rule written a second time, not the build's own function (A) |
