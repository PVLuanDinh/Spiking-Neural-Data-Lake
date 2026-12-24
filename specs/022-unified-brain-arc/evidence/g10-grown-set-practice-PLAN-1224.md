# G10: practice with sets the brain grew itself (plan r1, 2026-12-24)

**Status: plan text for reviewers A and B. No run, no seed, no claim. Nothing here is evidence.**
**Owner:** the thread "Build a larger G10 problem set".
**Serves:** composition criterion amendment 4 r8 ("the exam"), section 4.5: before any fresh seed, both rates of part 2 are measured on exposed seeds with sets the brain grew itself, and this plan says how large that practice is and how the chance of passing both bars is worked out.

## 1. The two things to know first
1. **As written, the .80 rule cannot be met by a practice we could run.** It asks for a chance of .80 at the observed rates *and* at their lower bounds. With 48 judged starts in the exam, that needs **95 practice starts without one miss of either kind**. A brain that is truly right 98% of the time on both would get through 96 starts that way about 2 times in 100.
   So the rule needs a ruling from A and B, before any result is seen (section 5).
2. **The largest unknown can be measured early and cheaply.** Every set so far was planted and hears every word of its places. A grown set was grown for one even split, and Q uses another. Whether it still works for Q needs no shared brain, no gift and no picking. Stage 1 measures only that, before this thread builds its part.

## 2. Stage 1: does a grown set work for another split?
**When:** after G3's base (the five-word problems and the budget rule) is on main. **Before** this thread builds the set-grant code.

**On each of 16 exposed seeds, one brain with one earlier problem:**
1. Pose one of the six kinds, with a balanced order fixed beforehand. Grow until it is solved (check passed and all 96 held-out right), or ten tries are used, each with another split.
2. Copy the solving set out. Offline, a new reader reads that set alone and learns a covered Q of the same kind with a split never used on that seed: up to four attempts, 128 exam texts, 96 held-out.
3. The same for an uncovered Q.

**Reported on every seed:** tries used, units grown, attempts used, passed, solved, and wrong held-out answers. Also a planted set of 135 units on the same Q, so that a hard deal is not blamed on growth.

| Result | Then |
|---|---|
| the grown set solves the covered Q on 14 or more of 16 | go on to stage 2 |
| on 13 or fewer | **stop.** The design goes back to A and B before anything more is built |
| the uncovered Q passes its exam on 2 or more of 16 | **stop,** for the same reason |
| a seed where ten tries give no solving set | listed as "no set". It is not a miss of the covered Q. More than 4 of these: stop, because the exam would run out of starts |

- **What the first line can and cannot do:** at a true rate of .95 it stops wrongly 4 times in 100. At .80 it stops 65 times in 100, at .70 90 times. It catches a bad design. It does not show a good one. (With "no set" seeds the counts are out of fewer than 16: more than two misses stop.)
- One set is tried, not six, so nothing here is about picking.

## 3. Stage 2: the whole exam on 16 starts
**When:** the set-grant code is on main, off by default. **What:** the exam's own steps on exposed seeds: one start per seed, both kinds of Q, arms PICK and GIVEN. The other arms run on the first 4 starts, to find faults and cost.
- **It measures** both rates of part 2, the audit, unchanged earlier answers, ends by name, and the cost of each part in core-hours.
- **It stops for repair** on any changed earlier answer, any unit without its failed exams on record, or any end by name. After a repair that changes a result, its starts do not count and stage 2 begins again.
- It also stops at 3 or more covered misses, or 2 or more uncovered ones, of 16.

## 4. Stage 3: enough starts for the rule
Stage 3 adds starts on the same code until the number fixed in section 5 is reached. Stage 2's 16 count toward it only if nothing was changed after them. The number is fixed before stage 2 begins, and nothing is added after the last start.

**How the chance is worked out:**
- **One start per seed,** so starts are independent. Two starts from one seed share texts and positions. If there are too few exposed seeds and several starts per seed are needed, a seed counts as one case, and as a miss if any of its starts missed.
- Covered miss and uncovered miss are counted as in the exam's 4.5, faults and second crashes included.
- **Chance of both bars** = chance of the covered bar x chance of the uncovered bar. Both kinds of Q use the same start, so they are not independent. If good starts help both, the true chance is higher than this product. The count of starts where both held is printed beside it.

