# G10 row 2 (LIMITED) forward retention read: result (Dec 6)

Criteria r1: g10-row2-forward-retention-CRITERIA-2026-12-06.md (PR 28 cb004386 plus the fold lines at
7b3c9cf1), confirmed by reviewers A+B for the run. Build: PR 44 b6cbd366, folds 6c48b786 (`row2run`,
`readrow2`). Run once: fixture seeds 7 / world 0 and 8900 / world 1, amendment 4's stream B with its forms
(problems 0-16), FULL (`combined`) and `row2`. Rows: g10-row2-forward-retention/rows.jsonl; reading:
g10-row2-forward-retention/reading.json. Fills no rung. SIGNED by reviewers A+B (Dec 6 00:18Z, both recomputed and match); see the signed reading below.

## Checks

All pass on both seeds. FULL loses 0 earlier items and solves 17 of 17. Held lines are exactly 0.0 under
put-back in both arms. No deferral was replaced without a commit (0 on both seeds). There were 17 commits per
seed, and every commit left all weights and all answers byte-identical.

## Table (by the written rule)

| seed | arm | lost at end | worst epoch | worst boundary | largest held-margin drop past the save margin | largest move across the E/I rebase past the save margin | solved |
|---|---|---|---|---|---|---|---|
| 7 | FULL | 0 | 0 | 0 | none (-1.40e-9) | (no rebase) | 17/17 |
| 7 | row2 | 0 | 0 | 0 | none (-1.58e-9) | none (-1.58e-9, i.e. 0 move) | 17/17 |
| 8900 | FULL | 0 | 0 | 0 | none (-1.45e-9) | (no rebase) | 17/17 |
| 8900 | row2 | 0 | 0 | 0 | none (-1.58e-9) | none (-1.58e-9, i.e. 0 move) | 17/17 |

(A negative entry is the largest drop or move minus the save margin. Every value equals minus the save margin,
so no held margin moved at all.)

Label: RETENTION HELD ON FIXTURES (signed with its cost sentence, below). By the written rule this would open only a board-seed run sized for the
never-forget bound (59 seeds for 5%), with its own pre-registration, before any claim.

## Cost (reported, decided nothing here; flagged for the reviewers)

Row 2's only permitted claim is "lowers the cost, step half". On these two fixture seeds it does not:

| seed | mean cost, problems 1-12: fresh / FULL / row2 | within 2x fresh on 1-12 (FULL / row2) | later problems 13-16, FULL vs row2 |
|---|---|---|---|
| 7 | 10.7 / 68.0 / 68.7 | 0 / 0 | 16, 28, 36, 52 vs 40, 48, 56, 56 |
| 8900 | 5.7 / 58.3 / 67.3 | 0 / 0 | 28, 16, 48, 24 vs 48, 40, 60, 48 |

Row 2 is cheaper than FULL on the first few problems (seed 7, problems 1-4: 32, 52, 64, 72 vs 36, 64, 84,
96). It is the same or dearer from about problem 5 on, and dearer on every later problem 13-16 on both seeds.
The overlap split (A) cannot separate anything: every later problem's lines overlap earlier committed F lines
on both seeds (no "no overlap" problems). The pattern fits A's concern, that deeper anchoring at commit slows
later problems that reuse those lines. The data cannot tell that apart from the E/I half, because both halves
run together. The cumulative read's halving was one sitting with both parts off. Row 2 keeps both parts and
only rebases E/I and defers consolidation, and over the stream that does not give the halving.

So: retention held, cost not lowered. Whether a 59-seed board run is worth spending on a row whose one claim
the fixtures do not support is for A+B (the rule opens it; it does not oblige it).

## Signed reading (reviewers A+B, Dec 6)

Wording (union; the label never appears without its cost sentence): "RETENTION HELD ON FIXTURES: 0 lost,
margins and commits exact on both seeds. No cost gain shown over the full stream: row 2 costs as much as
FULL or more on problems 1-12 (equal on seed 7, about +9 per problem on seed 8900) and 17-20 more on
problems 13-16. On seed 7 row 2 is cheaper on problems 1-4 (by 4, 12, 20, 24) and dearer from problem 5 on,
so the later penalty grows with history; this fits deeper anchoring at commit slowing reuse, not proven
because every later problem overlaps committed F."

Finding of its own: "per-sitting gains did not compose: the single-sitting PARTIAL does not carry over to
the same change applied from the start of the stream under the re-anchor commit." The cumulative read's
23/24 PARTIAL may claim only the marginal one-sitting statement, never that a policy lowers cost over a
stream.

Decided by both: no 59-seed board run; row 2 as specified (re-anchor commit) stops at "retention held, no
cost gain shown" (P2: a mechanism no better than the as-built learner is not adopted). Open between A and B:
a small follow-up fixture run (E/I reset alone; deferral without the re-anchor) and whether row 3 moves to
its own criteria now. Nothing is built until they rule.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: any loss (zero bound). target: 2 fixture seeds x
16 later problems. looks: one. spending: none. futility: any loss reads HARMS RETENTION. cap: 2 seeds; the
claim needs the 59-seed board run.
