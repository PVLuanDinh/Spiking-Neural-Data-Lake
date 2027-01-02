# The counted run: does a brain grow the memory neurons that it needs? (r3, 2027-01-02)
r1 (67097443f54b) signed by B (12:58Z) and A (12:59Z) with the sentences that the outcome table now holds. r3 changes only the seeds, and the few lines of the programs that they need.
Opened by RESULT-SECOND.md (signed by A and B). Nothing has run on a fresh seed, and no seed is claimed. Terms of PLAN-MEMORY.md section 4, with one kind, alif.

## What runs
- **Problem:** `i.S1C0.mixed` (MIXED and NEW WORDS). One cue word, 16 to 64 of 24 filler words, a question. No noise.
- **Per seed, in one whole Brain in a throwaway home:** 480 lessons without units, then the exam: 32 texts of its own. A failed exam opens growth. Then one batch of nine units, the reader starts over, and the next 480 lessons.
- **Four arms on each seed,** all from that same Brain: `memory.alif.v2`; `memory.alif.shuffled.v2`, its shuffled twin, grown through the engine's own path; `memory.lif.v2`, its cut partner at the same drive; no units.
- **Judged, learning off:** 64 questions with the lessons' filler words and 64 that also hold 12 new ones. Solved = at most 6 of 64 wrong in both halves.

## Pass mark (28 seeds)
1. alif solves at least 23 of 28, and its mean is at least 0.90 in both halves.
2. Its shuffled twin solves at most 14 of 28.
3. alif beats the twin, the partner and no units: exact one-sided sign test on solved seeds, p below 0.05 each, all three needed.

| Outcome | What is said and done |
|---|---|
| all three hold | "Grown alif units hold one word over 16 to 64 turns without noise, and growth picked them, for this problem." The slow quarter, the autapse and the dendritic kind go, by 2027-04-30 at the latest, with the lines that RESULT-SECOND.md keeps for them |
| alif beats all three controls, but solves under 23 or has a mean under 0.90 | Not a null. A and B decide on alif by 2027-04-30 |
| alif isn't better than its partner or no units | A null. Alif goes off every path at once with its NULL-RECORD line, and its code is deleted only as P8 in docs/POLICIES.md says (one re-test about ten times larger first) |
| only the twin spoils it | "It holds a word; nothing shows that the answers picked it." If alif still beats the twin, that is said beside it, with both counts. A and B decide on alif by 2027-04-30 |

**If alif doesn't pass, nothing goes on this text but alif.** Any case that no row names goes to A and B. The reader prints "the kind goes" for rows 2 and 3; this table's words hold over that line. A and B decide on the other kinds and the quarter by 2027-04-30.

A seed that passes its first exam grew nothing. It counts the same for every arm and is named. If many do, the result says that the problem needs no memory unit, which isn't a verdict on alif. Chances: if alif truly solves 95% of seeds, 1's count holds with 0.998 (0.945 at 90%, 0.765 at 85%). If the twin truly solves 30%, it stays at 14 or under with 0.992 (0.57 at 50%).
In the second look alif solved 48 of 48 at 480 lessons and the twin 0.

## Growth gate, budget and tries (B's point 3), the same for every seed and printed per seed
- **Gate:** a failed exam, and nothing else. The exam is passed only with 32 of 32. The engine's own diagnosis is off (`diagnosis=False`), as on December 29.
- **Budget:** 52 units, drawn once. One batch of nine is used, then the run stops growth by itself. So 43 units stay unused, and no seed gets a second batch.
- **Tries:** two exams, one before and one after growth. The search is over every set of one to three of the 30 words in the first 64 lessons, 4,525 sets, each run over those 64 lessons (11.5 to 12.7 million unit steps on the trial seeds).
  The twin searches the same sets with the answers shuffled. The nine best are kept.
- So a pass says that the engine, on its own failure, searches and grows the right units. That this search finds the cue word was already seen twice on used seeds.

