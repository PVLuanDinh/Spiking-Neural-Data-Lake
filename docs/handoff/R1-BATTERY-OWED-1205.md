# R1 (T102) campaign build -- battery owed (branch claude/r1-campaign-1205)

Luan, 2026-12-05: no batteries now; one final full battery. Every part below still owes the full battery
(run_selfchecks, the gates, the full pytest in two phases, ruff) and the closing certification record. Draft,
UNCERTIFIED, NOT TO MERGE.

| part | commit | what ran in the cloud | owed |
|---|---|---|---|
| DRAFT R1-CAMP-A1/A2: learner journal keeps chronology; legacy teach targets are live labels; red/green tests | (this commit) | tests/test_r1_campaign.py + tests/test_r1_static.py (single files, not a battery) | full battery; both reviewers' reads of the DRAFT amendments |

## Runs owed on Luan's machine (none may run in the cloud; all after reviews, "campaign DONE" and a host release)

1. The P1 incumbent audit's correctness arms on dev seeds 14000-14003 (W_c, ~2 min per seed).
2. The successor design measurement (W_real) on design seeds 14901-14903, if re-taken on the current stack.
3. Two W_live seeds (scale bar), throwaway homes on D: with >= 15 GiB free, one process at a time.
4. The deciding run on 14100-14107, only after integrator exposure provenance and a fresh host release.
