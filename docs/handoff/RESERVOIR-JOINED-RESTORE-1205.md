# Restart of a grown (joined) reservoir: design note

Draft, 2026-12-05, cloud thread "Build the reservoir adaptive threshold (D3)". UNCERTIFIED, NOT TO MERGE. Written for
reviewers C and D. Base main f37dd1bf. It covers the restore side only. The live call that makes a unit join belongs to
the join-fed caller thread (draft PR 31, docs/handoff/JOIN-CALLER-DESIGN-1205.md, C3 option (a)).

## 1. The defect (checked on main f37dd1bf, unchanged on PR 18 062796df)

- `restore_reservoir(rec, seed)` (engine/brain.py) always rebuilds a fresh `make_reservoir(seed)` (N = 256). It then
  requires every binding field to match, `len(fired) == pool.n`, and a fingerprint match.
- A pool that took one join (`KernelLsmPool.apply_join`, unit N) has other `params_crc`, `input_crc` and `n`. Its
  record is refused as "bound to another [params_crc, input_crc]".
- `Brain._restore_reservoir` turns every refusal into a FRESH pool. The record survives under
  `reservoir_pool.refused.*`, but the brain runs on with an unjoined pool: every join is forgotten. That breaks P4b
  ("a restart is not amnesia") and the never-forget goal.
- `growth/feed_readout.rebuild_joined_pool` can replay join rows, but no caller in src reaches it.

## 2. What this build does

1. `restore_reservoir(rec, seed, joins=())`. Order: `make_reservoir(seed)`, then each journaled join row in lake order
   through `KernelLsmPool.apply_join` (the ONE apply path the live join uses), then the binding check against that
   rebuilt pool, then the carrier restore and the fingerprint check. A join row with no journaled `params` is REFUSED
   (unverifiable), as `rebuild_joined_pool` already refuses it. `apply_join` itself refuses a row for another N and a
   row whose staged params differ from the journaled ones.
2. `reservoir_from_joins(seed, joins)`: the same rebuild with no carrier, for a lake that holds join rows but no
   reservoir record. The structure comes back; the continuation (carriers) starts at rest, and the restore note says so.
3. **Brain wiring, NOT in this commit (sequenced with the live writer).** Reviewer inputs relayed 2026-12-05 08:55Z
   (findings, not owner words) put it on the landing stack, not on main:
   - the joins belong to the taught-problem ledger over the Brain's owner store (`_g9_store`, a
     `Ledger._over_owner_store` view; PR 18), not the percept ledger. On main that owner store does not exist;
   - F32 (PR 30, on PR 18) builds the reservoir before the boot replays posed events. Join rows must therefore be
     replayed in lake order interleaved with those posed events, or each posed event must record the pool size it read
     and refuse a mismatch;
   - a restore with no live writer is dormant (P3). It lands stacked with the join-fed caller (PR 31's thread).
   So the wiring is one change on top of PR 30 plus the caller. When joins exist, a refused record makes `make_brain`
   raise `RuntimeError("REFUSED: ...")` instead of booting fresh (C2). A lake with joins but no record rebuilds the
   joined structure through (2). With no join rows, behaviour stays byte for byte today's.
4. The real lake holds no join rows today: `Ledger` refuses the live home on main, and nothing joins THE reservoir yet
   (PR 31's F1). This commit therefore changes no live boot and needs no migration.

## 3. Choices for the reviewers

- **C1. Pool rows replayed directly through `apply_join`, not through `rebuild_joined_pool`.** `rebuild_joined_pool`
  also needs the born feed (`w_feed`, `units`) to check each retired column. No lake record holds a born feed for THE
  reservoir (PR 31's F1), so routing the restore through it would refuse every joined boot until T117a. The pool half
  of `rebuild_joined_pool` is exactly "apply_join over the rows", so this adds no second apply path. Consequence for
  T117a: once the brain's restore has applied the joins, the feed owner must replay the FEED handover only (calling
  `rebuild_joined_pool` on the already-rebuilt pool is refused by apply_join's N check). Recommended: when T117a lands,
  its builder splits `rebuild_joined_pool` into its pool half (this restore) and its feed half (the caller). The
  alternative is (b) restore through `rebuild_joined_pool` and fail closed until a born feed is journaled.
- **C2. Fail closed on a refused record once joins exist.** The alternative is a fresh pool that refuses to flush. It
  keeps the brain running but leaves it without its grown units until someone acts, and P4b says a restart must not be
  amnesia. Same choice as the one-grower restore (condition C1 there: restore fails closed).
- **C3. Rows that belong to another pool.** The restore treats every `"join"` row on the brain's lake as THE
  reservoir's. The reservoir ruling (2026-12-05) retires the posed-door pools, so THE reservoir is the only pool that
  joins on the brain's lake. If another joiner ever writes there, its rows need a pool tag first; apply_join's N and
  params checks would refuse a foreign row loudly, never silently.
- **C4. Scale.** Each replayed row recompiles the whole table (O(N k)), so a boot with J joins costs O(J N k). That is
  fine at fixture sizes and out of reach at 10^6 joins. PR 31's C5 (a batch rebuild that compiles once) is the fix and
  keeps every row's result bit-identical. Owed before a live caller runs beyond fixture sizes, not before this build.
- **C6. Reviewer inputs for the join caller, not this restore (relayed 2026-12-05 08:55Z).** Crash order is the
  judgment row, then the join row written ahead, then the apply. A kept-but-unjoined unit joins at boot, deterministically.
  The join row should store a digest of the retired feed column, not the column itself. Both are join-row format, owned
  by PR 31. This restore reads `params`, `n`, `sign`, `pre_row`, `w_row`, `retargeted` and `encoder_row` only, so a
  digest in place of `retired_feed` does not touch it. A structure checkpoint (a derived cache with a ledger
  watermark) is owed for scale (C4).
- **C5. D3 (adaptive threshold) interaction.** D3's binding change (the threshold rule recorded in the reservoir's
  binding) goes into the same `_reservoir_binding`. That threshold depends only on each tick's drive, so a joined pool
  restores under it the same way.

## 4. Tests (tests/test_reservoir_joined_restore.py, written red first)

- A pool with two joins and some ticks: its record restores, with its join rows, to the same n, signs, w_in and
  fingerprint. Control: the same record without the rows is refused (today's behaviour, kept).
- Red: a row without `params` is refused; rows out of order are refused.
- No record and two rows: the rebuilt structure equals the live pool's (params fingerprint, signs, w_in), with the
  carriers at rest.
- Brain-level tests come with the wiring (2.3), on the landing stack.
