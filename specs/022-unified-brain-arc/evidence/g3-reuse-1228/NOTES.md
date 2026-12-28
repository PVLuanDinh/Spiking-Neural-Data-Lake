# Dated notes to DESIGN-r2.md (sha 0505a2047083, signed, not edited)

**2026-12-28 08:45Z, before any result on A+B was read.**
- The never-learned brain at 128 lessons is planned and not run, and at 64 lessons it runs only if the 18 core-hours allow it. The coordinator keeps the practice at the signed 18. `judge` uses neither.
- So the report may say "not learned with 48 lessons" of that brain. It may not say "not learned within 128 lessons", nor how many times faster the reuse brain is.
- The four brains were started twice. The first start (f81ab539) was stopped at 3.5 core-hours, during the second to fourth problem, because a safety check took about 80% of the learning time. The second start runs on 294fe16d, which adds PR 256's faster form of that check. No A+B step had run. The first problem's rows of three seeds were compared and are equal. The 3.5 core-hours count.

**2026-12-28 11:45Z, the reading, with every step the judge uses there.** `reuse.py --read` (a01b34981ab7) on the four brains; the whole print is in `VERDICT.txt`. Practice on spent seeds: not evidence for G3.

**4 of 4 brains reuse what they learned.** Wrong answers of the 224 texts never taught, after 48 lessons on "A and B":

| Seed | Reuse | Never learned | Shuffled twin | Other history (C, D) | 304 lessons on A+B itself, no history | Search names A and B at | Reuse meets the bar from |
|---|---|---|---|---|---|---|---|
| 9923 | 0 | 60 | 63 | 70 | 49 | 12 | 48 |
| 9938 | 0 | 66 | 69 | 78 | 48 | 12 | 8 |
| 9953 | 0 | 49 | 55 | 64 | 56 | 16 | 32 |
| 9983 | 0 | 36 | 61 | 66 | 41 | 12 | 8 |

Always giving the commoner answer gets 56 wrong. With A and B's neurons switched off the reuse brain gets 59 to 86 wrong, with as many of C and D's off it gets 0 wrong. Own-units check: each problem gets 47 to 114 more wrong with its own neurons off, so no brain is void. Every twin has its partner's number of neurons, and no batch was lost. The old problems' answers did not change.

What it does not show:
- **Not "faster", only "not learned with 48 lessons"**: the never-learned brain did not run at 64 or 128. Seed 9983's was still the best of the four (36 wrong).
- **What the brain chooses:** the search names the pair from the brain's own four old problems, after 12 to 16 lessons. That the group then hears those two answers is how the engine is built, so the 0 wrong with C and D off holds by construction.
- Beating the twin and the other history shows that the content of the old answers matters, not that the brain chooses well.
- One kind of combination (both), one family of texts, four problems to choose from, positions used before.
- 9923 needs 48 lessons to stay at the bar: it had 4 wrong at 32 lessons, 3 of them kept questions.

**Cost:** 17.1 core-hours, 3.5 of them in the stopped first start: 3.4 a brain without the never-learned brains at 64 and 128, about 4.9 with them (those two are an estimate). Twenty brains: about 70 or about 100 core-hours. More unused problems, as A asked for a counted test, come on top.

Correction to the first note: the first problem's rows were compared for all four seeds, the second's for 9923 and 9953. All are equal.
