# G10: at most two sets of word places, else a stop (r3, 2026-12-28; SIGNED AS TEXT by A and B, with (a) of section 5)
Owed by `g10-listening-rule-DRAFT-1226.md`, section 5 point 1: `column.v2` keeps choosing the same set of word places, so a problem that needs two sets could get only one of them. Due 2027-01-31, and before any live use. Text only, nothing built.

**r1 proposed only a stop, because its own search did not find the second set. That reason was wrong.** The search averaged what the first set left over, and there large sets win by chance. A found a search that works when the first batches agree, B one that needs no batches at all. r2 takes B's, with a stop behind it.

## 1. In short
When the first 99 units have failed their four exams, a search looks at the taught labels once: is one set of word places enough, are two, or neither? Two small sets: the second one gets units too. Neither, or a tie: the problem ends by name. **It is for labels without a single error** (section 3).

## 2. The search
- **A set explains a text** if all taught texts with the same words at its places have one label.
- **A pair explains the texts** if every text the first set leaves over is explained by the second, asked about those texts only.
- **Its size** is the number of word combinations: the words per place multiplied, for both sets added. The pair with the smallest size wins. One set that explains everything counts as a pair with nothing in second place.
- **At most 64 combinations together,** half the 128 taught texts. More, or a tie for the smallest: stop.
- It reads taught texts and labels only: no exam text, no wrong answer, no held-out text.

## 3. What was looked at (exploratory, offline, labels made up)
Written anew by this thread: `pairs.py`, shared folder `g10/second-set-1228`. Taught texts of the four exposed seeds 9000, 9015, 9030, 9048, and 40 random worlds of the same shape (2, 2, 6, 6, 6 words, 128 of 864 texts). No brain and no reader.

| Label | Right answer | Four seeds | Random worlds | Combinations |
|---|---|---|---|---|
| 1 xor 3 (today's kind) | 13 alone | 4 of 4 | 40 of 40 | 12 |
| (1 xor 3) or (4 and 5) | 13 and 45 | 4 of 4 | 40 of 40 | 48 |
| (1 xor 3) or (4 xor 5) | 13 and 45 | 4 of 4 | 40 of 40 | 48 |
| (1 xor 3) and (4 xor 5) | 13 and 45 | 4 of 4 | 40 of 40 | 48 |
| (1 xor 3) xor (4 and 5) | stop | 4 of 4 | 40 of 40 | 84 and more |
| 1 xor 3 xor 4 xor 5 | stop | 4 of 4 | 40 of 40 | 84 and more |
| shuffled labels, 40 draws | stop | 40 of 40 | - | 168 and more |

- B's own code gave 178 of 180 random worlds for the three middle rows (two ties), and at least 150 combinations for 100 shuffles.
- **The first batches are not used,** so mixed ones do no harm. A's search starts from them, and B saw it name a wrong set after 134.
- **NEW, a warning: one wrong label is enough to mislead it.** With 1 xor 3 and one of the 128 labels flipped, it named a second set that isn't there in 28 of 40 draws, and stopped in 12. With 13 flipped it stopped in 40 of 40. So a little noise is worse than a lot.

## 4. The rule (`two-sets.v1`, a setting of its own, off by default)
1. Only with `exam.v2`, `column.v2` or its twins, and `floor99.v1`. Only `gs.` problems, in throwaway homes.
2. The search runs once, after the four exams at 99 units have failed.
3. **One set explains everything:** growth goes on as today, up to 135. This is every problem of today's families, so nothing changes for them.
4. **Two sets, at most 64 combinations, no tie:** the next units hear the set that fewer of the 99 heard. Units are built as in `column.v2`, on that set alone.
5. **Otherwise it stops:** "two sets of word places do not explain what was taught". No further draw; the units stay as any failed growth's do.
6. The twin with shuffled labels: its search is run and recorded only, and never stops it. Its budget follows today's rule, or its partner's units where a run fixes them. Otherwise it would always end at 99 and lose for having fewer units (A).
7. The record names both sets, their size and any tie. It says "the taught labels fit two sets", not "the problem needs two sets": one wrong label can make that false (A).
8. Every stop of this rule counts as "not solved" in every result. It is never left out as "not asked" (A).

## 5. A limit of units that A and B must settle
**135 units are too few for two sets.** After 99, 36 are left. The second pair of section 3 has 36 combinations, so each would get at most one unit, where the planted run needed 72 useful units for a pair with 12. Two ways:
- **(a), signed by A and B:** point 4 is not built until a budget for it is signed. Owner: this thread, until 2027-02-28; then there is a signed budget or point 4 goes. Until then the outcome of point 4 is a stop too, with its own name: "the taught labels fit two sets, no units for the second". The search then costs nothing and tells which problems would need it.
- (b) A second first growth of its own size. That size has never been measured, and it needs a run and core-hours the owner has not allowed.

## 6. Limits
1. **Noiseless labels only** (section 3). For anything live a noise allowance comes first. `column.v2` stays barred from live use.
2. **Finding is not solving.** The taught texts of the four seeds hold only 22 to 25 of the 36 word pairs at places 4 and 5. Units for the others can't be grown from them.
3. **The search is done by a program, not by neurons.** Every report about it says so.
4. It searches the form these labels are made from: one or two small sets of word places. It is not discovery in general.
5. Its cost grows with the square of the number of sets: 31 x 31 for five words, 255 x 255 for eight.
6. Labels, seeds and the bound of 64 were chosen with these results in view. No problem of today's families needs two sets, so no run of ours can test point 4 yet.

## 7. When it is built
**Not now (B).** No problem of today's families needs two sets, so with (a) it could never act in a run of ours. It is built with the first family that needs two sets, or before any live use of `column.v2`, whichever comes first, and not before the held result is released. Until then `pairs.py` is run by hand on the taught labels of any problem that failed at its first 99 units, and its answer is written beside the result. Growth's thread reads this text for information. This settles what was owed for the row review of 2027-01-31.
