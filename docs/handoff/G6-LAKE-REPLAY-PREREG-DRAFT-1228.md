# Lake replay against ring replay: does a night bring back an old lesson? (DRAFT r0, 2026-12-28, for reviewers A and B; not frozen, no night read)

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
- `lake`: the same 7 bouts and seeds, each over `lake_night(events, bout seed)`.
- `twin`: `ring` again with bout seeds `seed*100 + 51..57`. It is read first and gives the night's own noise.

`ring` and `lake` differ only in which episodes the bout may draw. Each night has the same presentations; the
record holds both totals and refuses the seed if they differ.

## Reads (whole sets, learning off)

- PRIMARY: D lines right, `lake` minus `ring`, per seed.
- COST: C lines right, `lake` minus `ring`, per seed.
- CORRECTION: S lines answered with the FIRST answer under `lake`, and with the corrected one, beside `ring`.
- Reported only: B, `none`, `twin`.

## Rule

- BRINGS BACK: the paired one-sided t on D clears its 0.05 bar at n seeds, the mean gain is at least 4 of 16
  lines, and at least three quarters of the seeds gain.
- COSTS THE NEWEST: the one-sided 95% bound on C's mean loss is not below 2 of 16 lines.
- CORRECTION LOST: on any seed, `lake` answers more than 1 S line with the first answer and more than `ring` does.
- ADOPT AS THE CANDIDATE RULE: brings back, does not cost the newest, and no correction lost. If the C bound is
  the only part missed, the result is INCONCLUSIVE on cost. Any other miss is NOT ADOPTED.
- Adopted means only that the row may build the persistent form. First live use stays on Luan's restart list.

## Sample size

Power 0.8 at one-sided 0.05, for a mean gain of 4 lines on D and for ruling out a mean loss of 2 lines on C. The
SDs come from a practice on seeds 12041-12048, which are already exposed (part (a)'s P-LL attempt) and are never
counted here. n is the larger of the two counts by the noncentral t, at least 8. An SD under 1 line is taken as
1 line. Above 24 seeds, the read is not started and the text goes back to A and B.

The practice may set n and nothing else: not the budget, the passes, the fixture or the bars. If the practice
shows the fixture broken (D covered, a set not learned in full in its own phase, unequal totals), the text is
rewritten and says so. The counted seeds are not named here; the keeper claims n fresh ones after the practice.

## Reds, run before the practice

- `lake_night` with the ring's last 64 turns as its only events gives D no return beyond `ring`'s own.
- `lake` twice on one seed is byte-identical.
- A plan forced to hold S's first answers is refused by `lake_bout`.

## What this cannot show

- One small reader, one harsh order of lessons. It says nothing about born units or posed problems.
- Each label is one task, so "task first" is tested at five equal-share labels at most. Sharing among thousands of
  tasks, where a night covers only 64, needs its own read.

## The scale line (measured 2026-12-28, one cloud core, synthetic rows, 1,000 labels)

Planning a night reads every event once: 0.012 s at 10^4, 0.14 s at 10^5, 1.6 s at 10^6. That is linear, so about
27 minutes at 10^9, and the events must also be in memory. So this form is fit for tests, not for a large lake.
The persistent form needs the on-disk latest-answer index and the journal reader (PR 22). With an index, a night
is 64 lookups however large the lake is.

## Owed by the persistent form (not built)

A bout payload that carries the plan's ids and cursor, under a new profile name, so `_r2_run_bout` admits it and a
redo in a fresh process reads the same episodes. Old payloads must decode unchanged.
