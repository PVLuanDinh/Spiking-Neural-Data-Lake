# R2 seed 15000 cross-platform divergence: result (2026-12-07 ~23:40Z)

Design r1 (this directory, secs 5-6). Tracer ab7f13a7, tree a92ccd42. Machine run: Windows 11,
native 4e4763cb616e, all four passes exit 0, imported from the worktree (tarball sha256 d211b8b9...,
files in machine-1207/). Cloud: cloud-1207/. Diagnostic trace on a spent dev seed; nothing counted.

## Predictions
- P-a HOLDS. The machine found all five perception assets in its worktree's models/
  (eprop_nmnist.pt 9b471619..., eprop_shd.pt 6b32f9eb..., pc_cortex_nmnist.json c7a78a12..., both
  packs). Its pass0-t4 and pass0-t1 arm records equal its stored row (C1 on the machine). The cloud
  has only the two packs, no checkpoints, so it runs perception tier "stdlib".
- P-b HOLDS. On the machine, 4 threads = 1 thread. In the cloud too.
- P-c FAILS BY ONE LEAF. The machine's no-assets pre_K1g record differs from the cloud's
  no-assets + correctly-rounded-exp record in exactly one value: before.buf_x[4][30]
  (6.311102790229423e-10 vs ...422e-10). pre_K1g0 is equal.
  - That leaf is the same function, PopulationEncoder.activations (temperature 0.4994, centre 14/15).
    There the true exp lies 0.503 ulp from UCRT's result and 0.497 ulp from glibc's: UCRT is the one
    off, and glibc is correctly rounded.
  - So NEITHER libm is correctly rounded: glibc misses feature 57 (0.502 ulp), UCRT misses feature 30
    (0.503 ulp). A correctly rounded exp on both platforms would make the two equal. Matching one
    platform's libm on the other would not.

## With equal (absent) assets: the whole difference
- Machine no-assets vs cloud no-assets (no exp change): 36 leaves differ, all in pre_K1g
  before.buf_x. Feature 57 differs in every buffered percept, and feature 30 in row 4. Both come from
  `math.exp` in PopulationEncoder.activations.
- Ledger (pass 1, both no-assets): every percept's category is equal (no flip), and control flow
  along the grower path is equal. Session 2's one refit (tick 20) gets inputs that differ only in
  those ulps, and its model digest differs (W, b, beta bytes). So the refit carries the input ulps
  forward. It does not create a difference of its own.
- Other libm-sensitive sites seen in the call trace, none of which reaches seed 15000's arm record:
  `random.gauss` (log/cos/sqrt) in sleep.lifelong_consolidation._make_tasks and in the wholistic loop's
  task builders; growing_learner._cosine sums downstream of them. The trace also shows
  region_wiring.pick_thread_count taking a different branch per machine (it measures parallel
  overhead), and file-metadata digests (binlog fingerprints, stat records) that differ by nature.
  None of these is arithmetic in the grower path.

## With assets as found
The machine perceives real frames from the second wake tick, and the cloud perceives synthetic
stimuli. Session 2's percepts differ wholesale (design r1 sec 5). This is the perception-tier source
(A+B fold 2), not arithmetic.

## C4 (as A+B confirmed at f3bedaee; this result changes nothing in it)
- The refit is not implicated. The sources are libm exp (both platforms off by about half an ulp on
  different near-halfway inputs) and the perception tier.
- R2-c7 scope = same platform (glibc 2.39 vs UCRT). Comparisons refuse rows whose tiers or asset shas
  differ or are unnamed (built for the trace: compare_dir + red). Replaying Luan's lake in the cloud
  is not bit-guaranteed.
- A portable pin, if chosen later, is its own row: a correctly rounded exp, log, cos, sqrt, ... (also
  `random.gauss`'s internals and numpy SIMD) at every wake-path site. Its cost must be measured at
  Luan's scale, and switching it on live goes into the restart ask.

## Closing record (A CONFIRMED, B SIGNED ee667766; 2026-12-07 ~23:30Z)

- "No flip" holds for seed 15000 only (B). A last-bit difference can flip a spike or a category
  elsewhere, as the port-golden finding showed. The scope stays same-platform only.
- `region_wiring.pick_thread_count` (A's check, read from code at a92ccd42):
  - It returns an integer thread count and nothing else. Its callers are
    `ConnectomeRouter._lif_update` (faculties/connectome_router.py:184),
    `GlobalWorkspace` settle (faculties/global_workspace.py:1771) and `region_wiring.charge_all`
    (infra/region_wiring.py:487). None of them builds regions or sets sizes: wiring is unchanged by it.
  - `_lif_update`: threads own disjoint row blocks, elementwise, with no cross-row reduction, and the
    synaptic scatter stays serial. The workspace settle keeps its global inhibitory reduction serial,
    in ascending chunk order. Both are documented as bit-equal at any thread count.
  - `charge_all`: on its parallel path the eligible faculties run BEFORE the non-eligible ones,
    while the serial path runs registration order. That ordering change is safe only because of
    `same_tick_dependency_map` (no shared conflict group). Disclosed: this is a residual
    order-dependence, not proven bit-equal.
  - In this trace both machines chose 1 thread at every call (serial). Only the calibration calls
    differ (max_threads 4 vs 16, measured overheads), and the `_lif_update` returns are equal.
  - (B) Any later cross-machine comparison must pin the gate to 1 thread, or show that the gate
    returned 1 at every call on its path.
- The row GROWER REFIT CROSS-PLATFORM DIVERGENCE is CLOSED. Still owed elsewhere: the PR 55
  correction (R2 owner, text in BYTE-DIFF-CORRECTION-1207.md), tier + asset shas on R2 rows with the
  same refusal (R2 instrument owner), the silent asset fallback finding (perception/boot owner), and
  the portable pin only if it is chosen (its own row).
