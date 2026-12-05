# G5 D1 source binding: pre-binding dry run against PR 18 (2026-12-05, cloud) -- VOID ON LANDING

**Not a binding.** `SOURCE_BINDING` stays `None` on PR 25; no registered D1 block can run from it. Per the AMD-1 ruling
(option A), the binding is re-taken after PR 18 lands on main. This dry run makes that re-take one re-run, not a build.
Every number here is VOID the moment either branch moves; it is recorded to show what the re-take will find.

## How it was taken

Scratch worktree (not pushed): PR 18 head `0894a340` with PR 25 head `273d8f51` merged in. The only conflict,
`tests/test_g8_move_gate.py`, is outside the bound set. Then `g5_part_d_campaign.source_identity()` (LF sha256 of every
BOUND_SOURCES entry) and `pool_pin()` over the 32 REGISTERED_POOL_SEEDS (confirmatory, reserve, dev, dev reserve), in a
throwaway home. The same was read on PR 25 alone (main `f37dd1bf` based) for comparison.

## Findings

1. **One bound path moves.** PR 18's GAP7 commit 7 (`8a68875b`) moves `instruments/g5_part_d_adaptors.py` to
   `readout/g5_part_d_adaptors.py` byte-identically (same LF sha256 `36f88414...`, equal to A2's fbb1f38e witness). As
   written, `source_identity()` raises FileNotFoundError on the merged tree. The re-take must re-point that one
   BOUND_SOURCES entry (and WITNESS_FBB1F38E's key) in the dated source-binding amendment. Nothing else changes for it.
2. **Four bound files change under PR 18:** `instruments/g5_part_d_cells.py` (12 lines), `instruments/g5_readout_cells.py`
   (4), `readout/interaction_learning.py` (85), `reservoir/recurrent_pool.py` (66): GAP7 moves, E5 manifest ports and
   the posed/feed engine ports. Their hashes below are the merged tree's, so the binding must be taken on the landed
   bytes, never on PR 25 alone.
3. **The behavioural pin does not move.** The factory pool's CRC is identical on PR 25 alone and on the merged tree for
   all 32 registered seeds (11410-11425 included). So PR 18's edits to `recurrent_pool.py` and the brain leave the
   D1 pool's draws unchanged; the four file hashes change, the pool does not.
4. The four `engine/brain.py::` segments (RESERVOIR_SEED_BASE, RESERVOIR_SEED_MAX, reservoir_recording_seed,
   make_reservoir) are unchanged by PR 18.

## Merged-tree source hashes (LF sha256; VOID on landing)

| bound source | sha256 | vs PR 25 alone |
|---|---|---|
| `engine/brain.py::RESERVOIR_SEED_BASE` | `514653d3700cddfdb380ba56a30c31c43d0279418bd5a886cfcea7cdb076970d` | unchanged |
| `engine/brain.py::RESERVOIR_SEED_MAX` | `6ad4ed12aa7e9b70dfd021bbc3c6040643b19a0d027ceae8cbac93c60799f21c` | unchanged |
| `engine/brain.py::make_reservoir` | `8ed7a1d4972350c8873857f5de7da6639b10c70b12f7b8c55ebcf257a397dc9d` | unchanged |
| `engine/brain.py::reservoir_recording_seed` | `ef25da061b3ad6f7d881eb6c2724930ad86e6ee1bb774c75661a373de498afc0` | unchanged |
| `instruments/g5_part_d_cells.py` | `c44d36ef4fc333de5528f5fe94ec1deed0a03f005f7a54773d774b660302b94f` | CHANGED by PR 18 |
| `instruments/g5_part_d_reading.py` | `683f64fde1189956678398a76e02cf5d70689d552afe4886db289835d097407a` | unchanged |
| `instruments/g5_readout_cells.py` | `ec424a8a90e8490d740146e74e97c02533c41a854c08b25b0be3c5ca25889b09` | CHANGED by PR 18 |
| `readout/g5_part_d_adaptors.py` | `36f88414222056e38f4893316b22fed38cd93f9448654be6724eb11ee5c24cab` | unchanged |
| `readout/interaction_learning.py` | `2ed213cb13106d3fa588368022696163b417f1d917c36345e2574bf5abb894cf` | CHANGED by PR 18 |
| `reservoir/recurrent_pool.py` | `da4ed90245ee71eb6392b1a6ae57271cb0cdb051f6996a887b025ecd5a2ef129` | CHANGED by PR 18 |

`instruments/g5_part_d_campaign.py` (provenance only, never bound): `6e8a30663fa882ba0eb2bbf9c7eff4cf7cb8efa8ad2ca7adcb71585c11e0d5ee` on the merged tree.

## Merged-tree pool pin (crc32 of pre, w, w_in per seed; equal to PR 25 alone; VOID on landing)

| seed | crc |
|---|---|
| 11410 | 2667571426 |
| 11411 | 1830760856 |
| 11412 | 251179177 |
| 11413 | 1209691562 |
| 11414 | 3347589428 |
| 11415 | 1282717324 |
| 11416 | 4074521113 |
| 11417 | 1670302535 |
| 11418 | 3033985736 |
| 11419 | 3450416256 |
| 11420 | 3065907350 |
| 11421 | 661302383 |
| 11422 | 1463743368 |
| 11423 | 2376685523 |
| 11424 | 4183097036 |
| 11425 | 1993776052 |
| 11510 | 3214576453 |
| 11511 | 1987528265 |
| 11512 | 4124453716 |
| 11513 | 336834002 |
| 11514 | 144655639 |
| 11515 | 4132109368 |
| 11516 | 112669534 |
| 11517 | 3461884860 |
| 11518 | 2025497830 |
| 11519 | 3970964285 |
| 11520 | 795206401 |
| 11521 | 1445602659 |
| 11522 | 4224535204 |
| 11523 | 3788171530 |
| 11524 | 3433813433 |
| 11525 | 593473404 |

## The re-take, after PR 18 lands

Rebase PR 25 onto the landed main, re-point the adaptors path, re-run `source_identity()` and `pool_pin()` in a
throwaway home, compare with these tables (any difference is a change that landed after this dry run, to be read
before binding), write the dated source-binding amendment with `SOURCE_BINDING = {"sources": ..., "pool_pin": ...}`,
both reviewers.
