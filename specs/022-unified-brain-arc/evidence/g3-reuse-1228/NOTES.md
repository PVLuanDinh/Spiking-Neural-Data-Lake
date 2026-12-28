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

**2026-12-28 12:25Z, A (11:50Z) and B (11:49Z) recounted from the raw rows and agree: 4 of 4, none void.** Their limits, to be said with the result:
1. **A program without any history learns this problem too.** The counting program from zero (`rival_a` of practice.py, told the four words) has one answer left after 80, 52, 68 and 80 lessons on the same lesson orders, 0 of 224 wrong. The search over old answers names the pair after 12 to 16. That is the honest gain in lessons (A).
2. **A table does as well as the neurons, and sooner:** the search's own table of the two old answers is right on all 224 texts from 12 to 16 lessons on, the group needs 8 to 48. Shown is that grown neurons can carry reuse, not that they do it better (B).
3. **The never-learned brain can hardly win:** today's growth solved 0 of 30 problems of this size in G10's stage 1, and the hand-placed neurons that hear all four words (not a grown brain) miss the bar with 304 lessons. So it is compared with a way of growing known not to do it; 64 or 128 lessons would most likely show the same (A, B).
4. **Switching off tests A's and B's own readers, not the group:** in all 28 readings with neurons off, the group errs exactly as a plain "both" over the two answers it was handed (A).
5. **4 of 4 says little about the rate:** a true rate of one half gives it 1 time in 16; at 95% only "above 47%" (B).
6. 9923 first meets the bar at 16 lessons, misses it at 32 and holds it from 48 (B).

No test of its own is asked for. A and B: the 20-brain test of old answers comes first. A short addition on its seeds, written before its verdict is read, would cost about 23 core-hours instead of 70 to 100.

**2026-12-28 13:50Z, the near misses on the eight practice brains (ADDITION-r2.md, 7.2).** near_misses.py 235664052850, which E confirmed first, on tree 294fe16d; saved recipes, 48 lessons, spent seeds, never evidence. The whole print is in `NEAR-MISSES.txt`. Wrong of the 224 texts never taught, a table over the same answers in brackets:

| Brain | Right answers | Near misses | One near miss | Other recipes |
|---|---|---|---|---|
| 9000 | 0 (0) | 16 (18) | 6 (10) | 66 (56) |
| 9015 | 1 (1) | 20 (21) | 5 (6) | 54 (56) |
| 9030 | 0 (0) | 14 (14) | 5 (4) | 59 (38) |
| 9048 | 0 (0) | 13 (16) | 10 (10) | 65 (64) |
| 9063 | 0 (0) | 12 (24) | 7 (12) | 67 (56) |
| 9078 | 0 (0) | 18 (19) | 9 (10) | 66 (56) |
| 9544 | 1 (1) | 27 (17) | 11 (11) | 57 (56) |
| 9752 | 0 (0) | 17 (18) | 12 (8) | 71 (59) |

- **The right answers meet the bar in 8 of 8, the near misses in 0 of 8.** So nothing comes back to A and B. All 16 near misses are what they were meant to be (72 or 73 of 864 wrong by the right step).
- One near miss is enough to miss the bar (5 to 12 wrong, the bar is 4), but not by 20.
- The group mends part of a slightly wrong answer from the words in some brains (9063: 12 against the table's 24) and adds mistakes of its own in others (9544: 27 against 17). It never mended enough.
- After this run E's three changes went in: the saved file is tied to its brain, any brain but these eight is refused before part 2 says go, and an answer that is neither yes nor no is named. Brains 9048 and 9544 were run again with that version: the same figures.

**2026-12-28 14:00Z, dated note to ADDITION-r2.md (8a149754fff5): when Luan is asked, and when it starts.** From the coordinator, and in line with contest-plan-NOTES-1227.md, entries of 11:40Z and 13:06Z. This replaces "Luan is asked together with the result of part 2" (section 6).
- Luan is asked for the 23 core-hours once, by the coordinator, **before the 20 brains start** and in the same question as that test. Asking afterwards would show that it passed.
- **It starts, or is dropped, only after the contest is frozen or called off, or seven days after the 20 brains' result is written,** the same moment as a second block. Until then nobody tells this thread how part 2 ended, this thread doesn't ask or open 20-BRAINS-VERDICT, and nothing visible changes here in either case.
- Setting reuse.py's steps to the 20 brains, and the read by E or F, happen before the 20 brains start, whatever comes out. So that work gives nothing away either.

## 2026-12-28, 14:10Z: the addition's program is ready, tried on one spent brain
addition.py carries out ADDITION-r2.md on the 20 brains: the twins, the never-learned brain, the groups, section 3's verdict. F read it (five changes, all in). Tried on practice brain 9030, all four steps, 0.9 core-hours: TRY-9030.txt. This is a check that it runs, not evidence. The first start found that steps which start together wrote the same file; mended, with a test.

One line section 3 doesn't have: a twin with a saved answer that is neither yes nor no can't be handed over. The program names it and counts the brain as not shown, as section 3 does for the six recipes. A and B confirm or change that before the 20 brains start.

## 2026-12-28, 14:40Z: the same try on the 20 brains' own commit
Brain 9030 once more, on 0c1c04a97cf7 instead of our 294fe16d: all four steps give exactly the same rows, 1.1 core-hours. So the addition can run on the 20 brains' commit as it is, and the estimate of about 23 core-hours holds. F has confirmed addition.py 26cd41643fc5 and its tests. It needs Linux (a lock from `fcntl`), so the cloud. One step: `PYTHONPATH=TREE/src OLD_ANSWERS=FOLDER python addition.py SEED PART2S/2-SEED ROOT STEP READING`, where FOLDER holds practice.py and stage1.py, and TREE its built `_native` module. The first three steps may run side by side, `groups` comes last.

## 2026-12-28, 15:10Z: Luan's yes
On the card about the 20 brains Luan chose "Yes, with the follow-up" (15:09Z): this addition has its about 23 core-hours in advance. The timing of the 14:00Z note stays: it starts, or is dropped, only after the contest's freeze or the seven days.

## 2026-12-28, 15:15Z: a line for section 3 of ADDITION-r2.md, by A and B (both 14:08Z, before any of the 20 brains existed)
A brain in which a shuffled twin has a saved answer that is neither yes nor no counts as **not shown**. The report names it, apart from brains whose twin came too close, and gives the number of brains that failed for this reason alone. The twin is not grown again for it. The signed text itself stays as it is. addition.py prints that number now (new sha, F reads the four lines).
