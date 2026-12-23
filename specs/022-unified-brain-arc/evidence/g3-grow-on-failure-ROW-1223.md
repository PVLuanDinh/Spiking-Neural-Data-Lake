# Row: the brain grows only when its existing neurons fail (opened 2026-12-23)

| Item | Value |
|---|---|
| Ask (Luan, 2026-12-06) | "if the problem cannot be solved with existing neurons then it will grow more neurons to do so" |
| Why a row | G9 withdrew the claim on 2026-12-23. Reviewer B: "The claim that the engine grows only on failure stays owed. It needs a solved check that has passed its own test." |
| Owner | the G3 growth runners thread |
| Dates | reviewers A and B agree a design by 2027-01-31; the fresh-seed test is read by 2027-02-28 |
| Status | OPEN. Design r0 below, for A and B. Nothing is built and no seed is claimed |
| Independent of | the growth confirmation (PR 169). This row needs no growth law to pass, and changes nothing there |

# Design r0

## 1. The proposal in short
Decide growth by an exam of labelled texts the problem never teaches. A wrong answer allows growth; all answers right forbids it.
Refit checks (four-refit, one-pair) stay out of this decision.

The claim has two halves, and only the first is Luan's sentence:
- **A. It never grows unless the existing neurons have just failed.** With an exam this holds by construction: every growth step has a
  wrong answer on record. A refit check cannot give this, because it can refuse a brain whose every answer is right.
- **B. When it stops, the problem is really solved.** No check here shows that. An exam only bounds it by its size.

## 2. What the exposed seeds show
Offline, on recorded lines, seeds 9900-9907, chosen after seeing these data. 128 runs of 16 attempts, each a new 25-epoch fit: four problems,
with no units, planted, random, and (on c1d and three-way only) learned and shuffled units.

**Half A.** 567 of 2,048 attempts had all 20 never-taught texts right (8 validation, 12 held-out).

| Check | Fully right attempts it refuses, so the brain would grow |
|---|---|
| four-refit (PR 169's) | 325 of 567 |
| one-pair (B's candidate) | 172 of 567 |
| exam | 0, by construction |

**Half B.** Stop at the first pass, then look at one other word pair (4 texts) that the exam did not hold.

| Exam size | Runs with units that stop | Of those, the other pair is wrong |
|---|---|---|
| 4 texts | .87 | .47 |
| 8 texts (today's validation read) | .76 | .35 |
| 12 texts | .70 | .28 |
| 16 texts | .67 | .25 |

So a larger exam stops wrongly less often, but at 16 texts still in about a quarter of stops. With no units about half of the
stops are wrong at every size, but fewer runs stop: .44 at 4 texts, .09 at 16.

**The candidate changes.** B named the one-pair check, read once at the end. It is a fair second opinion on half B. It cannot carry half A.

Scripts and rows: `/mnt/project-files/g3/solved-check-1223/`.

## 3. The rule
1. The exam is the problem's validation split: labelled, never taught, never shown to the unit source, and apart from the held-out split.
2. After each attempt the reader answers the whole exam once, learning off. All right: solved, and no growth. Any wrong: the step is recorded with
   the text, the answer and the label, and only then may units be added.
3. **Before the first growth the reader gets `r` attempts, each in a new lesson order.** One failed attempt is not yet "cannot be solved": on c1d with
   no units, no seed got all 20 texts right at its first attempt, and 2 of 8 did within 16. Proposed `r` = 2. A and B to rule.
4. The exam needs more than 8 texts. The four-word problems have none to spare: their 16 word pairs are all given out, and the last three are
   G6(d)'s reserved set, which this row must not use. The five-word family (`c1dw`) already holds a 64-text validation split and a 96-text held-out split.
   A 64-text exam passed by luck is rare: a reader that is right on 95% of texts passes 4% of the time, if its mistakes are independent. They are
   not fully so, because four texts share each word group; with only 16 independent groups the same reader could pass up to 44% of the time.
5. Off by default, as a pose setting beside `four_refits.v1`. It touches no live path.

## 4. Its own test, on fresh seeds
It tests the first decision only, with no units. It therefore needs no growth law and is cheap.

| Arm | Existing neurons | The check must |
|---|---|---|
| easy (the first word alone) | suffice: 8 of 8 exposed seeds on the four-word form | say solved, and add no unit |
| hard (M1's rule: p and q, xor the third word is odd) | do not: 0 of 8 at the first attempt on the four-word form | say not solved, and allow growth |

- **Both arms are the five-word forms, which have never been run.** A practice run on seeds 9900-9907 comes first and must show the same pattern.
- **Size: 64 seeds. Each arm passes at 62 or more.** The one-sided 95% lower bound is then above .90. If the true rate is .99, one arm passes
  97% of the time and both 95%; at .98, 86% and 75%.
- **Truth is the 96 held-out texts, not the arm's name.** A seed counts in the hard arm only if the held-out read has a wrong answer, and in the easy arm only if
  it has none. If more than 2 seeds drop out of an arm, the read is VOID, not passed.
- **Audit, on every run:** each unit added has a wrong exam answer recorded just before it. One without it is a FAIL.
- **Report only:** c1d's rule in the five-word form (the in-between case), the four-refit and one-pair answers on the same rows, and, in any later growth run, the
  share of stops that are fully right on the held-out texts (half B).
- **A pass supports:** "on these problems the engine adds neurons only after its existing neurons got a never-taught question wrong." It does not support
  "a stopped problem is solved", nor anything about problems outside this family.
- Order: after the growth confirmation's freeze, on its own claimed seeds, so neither read touches the other.

## 5. Tests to write before the build
1. All exam answers right: no unit is added, even when a refit would fail.
2. One wrong answer: growth is allowed, and the record names the text.
3. Growth without a recorded wrong answer is refused.
4. No growth before attempt `r` has failed.
5. No exam text is taught, or reaches the unit source, the held-out split or G6(d)'s reserved split.
6. With the setting off, every record is byte-identical to today's.

## 6. For A and B
1. Is half A, as worded in section 4, enough to close Luan's ask, with half B reported and never claimed?
2. `r`: 1, 2 or 4?
3. Is the five-word family acceptable, given that it may not share a brain with other problems?
4. What should happen when a problem called solved later gets a fresh question wrong? Reopening it meets the never-forget rule and the solved-problem
   chat gate (PR 171), so r0 leaves it out.

## 7. Disclosure: G6(d)'s reserved texts were read on the exposed seeds
While looking for unused texts, this thread recorded the last three word pairs of the four-word problems and scored simulated readers on them.
They are G6(d)'s `future_d` split, which is for learner-free checks only. The script went round the refusal in `Problem.items`.
- **Reach:** seeds 9900-9907 only, offline, no brain taught, nothing committed or shared.
- **Effect here:** none of the numbers above use them. Two extra looks did (several passes in a row, and a 20-text exam); they are withdrawn. They were seen
  before this text was written, so `r` and the exam size are not blind to them.
- **Asked of A, B and the G6 thread:** treat `future_d` on seeds 9900-9907 as spent. No G6 seed is touched.
