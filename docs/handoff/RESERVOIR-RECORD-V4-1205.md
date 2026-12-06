# Reservoir record v4: the ONE definition (2026-12-05)

Decided by reviewers C and D over three rounds (relayed 10:20Z). This file and the commit that adds it are the single
definition the other branches cite: D4 Phase B (`models`, PR 33), the autapse-delay design (`in_flight`,
docs/handoff/phase-b/AUTAPSE-DELAYS-23-DESIGN-DRAFT.md on PR 33) and this restore branch (`structure_watermark`,
PR 38). Code: `engine/brain.py` `RESERVOIR_SCHEMA_V4`, `RESERVOIR_V4_MEMBERS`, `reservoir_record_plan`;
`KernelLsmPool.replay_structure(..., until_rows=)`. Tests: `tests/test_reservoir_record_v4.py`.

## Schemas

| schema | members beyond v2 | structure | ring charge |
|---|---|---|---|
| `d14.reservoir.v2` | none | by size (`len(fired)`); a leave row of the pool is REFUSED at replay | empty |
| `d14.reservoir.v3` | `models` (Phase B's meaning, unchanged) | by size; REFUSED if the home's journal holds a leave row for that pool | empty |
| `d14.reservoir.v4` | `models`, `structure_watermark`, `in_flight`, all REQUIRED | by watermark | `in_flight` |

- **`models`**: Phase B's record of the pool's neuron models (`pool._spec.record(pool.lam)`). Checked by the binding
  comparison, as on Phase B's branch, not by `reservoir_record_plan`.
- **`structure_watermark`**: an int >= 0, the count of this pool's structure rows (pool tag = the pool's tag) applied
  when the record was flushed, in journal order. The counted kinds are declared ONCE, now, as
  `recurrent_pool.WATERMARK_ROW_KINDS = ("join", "leave", "reservoir_encoder_swap_commit")`: a COMMITTED encoder swap
  (PR 41's commit row) changes the pool; a pending swap row and a block row do not. Replay still refuses both swap
  kinds by name until their replay is built (`UNBUILT_STRUCTURE_ROWS`); a change to the tuple is a new schema.
  The watermark is a count: prefix identity (that the first rows are the ones the record saw) rests on the binding's
  params comparison after replay, with a red where the first rows are altered and the count still fits.
- **`in_flight`**: Phase B's entry format (PR 33 fe2d6ffa, docs/handoff/phase-b/IN-FLIGHT-ENTRY-FORMAT-1205.md): a
  JSON list of `[offset, pre, delay]` integer triples, sorted ascending and unique; delay 2 or 3; 1 <= offset <=
  delay - 1; P-independent. `[]` is valid and is what every pool with all delays 1 writes. A malformed entry is
  refused by name. A non-empty member is refused on a build without autapse delay rings (this build). *DATED 2026-12-05 (Phase B, PR 33, after this branch met it): a build WITH delay-2/3 rings places a well-formed non-empty member; the rings come from kernel_hex and check_restored_in_flight compares.*
- **Ring state (reviewers C and D, 10:32-10:33Z):** the rings come back from the kernel capture (`kernel_hex`); then
  the restored pool's own `in_flight()` is recomputed and compared with the record's member, and a mismatch refuses by
  name (`check_restored_in_flight`); the record's fingerprint is checked only after that. `in_flight` is never a
  second source of ring state.
- **Partition count:** the binding carries P (`host[1]`), because the capture's ring slots are keyed by partition. A
  restore at a different P refuses by name, with no fallback to `in_flight`. Restoring across P, if ever wanted, is
  its own dated change with its own red.

## Refusal reds (each a test)

- a v4 record missing any member, named; a watermark that is not an int >= 0; an `in_flight` that is not a list;
- non-empty `in_flight` on a build without delay-2/3 rings;
- a v3 record on a home whose journal holds a leave row for its pool (C's point from the 931d6d6c fold); another
  pool's leave does not count;
- a watermark past the journal's structure rows for the pool; a pending or committed swap row at replay (until built);
- a malformed `in_flight` entry (shape, range, order, duplicates, non-int); a restored `in_flight()` that differs from
  the record's member;
- a record saved at another P; a replayed pool whose size differs from the record's `len(fired)` (checked by name
  after replay, before the carrier check); altered first rows whose count still fits (refused by the binding);
- `until_n` and `until_rows` together; an unknown schema.

## Restore order

1. Structure replay to the record's point: v4 by `until_rows = structure_watermark`; v3 and v2 by size. Then the
   pool's size must equal the record's `len(fired)` (by name).
2. The record's binding (incl. `models` and P), carriers and kernel capture (which holds the rings); then the
   restored `in_flight()` against the record's member; then the fingerprint.
3. The later structure rows, onto the running pool, as the live seam applies them.

## What lands where

- 4ff56aeb + the 10:32Z fold: the definition, the member rules, the watermark replay and their reds.
  `restore_reservoir` already takes its structure point from `reservoir_record_plan` (so the plan has a caller), checks
  P, the size and the ring member. The writer stays v2 on this branch (it has neither `models` nor rings to write),
  so a v3 or v4 record is refused here by the binding ("malformed") until the branches meet; dated 2026-12-05.
- When the branches meet: the writer emits v4 (`models` from Phase B, `structure_watermark` counted at flush,
  `in_flight` from the ring capture); `restore_reservoir` takes its structure point from `reservoir_record_plan`.
- **Owed with the v4 writer (C and D on PR 33 34180b03):** KernelTick latches `faulted` when a tick raises part way
  and the fingerprint refuses on it; the brain's reservoir save swallows that refusal today. With the v4 writer the
  latch surfaces in brain.py: a named state-report field, a count of refused saves, and the stated recovery (the next
  restart restores the last good record).
- **One-way door:** an older build refuses a v4 record. The first live restart on a v4-writing build therefore
  cannot be rolled back by running the old build on the same home; this goes into the single restart ask to Luan.
