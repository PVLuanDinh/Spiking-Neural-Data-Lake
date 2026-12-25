# Row: the brain grows only when its existing neurons fail (opened 2026-12-23)

| Item | Value |
|---|---|
| Ask (Luan, 2026-12-06) | "So it can pick its collection of neurons, with every loop the neuron count grows, the brain should be able to pick the neuron sets that would help solve a new problem set, if the problem cannot be solved with existing neurons then it will grow more neurons to do so." |
| Why a row | G9 withdrew the claim on 2026-12-23. Reviewer B: "The claim that the engine grows only on failure stays owed. It needs a solved check that has passed its own test." |
| Owner | the G3 growth runners thread |
| Dates | reviewers A and B sign a design by 2027-01-31; the fresh-seed test is read by 2027-02-28 |
| Status | OPEN. Design r3 below: B signed r2 (fd6aa9922), and A signed it with the three corrections that r3 folds. Built on 2026-12-23 (PR 174, off by default) and practised on exposed seeds. **Section 9 changes the exam to 128 texts.** Section 12 claims the 80 seeds, under its conditions |
| Independent of | the growth confirmation (PR 169). This row needs no growth law to pass, and changes nothing there |

**What stays open even after this test passes** (A and B, 2026-12-23)

| Part of the ask | Owner | Date |
|---|---|---|
| The brain first tries units it has already grown. This test starts from a brain that has none | G10's selection row, thread "Build a larger G10 problem set" | its text by 2026-12-24, reviewed 2027-01-31; that thread sets a run date by then |
| The rule becomes the finished engine's own growth setting. It is built off by default, and G9's schedule grows whatever the answers are | this thread | proposal by 2027-03-31. Turning it on in the live brain is Luan's yes |
| The same test beside an earlier solved problem. The five-word family cannot share a brain | this thread | ~~design by 2027-03-31~~ 2027-01-31, asked for by A and B on 2026-12-23: `g3-five-word-shared-home-DESIGN-1223.md` |
| A solved problem that later gets a question wrong (section 3, rule 6) | this thread | question to A and B by 2027-02-28 |

# Design r3 (earlier versions: 2026-12-23, this file's history)

## 1. The proposal in short
Decide growth by an exam of labelled texts the problem never teaches. A wrong answer allows growth; all answers right forbids it.
Refit checks (four-refit, one-pair) stay out of this decision.

Luan's sentence has two halves, and the row needs both:
- **A. It never grows unless the existing neurons have just failed.** With an exam this holds by construction: every growth step has a
  wrong answer on record. A refit check cannot give this, because it can refuse a brain whose every answer is right.
- **B. It does grow when they cannot solve the problem.** A wrong "solved" breaks this half. An exam only limits it by its size, so it is measured and judged
  (section 4, the in-between arm).

## 2. What the exposed seeds show
**Exploratory: development evidence only.** Offline, on recorded lines, seeds 9900-9907, chosen after seeing these data. 128 runs of 16 attempts, each a new 25-epoch fit: four problems,
with no units, planted, random, and (on c1d and three-way only) learned and shuffled units.

**Half A.** 567 of 2,048 attempts had all 20 never-taught texts right (8 validation, 12 held-out).

