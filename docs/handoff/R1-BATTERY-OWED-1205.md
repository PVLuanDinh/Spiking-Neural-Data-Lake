# R1 (T102) campaign build -- battery owed (branch claude/r1-campaign-1205)

Luan, 2026-12-05: no batteries now; one final full battery. Every part below still owes the full battery
(run_selfchecks, the gates, the full pytest in two phases, ruff) and the closing certification record. Draft,
UNCERTIFIED, NOT TO MERGE.

| part | commit | what ran in the cloud | owed |
|---|---|---|---|
| DRAFT R1-CAMP-A1/A2: learner journal keeps chronology; legacy teach targets are live labels; red/green tests | 6970dab | tests/test_r1_campaign.py + tests/test_r1_static.py (single files, not a battery) | full battery; both reviewers' reads of the DRAFT amendments |

## Runs owed on Luan's machine (none may run in the cloud; all after reviews, "campaign DONE" and a host release)

1. The P1 incumbent audit's correctness arms on dev seeds 14000-14003 (W_c, ~2 min per seed).
2. The successor design measurement (W_real) on design seeds 14901-14903, if re-taken on the current stack.
3. Two W_live seeds (scale bar), throwaway homes on D: with >= 15 GiB free, one process at a time.
4. The deciding run on 14100-14107, only after integrator exposure provenance and a fresh host release.
| A1-A3 review folds (SeedVoid precondition, unknown-target refusal arm, nine labels, W_C pin) + the campaign driver r1_campaign.py (arms through the real brain, B1/B2/B5 new-process re-ask, restore census, seed admission) | 7a6fd4e | tests/test_r1_campaign.py (23 tests, one TINY dev seed 14000 end to end incl. a child process) | full battery; r1_campaign registration (REGIONS, run_selfchecks, dormancy EXEMPT) still owed |
| registration (REGIONS, run_selfchecks, dormancy EXEMPT, move-gate pin 342 -- collides with PR 25 +1, re-pin 343 on the second landing) + B3 rebuild, B4 eight faults on a NEW instance, B5w two boots graded by an independent new-process lake reader, with reds | eca712c | the r1_campaign self-check; tests/test_r1_campaign.py B3/B4/B5w/torn subset (7 tests); move-gate MOVED test | full battery |
| cost driver (B6/B7: one child, ABAB, traced peak, RSS RAM, warm/cold open, witness retry, CostInvalid, L3 preflight, W_live scaling) + 2.5 decide + DRAFT R1-CAMP-A4 (W_real count, cost counts) | 78e0ab7 | the self-check; tests/test_r1_campaign.py cost/b6/b7/preflight/decide subset (13 tests, smoke shape, not a measurement) | full battery; D-c literal F2/F3 B5w reds; campaign CLI |
| campaign CLI / run_seeds (each seed in throwaway homes under --parent: W_c arms + B3 + B4, B5w on a fresh home, --cost behind the L3 preflight, JSON report, bars for decide) | dc2053a | test_r1_campaign run_seeds test (one TINY dev seed end to end; cost refused off D:) | full battery |
| A4 folds (check_counts before materializing; W_REAL 14000 digest recorded; live lake = stat only) + DRAFT R1-CAMP-A5 (D-c F2/F3 B5w reds as save_episode constructions; main no longer re-forms boot-1 episodes) | dec3e6f | test_r1_campaign dc_b5w / replayed / re_forms / check_counts subset (7 tests) | full battery; A5 reviewer reads |
| A5 review folds (composed D-c red: replayed boot + F3 neutered + real save with F2 returning True; differing fields what/affect named, when is boot-local; W_live checks its own shape counts) | f3d6ccbc | tests/test_r1_campaign.py -k 'dc or f3 or replayed or w_live' (7 pass, cloud) |
