# Design r1: several five-word problems in one brain (2026-12-23). TEXT ONLY

| Item | Value |
|---|---|
| Asked by | reviewers A and B, for G10's amendment 4 (blocker 3). B wants it signed by 2027-01-31, A by 2027-02-28 at the latest |
| Owner | the G3 growth runners thread |
| Status | B agrees the direction and r1 folds B's five changes; B has not signed yet, and A's view is open. Nothing is built, run or seeded. **No code until G10's five-word practice has passed** |
| Replaces | the 2027-03-31 line in `g3-grow-on-failure-ROW-1223.md` ("The same test beside an earlier solved problem") |

## 1. In short
1. Each problem reads only the unit sets chosen for it. A new set is born readable by its own problem alone.
2. All problems share one group of exam and held-out texts that no problem is ever taught.
3. The family gets five more words. Without them it holds seven problems only at the smallest taught size, and that size has just proved too small in the grow-on-failure practice.

## 2. Enough words
A word group is a choice of third, fourth and fifth word. Each gives four texts. 40 groups are kept for exams and held-out texts: 16 and 24, the same for every
problem, so no text a problem is tested on was ever taught to any problem. The rest are dealt out, and no taught text is used twice.

| Fifth words | Groups | Left to teach | Problems at 16 groups (64 texts) | at 32 (128) | at 64 (256) |
|---|---|---|---|---|---|
| 3 (today) | 192 | 152 | 9 | 4 | 2 |
| 8 (proposed) | 512 | 472 | 29 | 14 | 7 |

- G10 needs seven: six earlier problems and a new one. **With today's words that works only at 16 groups.** In the grow-on-failure practice the easy problem was fully right on
  only 7 of 8 seeds at 16 groups, so the taught size will be larger.
- The eight fifth words follow c1dw's own pinned word rule, carried on: cue, dam, den, dig, doe, dry, ear, ego. All 2,048 texts pass the construction check
  B1 (computed, no learner). The other four word lists do not change.
- **Dealing.** One shuffle per seed: the shared 40 groups first, then each problem's groups in turn. It is redrawn until every problem is taught every word. For seven problems
  that accepts about 98% of shuffles at 64 groups and 12% at 32 (computed by B). At 16 groups it accepts none of 4,000, so 16 is not offered for seven problems.
- **The taught size found for the `gf.` problems does not carry over.** With eight fifth words each word is taught in fewer texts, so this family practises its own size.
- It is a new family with its own ids (`gs.`) and its own split stream. c1dw and `gf.` ids stay alone on their homes. Seeds are never shared between the three, because their texts overlap.
- Sharing the exam texts has one cost: a problem's units may fire on texts another problem is tested on. Section 3 stops them from reaching its reader.

## 3. Each problem reads only its chosen sets
**Why.** With planted sets on seeds 9900-9907, the right set alone solved 7 or 8 of 8 new problems, and all six sets read together solved 0 of 8. The right set changes about
23 of the 256 lines per text, all six about 128. More taught texts, up to 12 word groups, did not help. (G10's offline look, exploratory, four-word texts:
`/mnt/project-files/g10/pick-first-look-1223/`, `part2.txt`, and `part4.txt` for the word groups.)

**What exists.** A unit can carry a list of problems that may read it, and the reader's feed is already filtered by that list. A unit without a list is read by every later problem. That
default is the crowding.

**Proposed:**
- A `gs.` problem grows units only with a list, and at birth it holds that problem alone. A pose without a list is refused.
- A new problem therefore starts by reading no grown units. This is step 0 of G10's exam.
- A set is chosen by adding the new problem to that set's list. That operation (`unit_scope_grant`) is refused today as "not built". **G10 owns its design**; this
  family only needs it to be recorded, replayed after a restart, and refused on the live home.
- A list never loses a problem, and choosing a set changes no solved reader, no unit weight and no earlier answer.

## 4. How many sets 256 lines can carry
Two different numbers:

| Question | Answer now |
|---|---|
| How many sets can the brain **hold**? | Not limited by the lines, if section 3 holds: a set that is not chosen adds nothing to the lines a problem reads. The limit is time and memory, to be measured |
| How many sets can one problem **read together**? | One works. Two is uncertain: the right set plus one other solved 2 to 8 of 8, depending on the set. Six fails |

- **So the proposed limit is two sets read together.** B's ruling on G10's exam needs no more: each set alone first, then the best pair, in place of reading all six. **A has not ruled on that yet.** If
  A keeps the step that reads all six, this limit does not cover that step, and its failure is reported as crowding, never as "the sets lacked the answer".
- **What would lower it to one (B's rule).** A pair is read only after every single set has failed, so what counts is whether two sets solve together what neither solves alone.
  Two stays if G10's practice finds a pair right on at least 7 of 8 seeds whose sets are each right on at most 1 of 8. Otherwise the limit is one.
- These numbers are for four-word texts and planted sets. **The practice that opens the code must use this family's own eight fifth words, its dealing and its own taught size.** A pass on
  today's three fifth words does not qualify it.

## 5. What must stay true for earlier problems
Every exam and held-out answer of every solved problem is the same before and after a new problem is taught, grown or given a set. Any change is a FAIL.

**The exam check beside solved problems.** When solved problems are held, each attempt is a trial that can be discarded, and a discarded trial leaves no failed exam on record. The exam check is
therefore refused beside held problems today (`EXAM_HELD`). In a shared brain it must keep trying until four failures are recorded. The grower's own stop on discarded trials
ends the run as paused, never as grown. (Found by reviewer D.)

## 6. Tests to write before any build
1. No taught text appears in two problems, or in the shared exam or held-out texts, on every seed used.
2. Every word of the shared texts is taught in every problem.
3. A `gs.` pose without a list is refused, and so is a `gs.` id beside any other family.
4. A set that is not chosen gives the reader exactly zero, also after a restart.
5. Choosing a set changes no solved reader and no earlier unit, byte for byte.
6. A discarded trial is never counted as a failed exam, and no unit is added before four are recorded.
7. With no `gs.` problem posed, every record is byte-identical to today's.

## 7. What this does not settle
- **Budgets.** A second problem may not grow while BETA is unset, and no problem with more than 52 taught texts can open at all. Without a rule for both, neither this family nor G10's
  exam can run. **This thread writes one proposal for both, to A and B by 2027-01-31.**
- **Whether grown sets behave like planted ones.** That waits for the growth confirmation.
- The third arm of Luan's ask, picking the right set, is G10's exam and not this text.

## 8. Questions for A and B
1. Five more words? **B: yes.** A: open.
2. One shared group of exam and held-out texts? **B: yes.** Separate ones need 56 or more groups a problem, so 512 groups would hold nine problems at 16 taught groups and four at 64. A: open.
3. Two sets read together at most, with section 4's rule for lowering it? **B: yes, with that rule.** A: open.
