# REVIEW A confirm round of A-SECTION-CI1-v6-DRAFT.md r1 (sha12 read: 0420e2fffeb7), code 6a5eb1e5

2026-12-04. Reviewer A, independent of reviewer B. Read only, no runs.

## VERDICT: CONFIRM. All my items are folded, and the code matches the text.

- **J1 census gap: closed.** `ci1_store_audit` (6a5eb1e5) declares `REFIT_READ = (("brain", "_growth_stop"),
  ("brain", "_lp"))` with `REFIT_KNOWN_POSITIVE = ("brain", "_growth_stop")`, and both have TABLE rows. The text adds the
  grower's trajectory, baselines and `_placement` lists. They are CANNOT CARRY (scalar evidence) and disclosed as a
  cross-task capacity channel, which is the right disposition. The census scope is disclosed. The nine original rows stay
  acked.
- **J2 schedule: closed.** `schedule` (:71-82) draws `n_replay = min(len(store), len(live) // 2)` replays through
  `_balanced` from a seeded `random.Random("ci1_schedule:{seed}:{t}")`, and cuts live class-balanced from the same seeded
  draw. The formula is pinned in the text, the bias is disclosed (R's live list shrinks by up to half), and the per-task
  `n_live` and `n_replay` are reported.
- **J3:** a model-sha mismatch reds even when accuracies tie, and the accuracies stay primary. Acked.
- **J4:** pre-data gate on the calibration block. Acked.
- **J5: closed.** `run_task` raises a VOID on a failed reach (:215-217), so it is never recorded as counted. The planted red
  `test_planted_red_an_uncounted_kernel_tick_voids_the_task` makes one uncounted `reservoir.step` and must void. The window
  includes eval's pool steps.
- **J6:** the 2b reason names the eval pool drive. Acked.

## Reviewer B's items I also checked (no objection)
- "observed != fed" voids the task (:204-205).
- Ledger site (i) checks byte equality, with a planted substitution.
- The replay store is in the lake as `REPLAY_STATE` (raw v1 frames), per frozen 8c(ii).

Re-pin every build sha at the final head before the calibration seed, as the A-section says.
