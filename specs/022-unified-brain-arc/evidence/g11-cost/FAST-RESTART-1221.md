# G11 fast restart (2026-12-21): same checks, same draw, less work

Branch claude/g11-fast-restart-1221, stacked on PR 132 (fast fingerprint) and PR 126 (fast join),
on main b4480db3. A brain restart that restores a born reservoir record spent, at 1e5, 11 of 18 s in
two full table checks (per-entry BLAKE2b edge digests, rows side and table side) and ~1.2 s per
born draw in per-call random.Random draws.

- Table check, same sums: `_add_edges` packs each slice (_SLICE = 2^20 entries) with numpy, groups
  it by chunk and hashes from one buffer, summing each chunk's digests before one modular add;
  slices run on up to 8 threads when there are several. `table_edge_sums` gathers bundles into
  slices. Memory O(slice).
- One check, not two: a journal restore whose replay already ended in table_check on the same rows
  and table does not run a second replay_structure([]) (only the kernel capture restore ran in
  between; the record-joins path keeps its one check). A replay with no structure rows takes no
  whole-pool snapshot and no recompile (batch_log route "none"); it still checks, and refuses a
  watermark past the rows.
- Born draw, same values: `_lsm_draw_words` reads the MT19937 word stream with numpy (random() =
  genrand_res53, randrange(n) = one word >> (32 - bits) with rejection, uniform = lo + (hi - lo) r)
  and lists the accepted-word chain by pointer doubling; the per-call loop stays the reference and
  the fallback (another sampler, another state layout, a numpy-typed bound, n past 32 bits).
- Lens A (design) and lens B (code, fuzz + mutation runs) on the table check: CONFIRM WITH
  CHANGES (stream the digests, not a list of every one; iterator rows; record-joins red); lens B on
  the draw: CONFIRM WITH CHANGES (operator.index n, numpy bound to the loop, word budget
  2 + 2^bits/n per edge, layout guard, a forced-regrow red). All folded.

## Restart (second make_brain on a scratch lake), cloud 4-core, one BLAS thread

| n | main b4480db3 | table check work | + bulk draw | fingerprint = main |
|---|---|---|---|---|
| 1e4 | 1.56 s | 1.05 s | 0.95 s | yes |
| 1e5 | 11.65 s | 4.38 s | 3.07 s | yes |
| 3e5 | 34.89 s | 11.05 s | 8.36 s | yes |
| 1e6 | 126.05 s | 31.67 s | 24.39 s | yes |

(The PC's 69 s restart at 1e6 on Dec 16 was measured before the PR 89 batch added the restart's
table check; on main today the cloud restart at 1e6 is 126 s.) What is left at 1e6: one table check
(~10 s), the born draw (~4 s), compile and kernel start.

## Peak memory at 1e6 (follow-up, reviewer C L3, 2026-12-21)

The restart was measured in a fresh child process (seed 0, born 1e6, scratch home, 4 cloud cores, BLAS threads 1). ru_maxrss of that process:

| build | restart | peak RSS | fingerprint |
|---|---|---|---|
| main b4480db3 | 101.4 s | 5,572 MiB | 2353663600 |
| this branch | 25.7 s | 3,921 MiB | 2353663600 |

The streamed digests use less memory than main's one-pass digest list. An 8-core PC runs up to 8 slices at a time instead of 4. Reviewer C measured about 81 MiB per slice in flight with tracemalloc (324 MiB for 4), so the PC peak should be roughly 0.3 GB higher. Either way it stays far under the Dec 16 run's 9.4 GB.
