# Encoder swap vs joined units: keep-or-refuse rule and swap journal (DESIGN NOTE, DRAFT, no code)

> Written 2026-12-05 by the CI1 lane at the coordinator's routing, for reviewers C and D. Anchors read on this branch
> (`claude/project-thread-gseyoc`, PR 14). Nothing here is built; every anchor is re-read when the build starts.

## 1. The defect, as the code stands

- `RecurrentPool.replace_encoder(w)` (`reservoir/recurrent_pool.py`) swaps the whole n x 64 input matrix.
  `transported_encoder(w_random, w_b)` replaces rows 0..L-1 with a rescaled block; `fresh_encoder` redraws every row.
- The reservoir's lake record binds `input_crc = crc(w_in)` (`engine/brain.py::_reservoir_binding`), and
  `restore_reservoir` rebuilds on `make_reservoir(seed)`, whose `w_in` is the seed's random draw, then refuses any
  binding key that differs (`foreign`).
- **Consequence today, before any join:** a swap applied to `Brain.reservoir` makes every later boot refuse the record
  (`foreign ['input_crc']`), and `Brain._restore_reservoir` falls back to a fresh pool with a note. No caller swaps
  `Brain.reservoir` today: the three call sites (`instruments/memory_diagnostic.py`, `instruments/carried_state_controls.py`,
  the module's own self-check) swap scratch pools. So the defect is latent, not live.
- **Once joins exist** (`growth/feed_readout.py::join_fed_unit`, PR 31 timing: at the first keeping sleep review), the
  matrix grows a row per joined unit. A full-matrix swap would overwrite those rows, and `transported_encoder`'s block is
  not bounded away from them.

## 2. Rule: joined rows are KEPT; a swap touches base rows only

Let n0 = the pool's birth N (the seed pool's unit count) and J = the joined rows n0..N-1.

1. **KEEP.** A joined unit's encoder row is part of its join record (written at the join, replayed from the lake). No
   encoder swap may change it. A swap supplies base rows only.
