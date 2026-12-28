# Lake replay, second and last text: the same question at a load the learner can hold (r2, 2026-12-28; practice plan SIGNED by reviewers A and B at 05:52Z; no night run)

Before it: docs/handoff/G6-LAKE-REPLAY-PREREG-DRAFT-1228.md, which ended with no counted read because its 56 answers
were about four times what the learner holds. If this text also has no counted read, the row is parked. There is no
third text (reviewer A).

## Question

A lesson was taught first, never contradicted, and has left the 64-entry ring. The learner has room for everything it
was taught. Does a night drawn from the lake bring the lesson back, without costing the newest one and without bringing
back a corrected answer?

## Fixture

As before (four-word lines through `learn_turn`, `canonical_incumbent(seed)`, 52 inputs), with 14 current answers and
12 passes a phase, from `random.Random(f"g6.lake_small:{seed}")`. In order: D 6 lines, S 2 lines with a first answer,
S again with the corrected one, C 6 lines. C's 72 turns fill the ring. B is dropped so that D and C keep 6 lines each.

Shown first, waking only, no night (docs/handoff/g6-lake-replay-1228/check_small.py.txt, seeds 12041-12048):

- Every phase is learned in full on all 8 seeds, and D is out of the ring on all 8.
- After C, D has 0 of 6 right and S 0 of 2 on all 8 seeds, so there is something to bring back.
- All 14 taught awake in one mixture: 0.907 right on average, which meets the 0.90 asked for only just. Two seeds are
  lower, 0.71 and 0.83. So on some seeds even this load is near the edge, and that will cost power.

## Arms, each on its own copy

| arm | bouts | episodes from |
|---|---|---|
| none | no night | |
| ring, ring_flat | staged, flat | the learner's own ring |
| twin | staged, other bout seeds | the ring; the night's own noise |
| lake, lake_flat | staged, flat | `lake_night(events, bout seed, size=6)`: 6 of 14, two per label |
| lake_uniform | staged | 6 of 14 without the task rule; reported only |

Staged is 7 bouts of 128 NREM, 64 REM, 128 NREM. Flat is 7 bouts of 320 teaching presentations and no REM (reviewer B:
the length arms of PR 254 found no gain from stages). Presentations are equal; flat makes more deposits.

## Rule

Lines decide. The margins are reported beside them and decide nothing. The bars are the first text's shares:

- D passes against a rival: the paired one-sided t clears its bar, the mean gain is at least 1.5 of 6 lines, and at
  least three quarters of the seeds gain.
- C passes against a rival: the one-sided upper bound on the mean loss is under 0.75 of 6 lines.
- Bad nights: more than 1 seed in 8 loses 2 or more C lines against both rivals.
- Correction lost: on any seed both S lines get the first answer, and `ring` gives fewer.
- The verdict order, the excuses for a D miss, the proven cost (naming the rival) and what follows INCONCLUSIVE are the
  first text's, with these bars.

There are two candidates, `lake` against `ring` and `none`, and `lake_flat` against `ring_flat` and `none`. Each is judged
at one-sided 0.025. If only one goes on after the practice, it was the other that was dropped, on seeds that never count,
so the one left is judged and sized at 0.05. C's bound uses the
same level as D's test: 97.5% with two candidates, 95% with one. If both pass, `lake_flat` is adopted, because it is the simpler night. Every arm also reports how many
of the 14 current answers are right, which shows a night that only moves the loss from D to C.

## Steps and sample size

1. Practice on 12041-12048, all arms, scores open. A candidate goes on only if it gains at least 1.5 D
   lines on average against both of its rivals AND loses under 0.75 C lines on average against both. If none does, there
   is no counted read and the row is parked. The same test applies again after 12011-12018. The awake mixture's share is reported per seed beside the losses, and no
   seed is left out for it. The practice
   may not change the night, the draw or the bars.
2. The candidates that are left run once on 12011-12018. n comes from the means AND SDs measured there, at power 0.8: C
   on 0.75 minus its measured loss, D on the measured gain with the bar of 1.5 counted in. No true loss of 0 is assumed.
   The chance that the bad-nights rule fires comes from the same rows; above 20%, A and B see it before any claim.
3. Above 24 seeds, no counted read, and the row is parked. Otherwise the final text, a code read of the driver, the claim
   of fresh seeds, and one read.

Parked means: owner the G6 thread, 2027-02-28, and then `lake_night` is deleted unless something uses it.

## What this cannot show

- The claim holds only for a load the learner can hold. In use, something has to know that a learner is over its load.
  Nothing does today, and that is open.
- One small reader and one harsh order. Nothing about born units, posed problems, or thousands of tasks.
- S has two lines and both are drawn every bout, so the draw is a real choice for D and C only.

## Status

Nothing in the living brain waits for this. Automatic replay is off there, and its first live use is on Luan's restart
list. This work stands behind anything a build needs.
