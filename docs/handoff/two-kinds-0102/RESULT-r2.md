# One new problem that needs two kinds of old answers: result r2, January 2, 2027

Practice on two used seeds (9900, 9901), throwaway brains, in the cloud, switched off. Never evidence for a plan row. Terms: `TEXT-r2.md`, fixed and read by reviewer F before the run. **Reviewer F recounted the rows and read this page: passed, with three small changes that are in r2. F did not run the practice again. A and B don't read it before January 5, 01:57Z.**
Count again: `python count.py.txt practice/`.

## The answer
**Passed: all three bars in both brains.** A brain that had solved a word rule (`gs.t0.p3.0`) and a memory problem (f64) learned "exactly one of those two says yes" from 32 lessons, each taught 25 times (800), and got all 128 new questions right. None of its older answers changed.

| Bar | 9900 | 9901 |
|---|---|---|
| 1. "Exactly one says yes", at most 2 of 128 wrong | **0** | **0** |
| 2. Older answers and drives, bit for bit (f64: 960 lessons + 32 never taught; word rule: 128 + 96), after the birth, after the teaching, after a restart; the group's 128 answers after the restart | all equal, 12 of 12 comparisons | all equal, 12 of 12 |
| 3. Shuffled answers, at least 32 of 128 wrong: both / only f64's / only the word rule's | 66 / 65 / 69 | 73 / 68 / 68 |

**What it shows:** answers of two different kinds, one from neurons with memory and one from plain neurons, can be used again in one new problem, and the problem needs both.
**What it doesn't show:** the brain didn't find or choose the two parts, they were given. The 36 neurons are new and their wiring was written by hand.
**A pass was likely beforehand** (TEXT-r2, part 1). **A table of the four pairs of answers, filled from the same lessons, also gets 0 of 128 wrong,** after 8 and 6 lessons: with four clean pairs there is little left to learn.

## Beside it, no bar
| Wrong of 128 | 9900 | 9901 |
|---|---|---|
| "Both say yes", same lessons, group beside the brain (always "no" gets 32 wrong) | 0 | 0 |
| The unshuffled group beside the brain, "exactly one" (the program's own check) | 0 | 0 |
| 36 neurons that hear ONE answer each: "exactly one" | 20 | 3 |
| The same: "both" | 0 | 0 |
| Counting program: "exactly one" and "both" | 0 and 0 | 0 and 0 |
| Weak rival, only 18 to 25 different neurons: 45 neurons with memory from words alone, 32 lessons, each taught 25 times | 58 | 64 |
| The same weak rival, 128 lessons, each taught 25 times (picked from the first 64) | 58 | 73 |
| Each part's own wrong answers, 32 lessons and 128 questions | 0 | 0 |

- **Hearing both answers in one neuron did better here (two seeds, and the thresholds differ too), but wasn't the only way.** With one answer each, the same 36 neurons still got 108 and 125 of 128 right on "exactly one". Probably because the reader hears them through the shared pool, which can mix them; nobody tested that. So this practice doesn't show that a neuron must hear two answers.
- **From words alone:** these 45 neurons did about as badly as guessing (64). It is one try of one source, never "new neurons can't". Two things made it harder than the text says: several word sets light the same input lines, so only 21 and 18 of 45 (9900) and 25 and 20 of 45 (9901) were different; and "pen", one of f64's two cues, shares its line with "dig", a word of the sentences.
- Wrong answers by case stand in the rows. The exam's were 0 in all four cases.

## What happened on the way
- **Returns:** one. In brain 9901 the step `words` was stopped by a 2-hour limit of my own on one command, after its 32-lesson row. It started again on a fresh copy of the finished home; the first 32-lesson row is kept (`stopped-two-9901.words.jsonl`) and the second one is equal to it. No step with a bar was stopped or repeated.
- **Cost:** about 4.7 core-hours, 4.0 without the stopped step (its use is estimated from the last look at it). The text said 2.3 and a stop at 3. This machine was two to four times slower than PR 372's; the coordinator allowed 5, and the change was written in the text before any result of the new problem was read. It changes only the cost stop, no bar. Git has that line first in the commit of 19:02Z, so its time (17:12Z) rests on this thread's word and the coordinator's message of 17:00Z.
- The two old problems were learned with the same answers and drives, bit for bit, as in PR 372's practice, also on 9901, where the order was new.
- Code: PR 379, 388e2c543. The word and sense files of the real perception weren't there: tier "stdlib", as the rows say.

## Owed, and limits
- Before a night may build such a group (reviewer E): `growth_loop._check_failed` still gives both parts the group's own text, and `relearn_reads` and `exam_texts` fail on it. No such group can get there today, because `grow_pairs` writes no build row.
- `sh.pose` of `two.xor` ends in a bare KeyError, not a named refusal; nothing is written.
- Not tried: relearning such a group after it is lost, and an accepted rule correction.
- At the join with PR 370: keep `MIXED_TERMS` written out, plus `two.xor`, without `i.S1C0.mixed` (reviewer F).
- No later problem can follow in such a brain (amendment (r)'s line). Kept to 2027-04-30.
