# Oracle paired block, main vs landing (pre-data, 2026-12-12) -- DRAFT for A+B freeze

Ruling: reviewers A+B, relayed by the coordinator 07:38Z. The win32 bisect named c2418a746 (refit
reseed, per (seed, batch id)) as first-bad, but seeds then move both ways at three more points, so a
fresh paired block decides, not per-seed chasing. B: landing minus main is negative on all 6 non-zero
seeds of the 8 (mean -0.038, about 1 in 64 by chance), which argues against a pure reshuffle. The
per-seed floors and A's per-seed block condition are WITHDRAWN for this test; the 8-seed floors
(ORACLE_WIN32_T4OFF_FLOORS) stay as a tripwire only. This block GATES LANDING.

## 1. Question

Is the landing tree's L-R1 oracle (ORACLE_PREVCAT acc minus its persistence floor) non-inferior to
main's on the real stream? The block decides LANDING VS MAIN AS SHIPPED. It cannot attribute a loss
to c2418a746: main predates the all-tie fix e50b20b9f, so d mixes that fix with the reseed and the
T5 commits (section 5 reports the tie share).

Bisect context (win32, T4 off, 8 seeds; landing lane 07:54Z): the oracle moves at three commits:
c2418a746 (reseed) mean -0.0181 -> -0.0431 (seed 4 0 -> -0.067, seed 7 0 -> -0.136; 176b3a9ea reads
the same); e0478c561 (T5 commit/prune at a later sleep) -0.0344 (seeds 0, 4 back to 0, seed 6
-0.050, seed 7 -0.153); 39d750a9a (T5 write-ahead commit) seed 3 -0.011 -> -0.106; 3f3bacb35 seed 3
-0.111, mean -0.0469.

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
- Driver: tests/oracle_block_win32.py, sha256 3eff7aab52e408fd10be9523177c3a8fbe65f9da7e32e5ac80480aa2b3576c19
  (copy /mnt/project-files/g3/oracle-bisect-win32-1212/oracle_block.py). One run per side
  (`--checkout <side> --seeds 51000-51047 --out <side>.jsonl`; resumable, skips finished seeds), then
  `--read main.jsonl land.jsonl` ONCE. Each cell is the checkout's own `_l_cell` (throwaway home,
  persist=False). No edit of the driver after the freeze; a crashed seed is re-run unchanged and listed.

## 3. Read (one read, after both sides hold all 48 seeds)

- Statistic: per seed d = oracle(landing) - oracle(main), oracle = acc - pers. Paired mean of d with a
  ONE-SIDED 95% lower bound (t, n - 1 df).
- Non-inferiority margin 0.03. CHOSEN, not derived (about the size of the 8-seed gap, -0.038, and
  above the seed-level noise seen there); it is a statement of what loss is tolerable, recorded as such.
- Split: ONE-SIDED sign test over non-tied seeds in the direction of landing worse (A); tie =
  |d| <= 1e-9; "negative split" = p < 0.05.
- The three outcomes are in section 6; the read prints which.
- Refusals (the read prints REFUSED and reads nothing): any seed off the packs, not win32, a dirty
  checkout, rows from more than one head per side, or a seed set other than 51000-51047.

## 4. Sizing

Planning SD of d = 0.07 (the 8 landing diffs spread about 0.04; doubled-ish for the unknown main
pairing; the pilot rows are not sized on). One-sided alpha 0.05, power 0.80 at a true difference of
0: n = ((1.645 + 0.842) x 0.07 / 0.03)^2 = 33.7, about 36 with the t correction. n = 48 covers SD up
to 0.08 at that power. If the true loss is 0.03 or more, the bound clears the margin with at most 5%
probability by construction.

## 5. Reported on the same block (report-only, no bar)

