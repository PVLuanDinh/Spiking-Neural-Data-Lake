# Does growth help the brain solve a new problem? Pre-registration draft r4 (2026-12-23)

Status: DRAFT, not frozen. The four changes and the driver are built, off by default (draft PR 169). r4 folds in A's and B's yes to r3's new points.
**No fresh seed is drawn or claimed until amendment (o) is signed, the owner is told the cost, reviewer D has read the driver, and the
coordinator sends word.**
Evidence so far: offline forecasts on exposed seeds 9900-9907 only (RESULT.md, PLAN.md). Every choice was made after seeing those seeds.

## Changed from r3
1. Section 2: the return row's label is named, B's counts replace mine, any delivered return signal is a VOID, and the claim does not cover the return path.
2. Section 5: the second check says which attempt it reads, that validation counts too, and its wrong passes.
3. Section 8, point 7: the budget rule, amendment (o). The easy problem gets no units; the count of 60 is of seeds where c1d is solved.
4. Section 3: the forecast's units are not exactly the engine's (reviewer C).
5. Section 7: a seed whose code changes midway is a VOID, the verdict takes only this run's own claimed rows, the look binds the verdict, admission refuses
   void rows, all seeds are claimed in one commit, and the whole run uses one build on one platform (reviewers B and D).
6. Section 9: the cost from the driver's own rehearsal.

## 1. Claim and test problem
**Right** = all 12 held-out answers right when the run ends: when the check stops it, or after attempt 16.
**Claim if it passes:** on one new problem, units grown by the learned source let the brain answer correctly on more seeds than no units, random units, or
units learned from shuffled labels. This holds only for units that reach the new problem alone.
**Not claimed:**
- Anything about units shared between problems. **Sharing is not tested, because the engine refuses it** (section 8).
- That the brain knows it has solved the problem. The check rarely passes (table below), and a problem that never passes stays unsolved in the engine, so
  its answers get no protection. **G9 needs a working check before its screen.**
- That the engine can grow a second problem on its own budget: today it refuses (section 8).
- That growth stops when it has enough, that it beats starting with all units, or that it works on other problems.

| Forecast, seeds of 8 | Right at the end | Check passed |
|---|---|---|
| Three-way: learned / planted / random / shuffled / none | 7 / 8 / 1 / 0 / 0 | 1 / 2 / 0 / 0 / 0 |
| c1d: learned / planted / random / shuffled / none | 7 / 6 / 6 / 2 / 3 | 8 / 7 / 7 / 5 / 1 |

Texts are split as on c1d today: 32 taught, 8 validation, 12 held-out.

**Candidates considered.** p, q = the first and second word is the later of its two. The third word has four values.

