# The grown practice for "old answers": plan r2

Dec 27, 2026, architecture thread, for reviewers A and B. It carries out section 5 of the signed text (old-answers-AMENDMENT-1227.md, sha 29a424f0c4cd, unchanged). Exploratory, throwaway homes in the cloud, no fresh seed. r2 holds the 11 terms of your joint answer (sha 2504ed7e2858); each is marked with its number. Order: your signature on this file, the program, C and D read it, ONE brain is measured, Luan is asked with that cost, then the other seven.

## 1. What has to be built
1. **One line in src/ (T9), and one thing that stays open (5).** The binding check wants a group's parts in `tp.PROBLEMS` (posed_problem.py 2933). E1 and E2 stand in `EXAM_PROBLEMS`. The line accepts both. Two tests: a `gs.` pair binds, an unknown name doesn't. That lets the group be born, taught and read. It can't be marked solved: `_g9_part_episodes` and `_g9_composite_probe` in brain.py look its parts up in `PROBLEMS` too, and they pair the two parts' texts by place in the lesson list, not the same text. **So the practice doesn't mark the group solved, and its result says so.** The mark gets its own text, signed and built before the 20 brains.
2. **The ladder (T10): each rung runs on a copy of the brain.** Only the copy whose exam passed is kept as the brain. So a failed rung leaves no bind and no spent units. The neurons and hours of the failed copies are printed (4). It is the rule that G10's set grant has already (each try on a copy, only the passed one is committed). No code in src/; the practice copies the home folder.
3. **The practice program,** one file beside `lessons_until_one.py`, with its own fixture tests. It writes a line after each step, so a stop costs one step. The group's `start` goes into the brain's record before its first birth, and a call that finishes a stopped one uses that record (B, 16:04Z).
4. Nothing else in src/. Growth poses only problems on its closed list, and the group's ledger rows and placing check read the same list. So the program adds Q1 and Q2 to it in its own process, before the brain is opened, also when it opens a brain again after a stop (6). T11 (web parts) and T3 (two groups in one brain) aren't needed: Q2 is the only such group.

**Code it runs on:** landing batch 14 (PR 215, 4f9157675: first growth of 99 units, `exam.v2`, `column.v2`) merged with this thread's local line (2499cdbc55a5). That is a local merge, not main. The result is held until all of src/ is compared after both have landed, the rule you gave G10.

## 2. The brains
**Seeds: not 9900-9907.** Growth takes 15 placing seeds in a row, so those eight would share neurons' places. I ask for the first eight of G10's fourteen stage 1 seeds, all spent on practice: 9000, 9015, 9030, 9048, 9063, 9078, 9544, 9752. Under today's growth rule all fourteen learned their first problem, so no seed is picked for doing well. It also means that **the practice can't show how often a fresh brain fails at E1 or E2** (1). G10 and the keeper are asked before the first run.

**The steps** are drawn once for each seed from `random.Random("old-answers-practice:<seed>")`: two different places k and j, and a split of the six words for each. Printed and frozen before the first run.

**The group's placing seed (1).** A brain with seed s uses s to s+14. The groups get 9908 to 9915 (part 2, in the order of the brains) and 9923 to 9930 (part 1). All are inside two other stage 1 seeds of G10, spent, and no brain here grows from them. `grow_pairs` adds the batch number to the seed it is given, so the program hands it the difference and prints the placed one.

## 3. Part 2, one brain
| Step | How |
|---|---|
| E1 = `gs.t0.p<k>.<s>`, then E2 = `gs.t1.q<j>.<s'>` | grown with `shared_home.teach`: exam.v2, column.v2, floor99.v1, as G10's ten brains. Not learned = this brain loses part 2. The six recipes below are read on a copy made after BOTH are solved (2) |
| One near miss of each | a new reader on the same neurons, E1's (E2's) own lessons with one of the 12 word pairs taught wrong, drawn by the seed |
| Four unrelated recipes | new readers, two on E1's and two on E2's neurons, each for another split of the same place, taught on slots t2 to t5 |
| Q2 | texts of slot q: its 128 lessons were neither taught nor examined for E1 or E2 (the deal keeps them apart). The program of section 2 of the signed text runs on the ANSWERS of the eight recipes' neurons. If E1 and E2 are left, they get one group, `grow_pairs`, 36 neurons, taught the lessons used, one exam (at most 2 of 128 wrong), then the 96 held-out texts. Any other pair that is left: see below the table |
| The right step hidden | on a copy: E1 is taken off the list in the 1st, 3rd, 5th and 7th brain, E2 in the others. See below the table for a pair that is left |
| Rival (a) | `fresh_fits`, same lessons, same order, counted |
| Rival (b) | on a copy: a new reader on all old neurons, four attempts; if it fails, growth by today's rule. Both get only the lessons at which the old answers stopped. When they never stopped, there is no such number and rival (b) is skipped: that brain is a loss already (10) |
| "Missing lessons written in" | the pair table writes the other 512 labels; 405 hand-placed neurons |

