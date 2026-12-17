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

**Additions (D's, agreed by C in round 3).**

7. A length or tag per field in the canonical row, so an absent `self_w` and an absent encoder row
   cannot hash alike.
8. The unit id in joined rows' digests.
9. A static red that every stored array the compile reads is in the row (per-entry delays and
   per-unit model parameters included).
10. "Memory form can change without changing roots" holds only for lossless changes; a move to
    float32 weights is a precision change with its own anchor row (and Luan's yes, item 6).
11. Permanent unit indices (item 3) and the planted unlisted-row red (item 1) stand.
12. Chunk sums are a second, binary file; its digest and length sit in the record; restore refuses
    a mismatch by name.
13. Owed: a join still costs two whole-pool copies, a full compile and a held read, so at 10^9 joins
    are applied many units per transaction. Bisect rule for that batch's held read: if the batch's
    after-read loses a held item, split the batch in halves and stage and read each half on its own
    copy, recursing into every half that loses; the units whose single-unit staging loses an item
    are held (one hold row each); the rest commit only after one more combined read of exactly that
    rest loses nothing (else bisect again). Reads per culprit are at most 2 log2(m) + 1.

## 11. Decided (C+D, round 3, both signed): the three open items

**(1) Placement.** The root goes in its own version, **v5**, beside v4; v4 is not reopened. An
anchor row binds the legacy CRC, the legacy structure-row count and the watermark. That
"watermark" is v4's `structure_watermark` (same meaning, same key), not a new key; and
`rows_touched` (row indices one structure row changed) is unrelated to v4's `until_rows` (D3 thread,
no key clash found). The live writer
goes from v2 straight to v5 when the branches meet: one format step on the real lake. The v4 reader
stays for dev records only. Checked fact: no reservoir record of ANY schema (v2, v3 or v4) has been written on Luan's real home:
checked read-only on Luan's machine by the "Track battery-owed list" device thread, 2026-12-05 ~19:50Z
(brain_lake.bin 3,456,242,033 B, last modified 2026-10-15, before D14; a size-and-mtime-identical copy
scanned: 7,998,985 frames, 25 state frames, 0 reservoir_pool frames, no d14.reservoir.vN string). So
the first live flush on any new build writes the first reservoir record ever on the real lake. Losing: fold the root into v4.

**(2) Re-measurement.** One mechanism, the scrub: every sleep, at every size, no threshold. Order:
the chunks touched since the last flush first, then a rotation over the rest. The record states the
bound in sleeps (every chunk re-digested within ceil(chunks / chunks-per-sleep) sleeps). A scrub
mismatch names the chunk, raises the fault latch, and refuses further joins until resolved.
Losing: a separate flush-time recompute with a size threshold.

**(3) Compiled table.** Now: a table digest is kept at flush and compared after the one compile at
boot. It costs a full table pass per flush (about the compile's cost: 0.45 s at 10^5 units, about 4-5
s at 10^6). It retires ONLY when the per-chunk table audit lands (C+D r1 fix): a pool may not grow
past 10^6 units without that audit, so joins are refused past 10^6 until it exists (section 8
already needs the incremental compile before 10^6). The per-chunk audit lands in the same row as
the incremental compile and replaces the flush digest. Reading one chunk's edges without a full table pass: the table is grouped by source unit,
while a chunk's rows list each target's incoming entries, so the incremental compile keeps a reverse
index target unit -> its k (bundle, slot) positions. The scrub reads, for the chunk's targets only,
the compiled (source, q, delay) entries through that index (O(chunk x k)), forms an order-free sum of
edge digests keyed by target, and compares it with the same sum computed from the chunk's rows
(weights quantised as the compile quantises them). A write to the table outside the compile then
shows as a mismatch, which a maintained side sum alone could not show. Because the audit reads
through the reverse index, an extra edge that no target's index points at is never visited; so the
scrub also checks the table's total edge count against the rows' (D). Losing: the final battery
alone until the incremental compile.

**Luan's own yes** (also in JOIN-CALLER-BATTERY-OWED.md), in the one combined restart ask: the live
writer's step from v2 to v5 on the real lake, any real-lake record migration, and any change to
stored weight precision.

Where the record lives: not a file. RESERVOIR_STATE ("reservoir_pool.json", brain.py) is written by
save_state as a named tag-07 STATE frame inside brain_lake.bin (home.py). The chunk sums go in a
second named STATE frame in the same lake ("reservoir_chunks.bin", binary, 32 bytes per chunk); the
record frame carries that frame's digest and length, and restore refuses a mismatch by name.

Rollback (C+D r1 lows, rewritten for the lake frame), designed so nothing learned is dropped:
- Before the step: a backup copy of brain_lake.bin, kept for disaster only.
- Rollback does NOT restore the lake. The lake is append-only and every row and frame written after
  the step stays. Rollback is: boot the previous build on the same lake.
- The previous build reads only v2: it refuses a v5 reservoir frame by name and boots the born pool
  fresh (today's "refused: fresh pool" path; and today no reservoir record exists at all, so this is
  where the real lake already is). The cost is the carriers (running state) starting at rest; with
  no join applied, the born pool is the whole structure, so nothing learned is lost.
- The previous build refuses v5 join and leave rows by name, never skips them (a v5 row has no
  `params`; today's replay refuses it: "has no params"). The anchor row is a new kind, passed over
  like any non-structure kind; it carries no pool change.
- So rollback keeps everything as long as the lake holds no v5 join or leave row. Joins stay off the
  live brain until the answers re-read exists, so the step is taken with joins off and that window is
  open. Once a v5 join or leave row exists, the previous build refuses to boot on the lake, and
  going back would mean dropping those rows: the ask to Luan says this in those words, since never
  forgetting is the fixed rule.
- Carried with this (D, owed log): Brain._restore_reservoir's catch-all must let host faults through.

Key names (`structure_root`, `root_after`, `rows_touched`, `structure_root_anchor`, the chunk-sum
file name) are agreed with the D3 thread (record owner) through the coordinator before code. Code
starts once C+D confirm this r1.

## 12. Library as built (PR 31) and the C+D fold on ef84460a

- Re-measured with the REAL `canonical_row` / `row_digest` (docs/handoff/join-scale/fp_real.py, rows
  fp-real-1205.jsonl): 17-22 microseconds per row in Python (the 2.9 of section 4 came from the
  simplified fp.py). So a full root: about 0.55 s at 25,600, about 20 s at 10^6, about 5-6 hours at
  10^9 on one core; a join-sized update (about 13 rows) about 0.3 ms. A native row-digest loop is
  owed before about 10^7 units, under P5b's measured-improvement rule.
- `header_digest` uses explicit types (`_header_value`; an unknown type raises); reds: a numpy and a
  Python float give one digest, two fresh processes (different hash seeds) agree. The model table
  carries the behaviour fingerprints, so a kernel edit changes the header: disposition as the
  binding's `models` check, the record is refused as bound to another build and KEPT.
- `rows_touched` comes from the row's plan, not an array diff, so the scrub is the only check that
  observes the arrays.
- Whole-array writers restart the sums (`replace_encoder`, `lesion`); `ROOT_WRITERS` lists every
  writer of a covered array with its disposition, and a static red keeps the list exact.
- Reds added: maintained sums equal a recompute after a batched replay and after a batch that fell
  back.
- Not in the library yet: the scrub's total edge-count check (section 11 item 3); it lands with the
  per-chunk table audit and the reverse index.
- For the writer (later, C): unit ids and the left set are in the row digests but not in the arrays,
  so the record stores them; a v5 row without `rows_touched` is refused.
