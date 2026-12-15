# G10 free-line step look: result (Dec 5)

Criteria r1: g10-free-step-look-CRITERIA-2026-12-05.md (PR 28 11a945fe), confirmed by reviewers A+B for
the run. Build: PR 44 780757f1 (`step5 OUT SEED WORLD`, `readstep5 ROWS SCREEN_ROWS`). Run once on the 24
screen sittings (fixture seeds 7 / world 0 and 8900 / world 1, stream B under `combined`, positions 1-12),
each beside its fresh twin. Rows: g10-free-step-look/rows.jsonl; reading: g10-free-step-look/reading.json.
Fills no rung. Report only. SIGNED by reviewers A and B (Dec 5 23:38Z; both recomputed from the rows).

## Checks

All pass on all 24 sittings: every fork read left the learner's digest unchanged; the net change on lines
put back at a deposit is exactly 0.0, carried and fresh; carried cost equals the screen's on every sitting;
W2 found a setting on every sitting, and the real reader accepted it, carried and fresh. Step lines: "same
lines" on all 24.

## Table (by the written rule)

| label | with the exposed sitting (of 24) | without it (of 23) |
|---|---|---|
| STEP | 0 | 0 |
| BOTH | 22 | 22 |
| DISTANCE | 2 | 1 |
| NEITHER | 0 | 0 |

Label: STEP SIZE IS THE CAUSE (STEP + BOTH = 22 of 24; 22 of 23 without the exposed sitting). The edge rule
(exactly 21 of 24 with it and 20 of 23 without it would read NOT RESOLVED) does not apply. B's losing
position on that rule (accept 20 of 23) is recorded; it decides nothing here.

Exposed sitting (seed 7, position 1): its values were printed once while building (red run). They are the
same in the run: DISTANCE; step ratio 0.57, distance ratio 2.45, predicted cost ratio 4.3 vs observed 3.0;
put-back took back 86% of the asked step.

Stated with the label (the criteria's own line): every slowed sitting but two is BOTH, not STEP. Under
`combined` the step on the free lines is small beside the fresh twin's (step ratio 0.21-0.42 on the 22),
AND the distance to the nearest witness is at least twice the fresh twin's on all 24 (2.2-15.3; infinite on
seed 8900 position 8, where the fresh start already reads right at the floor margin). The label says the
step is small beside the fresh twin's. It does not say that scaling the step would close the gap. That is
row 2's test, and the distance half is not addressed by a step change.

## Reported beside, deciding nothing

- Predicted cost ratio (distance ratio / step ratio) vs observed: the prediction is above the observed cost
  ratio on every sitting. It is within 2x on 12 of 24 (seed 7: 11 of 12; seed 8900: 1 of 12). The model
  warning needs 13 of 24, so the warning is not raised, by one sitting. On seed 8900 the step-and-distance
  model overshoots the cost by 2-4.8x. Log share explained: 1.01-1.83 (finite on 23), i.e. the model
  over-explains the cost.
- Lead (reviewer A), deciding nothing. The share of the asked step that put-back takes back is 0.865 on
  every carried sitting and 0.746 on every fresh twin. It is the same to machine precision across all 24
  sittings and both seeds. The constancy looks structural (asked step concentrated on always-on filler
  lines, which are put back in both arms; carried also puts back held word lines); why it is constant was
  not measured. Net over asked on the free lines (what the stabilizers leave of the free step): carried
  0.33-0.62, fresh 0.83-0.96. So beyond put-back, the stabilizers also remove more than half of the
  carried free step (reported, not judged).
- Fresh costs on seed 8900 are 4-8 presentations (one sitting's fresh start already a witness), which
  makes its ratios large.

## Reading (reviewers A+B, signed)

The frozen label STEP SIZE IS THE CAUSE keeps its name but never stands alone. Signed sentence: "Frozen
label; 22/24, every one BOTH and none STEP alone. Step size is a cause, not the cause: the free step is
0.21-0.42 of fresh's on every BOTH sitting, AND the distance to the nearest setting is 2.2-15.3 times
fresh's on every sitting. A step fix addresses only the first half. The distance-over-step model
over-predicts cost on all 24, within 2x on 11 of 12 for seed 7 but only 1 of 12 for seed 8900 (overshoot
2-4.8x), so neither factor is a quantitative account, least of all on seed 8900."

Recorded, deciding nothing: put-back is not what shrinks the free step (its share, 0.8649 carried / 0.7457
fresh, is constant to machine precision, so it is set by line counts); the stabilizers are (net over asked
on free lines 0.33-0.62 carried vs 0.83-0.96 fresh).

Row 2, decided by both: plain free-step scaling is DROPPED (a larger step would be fought by the same
stabilizers). First a stabilizer attribution read (g10-stabilizer-attribution-CRITERIA-2026-12-05.md,
written before it runs); then row 2 = the fix to the interaction it names (that stabilizer acts on, or is
computed over, free lines only), reusing existing parts (P2), judged against the route line (at most 2x
fresh on problems 1-12, both co-primaries, 0 lost), claiming only the step half. The distance half is its
own later row. Two views recorded: A, where the free lines start relative to the setting they must reach;
B, a shortage of free lines (2 per label), the half that more free lines (growth) would shorten, so "grow
when slow" stays open as row 3 and may claim only that half. Any stabilizer change that reaches the live
chat learner is Luan's own yes.

## What the written rule opened (superseded by the reading above)

STEP SIZE IS THE CAUSE opens the drafting of row 2 (one pre-registered learning-side candidate, its own
criteria and review). The lead and the BOTH finding are for the reviewers to weigh in choosing that
candidate (step scaling alone vs put-back's or the stabilizers' interaction with free lines). Nothing reaches
the live chat learner without Luan's own yes.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: a per-sitting label (ratio thresholds 0.5 and
2). target: the 24 screen sittings. looks: one. spending: none. futility: NOT RESOLVED when neither share
reaches 21. cap: 2 seeds, 24 sittings.
