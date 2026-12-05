# Pool structure root (fingerprint v5): design note r1 (2026-12-05)

UNCERTIFIED, draft PR 31, design only: no code until reviewers C and D rule. Asked by the
coordinator (19:34Z) as the record-format row both reviewers named the real scale fix
(JOIN-SCALE-NOTE-1205.md "Owed at scale"; owed log lines of 2026-12-05). Weighed against Luan's
goal of millions to billions of units.

## 1. Problem today (measured, fixture pools, k = 8, cloud box, docs/handoff/join-scale/fp.py, rows fp-1205.jsonl)

| n | params fingerprint (CRC) | compile | grow pre/w/w_in by list round trip | numpy concatenate |
|---|---|---|---|---|
| 2,560 | 8.2 ms | 11 ms | 11 ms | 0.6 ms |
| 25,600 | 102 ms | 98 ms | 112 ms | 6.4 ms |
| 102,400 | 424 ms | 446 ms | 619 ms | 16 ms |

A join pays the CRC twice before (b) and once after it, one compile, and one grow: about 0.8 s at
25,600, all linear in N. Extrapolated linearly: about 3 s per join at 10^5, 30 s at 10^6, 8 hours
at 10^9. The CRC is 32 bits, covers `pre`, `w` (and `self_w`) plus the compiled edges, and NOT the
encoder rows, Dale signs, model ids or the left set. A transaction also scans every ledger event
several times (`ledger.events()` re-reads the lake class each call: hold lookup, join rows,
`pre_transaction_joins`, replay), so its cost grows with the lake's history, not the pool.

## 2. Proposal: an additive per-row root

**Row digest.** For unit i, `d_i = BLAKE2b-256("sndl.pool.row.v1" | i | canonical row bytes)`, read
as a 256-bit little-endian integer. The canonical row is fixed in the spec, not the in-memory dtype,
so a later move to int32 sources or float32 weights does not change a root:
`pre[i,:]` int64 LE, `w[i,:]` float64 LE (the exact stored weights), `self_w[i]` (float64 per
delay; absent = zero length), `w_in[i,:]` float64 LE (64 values; absent = zero length), Dale sign
int8, model id uint8, left flag uint8.

**Root.** `R = sum_i d_i mod 2^256`, plus the unit count n. The sum is order free, so a change to
rows S costs `|S|` digests: subtract the old row digests, add the new ones. A join touches row N
plus the r rows whose entries it re-points (r is 8-16 at k = 8); a leave touches the same set back.
So proving a join or leave is O(k * r), independent of N. Measured: 70-76 microseconds per
join-sized update (13 row digests) at 2,560, 25,600 and 102,400 alike.

**Why additive and not a Merkle tree.** A Merkle tree localises a mismatch and has a
collision-resistance proof, but needs 2N stored hashes (64 GB at 10^9) and O(log N) updates. The
additive sum keeps 32 bytes of state. Its known weakness is an attacker who chooses rows to hit a
target sum (Bellare-Micciancio AdHash: secure only with a large modulus and a keyed or strong
digest); our threat is corruption and replay bugs, not an adversary, and 2^256 with BLAKE2b digests
is far past accidental collision. Localisation comes from (3) instead.

**Chunk sums (optional, recommended).** The same sum per chunk of 4,096 rows, kept beside R (8 KB
per 10^6 units, 8 MB per 10^9). A mismatch names the chunk; the chunk's rows are then compared one
by one. Builder's choice, for C+D: chunk size 4,096.

**What it covers that the CRC does not:** encoder rows, Dale signs, model ids, the left set, and
every row by index. **What it does not cover:** the compiled table (bundles, quantised q). The
table is a pure function of the rows; its correctness becomes a compile-determinism audit (the
final battery compiles from rows and compares with the live table), not part of every join's proof.

## 3. Where it sits in the record

The reservoir record is the D3 thread's (record v4 on PR 38 / follow-ups PR 47). Proposed v5, key
names to agree with that thread before any code:

- record member `structure_root = {"scheme": "adhash256-blake2b-row.v1", "n": N, "root": hex,
  "chunk": 4096, "chunks": [hex, ...]}` beside `structure_watermark` (count of structure rows applied
  at flush). The watermark says how far the replay goes; the root says what the pool is there.
- every join and leave row (and a committed encoder swap) carries `root_after` (hex) and
  `rows_touched` (the row indices it changed). `params` (the CRC) is no longer written on v5 rows.

## 4. Restart without a whole-pool pass per row

1. Build the born pool (one O(N) pass, unavoidable: the weights must be loaded). Its root is
   computed in the same pass (streamed, about 2.9 microseconds per row in Python today, 0.9 per row
   as chunk hashes).
2. Replay every v5 row: apply its edit, update R by its `rows_touched`, compare with `root_after`.
   Every row is checked in O(k * r), so the batched replay's "middle row only seen by the audit"
   limit (test_a_wrong_middle_row_params_pass_the_batch...) disappears for v5 rows.
3. Compile once at the end (the batched path, already built).
4. Compare R (and chunk sums) with the record's `structure_root` at the watermark row, then load
   carriers, as the v4 restore order says.

