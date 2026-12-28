# Proposal r2: one budget rule for problems that share a brain (2026-12-23). TEXT ONLY

| Item | Value |
|---|---|
| Asked by | reviewers A and B: one proposal for both limits below, by 2027-01-31 |
| Owner | the G3 growth runners thread |
| Status | **signed by A and B** (r1 on 2026-12-23; r2, which brings in their exam ruling, on 2026-12-24 at 4ee61f57e). Nothing is built or run, and the signatures cover neither a build nor a seed. BETA and POSED_PATH_CHECK stay None |
| Needed by | the shared-brain family (`g3-five-word-shared-home-DESIGN-1223.md`, section 8) and G10's amendment 4 (blocker 6) |
| Exam ruling | made: 128 texts, and one passed exam is enough to stop growing (section 4) |

## 1. The two limits today
| Limit | What it does | Why it is there |
|---|---|---|
| BETA | after one problem has solved with grown units, every later problem's budget is BETA times the median of what earlier ones spent. BETA is unset, so the later problem is refused | a later problem should not get an allowance picked by hand |
| The floor | a problem whose taught texts outnumber its budget (52) is refused before it opens | with one unit for each text, a smaller budget starves growth, and its failure would say nothing |

Both refuse Luan's ask, "with every loop the neuron count grows", for any second problem, and for any problem with 128 taught texts.

## 2. The rule
**On a marked ledger, every problem gets the same allowance: up to three draws of 52, which admit 135 units in batches of nine. What earlier problems spent never enters.** In place of the floor, the failed exams decide.

1. **Same allowance for every problem, Q included.** A and B already signed this rule twice for narrower scopes: (n) for generated problems, (o) for the growth confirmation. Those keep their own text.
2. **No floor on a marked ledger, where a problem can only be posed with the exam check on.** A marked problem posed without that check is refused before its opening row is written. The true number of taught texts goes into the opening row; no smaller number stands in for it.
3. **Four failed exams before every batch, in every draw.** Q in G10's exam needs 28 before its first batch (its steps 0 to 6) and four before each later one. The four recorded at the end of one draw count for the next draw's first batch, as the code does today.
4. **How many exams that makes:** at most 64 for a problem (four before each of 15 batches, four at the end), 88 for Q, and 728 in a brain that takes ten tries and then Q.
5. **Who opens draws two and three.** The driver, never the brain. Only after the draw before it was used up and ended unsolved. It uses the same taught texts, and nothing is taught between draws.
6. **Discarded batches count.** Beside solved problems a trial can be discarded and its batch retired. Its units stay spent, as today, so they use up allowance. Every read reports units spent and units still in use apart.
7. **Without a marker nothing changes:** both limits stay, also in the grow-on-failure test.

## 3. What a result may be called
| What happened | Words |
|---|---|
| an exam was passed | "passed", never "solved". Every read reports passes, passes with every held-out text right, and the draw and the number of units at which each run stopped |
| no pass, all 135 units spent | "not solved within 135 units" |
| no pass, fewer spent (the source ran dry, a batch was refused, a stop, a crash) | "not solved within N units", with the reason. It does not count as a problem that used its allowance |
| any of these | never "growth cannot solve this" |

That keeps what the floor protected. This rule does not test the engine's own budget rule, and nothing here sets or checks BETA.

## 4. The exam now limits the result, not the budget
- **Growth stops at the first passed exam.** With 64 exam texts and 45 planted units (G10's fourth look, exploratory) 44 of 48 passed and only 30 had every held-out text right. The other 14 would stop there. So later draws can lift 30 to about 34, not to the 47 that 135 units
  give when planted at once.
- **And there are many chances to pass by luck.** A reader right on 98% of texts passes a 64-text exam about 27% of the time and a 128-text exam about 8%. Over up to 64 exams it passes the larger one about 99% of the time too, if attempts are independent. The likely failure is stopping too early on a near-miss, not running out of units.
- **A and B have ruled** (`g3-grow-on-failure-ROW-1223.md`, section 9): the exam has 128 texts, one passed exam is enough to stop growing, and it is called "passed", never "solved". That practice covers the first decision only, at most four exams. How often a
  long run stops on a near-miss is not known, so every read reports it (section 3). The "30 to about 34" above is for 64 texts.
- **With 128 texts** (G10's recount of the same readers, 2026-12-24, exploratory, confirmed by A and B): at 45 units 33 of 48 passed within four attempts, and 25 of those had every held-out text right. The other 8 would stop there. The 15 that failed would go on to more units, so later draws can lift 25 to at most 40.

## 5. Why not the alternatives
| Alternative | Why not |
|---|---|
| Set BETA by its own rule, (h) | Its read cannot be taken yet (`g3-growth-loop.md`, (h) points 4 to 9), needs its own seeds, and would still leave the floor. It scales by what easier or harder earlier problems spent, which says little about a new one |
| Raise the first budget to 128 | One unit for each text is not what these units do. A unit answers to a combination of words, and planted sets of 135 units solved 47 of 48 problems with 128 taught texts (exploratory, G10's fourth look) |
| Count word combinations instead of texts | The brain would have to be told which words matter. That is part of the answer |

## 6. Scope and end
- **First scope:** `gs.` problems on throwaway homes, in the shared-brain build and G10's amendment 4 exam.
- **The marker** has its own rule name and one writer, stands before every problem row, and is the ledger's only marker. The budget reader, the readiness check, the refusal of changed values and (h)'s runners all know it.
- **The build commit enters this as a dated amendment in `g3-growth-loop.md`,** as (n) and (o) were, naming what it sets aside: (h) point 1's refusal of a second growing problem and (h) point 9's "no other value". A and B sign that text before any seed.
- **It never applies to the live brain by itself.** Making it the engine's rule is a second step, in this thread's proposal due 2027-03-31, after the shared-brain test has been read. That step must bring a limit for the whole brain, with
  the measured time per answer, and say what replaces BETA for G3's SEQUENCE reading if (h) then retires. Until then (h) stands.

**Tests to write before the build:**
1. On a marked ledger, a second and a seventh problem open at 52 with up to three draws, after earlier solves with and without spending.
2. The opening row holds the true number of taught texts, 128 included.
3. Refused: a fourth draw; a draw opened before the last one was used up and unsolved, or by the brain itself; a marker after a problem row; a marker on the live home; a marked problem without the exam check.
4. A batch without its failed exams on record is refused on every draw, not only the first.
5. A discarded and retired batch uses up allowance, and is reported apart from the units in use.
6. The markers of (n), of (o) and of this rule never pass for each other, and a ledger with two is refused.
7. A crash inside a draw, and a restart between draws, change neither the marker, the number of draws nor the true taught count, and the outcome says how many units were admitted.
8. With no marker, every budget, refusal and record is byte-identical to today's.

## 7. Questions, and what the build must measure
1. The same allowance for every problem? **A and B: yes, Q included.**
2. No floor, with section 3's words in its place? **A and B: yes, on a marked ledger with the exam check on.**
3. **For the build to measure before any seed:** time per answer at about 500, 1,000 and 1,485 units on a scratch home. Ten tries of 135 units and Q's own make up to 1,485 units in one brain, and no home has held that many posed units.
