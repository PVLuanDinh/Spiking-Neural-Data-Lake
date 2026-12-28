# The guard across problems (row P5b): plan r1, 2026-12-28

Status: DRAFT for reviewers A and B. No fresh seed is claimed or drawn. Practice on exposed seeds only.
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
- The 25-problem practice (PR 220) counts wrong kept answers in one brain on one family. It has no planted fault.

## 2. The question
Several problems are solved in one brain. A new one is taught that shares sentences with them and wants other
answers for some. Is anything about the solved ones different afterwards, or after a restart?

**I expect "nothing", by construction.** Each problem has a reader of its own, a solved reader takes no
lesson (`G9_SOLVED_FROZEN`), and a new unit reaches only the readers on its private list. So a HELD result
checks that the engine does what it was built to do. It is not a discovery about memory, and every report
must say so.

## 3. What is run
One seed is one brain, five phases, each in its own process, each on a throwaway home.
1. **old**: three problems are taught in order. Those that pass are read.
2. **new**: the fourth problem is taught on a copy. The solved ones are read again.
3. **restart**: the brain is opened from disk. The solved ones are read again.
4. **leak**: on a copy, the solved readers are let hear the new problem's units.
5. **retaught**: on a copy, one solved reader gets one round of the new problem's lessons.

A reading covers every taught, exam and kept sentence of a solved problem: its answer, the exact lines it
drives in the reader, and the reader's weights. Learning is off, and a reading that moved anything is refused.

| fixture | solved first | new | sentences read, each | taught to both, wanting another answer (seed 9900) |
|---|---|---|---|---|
| `five` (five words) | gs.t0.q3.9, gs.t1.p5.4, gs.t2.q4.3 | gs.t3.q5.7 | 352 | 32 of 64, 38 of 76, 44 of 72 |
| `four` (four words) | c1d, gc.easy, gc.u | gc.m1 | 52 | 16 of 32, each |

They differ in more than words. In `five` every lesson of the new problem is first tried on a copy where the
held problems are read, and the units are learned columns. In `four` lessons are not tried on a copy, one
solved problem has no units, and gc.u and gc.m1 get units written by hand. Those read no label, so the
growth confirmation's freeze is kept. In `five` the training core teaches the first three problems, for
speed. The new problem always gets the engine's own lessons, because they are what is being judged.

**Breadth, report only.** For each solved problem: how many new units fire on one of its sentences or more, and on how many
sentences. This is the owed "breadth" number: what the private lists hold back. Firing is not disturbing.

## 4. What the outcomes mean
Per seed and fixture, in this order:
- **DISTURBED**: any answer, any line pattern or any reader weight of a solved problem differs in phase 2 or
  3. No tolerance. It counts even if the new problem was not learned.
- **NOT READ**: a phase is missing or ran on other code, fewer than two old problems were solved, the new one
  was not learned, or a planted disturbance took no right answer. Such a seed says nothing.
- **HELD**: everything else.

For the row:
- **MET**: 12 of 12 read seeds HELD on each fixture.
- **NOT MET**: one DISTURBED seed on either fixture. The run stops there, no growth goes live, and the cause
  is traced first. No rerun on other seeds takes it back.
- **OPEN**: fewer than 12 read seeds from the 16 claimed for a fixture. Seeds are used in claimed order, and
  a fixture stops at its twelfth read seed. NOT READ seeds are listed with their reasons.

**What 12 can see.** If the fault shows in one seed of eight, 12 seeds show it with probability 0.80. Zero of
12 leaves room for a true rate of up to 22 % (95 %, one-sided), per fixture. So MET means "not a common
fault", not "never".

MET would settle this row for units with private lists only. It would not cover units given to several
problems (G10's grant), units joined to the shared pool, sleep, or chat that names no problem. The other
conditions for the first live growth stay (gap iii, the backup, Luan's own yes).

## 5. Planted disturbances
In the run: `leak` and `retaught`, on every seed. `retaught` takes the solved mark off first, because the
engine refuses the lesson otherwise. The engine would also refuse the state `leak` makes, at its next
admission (`_g9_scope_tripwire`).
In the tests, on a small real brain: a unit let through, a reader taught again, an engine whose private lists
fail for every reader, and a reading that itself teaches. On written rows: each kind of change in each of the
two phases, and eight ways in which a run says nothing.

## 6. Cost
SEE THE PRACTICE LINES BELOW. The claim and the figure go to the coordinator before any fresh seed.

## 7. Questions to A and B
1. Is "no tolerance on line patterns" right? I say yes: the phases run on one machine, and the engine's own
   admission guard is exact too.
2. Are 12 read seeds per fixture enough for an outcome that is fixed by construction?
3. Should a unit given to two problems (G10) be a third fixture now, or wait for G10's grant? I say wait.

## 8. Disposition
The instrument stays while growth can go live. If no run is claimed by 2027-02-28 it goes back to the
reviewers for deletion.

## Practice lines (exposed seeds, no evidence)
