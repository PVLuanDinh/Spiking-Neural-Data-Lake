# b3-intero report: real outcome control arms for the interoceptive ignition test

Worktree b3-intero-1020, branch claude/b3-intero-1020 (base ab2f68c1). Only test file touched: tests/test_interoceptive_ignition.py. This closes Codex bfix4 MAJOR 2 (the old CONSTANT control recomputed both traces and never read the recorded `live_thr`).

## What changed
- `_run(..., salience=None)` replaces the salience the insula hands the brain, per tick (the organ still observes, so its baseline advances). It records `observed` (insula consulted this tick) and `replay_exhausted`; the brain swallows exceptions from `observe` into 0.0, so running out of replay values is flagged, not raised.
- Fixtures `constant_long` (mean of the live salience over consulted ticks, held constant) and `shuffled_long` (live trace permuted, `random.Random(0)`): 200 ticks, seed 0, hermetic module home. Replay values are spent only on consulted ticks (97 of 200).
- `_assert_control_arms_real`, run by `test_the_control_arms_feed_their_signal_through_the_live_consumer` and again by the bar test: same consult schedule as live, no exhausted replay, constant arm equals the live mean, shuffled arm is a non-identity permutation, the recorded `live_thr` equals the law applied to the injected salience and differs from the live arm.
- `test_PREREGISTERED_...`: bar written in the docstring before the control arms were first run: N > max(C, S), D = ticks where (ignited, winner) differs.
- `test_an_exhausted_replay_is_flagged_not_swallowed`: reachable red for the exhaustion guard.
- `_threshold_distance` helper shared with the existing neutering test (same 1e-9 tolerance). TICKS=40 tests untouched; no assert weakened.

## Result (measured, seed 0, 200 ticks, re-measured at the final code)
N = D(live, neutered) = 28, C = D(live, constant) = 0, S = D(live, shuffled) = 0. Bar met.
The outcome is insensitive to the signal's level and timing at this horizon; only the insula's presence changes it. The controls do move `live_thr` (asserted), so C = S = 0 is not an inert injection.

Disclosure: the first run of the bar test used a replay misaligned by the unconsulted ticks (`_assert_control_arms_real`'s predecessor caught it: salience set {0.0, mean} in the constant arm). The bar was not changed; the replay was fixed and the file rerun. The bar passed in both runs.

## Reds
- Old control (pre-fix file copy) passes on 40 rows with live_thr=999, so it never read the threshold.
- The feed-through check fails on a control arm with live_thr tampered to 999.
- The bar test fails when the control is the neutered arm: "bar refuted: N=28 C=28 S=0".
- Exhaustion guard: removing the `|=` flag update makes `test_an_exhausted_replay_is_flagged_not_swallowed` fail.
- A zero constant is a valid constant and passes the feed-through check; `_threshold_distance(...) > 0` covers an inert injection.

## Tests run
- `pytest tests/test_interoceptive_ignition.py --no-cov -p no:cacheprovider -q`: rc=0, 16 passed (OMP_NUM_THREADS=4, NORD_HOME in .lane-tmp). snn_data_lake imported from this worktree; _native pyd sha256 f2108fbfba31a55aceac6d605f1da123ed1eaf37186aa99aaae3925dd9927f8b (not compared against the int3 build: unverified).
- `ruff check .` rc=0; `ruff format --check .` rc=0.

## Process notes
- Review chain (review-code, three polish rounds): security, api-usage, consistency, simplicity, coverage, correctness ran in rounds 1-3 except round-2 security (agent launch denied by the auto-mode classifier; round 1 found nothing and round 2 changed only test code). Peer review (Codex) failed on a usage limit until 2026-10-24; proceeded without it.
- Polish hit its iteration-3 cap with only docstring edits left; accepted without a fourth round (nobody can answer the prompt in a lane).
- No UI surface: preview and smoke-test subagent not run.
- Task tools absent in the lane; steps tracked in notes.
