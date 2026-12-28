# Design r3: several five-word problems in one brain (2026-12-23). TEXT ONLY

| Item | Value |
|---|---|
| Asked by | reviewers A and B, for G10's amendment 4 (blocker 3). B wants it signed by 2027-01-31, A by 2027-02-28 at the latest |
| Owner | the G3 growth runners thread |
| Status | **signed by A and B** (r2 on 2026-12-23; r3, the counts for the 128-text exam, on 2026-12-24 at 4ee61f57e, with their edits made). Nothing is built, run or seeded, and nothing here can run before section 8's budget rule and growth itself are settled |
| Word family | G10's third one, at 32 taught groups. It met every bar of G10's practice (planted sets, exposed seeds, fourth look, exploratory); A and B confirmed the reading |
| Replaces | the 2027-03-31 line in `g3-grow-on-failure-ROW-1223.md` ("The same test beside an earlier solved problem") |

## 1. In short
1. Each problem reads **one** unit set: one it was given, or the one it grew. A set is all the units grown for one problem, in however many batches. It is born readable by that problem alone.
2. A home carries several earlier problems and one new problem, Q. None of Q's texts, taught or tested, is ever used by an earlier problem.
3. Earlier problems share their taught texts with each other, and share one block of exam and held-out texts.

## 2. Words and texts
Words: ace act; add ape; arc ark art ash axe bag; beg bet big bin bit bow; cue dam den dig doe dry. A word group is a choice of third, fourth and fifth word, and gives
four texts. That makes 216 groups and 864 texts.

| Part | Groups | Used by |
|---|---|---|
| Q's exam | 32 (128 texts) | Q only |
| Q's held-out texts | 24 (96) | Q only |
| Q's taught texts | 32 (128) | Q only |
| Earlier problems' exam and held-out texts | 32 + 24 | every earlier problem; taught to none |
| Earlier problems' taught texts | 72 to draw from, 32 for each problem | shared among the earlier problems |

- **Why Q has its own exam and held-out texts (A).** A brain is kept as a start only if its earlier problems got every held-out text right. If Q were tested on those same texts, Q would be tested on texts its sets were selected on.
- **Why earlier problems may share.** Each has its own reader and its own labels. With separate texts, the 72 groups would hold only two, and G10's start may take ten tries.
- **Dealing.** One shuffle per seed, from a stream of its own. Each taught block of 32 then has single groups swapped at random until every one of its many-place words is in 5 or 6 of them.
  Checked on 200 made-up shuffles with no learner: Q and ten earlier problems could be dealt in 195. **A shuffle is redrawn when a many-place word is in fewer than 5 of the 72 shared groups** (every failure that A and B looked into had this one cause). That looks at texts alone, before any brain runs, and the result reports the redraws. If the swaps still fail on a shuffle that meets this, the build stops and reports it.
- **G10's two kinds of Q**, covered and uncovered, use the same 88 groups under their own labels. Each runs on its own copy of the saved brain, so neither ever meets the other.
- **One Q per home.** The words have no room for a second new problem with unseen texts at this size (it would need 88 more groups, leaving the earlier ones 40, fewer than their exam and held-out texts take). A longer stream needs more words, and a new practice.
- **Ids.** A family of its own (`gs.`), with its own split stream and no `future_d`. c1dw and `gf.` ids stay alone on their homes. Seeds are never shared between the three, because their texts overlap.
- **The taught size is 32.** The grow-on-failure practice also ended on 32 groups, on its own words.

## 3. Each problem reads only its own set
**Why.** With planted sets, the right set alone solved 47 of 48 (problem, seed) cases, and all six sets read together solved 0 of 48. The other sets change lines that have nothing to do with the answer
(G10's fourth look, `/mnt/project-files/g10/five-word-family3-1223/`).

**What exists.** A unit can carry a list of problems that may read it, and the reader's feed is already filtered by that list. A unit without a list is read by every later problem. That default is the crowding.

**Proposed:**
- A `gs.` problem grows units only with a list, and at birth it holds that problem alone. A pose without a list is refused.
- **The pose names only its own problem.** Today a new unit's list gets its owner plus every other named problem that is not solved yet, so a pose that names several would hand its units to all of them.
- **New units will fire on solved problems' taught texts**, because those are shared. The never-forget guard lets such a unit in only if it has a list and the brain runs with several problems switched on
  (`multi_problem_port`, the `shared_admit` path in `engine/brain.py`). This family needs both.
- A new problem therefore starts by reading no grown units. This is step 0 of G10's exam. If it grows, it reads its new units alone. This is G10's step 7.
- A set is given to a problem by adding that problem to the set's list. That operation (`unit_scope_grant`) is refused today as "not built". **G10 owns its design.** This
  family needs it to be recorded, replayed after a restart, and refused on the live home.
- A list never loses a problem. Giving a set changes no solved reader, no unit weight and no earlier answer.
- G10 tries sets on a scratch copy. Only the set that passed is given to Q on the saved brain.

## 4. How many sets
| Question | Answer |
|---|---|
| How many sets can one problem read? | **One.** The rule A and B agreed for r1 was: two only if the practice finds a pair right on 7 of 8 seeds where neither set is. No pair passed on any uncovered problem, so the limit is one |
| How many sets can the brain hold? | Not limited by the reader's 256 lines, if section 3 holds: a set that was not given adds nothing to the lines. The limit is time and memory, to be measured |

- The limit holds for the saved brain and for every judged step. A named report-only arm may read more on a scratch copy that is never saved: G10's ALL arm reads all six, and "new units plus the best earlier set" reads two.
- So the claim stays "each set alone failed", never "the existing neurons could not solve it".
- These numbers are for planted sets. Whether sets the brain grew itself behave the same waits for the growth confirmation.

## 5. What must stay true for earlier problems
Every **taught**, exam and held-out answer of every solved problem is the same before and after a new problem is taught, grown or given a set. Any change is a FAIL. The taught answers matter most: two earlier problems
share about 16 of their 32 taught groups, and up to 25, under different labels, so forgetting would show there first (A).

**The exam check beside solved problems.** When solved problems are held, each attempt is a trial that can be discarded, and a discarded trial leaves no failed exam on record. The exam check is
therefore refused beside held problems today (`EXAM_HELD`). In a shared brain it must keep trying until four failures are recorded. The grower's own stop on discarded trials
ends the run as paused, never as grown. (Found by reviewer D.)

## 6. A known weakness: a passed exam can hide a wrong answer
On this family's uncovered problems, new planted units passed the 64-text exam in 13 of 24 single attempts, and only 3 of those 13 had all 96 held-out texts right. The other ten had 91 to 95. (A's refit, up to four attempts: 14 passed, 5 right.)
The brain would stop growing there. **These counts are for 64 texts.**
**Before any `gs.` seed is claimed,** G10's practice counts are taken again with the 128-text exam, on exposed seeds: right set, wrong set, no units, and new units (passed, and passed with every held-out text right). A and B read them first. **G10's thread owns that practice** (plan: `/mnt/project-files/g10/five-word-family3-1223/PLAN-recount-128.md`).
**Done 2026-12-24, confirmed by A and B** (planted sets, exposed seeds, exploratory; the same readers with 64 more exam texts, so not a repeat of the practice):

