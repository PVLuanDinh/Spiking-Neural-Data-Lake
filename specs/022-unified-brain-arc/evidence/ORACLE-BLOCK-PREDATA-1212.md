# Oracle paired block, main vs landing (pre-data, 2026-12-12) -- DRAFT for A+B freeze

Ruling: reviewers A+B, relayed by the coordinator 07:38Z. The win32 bisect named c2418a746 (refit
reseed, per (seed, batch id)) as first-bad, but seeds then move both ways at three more points, so a
fresh paired block decides, not per-seed chasing. B: landing minus main is negative on all 6 non-zero
seeds of the 8 (mean -0.038, about 1 in 64 by chance), which argues against a pure reshuffle. The
per-seed floors and A's per-seed block condition are WITHDRAWN for this test; the 8-seed floors
(ORACLE_WIN32_T4OFF_FLOORS) stay as a tripwire only. This block GATES LANDING.

## 1. Question

Is the landing tree's L-R1 oracle (ORACLE_PREVCAT acc minus its persistence floor) non-inferior to
main's on the real stream, or is the loss a cost of c2418a746 and its successors?

## 2. Design

- Sides: main 6380fd807 vs the landing head (the landing lane names its sha before any seed runs; it
  is written into this note by a dated line, nothing else changes). Paired on the same seeds.
- Seeds: 51000-51047 (n = 48), fresh, outside every claimed block; the board claim is the
  coordinator's (SEEDS.md line to be written BEFORE the first seed runs). If the board moves the
  block, the driver's BLOCK line and this line change before the freeze, never after.
- SEED CLAIM (dated 2026-12-12 ~07:55Z, coordinator-authorised 07:49Z): 51000-51047 CLAIMED for the
  oracle paired block, owner PR 23. Overlap check (cloud): no SEEDS.md is tracked in git on main, PR 23
  or any of the 307 origin branches; ranges in .md/.txt on the 80 most recent branches and in every
  commit message: none overlaps 51000-51047 (nearest claimed: 50428-50451). The machine board
  (SEEDS.md on Luan's PC, outside git) was NOT readable from the cloud: the landing lane checks it and
  adds the board line there before the first seed; an overlap there moves the block before the freeze.
- Platform: win32, real perception packs, T4 forced OFF on both sides (main has no T4; the patch is a
  no-op there).
- Driver: tests/oracle_block_win32.py, sha256 784040f924d3d1c445785535e16180b99b393c5001a99154834b0f4558d0c385
  (copy /mnt/project-files/g3/oracle-bisect-win32-1212/oracle_block.py). One run per side
  (`--checkout <side> --seeds 51000-51047 --out <side>.jsonl`; resumable, skips finished seeds), then
  `--read main.jsonl land.jsonl` ONCE. Each cell is the checkout's own `_l_cell` (throwaway home,
  persist=False). No edit of the driver after the freeze; a crashed seed is re-run unchanged and listed.

## 3. Read (one read, after both sides hold all 48 seeds)

- Statistic: per seed d = oracle(landing) - oracle(main), oracle = acc - pers. Paired mean of d with a
  ONE-SIDED 95% lower bound (t, n - 1 df).
- Non-inferiority margin 0.03. CHOSEN, not derived (about the size of the 8-seed gap, -0.038, and
  above the seed-level noise seen there); it is a statement of what loss is tolerable, recorded as such.
- RESHUFFLE HOLDS only if BOTH: the lower bound > -0.03, AND the seeds split roughly evenly (two-sided
  sign test over non-tied seeds, p >= 0.05; tie = |d| <= 1e-9).
- Otherwise: a DISCLOSED COST against c2418a746 and its successors, owed a fix (its own row); the
  read reports the mean, the bound and the split either way.
- Refusals (the read prints REFUSED and reads nothing): any seed off the packs, not win32, a dirty
  checkout, rows from more than one head per side, or a seed set other than 51000-51047.

## 4. Sizing

Planning SD of d = 0.07 (the 8 landing diffs spread about 0.04; doubled-ish for the unknown main
pairing; the pilot rows are not sized on). One-sided alpha 0.05, power 0.80 at a true difference of
0: n = ((1.645 + 0.842) x 0.07 / 0.03)^2 = 33.7, about 36 with the t correction. n = 48 covers SD up
to 0.08 at that power. If the true loss is 0.03 or more, the bound clears the margin with at most 5%
probability by construction.

## 5. Reported on the same block (report-only, no bar)

- CAP1 DEAD count per side (a CAP1 cell whose readout answered the prior on every held-out row).
  Main predates the all-tie fix (e50b20b9f), so on main an all-tie row answers column 0 and is not
  counted: main's DEAD count is no-spike DEAD only. Disclosed, not corrected.
- FINDING RB6-HISTORY-MARGIN per side: the grower's e1 - (e1-0) unseen-order margin on
  memory_diagnostic.rb6_stream(seed), mean and count negative.

## 6. After the read

A dated amendment replaces the per-seed floors in tests/test_real_percept_stream.py with the block's
bound and the DEAD count (A+B sign the wording). The result goes to the coordinator for A+B first;
nothing to Luan before their signed sentence.