## 5. Ledger index

One scan at boot builds an in-memory index `(kind, pool tag, unit_id) -> [row positions]`, updated
by `record_event` on append. Hold lookup, join rows of a pool, pre-transaction joins and replay
become index reads. The ledger belongs to G3's growth_loop (Ledger, one writer per lake, P2), so the
index is that owner's change; this note only states the need and the interface.

## 6. Migration from CRC rows

No dual period on the live path (writing the CRC per row is the cost being removed). A pool's
legacy rows (with `params`, no `root_after`) replay as today, checked by CRC at the batch end (one
O(N) pass at boot). The first v5 flush writes a `structure_root_anchor` row: the root over the pool
as replayed, at the current watermark. Rows after it carry `root_after`. A v4 reader meeting a v5
row or member refuses it by name. The anchor row is reversible in the ledger sense (a later replay
recomputes and compares it).

## 7. Cost at scale (extrapolated, single core, Python as measured)

| | today per join | v5 per join | v5 boot root |
|---|---|---|---|
| 10^5 | ~3 s | ~0.1 ms prove + compile O(N) | ~0.3 s |
| 10^6 | ~30 s | ~0.1 ms prove + compile O(N) | ~3 s (1 s chunked) |
| 10^9 | ~8 h | ~0.1 ms prove + compile O(N) | ~50 min (15 min chunked); a native hash loop if P5b measures it better |

The proof stops being the wall; the compile and the array growth remain O(N) per join (section 8).

## 8. Still owed after v5 (not designed here)

- Incremental compile: a join adds unit N's bundles and moves r entries; today the whole table is
  rebuilt (about 4 s at 10^6 per join, an hour at 10^9). Needed before 10^6.
- Array growth: replace list round trips with capacity-doubling arrays (amortised O(k) per join;
  numpy concatenate is already about 17x cheaper than the list path at 25,600).
- Memory form at 10^9: int64 sources and float64 weights are 128 GB for k = 8, the 64-wide float64
  encoder 512 GB. The canonical row bytes in section 2 are fixed so that this can change without
  changing roots.
- Compile-determinism audit in the final battery (section 2).
- The row-by-row audit stays for legacy CRC rows.

## 9. Ask

C+D: rule on (a) the additive root over a Merkle tree, (b) the canonical row bytes and what is
covered, (c) chunk sums at 4,096, (d) v5 placement (member + `root_after` on rows, no CRC on new
rows) and the anchor-row migration, (e) the ledger index as a G3 owner change. Key names go to the
D3 thread (record owner) before any code.

## 10. Round 1 (C+D, 2026-12-05 ~20:45Z): r1 changes, superseding r0 where they differ

**Agreed by both.**

1. *The root is maintained, not measured.* A row changed outside `rows_touched` (an apply bug, a
   direct write to `pool.w` / `pool.pre`, a memory fault) would pass forever. So:
   - chunk sums are REQUIRED, and the root is the sum of the chunk sums;
   - the apply path derives the touched rows itself, and replay refuses a row whose changed rows
     differ from its journaled `rows_touched`;
   - restore re-digests the loaded arrays in full (the one O(N) boot pass, section 4 step 1), then
     replays only the tail after the record's watermark;
   - red: a planted change to an unlisted row must be caught (at replay and at the restore
     re-digest).
2. *Header digest* for the pool-level terms the row sum drops: scheme, n, k, pool config (lambda, g,
   T_in, window), delays, the model table. The record's root is (header digest, chunk-sum root).
3. *Canonical bytes:* negative zero is written as zero; NaN is refused; unit indices are permanent
   (a left unit keeps its index and row).
4. Chunk size 4,096 is fine; chunk sums are stored as binary (hex in JSON would be about 16 MB per
   flush at 10^9 units).
5. The ledger index is G3's change; its on-disk form is owed before 10^6 joins.
6. No owner value in the format. Luan's own yes, in the one combined restart ask: the first live
   flush that writes the new record (older builds then refuse it; backup and rollback named), any
   real-lake record migration, and any change to stored weight precision.

**D's additions, flagged for C's agreement.**

7. A length or tag per field in the canonical row, so an absent `self_w` and an absent encoder row
   cannot hash alike.
8. The unit id in joined rows' digests.
9. A static red that every stored array the compile reads is in the row (per-entry delays and
   per-unit model parameters are not listed in section 2 yet).
10. "Memory form can change without changing roots" holds only for lossless changes; a move to
    float32 weights needs its own anchor row.
11. Owed line: a join still costs two whole-pool copies, a full compile and a held read, so at 10^9
    joins must be applied many units per transaction.

**Open for round 2 (blank until ruled).**

- (1) Placement: fold `structure_root` into v4 before v4's first writer (D) / v5 beside v4 with an
  anchor binding the legacy CRC, row count and watermark (C): ____
- (2) Re-measurement schedule: touched chunks recomputed at each flush plus a rotating set past a
  size threshold (D) / a fixed number of chunks scrubbed every sleep (C): ____
- (3) Compiled table: a table digest at flush compared after the boot compile (D) / a per-chunk table
  audit in the scrub (C): ____
