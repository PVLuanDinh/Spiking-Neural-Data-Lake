# Join coin rescale: dated pre-data amendment (r1, 2026-12-11, SIGNED by C and D)

Status: SIGNED by reviewers C and D on 2026-12-11 (~00:17Z) with three conditions, folded below
(r0 was the draft; everything else in r0 was accepted as written). Built after the signature. This amends the join
coin of G3 amendment (d) r2 (PR 23 c393a312), the coin of RULING item A4 as built in
`KernelLsmPool.draw_join` / `_retarget_p`, under AMENDMENT 1's sign forcing. Ordered by C+D on
2026-12-11 (item 2 of their ruling on PR 31 c919c183).

## Why

The coin moves each existing entry whose weight sign matches the joining unit's sign with probability
2/(N+1). That keeps the drawing law (each entry ends at pre = N with probability 1/(N+1)) only while
half the entries match. Under COL's 8:1 mix, AMENDMENT 1 forces entries from joined units to their
(mostly +) sign, so the matched share drifts: 0.553 at N = 511 and 0.653 at 1,023. A + join then
re-points an expected 10.44 entries at 1,023 against the law's 7.99
(docs/handoff/join-scale/CONNECTION-PICKING-CHECKS-1211.md).

## The amended law

1. At each join, with sign s and pool size N (before the join), let M = the number of existing entries
   whose weight sign is s, computed from the pool at join time (np.sign(w) == s over all N rows and k
   slots). Then the coin probability is p = (1 / (N + 1)) / (M / (N k)) = N k / ((N + 1) M).
   Disclosure (C+D condition 2): the rescale restores the EXPECTED COUNT of re-pointed entries,
   N k / (N + 1), not the per-entry law. Only sign-matched entries move, each at p, not every entry
   at 1/(N+1).
2. The join row journals M as `matched` and p as `coin_p`, beside the row's `n` (C+D condition 3). apply_join recomputes M from the pool and
   refuses a row whose `matched` differs (so a replay or rebuild uses the same M, and a pool that
   diverged is refused by name). The stream draws are unchanged in order: row N first, then one
   uniform per matched entry, rows then slots.
3. p > 1 (0 < M < N k / (N + 1)) is REFUSED before any write, by name; a guard, not a cap.
   M = 0 (build fold, CONFIRMED by C+D 2026-12-11 ~00:32Z with conditions): a FIXTURE-ONLY case,
   not a general exemption. Live re-pointing is off and TUNED pools never reach M = 0; Phase B's
   fixtures join such pools (9 tests). The row journals coin_p 0, coin_reason "no_matched_entries"
   and law_met false (every other row law_met true), and replays byte for byte (red
   test_a_zero_match_join_is_named_not_law_met_and_replays_bytewise). Any read counts law_met false
   joins separately or refuses them; it never pools them with law-meeting joins.
4. The coin stays OFF on the live path until read (b) attributes a gain to re-pointing (REPOINT_RULE,
   C+D 2026-12-11). This amendment governs every coin that is tossed: the contrast arms, read (a), the
   test fixtures, and a future live coin if one is ever ruled in.
5. Timing (C+D condition (d)): gated on joins, not size. The rescaled coin lands before the first live
   join at any size above 256, and before any read that tosses the coin past N = 256.

## The reds (C+D condition (c)): they must not pass by luck

- R-EXACT (deterministic; r1 per C+D condition 1, since r0's form held by algebra): on pools grown
  under the test's 8:1 mix (`_join_to`) to N = 512, 1,024 and 2,048, M counted by the TEST from the
  pool's stored w (entries > 0 for a + join, < 0 for a - join, so a zero weight never matches) times
  p read from the code (the journaled `coin_p`) is N k / (N + 1) within 0.05, for a + and a - join,
  and the journaled `matched` equals the test's M. Reds: a planted mutant that miscounts M (born rows
  only, skipping joined rows) fails; the old coin (2/(N+1)) fails (0.87 off at 511, more than 1.0
  past it).
- R-SAMPLED (the law test, re-sized): at N = 512, 1,024 and 2,048, the mean count of old entries
  re-pointed at the new unit over S = 256 join seeds is within tol = 4 sqrt(m / S) of
  m = N k / (N + 1) (tol = 0.707 at m = 8). Power: a deviation of 1.0 fails with probability
  Phi((1 - 0.707) / 0.177) = 0.951 >= 0.95; the false-alarm rate under the law is 6e-5 per size.
  Positive controls on the same seeds: fresh `_lsm_draw` at N + 1 passes; `_BiasedCoin` (twice the
  rescaled p) fails at every size; the coin as built today fails at 1,024 and 2,048.
- R-REPLAY: a row whose `matched` is edited by one is refused by apply_join; a rebuild from journaled
  rows reproduces the pool byte for byte.
- The existing N + 1 law test stays (64 seeds at 257), unchanged.

## Built (2026-12-11)

`KernelLsmPool._matched(sign)`, `_retarget_p(matched)`, `draw_join` journals `matched` and `coin_p`,
`apply_join` refuses a row whose `matched` differs from the pool's. Reds in
`tests/test_recurrent_pool.py` (`test_r_exact_*`, `test_r_sampled_*`, `test_r_replay_*`). A2's
feed-column law (`feed_readout.join_law_feed_column`, `expected_out_degree`) is a frozen law of the
on-hold contrast and keeps A4's 2/(N+1) as its own named coin, `feed_readout._feed_p` (CONFIRMED by
C+D); changing it needs its own amendment, and the contrast cannot run above 256 units without one.
Dated line, digests that move (2026-12-11): none of the cloud-runnable join suites
(recurrent_pool, join_leave, feed_readout, joined_restore, incremental_compile, pool_structure_root,
join_batched_rebuild, record_v4, join_law_feed, phase_b_models, kernel_tick, g9_posed_actor,
kernel_recflag's join tests) pins a value that moved; they pass, except
test_the_header_agrees_across_two_fresh_processes, red on the base too in the cloud (its subprocess
imports another checkout). Pins that run only on Luan's machine were not checked here and go in the
owed log.

## What moves

At the born pool M is close to, but not exactly, N k / 2, so p moves slightly from 2/257 and some coin
outcomes change for a given (unit, N). Every join row drawn after this lands differs from one drawn
before it, and pinned digests over drawn joins move. The builder lists every pinned digest that moves,
by test and value, in a dated line in the same commit, before any other change. No stored row on any
real lake exists (no join has ever been live), so no stored row is invalidated. Rows drawn before the
amendment (no `matched` key) stay readable: apply_join checks `matched` only where the row has it.

## Not changed here

AMENDMENT 1's sign forcing and the mean |J| drift it causes (an owed ruling of its own; live joins stop
at JOIN_GROWTH_LIMIT = 1,024 until it has one); the geometric-skip sampler (LATER, after R-SAMPLED
passes; it needs its own exact-expectation red, a distribution test and a dated line naming every
pinned digest that moves).
