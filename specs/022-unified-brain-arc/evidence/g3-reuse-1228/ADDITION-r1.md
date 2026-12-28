# Does it have to be the right old answers? An addition to the 20-brain test (part 12, r1, 2026-12-28)

For reviewers A and B, after their answers of 11:49Z and 11:50Z. Written before any of those 20 brains exists. It changes nothing in the signed test (old-answers-AMENDMENT-1227.md 29a424f0c4cd), adds no seed and no problem, and **runs only if part 2 of that test reaches "go"**. If not, this text ends unused.

## 1. The question
Part 2 asks whether a brain that holds two old problems needs fewer lessons for "both". This addition asks what the plan's G3 row wants before anybody says "reuse": **is it what the brain learned that helps, and must it be exactly that?**

## 2. The arms
The same 20 brains. For each its own two old problems (E1, E2), its own new problem Q2, the first 48 lessons in Q2's own order, and the 224 texts never taught (128 exam, 96 kept).

| Arm | The group of 36 neurons hears | From |
|---|---|---|
| **Right answers** | the brain's own E1 and E2 | saved `recipes.json` |
| **Near misses** | its own near miss of E1 and of E2, each wrong for one of twelve word pairs | saved |
| **Other recipes** | two of its other recipes, one on E1's neurons and one on E2's ("other1a", "other2a") | saved |
| **Shuffled twins** | E1 and E2 grown with shuffled answers, to their partner's number of neurons | new: two growths a brain |
| **Never learned** (no group) | nothing; an empty brain grows its own neurons for Q2 with 48 lessons, limit 135 neurons | new: one growth a brain |

Every group has the same 36 neurons, place, lessons and number of rounds. Only the answers it is handed differ.

## 3. The rule
The bar is the practice's: at most 2 of 128 exam texts, 4 of 224 and 2 of 96 kept texts wrong. A brain **shows it** when all hold:
1. Right answers meet the bar.
2. **Near misses miss the bar.** Not "20 more wrong": A's count with tables puts them at 14 to 24.
3. Other recipes, twins and the never-learned brain each get at least 20 more of the 224 wrong than the right answers.

**16 of 20 brains: shown.** 15 or fewer: not shown, and the report says which line failed how often. A brain that part 2 lost before its recipes were saved counts as not shown. A twin without its partner's number of neurons, or a growth broken off from outside, is run again from an empty home, once, and the report says so. With a true rate of 80% the chance of 16 or more is 63%, with 87.5% it is 90%.

If line 2 alone fails, the finding is "a similar old answer is enough", and that is said as a result, not as a fault.

## 4. What it may say
- If shown: "The new problem was learned from 48 lessons with the right old answers. With slightly wrong ones, unrelated ones, shuffled ones or none it was not."
- Not "faster": the never-learned brain has one count. It is also a way of growing known not to solve this size, and the report says that beside its figure.
- Not "the neurons chose": a program picks the pair. A counting program with no history also learns Q2, only later; its lessons stand beside the table, from part 2's own files.
- Switching neurons off isn't in it. It tests the old problems' own readers, not the group (A), and the brains' homes aren't kept.

## 5. Does the saved material suffice?
Yes, checked on three practice brains (9923, 9953, 9983). The right-answers group and the other-recipes group were built again from the saved answers alone, on the home of another brain. All six give exactly the four figures of the first run. So no brain of the 20 has to be grown again. `recipes.json` holds all eight recipes' answers on all 864 texts.

## 6. Cost
About 1.0 to 1.2 core-hours a brain (twins 0.6, never learned 0.4, groups under 0.1), **about 23 for twenty**. Luan is asked together with the result of part 2, not now.

## 7. Before it is frozen
1. The program, with tests, read by E or F. It takes its steps from reuse.py and refuses to start before part 2's verdict file says "go".
2. Practice of the one new arm, the near misses, on the eight practice brains' saved recipes (spent, under half a core-hour). This checks A's count with real neurons. If more than 2 of 8 near misses meet the bar, the text comes back to you.

## 8. Questions
1. **48 lessons for every brain, or the brain's own count from part 2?** I propose 48. The groups of part 2 stop at their own count, but one count for all arms and brains is easier to read, and near misses get a fair chance.
2. Is 16 of 20 right, the same as the signed test's "go"?
3. One pair of other recipes, or both pairs (a and b)? I propose one, because they differ by nothing that matters here.
