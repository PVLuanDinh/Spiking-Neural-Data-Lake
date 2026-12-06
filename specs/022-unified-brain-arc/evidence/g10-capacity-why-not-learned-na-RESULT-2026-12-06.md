# G10 capacity family, why-not-learned look N-A: RESULT (2026-12-06, author's reading, awaiting A+B)

**Label: "why-not-learned look N-A, arm path, not positive control B, not engine binding; cell `a`, unprotected;
exposed seeds".** REPORT ONLY. UNCERTIFIED. Criteria r2 with the A+B folds of 06:45Z/06:46Z (PR 28 3b6a2e25).
Build PR 44 c93306a9 (`g10_why_not_learned.py` blob acac79caf1280cb8b7412cd842d28007f3de9b8c).

## Run (once)

- **Dump**, 2026-12-06 ~06:52-07:50Z, on dd835f59 (tree 3c96368b) in a scratch worktree with only the two overlay
  files (`git status`: those two untracked files). All 64 TARGETED runs; one process per seed.
- **Certificate read** on PR 44 c93306a9, once: the 51 lift runs (46 + B's 2 + the 3 solved references).
- Rows: g10-capacity-why-not-learned-na/ (dump-9920.jsonl, dump-9921.jsonl, na-rows.jsonl, reading.json). The
  pickles are not in git; each row carries its pickle's sha256.

## Checks

- Replay identity: 64 of 64 identical to the spent rows. No crash.
- Hand-off: 51 of 51 IDENTICAL. All checks passed: pinned blobs, pickle sha, canonical identity (codec +
  learner_state), class shapes against the PR 44 reference, no closures, run-end reads reproduced, cascade digest
  unchanged across `diagnose`, `stack_stale` False.

## Reading (one line per run, by the written rule)

| group | runs | certificate | margin class | box contact | hypothesis line |
|---|---|---|---|---|---|
| "present, not learned" | 46 | SEPARABLE (stack-ON superset, accepted) on all 46 | CAPPED on all 46 | 39 of 46 | NOT RESOLVED (46) |
| B's 2 (read right, never stable) | 2 | SEPARABLE | CAPPED | i40 yes, i10 no | NOT RESOLVED (2) |
| solved references | 3 | SEPARABLE | CAPPED: all three "lower bound" | 3 of 3 | (reference) |

- Every certificate margin is exactly 1.0, the cap. Band in force on every row: w_max 4.0; scale 0.882 (the same
  on every row), so the floor is 8.8e-7 and the normalised margin is 0.283 on every row.
- Every margin is "unbounded in grown outputs". `lp_holds`: the maximum is over label weights and grown outputs
  inside the box, not for the outputs as they stand.
- **The hypothesis ("one-step lifts leave only a small separating margin inside the band") is NOT RESOLVED on
  all 48 runs.** Every margin and every reference is capped, and 40 of the 48 runs (and all 3 references) touch
  the 1e4 box. Under the ruled rule, nothing here can read SUPPORTED. Resolving it needs G3's `band_margin`
  (inputs and grown outputs bounded by w_max), which is the owed follow-up.
- **What the certificate does say:** on all 48 unsolved lift runs, a separator exists in the stack-ON reachable
  superset and passes real-route acceptance. That is LEARNING_RULE_DEFICIT on a timing lift, by the criteria's
  label. The rule did not reach a separator that the certificate finds inside the box.

**The learner's own run-end margins** (minimum over the four items, from the baseline rows; reported beside the
line, not folded into it):

| group | minimum margin |
|---|---|
| solved references | 0.119, 0.188, 0.108 |
| B's 2 | 0.051, 0.015 |
| the 46 | all negative (at least one item wrong): from -0.685 to -0.014, median -0.134 |

## Grown output weights (A's owed measured check)

- **Max |grown out| over the 64 TARGETED runs: 72.2.** Per run: smallest 11.4, median 30.4.
- **All 64 runs exceed w_max = 4.0, the bound the label weights obey.** In the 3 solved runs the max is 43.0,
  45.8 and 17.2.
- SHAM: zero by construction (not dumped). The earlier G10 testbed rows (row 3, the PC-A fixtures) did not
  record output weights and are not covered.
- This is the "grown output weights have no magnitude bound on the learner (`clip_to_sign` only)" finding, now
  measured: the grown outputs sit 3x to 18x above w_max. Per A's note, it is a candidate line for Luan, via A+B.

## Not read

- Why the rule does not reach the separator.
- The margin with outputs bounded (band_margin, owed to G3).
- N-B (the fresh fixture look).
- `combined`, the engine, PC-B, the judged rung.

## Limits

- Exposed seeds; testbed arm path; cell `a` unprotected.
- Platform key: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; numpy 2.5.5 / scipy 1.18.1 with
  scipy-openblas 0.3.34.237.2; native module sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601
  on PR 44 (absent from the dump worktree, not loaded).
- The certificate's LP (highs-ds) margin sits at the cap on every row, so a platform difference in the LP would
  not move these labels. The lifts themselves are one-step latencies, and those are platform-exposed (see the
  baseline note).
