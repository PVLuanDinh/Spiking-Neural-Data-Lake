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
- **`structure_watermark`**: an int >= 0, the count of this pool's `join` and `leave` rows (pool tag = the pool's
  tag) applied when the record was flushed. Encoder-swap rows join the count when their replay is built (PR 41); until
  then a swap row is refused by name at replay.
- **`in_flight`**: a list, the charge in the kernel's delay rings at a percept boundary (autapse delays 2-3). An empty
  list is valid and is what every pool with all delays 1 writes. The content format of a non-empty entry is the
  autapse-delay branch's to define (asked through the coordinator); until it lands this build REFUSES a non-empty
  `in_flight` by name.

## Refusal reds (each a test)

- a v4 record missing any member, named; a watermark that is not an int >= 0; an `in_flight` that is not a list;
- non-empty `in_flight` on a build without delay-2/3 rings;
- a v3 record on a home whose journal holds a leave row for its pool (C's point from the 931d6d6c fold); another
  pool's leave does not count;
- a watermark past the journal's structure rows for the pool;
- `until_n` and `until_rows` together; an unknown schema.

## Restore order

1. Structure replay to the record's point: v4 by `until_rows = structure_watermark`; v3 and v2 by size.
2. The record's binding (incl. `models`), carriers, kernel capture and fingerprint, then `in_flight` into the rings.
3. The later structure rows, onto the running pool, as the live seam applies them.

## What lands where

- This commit: the definition, the member rules, the watermark replay and their reds. The writer stays v2 on this
  branch (it has neither `models` nor rings to write).
- When the branches meet: the writer emits v4 (`models` from Phase B, `structure_watermark` counted at flush,
  `in_flight` from the ring capture); `restore_reservoir` takes its structure point from `reservoir_record_plan`.
- **One-way door:** an older build refuses a v4 record. The first live restart on a v4-writing build therefore
  cannot be rolled back by running the old build on the same home; this goes into the single restart ask to Luan.
