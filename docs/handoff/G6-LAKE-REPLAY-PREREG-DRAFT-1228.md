# Lake replay against ring replay: does a night bring back an old lesson? (DRAFT, being reworked 2026-12-28; NOT to be frozen as it stands: see the last section)

r2 folds reviewer B's three changes to r1 and reviewer A's line on an underpowered miss, puts in the practice's seed
count, and names the judging code. r3 folds reviewer B's read of r2: a tighter excuse for a noisy miss, what the
bad-nights rule does at 16 seeds, and what follows INCONCLUSIVE.

r1 folds reviewer A's five changes to r0: a night draws 16 inputs, not all 56; every bar holds against no night
too; the cost rule is a dated change to the row; equal differences have a rule; the practice prints no direction.

Row: docs/handoff/G6-REPLAY-RING-BOUND-ROW-1221.md, step 2, form (c) with (b) as its sampling rule. The sampler
is built (`g6_mask_binding.lake_night` and `lake_bout`, 1a585f4cc), exploratory, and wired to no brain. This
text is the sampling rule's own prereg. It asks nothing about the live brain, where automatic replay is retired.

## Question

A lesson was taught first, never contradicted, and has left the 64-entry ring. Does a replay night drawn from
the lake bring it back where the same night drawn from the ring does not, without costing the newest lesson and
without bringing back a corrected answer?

## Fixture (text lines through `learn_turn`, so keys, authority and corrections are the learner's own)

The learner is `taught_problems.canonical_incumbent(seed)`, 52 inputs, in memory, in a throwaway home. Lines are
four words drawn from one fixed list, distinct across all sets, from `random.Random(f"g6.lake:{seed}")`. Each
phase is 8 passes in a shuffled order. The phases, in order:

| set | lines | label | role |
|---|---|---|---|
| D | 16 | `responses[0]` | the old lesson, never contradicted |
| S, first answer | 8 | `responses[3]` | taught here, corrected later |
| B | 16 | `responses[1]` | a middle lesson |
| S, corrected | 8 | `responses[2]` | the same 8 lines, new answer |
| C | 16 | `responses[4]` | the newest lesson; its 128 turns fill the ring |

The lake is the list of these turns in order, in `r2_events`' shape. `ring_census` must say D is not covered and
C is, or the seed is refused before any night.

What is known, on the reds seed 12031 only, with no night run (three sets instead of four, 8 or 16 lines, 4 or
16 passes): each lesson is learned in full, and the older lessons then read 0 or 1 line right. So D starts near
zero and has room to return. This is a harsh fixture: one lesson at a time, nothing interleaved.

## Arms, each on its own copy of the taught learner

- `none`: no night.
- `ring`: 7 bouts of the staged runner, 128 NREM, 64 REM, 128 NREM, bout seeds `seed*100 + 1..7`.
- `lake`: the same 7 bouts and seeds, each over `lake_night(events, bout seed, size=16)`. The lake holds 56 inputs
  with a current answer, under 4 labels, so each bout draws 4 per label. (At r0's 64 every plan held all 56 and
  the sampling rule was not tested.)
- `lake_uniform`, reported only: the same, with each bout's 16 drawn from all 56 without the task rule.
- `twin`: `ring` again with bout seeds `seed*100 + 51..57`. It is read first and gives the night's own noise.

`ring` and `lake` differ only in which episodes the bout may draw. Each night has the same presentations; the
record holds the totals and refuses the seed if they differ. `none` is a rival and not only a baseline: automatic
replay is retired on the live brain, so no replay is what it does today.

## Reads (whole sets, learning off)

- PRIMARY: D lines right, `lake` minus `ring` and `lake` minus `none`, per seed.
- COST: C lines right, `lake` minus `ring` and `lake` minus `none`, per seed.
- CORRECTION: S lines answered with the FIRST answer under `lake`, and with the corrected one, beside `ring`.
- Reported only: B, `twin`, `lake_uniform`, and how many seeds lose 2 or more C lines against each rival.