- TIES (A+B): all-tie fired rows counted from the SCORES on both sides by a read-only spy on
  NGSNN.decide (main's code unchanged): per seed, the last held-out decide and the run total, for the
  oracle arm. Plus a report-only d0 with ties scored alike: landing's oracle arm re-run with tied
  rows answered by the bare argmax (column 0, main's behaviour), d0 = oracle_col0(landing) -
  oracle(main); run only on seeds where a tie occurred (else the same run). If ties are nonzero, the
  read names how much of d they carry (mean d - mean d0).
- CAP1 DEAD count per side (a CAP1 cell whose readout answered the prior on every held-out row).
  Main predates e50b20b9f, so on main an all-tie row answers column 0 and is not counted: main's DEAD
  count is no-spike DEAD only. Disclosed, not corrected.
- FINDING RB6-HISTORY-MARGIN per side: the grower's e1 - (e1-0) unseen-order margin on
  memory_diagnostic.rb6_stream(seed), mean and count negative. Report-only here (A+B asked whether
  it becomes a reported cell with its own read; until they say so it is printed, never judged).

## 6. Outcomes and landing ("gates landing" = landing waits for this read)

- (A) bound > -0.03 and no negative split: reshuffle holds; LAND.
- (B) bound > -0.03 but the one-sided sign test says landing is worse: LAND WITH THE COST
  DISCLOSED, and live percept readouts stay FENCED until a fix row lands (B's fence).
- (C) bound <= -0.03: LANDING WAITS for a fix row, or for reverting c2418a746 and its successors on
  the percept path; the result note names which (A+B). On (C) A's "waits" stands over B's "land
  fenced"; B's fence applies to (B) only.

## 7. After the read

A dated amendment replaces the per-seed floors in tests/test_real_percept_stream.py with the block's
bound and the DEAD count (A+B sign the wording). The result goes to the coordinator for A+B first;
nothing to Luan before their signed sentence.

## 8. Dated lines before seed 1 (2026-12-12 ~08:00Z; A froze at dc2310700, B's last fold; driver sha unchanged)

- SECTION 6 NUMERIC TRIGGERS (B), written exactly; they supersede the wording of section 6 where they
  differ:
  - (A): one-sided 95% lower bound on mean d > -0.03 AND one-sided sign test p >= 0.05.
  - (B): lower bound > -0.03 AND sign test p < 0.05.
  - (C): lower bound <= -0.03, OR the landing CAP1 DEAD count exceeds main's (B's add).
- RB6 SECONDARY READ (A+B merged; section 5), report-only, NOT gating landing: per seed paired
  d_rb6 = margin(landing) - margin(main); its mean, one-sided 95% lower bound and two-sided 95% CI,
  and the count of negative-margin seeds per side. If the lower bound is below 0 (A's stricter
  trigger), FINDING RB6-HISTORY-MARGIN ("history costs accuracy") is owed a fix row before the first
  live restart on this build, and the restart ask names it. The finding record names the -0.147 flip
  at c2418a746 (finding-t4-oracle-1212.md, win32 bisect section). No non-inferiority margin, so
  nothing more is concluded.
- The frozen driver (sha256 3eff7aab52e408fd10be9523177c3a8fbe65f9da7e32e5ac80480aa2b3576c19) does
  not compute the DEAD trigger or the rb6 paired read, so both come from a SECOND read script on the
  same two files, run once beside the driver's --read: tests/oracle_block_rb6_read.py, sha256
  a85a918b6dbc6dde4d6e393aeeba8338eba36676cd6771ebbbfd95a2826c9c98
  (copy /mnt/project-files/g3/oracle-bisect-win32-1212/oracle_block_rb6_read.py):
  `python -P tests\oracle_block_rb6_read.py main.jsonl land.jsonl`. Its "FINAL OUTCOME" line is the
  section 6 outcome; the driver's own OUTCOME line (bound and sign test only) is superseded by it
  wherever they differ.
- DATED 2026-12-12 ~08:06Z (A's condition on carrying the freeze; read-only change, the runs are
  untouched): the DEAD trigger compares LIKE FOR LIKE. A CAP1 cell is DEAD on either side when every
  held-out row of its last refit had no answer, silent OR all-tie. Landing's abstentions already
  include its all-tie rows (e50b20b9f). Main predates that fix, so its all-tie rows come from the
  driver's read-only score spy on the last held-out decide (tied_scores_last). Second read script
  re-pinned: tests/oracle_block_rb6_read.py sha256 9eaa241e4225e55cd33255d01de04319976a014bb5640eb91e96d449c4436d86 (replaces a85a918b...; copy refreshed at the
  same /mnt path). Driver sha unchanged (3eff7aab...).
- (A, low) RECORD: the driver's OUTCOME line, and its DEAD line (main no-spike only), are SUPERSEDED
  by the second script's FINAL OUTCOME and DEAD lines. The result note cites only the FINAL OUTCOME.
- DATED 2026-12-12 08:06Z LANDING SHA: the landing side is bc0577d8c (claude/land-g3-fixes-1211,
  local on the PC at the start; the landing lane pushes it); main is 6380fd807. The PC's SEEDS.md line
  for 51000-51047 is written (coordinator, 08:06Z). Runs started 08:06Z, after A's freeze at dc2310700
  and B's at 1f213ea04; the read-script re-pin above (A's like-for-like DEAD) touches the read only.
- DATED 2026-12-12 08:11Z (A+B hold their freezes on read script 9eaa241e, now frozen too): the read
  script was finalised at 566d5f49d AFTER the runs started (08:06Z) but BEFORE any read. Only progress
  counts had been seen, no row had been opened, and the driver was unchanged (3eff7aab). The change
  can only favour landing: main's all-tie cells now count as DEAD too, so main's DEAD count can only
  rise and the DEAD arm of (C) (landing DEAD > main DEAD) becomes less likely, never more.