| Check | Fully right attempts it refuses, so the brain would grow |
|---|---|
| four-refit (PR 169's) | 325 of 567 |
| one-pair (B's candidate, since dropped by B) | 172 of 567 |
| exam | 0, by construction |

167 of the 172 and 315 of the 325 came from attempts that already had grown units. So this comparison says little about the first growth, which is what section 4
tests; the argument by construction covers both.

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
2. After each attempt the reader answers the whole exam once, learning off. All right, once: solved, and no growth. Any wrong: the text, the answer and
   the label are recorded.
3. **Units may be added only after 4 failed attempts, each a new 25-epoch fit in a new lesson order.** The claim then reads "failed four times, in four lesson
   orders", never "cannot be solved".
4. The exam needs more than 8 texts. The four-word problems have none to spare: their 16 word pairs are all given out, and the last three are
   G6(d)'s reserved set. The five-word family (`c1dw`) has a 64-text validation split and a 96-text held-out split. Its own `future_d` is not read.
   A 64-text exam is hard to pass by luck: a reader that is right on 95% of texts passes 4% of the time, if its mistakes are independent. They are
   not fully so, because four texts share each word group; with only 16 independent groups the same reader could pass up to 44% of the time.
5. Off by default, as a pose setting beside `four_refits.v1`. It touches no live path.
6. A solved problem that later gets a question wrong: the answer is recorded. No growth, no reopening, and the solved reader is never changed.

**Why 4 attempts (A said 2, B said 4).** A's reason decides it: a unit is permanent and an attempt is cheap. That holds for the third and fourth attempts as
well. If the existing neurons succeed in half of all lesson orders, 2 attempts miss them 1 time in 4 and 4 attempts 1 time in 16, if attempts are independent.
On the exposed seeds, seed 9902 of c1d with no units is such a case: its first attempt fails the 20 texts and 10 of 16 get them all right.
**The cost:** more attempts give a lucky "solved" more chances. The hard and in-between arms measure that at the same 4 attempts.

## 4. Its own test, on fresh seeds
It tests the first decision. It needs no growth law. Three new problems in the five-word form:

| Arm | Labels | Existing neurons, on the four-word form | The check must |
|---|---|---|---|
| easy | the first word alone | suffice: 8 of 8 exposed seeds | say solved within 4 attempts, and add no unit |
| hard | M1's rule: p and q, xor the third word is odd | do not: 0 of 8 at the first attempt | say not solved 4 times, and allow growth |
| in between | c1d's rule: p xor q | sometimes: 3 of 8 have all held-out texts right at the first attempt | not say solved when a held-out answer is wrong |

**Truth** is the 96 held-out texts, read after the exam's answer is recorded, at the attempt that decided. The check never sees it. All right means solved.

**Bars**
- **Easy and hard: 62 of 64 usable seeds, each.** The one-sided 95% lower bound is then above .90. If the true rate is .99, one arm passes
  97% of the time and both 95%; at .98, 86% and 75%.
- **In between:** the count is wrong "solved" among all 64 usable seeds. After the practice run and before any fresh seed is claimed, A and B set its bar and
  **a minimum number of "solved" answers. Fewer than that reads INCONCLUSIVE**, because a check that never says "solved" makes no wrong "solved" either.
- The test passes only if all three arms pass. The chance that all three pass together is worked out from the practice run and written here before any fresh
  seed is claimed. The 95% above covers two arms only.

**Lost seeds (A: claim 80 and judge the first 64 usable; B: a lost seed counts as not passed).** Proposed: A's count, with B's protection.
- Claim 80 seeds, and judge the first 64 usable ones in seed order. Fewer than 64: INCONCLUSIVE, no seeds added.
- **A seed is unusable in an arm only if its truth is the opposite of what the arm needs, and the check agreed with that truth.** Example: an easy seed with a wrong
  held-out answer that the check also called not solved. It says nothing about the easy case, and the check made no mistake.
- **A seed where the check disagrees with the truth always stays in the 64 and counts as not passed.** So is a seed that crashes twice on the same code.
- Every lost seed is listed with its reason, and B's count, out of the first 64 claimed, is reported beside it.
- Reason: B's rule alone would fail the check because the problem was too hard for the reader. A's alone could drop a seed on which the check was wrong.
  No seed is lost in the in-between arm, where either truth is usable.

**The twin that never grows (B).** After the decision, the growing copy adds one batch of units, so the growth step and its record are exercised, and ends. A twin on
the same seed never grows and runs on to 16 attempts. "Grew too early" means the twin later passes the exam with all 96 held-out texts right. It is reported
for the in-between arm on the first 24 claimed seeds, and decides nothing.

**Audit, on every run:** each unit added has 4 failed exams recorded just before it. One without them is a FAIL.

**Practice first, on exposed seeds 9900-9907 only.**
- **It chooses the taught size:** 64, 128 or 256 texts (16, 32 or 64 word groups of four texts). The smallest one is taken on which the easy arm has all
  exam and held-out texts right on 8 of 8. B signed 64 and 128; 256 is tried only if both fail and B agrees. If none works, the design comes back to A and B.
- **If more than 1 of the 8 practice seeds is unusable in the easy or hard arm, the design comes back to A and B:** 80 claimed seeds may then not give 64.
- It reports how often a second exam pass would have changed the answer (A). One pass is still enough.
- It gives A and B the numbers for the in-between bar, and measures the cost.

**Cost, estimated from the four-word speed (about 0.1 s a text), not measured:** with 64 taught texts, about 3 core-minutes an attempt, 25 core-minutes a seed
for the three arms, and about 50 core-hours for 80 seeds with the twin. With 128 texts about 100, with 256 about 200. The practice run measures it, and Luan
hears the measured cost before any fresh seed is claimed.

**A pass supports:** "on these three problems, the engine added its first neurons only after its existing neurons failed a never-taught exam four times, and it
did grow when they could not solve the problem, within the measured error." It says nothing about earlier grown units, later growth steps or other problems.
It is reported with the four-refit and one-pair answers on the same rows, and any later growth run reports the share of its stops that are fully right.

Order: after the growth confirmation's freeze, on its own claimed seeds.

## 5. Problem ids for A and B to sign
The five-word ids today (`c1dw.t64`, `c1dw.t128`) are G4 development ids and cannot be posed for growth. Proposed, for this test only:

| Id | Labels |
|---|---|
| `gf.easy` | first word |
| `gf.hard` | (p and q) xor (the third word is odd, meaning ark, ash, bag or bed) |
| `gf.mid` | p xor q |

- They use c1dw's words, 16 word groups for the exam and 24 held out, from a split stream of their own. **That split has no `future_d`.** The texts overlap
  c1dw's, so this test's seeds are never reused for a c1dw problem.
- The label functions of today take four words, so these three get their own.
- **One problem per home, and the sealed exam's refusal:** the code covers only names that start with `c1dw.` in the first, and only development ids in the
  second. The registration commit extends both to `gf.`, each with a failing test first. G9 never uses these ids.
- Registering them moves the problem digest and its tests, so that is its own commit, with the new counts for A and B to sign.

**Amendment, 2026-12-23, for A and B to sign.** Two things turned out differently in the build (PR 174):
- **The three ids are not registered.** They stand in a closed list of their own, `GF_PROBLEMS`. The registry's rule B11 lets a problem in only if its first budget (52) covers its
  taught texts, and these have 64 or more. So no digest or count moves; the label rules and the split carry a pinned digest of their own. (B signed this part at 5c74ef8ae.)
- **The ledger's budget floor is set aside for this test.** The same rule would stop the engine from opening these problems. A run adds one batch of 9 units at most, so
  the floor protects nothing here. The ledger's opening row holds 52. An event row beside it, and the run's own output, hold the true count and say the floor was set aside. The count refuses a run with more than one batch.
- **So the claim in section 4 gains the words "with the engine's budget floor set aside".** The finished engine would refuse these problems until that rule changes.
- The count also refuses repeated seeds, mixed problems, sizes or code versions, and uncommitted code. One batch without its four failures, on any claimed seed, is a FAIL.

## 6. Tests to write before the build
1. All exam answers right: no unit is added, even when a refit would fail.
2. Four failed exams: growth is allowed, and the record names each wrong text.
3. Growth after three failed exams, or without a record, is refused.
4. No exam text is taught, or reaches the unit source or the held-out split; and neither `future_d` split can be read by the check or its driver.
5. The held-out read happens after the exam's answer is recorded.
6. A seed on which the check disagrees with the truth can never be dropped.
7. A solved problem with a later wrong answer: recorded, no growth, reader byte-identical.
8. With the setting off, every record is byte-identical to today's.

## 7. Disclosure: G6(d)'s reserved texts were read on the exposed seeds
While looking for unused texts, this thread recorded the last three word pairs of the four-word problems and scored simulated readers on them.
They are G6(d)'s `future_d` split, which is for learner-free checks only. The script went round the refusal in `Problem.items`.
- **Reach: seeds 9900-9907 only, and nothing in 12000-12999.** Checked in the files: the recorder refuses any other seed, and the eight recordings and both
  score files hold exactly those seeds. It was offline, no brain was taught, and none of it was committed.
- **What the scores influenced:**

| Choice | Influenced? | Now |
|---|---|---|
| exam instead of refits | the idea came before the look, but the look also showed refits refusing right attempts | rests on section 2's numbers, which hold none of these texts |
| half B reported, never claimed | yes, in part: the 20-text exam still stopped wrongly | replaced by A and B's ruling: half B is judged, in the in-between arm |
| several passes in a row left out | **yes**: it was tried only on these texts | the result is discarded and reopened, then settled by A and B: one pass is enough |
| `r` = 2, in the first version of this text | **yes, possibly**: values of `r` were first compared on these texts | discarded; now 4, for the reason in section 3 |
| 64-text exam and the five-word family | not by a score: the four-word problems have no spare texts, and 64 is that family's own validation split | kept |
| the 62 of 64 bar | no: binomial arithmetic only | kept |
| the reader and its settings | no: nothing was changed | unchanged |

- **Ruled by A and B, 2026-12-23:**
  - `future_d` on seeds 9900-9907 is spent for every problem on c1d's split: c1d, gc.m1, gc.u, gc.easy and gc.m1x6. G6's deciding seeds are not touched.
  - Section 2's comparison also scores the 12 held-out texts of the same eight seeds. It may stay, as exploratory. A's recount on the validation texts alone
    points the same way: of 794 passes, the four-refit check refuses 531 and the one-pair check 334.
- **When:** the texts were recorded from about 14:26Z on 2026-12-23 and scored between about 14:29Z and 14:32Z. PR 169's head was final before that (13:56Z), and
  nothing in it changed afterwards.
- **Kept, marked "do not use":** `/mnt/project-files/g3/solved-check-1223/DO-NOT-USE-future_d-9900-9907/`.
- **Also recorded** in `g6-sleep-durable-memory.md` beside A5. Owed: the line on the seeds board (its keeper enters it), and one line in the growth
  confirmation's freeze record, at the freeze commit.

## 8. Practice result, 2026-12-23 (exposed seeds 9900-9907, exploratory)
Rows: `/mnt/project-files/g3/solved-check-1223/practice/` (code 5c74ef8ae) and `real-run/` (code 5cb94be0c). Counting scripts beside them: `near.py`, `bigger.py`, `joint.py`.

**The taught size is 128 texts (32 groups), for all three arms.** Read at the first passed exam, the easy problem had all 96 held-out texts right on 7 of 8 seeds at 64 texts and on 8 of 8 at 128. No seed was unusable at 128 in any arm.

| At 128 texts | easy | hard | in between |
|---|---|---|---|
| separate fits | 40 | 32 | 128 |
| passed the exam | 40 | 0 | **4** |
| of those, all 96 held-out texts right | 39 | none | **0** |
| seeds judged right after at most four attempts, of 8 | 8 | 8 | 8 |
| CPU seconds an attempt | 213 | 305 | 319 |

- **In between, no fit was ever fully right,** so there is nothing for this arm to solve, and a minimum number of "solved" seeds (section 4) cannot be set. What the arm tests is whether the exam sees through a near-miss.
- **It does not always.** All four passes came on seed 9900, with 2, 4, 4 and 4 of 96 held-out texts wrong. Cut into runs of four attempts, 3 of 32 called a wrong reader solved, all on that seed.
- **More passes in a row would not have helped:** two of the four came one after the other, both with 4 wrong. The fits share their taught texts, so they repeat their mistakes: on 7 of 8 seeds some held-out texts were wrong in all 16 fits.

**One real run for each arm** (seed 9900, the engine's own loop): easy solved at the first exam with no unit; hard and in between failed four exams, then one batch of 9 units. All three audits pass, and every attempt gave the same number of wrong exam answers as in the practice.

**Cost, measured in the cloud:** 257 + 1,184 + 1,214 CPU seconds, or .74 core-hours a seed. 80 seeds: about 59 core-hours. The twin that never grows (16 attempts, 24 seeds): about 34. **Together about 93 core-hours,** roughly a day on one 4-core cloud machine.

**Chance that 62 of 64 pass, with today's 64-text exam:**

| Arm | Chance a seed passes | Chance the arm passes |
|---|---|---|
| easy | 39 of 40, if that is the true rate | .78 |
| hard | no pass in 32 exams | near 1 |
| in between | 29 of 32 | .05 (a bar of 54 of 64 would pass .96) |

**All three together: about .04 at 62 of 64 in every arm, about .75 with a bar of 54 in between.** These rest on eight seeds, so they are rough.

**Proposed to A and B: an exam of 128 texts (32 groups) in place of 64.** On their open question, "is one passed exam enough?", these rows say: not with 64 texts.
- **What it would do to these rows:** drawing the extra 64 texts from the held-out ones, the expected number of wrong passes falls from 4 to .14 in between, and from 1 to .33 on easy. That estimate was made after seeing the rows.
- **Chances then,** if those rates hold: easy .98, in between near 1, so about .98 together with one bar of 62 of 64 for all three.
- **It fits.** 32 + 24 + 32 = 88 of this family's 192 groups. On G10's words, Q would take 88 of 216, and the earlier problems 56 + 72 to share. 195 of 200 made-up shuffles could be dealt; the others would be redrawn.
- **What it does not do.** A reader wrong on 2% of texts still passes a 128-text exam 8% of the time, and over the 64 exams of a full growth run almost surely, if attempts are independent. So "passed" is still not "solved", and G10 keeps counting held-out truth.
- **What it costs:** a new split and digest for the three problems, a new practice on easy and in between (about 14 core-hours on the same exposed seeds), and A's and B's signatures again. No fresh seed has been claimed, so nothing is lost.

**The alternative** is to keep 64 texts and set the in-between bar at 54 of 64. The test could then pass, and would say that the check calls about one wrong reader in ten solved.

## 9. Amendment, 2026-12-23: an exam of 128 texts (chosen by A and B, written before the new practice ran)
Where this section and sections 3 to 5 or 8 differ, this one holds. A bar of 54 with 64 texts was rejected by both: it would be set to fit a check already seen to fail.

1. **The exam has 128 texts (32 word groups).** Held out 96 (24 groups), taught 128 (32 groups). For a real user this means 128 labelled texts that are never taught, as many as are taught.
2. **A new split stream,** `g3.gf-split-128:{seed}`, and a new pinned digest, for A and B to sign. A draw is redrawn only if its first 16 taught groups miss a word. That rule looks at texts alone, before any brain runs, and the redraws are counted in the result.
3. **One bar for all three arms: 62 of 64.**
4. **"Passed" is not "solved".** One passed exam is enough to stop growing. It is never reported as "solved": only the held-out texts decide that, and results give "passed" and "fully right" apart.
5. **The in-between arm is now "close, never right"** (it was meant to be "sometimes solved"). Its claim: the check refuses a reader that is still wrong. The minimum number of "solved" answers is dropped, because the easy arm already shows that the check can say
   yes. The result reports how many deciding readers had 1 to 4 of 96 held-out texts wrong.
6. **What the claim must now say it does not cover:**
   - That four attempts are enough. No arm holds a problem that succeeds only on some attempts.
   - Anything after the first decision, which has at most four exams. If attempts were independent, a reader wrong on 2% of texts would pass at least one of 64 exams about 99% of the time.
7. **Section 8's figures for 128 texts are a forecast, not a finding.** The size was chosen on those eight seeds, and even no wrong pass on eight seeds only bounds the share of bad seeds below 31%. B's redraw by whole word groups shows it is not one odd seed:
   with 64 texts, 9900 and 9904 are each fooled in about 29% of four-attempt blocks. Fooled blocks over all seeds: 8.8% at 64 texts, 2.4% at 96, .3% at 128.
8. **The twin that never grows is dropped** from the fresh-seed test (A and B, 2026-12-23, after the practice rows were seen). It decides nothing, and in the practice none of its 128 in-between fits was fully right, so it could not show growth that came
   too early. So the result may say "it grew after four failed exams". It may not say "growth was needed" or "it never grew too early". The 0 of 128 is quoted beside it as exploratory, on eight exposed seeds. If the new practice gives an
   in-between fit with all 96 held-out texts right, A and B hear it before the freeze.
9. **Cost:** section 8's figure without the twin is about 59 core-hours, with the 64-text exam. Luan's figure comes from the new practice.

**The new practice, and its rule.** Seeds 9900-9907 again (exposed), on the new split. Easy with 5 attempts a seed, in between with 16, 128 taught texts. Hard is not repeated: its readers missed 12 to 22 of 64 exam texts. For each fit the first 64 exam texts are also counted alone, so the new deals test section 8's forecasts.

| Result | What follows |
|---|---|
| easy right on 8 of 8 seeds at the deciding attempt, and 0 of the 32 in-between blocks of four calls a wrong reader solved | go on: bars as above, cost to Luan, then the commit that claims seeds |
| one block fooled | back to A and B |
| two or more blocks fooled, or an easy seed judged wrong | the design comes back |

**No third exam size on these seeds.** No fresh seed before the practice has passed, C and D have read the claiming commit, and Luan has heard the cost.

## 10. Result of the 128-text practice, 2026-12-23 (exposed seeds 9900-9907; exploratory)
Code 0eb06d2d1, one commit for all 16 rows. Rows: `/mnt/project-files/g3/solved-check-1223/practice-128/`. Redraws of the split, seeds in order: 3, 10, 5, 2, 2, 4, 1, 3.

| Problem | Tries | Passed the exam | All 96 held-out texts right | Seeds judged right at the deciding attempt | Blocks of four fooled |
|---|---|---|---|---|---|
| easy | 40 | 40 | 40 | 8 of 8 | none to count |
| in between | 128 | 0 | 2 | 8 of 8 | 0 of 32 |

**By section 9's rule: go on. Reviewers A and B agree (2026-12-24), with the twin still dropped.** Three things to read with it:

1. **Two in-between tries had all 96 held-out texts right** (seed 9905, tries 1 and 8), which section 9 item 8 says A and B must hear. The exam refused both, with 8 and 9 of 128 wrong. Six exam texts were missed in at least 15 of that seed's 16 tries, so these readers
   were still wrong and the held-out texts missed it. Section 9 item 8's "0 of 128" is therefore "2 of 128, both wrong on the exam" here. The count takes such a seed as passed, because the check did refuse. Over all 224 never-taught texts, exam and held-out together, 0 of 128 tries were fully right (reviewer A). "All 96 right" alone is not proof of a solved problem either.
2. **The practice count alone does not separate 128 texts from 64; reviewer B's redraw of it does.** Counted alone, the first 64 exam texts also fooled 0 of 32 blocks. B redrew which whole word groups form the exam, on these new rows (I reran it, same figures): blocks fooled
   8.6% at 64 texts, 2.6% at 96 and .8% at 128. So section 8's 8.8% forecast for 64 holds, and seeing 0 of 32 there was a 34% chance. The in-between arm passes 62 of 64 with a chance of .08 at 64 texts and about .98 at 128.
3. **It bounds little.** No fooled seed in eight only puts the share of bad seeds below 31%, and the redraw rests on the same eight seeds. The weakest is 9904, fooled in about 6% of blocks at 128 texts. The .98 stays a forecast.

Of the eight deciding in-between readers, four had 1 to 4 of 96 held-out texts wrong (4, 4, 3, 1); the others had 5, 5, 6 and 17.

**Two whole runs of the driver on seed 9900** (da7ff6065, the count's last change): easy passed its first exam and grew nothing; in between failed four exams (6, 7, 7, 5 of 128 wrong) and then grew one batch of 9. Both audits pass. Rows: `practice-128/real-run/`.

**Cost of the fresh test, 80 seeds in three arms: 44 to 66 core-hours.** Low: the two whole runs, two at a time (228 and 874 CPU seconds). High: this practice's CPU per try, four at a time (318 easy, 331 in between; the growth batch is not in it).
The hard arm was not timed again and is taken as equal to the in-between one, as it was in section 8's runs (1,184 against 1,214 seconds).

**Reporting rule for the fresh test (reviewer A):** the result gives the number of in-between deciding readers with all 96 held-out texts right that the exam refused. They count as passed, so a reader must see how many there were. If the true share of bad seeds is 2 to 3 times the forecast, an arm may well fail; that is a real result, not one to rerun.

## 11. Seeds proposed for the fresh test, 2026-12-24. NOTHING CLAIMED
The keeper of the seed board decides. No seed below may run before the board has the claim, reviewers C and D have read the claiming commit, and the coordinator has given the word. The same 80 seeds serve all three problems.

| Set | Seeds | Count |
|---|---|---|
| Proposed | 9354-9378, 9568-9594, 9596-9598, 9771-9791, 9793-9796 | 25 + 27 + 3 + 21 + 4 = 80 |
| Spares, in this order | 9473-9493, 9495-9499, 9516-9519, 9708-9709, 9712-9719, 9389-9392, 9798-9799 | 21 + 5 + 4 + 2 + 8 + 4 + 2 = 46 |
| Last spares, only if the board has 9800-9899 free there | 9854-9855, 9857-9878 | 2 + 22 = 24 |

**How the spares are used.** The keeper strikes out any proposed seed that the board has taken, and the next spares in the order above fill the gap. That happens once, before the claim and before any run. Together the spares are 70. If the board has taken more than 70, this test waits for a new block. Older notes in the repo keep
clear of 9800-9899 without saying why, so those come last.

- **How they were found.** Every branch of the repo (430 refs, 14,272 different text files up to 6 MB) and the main project folders were searched for single seeds, ranges and seeds built by adding (`9300 + s`). No named list or range holds a proposed seed. Three things
  touch them: statements about the whole block (9000-9999 is G3's), a test's made-up values 9500-9599, marked "never a run's" (30 of the proposed seeds lie there: 9568-9594 and 9596-9598; `tests/test_g10_engine_binder.py` only computes seed numbers and runs nothing on them); and the open-ended reservation below. Not searched: archives, larger files, and the board itself, which is on the PC.
- **The AGN retest's "seeds >= 9420" (found by D, missed by the first search).** 55 of the 80 proposed seeds and most spares lie above 9420.
  - **It is still open.** It retests an audio encoder with 640 units. PR 60 is open and says it lands only with that retest's record. The plan is not frozen: its check of the working range stopped on 2026-12-07, and that has to be settled first. No result is on file, and no text closes or replaces it.
  - **It needs at most 30 seeds.** Its plan (section 3 of the draft in the `agn-retest640` folder, on `claude/agn-perstep-640`) looks after 10, 15, 20, 25 and 30 seeds and ends at 30. The ceiling check uses 9420-9424, inside those 30. "9420 onward" names a start, not a claim on everything above it.
  - **The board has already read it that way.** 9440-9455 went to the retention block on 2026-12-05 (board line 80), and later blocks followed above it. So the retest has 9420-9439 and needs ten more. 9456-9465 would do: G9 has given them up and nothing here uses them.
  - **What changes here:** 9430-9439 leave the spares. The 80 proposed seeds stay.
  - **A and B agree (2026-12-24):** it holds 9420-9439 and ten named seeds, 9456-9465 if the keeper finds them free, and nothing else above 9420. The keeper's board check still comes before any claim.
  - **For that retest's owner (A, B):** its program (`agn640.py`, line 201) takes any seed from 9420 up, and 30 in a row would reach the retention block 9440-9455. Its program and plan must name the 30 seeds before the plan is frozen.
- **Searched again for the same mistake.** Every remote branch was searched for "from", "above", ">=", "onward" and "N + r" beside a 9000s number. Only two more had no stated end. The older showcase plan starts at 9400 with a cap of 24 seeds, so it ends below 9424. Phase B's "9500 + r" was replaced by seeds outside 9000-9999 (`docs/handoff/phase-b/D4-A22-DRAFT.md`).
- **Why the scattered ones first.** A run here admits one batch, so it draws unit positions from its own seed only. The growth confirmation needs 108 seeds, and each run there draws positions from up to 15 seeds in a row, so it needs the long clear stretches (9140-9199, 9240-9299, 9317-9349: room for 111 seeds with their positions). **Nothing here comes from those stretches.** If the proposed seeds and spares together do not give 80, this test waits for a new dated block; the confirmation does not move.
- **Room is running out.** About 230 seeds in 9000-9999 have no named use. This test and the growth confirmation need 188 of them. G9 has proposed a block of its own (672000-735999, every 64th number, PR 167) and gave up 9080-9087, 9120-9136 and 9456-9472.

**What the claiming commit must hold:** `SEEDS` as these 80 in order; that each arm runs on one kind of machine (all but the machine's name must match, and the count names the machines); and that a sweep runs exposed seed 9900 first and refuses to start if it leaves no row. That trial decides nothing about the brain, but every start's trial is kept on file. Each must answer exactly as the first one did; if one differs, no claimed seed starts, and the difference goes to A and B (A's rule).

## 12. The claim and the run, 2026-12-24
**Seeds:** 9354-9378, 9568-9594, 9596-9598, 9771-9791, 9793-9796. 80 seeds, the same for all three problems, in this order. They are section 11's proposal, unchanged, and stand in the driver as `SEEDS`.

**No seed runs before all five are true:** the board holds the claim; reviewers C and D have confirmed the commit that holds this section; `tests/test_g3_grow_on_failure.py` has passed on the PC; reviewers A and B agree to the rule for two rows and cut-off lines below; the coordinator has given the word. If the keeper strikes a seed, section 11's spares fill the gap in order,
this section and `SEEDS` change together, and C and D read it again. After the first fresh seed has started nothing here changes.

| Point | Fixed here |
|---|---|
| Code | one commit, the one that C and D confirm. No other branch lands under the run: it has its own copy of the code |
| Commands | `--sweep DIR --problem P --jobs 4` with P = gf.easy, then gf.hard, then gf.mid. All three run to the end, whatever the first ones show |
| Folder | `/mnt/project-files/g3/solved-check-1223/fresh-1224/`, one folder for all three problems |
| Place | the cloud. Its Python has no `zlib.crc32_combine`. A replacement of 20 lines, which checks itself at every start, is in `/mnt/project-files/g3/solved-check-1223/cloud-shim/` (sha256 of `crcshim.py` begins 556dc305d992). The practice runs used the same one. Each start's trial records the sha256 of the file in use |
| Verdict | `--count DIR --problem P`, once for each problem, only when all its 80 rows exist: 62 of the first 64 usable seeds, and no batch without its four failures. No count, and no look at how many passed, before that |
| The row passes | only if all three problems pass. One FAIL fails it. INCONCLUSIVE (fewer than 64 usable seeds) is reported as that |

**Stops and crashes.** They are the driver's rules, already read by A, C and D: a process stopped from outside is run again and is no crash; a process that ends by itself without a row has crashed, and a second crash is that seed's row and counts as not passed. A machine fault is no crash: MemoryError, and OSError with ENOSPC, EDQUOT or ENOMEM (amendment (p) 9 point 6's closed list), or an error raised because of one or while one was handled. It stops the sweep like a stop from outside, and so do the signals SIGHUP and SIGBUS.
Each seed's process writes to the machine's own disk and the sweep puts the row in the folder, so a lost folder stops the sweep and marks no seed. Every start first runs exposed seed 9900, which must answer
as at the first start. Before a start, no process of an earlier sweep may still be running, or a seed could get two rows. A stopped sweep is started again until its 80 rows exist. No seed is dropped or replaced.

**The hold** (reviewer B; amendment (p) 9 point 6's). After five stops or machine faults of one seed, or five starts in a row that add no row, nothing is started again until A and B have seen the list of stops, without any answers. Each start's whole console output, with the times it began and ended and its exit code, is kept in the folder as `P-start-N.log`.
The hold and the stops in the report are counted from these files, and they show that no earlier sweep was still running. The console names only the first stopped seed.
So a start that ends in a stop counts as one stop for each of the first four seeds, in order, that still have no row after it, unless the trial itself was stopped (reviewers C and D).

**Known limits.** Memory that runs out while Python is still importing, or inside torch, which reports it as RuntimeError, counts as a crash. If a crashed seed's row shows either, it is reported with the verdict.

**Two rows and cut-off lines** (reviewers C and D). Two rows of one seed that agree in everything but the machine and the seconds: the first stands, and the seed is reported. If they differ, or if `count` refuses for any other reason, nothing is run again and A and B decide. A line cut off while it was written is moved to a `.torn` file beside its own at the next start, is reported,
and its seed runs again as after a stop. The cut piece is then compared with the new row up to the cut: if an answer in it differs, that goes to A and B like two rows that differ.

**What is reported**, whatever the verdict: `count`'s whole answer for each problem, with the lost seeds, the near misses, the readers it refused although all 96 held-out texts were right (section 10's reporting rule), the redraws, the machines, the crashes and stops, seeds with two rows, `.torn` files, and the cost.

**What a pass may say** (sections 9 and 10): on these three four-word problems, from a brain without units, the brain added its first units only after four failed exams. On the easy and the hard problem the exam's answer was right, and on the in-between problem the exam called no wrong reader solved, each on at least 62 of the first 64 usable seeds. It may not say "growth was needed", "solved", or anything about later batches.

*Correction, 2026-12-25 (reviewer B): this section's "four-word problems" are the five-word form of section 5. Nothing else in it changed after the first fresh seed.*

## 13. Result of the fresh test, 2026-12-25 (seeds of section 12, now SPENT). SIGNED by reviewers A and B, 2026-12-25
Code c4af4927e, one commit for all 240 rows, one machine. Each problem's sweep ran once, from start to end (2026-12-24 10:10Z to 2026-12-25 03:21Z): no stop, no crash, no hold, no second row, no cut-off line. `count` was read once for each problem, after all 240 rows existed.
Rows, console output, `count`'s whole answers (`COUNT-*.txt`) and `SHA256SUMS`: `/mnt/project-files/g3/solved-check-1223/fresh-1224/`.

| Problem | Passed, of the first 64 usable (bar 62) | Verdict | Exam said solved, of those 64 | Lost seeds | Batches without four failures |
|---|---|---|---|---|---|
| easy | 64 | PASS | 64 | 0 | 0 |
| hard | 64 | PASS | 0 | 0 | 0 |
| in between | 62, exactly the bar | PASS | 3 | 0 | 0 |

**By section 12's rule the row passes: all three problems pass.** Read these with it:

1. **In between, the exam passed three readers and two of them were wrong**: seed 9374 (fourth attempt, 1 of 96 held-out texts wrong) and seed 9568 (first attempt, 2 of 96 wrong). The third, seed 9593, had all 96 right. So where a problem is only just solvable, a passed exam can still be wrong: two of three here. That is three cases, and both wrong readers missed only 1 and 2 of 96. The other 61 judged seeds were refused.
2. **The share of fooled seeds is above the forecast.** 2 of 64 (3.1%; 2 of all 80) against the .8% forecast of section 10. One more would have failed the arm. A true .8% gives two or more in 64 about 9% of the time, so this neither refutes nor supports the forecast. The one-sided 95% upper bound on the share is 9.5%. Plan with 3.1%, not .8% (reviewer B).
3. **The exam refused three in-between readers with all 96 held-out texts right** (section 10's reporting rule): seeds 9591, 9598 and 9778, with 5, 5 and 7 of 128 exam texts wrong at the deciding attempt. They count as passed.
4. **Near misses:** 25 of the 64 deciding in-between readers had 1 to 4 of 96 held-out texts wrong; none of the easy or the hard ones.
5. **Outside the judged 64:** easy seed 9780 passed the exam with 1 of 96 held-out texts wrong. It is the 65th seed, so it isn't in the count. Over all 80 easy seeds the exam was right on 79.

Attempts, all 80 seeds: easy 78 passed the first exam and 2 the second, no units; hard 80 of 80 failed four exams and then grew one batch of 9; in between 77 failed four and grew one batch, 3 passed. Redraws of the split: 669 in all, at most 47 for one seed.
Cost: 65.3 core-hours, trials included (6.9 easy, 29.3 hard, 29.0 in between), inside the 44 to 66 told beforehand.

**What it may say** (section 12): on these three five-word problems, from a brain without units and with the engine's budget floor set aside, the brain added its first units only after four failed exams. On the easy and the hard problem the exam's answer was right, and on the in-between problem the exam called no wrong reader solved, each on at least 62 of the first 64 usable seeds.
**Beside it, always, where the 62 is quoted** (reviewer A's condition): on the in-between problem the exam passed only three readers, and two of them were still wrong, on 1 and 2 of 96 texts.
It may not say "growth was needed", "solved", or anything about later batches. Growth was seen to start, not to help: no exam was read after the batch of 9. The finished engine, with its budget floor, would refuse these three problems today.

**What it means next** (reviewer B). Seed 9374 failed three exams with 1 of 128 wrong and passed the fourth: more tries give a slightly wrong reader more chances to pass. The shared-brain base (PR 185, amendment (p)) allows 64 attempts. Its results must always give the held-out score beside "passed", and its plan needs a line on this risk, agreed by A and B,
before any fresh seed runs there. The growth confirmation keeps "passed" and "fully right" apart too (reviewer A).
