# Incremental compile + per-chunk table audit: design note r1 (2026-12-05)

UNCERTIFIED, draft PR 31, design only: no code until reviewers C and D confirm r1. r1 folds C+D
round 1 (all five items agreed; (c) replaced by the edge-digest sum, section 5). No record change, no
live change. Owed by the v5 design
(POOL-FINGERPRINT-V5-DESIGN-1205.md sections 8 and 11 item 3): needed before 10^6 units, where joins
are refused until the per-chunk table audit exists. Weighed against Luan's millions-to-billions goal.

## 1. Today

`apply_join` and `apply_leave` rebuild the whole delivery table with `compile_bundles` (kernel_tick.py,
"THE ONE BUNDLE COMPILER"): quantise every weight, lexsort every edge by (pre, partition, delay, post),
cut bundles keyed (pre, partition, delay) holding (posts, q), then `by_pre`. O(E log E), E = n k plus
the autapse self edges. Measured per compile (k = 8, docs/handoff/join-scale/fp-1205.jsonl): 11 ms at
2,560, 98 ms at 25,600, 446 ms at 102,400; linear extrapolation: about 4-5 s at 10^6 and over an hour
at 10^9, per join. The kernel state arrays (v, thr, refrac, last_spike, sign, model, per-partition
acc, fired) are also regrown by list round trips each join: O(N).

## 2. What a join or a leave changes in the table

A k-table row i lists unit i's incoming entries: source `pre[i, c]`, weight `w[i, c]`, delay 1. So
the edges into target i are exactly row i. A join of unit N changes: row N (k new entries into N),
and r existing entries (i, c) re-pointed from their old source to N (r is 8-16 at k = 8). A leave
hands those entries back and zeroes row N. On an autapse pool, unit N may add its own self edges
(delays 2-3) and a leave drops them. Every changed edge is therefore in a touched row; the touched
rows are already derived by the apply path (`rows_touched`, v5 library).

## 3. Proposal: rebuild only the touched (source, target) segments

Inside a bundle the posts are sorted, and equal posts keep slot order (lexsort is stable over the
row-major edge index). So the entries of bundle (p, i % P, 1) whose post is i form one contiguous
segment, and its content is a pure function of row i: `[q(w[i, c]) for c in slots where pre[i, c] ==
p]`, in slot order. For each touched row i and each source p that row i held before or holds after
the change, the patch:

1. finds the segment by `searchsorted` on the bundle's posts (O(log out-degree));
2. replaces it with the segment recomputed from row i (O(k));
3. creates a bundle that becomes non-empty and deletes one that becomes empty, and keeps `by_pre[p]`
   sorted by (partition, delay), as the full compile leaves it.

Autapse self edges are bundles (i, i % P, d), one per delay, patched the same way from `self_w[i]`.
Cost per join: about (k + r) segments, each O(k + log out-degree) plus the bundle array shift
(average out-degree k): estimated well under a millisecond at any N. MEASURED at the build
(2026-12-05, docs/handoff/join-scale/tx-cost-1205.jsonl): 9-17 ms wall (3-5 ms profiled; the rest
is GC noise), roughly flat in N from 2,560 to 102,400; the estimate was wrong.

**One compiler (P2).** The patch must not become a second compiler that drifts. Proposed: factor
`compile_bundles`' quantisation and refusals (parallel arrays, endpoints in range, delay >= 1 and <=
max_delay) into helpers both paths call, and keep `compile_bundles` as the reference. Red, on join
and leave chains, with a leave between joins, on an autapse pool, at P = 1 and P > 1: the patched
table equals a fresh `compile_bundles` of the same rows exactly (same keys, same posts and q arrays
byte for byte, same `by_pre` lists). The bundles dict's insertion order may differ; a static red
shows no consumer iterates `bundles` in dict order (`_live_edges` and `in_flight` sort today).

**Batched replay.** The batched replay (already built) defers one full compile to its end; with the
patch it can instead patch per row (each O(k)) and never run the full compile. Rule proposed: at
restart the full compile stays (one O(E) pass, part of the unavoidable boot pass); live joins and
leaves patch.

**Round 1 conditions (C+D, r1).**
- The patch runs on the sleep-transaction copy, never on the live pool.
- Autapse spikes in flight at delays 2-3 under bundles the patch changes or deletes follow the rule the
  full compile enforces today. Red: a spike held in flight across a join (and across a leave) is
  delivered exactly as after a full compile.
- The patch refuses any change to a table-wide value (a delay above the table's `max_delay`, which
  needs new ring sizes; a `frac_bits` change) and falls back to a full compile, logged. Red per case.