## 5. What A and B must rule on: when is the practice good enough?
All figures are exact, from `/mnt/project-files/g10/grown-set-practice-1224/` (`pass_chance.py`, `rule_check.py`).

**The exam as it stands (48 judged: 44 covered, 46 uncovered).** How often each rule would say "go", for four true pairs of rates (covered / uncovered):

| Practice starts | Rule | .99 / .99 | .98 / .98 | .95 / .98 | .90 / .95 |
|---|---|---|---|---|---|
| (chance of passing the exam itself) | | .99 | .93 | .84 | .27 |
| 96 | at the lower bounds, as written | .15 | .02 | .00 | .00 |
| 48 | average chance | .61 | .35 | .22 | .01 |
| 64 | average chance | .82 | .49 | .22 | .01 |
| 96 | average chance | .91 | .60 | .26 | .00 |

**A larger exam (96 judged).** Bars with the same two lower bounds or better: 86 covered, 90 uncovered.

| Practice starts | Rule | .99 / .99 | .98 / .98 | .95 / .98 | .90 / .95 |
|---|---|---|---|---|---|
| (chance of passing the exam itself) | | 1.00 | 1.00 | .99 | .51 |
| 96 | at the lower bounds, as written | .65 | .25 | .05 | .00 |
| 48 | average chance | .91 | .72 | .51 | .05 |
| 64 | average chance | .97 | .82 | .52 | .03 |

- **"Average chance"** weighs every true rate by how well it fits the practice counts (Jeffreys prior) and averages the chance of passing. It must be .80 or more. It is a plan for spending seeds, never a result.
- For the exam of 48, 64 starts then allow at most 3 covered misses with no uncovered one, or 1 with 1. For the exam of 96: 4 with 0, 3 with 1, or 2 with 2.

**The choices:**

| Choice | For | Against |
|---|---|---|
| a. Keep the rule as written | the strictest | no practice of a size we could run would pass it, even for a very good brain |
| b. Average chance, 64 starts, exam of 48 | bars and exam stay | half of the good designs (.98 / .98) are still sent back |
| **c. Average chance, 64 starts, exam of 96** | most good designs go on, nearly all poor ones are stopped, and the exam itself is safer | twice the judged starts; new bars, 86 and 90; the claimed seeds rise from 72 to about 144, which the owner must accept |
| d. No bar on the practice beyond stages 1 and 2 | cheapest | a weak design could spend the fresh seeds; both of you refused "a few clean starts" |

**I recommend c, with one condition:** the cost comes from stage 2. If it is too high for the owner, the fallback is b. **The bars themselves are not lowered in any choice:** 86 of 96 and 90 of 96 hold the lower bounds .819 and .875 or better, as the exam's 4.5 asks for another seed count.

## 6. Seeds and cost
- **Exposed seeds only, one block for stage 1 and another for stages 2 and 3.** Seeds 9900-9907 and 9040-9047 are not used again. The growth admission takes seeds 9000-9999 only. The seed keeper says which exposed ones are free, and how many; if fewer than 80, section 4's rule for several starts per seed applies. A set of 64 exposed seeds may not exist.
- A run needs positions from S to S + 14 (G3's design), so neighbouring seeds cannot both be starts unless the build shows that this is harmless.
- **Cost: not known.** Growth on this family has never been timed. Stage 1 reports core-hours per solved set before stage 2 is asked for. The owner hears the cost before stage 3 and before any fresh seed.
- Cloud only while PC work is paused.

## 7. What this practice will not show
- It decides whether to spend fresh seeds. It is never quoted as a result of the exam.
- It does not clear blocker 1 (the solve rate of .75 needs fresh seeds), though stage 1 reports that rate.
- It says nothing about part 1 beyond PICK and GIVEN on the same starts. The exam's size for part 1 is restated from it (the exam's 4.8).

## 8. Questions for A and B
1. Section 5: a, b, c or d?
2. Are stage 1's limits right: 14 of 16, at most one uncovered pass, at most 4 seeds without a set?
3. May stage 1 run before the set-grant code is built, as the first look at grown sets? I recommend yes: a "stop" there would save that build.
