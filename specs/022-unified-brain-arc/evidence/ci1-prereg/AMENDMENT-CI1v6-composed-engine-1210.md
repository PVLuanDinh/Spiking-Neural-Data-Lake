# CI1 v6 amendment: the composed engine (DRAFT, dated 2026-12-10, pre-data)

Status: DRAFT 2026-12-10. A and B confirmed it with changes (folded below); it stays a DRAFT until the third cause
is bisected (DONE 2026-12-10: bf9ca4581, intended; see s1) and the PENDING-LOCK values have landed. A and B ruled option (b) on the A4 stop: a dated, pre-data amendment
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

**Dated addition 2026-12-10: the third cause is bf9ca4581.** "G3 tie-order fix: rank admission by (passes, float64
score, pool index)", 2026-12-06, ruled by A and B (topk-tie-order-DESIGN-1206.md r1, 09:39Z). It is an intended compose
change, not a defect.

Mechanism: select_block used to rank candidates by the float32 sum `score + passes * 1e12`, which tied every passing
candidate, so torch.topk's unspecified order picked among them. It now ranks lexicographically by (passes, float64
score, pool position), so a different block of drawn candidates is admitted from the same pool.

How it was found: the fit inputs are identical (same rows, labels and refit tick on both trees, with seed and sign
reverted), and W first differs inside NGSNN.fit. candidate_lifecycle.py changed in only three compose commits, and
bf9ca4581 is the one touching admission order. A full-range git bisect was abandoned: older G3-side commits lack the
prune switch and skip.

**Revert check:** on 6ab76fd6e, apply `git revert --no-commit bf9ca4581`, and revert seed and sign as above
(bis.py). J's W (b34e995b), E_DEFAULT's task-1 W (ed11cf46) and its task-2 count (8) then equal pre-compose byte for
byte. So the three causes (T4 sign, per-refit seed c2418a74, tie order bf9ca4581) account for the whole difference in
these arms. No other compose commit is needed to explain it.

**Run-path files that also differ (added 2026-12-10, A+B ruling; check PENDING).** Between ci-in-build-1201 and the
composed tree, three reservoir files on the CI1 run path differ: `kernel_tick`, `kernel_state` and `recurrent_pool`
(D4 Phase B ports, autapse delays, matched-scale opt-in). The revert check above covers the grower only, not these.
Whether they change what CI1 sees is the pool-digest check: one dev recording (seed 990101, the route-(i) wrap) through
PROJ + pool on both trees, fixed 600 ticks, state digest and feature digest compared byte for byte
(pool_digest_check.py, s5 pins). It runs inside the heavy lock before freeze. Equal: one line here. Differ: a fourth
cause is traced and added to this section, and the s3 dispositions are re-checked.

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

Report-only (A+B 2026-12-10, not a v6 change): calibration reports the unit count per arm per seed, because the count
is seed-sensitive (3 to 25 here at one seed).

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

The proxy max moving 31 -> 37 is a rules check on a synthetic stream, NOT a calibration value (A+B 2026-12-10). CI1's
own calibration sets every size.

| v6 value | old | composed (reduced dev run) | disposition |
|---|---|---|---|
| arm sizes, growing arms (E_*) | proxy peaks 31 / 16 / 20 | proxy peaks 37 / 7 / 32 | rule unchanged (data-driven peak); value moves both ways, by seed. Measured in calibration Phase 1 |
| arm sizes, presized arms (P_*, R, J) | presize = l_max = LP / LP_D | 4 = 4 = 4 in every run, both trees, 0 prunes | rule unchanged; holds on the composed engine |
| control sizing to the max over seeds (LP, LP_D) | MAX of calibration peaks (D-449 add. 2) | max moves 31 -> 37 in the proxy | rule unchanged; the VALUE is a calibration measurement, never fixed pre-data |
| CALIBRATION-EXPECTED | v7.2 3b6d53458026 | no case fixes an engine-dependent number: the cases fix rules (presize to the MAX, chance band, 3 pp bars [PROPOSED]) | no change; its 2.14 presized-control prune=False rides as the control_no_prune token (the 1210 amendment) |
| ~6 pp plant bar (2 x SE) | from the PLACEHOLDER SD 4.52 pp (s9; not measured) | not derivable at grower level: the SD of g needs full cells | **PENDING-LOCK** (s_pilot is measured by calibration, before the bar is read) |
| RAM per run | 3.22 GiB peak reopen, under the 4 GiB cap (journal-dominated) | bound: the grower's W and S at the buffer cap (L <= 1000, width 956, float64) are about 15.3 MB. The bounded solve's working memory is not measured | **PENDING-LOCK** (CALIBRATION-EXPECTED 2.20 / 5.4 read it, and the cap is asserted per cell) |
| ~4-day wall budget (the lock queue) | owner 2026-12-05: about 4 days | grower refit time composed/pre summed: 3.73/3.35, 1.42/1.01, 5.13/1.43 s (x1.11 to x3.59, about x1.78 pooled) | **PENDING-LOCK**: if refits take a fraction f of a cell's wall, the wall scales by about 1 + 0.78f, and f is not known |

