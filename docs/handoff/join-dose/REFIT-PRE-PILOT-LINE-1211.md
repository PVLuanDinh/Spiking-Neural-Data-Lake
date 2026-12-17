# Refit-recovery read: pre-pilot line (2026-12-11 ~01:02Z, C+D joint ruling)

Binds the pilot of REFIT-RECOVERY-PREDATA-DRAFT-1211.md r1 (signed 7b692024) on seeds 48479-48482
(SEEDS.md line 138, board 1af4aa0). Build 9ade6213; this line's commit adds only the register items
below and this text. Pilot cells are never counted.

1. **HALFPERM replaces the half-zeroed plant** (Amendment 1, accepted). The swap was found on dev
   seed 0 only, by the build's red, before any pilot seed was opened. Gate: HALFPERM must read HARM
   against NOCOIN-REFIT at 512 on both streams, or the read is not run. The permute plant's frozen
   reference is the unpermuted COIN-FROZEN (dated clarification in r1 section 4).
2. **Disclosures.** The all-lines refit is overfit-confounded and report-only. The primary born-line
   refit (256 features plus bias on 299 training rows) is also in the overfit regime: the paired
   contrast is fair, but absolute MC levels are not comparable with E1's well-posed numbers. The same
   applies to the signed dose read: its born MC of 0.208 / 0.355 are low-data levels; its paired HARM
   stands.
3. **Register (i):** JOIN_GROWTH_LIMIT is a dated safety hold on the live join path only. Comment
   reworded ("live joins hold here until the drift ruling, never a capacity bound"); static red
   `test_join_growth_limit_is_read_only_on_the_live_join_path`.
4. **Register (ii):** dated line in the G9 campaign prereg draft (item 1's T117a gate withdrawn; G9
   pilots run with joins off; each pilot row records join count 0, else G9_POOL_WIDTH_CHANGED).

Run: `refit_pilot.py <out> 48479 48480 48481 48482` from a detached checkout at this line's commit;
read: `read.py refit <out> 8914df0f52acce3ff88b58e230e09edad96c349c`.
