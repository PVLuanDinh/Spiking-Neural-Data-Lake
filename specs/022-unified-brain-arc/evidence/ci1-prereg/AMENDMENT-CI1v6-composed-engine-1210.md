# CI1 v6 amendment: the composed engine (DRAFT, dated 2026-12-10, pre-data)

Status: DRAFT 2026-12-10, for A and B to freeze. A and B ruled option (b) on the A4 stop: a dated, pre-data amendment
to CI1 v6 (frozen sha256 1ee6d48e...). Until A and B freeze it, no CI1 calibration or counted run starts on the
composed tree.

Pre-data: no CI1 calibration (741_001..004) and no counted run has ever run with saved output. This is the four-way
check recorded in AMENDMENT-CI0v3-CI1v6-control-no-prune-1210.md and confirmed 2026-12-10 by the step-4 thread:
1. no out_calibration/ or phase1/ exists under D:\AI-project\lanes (depth 5);
2. HEAVY-RUN.audit.log has no CI1 calibration entry;
3. no fetched branch's history has a calibration output path (scripts and docs only, e.g. 6ce81389);
4. CI1's own record shows calibration queued and never started.

Cloud sessions could not be inspected, but nothing they made reached the remote, and calibration needs the PC's lock.

Dev seeds: every number below comes from dev seeds 990001-990003 or 750_090, all outside 741,000-743,999. No counted
data was read.

## 1. The change and its cause

CI1 v6 was frozen against the engine before the G3-onto-main compose. That compose changes the grower that every CI1
arm runs, in two traced ways:

- **T4's Dale-signed readout.** NeurogenesisSelfImprove._signed = True. At adoption, NGSNN.sign_resolve re-solves the
  readout beta under one Dale sign per row (record one-grower-t4-sign-1205.md).
- **The per-refit candidate seed (c2418a74).** Each refit's NGSNN is seeded
  zlib.crc32("ngsnn-refit:{seed}:{batch}") instead of the engine seed.

These are recorded as dated correction 3 in AMENDMENT-CI0v3-CI1v6-control-no-prune-1210.md: A4 holds for that
amendment and does not hold for the compose.

**Dry run, two tasks.** One arm per run, synthetic 8-wide stream, seed 750_090. Compared:
- pre-compose 6380fd807, with bare prune=False;
- the composed tree at 306013bfa plus the fix-ups, with the declared control_no_prune mode.

sha256[:8] of W, b and beta; units = W rows.

| arm | 6380fd807, task 1 | composed, task 1 | 6380fd807, task 2 | composed, task 2 |
|---|---|---|---|---|
| E_DEFAULT | 3 units, W ed11cf46 | 25 units, W 36ff2911 | 8 units | 27 units |
| E_REFIT | 3 units | 25 units | (same pattern) | (same pattern) |
| P_NAIVE | W efd9c65c, b 433dd44c, beta b1d45913 | W, b equal; beta 3d71632f | beta 57d931d4 | beta cb1bbb64 |
| P_DEFAULT, R | W, b equal; beta differs | (as P_NAIVE) | | |
| J | W b34e995b | W 74fa4c5c | W b34e995b | W 74fa4c5c |

**Attribution.** Each cause was reverted alone on the composed tree:
- "seed": NGSNN pinned to the engine seed, as before c2418a74.
- "sign": _signed = False, which is T4's unconstrained twin and never a live setting.

| arm | revert seed | revert sign | revert both |
|---|---|---|---|
| P_NAIVE | beta unchanged (3d71632f) | **beta equals pre-compose byte for byte** (b1d45913, 57d931d4) | equals pre-compose |
| J | W eb063b09 (differs from pre) | W unchanged | W eb063b09; **still differs from pre (b34e995b)** |
| E_DEFAULT | **task 1: 3 units, the pre-compose count**; task 2: 12 (pre: 8) | 25 units, unchanged | task 1: 3 units, W bf9b662b (pre: ed11cf46) |

Result:
- The presized arms' change is T4 alone.
- The growing arms' unit count is the per-refit seed.
- A third difference remains in the drawn rows. With seed and sign both reverted, J's W and E_DEFAULT's task-1 W still
  differ from pre-compose, and E_DEFAULT's task-2 count is 7 against 8. That cause lies elsewhere in the compose range
  and is **not isolated here**. It is named, not guessed.

## 2. E_REFIT and E_DEFAULT: 3 vs 25 units

At seed 750_090, task 1, pre-compose 6380fd807 grows 3 units and the composed tree grows 25. Traced: on the composed
tree, pinning NGSNN's seed back to the engine seed (before c2418a74) restores 3 at task 1. A different candidate stream
reaches eps_tol at a different unit count. The T4 sign does not change the count (25 with it off).

**Frozen purpose: holds.**
- E-REFIT is "the scoped BUFFER with today's UNSCOPED refit" (v6 s4/s6), the separating arm.
- E-DEFAULT is "the DEFAULT-PATH GROWER WITH PRUNE OFF ... without CI0" (v6 :203).

