# G11 owed row: restarting a large grown reservoir (design note, 2026-12-14)

**Status 2026-12-16: design (c) BUILT** (branch claude/project-thread-6o3uf8 on PR 89 head bf01e2b4f).
`brain._replay_record_joins` now rebuilds an eligible pool in one pass through
`KernelLsmPool.rebuild_joins`. A pool is eligible when it is freshly born, unlesioned and not matched-scales,
has no autapse self-weights, and every row is a v2 LIF row with journaled `params`; every other pool or
row set is replayed row by row, as before. The route taken is appended to `batch_log`.

The one-pass rebuild works on the record's own `joins` rows and keeps that record form. Per row, in join
order, it checks the following and refuses the restore if any fails:

- **Row N.** `pre_row` and `w_row` are redrawn from the row's join seed in O(k), using `draw_join`'s own
  helper, `_draw_row`.
- **`matched`.** Checked against a count of sign-matched weights that is kept from the weights in O(k).
- **Coin-on rows.** The coin is fully redrawn from the same stream (`_coin_cells`, O(n k)), and
  `retargeted` must equal that draw.
- **Coin-off rows** (the row carries a `repoint` marker). They must list no entry.
- **`prior`.** Must match the working table's current sources.
- **`unit_crc`, the encoder row and `rows_touched`.** All checked.

After the last row there is one compile and one params check, against the last row's journaled `params`.
That check is staged, so a refused rebuild writes nothing.

`install_grown`, the parked `grown` form, is retired. Its unit-label debt row moves to `rebuild_joins`
(owner T117a), and the `grown` record is still refused by name.

**Not checked (disclosed):** the journaled `params` and `boundary` of the rows between the first and the
last are not recomputed. Lens A's fold added a check on the first row's `params`, at the cost of one extra
compile at size n0 + 1, so the original record-tamper red on `joins[0]` stands. A separate red now covers
`joins[-1]`.

A tampered `params` on a middle row is accepted and carried into `pool.joins`. Two tests pin this:

- `test_a_middle_rows_params_is_checked_only_by_the_audit_route` shows the row-by-row audit route,
  `brain._replay_record_joins(..., one_pass=False)`, refusing it.
- A strict xfail names the gap on the one-pass route.

Values are compared exactly and ints are type-checked (lens B fold).

**Debt: two routes.** The row-by-row replay remains the route for a pool or rows that the one pass cannot
take: autapse, matched-scales, non-LIF, or not at rest. Both routes exist until autapse rows can be rebuilt
in one pass.

**Note:** after a one-pass restore, `batch_log` ends with a "row by row / not at rest" entry. It comes from
`replay_structure(later=[])` in `restore_reservoir`, which predates this build. Read the "one pass" entry,
not `batch_log[-1]`.

Reviews: lenses A and B both returned CONFIRM WITH CHANGES on 50a4fd9d3, and all of their changes are
folded. Lens A tried 8 mutants against the tests and all 8 were caught. Lens B probed every state array
and found the one-pass pool equal to the row-by-row pool.

Measured on the cloud box (4 cores), J = 20, one pass against row by row, same params:

| n | coin off | coin on |
|---|---|---|
| 2,048 | 0.012 s vs 0.120 s | 0.049 s vs 0.199 s |
| 8,192 | 0.057 s vs 0.509 s | 0.195 s vs 0.791 s |
| 32,768 | 0.315 s vs 2.129 s | 0.906 s vs 3.317 s |

These times are for 50a4fd9d3. The fold adds the first row's compile and an at-rest copy of the pool. Re-measured while the precheck loaded the box, n = 32,768 took 0.79 s one-pass against 3.38 s row-by-row with the coin off, and 1.04 s against 2.87 s with the coin on.

A coin-off row now costs O(k), so a restart costs about one compile, O(n k), plus J k. A coin-on row still
pays its coin walk, O(n k). The live caller draws with the coin off (C+D 2026-12-11), so live joins take the
O(k) path.

Status: option 3's first half built on main and parked on the PR 89 batch (merge 2026-12-15) (`KernelLsmPool.install_grown`, `restore_reservoir`): the record
saves the grown `pre`/`w` and the joins' {seed, sign, encoder_row}; restore checks every weight and every edge
against the seeds in one pass and replays no join (lens A's fixture: 20 joins at n = 2,048 restore in 0.06 s,
was 0.59 s). Still NOT checked from the seeds: which sign-matched edges the coin moved (only that each moved
edge goes to a later joined unit of the weight's sign, not which later unit), and the encoder rows; the sampled redraw of option 3
and option 2 stay owed. Was: design row, owed. Source: lens A finding 4 on ff703360e (resized-pool restore) and the G11
PC run (PC-RUN-1214.md). Not a prereg; no claim rests on it.

Merge into hprime-local (2026-12-15; corrected by the reviewer fold the same day): the one-pass restore is
PARKED there. That branch's record-only restore (PR 79 `joins` rows) redraws each join row from its seed with the
row's own coin (a REPOINT_RULE row is coin-off), checks each row's journaled `params` through `apply_join`, and
refuses any pool with a leave. It does NOT check a row's identity keys (unit_id, pool, unit_crc, model) against
anything outside the row: those are checked only on the journal path (`_check_record_joins`, record rows against
the journal's). Since the fold it refuses a row whose `schema` is not `join.v2` by name (a forged schema would
switch off `apply_join`'s v2 prior/unit_crc checks). Owed: check unit_id and pool on the record-only route against
the fed ledger once T117a binds. The reasons `grown` is parked: (1) the coin: on coin-on rows `install_grown`
cannot see which sign-matched entries the coin moved, or to which later unit; (2) a final params check is not yet
wired on the one-pass route; (3) the join seam is dormant (T117a), so no live brain wrote a `grown` record. The
per-row cost of the record-only route is `apply_join`'s (about 7.4 us per unit per join, coin on or off), not
only the coin's. The branch writes and reads the `joins` form, refuses a `grown` record by name, and keeps
`install_grown` as a library method (hardened: no autapse or matched-scales pool, LIF units only, no edge moved
to a coin-off unit, installed units cannot leave).

Measured scaling (merge 2026-12-15, the record-only `joins` restore at J = 20 against `install_grown`):

| n | J=20 restore | install_grown |
|---|---|---|
| 2,048 | 0.55 s | 0.020 s |
| 8,192 | 1.31 s | 0.056 s |
| 32,768 | 4.83 s | 0.24 s |

That is about 7 s per join at n = 1e6.

**Owed build, "design (c)"** (must land before T117a releases live joins): keep the `joins` rows as the record,
and rebuild in one pass: each row's `pre_row`/`w_row` checked against its seed in O(k); `prior`/`matched` rebuilt
from the weights; `unit_crc`/`model` checked; a coin-on row fully redrawn; a coin-off row checked exactly in
O(k); one params check at the end; the journal path unchanged. Owner: the thread "Finish the revised SNDL
Engine in the cloud".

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
