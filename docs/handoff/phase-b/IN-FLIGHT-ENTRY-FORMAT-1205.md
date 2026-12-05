# Reservoir record v4: the `in_flight` entry format (2026-12-05, for PR 38's restore thread and C+D)

v4 is defined ONCE by the restore thread: commit 4ff56aeb on claude/reservoir-restore-1205 (PR 38),
docs/handoff/RESERVOIR-RECORD-V4-1205.md (RESERVOIR_SCHEMA_V4, RESERVOIR_V4_MEMBERS = (models,
structure_watermark, in_flight)). This note does not redefine v4. It fixes only the shape of one member,
`in_flight`, as the writer on this branch (claude/project-thread-mk8trc, PR 33, UNCERTIFIED) produces it:
`KernelLsmPool.in_flight()` at 2c75c02f.

## The format
`in_flight` is a JSON list of entries; each entry is a list of three integers `[offset, pre, delay]`.
- `pre`: the firing unit (0 <= pre < the record's unit count). The bundle is that unit's autapse self bundle.
- `delay`: the self-edge's delay, 2 or 3 (a delay-1 bundle never outlives its tick).
- `offset`: ticks until delivery, `(slot - tick_index) mod (max_delay + 1)` at the boundary, taken after the
  tick's drain; so `1 <= offset <= delay - 1` (measured: offsets 1 and 2 at max_delay 3).
- The list is sorted ascending by (offset, pre, delay) and holds no duplicate entry.
- **Empty list `[]` = no bundle in flight** (valid, and what every pool without delays 2-3 writes).
- P-independent: one entry per (offset, pre, delay), never per partition. Under P > 1 a bundle key is
  (pre, partition, delay); a self bundle's only post is `pre`, so it lives in exactly one partition
  (pre mod P), and de-duplication is a no-op for self bundles. It is stated so a reader never counts
  partitions.

## Reader rules (proposed for PR 38's restore; the restore thread owns the code)
1. Refuse unless `in_flight` is a list of 3-integer lists, sorted and unique as above, every entry within
   range (offset in [1, delay-1], delay in {2, 3}, delay <= the pool's ring size, pre < unit count).
2. Refuse a non-empty `in_flight` on a pool whose spec names no autapse delays (1, 2, 3) (as PR 38 does now,
   by name), and an entry whose (pre, delay) has no self bundle in the restored table (a zero weight
   compiles no bundle).
3. Re-route after structure replay and carriers (PR 38's order): for each entry, append the key
   (pre, pre mod P, delay) to ring[pre mod P][(tick_index + offset) mod (max_delay + 1)], entries taken in
   ascending (offset - delay, pre) order, which is the live route's append order (route tick first, then
   sorted fired units). Slot order cannot change any delivery (integer sums), but it keeps kernel_hex
   byte-comparable.
4. Check: `pool.in_flight()` on the restored pool equals the record's list (refuse otherwise), and then the
   record's `fingerprint` must match (the fingerprint folds the same triples, so a dropped or added entry
   fails there too).

## Relation to kernel_hex (folded after C and D, 2026-12-05 10:32Z)
`gates/replay_gate.capture` already serializes every partition's ring slots, keys included, inside
`kernel_hex` (replay_gate.py line 75), and its restore puts them back (line 190), in a P-dependent,
slot-absolute form. `in_flight` must NOT become a second, divergent source of state (C). kernel_hex's ring part
depends on P while `in_flight` does not (D). The joint reading, as passed to the restore thread:
- the restored pool's own `in_flight()` is recomputed and must equal the record's member; a mismatch refuses;
- where P is unchanged, the rings come back from kernel_hex; where P differs, kernel_hex's rings cannot apply and
  `in_flight` fills them (rule 3 above), then the same comparison runs.
Which code path does this is PR 38's. Reader rule 3 above is the fill used when P differs.

The entry format to cite is the built one: sorted, unique `(offset, pre, delay)` int64 rows, as
`KernelLsmPool.in_flight()` returns them (2c75c02f), serialized as a JSON list of 3-integer lists (D).
