# Battery-owed log, branch claude/project-thread-sc86l2 (draft PR 23, UNCERTIFIED)

Owner, 2026-12-05 08:22Z: no battery tests for now; build, log each part, one final full battery covers them all.
Each line: part | commit(s) | checks owed at the final battery. "Full suite" = the full pytest run plus the gate
battery (`policy_manifest --certify`); machine-pinned checks run on the owner's machine.

| part | commits | owed at the final battery |
|---|---|---|
| G3 arm runners (six arms, amendment r2) | b558a093, 7908a41f | full suite; G3 arm runs (owner's machine) |
| One-grower T2+T3 (ticketed percept admission, ledger-bound restart) + folds | 4fb27341, 0c99e9c8, c2418a74, a204eb80, 176b3a9e | full suite; test_grower fingerprint re-pins and five-arm T0 (owner's machine); legacy migration NOT run (hard stop) |
| One-grower T5 (O-C commit at a later sleep, GAP4 step 5) + folds | e0478c56, 39d750a9, 370e4ccd | full suite; T5 measuring runs and the two controls (owner's machine) |
| GAP4 step 8 (predicate) + step 10 (budget, D-1 rule) | 9a0c0edc, 3ce3d80a | full suite; step 9 flip-rate runs + red-3 existence pass (owner's machine) |
| Steps 8/10 folds: live-home guard, OD-9 (d) floors tick, c0 | f83b6e39 | full suite |
| Closed gate skips the T5 commit; floors row matches trajectory[-1] | 3f3bacb3 | full suite |
| Red-test fixes: late taps, guard-2 writing tap, causality reach, rb6 note | 85d1c6be, b9664171 | full suite; rb6 on the owner's machine (cloud-environment red) |
| L1c Amendment 5: 80-seed re-measure, MET; test becomes an evidence check | 49aaf7d5, 3ed1d568, 7bf5379f, (this commit) | full suite |
| One-grower T4: Dale-signed readout (bounded solve, deposit at adoption, online clip, restore check, blob_format 4) | (this commit) | full suite; T4 A/B (waits on owner's margin line); T0/T1 + T4 fingerprint re-pin (owner's machine); piece 2 scale note (BVLS cost) |
| G3 seed amendment (b): confirmatory 9400-9407 / reserve 9408-9415, old block refused, board-claim gate | (commit below this line's) | full suite (test_growth_campaign, growth_campaign self-check); board claim on SEEDS.md (owner's machine) before any run |

Checked so far only by the related test files in the cloud (no battery).
