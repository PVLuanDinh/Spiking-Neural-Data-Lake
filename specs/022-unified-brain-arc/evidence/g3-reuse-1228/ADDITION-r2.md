# Does it have to be the right old answers? An addition to the 20-brain test (part 12, r2, 2026-12-28)

Signed by A (12:24Z) and B (12:23Z) on r1, sha 16af3db99395, with the changes in section 8, all made here. Written before any of those 20 brains exists. It changes nothing in the signed test (old-answers-AMENDMENT-1227.md 29a424f0c4cd), adds no seed and no problem, and **runs only if part 2 of that test reaches "go"**. If not, this text ends unused.

## 1. The question
Part 2 asks whether a brain that holds two old problems needs fewer lessons for "both". This addition asks what the plan's G3 row wants before anybody says "reuse": **is it what the brain learned that helps, and must it be exactly that?**

## 2. The arms
The same 20 brains. For each its own two old problems (E1, E2), its own new problem Q2, the first 48 lessons in Q2's own order, and the 224 texts never taught (128 exam, 96 kept).

| Arm | The group of 36 neurons hears | From |
|---|---|---|
| **Right answers** | the brain's own E1 and E2 | saved `recipes.json` |
| **Near misses** | its own near miss of E1 and of E2, each wrong for one of twelve word pairs | saved |
| **One near miss** (reported only) | its own E1 and its near miss of E2 | saved |
| **Other recipes** | two of its other recipes, one on E1's neurons and one on E2's ("other1a", "other2a") | saved |
| **Shuffled twins** | E1 and E2 grown with shuffled answers, to their partner's number of neurons | new: two growths a brain |
| **Never learned** (no group) | nothing; an empty brain grows its own neurons for Q2 with 48 lessons, limit 135 neurons | new: one growth a brain |

Every group has the same 36 neurons, place, lessons and number of rounds. Only the answers it is handed differ.

**Handed, not found.** Part 2's search may need more than 48 lessons to name the pair (72 on practice brain 9048).

## 3. The rule
The bar is the practice's: at most 2 of 128 exam texts, 4 of 224 and 2 of 96 kept texts wrong. A brain **shows it** when all hold:
1. Right answers meet the bar.
2. **Near misses miss the bar.** Not "20 more wrong": A's count with tables puts them at 14 to 24. A near miss that learned the right step (fewer than 36 of the 864 texts wrong by the right step; 72 is meant) counts as this line failed and is listed by name.
3. Other recipes, twins and the never-learned brain each get at least 20 more of the 224 wrong than the right answers.

**16 of 20 brains: shown.** 15 or fewer: not shown, and the report says which line failed how often. A brain that part 2 lost before its recipes were saved counts as not shown. So does a brain in which one of the six recipes used here has a saved answer that is neither yes nor no; it is named (reviewer E). A twin without its partner's number of neurons, or a growth broken off from outside, is run again from an empty home, once, and the report says so. With a true rate of 80% the chance of 16 or more is 63%, with 87.5% it is 90%.

If line 2 alone fails and no near miss learned the right step, the finding is "a similar old answer is enough", and that is said as a result, not as a fault.

**What arithmetic already decides, said before it runs.** A table over two near misses never met the bar in A's 600 made-up problems: 9 or more of 224 wrong, 17 in the middle. A table over E1 and one near miss got 3 to 14 and met it in 1 of 100. Other recipes and twins land near 56, as always giving the commoner answer does. So these can really fail: line 1 at 48 lessons, the never-learned brain, and a near miss that learned the right step. One thing is open in line 2: the group also hears the words, so it could mend a slightly wrong answer from its lessons, which a table can't. The table's count stands beside the group's for each brain.

## 4. What it may say
- If shown: "Handed the right two old answers, a new group learned the problem from 48 lessons. Handed slightly wrong, unrelated or shuffled ones it didn't, and neither did a brain without any history." Beside it: in how many brains the search had named the pair by 48 lessons.
- The same brains are not new evidence for line 1. It repeats what part 2 has just passed on, and this runs because that passed. The two results are never added up.
- "A similar old answer isn't enough" only with "for a bar of 4 in 224".
- Not "faster": the never-learned brain has one count. It is also a way of growing known not to solve this size, and the report says that beside its figure.
- Not "the neurons chose": a program picks the pair. A counting program with no history also learns Q2, only later; its lessons stand beside the table, from part 2's own files.
- Switching neurons off isn't in it. It tests the old problems' own readers, not the group (A), and the brains' homes aren't kept.

## 5. Does the saved material suffice?
Yes, checked on three practice brains (9923, 9953, 9983). The right-answers group and the other-recipes group were built again from the saved answers alone, on the home of another brain. All six give exactly the four figures of the first run. So no brain of the 20 has to be grown again. `recipes.json` holds all eight recipes' answers on all 864 texts.

## 6. Cost
About 1.0 to 1.2 core-hours a brain (twins 0.6, never learned 0.4, groups under 0.1), **about 23 for twenty**. Luan is asked together with the result of part 2, not now.

Nearly all of it pays for the twins and the never-learned brain, whose outcome can largely be foreseen. The reason for them is that the plan asks for both before the word "reuse". Luan is told that with the question, so that no is a fair choice too. The groups that need no new growth cost almost nothing and can run without the rest.

## 7. Before it is frozen
1. **near_misses.py** (the arms from saved answers) with its tests, read by E or F. The steps for the twins and the never-learned brain are reuse.py's own. They are set to the 20 brains, and read by E or F, before part 2's verdict is read, and refuse to start before it says "go".
2. **Practice on the eight practice brains' saved recipes** (spent, under half a core-hour): right answers, near misses, one near miss, other recipes, 48 lessons each. It comes back to A and B if the right answers miss the bar in 2 or more of the 8, or if near misses meet it in more than 2.
3. **"Broken off from outside"** means signals 1, 2, 9 and 15, full memory or disk, or a lost machine. Anything else is our own error and goes to A and B, and so does a second stop.
4. **Until the LLM contest is frozen or called off,** the 20 brains' questions, figures and verdict here stay out of shared memory, the answer files and messages, like those of the test itself. The runs use the commit of the 20 brains.

## 8. Settled and changed from r1
| Point | By |
|---|---|
| 48 lessons for every brain; 16 of 20; one pair of other recipes, "a" | A, B |
| "Handed", and how often the search had named the pair by 48 | A, B |
| What arithmetic already decides; the table's count beside the group's | A, B |
| One near miss as a reported arm; the practice runs right answers too; what "from outside" means; secrecy; what to tell Luan | A |
| No new evidence for line 1; a near miss that learned the right step | B |
