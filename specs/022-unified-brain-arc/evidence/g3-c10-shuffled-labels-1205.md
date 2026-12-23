# G3 C10: candidates trained on shuffled labels. Build note (2026-12-05)

Status: UNCERTIFIED build note on draft PR 23, for reviewers A and B. No C10 seed has been run: the tests use
exposed dev seed 9000 with 2-epoch fixtures and assert mechanics only (no score is compared).
Frozen source: `g3-growth-loop.md` 2.9 row C10 (line 415), ruling 9a, the C10 note at line 1150.
Code: `instruments/growth_campaign.py` (`targeted_source(..., shuffle=)`, `future_score`, `c10_pair`,
`ArmLearner.future_reads`). Tests: `tests/test_g3_c10_shuffled.py`.

## Readings taken (each is a place the row leaves open)

R1. **What is shuffled.** At every source draw, the taught items' label vectors (y) are permuted across the
items by the draw's own stream (`g3:c10-shuffle:<seed>:<draw>`); ranks and the learner's current
probabilities p stay with their item. A permutation may leave some items on their own label (two-label
problems); it is not forced to be a derangement.

R2. **Selection.** Unchanged: Eq. 6 contribution on the validation presentations with TRUE labels, k per slot.

R3. **Diagnosis frozen.** The shuffled arm runs the loop ungated after the opening DATA check (true labels):
the true arm's growth licence stands for every batch, and the certificate is not re-read.

R4. **Admission schedule.** The shuffled arm's source gives exactly the true arm's batch count on that seed,
then nothing. If the shuffled arm solves earlier it stops there (its size is reported). A true arm that
admitted no batch gives no pair: REFUSED for that seed, counted, never dropped silently.

R5. **Exposure.** Each arm teaches up to E per attempt with the registered stable-10 early end. Epochs are NOT
matched between the arms (the row lists diagnosis, budget, selection and schedule; it does not list
exposure). Reviewers may rule matched exposure (V2's `matched_epochs`) instead.

R6. **Endpoint.** `future_score` = fraction of the future split's presentations answered correctly, learning
OFF, from ONE read per arm (`ArmLearner.future_reads` keeps the read; `future_solved` uses the same read, so
the 2.8 once-only rule holds for the true arm even though C10 reads a score from it). The row's test is the
paired t on d = true minus shuffled over the seeds (`superiority`), not built into `c10_pair`.

## What this does NOT establish

- No C10 result. The confirmatory read (the primary family's seeds) waits on G2's stack repair, C2/C6, the
  board claim's use and the final battery, like every G3 arm.
- From C16's finding: once an admitted batch makes the code separable the certificate reads UNRESOLVED, so the
  true arm often stops growing after few batches; C10's contrast then rests on few admitted units per seed.
  Power is unsized. A sizing pilot on dev seeds is owed before any confirmatory C10 read.

## Questions for reviewers A and B

1. R1: plain permutation, or a derangement / label-balanced shuffle?
2. R5: unmatched exposure with early end, or matched epochs?
3. R4: is REFUSED the right reading for a seed whose true arm admitted nothing?

## Reviewers' ruling (2026-12-05 09:36Z relay), folded

Q1 plain permutation; each draw's agreement with the true labels is reported (`c10_pair` -> `agreement`).
Q2 unmatched exposure with the early end; epochs per arm reported (`epochs`) and a seed where the shuffled arm
trained less is flagged (`shuffled_trained_less`). Q3 REFUSED is right; the comparison is over pairs (seeds
where growth happened); the minimum number of pairs, below which C10 reads INCONCLUSIVE, and any replacement
rule are fixed by the sizing pilot's dated note before a confirmatory read. Text: `g3-growth-loop.md`
addendum 2026-12-05 (f).
