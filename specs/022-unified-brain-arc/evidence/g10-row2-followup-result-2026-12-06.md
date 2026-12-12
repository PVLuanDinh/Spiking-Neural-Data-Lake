# G10 row 2 follow-up (form Z): result (Dec 6)

Criteria r0 (PR 28 dfbf4261), build note 20cfa3d3, folds 83318cd5; confirmed by reviewers A+B for the run.
Build PR 44 ba6cb5b3 (`followz`, `readfollowz`). Run once: fixture seeds 7 / world 0 and 8900 / world 1,
amendment 4's stream B, problems 0-16; FULL, row 2 (check only) and arms (i)-(iv). Rows:
g10-row2-followup/rows.jsonl; reading: g10-row2-followup/reading.json. Fills no rung. Adopts nothing.
SIGNED by reviewers A+B (Dec 6 00:32Z, both recomputed): all four labels and "row 2 line CLOSES".

## Checks

All pass on both seeds. FULL reproduces the forward read's FULL costs exactly, loses 0 and solves 17/17. Held
lines are exactly 0.0 under put-back in every arm. No step at solve moved a line outside F.

## Labels (by the written rule)

| arm | seed 7: mean cost 1-12 / 13-16 / 1-16 | seed 8900: same | below FULL on 1-16 (7 / 8900) | lost (end, worst, boundary) | label |
|---|---|---|---|---|---|
| FULL | 68.0 / 33.0 / 59.2 | 58.3 / 29.0 / 51.0 | - | 0 / 0 | - |
| row 2 (check) | 68.7 / 50.0 / 64.0 | 67.3 / 49.0 / 62.8 | -4.75 / -11.75 | 0 / 0 | (stopped) |
| (i) r2.ei | 58.7 / 41.0 / 54.2 | 59.3 / 35.0 / 53.2 | +5.0 / -2.25 | 0 / 0 | NO COST GAIN SHOWN |
| (ii) r2.none | 68.7 / 50.0 / 64.0 | 67.3 / 49.0 / 62.8 | -4.75 / -11.75 | 0 / 0 | NO COST GAIN SHOWN |
| (iii) r2.step | 24.0 / 34.0 / 26.5 | 24.3 / 35.0 / 27.0 | +32.75 / +24.0 | 9 and 6 items | HARMS RETENTION |
| (iv) r2.defer | 72.7 / 34.0 / 63.0 | 67.0 / 36.0 / 59.2 | -3.75 / -8.25 | 0 / 0 | NO COST GAIN SHOWN |

Fresh: 10.7 and 5.7 on problems 1-12. No arm reads LOWERS COST ON FIXTURES, so by the written rule the row 2
line CLOSES. Per-problem costs for every arm are in the rows.

## The code-reading check (fold 1)

Arm (ii) equals row 2 as run, byte for byte, on both seeds: every cost and a digest of the final weights
(`none_equals_row2`: costs True, weights True, no differing problem). The commit form cannot reach any weight
after hold. So "deeper anchoring at commit slowing reuse" (A's explanation, which the signed reading said
"fits") is RULED OUT on these fixtures.

## Splitting row 2's halves (fold 2; reported, decides nothing beyond the labels)

- E/I reset alone (i): 5.0 cheaper than FULL over 1-16 on seed 7 (meets the pin there) and 2.25 dearer on
  seed 8900. It meets the pin on one seed only, so it reads NO COST GAIN SHOWN.
- Deferral alone (iv): dearer than FULL on both seeds (3.75 and 8.25 over 1-16), mostly on problems 1-12.
  On 13-16 it is close to FULL (34 vs 33, 36 vs 29).
- Joint (row 2): 13-16 costs 50 and 49 against 41/34 for (i) and 34/36 for (iv). The halves do not add on the
  later problems: together they cost more there than either alone (an interaction, unexplained, two seeds).
- So the in-sitting deferral, not the commit, carries row 2's penalty over problems 1-12.

## Arm (iii) (fold 3)

`step_vs_snapshot` = "before" on both seeds. The step at solve lands before the snapshot put_back restores
held lines to, so the stepped F values become the held values (B's reading). The step changed the
just-solved problem's answers at 5 of 17 solves on seed 7 and 4 of 17 on seed 8900. Those items stay held
in their wrong state: 9 and 6 earlier items lost at the end. That is a P8 harm for that arm. Its much lower
cost (about 24 per problem on 1-12) comes with that loss and cannot be read as a gain. The held-margin bar
did not catch the harm, because each held value is recorded after the step. The loss counters and the
answers check at the step did catch it.

## Signed reading (reviewers A+B, Dec 6)

- All four labels stand, and the row 2 line CLOSES. Nothing in this run may be called a gain. r2.ei's 5.0 on
  seed 7 is at most an unpowered lead on one seed.
- Anchoring at commit is ruled out on these fixtures. That explanation was reviewer A's.
- P8 HARM FINDING (dated Dec 6): "One ordinary consolidation step on the deferred lines at solve changes just-solved answers and loses held items (9 and 6 on two fixture seeds). A consolidation step must never be used as a commit." (reviewer B's wording, signed by A+B, Dec 6.) Evidence: the step changed the just-solved problem's answers at 5 of 17 solves (seed 7) and 4 of 17 (seed 8900); `step_vs_snapshot` = before on both seeds (the stepped values became the held values). Result PR 28 b84e6ba8; the cells were last held at PR 44 ba6cb5b3 (`followz 7 0` and `followz 8900 1` reproduce it there) and removed at 78b6ea57 (ruling R, P3: no consumer, history kept). This form is not pursued.
- Held-margin bar fixed before row 3 uses it (PR 44 78b6ea57). Held reference values and answers are now taken
  at the solve event itself, before any post-solve operation (hold, commit, freeze). Answers at solve are
  compared with answers at hold. A red plants a minimal answer-changing post-solve step on the first problem,
  and the margin bar alone catches it. The red fails without the solve record.
- Disposition of the cells (ruling R; K, keep (iii) as evidence, was A's losing position): every r2.* cell
  was removed, with history kept.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: 4 presentations on the mean over 1-16; any loss.
target: 2 fixture seeds x 16 later problems x 4 arms. looks: one. spending: none. futility: met (no arm meets
the pin): the row 2 line closes. cap: 2 seeds.
