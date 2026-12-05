# G5 Part D1 -- battery-owed log (branch claude/project-thread-2qdymg, draft PR 25, UNCERTIFIED)

Luan, 2026-12-05 08:22Z: "I don't want any battery test for now, run the full SNDL Engine build and log each part
to do a final full battery". Every part below still owes the final full battery (POLICIES "Gated + reversible"):
`python run_selfchecks.py` (every module self-check and the tools gates), the lint-job gates (`policy_manifest`,
`gradient_claim_gate`, `null_scale_gate`, `sample_size_gate`, `p5b_gate`, `native_ratchet`,
`growth_coverage_gate`, each `--assert` and `--self-check`), the full pytest (parallel `-m "not timing and not
pool"`, then serial `-m "timing or pool"`, 70% coverage), ruff check and format, and then the closing
certification record. None of these has run as a battery on this branch.

| part | commit | what ran in the cloud | owed |
|---|---|---|---|
| D1 campaign instrument + cell-runner arms/receipts + registration | 2afc430 | new and G5 tests; fixture campaign end to end; dormancy gate; move-gate test | full battery |
| Part D pool through the brain factory (AMD-1), fixture seeds 261003-261018, binding scope | 8092784 | G5, posed-reader and reservoir tests | full battery |
| DRAFT amendments AMD-1..3 | 8a814d0 | none (text) | doc gates (citation_guard, doc_command_guard) in run_selfchecks |
| reviewer fold 1: seed constants bound, behavioural pin, twin red | 85fbc4b | full pytest (parallel stopped near 98% on a cloud OOM, so the last 1-2% did not run; serial ran); no failure from this branch | full battery, including the tests that did not run |
| AMD-1 conditions C1-C3 (text) | 9e27cbe, 01782fd | none | doc gates |
| C1 expiry field; record_citable; F32 owed line | 56c6995, 6d4b0b5 | campaign tests | full battery |
| AMD-1 appended to the frozen G5 plan (126 added, 0 removed) | abf0042 | byte-prefix check | doc gates; policy_manifest |
| D1 result record template | 660981d | import only | full battery |
| DRAFT AMD-4 dev block 11510-11525 added to the behavioural pin | b270b99 | import and pin computed only | full battery; tests/test_reservoir_default_tick seed-range test (board grep and claim done 08:26Z) |
| AMD-4 review folds: DEV_BOARD_CLAIM gate, dev runs write a diagnostic only (verdict refuses dev seeds), EXPOSED ledger, Part E exclusion text | a5ff837 | the three new dev tests + admission/binding tests; ruff | full battery |
| AMD-4 appended to the frozen G5 plan (73 added, 0 removed) | 962b217 | byte-prefix check | doc gates; policy_manifest |
| D1 SOURCE_BINDING pre-binding dry run vs PR 18 0894a340 (VOID on landing): adaptors path moves (8a68875b), 4 bound files change, pool pin unchanged on all 32 seeds | eb91b39e | source_identity + pool_pin on a scratch merge (cloud) | re-take after PR 18 lands |
| DRAFT AMD-5: instrument-limit line in D1 provenance + READOUT_HOLD refuses the confirmatory block (reviewers C+D finding, coordinator ruling) | (this commit) | tests/test_g5_part_d_campaign (not timing/pool); ruff | full battery; reviewers' read of AMD-5 |
| AMD-5 folds (A+B: authority, finding sha, unequal limit, lift rule voids old-reader numbers, PD-P1 caveat) + DEV_PAUSE (red); AMD-5 appended to the frozen G5 plan (49 added, 0 removed) | (this commit) | tests/test_g5_part_d_campaign (not timing/pool); byte-prefix check | doc gates; policy_manifest; full battery |
