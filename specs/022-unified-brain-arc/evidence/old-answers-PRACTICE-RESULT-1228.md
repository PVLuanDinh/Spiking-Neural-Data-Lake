# Old answers as new words: the practice on eight brains

2026-12-27 to 2026-12-28, last step 11:30Z, read once, all eight together, at 11:31Z. **Exploratory: spent seeds, never evidence.**
Plan r2 (sha da95221e43a9), signed by A and B before any brain ran. Bar: 7 of 8 brains win in both parts.

**The practice passed: 8 of 8 brains win in part 1, 7 of 8 in part 2.** By the plan, the test on 20 fresh brains comes next.

**What part 2 shows is fewer lessons, nothing else.** A counting program that starts from zero also gets all 224 texts right in all eight
brains. It needs a median of 62 lessons, the old answers 34.

## What was tried
A brain grows neurons for two problems. Then it gets a new problem that is made of those two. A new group of 36 neurons hears the
old neurons' answers instead of the raw words. Each brain is asked 224 texts it was not taught: 128 exam texts and 96 held-out texts.

## Part 1: exactly one of two hidden steps, 128 lessons
| Brain | New group, wrong (exam, held-out) | Today's way, wrong of 224 | Missing lessons written in, wrong of 224 | |
|---|---|---|---|---|
| 9000 | **0, 0** | 56 | 69 | win |
| 9015 | **0, 1** | 86 | 78 | win |
| 9030 | **0, 0** | 77 | 83 | win |
| 9048 | **0, 0** | 88 | 71 | win |
| 9063 | **0, 0** | 81 | 69 | win |
| 9078 | **0, 0** | 81 | 72 | win |
| 9544 | **1, 0** | 93 | 56 | win |
| 9752 | **0, 0** | 78 | 94 | win |

## Part 2: both of two old problems, only the lessons that were needed
| Brain | New group, wrong (exam, held-out) | Today's way, wrong of 224 | Missing lessons written in, wrong of 224 | Lessons with old answers | Lessons of a counting program from zero | |
|---|---|---|---|---|---|---|
| 9000 | **0, 0** | 61 | 29 | 36 | 52 | win |
| 9015 | **1, 0** | 57 | 69 | 40 | 52 | win |
| 9030 | **1, 0** | 85 | 45 | 16 | 52 | win |
| 9048 | **0, 0** | 66 | 39 | 72 | 72 | loss: a tie in lessons |
| 9063 | **0, 0** | 43 | 42 | 32 | 64 | win |
| 9078 | **0, 0** | 56 | 34 | 44 | 76 | win |
| 9544 | **0, 1** | 81 | 52 | 20 | 64 | win |
| 9752 | **2, 0** | 55 | 53 | 24 | 60 | win |

- The new groups were wrong on 2 of 1792 texts in part 1 and on 5 of 1792 in part 2.
- "Solved" here means all 96 held-out texts right: 7 of 8 in each part (not 9015 in part 1, not 9544 in part 2: one text each).
  The exam passed in all 16. No brain was lost before its group was taught.
- Today's way was wrong on 56 to 93 of 224 in part 1 and 43 to 85 in part 2. In part 2 it grew to its limit of 135 neurons in every
  brain and never passed. Always giving the commoner answer is wrong on 56.
- Median lessons in part 2: 34 with old answers, 62 for the counting program from zero.
- The old recipes stayed: every group left the old problems' answers as they were.
- The old recipes themselves, eight for each brain: 53 of 64 have no mistake on 864 texts, the worst has 3.
- One right step taken off the shelf: a wrong pair was left in 3 of 8 brains, and the exam refused all three.
- Checks that must fail, brains 9000 and 9015: shuffled lessons 58 to 123 wrong of 224, connections cut 60 to 123.

## What it does not show
- **A counting program finds which old answers belong together. The neurons don't.** That program's own table is wrong on 0 or 1
  text. The new group carries what the program found; it does not beat it. The counting program from zero is also right on all 224 texts
  in all eight brains, only later. So the gain over a program is fewer lessons, not better answers.
- How often a fresh brain fails at its first two problems. These seeds were known to grow their first one.
- Anything but short made-up sentences of five changing words, two old problems and one new one.

## What went otherwise than planned
- The loss, 9048: the old answers needed 72 lessons, the counting program 72 too. A tie counts as a loss. Its group made no mistake.
- 9030: two steps (part 1 today's way, part 2 today's way) were killed at 03:41Z for lack of memory, because my tests ran beside them.
  They started again from fresh copies. No result had been written. Nothing else ran twice.
- Side by side instead of one after the other: three steps of 9000 and the last step of 9063, each on its own copy.
- Early looks: at 03:29Z I saw one recipe line each of 9015 and 9030 (0 and 1 of 864 wrong). At 08:15Z the G4 thread read the
  growing step of 12 of the 16 parts. The thread of 9078 saw some of its own recipe scores. As far as the threads reported, nobody saw a
  group's result of the seven later brains, and nothing was changed. (9000 was read first, openly, to know the cost.)
- The first brain ran with practice.py 03b027a39547, the other seven with 58702827573a. I did not keep the older file, so I can't show
  the difference line by line. The two steps that count without neurons give the same result with both, checked today on 9000.
  Reviewer A found a compiled copy of the older source from Dec 27, 19:29Z: all 113 functions are the same as today's, only the line `GO` differs, which
  then named brain 9000 alone (kept here as practice-as-compiled-1227-1929Z.cpython-312.pyc; it doesn't carry its source's sha).
  9000 counts: without it part 2 would be 6 of 7. A and B accept it (11:41Z, 11:38Z) and confirm the result from their own recounts.
- 9000, 9015, 9030 and 9063 ran in one cloud machine, the other four in one each of their own threads. All on tree 376af03f45bb, all without the
  trained eyes and ears (113 of 113 starts say `tier=stdlib`). My tests slowed my three brains until 06:57Z: time only.
- 9030 places neurons on seeds 9040 to 9044, which an earlier practice had used.

## Cost
67.8 core-hours, 59.4 of them for the seven brains after the first. The question to Luan had said about 55. One brain: 6.4 to 10.2, mean 8.5.
Twenty brains would be about 169 core-hours, and the same again if a part ends between 11 and 15 wins. That needs Luan's own yes.

Files: all-eight-reading.txt (the program's own table, sha b1e323d40e2e), all-eight-steps.tar.gz (every step's result and cost, sha e663c4780850).
