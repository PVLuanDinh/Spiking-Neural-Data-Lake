# Oracle FRESH paired block (fix row step 4) -- PRE-DATA (2026-12-14)

Fix row "refit candidate streams", step 4 (ORACLE-BLOCK-RESULT-1212.md ruling and its dated lines of
2026-12-14), under the FROZEN 1212 read rule (ORACLE-BLOCK-PREDATA-1212.md sections 3, 6 and 8,
unchanged). Text from reviewer B (2026-12-14), folds A+B.

## Sides and scope
- main **697c0961b** (not 6380fd807, which the first block used: 206 commits later; d is not compared
  across the two blocks as one effect) vs the **landing batch head** of draft PR 89
  (claude/project-thread-h3yg19): land-g3-fixes-1211 + PR 23 + main 697c0961b + PR 31/80 + PR 44/86 +
  the step 3 seed key (a271c38f4). The scope is landing vs main AS SHIPPED, so PR 23's later rows and
  the merges are in. The landing sha is written below as a dated line before seed 1; any later commit
  on the percept or grower path (src/snn_data_lake/growth/, sensorimotor percept encoding,
  tests/test_real_percept_stream.py) VOIDS the read.

## Seeds, platform, drivers
- Seeds **54000-54047** (n = 48), claimed SEEDS.md line 155 (2026-12-14, coordinator); git shows no
  overlap with 51000-51047, 50110, 50190-50205, 52019-52021, 53000-53023, 741000-743999, 8100-8129,
  9000-9003, 15000. Board line owed before seed 1.
- win32, real packs, T4 off, SNDL_LIVE_HOME_GUARD=1 and a scratch NORD_HOME.
- Driver tests/oracle_block2_win32.py sha256
  821347aa377207bc1a4d78c33c6c7f237565e7a798e0a1440d6668cb8366ee80 (LF bytes): a copy of the frozen
  tests/oracle_block_win32.py (3eff7aab...) whose diff is only BLOCK = (54000, 54047), the usage lines
  and this note's name. Second read tests/oracle_block2_rb6_read.py sha256
  8f60d004f7b9df2aef1c7fa48cd6f3c27e58b5e26da999fab38037b65bcf6942 (LF): a copy of the frozen
  9eaa241e... read with only BLOCK, usage lines and docstring changed. The 1212 files stay as frozen.
- One run per side, one read: `--read` then the second read script, once.

## Read
- Outcome = the second script's FINAL OUTCOME (1212 sections 6 and 8 unchanged, incl. C's DEAD arm and
  B's sign-test arm). **FIXED = outcome A or B**: one-sided 95% lower bound of mean(landing - main)
  > -0.03. FIXED says "non-inferior at 0.03 on fresh seeds". It does NOT say a271c38f4 removed the
  first block's loss (A+B: step 3 does not touch the oracle-cell mechanism; with true d = -0.02 a fresh
  block still clears -0.03 about 70% of the time).
- Report-only: landing CAP1 DEAD against the 0/48 reference; the rb6 paired lower bound (its own fix
  row is owed before the first live restart on this build); mean d beside the first block's -0.0198.

## Before seed 1 (owed)
- R2-c7, Y7 and the two step 3 reds (tests/test_one_grower_admission.py) green on win32 on the landing
  head; the moved grower fingerprints re-pinned in dated commits (they move by construction).
- The PC board line for 54000-54047.

## If C again
No third block on this tree, no pooling, no margin move. Next, in order: (1) the win32 attribution
driver (tests/oracle_attrib_win32.py) at e0478c561 and 39d750a9a against their parents, and a271c38f4
against its parent, on fresh dev seeds claimed as diagnosis only (proposed 54100-54115); (2) if the T5
commit/prune path carries the loss, make it dormant behind a construction flag (as T4_SIGN_LIVE) and
pre-register that candidate on its own fresh block; (3) else the revert route for c2418a746 and its
successors on the percept path (A+B choose).

## Dated lines
- 2026-12-15 ~00:30Z, before seed 1: the landing side is **8edc656b1d65a8744f0d097e95e86f9e04755759**
  (tree 62ee85181ce7; PR 89), main side 697c0961b (coordinator queue: pre-seed reds, then this block,
  then win32 pin capture). Commits after 8edc656b1 that touch only tests, docs, gate declarations, or
  code reachable only with `full_history=True` (dormant, default off) do not change the default percept
  path this block reads; any other change to src/snn_data_lake/growth/ or the percept encoding voids it.
