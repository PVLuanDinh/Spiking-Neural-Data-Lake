# G11 fast join (2026-12-17): same law, same draws, same journaled values

Growth option 1 of SCALE-RUN-DESIGN-1216.md section 10, built on main b4480db3 (branch
claude/g11-fast-join-1217). Two O(n k) costs left in one join after the incremental compile:

1. draw_join's coin looped in Python over every sign-matched entry (~n k / 2 rng.random() calls and
   as many Python lists). Now one numpy MT19937 array from the join stream's own state
   (`_mt_stream`): bit-identical values (CPython and numpy legacy RandomState share genrand_res53);
   an unknown state layout falls back to the loop.
2. apply_join's staged params fingerprint lexsorted all n k edges of the patched table. Now read from
   the rows (`_rows_fingerprint`: each row's (pre, q) pairs sorted in the row, O(n k log k)); pools
   with self-edges and leaves still read the table. Disposition of the table read:
   docs/handoff/INCREMENTAL-COMPILE-DESIGN-1205.md, dated note 2026-12-17.

Parity: tests/test_g11_fast_join.py (draw_join == main's loop on a born and a growing pool; dry ==
applied params == the compiled table's fingerprint; fallback; a stray table write still shows).
Lens A (design) CONFIRM WITH CHANGES, lens B (code as built, mutation runs) CONFIRM; folded.

## Cost, cloud 4-core, one thread (FAST-JOIN-1217.json; median of 5 joins after a warm one)

| n | main draw | main apply | main join | new draw | new apply | new join | speedup |
|---|---|---|---|---|---|---|---|
| 1e4 | 0.012 | 0.036 | 0.049 | 0.002 | 0.013 | 0.015 | 3.3x |
| 1e5 | 0.208 | 0.464 | 0.671 | 0.020 | 0.131 | 0.150 | 4.5x |
| 3e5 | 0.627 | 1.833 | 2.469 | 0.059 | 0.426 | 0.485 | 5.1x |

Journaled params identical to main at every join (all 18). For scale: the Dec 16 cloud dev run (code
before the PR 89 batch) measured 6.5 s per join at 3e5; this is 0.49 s. Linear projection at 1e6:
~1.6 s per join (PC 1e6 on the pre-batch code: 16.5 s). What is left in apply is array copies
(grow_array, share_table's O(n) dict copy, the 8 MB-per-1e5 kernel state carry): O(n), no sort.
Not changed: the wake tick's boundary params fingerprint (still a full table lexsort, 3.45 s of 3.98 s at
1e6 on PC) and restart; option 2 (order-free fingerprint) would address the first and is a record
format change.
