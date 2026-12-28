# G10: a second set of word places, or a stop (r1, 2026-12-28, for A and B)
Owed by `g10-listening-rule-DRAFT-1226.md`, section 5 point 1: `column.v2` keeps choosing the same set of word places, so a problem that needs two sets could get only one of them. Due 2027-01-31, and before any live use. Text only, nothing built.

## 1. In short
**I propose a stop, not a second set.** After the first growth of 99 units has failed its four exams, ask whether the word places those units hear explain the taught labels. If they don't, the problem ends by name and takes no more units. A rule that looks for the second set was tried on paper and does not find it from 128 taught texts.

## 2. What was looked at (exploratory, offline)
`look.py`, shared folder `g10/second-set-1228`. The taught texts of four exposed seeds (9000, 9015, 9030, 9048), 128 each, with **labels made up here**. No brain, no reader, no exam or held-out text. "On what is left": the label minus its mean for each word combination of the sets already heard; the next batch is scored on that.

| Label | First 99 units hear | Next batches, today's rule | Next batch, on what is left | Second pair found by that batch |
|---|---|---|---|---|
| 1 xor 3 (today's kind) | the pair, 4 of 4 | the same pair | nothing is left, 4 of 4 | none needed |
| (1 xor 3) or (4 and 5) | the pair only, 4 of 4 | the same pair | 4, 4, 4, 145 | 0 of 4 |
| (1 xor 3) or (4 xor 5) | the pair, 4 of 4; once also 145 | the same pair | 134, 145, 1345, 145 | 0 of 4 |
| (1 xor 3) and (4 xor 5) | mixed | mostly the same pair | 45, 1345, 45, 45 | **3 of 4** |
| (1 xor 3) xor (4 and 5) | mixed | the same or mixed | 134, 1345, 15, 145 | 0 of 4 |
| 1 xor 3 xor 4 xor 5 | mixed | mixed | 134, 15, 13, 134 | 0 of 4 |

- **The worry is real.** In both "or" labels today's rule would add the same pair for ever.
- **The second set is not found:** 3 of 20. With 128 texts, larger sets fit what is left by chance.
- **The question "is anything left?" separates them all:** nothing left on 4 of 4 of today's kind, something left on 20 of 20 of the others. There is no noise in these labels.

## 3. The rule (`one-set.v1`, a setting of its own, off by default)
1. Only with `exam.v2`, `column.v2` or its twins, and `floor99.v1`.
2. When the four exams at 99 units have failed, take the set of word places most of the eleven batches hear (on a tie the smaller, then the first). Group the taught texts by their words at those places.
3. **If any group holds two different labels, the problem ends: "one set of word places does not explain what was taught".** Its units stay as any failed growth's do. No further draw.
4. Otherwise growth goes on in nines up to 135, as today.
5. It reads taught texts and labels only.

**On today's families it changes nothing:** the right set explains every label, so step 3 is never met there. A run where it is met is reported by name.

## 4. Limits
1. **Noise.** One wrong label among the taught texts meets step 3 and stops a good problem. So it is for noiseless families only. For anything live a noise allowance is needed first, and it is not proposed here.
2. A set with nearly as many combinations as texts explains everything by heart. Step 2 takes the most heard set, and in the look that was never a large one on "or" labels, but it can be on mixed ones. Then growth simply goes on to 135 as today.
3. It says that one set is not enough. It does not solve the problem.
4. The labels and seeds of section 2 were chosen here and seen before this text.

## 5. Live use
`column.v2` stays limited to `gs.` problems in throwaway homes. This stop does not change that, because of limit 1.

## 6. Questions for A and B
- Is a stop enough for the row review on 2027-01-31, with the second set named as unsolved?
- Growth's thread owns the loop. If you agree, it reads this before anything is built. The build waits for the held result, like all code on top of it.
