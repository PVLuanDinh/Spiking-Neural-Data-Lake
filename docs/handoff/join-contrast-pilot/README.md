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
