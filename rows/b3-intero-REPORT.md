# b3-intero report (item d)

Worktree b3-intero-1020, branch claude/b3-intero-1020 (base ab2f68c1). Only file touched: tests/test_interoceptive_ignition.py.

## What changed
- `_run(..., salience=None)`: replaces the insula's returned salience per tick (the organ still observes, so its baseline advances) and records `observed` per tick.
- Fixtures `constant_long` (live mean held constant) and `shuffled_long` (live trace permuted, random.Random(0)), both 200 ticks, seed 0, hermetic module home. Replay values are spent only on ticks where the insula was consulted (97 of 200; earlier ticks hand the brain 0.0 without calling it).
- `test_the_control_arms_feed_their_signal_through_the_live_consumer`: asserts the injected signal is constant / a permutation, and that the RECORDED `live_thr` equals the law applied to the injected salience and differs from the live arm. This closes the Codex bfix4 MAJOR 2 gap (the old control never read `live_thr`).
- `test_PREREGISTERED_...`: bar written in the docstring before the control arms were first run: N > max(C, S), D = ticks where (ignited, winner) differs.
- TICKS=40 tests untouched; no existing assert weakened.

## Result (measured, seed 0, 200 ticks)
N = D(live, neutered) = 28, C = D(live, constant) = 0, S = D(live, shuffled) = 0. Bar met.
Honest reading: the bar passes, but C = S = 0 means the outcome is insensitive to the signal's level and timing at this horizon; only the insula's presence changes the outcome. The test does not claim more than that. Controls do move `live_thr` (asserted), so C = S = 0 is not an inert injection.

Disclosure: the first run of the bar test happened with a replay misaligned by the 103 unobserved leading ticks (the sanity test caught it: salience set {0.0, mean}). The bar was not changed; the replay was fixed (`observed`) and the whole file rerun. The bar passed in both runs.

## Reds
- Old control (pre-fix file copy) PASSES on 40 rows with live_thr=999 (Codex input): gap confirmed.
- New feed-through test FAILS on a control arm with live_thr tampered to 999 ("workspace threshold is not the law applied to the injected salience").
- Bar test FAILS when the control is the neutered arm: "bar refuted: N=28 C=28 S=0".
- Not shown red: an "injection that never reaches the consumer" via a zero constant is accepted by the feed-through test (a zero constant is a valid constant); the `moved > 0` check covers an inert injection.

## Tests run
- `pytest tests/test_interoceptive_ignition.py --no-cov -p no:cacheprovider -q`: rc=0, 15 passed (OMP_NUM_THREADS=4, NORD_HOME in .lane-tmp). snn_data_lake imported from this worktree; _native pyd sha256 f2108fbf...927f8b (int3 build not independently compared; unverified).
- `ruff check .` rc=0; `ruff format --check .` rc=0 (after moving scratch .py out of .lane-tmp).

## Steps not applied / defaults
- TaskCreate/TaskList tools absent in the lane; steps tracked in notes. /finalize steps (polish/review loops) not run as a skill: see below.
- No UI surface: /preview skipped.
