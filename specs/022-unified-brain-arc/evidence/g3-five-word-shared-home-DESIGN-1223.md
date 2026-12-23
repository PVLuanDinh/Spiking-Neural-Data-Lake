# Design r2: several five-word problems in one brain (2026-12-23). TEXT ONLY

| Item | Value |
|---|---|
| Asked by | reviewers A and B, for G10's amendment 4 (blocker 3). B wants it signed by 2027-01-31, A by 2027-02-28 at the latest |
| Owner | the G3 growth runners thread |
| Status | for A and B to sign. r1 was not signed; r2 folds both rulings (section 9). Nothing is built, run or seeded. **No code until A and B sign this text** |
| Word family | G10's third one, at 32 taught groups. It met every bar of G10's practice (planted sets, exposed seeds, fourth look, exploratory); A and B confirmed the reading |
| Replaces | the 2027-03-31 line in `g3-grow-on-failure-ROW-1223.md` ("The same test beside an earlier solved problem") |

## 1. In short
1. Each problem reads **one** unit set: one it was given, or the one it grew. A new set is born readable by its own problem alone.
2. A home carries several earlier problems and one new problem, Q. None of Q's texts, taught or tested, is ever used by an earlier problem.
3. Earlier problems share their taught texts with each other, and share one block of exam and held-out texts.

## 2. Words and texts
Words: ace act; add ape; arc ark art ash axe bag; beg bet big bin bit bow; cue dam den dig doe dry. A word group is a choice of third, fourth and fifth word, and gives
four texts. That makes 216 groups and 864 texts.

| Part | Groups | Used by |
|---|---|---|
| Q's exam | 16 (64 texts) | Q only |
| Q's held-out texts | 24 (96) | Q only |
| Q's taught texts | 32 (128) | Q only |
| Earlier problems' exam and held-out texts | 16 + 24 | every earlier problem; taught to none |
| Earlier problems' taught texts | 104 to draw from, 32 for each problem | shared among the earlier problems |

- **Why Q has its own exam and held-out texts (A).** A brain is kept as a start only if its earlier problems got every held-out text right. If Q were tested on those same texts, Q would be tested on texts its sets were selected on.
- **Why earlier problems may share.** Each has its own reader and its own labels. With separate texts, the 104 groups would hold only three, and G10's start may take ten tries.
- **Dealing.** One shuffle per seed, from a stream of its own. Each taught block of 32 then has single groups swapped at random until every one of its many-place words is in 5 or 6 of them.
  Checked on 200 made-up shuffles with no learner: Q and ten earlier problems could always be dealt.
- **One Q per home.** The words have no room for a second new problem with unseen texts at this size (it would need 72 more groups, leaving the earlier ones 32). A longer stream needs more words, and a new practice.
- **Ids.** A family of its own (`gs.`), with its own split stream and no `future_d`. c1dw and `gf.` ids stay alone on their homes. Seeds are never shared between the three, because their texts overlap.
- **The taught size is 32.** The grow-on-failure practice also ended on 32 groups, on its own words.

## 3. Each problem reads only its own set
**Why.** With planted sets, the right set alone solved 47 of 48 (problem, seed) cases, and all six sets read together solved 0 of 48. The other sets change lines that have nothing to do with the answer
(G10's fourth look, `/mnt/project-files/g10/five-word-family3-1223/`).

**What exists.** A unit can carry a list of problems that may read it, and the reader's feed is already filtered by that list. A unit without a list is read by every later problem. That default is the crowding.

**Proposed:**
- A `gs.` problem grows units only with a list, and at birth it holds that problem alone. A pose without a list is refused.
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

- So the claim stays "each set alone failed", never "the existing neurons could not solve it".
- These numbers are for planted sets. Whether sets the brain grew itself behave the same waits for the growth confirmation.

## 5. What must stay true for earlier problems
Every exam and held-out answer of every solved problem is the same before and after a new problem is taught, grown or given a set. Any change is a FAIL.

**The exam check beside solved problems.** When solved problems are held, each attempt is a trial that can be discarded, and a discarded trial leaves no failed exam on record. The exam check is
therefore refused beside held problems today (`EXAM_HELD`). In a shared brain it must keep trying until four failures are recorded. The grower's own stop on discarded trials
ends the run as paused, never as grown. (Found by reviewer D.)

## 6. A known weakness: a passed exam can hide a wrong answer
On this family's uncovered problems, new planted units passed the 64-text exam in 13 of 24 single attempts, and only 3 of those 13 had all 96 held-out texts right. The other ten had 91 to 95. (A's refit, up to four attempts: 14 passed, 5 right.)
The brain would call such a problem solved and stop growing.
- **For the start:** no harm to the claim. A start needs every held-out text right as well as a passed exam. It costs tries.
- **For Q:** G10 already counts a pass with a wrong held-out text as not solved.
- **For the live brain it is open.** It has no held-out truth to check against. The grow-on-failure practice reports the same count on its own problems, and A and B then decide whether one passed exam is enough. This design takes over whatever they decide, and proposes no change of its own.

## 7. Tests to write before any build
1. No text of Q, taught or tested, is taught or tested in any earlier problem, on every seed used.
2. No exam or held-out text of the earlier problems is taught to any of them, or to Q.
3. Every word of a tested text is taught in every problem, in 5 or 6 groups for the many-word places.
4. A `gs.` pose without a list is refused. So is a `gs.` id beside any other family, a second Q, and a second set for one problem.
5. A set that was not given adds exactly zero to the reader's lines, also after a restart.
6. Giving a set changes no solved reader and no earlier unit, byte for byte.
7. A discarded trial is never counted as a failed exam, and no unit is added before the required failures are recorded.
8. With no `gs.` problem posed, every record is byte-identical to today's.

## 8. What this does not settle
- **Budgets.** A second problem may not grow while BETA is unset, and no problem with more than 52 taught texts can open at all; every problem here has 128. Without a rule for both, neither this family nor G10's
  exam can run. **This thread writes one proposal for both, to A and B by 2027-01-31.**
- **Whether growth solves problems often enough** (G10's blocker 1).
- Picking the right set is G10's exam and not this text.

## 9. What changed from r1
| Point | Asked by | Now |
|---|---|---|
| G10's words, not eight fifth words | A, B | section 2 |
| earlier problems share taught texts; only Q's are unseen | A, B | section 2 |
| Q has its own 40 exam and held-out groups | A | section 2 |
| "A has not ruled" on reading two sets | A | gone. A asked for each set alone, then the best two, and for no step that reads all six |
| two sets at most, with B's rule for lowering it | A, B | the rule now gives one, and G10 dropped the pair step (r3, signed) |
| near-misses of the exam | A | section 6 |