| Units | Passed the 128-text exam | Of those, all 96 held-out texts right |
|---|---|---|
| right set, 135 units | 48 of 48 | 47 |
| right set, 45 units | 33 of 48 | 25 |
| a wrong set, or no units | 0 | 0 |
| new units after the sets failed, read alone | 8 of 24 | 4 |
| new units beside the best earlier set (report-only) | 10 of 24 | 5 |

A larger exam makes a wrong pass rarer, but half of the passes with new units still hide a wrong answer. Sets the brain grew itself have not been tried.
- **For the start:** no harm to the claim. A start needs every held-out text right as well as a passed exam. It costs tries.
- **For Q:** G10 already counts a pass with a wrong held-out text as not solved.
- **For the live brain it is open.** It has no held-out truth to check against. A and B ruled that one passed exam is enough to stop growing and is reported as "passed", never as "solved" (`g3-grow-on-failure-ROW-1223.md`, section 9). This design takes that over.

## 7. Tests to write before any build
1. No text of Q, taught or tested, is taught or tested in any earlier problem, on every seed used.
2. No exam or held-out text of the earlier problems is taught to any of them, or to Q.
3. Every word of a tested text is taught in every problem, in 5 or 6 groups for the many-word places.
4. A `gs.` pose without a list is refused, or with any problem but its own. Each new unit's birth row lists exactly that one problem.
5. A `gs.` id beside any other family is refused. So is a second Q, or a second set for one problem, outside a named report-only arm on a scratch copy.
6. A set that was not given adds exactly zero to the reader's lines, also after a restart.
7. Giving a set changes no solved reader and no earlier unit, byte for byte.
8. A unit with a list that fires on a solved problem's taught text is let in, and changes none of that problem's taught, exam or held-out answers.
9. A discarded trial is never counted as a failed exam, and no unit is added before the required failures are recorded.
10. With no `gs.` problem posed, every record is byte-identical to today's.

## 8. What this does not settle
- **Budgets.** A second problem may not grow while BETA is unset, and no problem with more than 52 taught texts can open at all; every problem here has 128. Without a rule for both, neither this family nor G10's
  exam can run. **This thread writes one proposal for both, to A and B by 2027-01-31.**
- **Placement seeds.** By default batch k of the whole record is placed with seed S + k. Ten tries of up to 15 batches would walk about 150 seeds upward, into other claims. **This family counts batches per
  problem instead** (`per_problem_ledger`, as G10's binder does), so a run uses seeds S to S + 14 and the claim is sized to that. Batch k of every problem then gets the same positions. The build must show that nothing refuses this and that no answer depends on it.
- **The problem ids.** The build commit brings the closed list (six kinds with their splits, and Q's two kinds) with its own digest, for A and B to sign.
- **Whether growth solves problems often enough** (G10's blocker 1).
- Picking the right set is G10's exam and not this text.

## 9. What changed from r1
| Point | Asked by | Now |
|---|---|---|
| G10's words, not eight fifth words | A, B | section 2 |
| earlier problems share taught texts; only Q's are unseen | A, B | section 2 |
| Q has its own exam and held-out groups (40 then, 56 in r3) | A | section 2 |
| "A has not ruled" on reading two sets | A | gone. A asked for each set alone, then the best two, and for no step that reads all six |
| two sets at most, with B's rule for lowering it | A, B | the rule now gives one, and G10 dropped the pair step (r3, signed) |
| near-misses of the exam | A | section 6 |
| after r2, from B: report-only arms may read more; what "one set" means; the guard's setting; the id list | B | sections 1, 3, 4, 7, 8 |
| after r2, from A: taught answers checked too; a pose names only itself; the placement seed rule; the two kinds of Q | A | sections 2, 3, 5, 7, 8 |
| r3, 2026-12-24: the exam has 128 texts, so Q takes 88 groups, the earlier problems 56 + 72; two of them share about 16 taught groups and up to 25, not 10 | A, B (the exam size) | sections 2, 5, 6 |