Both keys are unchanged, and both arms still grow by the same rule with prune off. Every arm, E_SCOPED included, runs
the same composed grower, so the arm contrasts stay inside one engine.

One disclosure goes with the description. "The default-path grower" now means the composed grower: T4-signed readout
and per-refit seed. v6's wording "not today's unmodified brain" stays true. No arm description changes, so nothing goes
back to A and B before calibration on this item. A and B may rule otherwise.

## 3. Every v6 value that depends on engine behaviour, re-derived

**Reduction and tolerance.** The full CI1 cell (brain, PROJ front end, pool, 10 tasks) is a heavy run. The leak guard
is RED and T131 holds the lock, so it was not run. The reduced run is grower-level only, with refit_every=5:
- the composed tree vs 6380fd807;
- dev seeds 990001-990003;
- 3 tasks of 2 new classes, 150 synthetic 8-wide pairs per task;
- all seven control arms plus E_SCOPED, at -n 1.

It measures the direction and the mechanism, not CI1's numbers: features are synthetic and 8 wide, not PROJ/pool
features. So no reduced value below replaces a v6 number. Each one is either "rule unchanged, value measured by
calibration" or PENDING-LOCK.

| v6 value | old | composed (reduced dev run) | disposition |
|---|---|---|---|
| arm sizes, growing arms (E_*) | proxy peaks 31 / 16 / 20 | proxy peaks 37 / 7 / 32 | rule unchanged (data-driven peak); value moves both ways, by seed. Measured in calibration Phase 1 |
| arm sizes, presized arms (P_*, R, J) | presize = l_max = LP / LP_D | 4 = 4 = 4 in every run, both trees, 0 prunes | rule unchanged; holds on the composed engine |
| control sizing to the max over seeds (LP, LP_D) | MAX of calibration peaks (D-449 add. 2) | max moves 31 -> 37 in the proxy | rule unchanged; the VALUE is a calibration measurement, never fixed pre-data |
| CALIBRATION-EXPECTED | v7.2 3b6d53458026 | no case fixes an engine-dependent number: the cases fix rules (presize to the MAX, chance band, 3 pp bars [PROPOSED]) | no change; its 2.14 presized-control prune=False rides as the control_no_prune token (the 1210 amendment) |
| ~6 pp plant bar (2 x SE) | from the PLACEHOLDER SD 4.52 pp (s9; not measured) | not derivable at grower level: the SD of g needs full cells | **PENDING-LOCK** (s_pilot is measured by calibration, before the bar is read) |
| RAM per run | 3.22 GiB peak reopen, under the 4 GiB cap (journal-dominated) | bound: the grower's W and S at the buffer cap (L <= 1000, width 956, float64) are about 15.3 MB. The bounded solve's working memory is not measured | **PENDING-LOCK** (CALIBRATION-EXPECTED 2.20 / 5.4 read it, and the cap is asserted per cell) |
| ~4-day wall budget (the lock queue) | owner 2026-12-05: about 4 days | grower refit time composed/pre summed: 3.73/3.35, 1.42/1.01, 5.13/1.43 s (x1.11 to x3.59, about x1.78 pooled) | **PENDING-LOCK**: if refits take a fraction f of a cell's wall, the wall scales by about 1 + 0.78f, and f is not known |

**PENDING-LOCK command.** Run inside the heavy lock only, never outside it. It covers all three PENDING-LOCK rows on one
dev seed:

```
cd /d/AI-project/lanes/tickets/CI1-CLASS-INCREMENTAL
export PYTHONPATH='D:/AI-project/lanes/land-g3-1210/src' PYTHONHASHSEED=0 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
$PY run_ci1.py arm --seed 990101 --arm E_SCOPED  --tasks 10 --out out_dev_compose_1210
$PY run_ci1.py arm --seed 990101 --arm E_DEFAULT --tasks 10 --out out_dev_compose_1210
$PY run_ci1.py arm --seed 990101 --arm P_NAIVE   --tasks 10 --l-peak <E_SCOPED peak L> --out out_dev_compose_1210
```

Read from it:
- wall per cell, scaled by the calibration cell count, against the 4-day budget;
- peak reopen RSS against the 4 GiB cap;
- the peak L.

One dev seed gives no SD, so the plant bar stays on calibration's s_pilot.

## 4. Nothing else changes

Endpoints, seeds, the sizes rule, arm keys and stop rules are as frozen in v6 and amended by
AMENDMENT-CI0v3-CI1v6-control-no-prune-1210.md. No re-derived value above forces a change to any of them:
- every engine-dependent value is either measured by calibration under an unchanged rule, or PENDING-LOCK;
- no rule reads the old number.

One thing is named separately for A and B: **if the PENDING-LOCK wall reading exceeds the 4-day budget, the lock-queue
plan changes. That is a scheduling change, not a v6 change.**

Evidence (outside git, in lanes/tickets/CI1-CLASS-INCREMENTAL/compose-amendment-evidence-1210/):
- a4probe.py / trace2.py: the attribution tables;
- derive.py / derive.jsonl: section 3.