2. **`replace_encoder` on a pool with joins** accepts either an n0 x 64 base block (rows J kept bit for bit) or a full
   N x 64 matrix whose rows J equal the current ones bit for bit. Anything else is REFUSED by name ("a swap may not
   rewrite joined row k").
3. **`transported_encoder` / `fresh_encoder`** take the base draw (n0 rows) and return n0 rows; L > n0 is refused (the
   existing "more units than the encoder" refusal, re-read against n0, not N).
4. **Why keep, not refuse the whole swap:** a joined unit was earned by a solve on its own row; overwriting that row
   un-earns it silently (P3: the unit stays and stops being the unit that earned its place). Refusing every swap once
   any join exists would instead kill the G1(c) copy/swap contrasts at the first join. Keeping J and swapping the base
   preserves both.

## 3. Journal the swap

A swap on THE reservoir (`Brain.reservoir`) appends one lake record, `reservoir_encoder_swap`, before it takes effect:

| field | content |
|---|---|
| `seq` | position in the reservoir's journal (shared order with join records) |
| `ticks` | brain tick count at the swap |
| `kind` | `transported` / `fresh` / `explicit` |
| `source` | `transported`: crc of `w_b` and L; `fresh`: recording seed + swap tag; `explicit`: crc of the base block |
| `prior_input_crc`, `input_crc` | crc of `w_in` before and after |

**Restore order:** seed pool, then replay join records and swap records in `seq` order, then compare the binding,
whose `input_crc` is now checked against the REPLAYED matrix, not the seed draw. An `explicit` swap whose block exists
only in memory cannot be replayed, so it is refused on `Brain.reservoir` (allowed on scratch pools, as today).
Until the journal is built, any swap on `Brain.reservoir` is refused by name, so the latent defect cannot become live.

## 4. Reds (each fires on a planted case before the build is claimed)

| Red | Planted case |
|---|---|
| R-SWAP-JOINED | one join, then a full swap that changes row n0: refused, naming row n0 |
| R-SWAP-UNJOURNALED | a swap applied to `Brain.reservoir` with the journal write suppressed: the next boot's restore note names `input_crc`, never a silent fresh pool reported as restored |
| R-SWAP-REPLAY | swap (transported) then one join, persisted: a fresh process restores the same `input_crc`, N and fingerprint |
| R-SWAP-ORDER | join-then-swap vs swap-then-join on the same seed: the replayed matrices differ exactly as the journal order says |
| R-SWAP-EXPLICIT | an `explicit` swap on `Brain.reservoir`: refused |

## 5. Owed, and to whom

- The build belongs with the join-replay restore (G9 section 6 item 22; owed to the threads building the
  `join_fed_unit` live caller and D3 -> D2). This branch carries only this note.
- P2: the swap journal shares the join records' ordering; it is not a second journal.
- Open for C and D: whether `fresh` (the swap control) should ever run on `Brain.reservoir`, or only on scratch pools.
  Proposed: scratch only (it is a control, and a control on the live brain destroys the transported rows' meaning).

## r2, 2026-12-05: review fold 1 (reviewers C and D at 4840fd05)

The keep rule is CONFIRMED by both: joined rows survive, a swap supplies base rows only, swaps share lake order with
joins, the write is write-ahead, and any swap on the brain's pool is refused until the journal exists. Where r2 and
sections 2-5 disagree, r2 wins.

### r2.1 The base block lives in the lake (challenge a)

A checksum cannot replay a swap: the row in section 3 stored only the crc of `w_b` and L, and nothing else holds those
bytes once the encoder changes again. Replaced:
- Every swap's base block (n0 x 64 float64, after rescaling, exactly as installed) is written ONCE as an IMMORTAL lake
  record, `reservoir_encoder_block`, keyed by its sha256. The swap row cites that sha256 (strong hash, not crc32). A
  block already in the lake (same sha256) is cited, not written again. If a later design keeps the trained encoder in
  an existing immortal record, a transported swap cites that record and slice instead of copying it.
- `fresh` stores no block: it is replayable from (recording seed, swap tag), which `fresh_encoder` already derives
  deterministically. Its row carries those two values and the resulting `input_crc`.
- **Cadence bound (C).** A block is n0 x 64 x 8 bytes (131 KiB at n0 = 256; it does not grow with joins, because joined
  rows are never in a block). Swaps are rare by design: at most one per sleep, and only when an encoder transport is
  registered (G1(c)'s copy/swap rows, G9's A3c). Any swap beyond one per sleep is refused by name. Storage is then
  bounded by (sleeps x 131 KiB), with deduplication by hash. At millions of units, n0 stays the birth N, so the block
  size does not scale with growth.

### r2.2 Where `fresh` and other swaps may run (challenge b; C's reading)

The rule is the HOME, not the pool: **no swap ever runs on a brain whose home is the live home.** On a scratch-home
brain (a throwaway home), swaps on `Brain.reservoir` are allowed and journaled exactly as above. This keeps G9's
transport-neuter arm A3c and its restart leg runnable (G9 R1.15). Scratch POOLS outside any brain stay as today
(no journal, no lake). D had agreed "scratch pools only"; if D objects to C's reading on re-read, this paragraph goes
back to the debate.

### r2.3 Order is lake order (challenge c)

`seq` is withdrawn. The order of joins, leaves and swaps is lake order itself: one ordered stream of this pool's
`join`, `leave` and `reservoir_encoder_swap` rows. The reservoir record (`reservoir_carrier`) gains an explicit
journal position, `structure_watermark`: the count of this pool's join, leave and swap rows applied at flush, in lake
order. A restore replays rows up to that watermark, then checks the binding. Owned by the D3 thread's restore build
(the same build as G9 section 6 item 22).

### r2.4 Conditions (C)

- **R-SWAP-UNJOURNALED, re-planted:** a swap whose journal write is made to fail (the block or row write raises). The
  swap must NOT be applied: the in-memory `w_in` is unchanged and its `input_crc` equals the pre-swap value. Plus the
  original case: a restore after a swap with no journal row names `input_crc` in its note.
- **Input width change (widening to N_IN = 700, RIW) once joined rows exist.** A joined row is 64 wide today. Widening is
  not a swap. It is a structure change that must state its own rule for joined rows before it lands, and this note does
  not choose that rule. Until then, a widening on a pool holding any joined row is REFUSED by name, so it cannot
  silently pad or truncate an earned row. RIW's thread owns the rule; G9 freezes at RIW's N (R1.11) and inherits it.
- **Sleep transaction.** A swap runs INSIDE the sleep transaction, after the join reviews, and with the same retention
  check a join has: if the sleep rolls back, the swap row and the block reference roll back with it. A swap outside
  sleep is refused (this matches r2.1's cadence).
- **Saved posed actors bind the encoder checksum.** Each swap changes `input_crc`, so every saved posed actor bound to
  the old checksum is refused on load after the swap (C's open condition on PR 30). This is intended, and disclosed: a
  swap invalidates saved actors, and the posed path re-solves on the new encoder. R-SWAP-REPLAY's planted case
  includes one saved actor, refused after the swap and re-solved.
- Disclosed: reviewer C did not read the `replace_encoder` / `transported_encoder` code; section 1's anchors are this
  branch's, read by the author.

### r2.5 Reds, updated

R-SWAP-JOINED, R-SWAP-ORDER and R-SWAP-EXPLICIT stand. R-SWAP-UNJOURNALED is re-planted per r2.4. R-SWAP-REPLAY now
reads the block from the lake by sha256 in a fresh process. New: **R-SWAP-LIVE-HOME** (a swap on a brain whose home is
the live home is refused), **R-SWAP-CADENCE** (a second swap in one sleep is refused), **R-SWAP-ROLLBACK** (a rolled-back
sleep leaves neither the swap row nor a dangling block reference applied), and **R-WIDEN-JOINED** (a widening on a pool
with a joined row is refused).

### r2.6 Retention after a swap is read after a bounded refit (reviewer C)

Readouts trained on the old encoder will usually fail a retention check right after a swap, so a check read at once
would mean no swap can ever commit. Rule: inside the same sleep transaction, the readouts that read the reservoir are
refit on the new encoder within a bounded budget (the same refit budget one sleep gives a readout after a join, at the
registered schedule, teach-split data only, never validation or test). Retention is then read once. If it still fails,
the swap and its block reference roll back with the sleep (R-SWAP-ROLLBACK). The refit budget is fixed before any swap
runs and is never extended from the result; a swap that needs more refit than one sleep allows does not commit.

### r2.7 Live-home rule DECIDED and the storage bound (reviewers C and D, 2026-12-05)

- **Decided (D's wording, C signed; C's "never" is the losing position):** no control or neuter swap on the live home,
  ever. A transported swap on the live home only after the journal is built, G9 keeps the copy form, and Luan approves
  the first live run. Built as ONE guard keyed on the live home (`feed_readout._refuse_live_home_swap`); today it
  refuses every swap there, and only that guard changes when the first live run is approved.
- **Block size follows widening (C).** r2.1's 131 KiB is at n0 = 256, N_IN = 64. At 2048 x 700 a block is about 11 MB,
  kept forever; at one per sleep that is roughly 4 GB a year. Before ANY live run this must be bounded, preferably by
  citing the brain's own immortal weight record (the trained encoder's record and slice) instead of copying the
  block, so a transported swap stores a reference, not the bytes. Until that bound is written, the live-home guard
  stays closed for transported swaps too.

## r2.8, 2026-12-05: reviewers C/D's swap conditions, built (code 3ba465ec here; db3c3221 on PR 41)

- **Commit-gated replay.** A swap row replays only when its sleep has a `sleep_mask_commit` row
  (`recurrent_pool.committed_sleeps`), the mask's A12 rule; an uncommitted sleep's swap is rolled back on restore. The
  commit row carries no pool tag, so the gate is keyed on sleep_id alone (disclosed).
- **n0 at birth.** `KernelLsmPool.n0` is set once at construction; `born_units` reads it and refuses a signed unit below
  it, or a pool with joined units and no n0. A plain LsmPool (cannot join) has n0 = n.
- **Cadence per (pool, sleep_id).** Sleep ids must be unique across restarts (the caller passes the lake-restored sleep
  counter). A reused id fails closed: the second swap under it is refused.
- **Size correction.** r2.1's 131 KiB is the raw float64 bytes. The block row stores a JSON list: measured 359,659 bytes
  (about 351 KiB) for a 256 x 64 block. Every bound above scales by about 2.7 for the stored form.
- **Ledger scan.** `journal_swap` scans the ledger's rows once per call (cadence and block dedup); once per sleep, so
  linear in lake rows per sleep. Disclosed, not optimized.
- **Dormancy.** `journal_swap` has no live caller yet (the transported swap is unbuilt); it needs a dormancy disposition
  (EXEMPT_METHOD with this note as reason) before landing, or the caller that charges it.
- **Reds added.** Real `assert_not_live_home` (the ledger's lake inside a patched live home), restarted brain (second
  process restores the record and still refuses a direct `replace_encoder`; a mutant without the flag goes red),
  deepcopy fork carries the flag, in-memory ledger refused by its own name, uncommitted swap rolled back.

## r2.9, 2026-12-05: the swap's own commit (reviewers C/D's challenge on r2.8; code b0d56cf3 on PR 41)

**Where r2.9 and r2.8 disagree, r2.9 wins.** r2.8's gate on `sleep_mask_commit` is withdrawn: that is G6's mask row,
written only when a mask was prepared, and matched by sleep id alone.
- **Which copy lands: PR 41's** (`claude/swap-replay-1205`, onto PR 38). PR 14's swap code is the pre-pool-tag copy
  (its `rebuild_joined_pool` does not filter swap rows by tag) and is not folded further; it retires when PR 41 is on
  the composed head.
- **Order = the join's order (try, write-ahead, apply at commit).** `journal_swap` draws, tries the swap on a deepcopy
  of the pool, writes the block row (once) and the swap row, and returns the staged swap and the trial copy; the running
  pool is NOT changed. After retention is judged on the copy, `commit_swap` dry-applies on the running pool, writes the
  swap's OWN `reservoir_encoder_swap_commit` row {pool, sleep_id, swap_digest (sha256 of the swap row), input_crc},
  then applies. A failed judgment drops the staged swap: nothing to roll back, the next swap draws from the unchanged
  encoder, and a restart never sees a gap.
- **Replay:** a swap row is held pending and applied only at the commit row of its pool that cites its digest and
  follows it in lake order. A commit before its swap, citing another digest, or twice is refused by name.
- **Sleep ids unique across restarts:** the caller passes the lake-restored sleep counter; a reused (pool, sleep_id)
  fails closed at `journal_swap` (tested with a fresh pool on the same lake).
- **Block row fields** are `kind, sha256, rows, cols, values` (not `shape`; my earlier relay was wrong).
- **Storage bound (replaces r2.7's figure):** measured 359,659 B per stored block at n0 = 256, N_IN = 64; about 2.9 MB at
  n0 = 2,048 (8x), about 31 MB at 2,048 x 700. At most one block per committed or staged swap, at most one swap per
  sleep, deduplicated by hash: the bound is sleeps x that size.
- **Dormancy:** the three gates pass on PR 41 (`journal_swap` / `commit_swap` are not learning verbs and their module is
  live), so no EXEMPT row is needed and none is added, since an allowlist entry for an unflagged name is itself
  dead. Disclosed instead: both have no live caller until the transported swap is built (P3 shape: reachable, not
  charged). The live-home guard stays closed.
- **Reds (PR 41):** uncommitted swap leaves the running pool and both replay paths unswapped, and a same-sleep mask
  commit does not count; a swap after a rolled-back one commits and replays with no boot refusal; sleep ids unique
  across restarts; commit without its pending swap refused; failed commit write leaves the encoder unswapped; plus
  r2.8's live-home, restarted-brain and deepcopy reds.

### r2.10, 2026-12-05: lows on r2.9 (code on PR 41, see its head)

- `commit_swap` takes the current `sleep_id` and refuses a swap staged in another sleep (D). The commit digest is over
  named fields (`SWAP_DIGEST_FIELDS`), so a later stored field does not change old digests (D).
- A size-watermark replay (`until_n`) REFUSES by name any swap or commit row of its pool (a swap leaves N unchanged, so
  size cannot place it); another pool's rows pass over; an untagged one is refused (C).
- **Owed row, dated 2026-12-05 (C):** `journal_swap` / `commit_swap` have no live caller. They wait for the
  transported-swap caller in the sleep cycle (the brain-side build that judges retention on the trial copy), which
  itself waits for the reservoir record's structure watermark (a swapped pool cannot restore without it).
- **Before any live run (both):** the storage bound is written as a number in the run's pre-registration: per swap at
  most one block row of 359,659 B x (n0 x N_IN) / (256 x 64) (about 31 MB at 2048 x 700), at most one swap per sleep
  per pool; the lake's cap on block rows is that run's pick. The live-home guard stays closed; the first live
  transported swap is Luan's own yes.
