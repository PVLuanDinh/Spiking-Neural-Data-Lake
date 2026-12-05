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
