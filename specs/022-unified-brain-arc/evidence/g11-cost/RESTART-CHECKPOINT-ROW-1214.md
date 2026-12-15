# G11 owed row: restarting a large grown reservoir (design note, 2026-12-14)

Status: option 3's first half BUILT 2026-12-15 (`KernelLsmPool.install_grown`, `restore_reservoir`): the record
saves the grown `pre`/`w` and the joins' {seed, sign, encoder_row}; restore checks every weight and every edge
against the seeds in one pass and replays no join (lens A's fixture: 20 joins at n = 2,048 restore in 0.06 s,
was 0.59 s). Still NOT checked from the seeds: which sign-matched edges the coin moved (only that each moved
edge goes to a later joined unit of the weight's sign, not which later unit), and the encoder rows; the sampled redraw of option 3
and option 2 stay owed. Was: design row, owed. Source: lens A finding 4 on ff703360e (resized-pool restore) and the G11
PC run (PC-RUN-1214.md). Not a prereg; no claim rests on it.

Merge into hprime-local (2026-12-15): the one-pass restore is NOT used there. That branch's record-only
restore (PR 79 `joins` rows, lens-confirmed) redraws each join row from its seed with the row's own coin
(a REPOINT_RULE row is coin-off), checks each row's identity keys (unit_id, pool, schema, unit_crc, model)
and its per-row `params`, and refuses any pool with a leave. `install_grown` cannot see which entries the
coin moved, a coin-off marker beyond its own `repoint` key, the identity keys or per-row params, and each
of those checks costs about n*k per join. The stricter refusal is kept: the branch writes and reads the
`joins` form, refuses a `grown` record by name, and keeps `install_grown` as a library method (hardened:
no autapse or matched-scales pool, LIF units only, no edge moved to a coin-off unit, installed units
cannot leave). This row stays owed for a pool grown under those rules.

## What is true now (on claude/project-thread-6o3uf8)

- `restore_reservoir` rebuilds the pool at its born size and replays every recorded join through
  `KernelLsmPool.apply_join`, redrawing each row from its join seed first (forged rows refused).
- One join costs about n*k: `draw_join` flips the A4 coin over every sign-matched entry (~n*k/2) and
  `apply_join` rebuilds the lists and recompiles the table. Lens A measured 20 joins restored in
  0.07 s at n = 256 and 0.59 s at n = 2,048.
- So a restart after J joins costs about J*n*k, and a pool grown from 256 to N by joins pays about
  N^2*k/2 at every restart. The record holds every join row (~1.9 KB each in JSON), so it grows
  with J too.

At the plan's scale (millions of units) neither holds: 1e6 joins would be ~1e12 coin flips and
~2 GB of JSON per restart.

## The choice the row must settle

1. **Checkpoint the grown arrays.** The record saves `pre`, `w`, `w_in[n0:]` and `signs[n0:]` as a
   binary blob at a checkpoint (e.g. each sleep), plus the joins since. Restart cost ~n*k. Cost:
   the structure is then lake data checked only by its own crc, which is the self-certifying case
   lens A refused for join rows. It needs a tie back to the seeds, e.g. a sampled redraw (redraw a
   random subset of the checkpointed joins from their seeds and refuse on any mismatch) or the
   ledger's journaled params chain.
2. **Keep the redraw, make it cheap.** Change the join law so a join's draw does not walk every
   existing entry (the A4 coin is what makes it ~n*k). That is a change to RULING item A4 and to
   every G3 grow result built on it, so it is a plan amendment, not a fix.
3. **Both:** checkpoint arrays for speed, sampled redraw for honesty. Recommended starting point
   for the reviewers.

## Reds the build must carry

- restore == live (fingerprint and continuation) from a checkpoint plus later joins;
- a checkpoint whose arrays differ from the seeds' draws is refused (planted forged checkpoint);
- restart time at a fixed J measured flat in n within the G11 DENSE bar, or the finding reported;
- an unjoined 256-unit record is still byte-identical (live brain's record unaffected).

Owner of this row: thread "Finish the revised SNDL Engine in the cloud" (coordinator, 20:51Z).
