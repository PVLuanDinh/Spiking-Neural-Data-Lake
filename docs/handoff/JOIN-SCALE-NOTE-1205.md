# Join/leave cost at scale: note for C+D (2026-12-05, r0)

UNCERTIFIED, draft PR 31. Nothing built from this note yet.

## Measured (fixture pools, k = 8, cloud box; docs/handoff/join-scale/timings-1205.jsonl)

| n | m joins | pool deepcopy | one join (dry + apply) | rebuild of m rows | leave plan + dry |
|---|---|---|---|---|---|
| 256 | 32 | 0.017 s | 6.9 ms | 0.14 s | 1.7 ms |
| 2,560 | 32 | 0.030 s | 65 ms | 1.39 s | 29 ms |
| 25,600 | 32 | 0.195 s | 0.81 s | 17.1 s | 0.29 s |
| 2,560 | 256 | 0.029 s | 78 ms | 14.2 s | 18 ms |

One join is O(N): it grows `pre`, `w` and `w_in` through list round trips (`grow_rows(...tolist())`),
recompiles the whole table and fingerprints every parameter twice (the staged `params`, then the
re-anchored `boundary`, which is the same value). The profile puts about 45% in the two fingerprints
and about 20% in the compile. A restart rebuild replays m rows one by one, so it is O(m * N * k): at
25,600 units, 32 joins already take 17 s; at a million units a thousand joins would take hours.
The transaction's pool copy is not the cost (0.2 s at 25,600, linear, once per transaction).

## Proposed, in order

1. **Batched rebuild** (rebuild_joined_pool / replay_structure). Apply every row's structural edit
   to the arrays (row N, retargeted entries, encoder row, leave edits), compile and fingerprint once,
   and compare with the LAST row's journaled `params`. The fingerprint covers all of `pre`, `w` (and
   `self_w`), so an equal final value means the same structure. On a mismatch, fall back to today's
   row-by-row replay, which names the first diverging row. Cost O(m * k + N * k).
   Reds: on the same ledger, the batched and row-by-row paths give byte-identical `pre`, `w`,
   `w_in`, signs, carriers, `boundary` and `_joined`; a planted wrong row is still refused with the
   row named (via the fallback); a ledger with a leave between joins replays to the same pool.
2. **One fingerprint per join** (apply_join). Set `boundary = staged` instead of fingerprinting the
   new state again. Red: the boundary is byte-identical to today's on a join chain. Saves about a
   fifth of a live join.
3. **Not worth doing before R2: copy-free or copy-on-write staging.** The copy is small next to the
   apply, and the before/after read needs a whole second pool to read. Keep `deepcopy`.

## Owed at scale, not proposed now

Per-join cost stays O(N) after (1) and (2), because the fingerprint and the compile see every unit.
Past about 10^6 units this needs an incremental fingerprint (per-row digests combined) and an
incremental compile. That changes the journaled `params` value, so it is a record-format row of its
own (reservoir record v4's owner), not a fix here. Logged in JOIN-CALLER-BATTERY-OWED.md.

## Ask

C+D: confirm (1) and (2) as written, with their reds, or name a change. I build them only after.

## Built (after C+D confirm, 19:22Z merged shape)

(b) boundary = staged in apply_join and apply_leave. (a) batched replay as a deferral inside the
same apply code (`KernelLsmPool._deferring`; replay_structure(batch=True) and
rebuild_joined_pool(batch=True) on a pool at rest), every per-row refusal in order, params checked
at the last applied row (the watermark row when until_rows stops the replay), any refusal or
mismatch restores the start and replays row by row. Reds: tests/test_join_batched_rebuild.py
(byte-identical whole state incl. _left, leave digest log, model ids, self_w with a leave between
joins and an autapse joiner; the 09:10Z chain; watermark between two joins; wrong last row and
cheap refusals fall back; a wrong middle row passes the batch and only the audit refuses it; a pool
not at rest goes row by row; one fingerprint keeps the boundary). Owed lines in
JOIN-CALLER-BATTERY-OWED.md.