| Problem | None | Planted | Random |
|---|---|---|---|
| **M1** (A's main): (p and q) xor third word odd | 0 of 8; 3 of 80 | 7 of 8; 76 of 80 | 0 of 8; 0 of 80 |
| **M2** (B's main): third word picks whether p or q answers | 0 of 8; 4 of 80 | 8 of 8; 79 of 80 | 2 of 8; 21 of 80 |
| **U** (A's reserve): p xor q xor fourth word odd | 0 of 8; 0 of 80 | 7 of 8; 72 of 80 | 0 of 8; 0 of 80 |

First number: the seed's own order of taught texts. Second: ten other orders on the same 8 seeds, so not 80 independent seeds. All 135 units, no early stop.
Random units read no labels. **No learned or shuffled units were run on M1, M2 or U.**

**A's main and B's reserve are the same rule.** B's reserve is (p and q) xor third word in the upper half: M1 with "car" and "cog" swapped.

**Settled: M1 as main, U as reserve.** Reasons:
- Random units get M2 right about a quarter of the time. M2 needs only word pairs, as c1d does, and c1d fell to random units. The size assumes at most
  .125; at .26 against learned .35, 84 seeds give power of about .05 if all three controls sit at .26, or about .2
  if only random does.
- M1 needs all three words together. **Random units are not at zero on it:** they got 0 of 80 here and 1 of 80 in A's rerun, but 12 of 80 (11 in B's) on the
  same rule with the two words swapped. That is close to the .125 the size assumes, so the bar of at most 2 of 8 stays.
- U uses the fourth word, so it is a real change if M1 fails.
- **Disclosure:** the rule written before this forecast picks M2, since both qualify on the 8 seeds. It was set aside, with both reviewers' agreement, because
  it ignored how often random units succeed.
- M1 still uses the same three words as the three-way problem, so a pass is a narrow claim.

**Admission, before the learned source runs on it:** 8 own seeds, with planted at least 7 right, no units at most 2, random at most 2. If M1 fails, try U once on 8
other seeds. If U fails too, stop and claim nothing. Three-way and c1d stay report-only, on the exposed seeds.

## 2. Feed
join_law_ordinal.v3: today's column x 8; every unit that fired delivers the same. Its own design carries the disclosure, the
2026-12-15 review conditions and its reds. The held x 8 design retires on 2026-12-31.
**Read time:** 15, on a port Brain in every arm. The forecasts used 13. Every unit's window is at most 12, so with equal strength the delivered feed is the same.
**Return rows:** each unit gets one return row, from the label EXPLORE, the same in every arm. No problem on the brain teaches it. Today's pose gives one row from
every label; then unread signals pile up and slow teaching (section 9; opened as an engine fault with its own row in g3-growth-loop.md).
B's counts of unit reads where today's rows changed whether a unit fired, out of 276,480 each: 212 on M1 with random units (all on seed 9906 with its first 9 units,
M1 alone on its brain), 0 on c1d with learned units, 396 on six words with random units (seeds 9900 and 9902).
**The return path is in effect off in every arm, so the claim does not cover it.** G9 must choose its own return rows.
A signal is still sent if the brain ever answers EXPLORE. The driver counts every read or teach that a return signal reaches, and one is a VOID.

## 3. Unit source (candidate)
Each batch has 9 units that share one set of 1 to 4 word positions and take different word combinations seen there in the taught texts.
20 candidate batches are drawn; the one with the largest sum of the existing Eq. 6 contribution on the taught labels is kept. The last unit of
each batch is inhibitory, as today. Only taught texts and labels are read.
**The forecast did not use the engine's exact units** (reviewer C): the two read the taught texts in different orders. In the same order all 360 batches
compared are equal; in the engine's own order 353 of them differ in at least one unit.
**Stated limit:** a four-word text has 15 position sets and the source draws 20 times, so it nearly tries them all. The count doubles with
each added word. **The check is a little generous to this arm:** the source picks its units using the labels of all 32 taught texts, including those the
check later holds out. Report-only case: six-word texts (63 sets), 8 own seeds, arms no units, learned and planted.

## 4. Restart
When units are added to an unsolved problem, that problem's own reader goes back to its start weights for the next 25-epoch attempt. Never a
reader that has ever passed its check. Same schedule in every arm, no units included: up to 16 attempts, 9 units before each after the first.
Earlier attempts stay on the record.

## 5. Check
An attempt passes when all 8 validation items are right, as today, and four extra fits, each holding out a quarter of the taught texts, get all 32 held-out
answers right. Each fit starts from the start weights and uses the same 25 epochs without the held-out texts, on scratch copies that write nothing to the
brain. Folds: the 8 taught (third, fourth) word pairs, shuffled with the stream `cv:{seed}` and dealt into four folds of two. All 105 possible deals were
scored; the three-way counts of right answers move by at most one seed. The 12 held-out items are never read. The cost is reported apart from the teaching budget.
A pass ends the run. A pass with a wrong held-out answer is a wrong stop: it counts as not right.
**What it cannot see:** each refit holds out two of the eight word pairs, so in 94% of splits at least one refit is asked about a third word (for U, a fourth
word) it was never taught. The check therefore often cannot pass on M1 or U, and **a low pass rate there says nothing about learning.** It also stops wrongly
at times: in A's rerun, on 4 of 24 runs on c1d with learned units and 1 of 24 on planted M1.
**Second check, report-only (B's proposal, A agrees):** when an arm's run ends, the driver reads A's one-pair check once, on the last attempt made, whether or not the
first check stopped the run there. It passes when that attempt's 8 validation items are right and so is every refit; each refit holds out one word pair, and only pairs
whose every word is still taught in another text are used. No such pair, no pass. The record names the attempt. It never stops a run and decides nothing.
It can miss brains that learned correctly: on the exposed seeds it passed 9 of the 38 three-way runs that ended right. It also passes wrongly: 5 of 40 on planted U.
It passed 0 of 288 runs with no, random or shuffled units.

## 6. Arms, all on the same seeds
| Arm | Use |
|---|---|
| learned | tested |
| no units, with restart | control 1 |
| random: same shape, one draw, no scoring | control 2 |
| shuffled: same source, taught labels shuffled | control 3 |
| planted | ceiling; report-only after admission |
| today's units, new feed, restart | report-only |
| all 135 learned units from the start | report-only. Same units and up to 16 attempts, with no restart. Its held-out answers after the first 25-epoch attempt are recorded too. It takes all 135 inside its first draw; the total is the same |

Every arm starts from the same saved brain with the same earlier teaching (section 8), so arms differ only in their units.

## 7. Decision
**When several apply, the order is VOID, FAIL, NOT SHOWN, PASS: the first that applies is the verdict.**
- **PASS:** learned is right on more seeds than each of controls 1, 2 and 3 (exact one-sided McNemar, p at most .025 in each; all three must hold), and
  section 8 finds no change.
- **NOT SHOWN:** any contrast misses, or the futility look stops the run. No added seeds and no changed rule on these seeds.
- **FAIL:** any changed answer in section 8.
- **VOID:** planted right on under half the seeds, a failed read check, any return signal delivered (section 2), any budget but the first (section 8),
  a change between section 8's two reads without growth, or an arm that comes back under other code than the seed began with.
- **Which rows count** (reviewer D): the driver decides only on one row per arm for exactly the claimed seeds, for the look the first 42 in claimed order, all with
  one test problem, one committed code version (the commit plus a hash of every source file) and 25 epochs, none a rehearsal. Anything else is refused.
- **Seeds are claimed by use.** An admission seed runs planted, no units and random only. A main seed runs all seven arms at once, and only when its problem's
  admission has passed under the same code. A six-word seed runs no units, learned and planted.
- **All seeds, the reserve problem's included, are claimed in one commit before admission. Any later commit, even to documents, blocks the main seeds.**
- **Admission and all 84 main seeds run on one build and one platform.** Rows from the PC and the cloud are refused together.
- **Admission, the look and the six-word report refuse** any row with a delivered return signal, another budget, or an earlier answer that changed, with or without
  growth.
- **A seed that crashes** writes no file. It is rerun whole on the same code, and the crash is logged.
- **U's main seeds may run only after M1's admission has failed.** The driver does not enforce that.
- **Futility look, once, after the first 42 seeds in claimed order:** stop if learned leads any control by fewer than 2 seeds. It can never stop for success. If it says stop, the
  verdict is NOT SHOWN, even if all 84 seeds were run.
- For every arm: seeds right with a 95% interval, checks passed, wrong stops, units grown, held-out score, lines changed.
- The best-margin fit on the taught texts, without units, must fail the held-out items; report the seeds where it does not.

## 8. Solved problems must not change
1. Each brain is first taught c1d, with growth allowed, and then the easy problem (the label is p; right on 8 of 8 exposed seeds without units). c1d comes first
   because a problem without units can only join a brain that already holds some. So c1d gets its first 9 units before its first attempt and at most 15 attempts,
   when its 135 units run out. The easy problem gets one attempt and no units.
   **Units for c1d come from the learned source of section 3**, on the feed of section 2, in every arm alike, and reach c1d only. That brain is saved
   and every arm starts from it.
2. The answers of each problem that passed its check are read twice without growth. **Any difference voids the run.**
3. They are read again after growth on the test problem, with the new units reaching only the test problem. **Any changed held-out answer, on any seed in any arm,
   fails the run.** This mostly tests that the limit itself works.
4. The test problem's reader may not use units grown for c1d.
5. **Sharing is not tested, because the engine refuses it:** the test problem uses c1d's words, so a shared unit would fire on c1d's taught texts and the engine
   turns it away. The rehearsal shows that refusal once.
6. With fewer than 60 seeds where c1d is solved, the whole section is "not shown" and the run cannot PASS. No change on 60 seeds bounds the
   true rate of harm below 5% (95%).
7. **Budgets: amendment (o) of g3-growth-loop.md, chosen by A and B, text to be signed.** Every problem here is opened at the first budget (52 units, three draws,
   135 units in all) before c1d's first unit or attempt. Each row records each problem's budget and draws; any other budget is a VOID. So:
   - The test problem gets a first problem's allowance. The engine's own budget rule is not tested, and nothing here is a reading of BETA, which stays None.
   - **Today's engine refuses growth on a second problem once a first has grown. A PASS does not change that.**
   - A set BETA would not have allowed this either in the usual case: c1d solved with 9 units gives at most 27 at the largest BETA allowed, below the 32 taught texts,
     so the engine would refuse.

## 9. Sample size (P1)
- **Target:** power .80 for all three contrasts together, one-sided .025 each.
- **Effect:** learned .35 against controls .125, a difference of .225. The .35 is the lower 95% limit of the earlier 6 of 8 and lies below that of 7 of 8 (.47).
  The .125 is the most any control reached on the three-way problem (random, 1 of 8).
- **SD:** .58 for the paired difference at those rates, independent arms. The measured SD on the exposed seeds, learned minus no units, is .35; the larger is used.

| Seeds | .35 against .125 | .39 against .125 |
|---|---|---|
| 66 (A) | .64, or .63 with the futility look | .82, or .81 |
| **84 (B)** | **.80, or .79 with the look** | .93, or .92 |

- **Settled: 84.** It holds under the weaker assumption, and .39 has no source beyond making 66 fit. The futility look costs about .01.
- Looks: one, for futility only, at 42. No alpha spending, because it cannot stop for success. Cap: 84. If growth does nothing it stops about 9 runs in 10.
- **Cost, measured** by the driver's rehearsal on exposed seed 9900 (cloud, one core per job, three or four jobs side by side, code 504e1a2d4). Full-length arms, 16
  attempts and 135 units: no units 32 core-minutes, random 32, planted 40, six words planted 38. The planted ones cost more because their validation was right at times,
  so the four refits ran. The first teaching of c1d and the easy problem took 2 minutes a seed. Later commits change only which rows and seeds the driver accepts.
- **Cost, estimated from that:** six arms at 32 to 40 minutes, and 42 to 57 for all-at-start, which holds 135 units from its first attempt (reviewer B's estimate; the
  first attempt with its admissions took 205 seconds on the easy problem). The learned, shuffled, today's and all-at-start arms cannot be timed at full length on M1 before the
  freeze. **All 108 seeds, the most this plan can use: about 370 to 490 core-hours, 31 to 41 hours with 12 jobs at once at cloud speed.** The upper end has every arm run
  its check at every attempt. If the futility look stops the run, about half of the main seeds' share is saved. The PC's speed is not measured.
- **The rehearsal's rows, one exposed seed, not evidence:** no return signal reached a unit, both reads without growth agreed, no earlier answer changed, and every
  problem kept the first budget. Right at the end: planted yes, six words planted yes, random no, no units no. The engine refused the shared unit (section 8, point 5).
- Seeds, none claimed: 84 + 8 for M1's admission + 8 for the reserve + 8 for six-word texts = 108, disjoint.

## 10. Needed before the run
1. Amendment (o) signed by A and B and committed (B signed on 1c683ffac).
2. C's reading of the four changes. D's reading of the driver: `instruments/growth_confirm.py`, tests in `tests/test_growth_confirm.py`.
3. The tests that cannot run in the cloud, on the PC.
4. **All seeds of a test problem, admission included, run on one machine with one build and one Python; each row records the Python and numpy versions.** Recommended:
   the owner's PC, after its batteries for batches 5, 4 and 6. The cloud's Python lacks a function the engine needs, and a cloud box that is stopped loses its runs.
   Admission goes first there, and its times replace the PC's unknown speed before any main seed starts.
5. The owner told the cost, the coordinator's word, the seed claim, then the freeze.
