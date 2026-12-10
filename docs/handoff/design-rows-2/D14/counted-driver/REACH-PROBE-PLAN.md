# D14 reach-probe plan v3 (text only; for the ARC8 D14 lane; PREREG section 4 KP1 + A1.4 + A3.1/A3.2 + A4.2)

Draft by builder-1, 2026-11-07 (orchestrator D-426 ask); v3 folds reviewer-3 #9653 (N1) and reviewer-2 #9645 (B1-B4); v2 folded reviewer-3 #9608 (C1, C2, L1, L2) and g5-reviewer #9614 (P1-P4). NO code,
NO run. The PREREG fixes the claim (KP1: base KernelTick.tick = 0; D14 tree = exactly T_in x feed ticks); this plan says HOW one probe proves it
without reading a stale tree, an unpinned environment, or a blind filter. Reviews owed before it becomes code: g5-reviewer (profiler),
reviewer-3, reviewer-2.

## 1. Shape and the import path (P1, MUST)
One driver `d14_reach.py --tree <worktree>`, derived from `lanes\tickets\D11-RECFLAG\p3_runtime_check.py` arm B (the D-351 method), arm A
dropped. One python process per tree, base then D14, never concurrent, throwaway `NORD_HOME` (fresh temp dir, `NORD_PERSIST=0`).
- `python -I` IGNORES `PYTHONPATH`, and under `-I` the only `snn_data_lake` on `sys.path` is the venv's editable `.pth`
  (`.venv-lake/Lib/site-packages/_editable_impl_spiking_neural_data_lake.pth` = the MAIN checkout's `src`). So the driver itself does
  `sys.path.insert(0, <tree>/src)` BEFORE any `snn_data_lake` import; PYTHONPATH is not relied on anywhere (this replaces the earlier
  "PYTHONPATH override" wording).
- The header (section 2) asserts every `__file__` under `<tree>/src`; it is the backstop.

## 2. Header printed FIRST, refused on mismatch
- `snn_data_lake.__file__`, `recurrent_pool.__file__`, `kernel_tick.__file__`, `engine.brain.__file__`: each resolved and under `<tree>/src`, else VOID.
- The probe script's own path and sha12 (L2).
- Every `SNN_*` and `NORD_*` env var, name and value, sorted; the two trees must print the SAME set; `NORD_HOME` asserted the throwaway home.
- The `_native*.pyd` sha12 of each tree (the s7 pin 81e1208d4041 is the convention). Missing -> VOID: `engine/brain.py` imports `_native`, so a fresh
  worktree without the pyd cannot run (g5-reviewer #9573 hazard).
- Tree HEAD sha, `git status --porcelain -- src` count (0), python version, GIL state, the run's thread count + live thread names (A4.2).

## 3. What it counts (profiler on call events; matching on code objects, never names)
- Install with BOTH `threading.setprofile_all_threads(fn)` (threads that exist now) AND `threading.setprofile(fn)` (threads started later; P3). A
  worker thread started after install would otherwise tick unseen.
- `KT`: calls whose `frame.f_code is KernelTick.tick.__code__` (or `co_filename == resolved kernel_tick.py` AND `co_qualname == 'KernelTick.tick'`;
  3.14 has `co_qualname`). NEVER `co_name == 'tick'` or a basename (L1, P2).
- `P`: calls into `LsmPool.percept` (recurrent_pool.py:441) whose `f_back.f_code.co_name == '_wake_tick'` AND whose `f_locals['self']` is the brain's D14
  pool instance (several pool classes define percept; a posed-path percept can never count). P is counted AT THE CALLER SIDE (`f_back` is
  `_wake_tick`, regardless of whether the callee does work), so it is independent of the call being cut (C1 below).
- `TI`: the kernel's OWN counter, `brain_pool._kt.tick_index` (`kernel_tick.py:446`, per tick). On the D14 tree require `TI == KT - 1`: `KT` also counts planted positive B's tick, which runs on a SEPARATE throwaway `KernelTick`, while the pool's `_kt.tick_index` never does (reviewer-3 N1, reviewer-2 B1; `TI == KT` would VOID every healthy run and mask the wire-cut red). A disagreement is
  VOID (profiler blind on a thread, or the KernelTick was rebuilt; the carried pool never rebuilds after `_start`, A1.1). Read `TI` at the end.
- `OBS`: `NeurogenesisSelfImprove.observe` calls and the first feature argument's `len` (D14 expects d + 256, base d), and `_neuro_feed_refusals` (must be 0).
- Known positive A: `criticality_regulator.py` calls > 0 on BOTH trees (the profiler is ON), else VOID.
- Planted positive B (C2, A3.1): in the preamble, BEFORE the brain is built, ONE direct `KernelTick(...).tick()` call on a tiny throwaway state, counted
  as exactly 1 by the `KT` filter and then SUBTRACTED. If it is not exactly 1 on a tree, that tree's reading is VOID: the filter is proven to match.
- Tick-kind tally from `brain.tick()` return values (awake / asleep), as p3_runtime_check does.

## 4. Verdicts (decided before the run; a miss is a miss)
- Base tree: `KT - 1 == 0` and `P == 0`, planted positive B == 1, A > 0. Anything else VOID (the base is not the D-377 tree or the instrument is blind).
- D14 tree: A > 0, B == 1, `P > 0` (else VOID: 0 = 8 x 0 proves nothing), `TI == KT - 1` (else VOID), `KT - 1 > 0` (first gate, reported separately), and
  `KT - 1 == 8 x P` exactly (KP1). Any other number is FAIL, not rounded.
- `ticks_done == 800`; a wall-budget cut-off (225 s, LIGHT) is reported; a cut-off run with P > 0 still reads, one with P == 0 is VOID.

## 5. Reachable reds for the probe itself (each shown before the probe is trusted; each in its own process)
- Wire-cut (C1 fixed): cut BELOW `percept` (test-only patch of the pool's `step` so `KernelTick.tick` is not reached) on the D14 tree. `P` counts the
  `_wake_tick -> percept` calls at the caller side, so `P > 0` and `KT - 1 == 0` -> the probe must read FAIL (not VOID). If it reads PASS or VOID the
  probe cannot tell a cut wire from an absent one. (Cutting the `percept` call itself would zero P and read VOID, reviewer-3 C1; that variant is NOT used.)
- Over-count (P4): test-only `t_in = 9` on the brain pool -> `KT - 1 == 9P` -> must FAIL "== 8 x P". Shows the exact-equality verdict is not vacuous.
- Wrong-tree (P1 fixed): `--tree X` while the driver is told to insert Y's src -> header VOID. Shown red first; with `-I` and no insert it would still import main, which is why the insert is mandatory.
- Blind-filter: the planted positive B with its filter deliberately mis-spelled (basename match) must read B != 1 -> VOID.

## 6. Run class and rules
LIGHT: one python process at a time, < 4 min, < 4 GB tree RSS (measured), LIGHTRUN start/end on the board, only when NO compose WAIT/START is open (D-423/#9580),
HEAVY-RUN.lock and GATE-LIVE.txt checked absent in a separate call right before each python call. Never the live lake. The 800-tick schedule can
start asleep (D11 arm B: 393 awake / 407 asleep), so feed ticks come from the count, not a guess.

## 7. What this probe does not decide
Charge (section 6 neuter-A/B with its live-vs-live floor), tick cost (section 7 bars), R4 restore behaviour, R3' restart determinism (the A3.5 thread guard and R5 are dropped by A4).
It only proves the kernel is reached on the default loop, on the right tree, under a pinned environment, with a filter shown to match.

## 8. Notes folded in v3
- P is percept calls from _wake_tick; it equals A1.4's feed-tick count only because C2 calls percept under that predicate (neuro is not None and unit is not None). The build proves that by reading C2, and KP1 reports both numbers if they can differ.
- Freezing (reviewer-2 B2, D-239): the verdict rules here (TI == KT - 1, the cut-off rule, the four planted reds, setprofile on both thread sets, the OBS width check, the static Brain.tick caller list of A4.2) are analysis rules, so they count only through the PREREG: an A-section cites THIS file's sha12, which freezes it; this file is mutable until then and any later edit re-freezes with a new A-section.
- Lint (reviewer-2 B4, rule #9602): before its first review, d14_reach.py runs `ruff check` and `ruff format --check` clean; its path and sha12 are pinned in the A-section that precedes the first probe run.
