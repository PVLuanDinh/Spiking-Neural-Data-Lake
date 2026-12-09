# R2 amendment A12 -- DRAFT v2 for reviewers A and B (2026-12-08; pre-rerun; no fresh-seed data read)

Not frozen. v2 folds the reconciled A+B ruling (relayed 2026-12-09 00:11Z). A12 does NOT freeze before the three-role
replay of seed 15061 returns. Amends 2.3 (R2-c3, R2-c7) and the stamp.

## A12.1 R2-c3 precondition for the structural reds (O_cursor, O_rw)
- A seed whose structural-ON twin (`twin_rw`) reports zero pruned and zero regenerated over every night of the window reads
  INVALID for O_cursor and O_rw (the c7 INVALID pattern). It is never a fired red and never a not-fired red.
- Floor: a P2 block needs at least 6 of 8 valid seeds for O_cursor/O_rw. Each block claims 2 reserve seeds up front in SEEDS.md.
  An INVALID seed is replaced by the next reserve in order. More than 2 invalid seeds means the block reads UNREAD /
  instrument finding, never a pass on fewer seeds.
- Report per block: the vacuity rate (INVALID seeds over seeds drawn) and the move counts per valid seed (pruned,
  regenerated per night). Disclosed limit: coverage is thin, about one move per valid seed (7 of 8 spent seeds moved exactly
  one slot, night 0, turnover 0.002).
- Two reds built before any rerun: A12-R1, a sign-stable substrate (no weight crosses zero) must read INVALID for O_cursor, and
  a mutant precondition that ignores the move count must read RED. A12-R2, a planted rewire (one live weight forced across
  zero before the night) must give >= 1 move and a non-empty O_cursor attribution, and with the cursor carrier neutered the
  attribution must differ.

## A12.2 R2-c7 precondition only
- A seed whose twin refit scores 1.0 at the minimum model (seed 15061: prior [20, 2, 1.0], twin [40, 2, 1.0]) reads INVALID
  for the positive control by a stated precondition. It is measurable and fixed before data. Replacement from reserves, same floor
  rule as A12.1 (P3: at least 6 of 8 valid, 2 reserves, more than 2 invalid = UNREAD).
- The stronger perturbation is NOT in A12. It stays an owed option and returns to both reviewers only if saturation proves
  common. Gate for it (A): the replay confirms saturation, and applied report-only to all 8 spent P3 states it moves W or beta on
  every seed. Then it replaces K1g_POS for all seeds (never alongside it): one seeded label permutation, redrawn until it differs
  from the original, no flipped fraction. If the replay shows another cause, c7 goes back to the reviewers.

## A12.3 Stamp
`platform_key()` stamps `sys.platform` with the pin rule's key names (win32, linux); the literal "cloud" is removed. An unknown
platform fails (raises). Old records stay unchanged, with a NOTES line. New red: an aggregate run with a `--platform` that
mismatches the records' stamp must refuse. Lands with a battery.

## A12.4 Reruns
Fresh seeds (blocks plus 2 reserves each) are claimed in SEEDS.md only after the freeze. None of 15040-15047, 15060-15067 is reused.
The old blocks stay spent: P2 RED, P3 NOT MET, 15061 INVALID by the pre-registered rule. The live restart cannot cite R2 until a
valid P2 and P3 exist.

## Owed before freeze
Three-role replay of seed 15061 (pre_K1g0, twin_K1g, K1g_POS) with the refit score logged on the rotated and unrotated buffer; runs
when HEAVY-RUN.lock frees (held by the G3 POOL run). Result and freeze candidate go to both reviewers.
