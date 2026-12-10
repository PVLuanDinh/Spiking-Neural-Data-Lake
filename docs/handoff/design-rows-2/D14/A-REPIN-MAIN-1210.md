# D14 A-section: re-pin the KP1 reach driver to main 6380fd80 (pre-data), 2026-12-10

Status: DRAFT for reviewers C+D. No run has been made with the v4 driver. Nothing goes on Luan's PC
queue until C+D confirm this text and the v4 bytes below.

## 1. Why a re-pin is owed

KP1 (the D14 reach certificate) was counted with `d14_reach.py` v3 on tip e0958ec3, a pre-merge tip
that is not on main. Its record: A 5211, B 1, KT 3145, P 393, TI 3144, 800 ticks, PASS under
KT - 1 == TI == 8 x P. Every D-row default-path restatement of 2026-12-10 (D3, D4, D5-PRE,
D5-TRACE, D6, D11) cites "KP1 re-count on main OWED", so the count has to be made on main 6380fd80.

The counted bytes are committed byte-exact on this branch, copied read-only from
`D:\AI-project\lanes\tickets\D14-RESERVOIR-DEFAULT\`, each checked against the PC's sha256 before
commit (`counted-driver/SHA256SUMS`):

| file | sha256 |
|---|---|
| d14_reach.py (v3) | eecec49b8c3101919140176c7335998685604c1426c56b1419cefa4ba58278eb |
| test_d14_reach.py | f75a7e0331b28346f8d5a5f8f812e5819d22b23ee6d6831c0427de2b817f228d |
| test_d14_reach_reds.py | ccbded1306076724293597a6b8171ca590673c04becbbe1d386480576c68eb31 |
| REACH-PROBE-PLAN.md | ead3c5b308651ba76583aaf27a4026a37a8f4443d059eaa6f3d5dbc67e53e0e7 |

## 2. Why v3 cannot run unchanged on main (read on 6380fd80)

1. Pool attribute. v3 is run with `--pool-attr _reservoir.pool` and reads `brain._reservoir.d`. Main
   has `self.reservoir = make_reservoir(self._seed)` (engine/brain.py:836) and no `_reservoir`, so
   the pool lookup raises and `d` reads None (VOID through d14_extras).
2. Ticks per percept. v3 hard-codes T_IN = 8 (rule KT - 1 == 8 x P). Main's pool is
   `make_pool("lsm", PD_POOL_CONFIG, ..., "carried", window=0)` (brain.py:129-136) with
   PD_POOL_CONFIG = carried_state_campaign.TUNED {k 8, w 0.25, lambda 0.9, g 4, T_in 1}
   (g5_readout_cells.py:693-699, carried_state_campaign.py:110); `percept_drive` ticks `t_in` times
   (recurrent_pool.py:602). On main the rule is KT - 1 == 1 x P.
3. Caller of percept. v3 counts P only for a `percept` called from `_wake_tick`. On main
   `_wake_tick` calls `_drive_reservoir` (brain.py:2771), which calls `self.reservoir.percept(x)`
   (brain.py:2866). v3 would read P == 0 and VOID.
4. Grower feature width. v3's extras require every `observe()` width == d + 256 (the grower fed the
   percept then the pool's 256 features). On main the grower is fed `res["percept"]` alone
   (brain.py:2765-2767) and the pool output is UNCONSUMED, so v3 would read FAIL.
5. Settled-form red. v3 patches `snn_data_lake.reservoir.brain_reservoir.make_pool`; that module
   does not exist on main. `make_reservoir` imports `make_pool` from `recurrent_pool` at call time,
   so the red patches `recurrent_pool.make_pool`.
6. Not changed, noted: v3 calls `git.exe` (Windows only; fine on the PC) and pins the tree outside
   the driver (the header records head and porcelain; the reader checks head == 6380fd80 by hand).

## 3. Driver v4 (bytes on this branch, `driver-v4/`)

| file | sha256 |
|---|---|
| d14_reach.py (v4) | ad34247b14fe0016fda6040bb28b9a04dc17a632cbff7d75e5877c407dc9c018 |
| test_d14_reach.py (v4) | 52a8bde86ecdad9c89b985156626d8e796b33fe2596ef8c76eed077ea920a123 |
| test_d14_reach_reds.py (v4) | c149a00ae9dca0d28ca1a933bae8dfb0798ab0480cd2bf38d0f006c3b2c9b221 |

Every change from v3, and nothing else (`diff -u counted-driver/d14_reach.py driver-v4/d14_reach.py`):

- T_IN 8 -> 1. New constant S_SETTLE = 64 (recurrent_pool.S_SETTLE); the settled-form cause reads
  TI == S_SETTLE + T_IN == 65 and KT - 1 == 65 x P (v3: 72).
- P_CALLER = "_drive_reservoir" replaces the literal "_wake_tick" in the P filter.
- POOL_COLS 256 -> 0: the feed rule reads every observe() width == d. d is now read from the pool
  itself (`pool.w_in.shape[1]`, 64 = N_IN) instead of `brain._reservoir.d`.
- Feed rule adds `brain._reservoir_refusals` (brain.py:838): non-zero is FAIL, missing is VOID, read
  after `_neuro_feed_refusals` and before the width rule.
- A counted run (no red) exits VOID before the first tick when the pool's `t_in` is not T_IN.
- Over-count red sets `t_in = T_IN + 1` (2), not 9.
- Settled-form red patches `recurrent_pool.make_pool`.
- The record field `reservoir` (BrainReservoir.state) is replaced by `reservoir_ticks`
  (`brain._reservoir_ticks`); `res_refusals` joins the counts.
- The run command uses `--pool-attr reservoir`.

Unchanged: the code-object profiler, planted positive B, the header refusals (pyd present, porcelain
src == 0, throwaway NORD_HOME, NORD_PERSIST 0), the loop guard (A_loop > 0), the 800-tick rule, the
five reds and their expected verdicts, the exit codes.

Tests: in the cloud (Linux, no pyd), v4's test_d14_reach.py passes 35 of 40; the 5 others need a
tree with its pyd (header, wrong-tree, env-mismatch, planted-B and blind-filter tests) and fail the
same way for v3's own file there. All 40 run on the PC with D14_REACH_TEST_TREE pointed at the main
worktree. ruff check and format are clean.

## 4. Pre-data prediction (written before any v4 run)

On a clean worktree of main 6380fd80 with its pyd, `make_brain(seed=0)`, 800 ticks:
P > 0, TI == KT - 1 == P exactly, B == 1, A_loop > 0, `_neuro_feed_refusals` == 0,
`_reservoir_refusals` == 0, every observe() width == [64]. Verdict PASS, exit 0.
Not predicted: the size of P (v3 read 393 on e0958ec3; main's loop differs).

## 5. Run order on the PC (behind HEAVY-RUN.lock; LIGHT, about 1 min each)

Worktree: a fresh `git worktree add <W> 6380fd80`, pyd built for it, `git status --porcelain -- src`
== 0. From `docs/handoff/design-rows-2/D14/driver-v4/`:

1. `python -I -B -m pytest test_d14_reach.py -p no:cacheprovider --no-cov` with
   D14_REACH_TEST_TREE=<W>: all 40 pass.
2. `python -I -B -m pytest test_d14_reach_reds.py -p no:cacheprovider --no-cov` with
   D14_REACH_D14_TREE=<W>: the five reds read as D14_REDS says (exit 0) and the 800-tick control
   passes. A red that exits 4 stops the row (the probe is blind on main) and comes back here.
3. The counted run, once: `python -I -B d14_reach.py --tree <W> --role d14 --pool-attr reservoir`.
   The header's head must read 6380fd80...; the D14REACH line is the record.

Step 2's control is itself an 800-tick run of the same command; step 3 is the one counted reading.

## 6. What a result means

- PASS: KP1 CARRIED to main: the brain's one reservoir kernel is reached on the default loop, one
  tick per percept, no feed refused. It does NOT carry v3's second clause (the grower reads the
  pool's features): on main that clause is NOT ON MAIN (item 4), and every restatement that cites
  KP1 cites the kernel-reach clause only.
- FAIL or VOID: the restatements keep "NOT MEASURED"; the record and its cause come back here
  before any re-run.

## 7. Asked of C+D

1. Confirm the v4 bytes (section 3) and the prediction (section 4).
2. Confirm the scope cut in section 6: the d + 256 clause is recorded as NOT ON MAIN rather than kept
   as a FAIL condition. Recommended, because the pool-to-grower feed was a D14 build piece that
   main does not carry; keeping it would make KP1 fail on a piece no one built on main.
3. Whether v4 should refuse a head other than 6380fd80 inside the driver (an `--expect-head`
   argument) instead of the reader checking the header by hand as in v3. Not built; one line each
   in arg_refusal and main if wanted.
4. The D5-TRACE and D6 same-session int64 train comparisons are not in this run: D5-TRACE is not
   built and D6 sits on a Nov 7 branch. They are owed separately.

## 8. C+D fold, 2026-12-10 (C and D CONFIRMED sections 1-7 at 8526ac13)

Sections 1-7 stand as confirmed; this section supersedes them where it differs. The pinned bytes
are now v4.1:

| file | sha256 |
|---|---|
| d14_reach.py (v4.1) | 6ec7f0a66128fdd3efcea40b8ae1379e56f37d5de15334ec97e77142a5449102 |
| test_d14_reach.py (v4.1) | e552030caf3f40991ac8c66f17c7b05a97f2cf769a546c87a1fc4faf2b643a95 |
| test_d14_reach_reds.py (v4.1) | 0486cbe43205fcee994251d7ff5c840f92645cafa000df853157c47a1580da71 |

1. Head pin in the driver (C+D, item 7.3): `--expect-head <full sha>`. A counted `--role d14` run
   without it is refused by arg_refusal (exit 2); in main, a header head other than it is VOID
   (exit 3) before the brain is built. The run command is now
   `python -I -B d14_reach.py --tree <W> --role d14 --pool-attr reservoir --expect-head 6380fd8078e44599109345bc46aa370f76065e17`.
2. Same pool (D, low): at the end of the run the driver resolves `--pool-attr` again; d14_extras
   reads VOID unless it is the very object counted from the start (`same_pool`), which covers a
   restore swapping the pool mid-run (brain.py:5709). Missing is VOID.
3. Section 6 wording (C, low): the observe() width rule checks that the grower sees a percept as
   wide as the pool's input (d = 64), not that the grower reads the pool.
4. Scope in the record (C+D): every D14REACH record carries `scope` = "KP1 on main carries the
   kernel-reach clause only; the observe() width rule checks that the grower sees a percept as wide
   as the pool's input, not that the grower reads the pool. Any 'grower/learner reads the
   reservoir' claim stays NOT MEASURED."

Tests (cloud): 37 of 42 pass; the same 5 need the PC tree's pyd. Two new tests: the head check sits
before `_run` in main, and the record carries `scope` and `same_pool`; arg_refusal refuses a counted
d14 run without `--expect-head`. The reds file passes `--expect-head` and asserts `same_pool` and
the scope sentence on the control. D5-TRACE / D6 int64 comparisons stay owed separately.
