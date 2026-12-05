# Incremental compile + per-chunk table audit: design note r0 (2026-12-05)

UNCERTIFIED, draft PR 31, design only: no code until reviewers C and D rule. Owed by the v5 design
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
(average out-degree k): estimated well under a millisecond at any N, independent of N. Not measured
yet; the build measures it.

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

## 4. Kernel state growth

Replace the list round trips with capacity-doubling arrays: each state array and accumulator is
allocated with spare capacity and exposes a view of the first n entries; a join writes entry N and
moves the view; capacity doubles when full (amortised O(1) per join; one O(N) copy per doubling).
`grow_rows` stays the definition of what a new row holds (zero feed row etc.); the arrays only change
how it is stored. Red: after a join chain the state arrays equal today's grown arrays byte for byte,
and `fingerprint()` is unchanged.

## 5. Per-chunk table audit (replaces the flush table digest; v5 section 11 item 3)

For a chunk of 4,096 target rows, the scrub reads each target's segments directly: the sources are
row i itself (and i for its self edges), so the rows ARE the reverse index for a k-table. r1 of the v5
note proposed a separate reverse index kept by the compile; this note proposes that it is not needed
for the k-table, since a separately kept index would itself need auditing. C+D to rule. The scrub
compares an order-free sum of edge digests `H(target, source, q, delay)` read from the table with the
same sum computed from the rows (weights quantised by the same helper as the compile). Cost O(chunk x
(k + log out-degree)).

**Edge-count check.** Reading through the rows never visits an entry whose post is i in a bundle of a
source that row i does not list (a stray extra edge). So the scrub also counts entries per source
chunk: the bundles of sources in chunk c hold `sum len(posts)` entries, compared with a maintained
out-degree array `outdeg[p]` summed over the chunk. `outdeg` is updated by the patch from the touched
rows, and is checked in full against the rows at boot (inside the boot pass that already re-digests
every row). A stray edge then shows as a count mismatch in its source's chunk. Cost O(bundles of the
chunk's sources).

**Retirement.** When this audit lands, the flush table digest retires (v5 r1: joins are refused past
10^6 units until then).

## 6. Cost (single core, Python, k = 8)

| | full compile per join (today) | patch per join (estimate) | per-chunk audit per chunk (estimate) |
|---|---|---|---|
| 10^5 | ~0.45 s | < 1 ms | ~0.1 s |
| 10^6 | ~4-5 s | < 1 ms | ~0.1 s |
| 10^9 | > 1 h | < 1 ms | ~0.1 s |

The boot pass stays O(N) (load, re-digest, compile once, outdeg check). Joins per transaction at 10^9
(many units per transaction, v5 item 13) are unaffected by this note.

## 7. Not here

No record-format change and no live-brain change: the patch produces the same table the full compile
does. The memory form at 10^9 (int32 sources, quantised weights, the encoder) is a separate row. The
native row-digest loop (before about 10^7) is owed under P5b.

## 8. Ask

C+D: rule on (a) segment patching from rows with the byte-identity red as the one-compiler guard,
(b) rows as the reverse index (no separately kept index) for the per-chunk audit, (c) the outdeg
edge-count check verified in full at boot, (d) full compile kept at boot, patching for live joins and
leaves, (e) capacity-doubling state arrays.