**PENDING-LOCK command.** Run inside the heavy lock only, never outside it. One dev seed covers all three
PENDING-LOCK rows. The wrapper refuses a dirty land-g3-1210 tree, logs that tree's HEAD sha to
out_dev_compose_1210/HEAD.log before any cell, and VOIDs the run if HEAD moves during it:

The launcher `run_pending_lock.ps1` in the same folder makes the run self-contained (2026-12-10). It:
1. waits for pid 692 (the R2 battery waiter) to exit;
2. takes `Lock-Heavy`, and on a leak-guard refusal logs it and exits without retrying;
3. runs the E pass;
4. derives E_SCOPED's peak L from the `l_peak` field of out_dev_compose_1210/990101_E_SCOPED.json and logs that source;
5. runs the P_NAIVE pass at that L;
6. samples each run_ci1.py process's peak working set every 10 s;
7. releases the lock in `finally`.

Everything is logged to out_dev_compose_1210/launcher.log.

It runs `run_ci1.py arm --seed 990101 --tasks 10` for E_SCOPED and E_DEFAULT, and P_NAIVE with `--l-peak <peak L>`.

Read from it:
- wall per cell, scaled by the calibration cell count, against the 4-day budget;
- peak reopen RSS against the 4 GiB cap;
- the peak L.

One dev seed gives no SD, so the plant bar stays on calibration's s_pilot.

**Dispositions, fixed before any lock run reads anything (A+B 2026-12-10):**
1. Plant not visible at the frozen ~6 pp bar on the composed engine: back to A and B. The plant is NOT re-tuned, and
   the bar stays on calibration's s_pilot.
2. Peak reopen RSS over the 4 GiB cap: fails CALIBRATION-EXPECTED 2.20 / 5.4 and goes back to A and B.
3. Wall over the 4-day budget: lock scheduling only.

## 4. Nothing else changes

Endpoints, seeds, the sizes rule, arm keys and stop rules are as frozen in v6 and amended by
AMENDMENT-CI0v3-CI1v6-control-no-prune-1210.md. No re-derived value above forces a change to any of them:
- every engine-dependent value is either measured by calibration under an unchanged rule, or PENDING-LOCK;
- no rule reads the old number.

One thing is named separately for A and B: **if the PENDING-LOCK wall reading exceeds the 4-day budget, the lock-queue
plan changes. That is a scheduling change, not a v6 change.**

## 5. CI1 calibrates the composed tree (A+B joint ruling, Option 2, dated 2026-12-10, pre-data)

1. **BUILD is pinned to one sha.**
   - BUILD = D:\AI-project\lanes\land-g3-1210 at sha **PENDING-FREEZE**. That sha is taken from the landing head
     once the third cause has resolved (it has: s1, bf9ca4581) and this amendment freezes.
   - Any later change to that tree voids the pin and needs a new dated line here.
2. **The shared runner changes in the BUILD line only.** Draft, to be applied at freeze, before any calibration.
   - run_ci1.py line 39 changes from `...\lanes\ci-in-build-1201` to `...\lanes\land-g3-1210`.
   - Its sha12 moves 01e95acd2330 -> 149836c8dd9e, computed on the exact draft bytes.
   - header()'s refusal, the HEAD read and the dirty read are unchanged.
   - run_ci1_calibration.sh (sha256 fe86ae48...) names ci-in-build-1201 twice, in its PYTHONPATH and its BUILD default. At
     freeze both point at land-g3-1210, which moves the script's sha12 too.
   - The Phase-1 keep line (PHASE1-KEEP) records both changes in the script's own format:
     `<1201 head ccd114128..>..<PENDING-FREEZE> <FILES> runner:01e95acd2330>149836c8dd9e script:fe86ae480de7><new12>`
   - It is written at freeze. No Phase 1 exists yet (the four-way pre-data check), so nothing is kept across the change.
3. **Red: a planted wrong tree is refused.** red_wrong_tree.py runs a runner's header() with snn_data_lake imported from
   a planted tree. It passes only if header() raises "REFUSED: snn_data_lake imported from". Measured 2026-12-10 on
   the dev copy (BUILD = land-g3-1210):
   - planted ci-in-build-1201: refused;
   - planted spiking-neural-data-lake main: refused;
   - control, land-g3-1210 at 43227c1a6: accepted, dirty = ''.

   The same red runs on the shared runner at freeze.
