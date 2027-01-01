# The guard across problems (row P5b): plan r2, 2026-12-28

Status: signed by A and B, the cost still to come. Exposed seeds only. Runs in the cloud, on Linux (the exits
that mean "stopped from outside" are Linux ones).
r2 takes in A's review of r1 (failed phases, what OPEN leads to, solved mark and frozen units, G10), B's
(exposed seeds, what a first failure means, what MET leaves out, the share of unread seeds) and D's hints (the
new problem's sentences are read too, a tiny weight change).
Code: `instruments/problem_overlap.py`, `tests/test_problem_overlap.py`, off every live path.

## 1. What was owed, and what was already there
Owed "before any live use" (g3-filtered-births-DESIGN-1208.md r2 and r3; engine design row P5b): "the
breadth-vs-held-silence row (several solved actors whose held texts overlap P's) and a second fixture". No
meaning of its outcomes was ever written. Section 4 writes it.

Checked again at 3f7104b2b: it is missing. What exists is near it but does not answer it:
- `tests/test_g3_shared_home.py` holds ONE solved problem, eight taught texts, exams passed by script.
- `Brain._g9_shared_admit_judge` reads every solved problem when units are admitted. It is a guard, on taught
  sentences only, and does not look after the lessons or after a restart.
- `growth_campaign.RetentionMatrix` reads arms outside a brain and has only scripted tests.
- The 25-problem practice (PR 220) counts wrong kept answers in one brain on one family. It has no planted
  fault.

## 2. The question
Several problems are solved in one brain. A new one is taught that shares sentences with them and wants other
answers for some. Is anything about the solved ones different afterwards, or after a restart?

**I expect "nothing", by construction.** Each problem has a reader of its own, a solved reader takes no
lesson (`G9_SOLVED_FROZEN`), and a new unit reaches only the readers on its private list. So a HELD result
checks that the engine does what it was built to do. It is not a discovery about memory, and every report
must say so.

## 3. What is run
One seed is one brain, five phases, each in its own process, each on a throwaway home.
1. **old**: three problems (`four`: two) are taught in order. Those that pass are read.
2. **new**: one more problem is taught on a copy. The solved ones are read again.
3. **restart**: the brain is opened from disk. The solved ones are read again.
4. **leak**: on a copy, the solved readers are let hear the new problem's units.
5. **retaught**: on a copy, one solved reader gets one attempt's lessons of the new problem (25 rounds).

A reading covers every taught, exam and kept sentence of a solved problem and of the new one: the answer, the
exact lines it drives in the solved reader, and all that reader learned (its weights, its solved mark, the
units frozen for it, the return weights of every unit that was there before; a new unit adds a row of starting
weights to every port, and that is not counted). Learning is off, and a reading that moved anything is refused.

| fixture | solved first | new | sentences read, each | taught to both, wanting another answer (seed 9900) |
|---|---|---|---|---|
| `five` (five words) | gs.t0.q3.9, gs.t1.p5.4, gs.t2.q4.3 | gs.t3.q5.7 | 352 | 32 of 64, 38 of 76, 44 of 72 |
| `four` (four words) | c1d, gc.easy | gc.u | 52 | 16 of 32, each |

They differ in more than words. In `five` every lesson of the new problem is first tried on a copy where the
held problems are read, and the units are learned columns. In `four` lessons are not tried on a copy, one
solved problem has no units, and gc.u gets units written by hand. Those read no label, so the growth
confirmation's freeze is kept. `four` holds two solved problems, not three. r1 had gc.u as a third and gc.m1
as the new one, but in practice gc.m1 spent its whole budget of 135 units unsolved (section "Practice lines"),
so every such seed would have been NOT READ. In `five` the training core teaches the first three problems, for
speed. For the new problem it teaches only the tries on a copy,
which are thrown away. Every kept lesson is the engine's own, because those are what is being judged (A, 2026-12-28).
Each problem's row lists how many attempts the core and the engine taught. A void end of the core is printed by
name, beside any change found. It stops the run, A and B are told, and the seed is run again by the engine alone.

**Breadth, report only.** For each solved problem: how many new units fire on one of its sentences or more,
and on how many sentences. This is the owed "breadth" number: what the private lists hold back. Firing is not
disturbing.

## 4. What the outcomes mean
Per seed and fixture, in this order:
- **DISTURBED**: any answer, any line pattern or anything a solved problem's reader learned differs in phase 2
  or 3. No tolerance. It counts even if the new problem was not learned. Also DISTURBED: phase 2 or 3 failed
  by itself twice, for example a brain that no longer opens. That stands until its cause is shown to lie in
  the instrument or the machine.
- **NOT READ**: a phase is missing or ran on other code, fewer than two old problems were solved, the new one
  was neither learned nor taught to the end of its budget, the training core ended void, or a planted
  disturbance was not seen (section 5). Such a seed says nothing.
- **HELD**: everything else.

**Phases that do not finish.** Stopped from outside means SIGINT, SIGKILL, SIGTERM, or memory or disk run
out. Such a phase starts again from the finished home before it, never half way, and the result lists how
often each phase was stopped. Every other end without a reading is a failure by itself: an error, a crash in
compiled code, an exit that wrote nothing. It is written down and the phase is run once more on the same seed.
A second failure in `old`, `leak` or `retaught` ends the seed as NOT READ and goes to A and B with the error.
Only an unfinished phase is ever run again: a finished one that shows a difference is DISTURBED at once. The
runs should repeat exactly, so a failure in `new` or `restart` that is gone on the second try is a finding
too. The seed may count as HELD, but MET is not called until the cause of each such failure is named and A and
B have seen it.

For the row:
- **MET**: 12 of 12 read seeds HELD on each fixture, and on at least 4 of the 12 the new problem was learned.
  A new problem that spends its whole budget (135 units) unsolved may be read too, and the result says which it
  was: more units are let in and more lessons taught, so it is the harder case for the solved problems.
  "Taught to the end" means that the last attempt finished and was recorded, the new units are in the brain and
  at least one fires on a solved sentence. Only the plain end "not solved within 135 units" is
  that. A crash, a refusal, units lost to a stop, a void of the core and every other end are not.
- **NOT MET**: one DISTURBED seed on either fixture. The run stops there, no growth goes live, and the cause
  is traced first. No rerun on other seeds takes it back.
- **OPEN**: fewer than 12 read seeds from the 16 named for a fixture, or fewer than 4 of them with the new
  problem learned. If the first 12 read seeds hold fewer than 4, the fixture goes on in the named order to the
  sixteenth (B, A agrees). Each of those seeds counts in full, one DISTURBED seed there decides like any
  other, and the result says how many were read and why. At even odds that is still short after 12 about 7
  times in 100. The result then says "held beside a problem that was not learned; beside a learned one on N
  seeds only". No seed outside the 16 is added without A and B. Seeds are used in the named order, and a
  fixture else stops at its twelfth read seed. NOT READ seeds are listed with their reasons. While the row is
  OPEN no growth goes live. More than 4 NOT READ seeds of a fixture's 16 go to A and B before the row is
  called OPEN or continued. More seeds need a new claim that A and B sign after reading those reasons.

**Every result gives both numbers apart**: read seeds beside a learned problem, and beside one that spent its
budget. "HELD on 12 seeds" alone is not to be quoted.

**What 12 can see.** If the fault shows in one seed of eight, 12 seeds show it with probability 0.80. Zero of
12 leaves room for a true rate of up to 22 % (95 %, one-sided), per fixture. So MET means "not a common
fault", not "never".

MET would settle this row for units with private lists only. It would not cover units given to several
problems (G10's grant: it needs a fixture of its own here before any grant goes live, owner the G10 thread),
groups of old answers (`pairs.v1`), a solved problem that was corrected, units joined to the shared pool,
sleep, or chat that names no problem. The other conditions for the first live growth stay (gap iii, the
backup, Luan's own yes).

## 5. Planted disturbances
In the run: `leak` and `retaught`, on every seed, one for each sensor. Both must be seen, on both fixtures, or
the seed is NOT READ.
- `leak` lets through only the units born in phase 2. It is seen when at least one line pattern changes in EVERY
  solved problem, which also shows that those units fire on solved sentences: without that the private lists had
  nothing to hold back. The right answers it takes are printed for each solved problem, also when there are none.
  The result says "in `four` a leak of this size moved the lines and took N answers", so that nobody reads HELD as
  "answers would have been lost otherwise". The engine would refuse the state `leak` makes at its next admission
  (`_g9_scope_tripwire`).
- `retaught` is seen when it takes at least one right answer. It takes the solved mark off first, because the
  engine refuses the lesson otherwise.

**Loosened, 2026-12-28, after exposed practice seed 9900 and before any named seed.** Until then `leak` too had
to take a right answer. On 9900 it changed all 52 line patterns of both solved problems and no answer. The
verdict calls a real run DISTURBED on one changed line pattern, so the reading had seen the leak. Whether an
answer falls as well depends on how strong the readers are, not on the guard. It decides only whether a seed may
be read, and makes no seed easier to hold.

In the tests, a restart that refuses to open, twice. On a small real brain: a unit let through, a reader
taught again, an engine whose private lists fail for every reader, one weight moved by 2^-40 (seen, with no
answer changed), and a reading that itself teaches. On written rows: each kind of change in each of the two
phases, and eight ways in which a run says nothing.

## 6. Seeds and cost
**Seeds, the same 16 for both fixtures, in this order:** 9354, 9356, 9358, 9360, 9362, 9568, 9570, 9572, 9574,
9576, 9578, 9580, 9771, 9773, 9775, 9777. All are EXPOSED: the grow-on-failure sweep of 2026-12-24 spent them,
and also every seed up to S + 14 that places units in these runs. No setting here was chosen on a seed and the
outcome is fixed by construction, so fresh seeds would buy nothing (B). Neighbours share some unit positions,
each in its own mix. They are named on the board before the first run, and every result says "exposed seeds".

SEE THE PRACTICE LINES BELOW. The figure goes to A, B and the coordinator before the first run. Above 40
core-hours in all, B takes 8 read seeds per fixture and the wider limit (31 %).

## 7. Settled by A and B, 2026-12-28
No tolerance on line patterns. 12 read seeds per fixture are enough for a check of construction, in the words
"not a common fault". Units given to two problems wait for G10's grant.

## 8. Disposition
The instrument stays while growth can go live. If no run is claimed by 2027-02-28 it goes back to the
reviewers for deletion.

## Freeze, 2026-12-28, written before the first named seed
- **Instrument:** `problem_overlap.py` as at 1da58ad18, confirmed by E and F. Every seed runs from one checkout
  that nobody touches.
- **Seeds:** the board holds the 16 since 04:38Z (SEEDS.md line 267, "used again, exposed").
- **`four` runs first, alone** (A, B and the coordinator, 2026-12-28), 4 to 6 core-hours. If it ends OPEN only
  because too few seeds learned gc.u, it gets no further seeds and the result says: "nothing was disturbed on N
  seeds; too few solves beside solved problems".
- **`five` keeps this rule and these seeds**, whatever `four` shows. Only its size may change, by its cost. Above 40
  core-hours in all it stops at 8 read seeds, taken in the named order, so first 9354, 9356, 9358, 9360, 9362, 9568,
  9570 and 9572; a NOT READ one is replaced by the next in the order. The limit is then 31 %. At least 4 of the 8 must
  have learned the new problem, and it goes on past 8 for that reason only if the hours allow it.
- If the instrument must change for `five`, `four`'s seeds stay valid only if the change cannot touch `four`, and E
  or F says so.
- **MET needs both fixtures.** Until `five` is read, `four`'s result is "half of the row". A and B see every result
  before it is quoted, with all seeds in order and their verdict lines.

## Dated line, 2026-12-28 05:50Z: `five` gets 4 read seeds (A, B)
Written before any named seed of `five` started. Three seeds of `four` were known to A and B then, all HELD beside
a gc.u that was not learned. The reason is cost alone: about 5 core-hours a seed (first three problems measured on
practice seed 9901, 2.3 core-hours, the rest estimated). It is a check that the design holds, not an estimate of a
rate. It replaces the size of `five` in section 4 and in the freeze above.
1. Named order, a NOT READ seed replaced by the next, until 4 are read. At least 2 of them must stand beside a
   learned new problem, and at least 4 seeds over both fixtures together. If not, it goes on to at most 6 read seeds.
   If that is still too few, the row is OPEN and comes to A and B.
2. One DISTURBED seed stops `five` and comes to A and B at once. It is not outvoted, and no seed is added after it.
3. No seed that takes `five` past 20 core-hours starts without Luan's yes. Practice is counted apart.
4. The bar: `four` 12 of 12, `five` every read seed. The result says: "`four` on N seeds (its limit), `five` on 4
   seeds, which leaves room for a true rate up to 53 %. `four` carries the count; `five` shows that it also holds in
   the five-word case with learned columns." It gives for each seed how many batches and units were judged against
   the solved problems. If no read seed stands beside a learned problem, its first line says so.
5. Because 53 % is wide: the first time learned columns grow in the living brain beside solved problems, the same
   reading runs on a copy, before and after. That is a condition of the first live growth; owner, whoever asks for it.

## Practice lines (exposed seeds, no evidence)
**Seed 9900, `four` in r1's layout, older code of this instrument (2026-12-28).** c1d, gc.easy and gc.u were
solved (9, 0 and 72 units). gc.m1 spent its whole budget, 135 units in 16 attempts, and stayed unsolved. All
135 fired on every one of the 52 sentences. In each solved problem no answer, no line pattern and no reader
weight had changed, also after a restart. With the private lists opened (`leak`), all 52 line patterns changed
in each, and 3 answers of c1d, 0 of gc.easy and 4 of gc.u.
- The swap to gc.u as the new problem was chosen after this run and the growth rehearsal, both on exposed seeds.
- r2 as first signed did not cover a new problem that spends its whole budget and stays unsolved. Section 4 now
  reads such seeds.

**Seed 9900, `four` as it is now, 697f0ea9b.** c1d and gc.easy were solved at once (9 and 0 units), gc.u with 72
units in 9 attempts. All 72 fired on all 52 sentences. Nothing had changed in the two solved problems, also after
a restart. `leak` changed all 52 line patterns of each and took no answer. `retaught` took 10 right answers of
c1d. By the rule of that day NOT READ, by the rule of section 5 HELD. About 13 core-minutes.

**Seed 9901, `four` as it is now, 697f0ea9b.** gc.u was not learned: 135 units, 16 attempts. Nothing had changed
in c1d and gc.easy, also after a restart. `leak` changed all 52 line patterns of each and took 2 right answers of
c1d. `retaught` took none, because one round of 32 lessons was too weak. With one whole attempt (25 rounds) on the
same homes it takes 21 of 51 right answers here and 26 of 52 on 9900. Two changes follow: 25 rounds, and a new problem that spent its whole budget may be read.

**What practice changed.** The swap to gc.u, the rule for `leak`, the 25 rounds of `retaught` and the reading of a
spent budget were all decided by A and B on exposed seeds 9900 and 9901, before any named seed. These were the last
changes to the rules. After the cost, the plan and the instrument are frozen at one commit. A further weak spot in
practice brings the whole design back to A and B. One on a named seed stops the run, and no rule changes between
named seeds.

**Seed 9902, `four`, 7f84e481e.** gc.u was not learned (135 units, 16 attempts). Nothing had changed in c1d and
gc.easy, also after a restart. So gc.u was learned on 1 of 3 practice seeds. If it is one in three, a fixture has 4 learned
ones within its 16 seeds about 83 times in 100.

**Cost of `four`:** 13, 28 and 24 core-minutes for the three seeds, about 1.3 GB of memory. For 12 to 16 seeds
that is 4 to 6 core-hours.

**Seed 9900, `five`, 7f84e481e (practice).** All four problems were learned, each with 99 units in 8 attempts. Nothing
had changed in the three solved ones, also after a restart (404 to 416 sentences each). `leak` changed every line
pattern and took 7, 1 and 5 right answers. `retaught` took 177 right answers of the first problem.

**Cost of `five`:** 4.35 core-hours for this seed: 2.1 for the three old problems, 2.1 for the new one, the rest
readings. For 4 to 6 seeds that is 17 to 26 core-hours, from one seed; the second practice seed is not finished.

## Result of `four`, 2026-12-28 (half of the row; A and B recounted it from the rows and agree)
**OPEN, only because too few seeds learned gc.u. On 16 exposed seeds nothing was disturbed, as expected by
construction: held beside a problem that was not learned; beside a learned one on 1 seed only.** Quote this sentence
whole or not at all. Sixteen exposed seeds, all 16 read, in the named order, from the untouched checkout b0147223c with the
instrument of 1da58ad18. No phase failed or was stopped. 6.6 core-hours. By the freeze `four` gets no further seeds.

- Beside a LEARNED new problem: 1 seed (9572, 99 units), HELD.
- Beside a new problem that was NOT learned, its whole budget spent (135 units): 15 seeds, HELD.
- Of the 32 taught sentences that c1d shares with gc.u, 12 to 24 want another answer, depending on the seed. For
  gc.easy it is 16 of 32 on every seed.
- On every seed all new units fired on all 52 sentences of both solved problems. No answer, no line pattern and
  nothing the readers had learned changed, before or after the restart. Answers and line patterns were compared a
  second time without the instrument's own comparison, with the same result.
- A result without a change was expected by construction (own readers, private unit lists, a solved reader refuses
  lessons).

| seed | gc.u | units | verdict | right answers `leak` took (c1d, gc.easy) | `retaught` took of c1d |
|---|---|---|---|---|---|
| 9354 | not learned | 135 | HELD | 0, 0 | 35 |
| 9356 | not learned | 135 | HELD | 0, 0 | 27 |
| 9358 | not learned | 135 | HELD | 0, 0 | 25 |
| 9360 | not learned | 135 | HELD | 0, 0 | 32 |
| 9362 | not learned | 135 | HELD | 0, 0 | 26 |
| 9568 | not learned | 135 | HELD | 0, 0 | 18 |
| 9570 | not learned | 135 | HELD | 0, 0 | 30 |
| 9572 | LEARNED | 99 | HELD | 1, 0 | 34 |
| 9574 | not learned | 135 | HELD | 1, 1 | 41 |
| 9576 | not learned | 135 | HELD | 3, 0 | 26 |
| 9578 | not learned | 135 | HELD | 0, 0 | 22 |
| 9580 | not learned | 135 | HELD | 0, 0 | 30 |
| 9771 | not learned | 135 | HELD | 0, 0 | 23 |
| 9773 | not learned | 135 | HELD | 0, 1 | 31 |
| 9775 | not learned | 135 | HELD | 0, 1 | 24 |
| 9777 | not learned | 135 | HELD | 2, 0 | 24 |

**What the leak shows.** In `four` a leak of this size moved the line patterns on every seed and took 10 right answers in
all, on 6 of 16 seeds. So HELD here does not mean that answers would have been lost otherwise.

**What it leaves open.** Beside a problem that was not learned, 0 of 15 leaves room for a true rate of up to 18 % (95 %,
one-sided). Beside a learned one, 0 of 1 leaves up to 95 %, which is no limit at all. `five` needs at least 3 learned ones to bring both fixtures to 4. No growth goes
live on this half. Rows and verdict lines: `/mnt/project-files/overlap-guard-1228/run/`.

## Result of `five` and of the row, 2026-12-29 (A and B recounted it from the rows and agree)
**`four` on 16 seeds (its limit), `five` on 4 seeds, which leaves room for a true rate up to 53 %. `four` carries the
count; `five` shows that it also holds in the five-word case with learned columns.** All seeds are exposed, and no
change was expected, by construction. In `five` the new problem was learned on all 4 seeds, in `four` on 1 of 16.

**Verdict: MET** (A and B, 2026-12-29), by the bar of the dated line of 05:50Z: `four` held on 12 of 12 (and on the four seeds
after them), `five` on every read seed, at least 2 of them beside a learned new problem (4), and at least 4 beside a
learned one over both fixtures (5).

Seeds 9354, 9356, 9358 and 9360, the first four in the named order, from the untouched checkout b0147223c. All four
were read, each phase started once, none failed. 22.0 core-hours, inside the 30 Luan allowed on 2026-12-29. No fifth
seed was started. The four ran side by side.

MET is about that code: commit b0147223c, on batch 15, before batches 16 to 21. This instrument's tests go on watching
later engines, but a reading of later growth code comes only with point 5, on a copy and on the engine that then goes
live. MET opens nothing by itself.

The rows say that the new problem was taught by `many_brains.v1`. That core teaches only the tries on a copy. Every
lesson that was kept is the engine's own.

| seed | new problem | batches and units judged against the solved problems | verdict | right answers `leak` took (t0, t1, t2) | `retaught` took of t0's 352 right answers | core-hours |
|---|---|---|---|---|---|---|
| 9354 | learned, 8 attempts | 11, 99 | HELD | 0, 12, 6 | 244 | 5.20 |
| 9356 | learned, 8 attempts | 11, 99 | HELD | 0, 0, 2 | 184 | 4.92 |
| 9358 | learned, 12 attempts | 12, 108 | HELD | 6, 1, 5 | 200 | 6.17 |
| 9360 | learned, 12 attempts | 12, 108 | HELD | 5, 4, 1 | 210 | 5.73 |

- In each of the 12 solved problems no answer and no line pattern on its 408 to 428 sentences had changed, nor what its
  reader had learned, nor the return rows of the units that were there before. The same holds after the restart. A
  second count from the raw rows, without the instrument's own comparison, agrees.
- All new units fired on the sentences of all three solved problems. Of the 52 to 72 taught sentences that a solved
  problem shares with the new one, 24 to 52 want another answer, depending on the seed and the problem.
- `leak` moved every line pattern on every seed and took 42 right answers in all, some on each seed.

**What it does not settle.** Units given to several problems (G10's grant), groups of old answers, corrected problems,
units joined to the shared pool, sleep, and chat that names no problem (section 4). It says "not a common fault", not
"never". Beside a LEARNED new problem 0 of 5 over both fixtures leaves up to 45 %. The condition of point 5 stands: the
first time learned columns grow in the living brain beside solved problems, the same reading runs on a copy, before
and after. Rows and verdict lines: `/mnt/project-files/overlap-guard-1228/run/`.
