# D6 PREREG v1: int8 per-group kernel weights, int32 accumulation, a requantization rule (row D6, D-352)

Author: g5-builder-1's D6 row agent (Opus subagent), written 2026-11-06. Phase 1 only: no src edit, no python run.
STATUS: DRAFT for g5-reviewer GO and enforcer (g5-reviewer-2) AGREE. It is frozen by sha256 before ANY D6 data (D-239).
Code read at worktree `D:\AI-project\lanes\b1-d6-int8-1106`, branch claude/b1-d6-int8-1106, off int3
2f5a9c22dd305da70651921a5a1ce9c896d7142e (clean). Tree check also ran on origin/main 847706a7.
Source: DESIGN-ROWS-1106.md row D6; DESIGN-STUDY-REPORT.md row 6; spikingbrain-study.md item 7 / Pattern E.

## Engine part served (D-353, binding)
- **Part:** the engine's TICK. That is `reservoir/kernel_tick.py`'s KernelTick and Synapses, which run the LIQUID
  RESERVOIR. On the live engine path the chain is `engine/brain.py:5538` posed_problem -> `readout/posed_problem.py:89`
  KernelLsmPool -> `growth/feed_readout.py:21` (the brain's grown units JOIN the reservoir). The same tick hosts the
  brain substrate built from H01 (`growth/h01_ingest.py:1435 population`). D6 serves that tick's SCALE toward the
  1M-neuron target, by lowering the bytes each synapse costs in the compiled table.
- **How the engine's outcome changes, and how that is measured:**
  1. At the width that passes parity (section 4), the engine's behaviour must NOT change. The posed-problem episode
     on a throwaway brain home must produce byte-equal reservoir activity, readout output and lake records, incumbent
     against D6 (section 5, run R5).
  2. What changes is capacity. Under a fixed RAM budget, the reservoir/substrate can hold more synapses. This is
     measured on the LIVE pool that the episode builds, not on a toy: bytes per edge of the compiled table, before and
     after, in the same run (E3). It is then projected to 1M units by a written formula.
- **Disclosure, so this is not credited as more than it is:** at today's live width (N = 256, k = 32) the footprint
  is kilobytes. The engine gains no observable outcome at that width. The row credits only the measured bytes-per-edge
  ratio on the live table, plus byte-equal engine behaviour. If parity holds only at 16 bits, the credit is the 16-bit
  ratio. A ratio measured only on the gate bench does not qualify (owner D-353).

## 0. Raising-ambition self-apply (SNDL hook)
- **Axis:** SCALE (memory per synapse in the tick's table), under the unchanged determinism contract.
- **Ladder:**
  1. int16 at the binding frac_bits, with no group scale. This is lossless while |w| < 8 at F = 12. It is
     byte-identical by construction and cuts weight bytes 4x.
  2. **PICKED: int8 per-group (block exponent) storage, int32 accumulation, and a residual requantization rule.**
     The storage width is MEASURED, never picked: the sweep {4 (red), 8, 16} runs against the FP64 reference by the
     contract's own rule (section 4). int8 ships only if it passes. Otherwise the rule binds 16, the int8 path is
     removed, and a NULL-RECORD names its scale.
  3. (ruled out) int8 storage, plus int32 post indices, plus dropping KernelLsmPool's float64 master `w`, plus a GPU
     delivery kernel. That would give about 5x on the WHOLE table, not on the weights alone. Three rules rule it out:
     - One change per commit. Post narrowing is offered as a separate commit (Q4), not folded in.
     - P4b: `w` is the journaled parameter. `params()` (`recurrent_pool.py:517`), the join retarget sign test (`:754`)
       and `params_fingerprint` (`:710`) all read it, so dropping it changes the lake contract. That needs its own
       PREREG.
     - P5a: the kernel is numpy on the CPU. No GPU path reads these weights (section 2), and a GPU move needs a
       measured crossover first.
- **Range:** block floating point (shared power-of-two exponents keep the integer accumulation exact), fixed-point
  DSP, error feedback / residual carry (deterministic sigma-delta), and SpikingBrain's absmax-per-128 Quantizer.
  - **Not copied:** that Quantizer's float scale. A float scale per group would make delivery a float sum, which
    breaks the contract's order-invariance. Its fixed group size of 128 is also a constant this tree has no basis for.
- **Adversarial case:** a group whose maximum dwarfs its members, so the small weights round to 0. That is the R-b3
  spread (`recurrent_pool.py:115`, 2^12). The E1/E2 parity catches it.
- **Outside judge:**
  - `gates/determinism_gate.py::_run_fp64_reference` (`:100`): raw float64 weights, independent of all quantization.
  - The int64 F-lattice oracle: `rint(w * 2^F)`, kept as a test-only pure function.
  - The determinism gate's T = 1..16 thread sweep at P = 8.

## 1. The claim and exactly what changes

### 1a. Claim
At the measured storage width b* (the smallest of {8, 16} that passes section 4), three things hold:
- The compiled table delivers byte-identical spike trains, against the FP64 reference on the contract bench, and
  against the int64 incumbent on the live reservoir pool.
- Weight bytes per edge fall from 8 to b*/8, plus one exponent byte per bundle.
- The determinism contract still holds: T-invariant trains and V_ermv = 0 at P = 8.

Prior (from evidence already in the tree, stated before data): `tools/determinism_baseline.json` shows frac_bits 8
and 10 FAIL parity and 12 passes. An int8 group whose maximum |w| is about 1 gets an LSB of 2^-6. That is coarser than
the failing 8 bits. **Predicted: b = 8 FAILS E1, and b = 16 passes (lossless).** This row expects its own headline arm
to null. That outcome is the P8 licence working.

### 1b. Group definition (derived, not hardcoded)
A group is ONE BUNDLE: the key (pre, target partition, delay) that `compile_bundles` already builds
(`kernel_tick.py:126-136`). Reasons:
- Delivery walks bundles, so one exponent per bundle is applied once per routed bundle, with no per-edge exponent.
- It adds no new constant (no 128).
- The bundle is the tree's own routing unit, shared by the constructor and every recompile (P2: one compiler).

Disclosed alternative (Q2): a per-post group would track a post's fan-in normalisation better, since h01 shares sum to
1 per post (`h01_ingest.py:1419`). It would need a per-edge exponent at delivery.

### 1c. Scale derivation (block exponent; power of two only)
- First, W_i = rint(w_i * 2^F) as int64. This is today's lattice, F = binding_frac_bits() = 12. It is the line at
  `kernel_tick.py:124`, unchanged.
- Per bundle g: e_g = the smallest integer e >= 0 such that max_i |round_half_even(W_i / 2^e)| <= Q, with
  Q = 2^(b-1) - 1 (127 at b = 8). The range is symmetric, so -128 is unused.
- Stored value: q_i = round_half_even(W_i / 2^e_g), as int8 (or int16).
- Delivered value: q_i << e_g, in the F-lattice.
- **Why a power of two:** the delivered value is an integer in the same lattice. Accumulation stays exact integer
  addition, which is order-invariant, so the determinism contract holds by mechanism. A non-power-of-two (float)
  scale is REFUSED by design (section 0).
- Q is a representational limit of the storage type. It is not a behaviour-arbitrating constant (P1 does not apply to
  a dtype range).

### 1d. int32 accumulation and the overflow bound (proved at compile, guarded)
- The accumulator `self._acc[p]` changes from int64 to int32 (`kernel_tick.py:202`).
- One tick's accumulator content for a post u is the drain of one ring slot (`:267-279`). The propagate at `:223-227`
  reads it and zeroes it every tick. Each (pre, post, delay) edge contributes at most once per slot, because a pre
  fires at most once per tick and its bundle for a given delay is routed once (`:243-245`).
- So the exact worst case is S_u = sum over ALL incoming edges of u of |q_i << e_g|. Duplicate edges are counted.
- **Guard (in compile_bundles, beside the existing refusals at `:110-123`):** compute S_u by np.add.at over |delivered|.
  REFUSE the table if max_u S_u > 2^31 - 1, with the message "int32 accumulator bound".
- External drive is added after the read: `inj = acc + ext_q` (`:223-225`). It promotes to int64 there, so drive
  never enters the int32 bound.
- Today's margins (arithmetic from the code, not data):
  - lsm pool: k = 32, |w| <= 1, so S_u <= 32 * 4096 = 2^17.
  - h01: sum of |w| = 1 per post, so S_u <= 4096.
  - Bench: 768 edges over 96 posts, normal(0.35, 0.25).
  - The bound only binds when a post's sum of |w| reaches 2^19 = 524,288 (at F = 12).
- **D5 note:** D5's fast Hebbian component lands in the same accumulator, so D5 owes this bound for slow + fast
  (Q-list).
- Readers of acc that must keep their bytes:
  - `KernelLsmPool.acc` getter (`recurrent_pool.py:673`) returns `.astype(np.int64)`, so `carriers()` and
    `fingerprint()` bytes are unchanged.
  - `replay_gate.capture` (`replay_gate.py:72`) serialises acc_p. Its dtype becomes int32 (disclosed). restore
    (`:157`) assigns in place. An int64 snapshot whose values fit int32 restores exactly. A value outside int32 is
    REFUSED there (new check), never wrapped.

### 1e. The requantization rule for plastic synapses (deterministic, residual-carried, never random)
- **State per plastic edge:**
  - q_i (int8): the delivered value, as in 1c.
  - r_i (signed residual, in F-lattice units): the part of the true weight below the group LSB.
  - Invariant, exact in integers: W_i = (q_i << e_g) + r_i.
  - r_i lies in [-2^(e_g - 1), 2^(e_g - 1)], round-half-even convention.
  - r needs e_g + 1 bits. It is stored int8 while e_g <= 6, int16 otherwise (measured e_g is reported).
- **Update:** a plastic writer hands an F-lattice integer dW_i = rint(dw_i * 2^F), the same rint convention as
  `:124` and the drive at `recurrent_pool.py:622`. Then:
  - W_i' = W_i + dW_i (exact integer)
  - q_i' = round_half_even(W_i' / 2^e_g)
  - r_i' = W_i' - (q_i' << e_g)
  - Sub-LSB updates therefore ACCUMULATE in r and are never dropped. Four updates of LSB/4 move q by exactly one.
- **Rescale:** if |q_i'| > Q, then e_g increments until every member fits. All members are re-split from their exact
  W (q, r recomputed). This is deterministic. e_g never shrinks inside a wake run. A shrink happens only at a full
  recompile from the master weights (the join and lesion paths, `recurrent_pool.py:706, 816`).
- **Order:** updates inside one tick apply in canonical (key, index) sorted order. W is exact, so the final W never
  depends on order. A transient rescale could make e_g depend on order, and the sort removes that.
- **No stochastic rounding.** If a later row wants it, it is seeded per instance (`random.Random(seed)`) and its
  stream position is captured by the replay gate. It is not built here.
- **Build condition, P3 (section 5):** today NO live code writes compiled kernel weights.
  - `KernelPlasticity` was deleted (`instruments/prior_drift_harness.py:944, 962`: "With the learner deleted").
  - The pool recompiles from its float master on join and lesion.
  - The only in-place writers are a test-planted trainer (`tests/test_recurrent_pool.py:1264`) and the freeze-red
    fault (`recurrent_pool.py:1102-1110`).
  - So the requant rule is BUILT in D6 only if D5's frozen PREREG names "updates to the int8 slow weight" as its
    write target. If D5 stores its fast component separately (for example int32 F-lattice, its own array), the
    requant rule has no consumer. It is then NOT built. It is recorded STRUCTURAL (no writer), with this section 1e
    and test T6 kept as the spec for the first row that writes kernel weights. A requant method with no live caller
    is exactly P3-amendment dormancy.

### 1f. Lake format (P4b)
- **Not persisted in the lake:** the compiled table. The lake holds the journaled join rows, with float `w_row` and a
  `params` crc (`growth/feed_readout.py:150-175`, `recurrent_pool.py:758-768, 817-820`). The base network is
  regenerated from its realization seed (`_lsm_draw`, `:306`). So no lake record changes form, and no record migration
  is written.
- **The P4b hazard: every journaled `params` is a crc over the COMPILED edges.** `params_fingerprint` folds
  `_live_edges` (q values, `:640-651, 714`). `apply_join` REFUSES a rebuild whose staged params differ from the
  journal (`:818-820`); `rebuild_joined_pool` calls it per row (`feed_readout.py:175`).
  - Under b = 16 lossless, `_live_edges` reads the delivered F-lattice values through the new accessor. The values,
    and so every crc, are unchanged. Legacy journals rebuild.
  - Under b = 8 with any e_g > 0, the delivered values change. Every legacy join row's `params` mismatches, so a
    restart over an existing lake is REFUSED. That is fail-closed, not silent amnesia, but it is still a restart
    break.
- **Pre-registered rule:** b = 8 cannot land until one of two things holds:
  - (i) a read-only census of join rows in the live lake (counted by the orchestrator; this agent never opens it) is
    zero; or
  - (ii) a separately reviewed migration exists. Q1 proposes a `quant` tag in `policy_of` (`:857-873`) and in every
    new join row; a legacy row (no tag) is verified against the int64 lattice oracle compile.
- **Test T8:** a lake written by the incumbent, then rebuilt in a NEW process under D6 at b*. It must rebuild (b = 16),
  or be REFUSED with the named message (b = 8). The honesty guard is read back from disk after the writer is gone.

### 1g. File:line touch points (all inside the kernel table, plus its readers)
**reservoir/kernel_tick.py**
- `:91` compile_bundles signature: add `storage_bits`. Default = the binding record (1h). The caller list is
  unchanged.
- `:124` the lattice line stays. New lines after it: group exponent, q8/q16, and the overflow guard.
- `:136` the bundle tuple becomes `(posts, q, e)`.
- `:145-151` docstring.
- `:153-161` Synapses stores `storage_bits`. A new accessor, `Synapses.delivered(key) -> int64 F-lattice values`, is
  THE one read path for every reader.
- `:202` acc becomes int32.
- `:266-279` `_deliver_and_rotate`:
  - single bundle: `q.astype(np.int32) << e`
  - multi-bundle: concatenate q, then `np.repeat(e, lens)`, then `np.left_shift`
  - then the same `np.add.at`.
- `:283` docstring. The self-check at `:395` and `:434` keeps its cases. A storage case is added.

**reservoir/recurrent_pool.py**
- `:640-651` `_live_edges` uses `syn.delivered(key)` (edge_q stays int64, so the crc bytes are unchanged at lossless
  b).
- `:673` the acc getter does `.astype(np.int64)`.
- `:1107` the freeze fault keeps writing stored `q[0] + 1`. Its delivered effect is `+2^e`, and the test at
  `tests/test_recurrent_pool.py:1257-1258` still reads `[1, 0, ...]` on the stored q.

**instruments/prior_drift_harness.py**
- `:964-978` reads `q / scale`. It changes to `syn.delivered(key) / scale`.

**gates/determinism_gate.py**
- `measure_frac_bits` (`:184-207`) gains the width sweep (section 4, P2 MERGE: one measurement, not a second gate).
- `_run_kernel` (`:86`) passes the width.
- `main --measure` (`:216-229`) records `storage_bits` and its red beside `frac_bits`.

**gates/replay_gate.py**
- `:72` dtype disclosure; `:157` adds the int32 range refusal.

**Requant (only under 1e's build condition)**
- `Synapses.requantize_add(key, idx, dW)`, plus residual storage on a `plastic=True` table.

**Unchanged**
- `growth/h01_ingest.py:1472` (a caller with no signature use) and `:1504` (posts only).
- `_propagate`'s arithmetic (`:216-235`): inj is now int32, divided by the same scale.
- `_route`, kernel_state.py, the brainstem, native/.

### 1h. Stack order (D11 -> D1 -> D4 -> **D6** -> D5 -> P5ROUTE v2)
D6 rebases on D4's head. It edits only `compile_bundles`, Synapses storage, the acc dtype and the two delivery lines.
- **D1 (unit slots):** pre-allocated slots enlarge n. The acc int32 halves that growth.
- **D4 (`_propagate` plug-ins):** plug-ins receive `inj` as int32 + int64 ext. A plug-in must not assume int64
  (noted to D4).
- **What D5 sees:**
  - bundles are `(posts, q, e)`;
  - `Synapses.delivered(key)` is the F-lattice read;
  - the int32 accumulator and the compile-time bound S_u;
  - either the requant rule (if D5 writes slow weights) or nothing to call (if D5 keeps its own fast array). A fast
    array must deliver F-lattice integers into the same acc, and extend the S_u bound with its own worst case.
- **P5ROUTE v2 (`_route`):** unaffected. The route reads keys, not values.
- The binding storage width lives in `tools/determinism_baseline.json` beside frac_bits, read by a
  `binding_storage_bits()` twin of `binding_frac_bits()` (`determinism_gate.py:55`). The width is measured, like F.

## 2. Existence check (P2), done BEFORE proposing
- **Known positive (the grep fires):**
  `git.exe grep -n "np.rint(weight \* (1 << int(frac_bits)))" 2f5a9c22 -- src` returns exactly
  `reservoir/kernel_tick.py:124`. The same grep finds 1 hit on origin/main 847706a7.
- **Searches:** `git.exe grep -i -E "int8|qint|quantiz|requant|per.group|group_scale|absmax"` over src on 2f5a9c22 and
  origin/main. They found:
  - no weight quantizer, group scale or requantizer;
  - only state-grid quantizers for crc keys (`faculties/empowerment.py:89`, `faculties/latent_q.py:167`,
    `faculties/metacognitive_monitor.py:423`);
  - int8 sign arrays (`recurrent_pool.py:721`, `growth/arealization.py:183`);
  - prose.
  Restricted to `requant|group_scale|absmax|q8`, origin/main has binary .stl hits only.
- **The rint F-lattice sites:**
  - `kernel_tick.py:124` (weights);
  - `recurrent_pool.py:622` (drive, "the same rint convention as the weights");
  - `instruments/episode_driver.py:158-163` (drive, "ONE fixed-point convention, the kernel's").
  This is one convention, and D6 keeps it: the lattice line is untouched and the group exponent sits after it.
- **graph-exists.js** (`--root` worktree):
  - "fixed-point weight quantize frac_bits" lists Synapses (`kernel_tick.py:144`), KernelLsmPool
    (`recurrent_pool.py:554`), episode_driver.tick (`:158`) and `_run_fp64_reference` (`determinism_gate.py:100`).
    These are the incumbent, its host, a drive caller and the oracle. They are one mechanism plus its users, not
    duplicates.
  - "int8 per-group weight quantization", "requantization residual accumulator for plastic weights" and "block
    floating point group scale exponent" return NO LEXICAL MATCH ("UNKNOWN, not absence"). The source grep above
    settles absence.
- **Native (Rust / .pyd):**
  - `native/sndl-core/src` holds `rng/` and `prefrontal_executive.rs`. `native/sndl-python/src/lib.rs` binds them.
  - grep `i64|weight|frac` there hits only rng docs and signatures and `panic_probe`. The grep fires; there is no
    kernel weight.
  - Python `_native` consumers: `faculties/prefrontal_executive.py:130, 444` only.
  - **Verdict: no native or GPU reader of kernel weights.**
- **GPU:** `torch|cuda` in kernel_tick.py and kernel_state.py appears only in comments (`:170, 248-249`,
  kernel_state `:39`).
- **Disposition: MERGE into the one compiler.** D6 is the same mechanism (`compile_bundles`) with narrower storage.
  It is not a second quantizer. The width measurement MERGES into `determinism_gate.measure_frac_bits`.

## 3. P2 retirement: the int64 weight path
- **Retired in the same commit:**
  - int64 q storage in bundles (`kernel_tick.py:124/136`);
  - the int64 accumulators (`:202`);
  - the int64 scatter in `_deliver_and_rotate` (`:279`).
  There is no flag and no `if storage_bits == 64` branch. The width is a measured parameter of ONE path; at b = 16
  with e = 0 it is the same code.
- **Every reader of q (complete list from the grep `bundles[`, `.bundles.items`, `syn.bundles`):**
  - kernel_tick `:270-276` (delivery);
  - recurrent_pool `:643-649` (`_live_edges`), `:1107` (fault);
  - prior_drift_harness `:970-971`;
  - h01_ingest `:1504` (posts only, unaffected);
  - tests `test_recurrent_pool.py:931-932, 1008-1013, 1250-1258` and `test_prior_drift_harness.py:693-695`.
  All value readers move to `delivered()`. Readers of stored q keep stored-q semantics, named per test.
- **Unique capabilities, ported first:**
  - (a) Exact representation of any |w| up to 2^(63-F). Ported as the overflow guard: refused, never wrapped.
  - (b) `_live_edges` crc identity. Ported by `delivered()` returning int64, so the crc is unchanged at lossless b.
  - (c) Replay acc snapshot exactness. Ported by the restore range check.
- **Test oracle:** the int64 lattice function `rint(w * 2^F)` survives in tests only, never on a live path.

## 4. P8: success criteria, reachable reds, control, tolerance, memory
- **Tolerance (pre-registered): ZERO.** Every parity endpoint is byte-equality of spike-train bytes
  (`fired.tobytes()`) and, where named, of end-run membranes. A spike Hamming distance is reported descriptively and
  never decides.
- **E1, binding (the contract's rule, extended to width):**
  - Bench: `determinism_gate._bench_net` (seed 11, 96 units x 768 edges, delays 1..5), 40 ticks, T = 1.
  - For each b in {4, 8, 16}, at the binding F = 12, compare against `_run_fp64_reference`.
  - b* = the smallest b whose trains are byte-equal. Robustness disclosure: bench seeds 12..15 must also pass at b*.
    Any single failure moves b* up. This is not inferential (it is deterministic per network), and the count is set by
    the LIGHT budget.
  - **RED:** b = 4 MUST diverge, the twin of `red_bits_diverged`. If b = 4 matches, the width sweep is vacuous: the
    criterion is deleted, and with it the row.
- **E2, the live reservoir:**
  - KernelLsmPool with config "lsm" (k = 32, w = 1.0, N = 256), DEV_SEED = 100, forms carried and reset,
    `cycled_fixture(32)`.
  - The `_record(..., chain=True)` crcs (activity, phi, state chain; `recurrent_pool.py:1116-1136`) at b* equal the
    int64 oracle host's.
  - Predicted: b = 8 FAILS (uniform ±1 weights give e_g = 6, so 128 levels); b = 16 passes.
- **E3, memory (measured, never asserted):**
  - Per table: weight bytes (sum of q.nbytes), exponent bytes, posts bytes, and the tracemalloc delta of
    `Synapses(...)` construction (this includes the Python dict/tuple/ndarray-header overhead per bundle).
  - Measured on the lsm pool (N = 256, k = 32), the bench, and a synthetic N = 50,000, k = 32 table (LIGHT).
  - Bytes/edge reported per component. Projection: bytes(1M) = edges x per-edge + bundles x per-bundle, with both
    coefficients measured.
  - **Disclosed before data:**
    - posts stay int64 (8 B/edge), so the full table goes from about 16 to about 9 B/edge (int8) or 10 (int16) plus
      overhead, NOT 8x;
    - KernelLsmPool also holds a float64 master w (8 B/edge);
    - the "8x" holds for the weight array alone.
- **E4, the overflow guard's red:** a constructed table with one post's S_u = 2^31 must be REFUSED; at 2^31 - 1 - 2^e
  it must compile.
- **E5, a bad group scale must break parity (binding red):** at b*, a planted fault applies e_g + 1 at delivery to the
  bundle of the most-active pre. That pre is chosen by a fixed rule: the highest spike count in the passing b* run,
  ties to the lowest index. This doubles that group's weights, and the E1 trains must DIVERGE from the FP64 reference.
  If they do not, the criterion has no reachable red: it is deleted, and the row with it (F11).
- **E6, requant (only if built, section 1e):**
  - Planted slow learning: group e_g = 6 (LSB 64), edge 0, M = 256 updates of dW = +16 (LSB/4).
  - The residual rule must end with W exactly W0 + 4096 (int64 oracle sum) and delivered q moved by +64.
  - **RED:** the naive rule (no residual, q' = round((q << e + dW) / 2^e)) leaves q unchanged, and must FAIL the same
    assertion.
  - Also: a mirrored negative case; a tie case (round-half-even); a rescale case (q past Q, so e_g + 1, with every
    member's W preserved exactly); replay (the same update stream gives byte-equal q, r, e).
- **Control that is NOT the method:** the FP64 reference (raw weights, float64, no lattice) and the int64 lattice
  oracle. Neither shares the group-exponent code.
- **Attribution:** E1 isolates width (F fixed). E5 isolates the exponent. E6's naive twin isolates the residual. E4
  isolates the guard.
- **Dispositions:**
  - b* = 8: int8 lands (after the 1f lake rule).
  - b* = 16: int16 lands, and int8 is a NULL with `NULL-RECORD:` at its scale (bench 96 units / 40 ticks, pool 256
    units). The axis for the 10x re-test is units, so the pool goes to 2,560 units. It is a deterministic one-shot, so
    the mde is not applicable (stated).
  - P8 amendment item 4: a deterministic parity failure is STRUCTURAL, not statistical. The PREREG asks the reviewer to
    rule (Q5) whether the 10x re-test is owed or the structural exit applies. The int8 code never lands on a live path
    either way.
  - **A red that does not fire, so the row is deleted, not weakened.**
- **Sample size (P1 amendment, item 3): one-shot, deterministic.** Every endpoint is byte-equality on a fixed network
  with no sampling noise, so there is no SD, effect size or power. The look count is 1, with no spending function and
  no futility bound. The extra seeds are a robustness disclosure where any failure fails. No inferential claim is made.

### 4a. Trace capture through D11's hook (orchestrator D-354; the interface is PENDING D11's amendment)
- **One hook.** Every D6 parity and replay trace is read through D11's ONE recording flag: `KernelState.observer`, a
  callable-or-None called at the tail of `KernelTick.tick` as `observer(state, fired)` once per tick. This covers E1,
  E2, E5, T2, T4, T7 and R5's engine parity. D6 adds no second hook, observer or recorder (P2).
  - The old `ReservoirPool.observer` path (`recurrent_pool.py:1116-1124`, `_record`) is the one D11 merges. D6 reads
    E2's activity crc through the merged flag, never through a D6-private hook.
  - The FP64 reference (`determinism_gate._run_fp64_reference`) is not a KernelTick. It builds its own `blobs` list and
    stays the independent oracle, outside the hook by design.
- **REFUSE on an empty record.** Each D6 comparator gets the trace from a collector installed on
  `state.observer`. Before any comparison it asserts three things, and it RAISES on failure (it never returns "equal"):
  - (a) the observer is not None after setup: the flag is ON;
  - (b) the collector was called exactly once per tick (call count == ticks run);
  - (c) the record is non-empty: ticks > 0, and at least one spike in total on the arms whose design drives activity
    (the bench re-drives every 7 ticks; the lsm pool is driven by `cycled_fixture`).

  Two empty traces would otherwise compare byte-equal and turn every parity endpoint into a vacuous pass.
- **The refusal's own red (test T10).** Run E1 with `state.observer = None` (the flag OFF). The comparator must raise
  with "empty record / observer off". The equality must NOT be reported.
- **PENDING.** The signature, the call site and the merge are D11's. If D11's amendment changes them, this section
  follows by amendment before the freeze. Until then T2, T4, T7, T10 and R5 are written against
  `KernelState.observer(state, fired)`.

## 5. P3 runtime-use check (D-351 method)
- **Run R5 (LIGHT):**
  - A throwaway brain home (`substrate/home.py:651 throwaway_home`, `assert_not_live_home` `:464`, the pattern of
    `lanes\tickets\SHOWCASE-EXP\brain\brain_run.py`).
  - `make_brain`, then ONE posed_problem episode through the engine (`engine/brain.py:5538-5677`), under cProfile.
- **Known positive first:** `KernelTick.tick` and `_deliver_and_rotate` call counts > 0 in the same profile. If they
  are 0, the detector or the path is wrong, and R5 is VOID.
- **Known negative:** `Synapses.empty` reads 0 (documented zero call sites, `kernel_tick.py:165-175`).
- **Then the new path:**
  - `compile_bundles` count >= 1, and `Synapses.delivered` count >= 1 (via `params_fingerprint`);
  - the delivery shift line runs: `_deliver_and_rotate` count > 0 with a table whose `storage_bits` = b*.
- **Engine-outcome parity (D-353):** the episode's lake records (tags, payload crcs read back from disk in a NEW
  process) and the readout output must be byte-equal, incumbent head against D6 head, same seed.
- **Requant:** its runtime-use check belongs to D5's P3 check if built. Until then it carries a
  `method_dormancy_gate` EXEMPT_METHOD `wire` row naming D5, which expires at D5's landing in the same arc.

## 6. Tests, gates, run class
**Tests first (each red before the change):**
- T1: width sweep with the b = 4 red (E1).
- T2: E2 crc equality at b*.
- T3: E4 guard refuse / accept.
- T4: E5 planted exponent fault diverges.
- T5: `delivered()` equals the int64 oracle on lossless groups.
- T6: E6 suite (conditional).
- T7: T-invariance T = 1..16 at P = 8 with int32 acc.
- T8: P4b rebuild in a new process (1f).
- T9: replay restore refuses an out-of-int32 acc.

They go in `tests/test_kernel_tick.py`, plus edits at `tests/test_recurrent_pool.py:931, 1008, 1250` and
`tests/test_prior_drift_harness.py:693`.

**Per-commit gate.** Python is `D:\AI-project\spiking-neural-data-lake\.venv-lake\Scripts\python.exe` with
`PYTHONPATH=<worktree>\src` and `CUDA_VISIBLE_DEVICES=`. Check HEAVY-RUN.lock / GATE-LIVE.txt immediately before
each call. Report every rc verbatim.
- `ruff check src tests` and `ruff format --check`
- `python -m pytest tests/test_kernel_tick.py tests/test_recurrent_pool.py tests/test_prior_drift_harness.py --no-cov -p no:cacheprovider -q`
- `python -m snn_data_lake.gates.determinism_gate --assert`
- `python -m snn_data_lake.gates.replay_gate --assert`
- `python -m snn_data_lake.gates.dormancy_gate --assert`
- `python -m snn_data_lake.gates.method_dormancy_gate --assert`
- `python -m snn_data_lake.gates.import_manifest --assert`
- `python -m snn_data_lake.gates.replication_guard`
- `python tools/p4c_ratchet.py --assert`
- `python -m snn_data_lake.gates.p5b_gate --assert`
- `python tools/p6_gate.py --assert`
- `python tools/dependency_ledger.py --assert`
- `python tools/red_reachability.py --assert`
- `python -m snn_data_lake.gates.null_scale_gate --assert`
- `python -m snn_data_lake.gates.eprop_transport_gate`
- `python -m snn_data_lake.gates.gradient_claim_gate`
- `python -m snn_data_lake.reservoir.kernel_tick` (self-check)

The measurement is `python -m snn_data_lake.gates.determinism_gate --measure`. It rewrites
`tools/determinism_baseline.json`, so it runs once and must reproduce frac_bits = 12. Q3 covers whether this
re-measure on this host is allowed.

**Run class: LIGHT.** One process at a time, CPU only, throwaway home, never the live lake.
| Run | Estimated time | Estimated peak RSS |
|---|---|---|
| R1 (E1 + E5) | < 1 min | < 0.5 GB |
| R2 (E2) | < 2 min | < 0.5 GB |
| R3 (E3, N = 50,000 x 32 = 1.6M edges) | < 2 min | < 2 GB |
| R5 (P3) | < 4 min | < 2 GB |

If R5 exceeds 4 GB it goes to g5-integrator. There are no GPU runs.

## 7. Pre-mortem
- int8 nulls on parity (the prior, section 1a), and the row reads as a failure. It is pre-registered as the expected
  P8 outcome, and the measured b* = 16 still banks 4x on the weights.
- The "8x" headline misleads: posts (int64) and the float64 master w dominate, so the whole-table gain is about 1.6-1.8x.
  E3 reports per component, and Q4 offers int32 posts as the next commit.
- The P4b restart break: int8 changes every journaled `params` crc, so a restart over a lake with join rows is
  REFUSED. 1f blocks b = 8 until a census or a reviewed migration exists.
- int32 overflow at engine fan-in: guarded at compile (refuse), and D5's fast component must extend the bound.
- The native .pyd: no reader today (section 2). A later Rust or GPU delivery kernel would need P5b's six criteria:
  - hot by neuter >= 5%;
  - Python-bound;
  - a coarse boundary;
  - charged;
  - a Python fix first;
  - a parity oracle. The int64 lattice oracle plus the FP64 reference serve.
  That kernel is its own PREREG and is not in D6.
- The requant rule built with no writer is dormant. It is conditional on D5 (1e), or recorded STRUCTURAL.
- Delivery-time cost: the per-slot `np.repeat` + shift adds work on the hot path. It is reported (tick time at the
  E3 width, median of the run). A slowdown is disclosed, never hidden. There is no speed claim.

## 8. Open questions for the reviewer
- **Q1 (P4b):** should the b = 8 migration be (a) a `quant` tag in `policy_of` and in each join row, with legacy rows
  verified by the int64 oracle compile, or (b) a block on b = 8 until the live lake's join-row census is zero? This
  agent cannot open the live lake. Who counts it?
- **Q2 (group):** is the bundle the right group, or should a per-post group (fan-in-normalised, per-edge exponent) be
  measured as an E1 arm?
- **Q3 (baseline):** may `determinism_gate --measure` re-run on this host? It rewrites host/utc, and frac_bits must
  reproduce 12. Or should `storage_bits` be measured by a read-only sweep and appended by review?
- **Q4 (scope):** a second D6 commit narrowing posts int64 -> int32. That roughly doubles the whole-table gain.
  `_live_edges` casts back to int64 to keep crcs.
- **Q5 (P8 amendment):** is a deterministic parity failure of int8 STRUCTURAL (deleted, no re-test) or a scale-null
  (re-test owed at 2,560 pool units)?
- **Q6 (int32 accumulation):** at 1M units the int32 acc saves about 4 MB per partition. Its value is SIMD/GPU
  throughput, not memory. Keep it as written (the row's text), or keep int64 acc at zero overflow risk?
- **Q8 (D11, D-354):** confirm the hook's final signature and whether it is called on the threads > 1 path at the same
  tail. T7 reads T-invariance through it.
- **Q7 (D5 interface):** does D5 write the int8 slow weights (so requant is built here) or keep its own fast array (so
  requant is STRUCTURAL)? This must be settled before D6's freeze.

## A1. Amendment 2026-11-06 17:16 CT (submitted as #8582; append-only, before any D6 data)
Source: orchestrator relay of D11's fixed interface, `D:\AI-project\lanes\tickets\D11-RECFLAG\PREREG.md` section A1.I
(file sha256 prefix 3FB6D4772FAB, verified). This amendment supersedes the PENDING wording in section 4a only.
Sections 0-8 otherwise stand.

- **A1.a (4a re-pinned to A1.I).**
  - **Every KernelTick arm.** This covers E1's kernel arms, E2, E5, T2, T4, T7, and R5's reservoir trace.
    - Before the first tick, `tr = TickTrace(); state.observer = tr` on THAT arm's `KernelState`.
    - After the run, `TickTrace.compare(a, b, expect_ticks=N)`:
      - N = 40 for E1 and E5 (the bench's ticks, `determinism_gate.py:77`);
      - N = the pool's step count for E2 and T2 (32 percepts x T_in x the pool's steps, read off `_record`'s
        `steps` and asserted equal to the pre-computed count, never taken from the trace itself);
      - N = 40 per thread count for T7.
    - The `finally:` block restores `state.observer = None`.
  - **Refusal vs failure.** The refusal is `TraceRefused`: an empty record, a partial record, or a non-contiguous
    tick index. It is never caught and turned into a pass. A refusal VOIDs the endpoint, and a re-run happens only by
    amendment. A parity FAILURE is A1.I's AssertionError naming the first differing tick. Only that counts as the
    endpoint's result: the expected red for b = 4 (E1) and for E5, and a FAIL for b in {8, 16} on E1/E2.
  - **Pool arms (E2, T2, R5).** Exactly one hook per pool: `pool._kt.state.observer = tr`. The pool-level `observer`
    property is not used on any D6 arm, so it is never both. `_start` re-installs on a rebuilt state (D11 T5).
    E2's `reset` form rebuilds the state every percept, so the count check in compare's step 2 is what catches a
    lost re-install.
  - **The FP64 reference stays outside the hook.** It is not a KernelTick (`determinism_gate.py:100-132`). E1
    compares kernel arm b against the reference like this:
    - The reference's 40 per-tick `fired.tobytes()` rows are fed into a second `TickTrace`, one call per tick in tick
      order, through a read-only stand-in carrying `tick_index = t + 1`. That matches A1.I's `__call__`, which records
      `kt.tick_index - 1`.
    - Both records then go through the same `compare`, so its empty, partial and contiguity refusals bind on the
      oracle arm too.
    - This stand-in is test-side only. It is not a second hook (no state, no tick call). Q9 asks D11 to confirm it, or
      to name the sanctioned way to load an oracle record.
  - **D6's T10 is its R6.** It is the E1 check with `state.observer = None` on the kernel arm (the flag OFF). It must
    raise `TraceRefused` ("empty record: was the flag ON?") before any byte is compared. If it does not raise, D6's
    parity checks are vacuous, and the D6 PR is RED until it does.
  - **No second recorder.** D6 adds no observer, hook or recorder class (P2). The E2 crcs in section 4
    (`_record`'s activity, phi and state chain) stay as descriptive outputs, and parity is decided by `compare`.
- **A1.b (answer to Q8, orchestrator).** The hook sits at the `tick()` tail and runs once per tick at any thread
  count. T7 (T = 1..16 at P = 8) relies on that, and `expect_ticks` checks it per arm. Q8 is CLOSED.
- **A1.c (Q7 still open).** The orchestrator is asking D5. Both branches of section 1e stand unchanged until D5's
  answer is relayed:
  - (i) D5 writes the int8 slow weights. Then requant is built in D6, with E6 and T6 binding.
  - (ii) D5 keeps its own fast array. Then requant is NOT built and is recorded STRUCTURAL (no writer).
  D6 is not frozen while Q7 is open.
- **Q9 (new, for D11 / reviewer):** is the stand-in in A1.a the sanctioned way to load the FP64 oracle's rows into a
  `TickTrace`, or should D11 expose a constructor such as `TickTrace.from_rows(rows)`? The latter would be D11's
  addition, not D6's.
## A2. Amendment 2026-11-06 17:22 CT (append-only, before any D6 data)
Source: D5's answer, `D:\AI-project\lanes\tickets\D5-TRACE\PREREG.md` section 1c (file sha256 prefix 352FD94D5E1E,
verified), relayed by the orchestrator. Sections 1e, 1d, 1h, 5, 6 and 8 are amended as follows. Nothing else changes.

- **A2.a (Q7 CLOSED: requant is STRUCTURAL, not built).**
  - D5 keeps its trace in its OWN int32 per-edge array `f` and adds it at delivery. It never writes D6's stored slow
    weights (D5 1c).
  - Today no other code writes compiled kernel weights (D6 1e: KernelPlasticity deleted, recompile from the float
    master on join and lesion).
  - So section 1e branch (ii) applies, and the requant rule has no writer.
  - **P3 disposition: STRUCTURAL (zero writers). NOT BUILT.**
    - No `Synapses.requantize_add`, no residual storage, no `plastic=True` table.
    - Test T6 and endpoint E6 are withdrawn (not run).
    - Section 5's planned `method_dormancy_gate` EXEMPT_METHOD `wire` row is withdrawn, because no method exists to
      exempt.
  - Section 1e's text stays as the SPEC for the first future row that writes compiled kernel weights. That row
    inherits E6's planted slow-learning test and its no-residual red as binding, and writes its own PREREG.
  - **P8 amendment item 4 (structural null):** the argument is "no writer exists". Its check is the D6 2f5a9c22
    grep for in-place writes into `bundles[...][1]`. Its known positive is the planted fault at
    `recurrent_pool.py:1107` and `tests/test_recurrent_pool.py:932, 1013`, which the grep must list. Any other hit
    reopens this. The grep is re-run at D6 build time and its output is quoted in the D6 evidence.
- **A2.b (D5's int32 bound: ADOPTED, as one guard).**
  - Per edge, D5's fast term is |sign(W_e)·(f_e >> G)| <= |W_e|, because f_e <= |W_e| << G after the clip (D5 1b
    step 3). So per post, slow + fast <= 2·S_u exactly, with S_u as in D6 1d.
  - D6's guard is written ONCE in `compile_bundles`, parameterised by the table's worst-case multiplier m:
    REFUSE if m·max_u S_u > 2^31 - 1, message "int32 accumulator bound".
    - D6 lands it with m = 1 (no trace exists at D6's head).
    - D5's commit sets m = 2 when a trace spec is present.
    - It is one guard with one message, never a second check (P2).
    - D5's T7 is its red at m = 2. D6's T3 is its red at m = 1.
  - Margins today: lsm 2·2^17 = 2^18 and h01 2·4096. Both are far under 2^31.
  - Disclosure for D5: D5's cap uses the DELIVERED |W_e| (q << e_g).
    - At int8 with e_g > 0, an edge whose q rounds to 0 has cap 0, so its trace is inert. This is invisible at b* = 16
      lossless, where delivered = W.
    - D5's G (D5 1b, "min nonzero |W_e|") must read `delivered()`, not the float master. D5 already states this at
      its line 86.
- **A2.c (answer to D5's Q10).**
  - (1) `Synapses.delivered(key) -> int64 ndarray`. It returns F-lattice values `q.astype(np.int64) << e` for that
    bundle, in the bundle's post order. CONFIRMED as THE one value read.
  - (2) The bundle is `(posts, q, e)` at D6's head. D6 does NOT add `eid`. That is D5's need, landing in D5's
    commit (one change per commit), as a 4th element `(posts, q, e, eid)`, with `eid = sel` (`kernel_tick.py:135`):
    the input-edge indices in the bundle's sorted order, which are stable across recompiles of the same edge list.
  - So D6's own readers never unpack the tuple positionally by arity. `_deliver_and_rotate`, `_live_edges` and the
    test edits use `b[0]`, `b[1]`, `b[2]` or `delivered()`. D5's 4th element then breaks no D6 reader.
  - h01's `:1504` unpacks `(posts, _q)`, a 2-arity unpack, so D6 rewrites it to `b[0]` in the same D6 commit (an added
    touch point: `growth/h01_ingest.py:1504`). Same for `prior_drift_harness.py:971` and
    `tests/test_recurrent_pool.py:1008`.
  - (3) Requant is STRUCTURAL (A2.a). CONFIRMED.
- **A2.d (composition order on delivery, noted for D5's stack).**
  - Per edge in `_deliver_and_rotate`, delivered = (q << e_g) [D6's exponent shift FIRST, giving the F-lattice
    slow value], then + sign(that value)·(f_e >> G) [D5's fast term, added AFTER the shift, in the same F-lattice
    integers]. Then one `np.add.at` into the int32 accumulator.
  - The trace is never scaled by e_g, and it is never applied to the stored q. D6's E1/E2 parity is decided at D6's
    head with no trace. D5's parity is D5's, judged on top.
  - The sign is taken from the delivered slow value, so a q that rounds to 0 adds no fast term, as A2.b says.
- **Q7 CLOSED.** Q1-Q6 and Q9 remain open. D6 can now freeze once g5-reviewer GO and enforcer AGREE are given.
## A3. Amendment 2026-11-06 17:26 CT (answers g5-reviewer-3 CHALLENGE #8606 on sha 24ae50477548; append-only, before any D6 data)
Re-read for this amendment at 2f5a9c22:
- `kernel_tick.py:125` (`part = post % int(p_parts)`);
- `recurrent_pool.py:640-641` (`_live_edges` "independent of P"), `:306-313` (`_lsm_draw` uniform(-w, w)), `:114`
  (`R_B3_HOSTED = ((1, 1), (8, 1), (8, 4))`), `:1105-1108` (the freeze fault), `:1206-1241` (`check_r_b3`);
- `engine/brain.py:5538` (the PosedActor import);
- POLICIES.md P8 amendment items 2-5.
Where this amendment conflicts with sections 0-8, A1 or A2, A3 wins.

- **B1 (the exponent must not depend on P): FIXED by regrouping.**
  - A group is now one (pre, delay) pair across ALL partitions: every out-edge of `pre` at `delay`, whatever its
    `post % P`. This supersedes 1b.
  - e_(pre,delay) is derived over that whole set (1c's rule, unchanged otherwise), then copied into each
    (pre, part, delay) bundle that the set splits into. The bundle keys and the routing (`:126-141`) are unchanged.
  - So the delivered value of every edge is a function of (w, F, b) and of its (pre, delay) siblings only. It is
    independent of P. `_live_edges` (`:640-651`) and every params / boundary / state crc keep their P-independence.
  - **New binding endpoint E7 (P-invariance at b*).**
    - For the lsm pool (DEV_SEED) and the bench: `_live_edges(syn)` at P = 1 and at P = 8 are byte-equal, and
      `params_fingerprint()` is equal.
    - Red: a planted per-bundle grouping (the rejected B1 form, test-side only) must make them differ on a table
      where some (pre, delay) set splits across partitions with unequal per-part maxima.
    - If that planted red cannot be constructed, E7's red is unreachable and the criterion is deleted.
  - **New E1 arm, E1s (a planted spread group).** The bench is about 0.2 edges per key, so it only tests per-edge
    rounding. E1s is the same bench with one pre given 16 out-edges at delay 1:
    - one edge at |w| = 7.0;
    - fifteen edges at |w| in [2^-6, 2^-3], fixed draws from seed 11's stream after the bench draw;
    - all to distinct posts, and that pre driven every 7 ticks.
    At b = 8 the shared exponent rounds the small members to multiples of 2^-4. At b = 16 it is lossless (7 < 8).
    E1s is a binding part of E1.
- **B2 (b* rule): ADOPTED.** b* = the smallest b in {8, 16} that passes ALL of:
  - E1 + E1s (FP64 trains);
  - E2 (A3.B6 form);
  - E7;
  - `check_r_b3` at `R_B3_HOSTED` for every form (`recurrent_pool.py:1206-1241`, its verdict True).
  At b = 4 the same set must fail (red). If b = 8 fails any of them, int8 gets a NULL-RECORD (A3.B3). If b = 16 also
  fails, the row is NULL at both widths and nothing lands.
- **B3 (int8 disposition, Q5 ruled here): option 1. Off the live path, a scale-retest EXEMPT, and ONE pre-registered
  10x re-test.**
  - This supersedes section 0 rung 2's "is removed" and section 4's STRUCTURAL ask.
  - **Null (int8 fails B2's set at the base scale).**
    - The int8 exponent code is never on a live path. Under A3.B4 it exists only as the measurement arm
      `determinism_gate._group_exponent` and `_compile_at_width` (test/measure-side), reached by `--measure` and the
      tests.
    - It carries a `dormancy_gate.EXEMPT` row `scale-retest` naming its NULL-RECORD, with
      `since=<this arc's base on origin/main>`.
    - The `NULL-RECORD:` line names: units 256 (pool) / 96 (bench); ticks 40 (bench) and the E2 step count; seeds
      DEV_SEED and bench 11 (+ 12-15); mde "n/a, deterministic"; re-test PENDING.
  - **The re-test (pre-registered now, LIGHT, the same batch as the base runs).**
    - Axis: UNITS, 10x, so 2,560.
    - E2 is re-run with the lsm config at N = 2,560, k = 32, DEV_SEED, the same forms, the same percepts, the same
      binding comparator. E7 is re-run at N = 2,560.
    - Same endpoint, same bar (byte-equality), same control (the int64 lattice oracle).
    - Estimated < 3 min, < 1 GB.
  - **Outcomes.**
    - A second null applies item 5: the int8 arm code is deleted from the measure path, with RETEST-RECORD, in the
      same arc, before the EXEMPT expires.
    - A pass at 2,560 is a scale-dependent finding, credited at 2,560 only. int8 does not land live until the live
      pool reaches that scale (item 2), and the arm stays under the EXEMPT with its RETEST-RECORD.
  - I do not claim STRUCTURAL. A measured parity failure is not on item 4's list. A lattice-loss argument would owe
    its own check, and the 10x re-test is that check at its cost.
- **B4 (the exponent is dormant at b = 16): ADOPTED. Plain int16 is the PRIMARY plan.**
  - **Primary (rung 1).**
    - Store q = W as int16 (W = rint(w * 2^F), F = 12), with NO exponent field and NO shift.
    - compile_bundles REFUSES a table with any |W| > 32767 ("int16 weight range"), never clips.
    - Delivery is `q.astype(np.int32)`, then the same `np.add.at`.
    - The bundle is `(posts, q)` at D6's head, so the arity is UNCHANGED. A2.c's `(posts, q, e)` is superseded.
      D5 appends `eid` as the 3rd element. D6's readers still index rather than unpack (A2.c's index rule stands).
    - `Synapses.delivered(key)` returns `q.astype(np.int64)`.
  - **Pre-registered count.** On every live table built in R5 (the posed-problem pool and any h01 population that the
    episode builds), and on the E2 pool, count the (pre, delay) groups whose int16 exponent would be > 0. That means
    the groups with max |W| > 32767.
    - If b* = 16 AND that count is 0, land rung 1 and do NOT ship the exponent code on any live path.
    - Only if b* = 8 (int8 passes B2's set) does the exponent code land, and then 1c's rule and A3.B1's grouping
      apply.
  - **D5 sees, at D6's head:** int16 `q` (`delivered()` = W exactly), the int32 accumulator, and the m-parameterised
    guard (A2.b). A2.d's order still holds with e = 0: slow W first, then D5's fast term.
- **B5 (the memory bar): ADOPTED.**
  - **Binding E3.**
    - On the LIVE pool at the LINEAGE P: the lsm config N = 256, k = 32, at P = binding (1, per
      `determinism_gate.py:13-15` / `tools/kernel_partition_baseline.json`). R5's posed-problem pool is measured if it
      differs.
    - Metric: whole-table bytes per edge = tracemalloc net bytes retained by `Synapses(...)`. This includes the dict,
      tuples, ndarray headers, posts and q, plus the `by_pre` index.
    - It must be strictly LOWER under D6 than under the incumbent, measured in one process by the same method
      (incumbent first, `gc.collect()` between).
    - If it is not lower, the capacity claim is NULL and D6 does not land. Byte-equal behaviour alone does not earn
      a landing.
  - **Second binding arm.** The same metric on a constructed 1-edge-per-bundle table (N = 50,000, each pre with
    exactly one out-edge per (part, delay)). If D6 is not lower there, the credit is restricted to the live pool's
    measured ratio, with the singleton-bundle limit disclosed.
  - **Disclosed expectation:** per-bundle overhead is about 2 ndarray headers + a tuple + a dict slot. At 1-edge
    bundles, the 6 B/edge saved (int64 -> int16) is small against that overhead, so the ratio may be near 1. That is
    why it is measured.
- **B6 (binding vs descriptive): FIXED. This supersedes A1.a's demotion.** E2 passes only if BOTH hold:
  - (i) `TickTrace.compare` of the per-tick fired rows (D11 hook), and
  - (ii) equality of `_record(..., chain=True)`'s `state_chain` and its final `state` (the per-percept-boundary
    `fingerprint()` chain, `recurrent_pool.py:1116-1136`), D6 against the int64 oracle host.
  `activity_crc` and `phi_crc` stay descriptive. They are implied by (i) and the chain.
- **Trace use, written to survive either D11 A3 fix (PENDING D11 A3 for #8600).**
  - D6 never compares absolute tick indices across a rebuild. Each arm's record is the concatenation, in run order,
    of one `TickTrace` per KernelState lifetime, re-installed after every `_start` (`reset_carriers`, `apply_join`,
    `lesion`, `__deepcopy__`). That covers a recorder that is dropped on rebuild.
  - `expect_ticks` is the pre-computed total step count across all lifetimes. compare's contiguity check runs per
    lifetime, if D11's A3 restarts `tick_index` at 0 on each rebuild.
  - If D11's A3 instead makes the recorder survive rebuilds, the same code installs once. D6 follows D11's A3 text
    exactly, by amendment, before the freeze.
- **Non-blocking items, folded in.**
  - n1: corrections.
    - `engine/brain.py:5538` is the `PosedActor` import line inside the posed-problem path (`:5536-5540`), not the
      episode entry. R5 drives the episode through the PosedActor path that starts there.
    - The freeze fault's write is at `recurrent_pool.py:1108` (`:1107` reads q).
    - `:673`'s `.astype(np.int64)` is PLANNED, not present (today: `np.sum(np.stack(self._kt._acc), axis=0)`).
  - n2: the guard sums S_u in int64 (`np.add.at` into an int64 buffer over `np.abs(delivered)` as int64), so it can
    see an int32 overflow.
  - n3: E5's key-selection rule. In the passing b* run, take the pre with the highest spike count (ties to the lowest
    pre index), then its lowest delay with at least one out-edge whose post is not refractory at that pre's first
    spike.
    - Under the primary plan (no exponent), E5's "bad scale" is a planted delivery `q << 1` on that group.
    - The red must fire, else the criterion is deleted. At b = 16 this means the delivered weights double.
  - n4 (P4b): a migration or a startup refusal is preferred over a census. Under the primary plan, W is unchanged, so
    `_live_edges` and every journaled `params` crc is byte-identical: no migration and no census.
    - Only if b* = 8 lands: a startup refusal. `rebuild_joined_pool` refuses a legacy row without a `quant` tag, with
      a named message, BEFORE any apply. A migration is a separate reviewed PREREG.
    - Q1 is CLOSED that way.
  - n5: the 4 robustness seeds (12-15) are ARBITRARY. They are consecutive after the bench's 11, and their count is
    set by the LIGHT budget. They are disclosed as such and carry no inferential weight.
  - n6: h01 has no parity arm. It would block only if b* = 8: then an h01 E2-analogue (population(), the gate's
    drive_train, TickTrace compare vs the int64 oracle) is added by amendment before landing.
  - n7: the freeze fault `q[0] + 1` must not wrap.
    - At int16 it wraps only at 32767, which is unreachable for |w| <= 1, so it is checked with an assert in the
      fault.
    - On the int8 measurement arm the fault writes `q[0] - 1` when `q[0] == 127`. The test at
      `tests/test_recurrent_pool.py:1257-1258` keeps reading a unit delta.
  - n8: `tests/test_recurrent_pool.py:1264` `_PlantedTrainer` writes +2^-8, which is W = 16 at F = 12.
    - It is lossless at int16.
    - On the int8 arm it reds at e_g >= 5, where 16 rounds to 0 or to 32. That is expected and listed: it is the
      int8 arm's own sub-LSB loss, and it is reported, not suppressed.
  - n9: section 6's test list adds T10 (the R6: flag OFF raises `TraceRefused`), T11 (E7 P-invariance + its planted
    red), T12 (E1s spread group) and T13 (E3 whole-table bytes, live pool + singleton table).
  - n10: correction. "uniform ±1 gives e_g = 6" should read: e_g = 6 at b = 8 iff max |w| in the group > 0.992
    (127.5 x 2^5 / 2^12). Below that, e_g <= 5.
- **Open after A3:** Q2 (the group) is answered by B1. Q4 (post narrowing) and Q6 (the int32 accumulator) remain.
  Q9 is with D11. Q3 (re-measure host) remains. D6 freezes after D11's A3 and g5-reviewer-3 GO.
## A4. Amendment 2026-11-06 17:27 CT (D11 A3 is settled; append-only, before any D6 data)
Source: `D:\AI-project\lanes\tickets\D11-RECFLAG\PREREG.md` section A3 (from its line 421; file sha256 prefix
06EF6952D1DF, verified). This REPLACES A3's "Trace use, written to survive either D11 A3 fix (PENDING ...)" bullet
in full. A1.a's install, compare and refusal rules stand where not contradicted here.

- **A4.a (the settled trace contract, as D6 uses it).**
  - **The install point** for every pool arm is `pool._kt.state.observer = tr`, with `tr = TickTrace()`, installed
    ONCE before the first percept. `_start` carries a state-installed recorder across `reset_carriers` and
    `apply_join` (D11 A3 B2). So D6 does NOT re-install per lifetime, and does not concatenate per-lifetime traces.
    A3's per-lifetime scheme is WITHDRAWN.
  - **Contiguity.** `TickTrace` numbers its own calls (`self._n`, D11 A3 B1), so a multi-percept run is one
    contiguous record. `expect_ticks` = the pre-computed total step count of the run, across every rebuild.
    `compare`'s empty / partial / non-contiguous refusals apply unchanged.
  - **No deepcopy on a recorded arm.** `__deepcopy__` REFUSES while a state recorder is installed (D11 A3). D6 never
    deep-copies a recorded pool. Any arm that needs a copy (the int64 oracle twin) is built FRESH from `make_pool`
    with the same arguments, never copied.
  - **Mixing is refused (D11 A3).** A state recorder plus a pool callback on one pool refuses. `_record`
    (`recurrent_pool.py:1116-1124`) installs a POOL callback (`pool.observer = observe`). So no D6 arm runs `_record`
    on a pool that carries a TickTrace. This changes how A3.B6's binding E2 is computed:
    - (i) per-tick fired rows: `TickTrace.compare(a, b, expect_ticks=N)` on the D6 pool and the int64 oracle pool,
      each installed at `pool._kt.state.observer`. This is BINDING.
    - (ii) the state chain, computed WITHOUT an observer. Driving the percepts through `pool.percept(x)`, after each
      percept: `linked = zlib.crc32(pool.fingerprint().to_bytes(4, "little"), linked)`. This is `_record`'s own
      formula at `:1127-1129`, cited and not re-derived. At the end, `pool.fingerprint()`. Both are BINDING:
      D6 == oracle. `fingerprint()` is a read, not a hook.
    - `_record`'s `activity_crc` and `phi_crc` are DESCRIPTIVE only. They are taken on a SEPARATE fresh pool pair
      with no TickTrace installed, so there is no mixing.
  - **On exit**, `pool._kt.state.observer = None` in `finally:`. A4.a's arms install one recorder per pool and never a
    second (P2; D11 A3: "the second install refuses").
- **A4.b (tests affected).**
  - T2 (E2) and T7 (T-invariance) are written against A4.a.
  - T10 (D6's R6): the E2 check with the flag OFF (no TickTrace installed) must raise `TraceRefused` before any byte
    is compared.
  - New T14: installing a TickTrace on a pool, then calling `_record` on it, must raise D11's mixing refusal. This
    proves D6's arms cannot silently double-hook.
  - E1, E1s, E5 and E7's kernel arms are bare KernelTicks. They install on `state.observer` directly, as A1.a says.
    The FP64 oracle-row loading stays Q9 (with D11).
- **Status.** No "pending D11" text remains in force. Open: Q3, Q4, Q6, and Q9 (D11). D6 freezes on g5-reviewer-3
  GO.
## A5. Amendment 2026-11-06 18:20 CT (answers g5-reviewer-3 #8676 N1-N2 on sha b8fcddd612d6, enforcer C2 #8656 and D-367; append-only, before any D6 data)
Re-read for this amendment at 2f5a9c22:
- `kernel_tick.py:392-405` (self-check: weight 2.0 at frac_bits 16);
- `tests/test_kernel_tick.py:19` (FRAC = 16) and `:20-32` (`_drive`, `_build`);
- `tests/test_recurrent_pool.py:109-112` (LSM_W), `:698`, `:726`, `:777` (frac_bits 16), `:1112-1115`, `:1163-1172`;
- `recurrent_pool.py:76-78` (WINDOW 256, S_SETTLE 64, FORMS), `:115`, `:117-119`, `:458-470` (percept_drive),
  `:1161-1165` (`_FloatTwin` scaling), `:1206-1215` (`check_r_b3`, forms default `("carried", "settled")`), `:1249`;
- `instruments/pool_selection.py:759`;
- `gates/determinism_gate.py:55-59`, `:77-97`, `:184-207`, `:258`;
- `gates/replay_gate.py:179-185`, `:188-200` (`_build` at F = 12, normal(0.4, 0.2));
- `gates/null_scale_gate.py:13-16`;
- D11 PREREG `:171-184` (golden a-g), `:400-412` (`TickTrace.from_rows`).
Where A5 conflicts with anything above, A5 wins.

- **N1 (the int16 refusal breaks callers at their own F): FIXED by DERIVING each table's storage dtype. There is no
  refusal and no clip.** This supersedes A3.B4's "REFUSES a table with any |W| > 32767".
  - **The one rule, inside the one compiler** (`compile_bundles`, after the unchanged lattice line `:124`):
    - storage dtype = the narrowest of {int16, int32, int64} that holds max |W| over the table.
    - accumulator dtype = int32 iff m * max_u S_u <= 2^31 - 1 (S_u summed in int64; m from A2.b), else int64.
  - Both are derived from the table's own data, exactly as `max_delay` is derived from the edges today (`:121`).
    Stored values are the int64 lattice values W, unchanged, so delivered values are byte-identical to the
    incumbent at EVERY width.
  - **Not a second compiler (P2).** It is one function, one lattice, one delivery line
    (`q.astype(acc.dtype)` then `np.add.at`), with no flag and no branch per caller. The dtype is a property of the
    table, never a mode.
  - **Every caller at its own F, re-derived (arithmetic, not run):**

    | Site | F | max \|w\| | max \|W\| | Gets | Why it survives |
    |---|---|---|---|---|---|
    | Live lsm pool (`make_pool` at binding F, w = 1.0) | 12 | <= 1 | <= 4096 | int16, acc int32 | the D6 memory claim lives here |
    | h01 `population()` (shares, sum of \|w\| = 1 per post) | 12 | <= 1 | <= 4096 | int16, int32 | |
    | `replay_gate._build` (normal(0.4, 0.2), 384 edges) | 12 | about 1.3 | about 5.3e3 | int16, int32 | |
    | determinism bench (normal(0.35, 0.25)) at binding 12 | 12 | about 1.15 | about 4.7e3 | int16, int32 | |
    | `kernel_tick.py:395-403` self-check (w 2.0) | 16 | 2.0 | 131,072 | int32, acc int32 | the self-check stays green (N1a) |
    | `tests/test_kernel_tick.py` FRAC = 16 (`:99` w 2.0, `_drive` 2.0) | 16 | 2.0 | 131,072 | int32 | |
    | `determinism_gate.measure_frac_bits` sweep 4..24 (`:184`) | <= 24 | about 1.15 | about 1.9e7 at F = 24 | int16 / int32 by F | `--measure` runs to completion and still reproduces 12 (N1b) |
    | `binding_frac_bits(default=16)` wiring check (`:258`) | 16 | about 1.15 | about 7.5e4 | int32 | |
    | `tests/test_recurrent_pool.py:698`, `:726` (LSM_W up to 1.0) | 16 | 1.0 | 65,536 | int32 | N1c |
    | `tests/test_recurrent_pool.py:777` (`make_pool` frac_bits 16, uniform(-1, 1)) | 16 | <= 1 | <= 65,536 | int32 | |
    | `_FloatTwin` (`:1161-1165`: column 0 x 2^12) through `KernelLsmPool._compile` | 12 | about 2^12 | about 2^24 | int32, acc int32 | the twin's own `step` sums raw float32 and never reads the table (`:1173-1185`), so the compile only has to succeed, and does (N1d) |
    | `check_r_b3_hosted_red` (`:1249`), `pool_selection.py:759`, `tests/test_recurrent_pool.py:1114` | via the `_FloatTwin` row | | | | unchanged behaviour |
    | `tests/test_recurrent_pool.py:1163-1172` hand twin (w <= 0.5 x 2^12) | binding | | about 8.4e6 | int32 | |

  - **Reader list (section 3) extended.** The F = 16 tests, the self-check, the measure sweep and `_FloatTwin` are added
    as compile callers. None needs a source edit. Their tables simply get int32.
  - **Known positive for the width count (non-blocking item):** the count reported for E3/R5 is "storage dtype per
    live table". Its known positive is the `kernel_tick.py:395-403` self-check table, which must report int32. If it
    reports int16, the detector is blind and E3 is VOID.
  - **A3.B4's ">32767 count" is withdrawn** (always 0 on a compiled table, as the reviewer noted). It is replaced by
    the dtype report above.
- **N2 (the B3 mechanism had no home): TAKEN as the reviewer's simplest honest option.** b = 8 is ONE POINT of a
  measured width sweep, as frac_bits 8 and 10 already are. It is a measurement, not a method.
  - **Superseded:** A3.B3 in full (the scale-retest EXEMPT, the NULL-RECORD, the 2,560-unit re-test) and section 0
    rung 2's "removed". Nothing is deleted, and no EXEMPT row or NULL-RECORD is written.
  - **How the b = 8 point is measured without a second compiler or a live knob.**
    - The measure arm is a pure WEIGHT TRANSFORM before the one compiler: `determinism_gate._coarsen_lattice(w, pre,
      delay, F, b)`. It is measure/test-side only, with no delivery path and no storage. It returns float weights
      w' = (round_half_even(W / 2^e) << e) / 2^F, using A3.B1's (pre, delay) groups and 1c's exponent rule.
    - w' is dyadic at F, so `rint(w' * 2^F)` recovers the coarsened lattice exactly.
    - Arms are then built through the ordinary paths: `Synapses(...)` for the bench, and for E2
      `KernelLsmPool(base.pre, w', base.config, form, base.w_in, window=..., frac_bits=F, p_parts=P)`, the same
      construction as `_float_twin` (`:1189-1194`), with no new option.
  - The sweep's outcome per b is recorded beside `sweep_train_equals_fp64` in `tools/determinism_baseline.json` as
    `sweep_width_equals_fp64`, a measurement record (Q3 still governs re-running `--measure`).
  - **If b = 8 passed B2's whole set (not predicted),** landing int8 STORAGE (a shift on delivery) is a NEW PREREG.
    D6 ships rung 1 only.
  - **The re-test question dissolves.** No method was nulled; the sweep names its scale in its record (bench 96
    units / 40 ticks; pool 256 units).
- **Non-blocking items, folded in.**
  - **E7's planted red is pinned:** at b = 8, on E1s, at P = 8.
    - The planted transform groups by (pre, part, delay). E1s's 16 posts split across the 8 partitions, and the
      w = 7.0 edge sits in one of them, so the other partitions get smaller exponents. The delivered lattice then
      differs between P = 1 and P = 8.
    - This is asserted by construction before E7 runs. If it does not differ, E7's red is unreachable and E7 is
      deleted.
    - E7's green runs at b = 8 and b = 16 on E1s and the lsm pool.
  - **`check_r_b3` is called with `forms=FORMS`** (`:78`, all four), not its default `("carried", "settled")` at
    `:1213`.
  - **E3's in-process incumbent** is the test-side builder `_incumbent_bytes(syn)`. It re-stores each bundle's q as
    `astype(np.int64)` and its acc as int64 on a copy, and measures tracemalloc in the same process before the D6
    table (`gc.collect()` between). It is test-only, with no delivery and no tick.
  - **Q9 CLOSED:** D11 A2's `TickTrace.from_rows(rows)` over (ordinal, bytes) is adopted for the FP64 reference. The
    A1.a stand-in is WITHDRAWN.
  - **E2 `expect_ticks`, pinned numerically.** Run: lsm config, DEV_SEED, `cycled_fixture(32)`, `window=4`,
    `s_settle=S_SETTLE` (64), T_in = 8. From `percept_drive` (`:458-470`):
    - carried: 32 x 8 = **256**
    - reset: 32 x 8 = **256** (a reset adds no tick)
    - settled: 4 x 8 + 28 x (64 + 8) = **2,048**
    - front_end (FORMS): its own count is read from `percept_drive` for that form in phase 2 and amended BEFORE data.
      It is otherwise excluded.
  - **D11 golden (f) (`replay_gate.capture` bytes): NOT re-baselined.** `capture` (`replay_gate.py:72`) serialises
    each acc as `astype(np.int64)`, and `restore` (`:157`) casts back with an int32 range check (T9). So the
    snapshot bytes stay byte-identical. Goldens (a), (b), (c), (d), (e) and (g) are byte-identical under rung 1 by
    construction (unchanged lattice values). D6's gate runs D11's `tests/test_kernel_recflag_golden.py` as written.
  - **P4b:** under rung 1 there is no live-lake risk. Stored values are the unchanged lattice W, so `_live_edges`,
    `params_fingerprint` and every journaled `params` crc are byte-identical. No migration, refusal or census is
    needed. (A3 n4's b = 8 startup refusal is moot: D6 never lands int8.)
- **C2 (enforcer #8656: TickTrace is the ONE per-tick train recorder and comparator).** D6 adds NO train collector.
  The existing ones are settled as follows.

  | Existing comparison | D6's relation |
  |---|---|
  | `determinism_gate._run_kernel`'s `blobs` list (`:92-97`), read by `thread_sweep` and `measure_frac_bits` | **REUSED AND REDUCED.** D6 commit 1 replaces the `blobs` list with a `TickTrace` installed on that state's `observer`. `_run_kernel` returns `b"".join(row[1] for row in tr.rows)`, so both callers' comparators and `--assert` output are byte-equal (asserted). One ad-hoc collector is retired. |
  | `determinism_gate._run_fp64_reference` (`:100-132`), the independent by_pre trains | **A DIFFERENT JOB:** the independent oracle, not a kernel recorder. It keeps its own loop by design (it must share no kernel code). Its per-tick rows enter comparison only through `TickTrace.from_rows`. |
  | `replay_gate.capture` (`:65-98`) | **A DIFFERENT JOB:** a state snapshot (rng positions, arrays, acc, rings), not a train. It is unchanged except the int64 acc serialisation above. |
  | `replay_gate`'s continuation trains (`:179-185` `blobs`) | **NOT D6's to change.** It is the replay gate's own tail comparison, untouched by D6. It is named here as a C2 migration candidate for the C2 owner. D6 neither reuses nor duplicates it. |
  | `tests/test_kernel_tick.py`'s inline joins (`:65-66`) and index asserts (`:41-44`, `:77-87`) | **Existing tests, untouched.** D6's NEW kernel tests (T1, T4, T7, T10-T13) use `TickTrace` only. |
  | `recurrent_pool._record` (`:1116-1136`) | **A DIFFERENT JOB:** the G1(c) R-b3 crc instrument, through the pool callback. D6 reuses its state-chain FORMULA (A4.a ii) without installing it, and never runs it on a TickTrace-recorded pool (D11's mixing refusal; T14). |

- **D-367 (stack order).** The kernel chain is now D11 -> D4 -> D6 -> D5-PRE -> D5, with D1 parked. This supersedes
  section 1h's order and its D1 note. D6 rebases on D4's head. D5-PRE and D5 consume `Synapses.delivered(key)`, the
  `(posts, q)` bundle plus D5's `eid`, the derived accumulator dtype and the m-parameterised bound (A2.b). Under
  N1's rule, D5's m = 2 can promote the accumulator to int64 on a table where 2 * S_u > 2^31 - 1, rather than
  refuse. That is the same derived rule, and D5 is told.
- **Commits in D6 (one change each):**
  1. `_run_kernel` -> TickTrace (C2; no behaviour change).
  2. Derived storage/accumulator dtype + `delivered()` + the readers (rung 1).
  3. The width sweep in `--measure` (the measurement arm `_coarsen_lattice`).
  4. Optional, Q4: int32 post indices.
- **Open after A5:** Q3 (re-measure host), Q4 (post narrowing). Q6 is answered by N1's derived accumulator. Q9 is
  closed. D6 freezes on g5-reviewer-3 GO.
## A6. Amendment 2026-11-06 19:50 CT (answers kernel-enforcer g5-reviewer CHALLENGE #8774 B1-B3 + notes a-d on sha dd7ec3822372; append-only, before any D6 data)
Every cited line was re-read for this amendment: this file at dd7ec3822372, and the worktree at 2f5a9c22
(`recurrent_pool.py:670-680`, `:695-700`, `:828-836`; `replay_gate.py:150-160`; `kernel_tick.py:202`, `:223-227`,
`:268-279`). Where A6 conflicts with anything above, A6 wins.

### B1. Every carried write into `_acc` is range-checked against the DERIVED dtype, and REFUSES
- **The census of writes into `_acc` at 2f5a9c22** (`git grep -nE '(kt|_kt|self)\._acc\b|\._acc\['`):
  | Site | Write | Can exceed the derived dtype? |
  |---|---|---|
  | `kernel_tick.py:202` | allocation (zeros) | no; becomes `np.zeros(n, dtype=acc_dtype)` |
  | `kernel_tick.py:227` | drain `= 0` | no |
  | `kernel_tick.py` delivery `np.add.at(acc, posts, q)` | per-tick sum | no; bounded by A5 N1's `m x max S_u` rule |
  | `recurrent_pool.py:679`, `:699` | `= 0` (setter clear, `reset_carriers`) | no |
  | **`recurrent_pool.py:680`** | the `acc` SETTER: `_acc[part][members] = value[members]`, value int64 | **YES** (numpy casts int64 -> int32 silently, wraps) |
  | **`recurrent_pool.py:834`** | the JOIN carry: `_acc[part][:] = grow_vector(old_kt._acc[part].tolist(), n + 1)` | **YES** (a join recompile may derive int32 while carried values are live) |
  | **`replay_gate.py:157`** | restore: `kt._acc[p][:] = acc[p]` | **YES** |
  The three carry paths are the complete set; zero-writes cannot overflow.
- **The one rule:** a single function `kernel_tick.store_acc(dst, values)` (the ONE write path for a carried
  accumulator; not a second mechanism per site). It computes `lo, hi = np.iinfo(dst.dtype).min/max` over the int64
  values and raises `AccRangeRefused(ValueError)` naming the site, the dtype and the offending max |value| when any
  value is outside `[lo, hi]`; otherwise it assigns. It never clips and never wraps. All three paths call it:
  the setter (`:680`), the join carry (`:834`) and restore (`:157`; restore wraps it as `SnapshotRefused`).
- **Lesion recompiles** reach `_acc` only through `_start` + the join carry or the setter, so they are covered by
  the same three calls. If the build finds any other carry write, it is routed through `store_acc` and listed in
  the commit body.

### B2. Restore is checked against the kernel's derived dtype, not int32
- SUPERSEDES section 1d `:112-114`, A5 `:842`, and T9 `:388`: restore casts to, and range-checks against, the
  RESTORING kernel's derived accumulator dtype (`kt._acc[p].dtype`), through `store_acc`.
  - A valid int64-derived snapshot restores into an int64-derived kernel exactly.
  - A value outside int32 restoring into an int32-derived kernel raises `SnapshotRefused` (never wraps).
- `capture` still serialises `astype(np.int64)` (A5), so snapshot bytes and D11 golden (f) are unchanged.
- **T9 (restated):** restore refuses a value outside the restoring kernel's derived dtype; an int64-derived
  snapshot holding 2^31 restores into an int64-derived kernel byte-exactly.

### B3. E4 re-pinned, and a reachable red on each carry path
- SUPERSEDES E4 `:310` and T3 `:382` ("S_u = 2^31 must be REFUSED"), which A5 N1 made undefined:
  - **E4 (derivation pins):** a constructed table with one post's `m x S_u = 2^31` derives an **int64**
    accumulator; at `m x S_u = 2^31 - 1` it derives **int32**. Both compile; neither refuses. T3 asserts both
    dtypes. Its red: the derivation hard-coded to int32 fails the 2^31 case.
- **E4b (NEW, binding red, one per path):** an accumulator holding `2^31` (int64) carried into an int32-derived
  kernel must RAISE on each of the three paths:
  1. setter: `pool.acc = v` with `v[u] = 2^31` on an int32-derived pool -> `AccRangeRefused`;
  2. join carry: a pre-join pool whose `_acc` holds 2^31 (int64-derived) joined into a post-join table that derives
     int32 -> `AccRangeRefused`, and the pool is left un-joined (the check runs before any state is replaced);
  3. restore: an int64 snapshot with an acc entry 2^31 restored into an int32-derived kernel -> `SnapshotRefused`.
  - **Positive control (the red can fire):** with `store_acc` replaced by plain assignment (the 2f5a9c22 body),
    each of the three raises NOTHING and the stored value reads back as `-2^31` (wrapped). Run first; if any of
    the three does not wrap, that case's red is VOID and its construction is fixed before data.
  - **Non-method control:** the same three writes with a value `2^31 - 1` succeed and read back exactly.
  - New tests T15 (setter), T16 (join carry), T17 (restore), in `tests/test_kernel_tick.py`, red before the change.

### Notes (a)-(d)
- **(a) Title / section 1d disclosure:** D6 ships rung 1 only: a storage width derived per table
  (int16/int32/int64) and an accumulator derived int32/int64. It does NOT land int8 weights. The title's "int8 ...
  int32 accumulation" names the design study's idea, not what D6 commits.
- **(b) Accumulator charge:** E3 measures the Synapses table only. E3 now ALSO reports accumulator bytes
  (`n x P x itemsize`, per table, before and after) as a separate line. The accumulator narrowing is disclosed as
  **uncredited**: no memory claim of D6 rests on it.
- **(c) R5 wording:** "delivery shift line" and `storage_bits` in R5 are stale under A5. R5 reads: the lattice line
  `:124` and the delivery line (`q.astype(acc.dtype)` then `np.add.at`) are the only delivery code; the storage
  dtype is derived per table.
- **(d) D11 pairing:** D6 commit 1 (`determinism_gate._run_kernel` -> TickTrace) is D11's SECOND consumer, after
  D4 Phase A (D-376, ARC7-MERGE-ORDER.md section 7).

### Commits (restated)
2. now also carries `store_acc` + `AccRangeRefused` and the three call sites, with T3 (re-pinned) and T15-T17.
No other commit changes.
## A7. Amendment 2026-11-07 11:02 CST (E4b positive control, join path; append-only, before any counted D6 endpoint)
Source: the first run of the E4b positive controls that A6.B3 orders run first. It ran on the uncommitted commit-2
tree in `lanes\b1-d6-int8-1106` (base b8a28209), numpy 2 on CPython 3.14t. Only the positive-control arm of T16 was
read. No endpoint has been counted, and nothing else in A6 changes.

- **What A6.B3 predicted:** with `store_acc` replaced by the 641fc38b body, all three carry paths wrap 2^31 to
  -2^31 silently.
- **What the control showed:**
  - **Setter (T15):** WRAPS, as predicted. The old body assigns an int64 ndarray.
  - **Restore (T17):** WRAPS, as predicted. The old body assigns an int64 ndarray.
  - **Join carry (T16):** does NOT wrap. The old body assigns `grow_vector(old_kt._acc[part].tolist(), n + 1)`,
    which is a Python list, into an int32 array. numpy 2 raises `OverflowError: Python int too large to convert to
    C long`. That happens AFTER `apply_join` has replaced `pre`, `w`, `n`, `_signs` and `_syn` and has run
    `_start()`. So the pool is left HALF-JOINED: `n` is the new count, but the accumulator carry is not done.
- **Ruling (A6.B3's own clause):** the wrap premise does not hold on the join path, so that red, as written, is
  VOID. Its construction is fixed here, before data. The defect the one rule removes on this path is a crash after
  state replacement, not a silent wrap.
- **T16, re-pinned:**
  - **(i) Binding red, unchanged:** a pre-join kernel holding 2^31 (int64), joined into an int32-derived table,
    raises `AccRangeRefused`. `n`, the KernelTick object and `fingerprint()` are all unchanged.
  - **(ii) Positive control, re-pinned:**
    - With the 641fc38b body, the same join raises an error that is NOT `AccRangeRefused` (it is `OverflowError`).
    - It leaves the pool half-joined: `pool.n == n + 1`, and the KernelTick object is a new one.
    - So the old path had a reachable failure that the new check-before-replace removes.
    - If the old body ever completed the join, or left the pool un-joined, this control would be VOID.
  - **(iii) Non-method control, unchanged:** 2^31 - 1 joins and reads back exactly.
- T15 and T17 stand exactly as written in A6.B3.

## Default-path restatement (1a), 2026-12-10
Append-only; format of the 2026-12-10 1a split. Read on origin/main 6380fd80.
1. Original claim: 1a above: at width b*, the compiled table delivers byte-identical trains vs FP64 (contract bench) and vs the int64 incumbent (live pool), weight bytes per edge fall, determinism holds. Measured: e2_out/e3.json "live lsm pool (N 256, k 32)": capacity_claim MET, 29.88 vs 35.86 B/edge (ratio 0.833), storage int16, acc int32; singleton "NOT lower: credit restricted". Built: commits 1-2 (rung 1) on claude/b1-d6-int8-1106 1bcdea83 and claude/arc7-d6-r2-1107 3eaeb1d2, NOT on main. Path: the posed/live-fixture pool and the contract bench, not the brain's default tick.
2. Default reach today: REACHES the code the row changes: Brain.tick (brain.py:4159) -> _wake_tick (:2728) -> _drive_reservoir (:2771, def :2846) -> reservoir.percept (recurrent_pool.py:565) -> percept_drive (:593) -> KernelLsmPool.step (:825) -> KernelTick.tick (kernel_tick.py:282) -> _propagate (:206); the pool is make_reservoir (brain.py:129) = make_pool("lsm", PD_POOL_CONFIG = carried_state_campaign.TUNED {k 8, w 0.25, lambda 0.9, g 4, T_in 1}, "carried", window 0). The compiled table (compile_bundles, kernel_tick.py) is the one every default wake tick delivers through, so the change would act on the default tick. BUT the measured pool (k 32) is not the default pool (TUNED k 8): bytes per edge depend on bundle fan-out, so E3's ratio does not carry to the default pool by construction.
3. KP1 on main: OWED. The counted KP1 ran on e0958ec3 (pre-merge tip, not an ancestor of main). Re-count: `d14_reach.py` (sha12 eecec49b8c31, on Luan's PC under lanes/tickets/D14-RESERVOIR-DEFAULT, not in git) on a clean worktree of origin/main 6380fd80, `make_brain(seed=0)` on a throwaway NORD_HOME, 800 ticks, the frozen REACH-PROBE-PLAN rules (`TI == KT - 1`, `KT - 1 == 8 x P`). Seed 0 is KP1's own frozen seed (structural count), so no board block is claimed. The driver's head-moved rule VOIDs a run off its pinned tree, so a dated D14 A-section re-pins it to main first. Runs on Luan's PC through HEAVY-RUN.lock. F32 (posed reads a reset fork of the pool) is on PR 30, not on main; the re-count is of main as is. Add for D6: E3's byte count on `make_reservoir(0)` (k 8), plus byte-identical trains vs int64 over the KP1 800 ticks, both on the rebased build, same machine.
4. Status on the default path: NOT CARRIED (measured on a k 32 pool; the default k 8 pool is unmeasured; the row is not on main).
5. P8: none on this path (A5 superseded the A3.B3 NULL-RECORD; nothing deleted, no EXEMPT row).

### C+D fold, 2026-12-10 (append-only; supersedes the wording above where it differs)
- Line 3 (C+D): the dated D14 A-section that re-pins d14_reach.py commits the driver's bytes with their full sha256 beside the re-pin, since the driver is not in git.
- Line 2 term (D, all six rows): read "REACHES (structurally; row not landed)".
- Line 3 byte-identity (D): D6 trains are compared against main's own int64 trains over the KP1 800 ticks, same session, same machine, never a pre-recorded trace.
- Line 3 width (C): E3 bytes are re-read at the default pool width in force when D6 lands (N 2,048 at k 8 if widening moves the default), not only at N 256.

### KP1 on main, 2026-12-14 (append-only; supersedes line 3 above)
3. KP1 on main: CARRIED (kernel-reach clause), 25db1218. One counted run of driver v4.1 (d14_reach.py sha256 6ec7f0a66128...) on a clean worktree of main 6380fd80, make_brain(seed=0), 800 ticks: PASS, KT 394, TI 393, P 393 (KT - 1 == TI == 1 x P, T_in 1 on the TUNED pool), A 5211, B 1, no feed or drive refused, observe() width 64, same pool at the end; pre-data D14/A-REPIN-MAIN-1210.md (C+D confirmed), result D14/KP1-MAIN-RESULT-1214.md on branch claude/d14-repin-1210 (C+D signed). It carries the kernel-reach clause only: any "grower/learner reads the reservoir" claim stays NOT MEASURED, and the D14 d + 256 grower-feed clause is NOT ON MAIN. Line 4 is unchanged. The D6 additions to line 3 (E3 byte count on `make_reservoir(0)`, byte-identical trains vs main's int64 trains over the KP1 800 ticks, same session and machine) stay OWED; they need the rebased D6 build.
