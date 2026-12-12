# G5 D1 source binding: re-take on landed main (2026-12-10, cloud): PROPOSED, NOT BOUND

`SOURCE_BINDING` stays `None` on PR 25. This record reads what a binding would pin on the landed bytes. It replaces the
VOID pre-landing dry run (G5-D1-PREBINDING-DRYRUN-1205.md). Every number is VOID the moment a bound file moves.

## How it was taken

PR 25 at `35cf4b05` = PR 25 `1bab93e7` + an ordinary merge of main `6380fd80` (the certified record of Dec 8). The only
conflict was the move-gate pin, outside the bound set: `_MOVED` is 354, measured by import. I ran
`g5_part_d_campaign.source_identity()` (LF sha256) and `pool_pin()` over all 32 REGISTERED_POOL_SEEDS in a throwaway home.

## Findings

1. **No path moves.** PR 18's move of `g5_part_d_adaptors.py` to `readout/` is not on main. The bound path stays
   `instruments/g5_part_d_adaptors.py` (LF `36f88414...`, equal to A2's fbb1f38e witness). No BOUND_SOURCES edit is needed.
2. **Main changed two bound files** since PR 25's `1bab93e7`: `readout/interaction_learning.py` (+24/-25 lines) and
   `reservoir/recurrent_pool.py` (+146/-4).
3. **The behavioural pin does not move.** The factory pool's CRC on all 32 registered seeds (11410-11425, 11510-11525)
   equals the Dec 5 dry run's table exactly. Main's edits leave the D1 pool's draws unchanged.
4. The four `engine/brain.py::` segments are unchanged.

## Source hashes on 35cf4b05 (LF sha256)

| bound source | sha256 |
|---|---|
| `engine/brain.py::RESERVOIR_SEED_BASE` | `514653d3700cddfdb380ba56a30c31c43d0279418bd5a886cfcea7cdb076970d` |
| `engine/brain.py::RESERVOIR_SEED_MAX` | `6ad4ed12aa7e9b70dfd021bbc3c6040643b19a0d027ceae8cbac93c60799f21c` |
| `engine/brain.py::make_reservoir` | `8ed7a1d4972350c8873857f5de7da6639b10c70b12f7b8c55ebcf257a397dc9d` |
| `engine/brain.py::reservoir_recording_seed` | `ef25da061b3ad6f7d881eb6c2724930ad86e6ee1bb774c75661a373de498afc0` |
| `instruments/g5_part_d_adaptors.py` | `36f88414222056e38f4893316b22fed38cd93f9448654be6724eb11ee5c24cab` |
| `instruments/g5_part_d_cells.py` | `82b695a2077310b1f4f1737f69590752d471f5f98f7fcb7d22df4306ce062172` |
| `instruments/g5_part_d_reading.py` | `683f64fde1189956678398a76e02cf5d70689d552afe4886db289835d097407a` |
| `instruments/g5_readout_cells.py` | `129c048e3116a169a7b1a84b76307a4570830f80c1ecd5ae0aa59a938edd5bdd` |
| `readout/interaction_learning.py` | `ead03e86523f50f62c22e416ace19130f818739de1682ee7dbb17ee89a2f86ce` |
| `reservoir/recurrent_pool.py` | `4ee0bfede1379f783cc84bc25cfdef76761005965edcb39732a57a1c5b1581ee` |

`instruments/g5_part_d_campaign.py` is provenance only, never bound: `16cc4336a36d152263aa10cd10d55d15c320937166442688ea4c6a3bb7cca229`.

Pool pin: unchanged from the Dec 5 table (32 of 32 equal).

## Recommendation (for reviewers C+D)

Do **not** set `SOURCE_BINDING` yet. AMD-5 holds the confirmatory block (READOUT_HOLD) and pauses dev runs (DEV_PAUSE)
until the readout-encoding row decides. Its decision will most likely change the label arms' reader in
`g5_part_d_cells.py` / `interaction_learning.py`, which would void any binding taken now.

The binding is taken in the same dated amendment that lifts AMD-5 and names the readout row's decision, on the bytes
that carry the new reader. It is one re-run of this record. Until then, this record shows that main's landing did not move
the D1 pool.

## Reviewer C's conditions (2026-12-10)

C confirmed keeping `SOURCE_BINDING` None, with the binding going in the amendment that lifts AMD-5, on two conditions:

1. **Owed at binding time:** re-run `pool_pin()` on the binding bytes on all 32 registered seeds and attach the table to
   that amendment. This record's table is NOT reused.
2. **D1 dev or SD numbers taken on pre-6380fd80 bytes.** Read from the campaign's ledger and the frozen plan:
   - No D1 dev run on the AMD-4 block 11510-11525 was ever taken. `EXPOSED = ()`; DEV_PAUSE has refused them since AMD-5.
   - No SD or pilot number exists for sizing. The Part E pilot block 11600-11607 (SD of d, k, Delta*, the P-E0 margin) is
     "NEEDS A RUN" in the frozen plan and has not run.
   - Numbers that do exist on older bytes are the SPENT blocks in `g5_part_d_campaign.SPENT`: 11400-11407 (D1 dev,
     exposed, notes (b)/(d)), 11456-11463 (PD-P1 attempt 1), 11472-11479 (PD-P1 attempt 2, post-data) and 11500-11507
     (the clean PD-P1 read). All were taken before this branch, on pre-6380fd80 bytes and on the binary-feature reader
     AMD-5 names. None sizes D1, and none is re-run (spent seeds are never run again). Under AMD-5 any of their
     reader-dependent numbers are read as that instrument's, not the reservoir's capacity.

## Reviewer D's conditions (2026-12-10)

D confirmed keeping `SOURCE_BINDING` None, with the binding going in the amendment that lifts AMD-5, on three conditions:

1. That amendment re-runs this re-take on the bytes as they are then, with the pool pin equal on all 32 seeds. It also
   pins the readout-encoding row's decision and the sha256 of the adopted reader file.
2. Until then, D1 seeds stay held under AMD-5: none read, none counted.
3. The LF sha256 table above is provenance only and is never cited as a binding.