## Rule (as code: `judge` in docs/handoff/g6-lake-replay-1228/run_lake.py.txt)

D and C are each judged against `ring` AND against `none`, and both must pass, so 0.05 is not split.

- D PASSES against a rival when the paired one-sided t clears its 0.05 bar at n seeds, the observed mean gain is at
  least 4 of 16 lines, and at least three quarters of the seeds gain. If all n differences are equal the t has no
  value, and the first part holds if that gain is at least 4.
- C PASSES against a rival when the one-sided 95% bound on its mean loss is under 2 of 16 lines. If all n losses are
  equal, when that loss is under 2. This replaces the row's "no other task falls by more than 1 of 16 on any seed"
  (dated change in the row, 2026-12-28).

The verdict is the first of these that holds:

1. NOT ADOPTED, correction lost: on any seed `lake` answers more than 1 S line with the first answer and more than
   `ring` does. The report gives `none` beside them, so an answer that came back is told from one never gone.
2. NOT ADOPTED, bad nights: more than 1 seed in 8 loses 4 or more C lines against BOTH rivals.
3. NOT ADOPTED, costs the newest: against a rival, the one-sided 95% LOWER bound on C's mean loss is 2 or more.
4. D misses against a rival. INCONCLUSIVE if every such miss has a mean from 2 up to 4, or has both an SD of its
   own that needs more seeds than were used and a one-sided 95% UPPER bound on its mean gain of 4 or more. NOT ADOPTED if
   any miss has neither excuse.
5. INCONCLUSIVE on cost: C's bound is the only part missed.
6. ADOPTED as the candidate rule.

The report prints every part that failed, not only the first.

At n = 16 the bad-nights rule needs 3 seeds. If the true share of such seeds is 1 in 10, it fires in about 21% of reads;
at 1 in 8, in about 32%. It stays, because losing 4 of the 16 newest lines is real harm to that brain.

After INCONCLUSIVE nothing is adopted, these seeds are never topped up, and a second read needs a new text with its own
n. Owner: the G6 thread, review by 2027-02-28.

Adopted means only that the row may build the persistent form. First live use stays on Luan's restart list.

## Sample size

