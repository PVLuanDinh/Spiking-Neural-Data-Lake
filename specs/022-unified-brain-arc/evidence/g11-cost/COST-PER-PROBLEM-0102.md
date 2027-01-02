# What each remembered problem costs (G11), January 2, 2027

Goal (next-pieces-0102, section 3): less time and memory for each learned problem, without changing a row, an
answer or a refusal. Done when (26th rule minus 2nd) / 24 is at most 25 core-seconds and at most 55 % of what the
code before needs on the same machine, with a peak of at most 4 GB with 25 rules.

## How it was measured
- Practice seed 9968, settings of the finished 25-rule brain, `saved=True`, core `many_brains.v3`, one cloud machine.
  The same rule, gs.t25.p3.2, is the 2nd of a small brain and the 26th of the full one. Core-seconds of the process.
- The saved brain is refused when machine and code have both changed. So its own code (39c65be6b) opened and saved it
  here once; then the newer code opens it.
- One process opens the full brain once and forks a child for each run. Every run starts from the same memory; the
  files are put back after each. The new code goes into the child, function by function.
- Equal means: the digest of every actor's whole saved state, of the population, the outcome, and every kept answer.

## Where the time went (batch 36's head, 9f08b3442)
Of 1,322 core-seconds for the 26th rule, 552 went into questions asked with learning off. Each took 23 ms, of which
about 2 are the answer. The rest was undone at once: a second look at the percept, spikes sent back to the units, a
full copy of the return port with three entries for every row of the brain, and a fork of the pool.

## What changed
1. **Questions with learning off.** Many questions in a row share one copy, one fork and one rollback
   (`PosedActor.many_reads`), and a question stops at its answer (`_effect(held=True)`). At the end the reader's
   learner must be as it was, and each fork, once reset, as when it was made (`READ_LEARNED`; the input weights are
   looked at too, which `fingerprint` leaves out). Practice in pieces and reads with units left out keep one copy for
   each question; the latter are refused on a shared one.
2. **The undo of an episode** holds the return rows with activity only (`episode_copy`, `put_episode`). The saved
   state and its schema are as before.
3. **The digest of a trial's slice** keeps each part's text, packed, for its last two contents. The value, which goes
   into a commit's open row, is the same. Whether a part has changed is known by a hash in which the bound plan and
   projections count as a digest taken once for each object, as in `_g9_chat_digest` (one helper now, `_g9_slim`).
   The plan is 93 % of a problem's saved state. An edit of a plan in place is still found in a trial: the chat
   learner's states hold the same objects, and `_g9_chat_edited` reads those in full, also after a reopening. The digests are forgotten when a trial opens, so an
   edit between two trials is in the next one's (tests in test_trial_chat_once; A and B, January 2).
4. **A trial's copy** hands on the tuple of frozen units once it was compared, so what was timed on it holds.
5. **Smaller:** the binding's config is read once; the scope check asks each column once; the core writes a text's
   return marks at its last lesson only, as each lesson overwrote the marks of the one before.

posed_problem.py and grown_code.py are receipt files: a saved practice home refuses once, until it is opened with
`posed_code_crossing`. No pinned function, none of the five safety files and no saved schema changes.

## Figures
Core-seconds to learn gs.t25.p3.2, in the order of the runs. "End state" = the digests of every actor, the population and
the outcome equal the first row's. The kept answers were read after all but the last run, and are equal (c706aa47f792).

| code | 2nd rule | 26th rule | each problem between | share of before | peak, 26th | end state |
|---|---|---|---|---|---|---|
| batch 36, 9f08b3442 | 193.6 | 1,322.4 | 47.0 | - | 2,455 MB | - |
| changes 1, 2, 3 (text kept unpacked, plan hashed each time), config, core marks | 120.3 | 722.9 | 25.1 | 53.4 % | 2,357 MB | equal |
| + change 4 and the scope check | not run | 737.9 | 25.7 (with 120.3) | 54.7 % | 2,358 MB | equal |
| + text packed, plan hashed once | 117.2 | 768.7 | 27.1 | 57.7 % | 1,984 MB | equal |

**In its only run the last version missed both bars, 25 core-seconds and 55 %.** What A and B asked for afterwards (the
checks named in points 1 and 3) is in this build and not in any row. The last two rows do less work than the one before them, yet took longer: the
functions that they change fell, and the unchanged ones rose. One small job, run in a child of the same process after
the third row and again after the fourth, took 1.6 to 1.9 times as long the second time (one state to `marshal`: 31 ms,
then 51 ms). So the machine drifts by more than these savings. Only old and new code side by side can decide it.

**OWED, fixed before the run (B, January 2):** the built commit as a whole; order old, new, new, old, for the 2nd and the
26th rule; every run counts and the means decide; the small `marshal` job before each run; the kept answers read after
each; the bar stays 25 core-seconds and 55 %. If only 55 % is met, this page says so. If change 4 with the scope check
shows no gain in the stacks, it goes out (A). Until then: "The 26th rule took 723 to 769 core-seconds where it took
1,322, in the same end state. Whether the goal is met isn't shown."

A full check of 3,200 kept answers: 55.6 before, 8.8 to 10.6 after. A held question in a small brain: 23 ms before, 2 after.
In the small brain the lakes of old and new code have the same 51,242 rows, but for 8 `trial_digest_masked`; the saved states
that they digest differ in the two receipts (posed_problem.py, grown_code.py) and in nothing else.

## What it does not say
- One rule, one brain, one machine. Runs differ by 5 to 10 %, more than some of the single savings.
- Child processes had the new code put in by hand (`patch.py`); the small brain also ran it as a whole from its own
  tree. A whole growth of 25 rules with the new code was not run.
- 100 rules would be a straight line, not measured.

## What is left, by size
- `_bind_checked` hashes the whole factory, plan included, for every copy (57 core-seconds of the 26th rule). Left
  alone: reviewer D asked that a factory edited in place is checked again (2026-12-29).
- `_g9_chat_edited` (31): the full read that point 3 rests on.
- A plan kept packed in memory (PR 366's idea) would cut both, and memory.