- D verified the precondition: `compile_bundles` quantises q = rint(w * 2^frac_bits) with a fixed
  `frac_bits`, so a segment recomputed from row i is exact.
- Red chains also include a join re-pointing an entry an earlier join already re-pointed, and a leave
  in the middle of a chain.

## 4. Kernel state growth

Replace the list round trips with capacity-doubling arrays: each state array and accumulator is
allocated with spare capacity and exposes a view of the first n entries; a join writes entry N and
moves the view; capacity doubles when full (amortised O(1) per join; one O(N) copy per doubling).
`grow_rows` stays the definition of what a new row holds (zero feed row etc.); the arrays only change
how it is stored. Red: after a join chain the state arrays equal today's grown arrays byte for byte,
and `fingerprint()` is unchanged.

Round 1 conditions (C+D, r1):
- Red: nothing holds a stale reference or view across a doubling, including the kernel's partition
  workers and every caller.
- Pool copies (the transaction copy, the at-rest probe) take the live view only; if any copies the
  capacity, its up-to-2x peak goes in the scale line.
- The record and the fingerprint serialise the live view only, never the capacity.
- Scale note: a transaction still copies the whole pool (O(N) per transaction); the patch does not
  remove that.

## 5. Per-chunk table audit (replaces the flush table digest; v5 section 11 item 3)

For a chunk of 4,096 target rows, the scrub reads each target's segments directly: the sources are
row i itself (and i for its self edges), so the rows ARE the reverse index for a k-table. r1 of the v5
note proposed a separate reverse index kept by the compile; this note proposes that it is not needed
for the k-table, since a separately kept index would itself need auditing. C+D to rule. The scrub
compares an order-free sum of edge digests `H(target, source, q, delay)` read from the table with the
same sum computed from the rows (weights quantised by the same helper as the compile). Cost O(chunk x
(k + log out-degree)).

