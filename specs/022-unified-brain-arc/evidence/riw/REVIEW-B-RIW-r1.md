VERDICT: FIX FIRST (5 blocking, 8 advisory). Reviewer B, lens: implementation, determinism, scale. Read-only, 2026-12-03.
Read the draft, the diff, the test, the pool, kernel and brain code, and the pilot harness and run JSONs. Nothing
was run, including the tests. Absence claims come from `rtk proxy grep`.

## Blocking

1. BLOCKING: the default-identity proof is circular. `test_default_make_pool_is_byte_identical` compares new code with
new code (a vs b). `_old_w_in` is a re-typed copy of the law, not the parent sha. One percept is not a trajectory, and
neither `_lsm_draw` nor make_reservoir/_drive_reservoir is pinned. The only literal pin in test_recurrent_pool.py is
DRAW_ORDER_CRC32, which covers the grid order, not W_in or phi. I read the defaults as identical: `k_in is None` returns
before any extra stream is drawn, and n=N passes into `_lsm_draw` unchanged. But section 5 claims "unit test on the
parent sha", and this test is not that. FIX: on the parent sha, record crc32 values of `w_in(s)`, of `make_pool` W_in,
pre and w, and of a 200-percept phi chain from `make_reservoir(s)` for 3 seeds. Pin those literals in test_pool_width.py.

2. BLOCKING: section 7 does not match the diff. `set_w_in` does not exist; the method is `replace_encoder`.
`transported_encoder` and `fresh_encoder` still check N_IN, and brain.py is untouched. `apply_join` still checks
`row.shape != (N_IN,)`, and that check is worse than a refusal. A 64-wide row joined to a 700-wide pool passes it. The
pool then assigns `self.pre, self.w, self.n` and fails afterwards at `self.w_in[n] = row`, leaving a half-joined pool.
FIX: decide what this row
widens. Either check every one of those functions against `self.w_in.shape[1]`, with the join refusal placed before
any write and tested, or have section 7 list them as "not widened; refuse a wide pool".

3. BLOCKING: the claim "per-unit drive statistics are the same in every cell" is false. At N_IN 64 the input is
u = clip(c * relu(Px), 0, 1), non-negative, with mean ||u|| = 1.73, so E[u_k^2] is about 0.047. At N_IN 700 the draft's
g(x) is the norm_agn z-score: signed, unbounded, E[u_k^2] about 1. With the same k_in = 64 and N(0,1)/8 weights, the
drive variance differs by about 20x and the sign mix differs too. At g = 4 the width is then confounded with drive
gain, which the VOID rule only catches at the extremes. FIX: register g for 700 as the same clip(c * relu(.)) law,
with c solved on learner speakers so that E[u_k^2] matches the 64 cells (norm target 1.73 * sqrt(700/64)). Report
the per-cell drive SD and spike rate before freeze.

4. BLOCKING: the cost claim is wrong as built, and the row has no compute budget. `drive()` forms `weights * x`, a
concat and a cumsum over n x (n_in + 1), so time and memory per percept are O(N x N_IN), not O(N x k_in). The draw is
also dense. Estimate below, extrapolated from the recorded `seconds` and not measured. Run time rises with probe
feature width: PROJ-ONLY at 256 dims takes about 1,135 s, PROJ at 1,024 about 2,580 s, RAW at 2,800 about 5,000 s,
over about 8,540 recordings. The probe's d x n4 matrix at d = 8,192 is 8,192 x 2,800 float64 = 183 MB, read on every
observe. That puts a 2,048 cell at about 4 h of probe plus about 1.3 h of pool, so about 5 h per run. A seed (4 runs at
2,048 + 4 at 256 + 2 INPUT-ONLY) is about 26 CPU-h, the pilot about 130 CPU-h, and a 3 x n0 cap at n0 = 15 about
1,200 CPU-h on a 28-core box that is already busy. FIX: (a) sum only each row's kept columns in ascending column
order. That is bit-identical, because every dropped term is +-0.0 and adding it leaves a nonzero running sum
unchanged. (b) Correct the text. (c) Register a CPU-hour budget, a per-run `seconds` record and the action taken
when the budget binds. A timing smoke run may precede the pilot.

5. BLOCKING: there is no sha to freeze. The src change is uncommitted, and test_pool_width.py is untracked. FIX:
commit on claude/project-thread-gbg03i with the full gate green. Name that sha in the freeze. Have the harness refuse a
dirty tree and write the src sha, the numpy version and crc32(W_in) per seed and cell into every output JSON.

## Advisory

6. ADVISORY: POOL-FF needs no src change. `make_pool(..., "front_end", window=0, n=, n_in=, k_in=)` lesions at
construction (`_at_boundary` -> `KernelLsmPool.lesion`: w zeroed, table recompiled, in-flight acc zeroed).
`reset_carriers` keeps that zeroed `_syn`, so the lesion survives the per-recording reset. FIX: name this recipe in
section 2 and assert `pool.lesion_record["changed"] == ["w"]` on every FF build. The leak (lambda) still integrates
across frames, so ATTRIBUTION isolates recurrence, not "dynamics".

7. ADVISORY: the harness has to bypass `brain.make_reservoir`, which takes no width and refuses N_IN != 64. FIX:
build every arm through `make_pool("lsm", PD_POOL_CONFIG, reservoir_recording_seed(s), form, window=0, ...)`. Assert
in selfcheck that the (64, 256) carried pool's W_in, pre, w and phi equal make_reservoir's (P4: one factory).

8. ADVISORY (Q3): no hard-coded 256 in kernel_tick.py or kernel_state.py (sized from `self.n`). No fix needed.

9. ADVISORY: determinism. The fan-in stream is prefix-stable in n at fixed n_in, and the test shows 20 rows vs 40.
It relies on `Generator.choice`, and numpy, which is unpinned in pyproject, promises no Generator stream stability
across versions. FIX: pin the numpy version in the freeze along with the per-seed crc32(W_in). Note also that the
registered law spends n x n_in normal draws to keep n x k_in values. The future sparse store cannot get cheaper than
O(N x N_IN) RNG work without changing the law. If that matters at 10^6, draw the k_in values from their own stream
now, before the law freezes. The default is unaffected.

10. ADVISORY: scale ceilings the draft misses.
(a) The probe readout, not W_in, is the first ceiling. Features are 4N wide, and d x n4 is 9 GB at N = 10^5.
(b) drive() allocates two n x (n_in + 1) temporaries per percept.
(c) `apply_join` regrows W_in through `tolist()`, which is O(N x N_IN) Python objects per join.
(d) `_lsm_draw` is pure-Python `random` and not prefix-stable in n: the 2,048 pool is not the 256 pool grown.
Disclose (d) in section 9.

11. ADVISORY: probe capacity is unequal across arms. One n4 = 2,800 probe receives 8,192, 2,800, 1,024 or 256 dims.
POOL-FF controls for this only at equal N. FIX: name the feature width beside each primary difference, and run the
PLANTED IDENTITY stub at N = 2,048 (zero-padded to 8,192), not only at the input width.

12. ADVISORY: the "planted 65th nonzero" in test_fixed_fan_in_rows_and_prefix_stability tests only np.count_nonzero.
FIX: add a `fan_in_ok(w, k)` check that the harness calls on every build, and test that it fails on the planted row.

13. ADVISORY (P3/P2): the new parameters have no live caller, since the brain passes none. Landing them on main before
a pass is the "reachable but not charging" shape. FIX: keep the commit on the row branch, merge only for a passing
cell together with the brain-side wiring, and revert on a NULL. P2 holds (k_in == n_in is the dense law). All new
text is ASCII-only.