**A pair with a side recipe in it can't get a group (2):** `grow_pairs` needs both parts bound in the brain. Such a pair is judged without neurons, by its own table of four answers on the 128 exam texts: at most 2 wrong = let through. The result says so beside each one. In the run with a step hidden every pair is of this kind. In the main run such an end is a loss, let through or not.

**The group's lessons use recorded answers (7).** Each part reads a lesson's text once, and the group's lessons name those two answers (`part_events`). Asking the parts again in each round (`part_turns`) would add about 180,000 reads. The engine keeps the last 4,096 answers in memory only, so after a stop the parts read the lessons again. The exam and the held-out texts are read with `compose_held_read`, both parts fresh.

**Fixed here, so that nothing is chosen later (mine):**
- The order of Q2's lessons is the problem's own first round of teaching. Both sides get it.
- The group is taught 25 rounds, once. There is no second try.
- A side recipe gets up to four attempts. The first with all 128 of its own exam texts right is kept, else the last one.
- Rival (b)'s new reader follows the exam's rule for a new problem on neurons that exist (three of four attempts, G10's `regrow.new_problem`). Its score is the last reader's wrong answers of 224: the new reader's if it passed, else the grown one's. If "always the commoner answer" does better than that, the commoner answer's count stands.

**The six side recipes stand beside the brain, not in it, and are never said to be held in one brain (2):** readers on a copy of its neurons, G10's `new_problem` way. A brain can't yet lend one problem's neurons to another (G10's grant isn't built), and only their answers are used, by a program. The near misses are the hard part of the search, and they are the real neurons' own answers either way.

## 4. Part 1, another brain with the same seed
Q1 = xor of two steps, drawn on its own in the same way (never both of Q2's steps). The finder gets its 128 lessons and returns two steps and a table. **It is judged by answers, not names (8):** an xor is the same with the steps swapped or both flipped. If its own table is wrong on more than 4 of the 224 texts, or on more than 2 of the 96, the brain loses there and nothing is grown. A table inside that bar is exactly a step of a `gs.` problem, up to the flip, because one wrong word pair costs about 18 of the 224. One split of the four places can be right by its answers and yet no `gs.` problem has such steps: "p with q" and "the two places". The finder leaves that split out for Q1, and the result says so. Else both steps are grown as in part 2, from lessons that the finder writes for slots t0 and t1. The group hears both, is taught the 128 lessons and takes one exam. Rivals: today's way with as many hand-placed neurons as this brain grew; the counting program alone; "missing lessons" with 405.

**Said in the result:** the growth checks each step with labels the finder wrote. No label of Q1's own exam or held-out texts is used for it.

## 5. What it gives, and what follows
The four figures of section 5 of the signed text, plus: E1's and E2's wrong answers on Q2's lessons, exam and held-out texts; every unseen combination flipped in turn; how many TAUGHT texts the "missing lessons" rival gets wrong (B's two requests); all eight recipes' wrong answers of 224 on Q2's texts, and how far each side recipe is what it was meant to be (9). A near miss that learned the right answer is a second E1. Then the search never gets down to one pair, and that is a loss.

**Before the first brain** the program prints how often this library would win with perfect recipes: 1,000 draws, right step held and hidden (3). B's count: median 32 lessons, the right pair in 994, a wrong pair left in 480 with a step hidden. The test uses the same library.

Shuffled lessons and a cut path in the first two brains, as a check that they fail. Seven of eight in both parts: 20 brains, go at 16. Else it comes back to you. **The first brain counts as one of the eight, whatever it shows (11).** Luan is asked about the cost only. Nothing is re-run or tuned after the first brain is read, except for a fault in the program, which you see first.

## 6. Cost, an estimate until one brain is measured
| Core-hours for one seed | |
|---|---|
| E1 and E2 (G10 measured 0.42 for a first problem; the second has twice the neurons) | about 1.0 |
| Six side recipes, search, group, hidden run | about 0.3 |
| Rival (b), up to 135 more neurons | about 0.6 |
| Part 1: two steps, group, today's way | about 1.3 |
| "Missing lessons", both parts (measured: 860 s each) | about 0.5 |
| **One seed** | **about 3.7** |

Eight seeds: about 30 core-hours. The test with 20 brains: about 75. No part of G10's 100 is used.

## Asked of you
Your signature on this file's sha. Three things in it are mine and not from your answer: the group's placing seeds in section 2, that the exam reads both parts fresh, and the four lines "Fixed here" in section 3.
