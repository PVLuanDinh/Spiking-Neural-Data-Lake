# Restart of a grown (joined) reservoir: design note

Draft, 2026-12-05, cloud thread "Build the reservoir adaptive threshold (D3)". UNCERTIFIED, NOT TO MERGE. Written for
reviewers C and D. First built on main f37dd1bf (PR 34); moved 2026-12-05 09:09Z (coordinator split) to its own branch
claude/reservoir-restore-1205 on PR 31's head (rebased onto 99c4705a), where the join/leave writer lives. PR 31's
`step` masks a left unit's drive by reading `pool._left`, which only `apply_leave` writes: a rebuild must replay leaves
through it (this restore does), never edit arrays. It covers the restore side only. The live call that makes a unit join belongs to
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
   **Fold of reviewers C + D (2026-12-05 09:01Z):** the join row is written ahead but the record is flushed only at
   the night block and at close, so after a kill the lake can hold N+1 joins and a record at N. So the replay stops
   when the pool has the record's size (`len(rec["fired"])`, no format change), the record is restored and checked
   there, and the later join rows are then applied onto the running pool as the live join applies them (carriers
   kept, the new unit at rest). The at-rest fallback the reviewers allowed for "a bundle in flight" cannot arise: a
   record's fingerprint is refused with a bundle in flight, so a restored pool's rings are empty. A join watermark in
   the record waits for the ONE reservoir-binding version change agreed with Phase B (PR 33); this branch does not bump
   the version. The loop is `KernelLsmPool.replay_structure` beside the pool class; brain.py calls it.
   **On PR 31's row format (join.v2, leave.v1):** the replay applies join AND leave rows of the reservoir's pool tag in
   lake order (apply_join checks v2's prior and unit_crc; apply_leave re-derives its plan from the join history).
   Rows of other pools are passed over; a join or leave row with no pool tag is REFUSED by name. A record restored by
   its size (no watermark) refuses any leave row of its pool by name: a leave does not change N, so the size cannot
   say whether the record was flushed before or after it. The v3 `structure_watermark` (agreed with Phase B, not yet
   in the record) lifts that. An encoder-swap row is not replayed here and must not be assumed rebuildable from a crc
   (reviewers on the PR 14 swap note: the base block must be an immortal lake record cited by strong hash).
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
- **C7. Folded reviewer findings (C + D, 2026-12-05 09:01Z), with their owners.**
  - Row kinds: leave rows are replayed (above); an untagged join or leave row is REFUSED by name.
  - A pool tag in the join row, before the first live join (rows are immortal): PR 31's format.
  - The no-record path verifies less: apply_join's journaled check covers the recurrent wiring only, not the encoder
    row or the sign. The join row needs a digest covering both: PR 31's format.
  - Encoder swaps: the binding includes `input_crc` (the encoder) and an encoder swap is not journaled. Once PR 14's
    encoder or the copy-form transport swaps the brain's encoder, a swapped encoder plus joins refuses every boot
    unless the swap is journaled and replayed in lake order with the joins.
  - Two replay loops (`replay_structure` and `rebuild_joined_pool`) exist until T117a splits the latter;
    `replay_structure` carries the dated line.
  - P3: the `joins` argument has no Brain caller. It lands stacked with the join-fed caller (T117a, the Brain
    wiring commit is its caller). Boot order there: join and leave rows replayed interleaved with the posed events in
    lake order, AND each posed event records the pool size it read and refuses a mismatch. Scale (C4) owed as agreed.
  - Reviewer C round 1 on 931d6d6c: a later join that refuses onto the restored running state needs a
    carriers-at-rest fallback. It sits in the Brain wiring, which owns the restore note: on that refusal it
    retries `reservoir_from_joins` (structure only, carriers at rest), says so in `state()["reservoir_restore"]` and
    keeps the refused record; only when that rebuild also refuses does the boot fail closed.
  - Reviewer D's conditions on cb1712be (2026-12-05 09:18Z): (1) swap kinds refused by name until built (done,
    5659a7c8: a passed-over swap would restore a pool with another encoder and the binding refusal would read as
    "foreign", hiding the cause). (2) The carriers-at-rest fallback runs ONLY when structure replay over the full row
    set succeeds and the carrier check alone failed; a structure refusal (untagged row, params mismatch, out of order,
    an unbuilt kind) fails closed and never falls back. (3) OWED ROW: the first leave on any home refuses every boot
    (size-match cannot place it) until `structure_watermark` exists, so the v3 watermark must land before any leave
    caller does.
  - C2 (fail closed) narrowed: the boot refuses only when the join replay itself refuses. The recovery step,
    non-destructive and named in the refusal: the refused record is kept under `reservoir_pool.refused.*`, and the
    owner may restart on the joined structure with carriers at rest (`reservoir_from_joins`), which loses only the
    continuation, never a join.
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