For D, power 0.8 at one-sided 0.05 to see a true mean gain of 4 lines at all. For C, power 0.8 to rule out a mean
loss of 2 lines when the true loss is 0. The
SDs come from a practice on seeds 12041-12048, which are already exposed (part (a)'s P-LL attempt) and are never
counted here. n is the largest of the four counts by the noncentral t, at least 8. An SD under 1 line is taken as
1 line. Above 24 seeds, the read is not started and the text goes back to A and B.

What 24 seeds buy on cost: an SD up to about 3.8 lines if the true loss is 0, and only about 1.9 if it is 1 line. So
"INCONCLUSIVE on cost" is a likely ending, and it retires nothing.

The practice prints the four SDs, n and the fixture checks, with no mean and no sign. It may set n and nothing else: not the budget, the passes, the fixture or the bars. If the practice
shows the fixture broken (D covered, a set not learned in full in its own phase, unequal totals), the text is
rewritten and says so. The counted seeds are not named here; the keeper claims n fresh ones after the practice.

### The practice's answer (2026-12-28, seeds 12041-12048, no fixture fault, no mean or sign looked at)

| difference | SD, lines | seeds |
|---|---|---|
| D, `lake` minus `ring` | 3.78 | 8 |
| D, `lake` minus `none` | 3.91 | 8 |
| C, `lake` minus `ring` | 2.98 | 16 |
| C, `lake` minus `none` | 2.98 | 16 |

So **n = 16**, under the cap. What 16 seeds buy:

- D's bar asks for an OBSERVED mean of 4, so a true gain of exactly 4 passes only about half the time. A true gain of
  about 4.8 lines (4 plus 0.84 SD over root n) passes 8 times in 10 against one rival.
- C's bound rules out a loss of 2 in 8 of 10 reads if the true loss is 0. If the true loss is 1 line, it does so in
  under 4 of 10, so "INCONCLUSIVE on cost" stays a likely ending.

Seeds: 16, plus 2 spares in a named order. A spare is used only for a seed whose fixture is refused before any night.
A fault after a night (unequal totals) voids the whole read. PROPOSED block 781000-781017, not claimed: the keeper
checks the board and claims it before the freeze.

## Reds, run before the practice

- `lake_night` with the ring's last 64 turns as its only events gives D no return beyond `ring`'s own.
- `lake` twice on one seed is byte-identical.
- A plan forced to hold S's first answers is refused by `lake_bout`.

## What this cannot show

- One small reader, one harsh order of lessons. It says nothing about born units or posed problems.
- Each label is one task, so "task first" is tested at four labels only. Sharing among thousands of
  tasks, where a night covers only 64, needs its own read.

## The scale line (measured 2026-12-28, one cloud core, synthetic rows, 1,000 labels)

Planning a night reads every event once: 0.012 s at 10^4, 0.14 s at 10^5, 1.6 s at 10^6. That is linear, so about
27 minutes at 10^9, and the events must also be in memory. So this form is fit for tests, not for a large lake.
The persistent form needs the on-disk latest-answer index and the journal reader (PR 22). With an index, a night
is 64 lookups however large the lake is.

## Owed by the persistent form (not built)

A bout payload that carries the plan's ids and cursor, under a new profile name, so `_r2_run_bout` admits it and a
redo in a fresh process reads the same episodes. Old payloads must decode unchanged.

## Why this text can't be frozen, and the changed nights (written 2026-12-28 before any of them ran)

Reviewer A's finding, B joint: C is the last lesson and a seed that doesn't learn it in full is refused, so `none` has
C at 16 of 16 on every seed and `lake` can only lose. With C capped there, an SD of 2.976 over 8 seeds forces a mean
loss of at least 1.5 lines. The count of 16 rested on a true loss of 0, which can't be. So both reviewers withdrew the
freeze and ruled that the practice scores may be opened: the direction was already out, and these seeds never count.

The scores, mean lines right over 12041-12048:

| arm | D of 16 | B of 16 | C of 16 | S first of 8 | S corrected of 8 |
|---|---|---|---|---|---|
| none | 0.00 | 0.00 | 16.00 | 0.00 | 0.12 |
| ring | 0.50 | 0.62 | 16.00 | 0.50 | 0.38 |
| twin | 0.50 | 0.62 | 16.00 | 0.12 | 1.12 |
| lake | 6.88 | 7.00 | 6.00 | 0.00 | 4.50 |
| lake_uniform | 7.00 | 4.62 | 8.12 | 0.00 | 3.50 |

So the night brings the old lesson back and costs the newest one 10 of its 16 lines. Each lesson ends near 40%.

A reading, not tested: each bout trains 16 inputs hard, 256 deposits on them, and the next bout trains another 16 over
them. That would be the same forgetting in small as one lesson taught after another.

Three changed nights, each with the same 2,240 presentations. Bars, fixture, rivals and the judge stay.

1. `mix`: 7 bouts as before, but each bout draws 8 inputs the ring still holds and 8 the ring has lost, these by the
   task rule. Reason: the loss is on the newest lesson, so rehearse it for half the night.
2. `fine`: 28 bouts of a quarter the length (32, 16, 32), each with its own 16 by the task rule. Reason: shorter
   blocks mix the lessons more finely, if the reading above is right.
3. `fine_mix`: 28 short bouts, each 8 held and 8 lost. Reason: both at once.

The pick (reviewer B): among those whose mean gain on D is at least 4 against both rivals, the one with the smallest
mean loss on C. If none reaches 4 on D, there is no counted read.

Then the picked night runs ONCE on 12011-12018, which are used seeds. D and C are sized on the means and SDs measured
there: C on 2 minus its loss, D on the measured gain with the bar of 4 counted in. The chance that the bad-nights rule
fires comes from the same rows; above 20%, A and B see it before any claim. Above 24 seeds there is no counted read,
nothing is retired, and the row stays open with the G6 thread as owner, review by 2027-02-28.

Reported beside them, not a candidate: `wake`, all 56 current answers taught awake in one shuffled mixture for the same
number of deposits (1,792) on a copy of the taught learner. It shows what this small learner can hold at all.

### What the changed nights gave (practice, 12041-12048, records in docs/handoff/g6-lake-replay-1228/variants/)

| arm | D of 16 | B of 16 | C of 16 | S first of 8 | S corrected of 8 | current answers right of 56 |
|---|---|---|---|---|---|---|
| none (from the practice) | 0.00 | 0.00 | 16.00 | 0.00 | 0.12 | 16.1 |
| lake (from the practice) | 6.88 | 7.00 | 6.00 | 0.00 | 4.50 | 24.4 |
| mix | 6.88 | 6.88 | 8.12 | 0.00 | 4.00 | 25.9 |
| fine | 7.88 | 5.50 | 7.75 | 0.00 | 3.62 | 24.8 |
| fine_mix | 5.38 | 5.75 | 7.75 | 0.38 | 4.62 | 23.5 |
| wake, not a candidate | 5.12 | 6.38 | 11.25 | 0.00 | 3.25 | 26.0 |

By the pick rule the night is `mix`: D gains at least 4 against both rivals, and it loses the fewest C lines, 7.88 of
16. The cost bar is 2, so no seed count can meet it. **So there is no counted read, by the ruling above.** Nothing is
adopted and nothing is retired. 12011-12018 were not run, because no SD could change that. 781000-781017 are not claimed.

`fine` did not cut the loss below `mix`, so shorter blocks are not the answer, and the reading above (each bout overwrites
the last) is not supported.

### Why: the fixture asks this learner to hold about four times what it can (exploratory, waking only, no night)

docs/handoff/g6-lake-replay-1228/size_fixture.py.txt teaches all current answers awake in one shuffled mixture, on the
same 8 seeds, and reads the share right over the last 5 passes:

| inputs | 32 passes, mean (lowest seed) | 128 passes, mean (lowest seed) |
|---|---|---|
| 7 | 0.99 (0.94) | 0.99 (0.94) |
| 14 | 0.94 (0.83) | 0.96 (0.87) |
| 21 | 0.74 (0.63) | 0.79 (0.72) |
| 28 | 0.64 (0.50) | 0.70 (0.56) |
| 56 | 0.46 (0.39) | 0.48 (0.40) |

Four times the teaching hardly helps. With this rule, this encoder and these random four-word lines, the learner holds
about 14 inputs. At 56, bringing one lesson back has to cost another, whatever a night draws. This says nothing about a
bigger or grown reader, or about lines that share a pattern.

### What is open

- The row stays open. Owner: the G6 thread, review by 2027-02-28. A second read needs a new text.
- PROPOSED for it: the same question on 14 inputs (D 4, B 4, S 2, C 4), where the learner can hold everything, with the
  bars at the same shares (a gain of a quarter of D, a loss under an eighth of C).
- For the never-forget row: replay from the lake can share out what a learner can hold. It can't add room. Past that
  point only growth can.

### Ending confirmed

Reviewers A and B, 2026-12-28 05:50Z. In practice the night brings the old lesson back and pushes the newest one out.
This small learner did not hold all 56 answers in any way it was taught here, so the test could not separate a bad
sampling rule from a full learner. The second and last text is docs/handoff/G6-LAKE-REPLAY-PREREG-2-DRAFT-1228.md.