**Edge-digest sum (r1, settled by C+D; replaces r0's out-degree count).** Per source chunk, keep an
order-free edge-digest sum over (source, target, q, delay), with q quantised exactly as the compile
does, one digest per entry, so repeated entries stay distinct (the sum is additive mod 2^256 as in v5,
so two equal entries add twice rather than cancel). It is updated from the touched rows in O(k) and
checked in full at boot against both the rows and the compiled table. No separate out-degree count.
Slot and raw weight are left out because the compiled table stores neither.

Reading through the rows never visits a stray entry (post i in a bundle of a source that row i does
not list); the per-source-chunk sum, read from the table's bundles of the chunk's sources, does.

Limit (stated): the sum is maintained by the same patch that writes the table. So the scrub covers
writes outside the patch; the byte-identity red covers patch bugs in tests; and the boot pass covers
both, once per restart.

Losing position, recorded: D's out-degree count with a stated limit. Not chosen because a count misses
a stray edge paired with a missing one, and a wrong weight or delay.

**Retirement.** When this audit lands, the flush table digest retires (v5 r1: joins are refused past
10^6 units until then). From then on the scrub is the runtime guard, not only the tests.

**Boot (r1, d).** The full compile at boot also feeds the table-vs-rows check (rows' sums vs the
compiled table's sums, per chunk), so each restart proves they agree.

## 6. Cost (single core, Python, k = 8)

| | full compile per join (today) | patch per join (estimate) | per-chunk audit per chunk (estimate) |
|---|---|---|---|
| 10^5 | ~0.45 s | 9-17 ms wall (measured to 10^5, flat) | ~0.1 s |
| 10^6 | ~4-5 s | 9-17 ms wall (measured to 10^5, flat) | ~0.1 s |
| 10^9 | > 1 h | 9-17 ms wall (measured to 10^5, flat) | ~0.1 s |

The boot pass stays O(N) (load, re-digest, compile once, edge-digest check against rows and table). Joins per transaction at 10^9
(many units per transaction, v5 item 13) are unaffected by this note.

## 7. Not here

No record-format change and no live-brain change: the patch produces the same table the full compile
does. The memory form at 10^9 (int32 sources, quantised weights, the encoder) is a separate row. The
native row-digest loop (before about 10^7) is owed under P5b.

## 8. Decided (C+D round 1, 2026-12-05 ~21:00Z)

(a) segment patching from rows with the byte-identity red as the one-compiler guard, plus the section
3 conditions; (b) rows as the reverse index, no separately kept index (D withdraws the reverse-index
wording it signed in v5 r1); (c) per-source-chunk edge-digest sum (section 5), not an out-degree
count; (d) full compile at boot feeding the table-vs-rows check, patching for live joins and leaves;
(e) capacity-doubling state arrays with the section 4 conditions. Build waits on C+D confirming r1.

## 9. Built, and the plan change for (e) (2026-12-05 ~22:00Z, C+D agreed)

Library at PR 31 2490c3d8 + lows d4ffa40f (confirmed). Measured a transaction (tx-cost-1205.jsonl,
single core, k = 8, seconds at 2,560 / 25,600 / 102,400): pool deepcopy 0.035 / 0.25 / 1.00, of which
the table's deepcopy 0.017 / 0.19 / 0.85; full compile 0.015 / 0.10 / 0.45; apply_join 0.033 / 0.47 /
1.89 (list round trips ~0.6 at 10^5); kernel state rebuild 0.0003 / 0.002 / 0.016. So:

- (ii) built (0abe58e4, confirmed): growable.grow_array replaces the list round trips, byte-identical.
- Capacity doubling: OWED, trigger = copy-free transactions (until then the copy's O(N) dominates).
- (i) shared read-only bundle arrays (own sha): every compiled or patched bundle array is read-only;
  a pool copy shares ONLY the bundle arrays (shallow bundles dict, fresh by_pre lists); pre, w, w_in,
  self weights and kernel state stay deep-copied. Reach: every KernelLsmPool deepcopy takes this path
  -- the sleep-transaction copy, posed forks (readout/posed_problem.reservoir_fork) and the at-rest
  probe. The one no-shared-memory red (tests/test_recurrent_pool.py, the copy's bundles share no
  memory) was changed on purpose with the reason written beside it; two planted live-write reds now
  rebind a re-weighted copy instead of writing in place. Scale note: a reservoir learning rule that
  writes weights needs real copy-on-write; the read-only flag makes that announce itself.

Wiring (619ec98f, C+D confirmed): live joins and leaves patch; a restart replay ends with the table
vs rows check and starts the maintained edge sums. A pool that has never been restarted carries no
maintained edge sums (`_edge_sums` is None until a replay), so until then its joins and leaves are
checked only by the params fingerprint.

Dated note 2026-12-17 (G11 fast join, branch claude/g11-fast-join-1217; lens A+B reads): a live
join's staged params fingerprint is now read from the ROWS (`_rows_fingerprint`: each row's (pre, q)
pairs sorted in the row), not by a lexsort over the patched table's n k edges; same value, same
journaled `params` (parity reds, tests/test_g11_fast_join.py). Pools with self-edges and every leave
still read the staged table. So the join no longer reads the table: a wrong patch or a stray table
write is caught by the reservoir record's `params_crc` (read from the table at save, checked at
restore, engine/brain.py), by `table_check` after every restart replay, and by the diagnostic
`frozen()` (its boundary is now the rows' value, so a table fault shows there; before, it was
absorbed into the boundary). Lost: (a) naming the join at which a table fault entered; (b) a table
fault made after the last save and before a crash is healed at restart (rebuilt from rows) rather
than refused. For C+D to acknowledge; no plan or record amendment (journaled values unchanged).

Dated note 2026-12-21 (G11 fast fingerprint, branch claude/g11-fast-fingerprint-1221; lens A+B
reads): the live edges' term of params_fingerprint() and fingerprint() is computed by
`_edges_crc`, the same value as `_crc_arrays(_live_edges())`. The sort is one np.sort of a packed
int64 (post | pre | q - min q; lexsort when over 63 bits), and the edge bodies' crc32s are kept per
table object (a weak map, a few ints per table) and folded in by zlib.crc32_combine. A kept entry is
served only while the table's bundles dict holds the same keys and the identical bundle objects in
the same order. INVARIANT this rests on: bundle arrays are read-only (item (i) above), so every
table write rebinds a bundle or adds/drops a key and misses. A future rule that writes bundle arrays
in place (the copy-on-write note in (i)) must also drop the table's `_EDGE_CRC` entry. The only
writable bundle arrays today are the test plants' rebound copies.

Dated note 2026-12-21 (G11 fast restart, branch claude/g11-fast-restart-1221; lens A+B reads): the
restart check of r1 (c)/(d) runs ONCE per restore. A journal restore's replay ends in table_check;
when no later rows follow, restore_reservoir no longer calls replay_structure([]) a second time on
the same rows and table (the kernel capture restore between them writes carriers only). The sums
are the same values, hashed per slice from one buffer on threads (evidence/g11-cost/
FAST-RESTART-1221.md). A replay with no structure rows skips the batched route's snapshot and
recompile, so on that route a table that disagrees with its rows is refused, not recompiled away.
