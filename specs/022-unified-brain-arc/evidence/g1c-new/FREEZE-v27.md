# FREEZE: G1C-NEW v27 pre-data amendment (step 3 reopen through the widened input)

Frozen 2026-12-06 by the thread "Prepare the step 3 carried-vs-settled reopen", on reviewers A and B both signing r2.3 at
5e6eef8a (relayed by the coordinator 08:42Z) with three folds, which are in section F of the amendment at 84ab432d. Not an owner
freeze. Rulings settled by the reviewers under the owner's standing delegation (Dec 5 08:39Z / 08:47Z).

| item | value |
|---|---|
| amendment | AMENDMENT-v27-DRAFT-2026-12-06.md, sha256 8adea6b9e0661295cb9fc3ed6669a199cd29f24458fd6f122f689a828bb4ff5c (commit 84ab432d) |
| amends | PREREG-NEW v26, sha256 555fe10db5a77653c18f86b8c38e2910c0a2b8d24591f0d16e2189cad67020e8 |
| source finding | FINDING-LOOKAHEAD-1202.md, PR 54 e6b27390; .out at 087951d4 |
| positive control pin | g1c_real_pool.py blob 42192305099f60cea79ed5c270703c46b0fcf7b2 (readable_drive / readable_t); 64-wide reference leak t 71.626, no leak t 1.702 |
| reach check | TAG 232 only, for this and every later reach re-check; bar t > 1.7081 |

Next, before any B step: the B0 pin line (run-base commit, map shape I/E with sha, N, N_IN, k_in, config hash), confirmed by
both reviewers. The run base does not exist yet: it needs RIW's confirmatory result and the brain-side widening on a commit
containing PR 14's head. Nothing was run on real data. No registered seed was drawn.
