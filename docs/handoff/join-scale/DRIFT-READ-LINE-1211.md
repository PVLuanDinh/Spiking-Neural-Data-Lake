# Drift ruling past 1,024: pre-data line (2026-12-11, C+D joint ruling ~06:03Z)

C+D settled the sign-forcing drift past 1,024 units (Freddi et al. 2025's mean-field formula does not
apply to this pool: fixed in-degree k = 8, signed Dale weights, discrete tick with leak 0.9; desk read
~06:00Z). Ruling: accept the drift on the COIN-OFF live path on a measured read. This line fixes that
read before any value is opened. Dev only: throwaway pools, no live brain, no lake.

1. **Static red (item a, built):** `test_coin_off_top_eigenvalue_is_the_born_pools_and_why` (1,024 and
   2,048). Coin off, J is block lower-triangular (no born entry points at a joiner; joiner j hears only
   0..j), so its eigenvalues are the born block's plus the joiners' diagonal. Asserted: that structure,
   every joiner self-weight below the born top eigenvalue (each |u| <= w = 0.25; summed self-entries
   measured), and the top eigenvalue equal to the born pool's (0.410) within 1e-9.
2. **Pools:** make_reservoir(seed), coin-off seed-law joins as the dose read (COL 8:1 signs, join seed
   seed x 10^4 + j, encoder row w_in(recording seed, j + 1)[j]) to N = 1,024, 2,048 and 4,096. Streams:
   E1 rank1 and multi drives, all five input gains, 600 ticks.
3. **Measures, per seed, N, stream and gain:** firing-rate quantiles (0, 10, 50, 90, 100%) of the born
   units and of the joiners, overall and per joiner-to-joiner chain-depth band (depth 0 = hears no other
   joiner; bands 0, 1, 2-3, 4-7, 8+; a band under 5 joiners merges into the band below it, from the
   deepest down, so the deepest band is always gated); the longest chain; reach labels (BORN_FED,
   JOINER_FED, UNREACHED) with UNREACHED units named.
4. **Bar (the gate), fixed now:** at input gain 1.0, joiner p90 <= born p90 + 0.05, in every
   (seed, N, stream) cell, overall AND in every band including the deepest. The 0.05 absolute slack (30
   of 600 ticks) is the only allowance. PASS only if every gated cell holds and every join met the law;
   any breach is FAIL, cells named. Other gains are reported beside, not gated.
5. **Seeds:** 8 fresh dev seeds from the board; one read, no pilot (the read is a gate, not an
   estimate). About 40 s of joins plus reads per seed at 4,096.
6. **Consequence:** PASS lifts JOIN_GROWTH_LIMIT for COIN-OFF joins only, as a precondition, never a go.
   Under the round-2 ruling (Q2) no live join happens until the NOCOIN contrast reads, and each live
   join stays Luan's yes. FAIL keeps the limit at 1,024. The coin path stays held either way (top
   eigenvalue past 1.5 x bulk by 2,048).
7. **Interpretation, not a derivation:** the drift line 0.051 x k (8) ~ 0.41 ~ the bulk eigenvalue reads
   as "mean drive about equal to the bulk fluctuation".

Driver `docs/handoff/join-scale/drift_read.py <out> <seeds>`; reader `drift_read.py --read <out>`
(feed_readout.drift_seed / drift_reading). Reds: tests/test_join_dose.py (depths, band merge, gate).
