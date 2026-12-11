# Refit-recovery read: confirmatory line (2026-12-11 ~01:06Z, C+D ruling)

Binds the confirmatory run of REFIT-RECOVERY-PREDATA-DRAFT-1211.md r1 (signed 7b692024), after the
pre-pilot line (38e8574c) and the pilot (f80f6c8d, never counted). Committed before the seeds are
claimed. n = 56 (upper 80% SD bound, multi; rank1 49; cap 64). Margins: the dose read's, sha 8914df0f.

1. **The PERMUTE check moves onto the confirmatory seeds.** Reason, named: on the pilot, rank1's
   permuted frozen read fell below unpermuted COIN-FROZEN by more than the margin in the mean but read
   only "LOSS BEYOND MARGIN, NOT SHOWN" at 4 seeds (multi read HARM). On the 56 seeds, the PERMUTE
   frozen read must fall from the unpermuted COIN-FROZEN with the label HARM on both streams at 512;
   otherwise the whole read is VOID and unlabelled (`refit_reading` sets read_void
   PLANTS_DID_NOT_FIRE and drops every label; red
   `test_a_plant_that_does_not_fire_voids_the_whole_refit_read`).
2. **Re-checked on the same 56 seeds:** NOCOIN exact zeros (frozen and refit), HALFPERM HARM against
   NOCOIN-REFIT at 512 on both streams, and the PERMUTE refit equal to COIN-REFIT within 1e-9. Any
   failure voids the whole read the same way (seed-level checks void their seed by name, as before).
   So the confirmatory runs all four arms (COIN, NOCOIN, PERMUTE, HALFPERM).
3. **Recovered fraction:** the per-seed minimum and the count of seeds below 0.5 (`below_half`) are
   reported beside the median and quartiles, at 512 and 1,024.
4. **Luan's note** keeps the input gain 1.0 result beside the primary. If the primary reads
   "recovers", it must say that recovery at gain 1.0 is not shown for multi (pilot: multi still lost
   0.10-0.13 after the refit at gain 1.0).

Run: `refit_pilot.py <out> <56 seeds>` (no --confirm: all four arms) from a detached checkout at this
line's commit; read: `read.py refit <out> 8914df0f52acce3ff88b58e230e09edad96c349c`.
