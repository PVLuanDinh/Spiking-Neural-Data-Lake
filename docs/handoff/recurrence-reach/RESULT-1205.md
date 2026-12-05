# Recurrence reach: result (2026-12-05, pre-data text r2 at 1964d28b, driver 328fb71d)

UNCERTIFIED, draft PR 31. Posed code 9ae29fd4 (clean tree), brain seeds 100-107, 10 teach
epochs, 11 problems, 0 bind errors, the R2 latch never closed, no seed VOID (ENC0 moved lines and
NEG/ZERO had other params and moved lines at T_in 2 on every seed and problem). Rows: out/,
reader read.py, its output READ-OUTPUT.txt.

| Problems | Turns | Label | NEG lines moved (min-max over seeds) | answers changed |
|---|---|---|---|---|
| ii.xor, ii.twin, aii, c1d, ac1d | 1 | **BLIND** | 0 (0 membrane values too) | 0 |
| i.S0C0, i.S1C0, i.S0C1, i.S1C1, U, U_S | 3 | **REACHES LINES** | 170-242 of 2048 (ZERO 96-151) | on 1-5 of 8 seeds per problem, never all 8 |

No problem is REACHES ANSWERS, so under the merged (a2) rule no posed held read today counts as a
judged read of the wiring: on the five 1-turn problems it is HELD BY STRUCTURE / NOT READ; on the
six 3-turn problems it is reported, not counted (sensitivity not shown).

Cause, 1-turn problems: carried with no reset (C1) moves 63-100 of 1024 lines (c1d/ac1d 778-1023 of
8192) and T_in 2 (C2) moves 21-93 (c1d/ac1d 390-582), so each change alone restores reach; scaling
the weights x16 (C3) moves 0. By the text's rule the block is the first tick after a reset: with
T_in 1 the read is that tick, and no earlier spike exists for recurrence to deliver. Magnitude is
not the cause.

Join-sized cell (report): on 1-turn problems, single joins and the 8-join copy move 0 lines. On
3-turn problems a single join moves at most 2-9 born lines, the 8-join copy 0-27 of 2048, and
answers changed in 2 of 48 (seed, problem) cells (i.S1C0 seed 100: 3; i.S1C1 seed 103: 2).

Disclosures:
- The learners are not solved: intact correct is near chance (for example ii.xor 0-2 of 4, i.* about
  4 of 8). Answer counts are from 10-epoch unsolved learners, learner seed 0 on every brain seed.
- The six 3-turn problems read the same turn texts on a seed, so their line counts are identical;
  only answers differ.
- REACHES LINES is bound to the reader at 9ae29fd4 and is re-read after any readout-encoding change
  (T131).
