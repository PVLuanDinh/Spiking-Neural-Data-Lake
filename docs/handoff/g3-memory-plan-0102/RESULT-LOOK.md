# Result of the look: units, the slow quarter, or both (r1, 2027-01-02, for A and B)
Plan r2 48a958e5fa20, signed. 48 used seeds 261746-261793, 11:10Z to 11:33Z, 48 of 48 rows, none failed or repeated, 1.51 core-hours, read once (`look-READ.txt`). No brain was taught and nothing in the engine changed.

## The reader's words, and why one of them must not stand
The reader says: the dendritic kind stays; alif and the autapse stay for "first counts"; the quarter goes once the kind has passed the counted run; the counted run opens on 28 seeds.

**"The dendritic kind stays" rests on a mistake of mine.** The plan promises noise "on every unit". A dendritic unit has two parts, and `look.py` gave the noise to the soma only, not to the part that holds the memory.
The other two kinds got it where their memory is. `look.py check` compares the neurons without noise, so it couldn't see this. I looked because the gap was so clean (48 of 48 against 0 and 0).

**After the read, not part of it** (`after.py.txt`, the first 8 of the same seeds, 1,600 lessons, seeds solved, about 0.06 core-hours):
| far, noise | solved of 8 |
|---|---|
| dendritic, as in the look | 8 |
| dendritic, noise in both parts | **1** |
| dendritic, both parts, each word drives twice the threshold | 8 |
| autapse, words and its own link twice the threshold | 8 |
| alif, words twice the threshold | 0 |

**The cause is the same for the autapse and the dendritic kind: no margin.** The search gives each word weight 1.0 on a threshold of 1.0, and the autapse feeds itself 1.0. Any noise then decides half of the time. Twice the drive cures both, here. For alif it doesn't.
So by the plan's own words no kind passed "far, noise" in the units as they are built today, and I propose that **the kind is not decided**.

## What stands
Share wrong after 1,600 lessons, lessons' words / new words, and seeds solved of 48; today's pool:
| | MIXED and NEW WORDS | two, xor | first counts |
|---|---|---|---|
| no units | 0.387 / 0.438, 0 | 0.470 / 0.484, 0 | 0.407 / 0.425, 0 |
| alif | **0.000 / 0.000, 48** | 0.055 / 0.102, 24 | 0.005 / 0.039, 46 |
| autapse | **0.000 / 0.000, 48** | 0.000 / 0.000, 48 | 0.004 / 0.021, 47 |
| dendritic | **0.000 / 0.001, 48** | 0.000 / 0.000, 48 | 0.267 / 0.286, 3 |
| alif, answers shuffled | 1 solved | 0 | 0 |
| autapse, answers shuffled | **33 solved** | 4 | 3 |
| dendritic, answers shuffled | 3 solved | 0 | 2 |
| cut partners | 0 solved | 0 | 0 |

1. **Every kind holds a word over mixed lengths and with new words, heard through the pool as the engine hears it.** The pool alone never solved a seed.
2. **The quarter adds nothing to the units, whichever kind is kept:** on MIXED and NEW WORDS units and quarter are wrong in 0.000 to 0.002, as the units alone. On the other two problems its largest gain is 0.096
   (dendritic, "first counts", and that is no pass); for alif and the autapse it is under 0.01. So it has no job for any kind. I worked out the other two kinds after the read. This needs no noise
   row, so my mistake doesn't touch it. By the plan: **not needed beside the units**, and it goes only after a kept kind has passed the counted run. No feed made for slow neurons was tried. The last commit that holds it is named when it goes.
3. **On MIXED the answers pick alif and dendritic units, not the autapse.** A shuffled autapse solves 33 of 48, over the limit of 24. On "two, xor" its twin solves 4.

These seeds are used and the look is offline. It proves nothing about grown units; the counted run does that.

## Proposal: one second look, then the counted run (A and B decide; nothing has started)
- **One change:** in `memory_batch` every word drives a unit to twice its threshold, and the autapse's own link too. The engine's code changes only if this look supports it.
- **The same program, four problems, rules and order,** with noise in both dendritic parts and a check that every part of every kind gets it. 48 other used seeds: 9354-9378 and 9568-9590 (spent by the practice of December 29). About 1.5 core-hours, stop at 3.
- **Two lines of the plan change.** The counted run uses the first of MIXED and "two, xor" on which the kept kind solves at least 44 and its shuffled twin at most 18. The seeds follow from both counts at the lessons that the run uses, as you both asked.
- The simpler way: keep the units as they are, drop the noise row, and take alif by the fixed order. I don't recommend it. Real activity is never free of noise, and the repair is one number.