4. **Imports that differ between ci-in-build-1201 (ccd114128) and the composed tree.** 1201 is an ancestor of the
   composed tree (merge-base = ccd114128), and 99 src files differ.
   - **Front end and driver: identical.** ci1_driver, ci1_stream, ci1_eval and ci1_ledger, and
     sensorimotor/eprop_shd.py (EncoderInput, the PROJ front end), do not differ.
   - **CI1 files that differ:**
     - instruments/ci1_arms.py: the control_no_prune amendment (c36118afc, 08f446ccc). Intended and frozen.
     - instruments/ci1_census.py: ae9733d3a pins two load_episodes reads. An audit tool, not on the run path.
     - instruments/ci1_store_audit.py: f517a617f adds an allowlist label and a store listing. An audit tool, not on the
       run path.
   - **Not the grower, but on the CI1 run path, and they differ:**
     - reservoir/kernel_tick.py, kernel_state.py and recurrent_pool.py: the D4 Phase B per-unit neuron models and SoA
       ports, autapse delays refused until v4, and matched scales behind an opt-in. These are the pool features CI1
       reads.
     - substrate/binlog.py, home.py and learner_events.py: bounded boot, the streaming lake and the one-grower restart.
       These are the journal and hydration that set reopen RSS.
   - **Owed before freeze:** a pool-digest equality check, 1201 vs composed, on one dev recording at the CI1 pool
     configuration. If they differ, the pool change goes back to A and B, or CI1 takes 1201's pool files. The hydration
     change is read by the PENDING-LOCK RSS row and case 2.20.
   - **Engine files differ, as expected:** growth/*, engine/brain.py, readout/*.
   - **Added 2026-12-11, before freeze: the Gram-form grower refit, flag OFF for every CI1 run.** PR 23's
     5e4e90200, 0f5a7994e, 853dae324 and 705dc644b were cherry-picked here as 13ee61625..3a3ee41a2. The build
     adds `gram_refit=False` to growth/neurogenesis_engine.py's NeurogenesisSelfImprove and a `gram=` path to
     growth/ng_snn.py `_bounded_solve` (Gram solve under COND_CAP 1e6, falling back to lsq_linear).
     - Import diff, each file flag-off and byte-identical by crc:
       - growth/neurogenesis_engine.py (the `gram_refit` param);
       - growth/ng_snn.py (the `gram=` path), plus the **`bounded_solve_gram` port** (commit 395550a31). Its
         source is a31304583, the unlanded full-history row. The port arrives WITHOUT full_history: its
         function body sha256 is c6ab795eec874bb2... on a31304583, on PR 23's head and on this tree (equal).
     - Static red: test_L1_no_full_history_only_name_in_src finds no name that only the full-history row
       carries (full_history, archive_reader, _n_evicted, arch_stale, ...). Its positive control fires on
       a31304583's own lines.
     - Byte-identity: the flag-off growth_state_bytes crc on the S1 fixture is 2588457307 on win32 on both
       d61846e5a (before the cherry-pick) and 395550a31. S1 is now keyed by platform: linux x86_64
       2774131907 (cloud, A) and win32 AMD64 2588457307.
     - Gram reds (853dae324): F0, E1, C1, C2, C3, C4, D1 and test_gate_constant_is_inside_the_bar. With S1,
       S2 and the two L1 tests, all 12 tests in tests/test_grower_gram_refit.py pass on win32, flag-on cases
       (E1, C1-C4, D1) included. No CI1 arm passes `gram_refit`.
     - Turning the flag on for CI1 is a run-path change: a new dated line, ruled by A+B before freeze.
   - **Added 2026-12-11, before freeze: PR 23's two memory_diagnostic fixes (A ruling, B's conditions).**
     Cherry-picked in order: 4f9917e99 (reds' intents) and f5c6bdd57 (causality red: phi on both sides), then
     493d50d04 (reds' intents) and df80ff841 (tap read-only red judged on the grower buffer digest, A+B Q4).
     No other memory_diagnostic commit sits between them on PR 23. On the lane head the whole self-check runs
     to the end: leak_phi pool-copy and pool-act [T,T,T]; leak_predictions pool-copy [F,T,T] (pool-act
     [T,F,F], reported beside it); the buffer red fires first at b = 16. tests/test_memory_diagnostic.py: only
     the known rb6 red remains. **Not on the CI1 run path:** run_ci1.py imports ci1_stream and ci1_driver, and
     no ci1_* module, engine, growth or readout file imports memory_diagnostic or the instruments that do
     (static grep, lazy imports included; importing every ci1_* module loads no memory_diagnostic). So no
     import-diff row is owed for it.
5. **Dev copy.** run_ci1_devcompose.py (sha256 1544c73a..., three-line diff incl. the dev-seed wrap; the shared runner is 01e95acd...) differs from the
   shared runner in BUILD and in the absolute path to run_ci1_calibration.sh, which it needs because it sits one folder
   down. Both sha256 values are recorded beside the PENDING-LOCK readings, and every reading from it is labelled a
   **dev value**. After freeze, calibration uses the shared runner only.
6. **ci-in-build-1201 is retired in the record.** It stays as superseded (CI1 v6's build tree until this ruling) and is
   never used for calibration or counted data.

Evidence (outside git, in lanes/tickets/CI1-CLASS-INCREMENTAL/compose-amendment-evidence-1210/), pinned by sha256:

| file | role | sha256 |
|---|---|---|
| a4probe.py | dry-run table (s1) | 0f379e0c1dcef4ef360a563ba1591fa0fb5c07fbfab9c241c7226ba23bcc6e28 |
| trace2.py | per-cause attribution (s1) | 820560962a7631f0f895b1d9fcd5177d5120d57499448fe4a1906495fa6dcb1f |
| trace.py | the 3 vs 25 trace (s2) | e130ab9e01236eb11412b5fc90d94e5498b4cdee5d18b559f49a95958f33b057 |
| derive.py | reduced dev run (s3) | 09f5bb5d6726fba2f8ca0b0cd97903b258c3ee014f01b1c32772bef5c4d69c23 |
| derive.jsonl | its output (s3) | c00e7cfcfe5d31da4e3c789e292e55c21b6dad2faa08a289d5df1fe213ea4994 |
| bis.py | the third-cause bisect probe (s1) | d9a8209375cb5629459d07c33575a0ed3ae7c59cc2b3c4d6cfb7bfe4c7ea9440 |
| run_pending_lock.sh | the PENDING-LOCK cells (s3): skips a finished cell; PATH=/usr/bin first; --dry mode; pins CI1_HEAD and CI1_PYD_SHA12 to this tree; calls the dev-only runner copy | e5810b9a03208ad12c3d64027cc3979879c61004ff86abb5ba8d262b1aae2c63 |
| run_pending_lock.ps1 | the PENDING-LOCK launcher (s3): ExitCode handle fix; runs red_dev_seed, then the pool-digest check, before the E pass; no pid-692 wait (it exited) | 174dc8906b4b7b9e7c14227b93db0483353adbca4ea29852a3308f0b15e6806e |
| red_wrong_tree.py | the s5 wrong-tree red | d6260593737ac7193cb3a0c7aa4dd5e2de00787a079cf56e4b3123adbd9eab8a |
| run_ci1_devcompose.py | dev-only copy for the PENDING-LOCK measurement; the frozen runner is unchanged; which tree CI1 calibrates is A+B's (c), ruled Option 2 (s5). Diff vs run_ci1.py (sha256 01e95acd...), three lines: line 39 BUILD = land-g3-1210; line 69 reads run_ci1_calibration.sh by absolute path (the copy sits one folder down); one line in cmd_task wraps ci1_stream.seed_block to admit exactly dev seed 990101 and pass every other seed through (route (i), 2026-12-10) | 1544c73a2f96b9c16bf51bd7dbfae9fa2edd68489c32d9f04b0d3226325f20fd |
| red_dev_seed.py | the seed-wrap red: execs the copy's one wrap line; 990101 -> dev; 990102, 0, 999999 still REFUSED; CI1 blocks pass through. Runs first inside the lock (the battery's GATE-LIVE forbids python until then); result PENDING-LOCK | 2625be1602293bac47ccb19309fb656b9a17c7651ff4ffdef6431b812038483a |
| pool_digest_check.py | s5 item 4: one brain per tree (1201, composed), E_SCOPED task 1, one dev recording through PROJ + pool (fed by the driver's own schedule; asserts and records that snn_data_lake imported from the tree under test), a fixed 600 ticks; state digest (the driver's pool_digest) and feature digest (every percept observed); a probe failure is logged NOT MEASURED and does not stop the E/P passes; result PENDING-LOCK, goes to the coordinator before freeze | 483eab29e2bf3e4dbacb4b5a2f78380e8c7698faad7cf501d4fc935b7f915f2e |
| run_pool_probe.ps1 | the probe-only launcher (A+B probe go 2026-12-11): one short Lock-Heavy, both trees, refuses a dirty lane; logs to launcher.log | 82ef805d1830bddb82f96a3e36e31703dd8a69a20b7828c58d5a7e3335162a5d |

- 2026-12-14 (dated correction, landing batch PR 89, oracle FIX ROW step 3 a271c38f4): the composed
  grower's per-refit seed is now `refit_seed(seed, batch, tick)` (numpy SeedSequence over engine seed,
  batch id and refit tick), not zlib.crc32("ngsnn-refit:{seed}:{batch}") as line 28 says. Every grower
  fingerprint moves; CI1 runs on this tree re-pin before any counted run. No CI1 seed has been run on it.
