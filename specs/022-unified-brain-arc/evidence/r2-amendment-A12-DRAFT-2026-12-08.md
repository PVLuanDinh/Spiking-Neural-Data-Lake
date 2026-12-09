# R2 amendment A12 -- DRAFT for reviewers A and B (2026-12-08; pre-rerun; no fresh-seed data read)

Not frozen. Amends 2.3 (R2-c3, R2-c7) and the stamp. Joint ruling of reviewers A and B (relayed 2026-12-09 00:07Z) is
the authority; this text is the lead's reading of it, for correction before any fresh seed is drawn.

## A12.1 R2-c3 precondition for the structural reds (O_cursor, O_rw)
A seed whose structural-ON twin reports zero pruned and zero regenerated over every night of the window reads INVALID
for O_cursor and O_rw (same pattern as the c7 INVALID rule); it is never a fired red and never a not-fired red. The
other c3 reds count on it as before. A P2 block with fewer than 6 valid seeds for O_cursor/O_rw reads NOT MET (floor
for the reviewers to set; 6 of 8 proposed).
Two new reds, built before any rerun:
- A12-R1: a seed constructed with no weight crossing zero (sign-stable substrate) must read INVALID for O_cursor, and a
  mutant of the precondition that ignores the move count must make it read RED (the precondition's own red).
- A12-R2: a planted rewire (one live weight forced across zero before the night) must produce >= 1 move and a non-empty
  O_cursor attribution; with the cursor carrier neutered the attribution must stay non-empty on the carrier.

## A12.2 R2-c7 positive control
K1g_POS is vacuous when the twin's refit is saturated (score 1.0 at the minimum model, seed 15061). Proposal: (a) a seed whose
twin refit scores 1.0 at the minimum unit count reads INVALID for the control before the arms are compared (already the
effect today, now by a stated precondition instead of a surprise); (b) add a perturbation that can move a saturated fit
(seeded full-label permutation redrawn until it differs from the original on at least one label, plus a seeded
fraction of flipped labels), with a red: the perturbation applied to a saturated twin must change W or beta. (a) is the minimum;
(b) is the fix. Confirmed by the owed three-role replay first.

## A12.3 Stamp
`platform_key()` stamps `sys.platform` mapped to {win32, linux, darwin}; the literal "cloud" is removed. Old records stay
unchanged and carry a NOTES line. Lands with a battery.

## A12.4 Reruns
Fresh-seed reruns of P2 and P3 (new seed blocks claimed in SEEDS.md, none of 15040-15047 or 15060-15067) run only after this
amendment is frozen and its reds are built. The old blocks stay spent: P2 RED, P3 NOT MET, 15061 INVALID by the pre-registered rule.