## Checked before the freeze, on used seeds 9900, 9901 and 832000 (`equal.py.txt`; 832000 lies in the new block and is a test-only number)
- In a whole Brain, all three grown arms have the same nine units as look2nd, the same units fire at each of the 128 questions, and the 128 answers are the same. No units: the same answers after the first and after the second 480 lessons.
- The built cells fire as look2nd's at 1.1 on every turn of 16 texts per arm.
- The twin grown in a copy of the Brain equals a twin grown in a Brain from nothing: units, reader weights and answers (9900 and 832000).
- The whole program run twice on 9900 and 9901 gives the same rows to the bit, times aside.
- The reader passes 11 planted cases. The start script was tried with a stand-in program: a seed stopped from outside, a seed that failed, a tree that isn't clean, no claim.

## Said with any result
- It holds **one word over 16 to 64 turns without noise.** The noise row is a look on used seeds, and with noise on alif's raised threshold only 9 of 48 solved it. Whoever adds such noise to the engine must measure alif again.
- A plain count over the 64 lessons names the cue words too, and a program that stores one word solves this problem.
- The search misses an odd number of three cues, which of two words came first, and the first of several cues. At "two, xor" alif solved 19 of 48.
- Texts from rest, made-up sentences. Nothing live: a pass turns nothing on. `memory.alif.v1`, the unit of December 29, stays beside v2 and can be rebuilt.

## Cost and order
- **Cost: about 4.3 core-hours** (546 and 553 CPU seconds a seed on 9901 and 9900, 28 seeds), about 1.2 hours on four cores. Nothing new starts once 7.5 are used, so it ends below 9.
- **Seeds, not claimed: the last 28 of G3's 547 clean numbers in the growth tests' block 832000-879999** (seed-lists-1228.txt, board lines 281 and 283), every 64th number, from 870528 to 872576; the list stands in run.py.txt. G10's share (872640 on) isn't touched.
  - *Why not 9000-9999:* the first proposal (9630-9644, 9665-9677) is held by the 20-brain test. 9854-9899 lies between G10's exam claim, which can reach 9868, and the practice seeds 9900-9907. No other clean 28 are left there.
  - *Reach, measured on 9901* (every random stream of the process was watched from birth to the last answer, and the answers stayed the same): one brain draws from its own number and from 1, 2, 7 and 10 to 13 more, never further. Neurons are placed with its own number
    alone, because there is one batch. So each brain stays inside its 64 numbers, and nothing overlaps in either direction.
  - *The engine on main refuses this block until PR 306 lands, which waits for the growth run.* `open_block` in run.py.txt opens it for its own process only, at PR 306's three places (`seed_block`, `make_admission`, `pose_taught`), copied from its head a67457523. Nothing in `src/` changes.
  - *The block's conditions:* one seed per brain; one batch, so never near 64; test brains in throwaway homes only. Its owner ("Build the G3 growth runners") agreed at 13:15Z and keeps the first 519.
  - *Searched again today,* each number with its next 63: all 575 branch heads and 4,145 text files of the shared folder written since December 28 (the sealed 20-brain folders left closed). Only the block's own lists and its first search name them.
- **Order:** E (12:53Z) and F (12:43Z) have confirmed the source at 4e9f959f9; A and B sign this; the coordinator gets cost and seeds; the keeper claims; a commit adds only `CLAIMED`; then `run.sh.txt` starts. Start by 2027-02-15, read by 2027-03-15, last day 2027-04-30.
- **Stops:** as on December 29. Stopped from outside = again from nothing, and the rows it had must come out the same. Failed by the program's own error = not started again, to A and B without scores. Nothing is read before `DONE`, and it is read once.

## Pins
run 58c3a202f190, start script 1fbf06aff11a, reader 0ce6c6197dc5, equal 3944da66816e. `run.sh.txt` needs PY = the Python to use. run.py.txt takes its Brain, pose and copies from docs/handoff/g3-memory-units-1228/run.py.txt and refuses another sha of it. Source 4e9f959f9 (main f9fccb6de plus PR 370).
If source under `src/` changes before the start, `equal.py.txt` runs again on the new commit first.
