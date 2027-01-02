# Result of the counted run (r2, 2027-01-02)
Signed on r1 (2e18f32dbb0f) by B (15:04Z) and A (15:06Z), who both recounted every seed. r2 adds B's limit on the cue words and the two rulings.

**PASS. Grown alif units hold one word over 16 to 64 turns without noise, and growth picked them, for this problem.**

COUNT.md r3 1b70d63ffaed, run at commit aef2a959c (22cc181dc plus board line 312), 28 claimed seeds, 13:51Z to 15:00Z, one start, none stopped or failed, 4.62 core-hours. Nothing was read before `DONE`, and `read.py.txt` ran once: `READ.txt`. Rows: `counted/`.
Programs: run 58c3a202f190, start script 1fbf06aff11a, reader 0ce6c6197dc5. The check before the start on test seed 832000: equal to the look, row file defbb6274650.

| arm | solved of 28 | right, lessons' words / new words | alif against it |
|---|---|---|---|
| **alif (v2)** | **28** | **1.000 / 1.000** | |
| its shuffled twin, grown by the engine itself | 0 | 0.618 / 0.632 | p 3.7e-09 |
| its cut partner | 0 | 0.527 / 0.513 | p 3.7e-09 |
| no units | 0 | 0.528 / 0.536 | p 3.7e-09 |

1. alif at least 23 of 28 with a mean of at least 0.90 in both halves: **met** (28; 1.000 and 1.000). It made no mistake in 3,584 questions.
2. Twin at most 14 of 28: **met** (0; its best seed has 15 and 11 wrong of 64).
3. alif beats all three controls: **met.**

No seed passed its first exam (13 to 22 of 32 right). On every seed growth opened by that failure alone, drew one budget of 52, used one batch of nine, and alif passed the second exam with 32 of 32. The search took 10.8 to 13.6 million unit steps, the same for the twin.

*Counted after the read, decides nothing:* in all 252 alif units the word set holds exactly one of the two cue words. In the twin's units it is 48 of 252, 0.19, and picking sets at random gives 0.18.

## What it says, and what it doesn't
- It answers the sentence left open on December 29 ("nothing here shows that growth picked them"), for alif and for this problem.
- **Without noise.** The noise row is a look on used seeds, and with noise on alif's raised threshold only 9 of 48 solved it. Whoever adds such noise to the engine must measure alif again.
- A plain count over the 64 lessons names the cue words too, and a program that stores one word solves this problem. The search had found the cue on used seeds twice before.
- The search misses an odd number of three cues, which of two words came first, and the first of several cues. At "two, xor" alif solved 19 of 48.
- **All 28 seeds have the same two cue words** (jar and pen, input lines 14 and 19). The seeds change the lessons, the fillers and the brain, not the cue. So 28 of 28 says that growth finds this pair every time; it isn't a count over 28 different problems (B).
- Texts from rest, made-up sentences, one problem per brain. Nothing is turned on.

## What follows, by the signed texts
1. **alif v2 and `i.S1C0.mixed` stay, off, until 2027-06-30** (ruled by A and B). By 2027-03-31 this thread names the first use and its owner: a signed text that grows alif for a problem posed anyway, not another test of alif. Without a use by June 30, A and B decide, and Luan is asked
   before the units go, because they passed. The date doesn't move again without a use.
2. **The autapse and the dendritic kind go,** as their own pull request, by 2027-04-30 at the latest. They go for lack of a job beside alif, not on a null. Its text holds:
   - "Removed because the order fixed beforehand chose alif and they had no job of their own, not because they failed. On 'two, xor' both solve 48 of 48 where alif solves 19, with shuffled twins at 2 and 0."
   - At 480 lessons the gap on "two, xor" is 0.123 and 0.122, over the 0.10 that a job asks for; at 1,600, the signed rule, it is 0.083.
   - "If a problem that hangs on two cues is posed and alif fails it, the autapse or the dendritic kind may come back from this commit, by a new text." (B)
   - Only the memory entries of the two kinds go, and what nothing else uses. A saved brain that holds such units is refused by name, with the commit that opens it. The receipt files touched are listed. A and B see it before it goes anywhere.
   - Version 1 (`memory.alif.v1`, its twins, `memory.lif.v1`) goes along, or the text names who still needs it and until when, at the latest 2027-04-30 (A).
3. **The slow quarter goes** as the G5 thread's own pull request (its answer, 15:06Z: no other use, no objection): "not needed beside the units", never "failed", no feed made for slow neurons was tried, the last commit that holds it named.
4. The seeds of line 312 are spent.

## Running it again on later code
Joined with landing batch 37 (ce799f385), used seed 9901 gives the same rows in every arm: units, reader weights, answers, and which units fired at each question. One line of run.py.txt doesn't fit that code: since a31f36b45 the engine reads each question once, not twice,
so `fired = last[::2]` and the assert below it stop the program. The frozen program stays as it ran; whoever repeats the run on new code takes `fired = list(last)` there.
