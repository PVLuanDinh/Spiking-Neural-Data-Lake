# Join contrast FEED-only pilot records (dev seeds 9960-9967)

## Attempt 2 (7a507ad, population code = PR 23 dda8fe07, frozen-only licence): disclosed pre-fix pilot, superseded for sizing

Per-seed rows: attempt2-7a507ad.jsonl. Superseded for sizing by reviewers A and B (10:22Z): its populations came from the
frozen-only licence. Kept as a record only.

| seed | A ended | units admitted | batches | certificate with units (report only) | expected out-degree +1/-1 |
|---|---|---|---|---|---|
| 9960 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.02 / 7.91 |
| 9961 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.11 / 7.83 |
| 9962 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.06 / 7.88 |
| 9963 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.18 / 7.76 |
| 9964 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 7.97 / 7.97 |
| 9965 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.12 / 7.82 |
| 9966 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.09 / 7.84 |
| 9967 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 7.88 / 8.06 |

Reading under the frozen rules (A1): A (ii.twin) was solved on 0 of 8 seeds, fewer than half, so the contrast is
REFUSED as unreadable on the posed path ("no grown population"). It is NOT a null for the join and writes no
NULL-RECORD. No B read and no A guard read exist (the driver returns before them). No admission happened on any seed:
the frozen 52-rank code already reads SEPARABLE on ii.twin, so the loop never licensed growth and ended
LEARNING_RULE_DEFICIT. This matches the earlier PR 23 finding: the canonical learner with its plasticity stack does
not learn ii.twin in 400 epochs. The frozen-only licence disclosure was moot here (zero admissions). Wall time is
about 9.5 min per seed, 4 in parallel.

## Attempt 3 (a0fe9fe, population build = PR 23 9e00246c, frozen + grown segment licence): the sizing pilot

Per-seed rows: attempt3-a0fe9fe.jsonl. Every seed 9960-9967: A (ii.twin) ended **LEARNING_RULE_DEFICIT**, 0 units
admitted, 0 admission batches, certificate with units SEPARABLE, no void units, no feed-structure exclusion. Wall time
is 516-556 s per seed.

Reading under the frozen rules (A1, re-dated plan): A was solved on 0 of 8 seeds, fewer than half, so the contrast
is **REFUSED as unreadable on the posed path ("no grown population")**. It is not a null for the join: no
NULL-RECORD, no B read, no A guard read. No sizing is possible: solve rate 0, so 0 x 64 deciding seeds cannot cover
any P1 target. The deciding seeds 772000-772063 are not spent. Under A1, V-A goes back to the debate: another A, or a
learner setting the pilot shows solvable.

Why, from the labels (not a result): the frozen 52-rank code already separates ii.twin, so neither licence (frozen-only
or frozen + grown) ever admits a unit, while the canonical learner with its plasticity stack does not learn ii.twin
within the schedule (as on dev seed 9000 in PR 23). The contrast needs a problem A that growth actually solves on
the posed path.
