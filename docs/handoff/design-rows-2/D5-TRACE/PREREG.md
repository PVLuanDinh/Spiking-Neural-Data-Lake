# D5 PREREG v1: multi-timescale decaying Hebbian trace on the reservoir's recurrent synapses

Row D5 (D-352, ARC7), owner lane g5-builder-1 (kernel group), worktree `lanes\b1-d5-trace-1106`
(branch `claude/b1-d5-trace-1106`, off int3 `2f5a9c22`). Written 2026-11-06, PHASE 1: before any code or data.
Nothing here has been run. STATUS: DRAFT for g5-reviewer GO + g5-reviewer-2 (enforcer) AGREE; frozen by sha before
ANY D5 data (D-239). Line numbers are cited at `2f5a9c22`. They shift once D11, D1, D4 and D6 land under this row,
and the build re-cites them on the rebased head before the first edit.

Bindings cited: D-352 (the row), D-353 (engine part served), D-354 + D11 PREREG A1.I (the one recording flag and
its consumer interface), D6 PREREG sections 1d/1e/"What D5 sees" (int16 per-bundle exponent storage, int32
accumulation, the requant build condition).

**Disclosure (P8 item 4):** during orientation, one shell call ran `python -` on an EMPTY here-doc (a slip while
reading `tools/determinism_baseline.json`). It executed no statement and read or wrote nothing. No other python
ran. Every number below is read from source or files, or is a formula still to be fed by data.

## 0. Engine part served (D-353, P4d)

1. **Engine part:** the LIQUID RESERVOIR's long memory: the reservoir state that carries a cue across turns until
   the readout reads it. This row is in the kernel group, which serves the engine's tick for brain + reservoir.
   D5 changes only the reservoir's recurrent synapse class. The live site is the engine's posed-problem reader:
   `Brain.bind_part_d_reader` / `learn_part_d_episode` / `read_part_d_episode` (engine/brain.py:5716-5745) ->
   `_g9_apply_source` (:5612) -> `readout/posed_problem.py` `PosedActor` (:62-90: `cells._Drive`, `cells._learner`)
   -> `instruments/g5_readout_cells.py::pd_pool` (:702-721) -> `recurrent_pool.make_pool` -> `KernelLsmPool`
   (recurrent_pool.py:554) -> `KernelTick` (kernel_tick.py:179). Config: `PD_POOL_CONFIG = TUNED`
   = {k 8, w 0.25, lambda 0.9, g 4, T_in 1} (carried_state_campaign.py:110).
2. **What the engine does better if D5 succeeds:** today the reservoir's only memory across turns is the membrane
   leak, ONE shared scalar `KernelTick.decay` (= config lambda 0.9, so tau about 9.5 ticks; T_in = 1 tick per
   percept, and the ticks per TURN are measured in step 0a, not assumed). A state cell (delayed_cue S1C0: the label is the CUE, and the probe text carries no cue,
   delayed_cue.py docstring) is solvable only while the cue survives the filler turns. With a slow synaptic trace,
   the reservoir should hold the cue across longer gaps. A reservoir that holds the cue means the problem is
   solved without growing units for it (P4d: grow only while the solved predicate fails).
3. **Engine-level measurement:** S1C0 label accuracy, plus `taught_problems.solved` (every probe right,
   taught_problems.py:186), read through the engine's OWN reader objects (`g5_part_d_cells._Drive` + `_learner`,
   the exact classes `PosedActor` constructs), in the "carry" mode, on S1C0 episodes with D filler turns
   (section 4). One Brain-level confirmation (section 4.8) proves the instrument path is the Brain path. A gain on
   an isolated memory-capacity benchmark alone does NOT qualify and is not claimed.

## 0b. Raising-ambition self-apply (SNDL hook)

- **Axis:** DEPTH of the proof. The mechanism is cheap; what is load-bearing is whether it beats the trivial
  alternative (a slower leak).
- **Ladder:**
  1. a single-timescale trace, judged on a kernel-level delayed-recall curve only;
  2. **PICKED:** a multi-timescale INTEGER trace with a derived spread, judged on the engine's own delayed-cue
     reader path. It must beat the strongest non-method controls: the best slower membrane decay from the trace's
     own timescale set, plus a heterogeneous membrane-decay spread if D4 has landed. Per-item attribution and a
     sequential design are included.
  3. fast-to-slow consolidation: sleep folds the trace into the slow weights (a Benna-Fusi-like transfer).
- **Rung 3 is ruled out** by the reservoir's registered freeze contract. `_Pool.frozen()` (recurrent_pool.py:409-414)
  holds the parameters, and `params_fingerprint` includes the live edges (:710-714), equal to their boundary
  fingerprint. A weight-folding rule breaks that contract. P2 also gives consolidation to an existing owner
  (`plasticity_rule_stack` / `benna_fusi`). Rung 3 needs its own PREREG and an owner ruling on the freeze.
- **Outside judge:** the matched slower-membrane control (it can win, and then D5 is deleted), the label-permutation
  red, the D11 TickTrace parity, and g5-reviewer.

## 1. The claim and exactly what changes

### 1a. Claim
At a long delay D_long (fixed by step 0, section 4.2), S1C0 accuracy with the trace beats BOTH the trace-neutered
pool AND the best slower-membrane control, by at least delta = 0.125. That delta is one probe of S1C0's eight, the
endpoint's own resolution. At D = 1 the trace costs no more than delta (the harm bound). Credited only at the
measured scale.

### 1b. The trace, in integer arithmetic (deterministic by mechanism)
- **Synapse class:** the reservoir's recurrent edges only, i.e. `KernelLsmPool._edges` (recurrent_pool.py:605-613):
  post = unit i repeated k times, delay 1. Edge id e = i*k + slot, the ravel order, which a join keeps stable for
  rows < n. Out of scope: W_in drive, h01_ingest's KernelTick (h01_ingest.py:1482), and the gates' and bench
  kernels. They construct KernelTick without a trace spec.
- **State per edge:** f_e >= 0, int32, in F-lattice units at G extra fractional bits (the delivered unit is
  2^-(frac_bits+G)). frac_bits = 12 (tools/determinism_baseline.json). Plus one bool mask per unit: `s_prev`, the
  previous tick's fired set.
- **Timescale class** of edge e = class of its POST unit, c(i) = i mod M. This is a static rule like the partition
  rule `i % P` (kernel_tick.py:198), and grown units join by the same rule.
- **Per tick, inside `_propagate(p)`** after `fired` is computed (kernel_tick.py:231-234), for the edges whose post is
  in partition p (single writer: each edge's post belongs to exactly one partition):
  1. decay: `f -= where(f > 0, max(1, f >> b_c), 0)`. Here lambda_c = 1 - 2^-b_c and tau_c is about 2^b_c ticks.
     The `max(1, .)` makes f reach exactly 0 in finite time. A plain `f >> b` would leave a residual below 2^b
     forever.
  2. Hebbian potentiation: `f += inc_e * (s_prev[pre_e] & fired_now[post_e])`, with
     inc_e = (|W_e| << G) >> b_c(e). This is causal pre(t-1) x post(t), matching the delay-1 delivery.
  3. clip: `f = min(f, |W_e| << G)`.
  Step order is fixed: decay, then potentiate, then clip. Everything is integer and order-invariant.
  `s_prev` is read-only during the phase and is written once in `tick()` after `_route` (kernel_tick.py:297).
- **Delivery:** in `_deliver_and_rotate` (kernel_tick.py:266-279) the per-edge delivered value becomes
  `W_e + sign(W_e) * (f_e >> G)`, all integer. W_e is D6's `Synapses.delivered(key)` F-lattice read (q << e_g), or
  `q` at the pre-D6 head. Dale sign is kept by construction: |effective| ranges over [|W|, 2|W|], and the sign is
  never flipped. A Dale-signed joined unit keeps its sign (C17).
- **Why these increments (P1, no free constant):** inc_e = cap_e / 2^b_c makes the trace's steady state under
  coincidence on EVERY tick equal exactly cap_e = |W_e|. So the trace can at most double an edge's efficacy, and
  the increment is the cap's own rate. The cap |W_e| is the edge's own weight, not a pick. The magnitude rule is
  applied for both weight signs: the GLA form k (x) v has no sign rule. This is disclosed; see Q4.
- **G (P1, derived at compile):** G = max(0, b_max - floor(log2(min nonzero |W_e|))), so the smallest edge's
  increment is >= 1. The sub-LSB vanishing that D6 warns about cannot happen.
- **The spread (P1, derived, not a list):** b_c for c = 0..M-1, with b_c = b_0 + c.
  - b_0 = ceil(log2(tau_m)), where tau_m = -1/ln(lambda) is the membrane's own timescale. For lambda 0.9 that is
    9.49, so b_0 = 4. The trace starts no faster than the leak it extends.
  - b_max = ceil(log2(L_long)). L_long is the MEASURED number of kernel ticks between the cue turn's last tick and
    the probe's first tick at D_long, counted from the TickTrace rows in step 0a (section 4.2). It is not assumed
    from "one turn = T_in ticks", which this PREREG has not verified from `pool_features`.
  - M = b_max - b_0 + 1 (at least 1). If b_max <= b_0, then M = 1 and b = b_0, disclosed.
  - The octave spacing is not a constant picked here. It is what one shift step means in this arithmetic:
    b + 1 doubles tau.
- **Where the spec lives:** a KernelLsmPool host option `trace_shifts` (with G computed at compile). It defaults to
  a lineage record `tools/trace_baseline.json`, which the step-0 amendment writes. This follows the `_lineage_host`
  idiom (recurrent_pool.py:530-551): "the host takes a measurement, never a pick". No record means REFUSED, as for
  frac_bits.
- **Memory cost:** 4 B per recurrent edge (int32 f) + 1 bit per unit (s_prev). At birth that is 256 x 8 = 2,048
  edges = 8 KiB. Against D6's int16 weight (2 B/edge) it is 2x the weight store. At 1M units x k 8 it is 32 MB.
  At fan-in 1000 it is 4 GB (see Q6). int16 does not fit: f <= |W| << G, |W| <= 1024 at w 0.25, G up to 8.
- **Not a gradient:** each update is a product of two local spike bits and the edge's own f. There is no error, no
  transposed weight and no loss. It feeds an ACTIVATION, the delivered charge, never a weight update. This is the
  invariant's "what the transpose feeds" test. e-prop is untouched.
- **Cost:** the decay is eager O(E_p) per partition per tick (vectorized numpy). The potentiation is restricted to
  the edges whose post fired. The tick-cost ratio, trace vs neutered at N = 256, is MEASURED and reported
  (P5 discipline). If it exceeds 1.5x, the row is still judged, the cost is flagged, and a lazy closed-form decay
  becomes a successor PREREG (Q5). There is no second decay path in this row.

### 1c. D6: own array, or writes into D6's slow weights? (answered, per the coordinator's question)
**w_fast lives in its OWN array added at delivery. It never writes into D6's stored slow weights. D6's requant rule
is therefore STRUCTURAL (no writer) and not built (D6 section 1e build condition).** The reasons:
- **P3:** the pool recompiles its table from the float master on every join and lesion (recurrent_pool.py:615-618,
  :706, :816). A fast component written into the compiled slow store would be erased at each recompile. That is
  a key-space mismatch (dormancy shape 3), and the recompile path is live.
- **The freeze contract:** `params_fingerprint` includes the live edges (:710-714) and `frozen()` holds them to the
  boundary fingerprint (:409-414). A per-tick-decaying write into the slow store breaks R-b5 freeze every tick. A
  separate carrier does not.
- **The job:** a trace must decay to zero, so "slow weight + fast part" still needs the slow part stored separately.
  Folding it in would need a second array anyway, plus a requant per tick for every potentiated edge.
- **P2:** one slow-weight mechanism survives (the float master -> compile_bundles). The trace is state, not a second
  weight store.
- **Composition with D6:** f is held at frac_bits + G. Delivery adds `sign(W)*(f >> G)` in F-lattice integers into
  D6's int32 accumulator. D6's compile-time bound S_u (D6 1d) is extended with D5's worst case: slow + fast <= 2 S_u,
  so the guard REFUSES the table if 2 * max_u S_u > 2^31 - 1. That keeps the same message family
  ("int32 accumulator bound"). Today's lsm margin is 2^17, so 2^18 is far under the limit.

### 1d. Touch points (at 2f5a9c22; stack order D11 -> D1 -> D4 -> D6 -> **D5** -> P5ROUTE v2)
- `reservoir/kernel_tick.py`
  - :91-141 `compile_bundles`: each bundle also carries its edge ids `sel` (:135-136), as D6's `(posts, q, e)` plus
    `eid`. The ONE compiler is kept (P2). The extended int32 bound goes beside D6's guard.
  - :182-203 `KernelTick.__init__`: new `trace=None` spec. It allocates `self._fast` (int32 per edge), the
    per-partition edge views (pre_e, post_e, eid, class shift), and `self._s_prev`.
  - :206-235 `_propagate`: one call `self._trace_update(p, fired)` after :234. "update" is a method_dormancy_gate
    LEARN_VERB (gates/method_dormancy_gate.py:48); its live caller is `_propagate`.
  - :254-280 `_deliver_and_rotate`: the delivered value gets the `sign(W)*(f>>G)` term.
  - :282-307 `tick`: `s_prev` is set after `_route`. `_route` (:237-245) is NOT touched, which keeps the diff off
    P5ROUTE v2.
  - With trace=None (M == 0), the trace update and the delivery term are skipped by ONE explicit `if` on M == 0.
    That is a branch, said plainly: it exists so that non-reservoir kernels (h01, the gates) pay nothing. It is not
    a second mechanism, since the M >= 1 path is the only trace. T1 proves the M == 0 bytes equal the pre-D5 tick.
- `gates/replay_gate.py` (additive, NO `SNAPSHOT_VERSION` bump). `restore` refuses any version mismatch for every
  kernel (:114-116), and `PosedActor.state_dict` persists `capture` blobs as lake-hydrated G9 carriers
  (posed_problem.py:95-106). So a global bump would refuse every existing carrier and golden (P4b).
  - :65-96 `capture` writes the keys `fast`, `s_prev` and `trace` (the spec) ONLY when the kernel has a trace.
  - :99-150 `restore` REFUSES when "kernel has a trace" != "snapshot has a trace", and when the specs differ.
  - A trace-free kernel's blob is byte-identical to today's (T5).
  - Phase 2 first greps every persisted-snapshot consumer (posed_problem, test_r2_replay_hydration,
    test_binlog_resident_replay, D11's golden) and lists them in the build record.
- `reservoir/recurrent_pool.py` (the pool half; builder-1 owns this file's pool half per D11 A1.Q3)
  - :576 `CARRIERS` += "fast", with a `fast` property and setter beside `v`/`s`/`acc` (:655-680), because
    `carriers()` reads `getattr(self, name)` (:406-407).
  - :582-601 the `trace_shifts` option.
  - :624-637 `_start` passes the spec, and `reset_carriers` therefore zeroes it.
  - :697-708 `_zero_in_flight` / `lesion` zero `fast`.
  - :770-839 `apply_join`: fast is carried by edge id; rows < n keep theirs; retargeted cells (:815) and row N
    start at 0.
  - :841-854 `fingerprint` (covered via carriers).
  - :856-889 `policy_of` adds `trace_shifts`, G, `rule`.
  - :891-910 `__deepcopy__` is covered by capture/restore.
- `gates/gradient_claim_gate.py` declared surface plus `tools/rule_census.json`: one entry for the new rule
  ("local Hebbian, no gradient").
- `plasticity/rule_composer.py`: no code change. One RuleSpec (`dw_fast = -f*2^-b + inc*pre*post`) is authored
  through `eligibility_algebra` in a test and held by `equivalence_check` (eligibility_algebra.py:306) to the
  integer kernel. The cases are restricted to f that are multiples of 2^b and >= 2^b, where `max(1, f>>b) = f*2^-b`
  exactly (disclosed).
- Harness (NOT src): `lanes\tickets\D5-TRACE\d5_drive.py`, `d5_analyze.py`, `d5_seq.py`. `d5_seq.py` imports
  `obf_spent` / `phi_inv` from `lanes\tickets\P5-route\seq_sim.py` (sha pinned at build) instead of copying them.
  The D-filler episode builder lives here, as a dev-only variant of `delayed_cue.episode_i` with FILLER repeated
  D times. No registered Problem is edited.
- **NOT touched:** the five brainstem/ files, `_route`, KernelState fields (f is per-edge, so it lives on the tick,
  like `_acc`), D6's requant, the canonical lambda grid (recurrent_pool.py:86-94), and e-prop.

### 1e. D11 recording flag (D-354; D11 PREREG A1.I, fixed)
Every parity or replay check in this row reads through the ONE hook, with no second hook (P2):
- `tr = TickTrace(); pool._kt.state.observer = tr` on each arm before the first tick (pool-hosted arms use the
  `_kt.state` form, never also the pool `observer` property);
- `TickTrace.compare(a, b, expect_ticks=N)` with this row's N;
- `TraceRefused` is the refusal. The R6 red: the same check with the flag OFF (observer None) MUST raise
  `TraceRefused` on the empty record. It is asserted in T1 and T6, so a check never "passes" on two empty records;
- `state.observer = None` is restored in a `finally` on exit.
- The trace's own state (f) is compared beside TickTrace by `np.array_equal(kt._fast, ...)`. TickTrace carries the
  fired bytes only. The compare is refused (raises) if `_fast` is absent on a trace arm.

## 2. Existence check (P2), done BEFORE proposing

- **Tree check:** `git.exe grep -i -E "w_fast|fast_weight|fast weight|hebbian_trace|synaptic_trace"` over src at
  HEAD (= 2f5a9c22) and at origin/main gave 0 hits on both. The known positive `def decay_eligibility` FIRED on both
  (plasticity/r_stdp.py:173), so the grep works.
- **graph-exists** (node, `~\.claude\hooks\graph-exists.js`). Known positive: "eligibility trace" FIRED
  (r_stdp.py, eprop.py, eprop_kernel.py:328).
  - "multi-timescale decaying Hebbian synaptic trace" -> homeostatic_scaling.py:38 (rate set-point scaling, a
    different job).
  - "fast weight" -> benna_fusi, plasticity_rule_stack `_BennaFusiConsolidation`, competitive_learning,
    heterogeneous_microcircuit, snn_mnist_stdp_genn.
  - "short-term synaptic plasticity" -> short_term_plasticity, the homeostatic stacks and others.
  - "synaptic facilitation" -> NO LEXICAL MATCH, yet grep finds facilitation-based WM in
    faculties/prefrontal_executive.py:77,286. The instrument's miss is disclosed, and grep is the check of record.
- **Adjudication: same job means "a decaying, activity-driven synaptic state that adds to DELIVERY on the
  reservoir's synapses". None does that.**
  1. `plasticity/benna_fusi.BennaFusiSynapse` (the closest: per-synapse, multi-timescale): it consolidates a
     plasticity UPDATE into a learned weight. Its fast beaker is pulled toward the deep store, not to zero. It is
     reached through `plasticity_rule_stack` on a different substrate, not on KernelTick. A different job:
     consolidation vs transient activity memory. Rung 3 is where they would meet (ruled out, 0b).
  2. `plasticity/r_stdp.py` eligibility e (:173 `decay_eligibility`, :225): the same arithmetic shape
     (e <- decay*e + pairing), but e is a credit TAG multiplied by reward into w. It never adds to delivery.
  3. `plasticity/eprop_kernel.py:339` eps (alpha-filtered PRE trace): it feeds a weight update (e-prop), so it is
     the invariant's other side. Pre only, not pre x post.
  4. `growth/basic_components.py:167` `trace = decay*trace + pre`: an STDP pre trace in the Brain-Cog port. Pre only,
     and it feeds `STDPRule.delta`.
  5. `plasticity/short_term_plasticity.DynamicSynapse` (Tsodyks-Markram): presynaptic U/R only, so not Hebbian and
     not associative. Its job is an onset filter in the homeostatic stack's gain.
  6. `faculties/prefrontal_executive.py` facilitation u on tau_f: goal-frame WM inside its own pool, not on the
     reservoir.
  7. The multi-timescale MEMBRANE spreads in reasoning/ar_spiking_lm_serve.py:111, faculties/is_snn_forward.py:37
     and spiking_curiosity: membrane taus, not synapses, in other modules. The idea is the C2 control (section 4.4),
     not an incumbent on the reservoir.
- **Merge with rule_composer, stated honestly:** `RuleComposer.step` is a scalar float kernel (`float(w)`,
  `math.isfinite`; rule_composer.py:294-367). It cannot be the vectorized integer executor of a per-edge kernel
  rule. D5 enters it as its DECLARATION-OF-RECORD layer: a RuleSpec + `claim_key` + a rule_census row, held by
  `equivalence_check`, the T051b-iv pattern. This is NOT claimed as a P2 merge-that-reduces. No second rule engine is
  built. (Q2.)

## 3. P2 retirement: the single shared decay timescale

- **What it is:** `KernelTick.decay`, one float scalar for every unit (kernel_tick.py:185-188), applied at :226
  `v[m] = v[m]*self.decay + inj/scale`. For the reservoir it is config "lambda" (recurrent_pool.py:505
  `self.lam`, passed at :632).
- **Every reader:**
  - kernel_tick.py:226 (the update);
  - replay_gate.py:84, :140 (snapshot params);
  - recurrent_pool.py:505, :632, :868 `policy_of` "decay_f32", :883 `lineage_policy`, :889 `host_policy`;
  - instruments/carried_state_report.py:718 (the lambda nextafter red);
  - constructors: gates/determinism_gate.py:89, gates/replay_gate.py:206, :251, growth/h01_ingest.py:1482
    (LIF_DEFAULTS), kernel_tick.py:336, :405 (bench/self-check);
  - the canonical grid lambda (0.5, 0.7, 0.9) (recurrent_pool.py:90).
- **What survives, and what is retired:** the membrane leak itself cannot be deleted. It is the neuron's
  integration, a different job (P2 applies to two mechanisms for ONE job). What D5 retires is the shared decay's role
  as the reservoir's ONLY long-memory timescale. On a D5 win:
  - (a) the trace is always on for the reservoir synapse class (its lineage record is the default). There is no
    off-switch on the live path. The neuter exists only as the empty-class-set construction used by instruments,
    as `pd_pool`'s neuter arms are (g5_readout_cells.py:711-721).
  - (b) Long memory is no longer tuned by raising lambda. The grid's lambda values stay as the membrane leak.
  - (c) If D4 has landed and made decay a per-unit field, D5 adds no second decay field.
  - **On a C1 or C2 control win (a slower or spread membrane decay is as good), P2 ADOPTS the decay and D5 is
    deleted.** "Better" is measured here, not assumed.
- **Unique capability to port first:** none is lost. The scalar decay keeps every reader. The snapshot keeps
  "decay" and adds the trace spec.

## 4. P8: reachable red, non-method controls, the sequential comparison

### 4.1 Arms (each a KernelLsmPool on PD_POOL_CONFIG; carry mode; window 0, as `pd_pool`)
- **TRACE:** the full rule, with shifts from the record.
- **NEUTER:** the same pool with an empty class set (f is always 0). T1 proves it byte-identical to the pre-D5 head.
- **C1 (matched slower membrane, NOT the method):** the trace off, membrane decay lambda_c = 1 - 2^-b over
  b in {b_0..b_max}, which is the trace's OWN timescale set used as a leak. The longest trace tau is included
  (tau matched to tau_max). The selected b* is the best for C1's OWN accuracy at D_long on the step-0 seeds, so the
  control is the strongest member of its family. It is built as `KernelLsmPool(...)` directly, because `canonical()`
  refuses lambda outside the grid (recurrent_pool.py:250); the pd_pool neuter does the same (:714).
- **C2 (heterogeneous membrane spread, NOT the method), only if D4 has landed with per-unit decay:** unit i has
  lambda = 1 - 2^-b_{c(i)}, the same class rule, with the trace off. If D4 has not landed, C2 is not run. The claim
  is then made against C1 alone, and the record says so.
- **Attribution arms (P8 item 3):** A_SINGLE (one class: b = the single b best on step 0) for the spread, and
  A_NONHEBB (post-only potentiation, `f += inc*fired_now[post_e]`) for the coincidence.

### 4.2 Step 0: calibration (dev seeds 9001-9005; never counted)
- **Step 0a (NO trace-bearing arm runs):** only NEUTER and ORACLE run S1C0-D for D in 1, 2, 4, ..., 256 (powers of
  two), with PD_EPOCHS = 30 teach epochs (g5_part_d_cells.py:78) and a read at the end. A TickTrace on each run
  counts L(D), the kernel ticks from the cue's last tick to the probe's first tick.
  - **D_long** = the smallest D in the grid at which NEUTER's mean accuracy is <= 0.5 + delta/2, i.e. the incumbent
    is near chance. If none qualifies up to 256, D_long = 256, disclosed.
  - L_long = L(D_long). Then b_0, b_max and M follow (1b).
  - They are written by a dated amendment + sha post BEFORE step 0b.
- **Step 0b (same seeds, after the 0a amendment):** C1 over its now-defined family {b_0..b_max} at D_long, which
  gives b*. A_SINGLE over the same b set at D_long, which gives its b. TRACE still does not run.
- **Positive controls bounding the curve:**
  - (i) at D = 1, NEUTER must read above chance (else the instrument cannot see memory at all, and step 0 is
    VOID);
  - (ii) an ORACLE arm, the NEUTER pool plus one extra input dimension carrying the cue on every turn, must reach
    >= 0.875 at D_long. This proves the reader can read a held cue at that delay, so a TRACE null is not a reader
    failure.
- **Outputs:** D_long, L_long, b_0, b_max, M (0a amendment), then C1's b* and A_SINGLE's b (0b amendment). All are
  written into `tools/trace_baseline.json` + this PREREG and sha-posted BEFORE any TRACE run. A_NONHEBB uses the
  full shift set and needs no calibration.

### 4.3 Reachable reds (each must FIRE and is recorded before counted data)
- **R1, label permutation (the criterion's own red), on the 10 pilot seeds 9011-9020, permutation rng = seed:** the
  S1C0 labels are permuted within each seed. TRACE - NEUTER
  at D_long must then sit inside +/- delta/2 (chance). If the criterion still "passes" on permuted labels, it has no
  red. The CRITERION is then DELETED, not weakened (F11), and the row is deleted.
- **R2, trace neutered:** NEUTER at D_long is at chance by step 0's definition. The claim needs TRACE to beat it; if
  TRACE does not, the red has fired against the method (null, 4.6).
- **R3, dynamics red:** a planted wrong decay (`f -= f >> (b+1)` on class 0 only) must break TickTrace equality
  against TRACE within N = 64 ticks on seed 9001. This proves the parity check can see a trace change.
- **R6 (D11):** the flag-OFF compare must raise `TraceRefused`.

### 4.4 Endpoints (paired per seed s)
- H1: d1 = acc_TRACE(D_long) - acc_NEUTER(D_long) >= delta.
- H2: d2 = acc_TRACE(D_long) - acc_C1(D_long) >= delta.
- H3 (only if C2 runs): d3 = acc_TRACE(D_long) - acc_C2(D_long) >= delta.
- The claim is an INTERSECTION-UNION test: every one of H1..H3 must cross. Each runs at one-sided alpha 0.05 with no
  Bonferroni, because an IUT's size is at most its largest component's.
- HARM: h = acc_TRACE(1) - acc_NEUTER(1). At every look it is tested in the harm direction (H0: h = 0 vs h <= -delta)
  with the same OBF boundary at one-sided 0.05. Crossing means MEASURED HARM, and D5 is deleted without a re-test
  (P8 amendment 4). sigma_h comes from the pilot, like the others.
- Descriptive only (no alpha): `solved` rates; attribution diffs TRACE - A_SINGLE and TRACE - A_NONHEBB (an item is
  credited if its neuter loses >= delta/2); spikes/unit/tick per arm (the D13 knee instrument when it exists, else
  the raw rate); the tick-cost ratio.

### 4.5 Sample size (P1 amendment: measured SD, sequential)
- **Pilot:** dev seeds 9011-9020 (10 seeds), all arms at D_long and D = 1. sigma_j = SD of d_j over the pilot, per
  endpoint j. The pilot is never counted. If a pilot run crashes, the pilot is VOID, and a re-run needs an amendment.
- **Fixed-sample target per endpoint:** n0_j = ceil(((1.645 + 0.842) * sigma_j / delta)^2) (one-sided 0.05, power
  0.8). n0 = max_j n0_j.
- **Looks:** ceil(n0/2), n0, cap = ceil(1.25 * n0). The boundary per look per endpoint is Lan-DeMets O'Brien-Fleming
  (seq_sim.obf_spent), calibrated by Monte Carlo at rng 20261106 x 10,000. The plug-in sigma is treated as known
  (disclosed).
- **Simulation guard, ENFORCED before counted data:** FPR per endpoint <= 1.5 alpha under d = 0, and power at the cap
  >= 0.8 under d = delta. If it fails, the cap rises to the smallest value that passes, recomputed before data.
- **Futility (non-binding):** only at a look >= n0, where that look's mde <= delta. Stop if the one-sided 95% upper
  bound of any d_j is < delta. That is reported as a NULL with its scale.
- **Hard cap:** 120 counted seeds. If the cap exceeds it, the row is INCONCLUSIVE-BY-DESIGN, recorded before any
  counted run.
- **Seeds:** counted = 9030, 9031, ... in run order. All dev, inside `feed_readout._build_seed`'s 9000-9099 band.
  If the cap exceeds 70 seeds, the 9900-9999 band continues the sequence. Disjoint from sibling rows'
  pre-registered ranges; checked against their frozen PREREGs at the freeze.
- **Data:** dev only. Problem `i.S1C0` episodes from `delayed_cue`, D-filler variant. No SHD, no TEST split. A seed
  added after an unregistered look VOIDs the reading.

### 4.6 Dispositions
- **CLAIM:** H1..H3 all cross, with no harm.
- **HARM:** delete.
- **NULL** (futility at a valid look, or the cap without crossing, with mde <= delta): one `NULL-RECORD:` line. Its
  fields are units (256 pool units, 2,048 recurrent edges), ticks per run, seeds, mde, and re-test PENDING. The
  null-scale axis is UNITS, because the trace's storage and its associations scale with synapses. The 10x re-test
  is 2,560 units at the same endpoint, bar and controls, under the integrator's lock. BUILD ITEM: `make_pool`
  builds N = 256 only (recurrent_pool.py:74; `w_in(seed, n)` takes n, `make_pool` does not). The re-test needs an
  n-parameterized pool build, which is its own reviewed change, owed before a re-test can run. Until then the code stays
  off the live path: the branch is not promoted to int3, and a `scale-retest` EXEMPT entry is used if any of it has
  landed. A second null means DELETED.
- **C1/C2 WIN** (the control >= TRACE on d2/d3): P2 adopts the decay and D5 is deleted. This is a measured
  comparison, not a scale null.
- **INCONCLUSIVE** (mde > delta at the cap): licenses nothing.
- **Red does not fire** (R1 passes on permuted labels, R3 equality survives the plant, or R6 does not refuse): the
  criterion is DELETED, not weakened, and the row is DELETED.
- P4d note: the reservoir is an owner-drawn part, and D5 is not. D5 is an implementation inside it, so a D5
  deletion never touches the reservoir.

### 4.7 VOID rules
VOID on: a crash (rc != 0) in any phase, which VOIDs that phase; a step-0 positive control that fails; a pins
mismatch (the driver writes the sha256 of every executed file plus the worktree HEAD, and requires an empty
`status --porcelain`); or a counted seed outside the list.

### 4.8 Brain-level confirmation (after the counted verdict, any disposition)
- Three counted seeds re-run through `Brain.bind_part_d_reader` / `learn_part_d_episode` / `read_part_d_episode` on a
  throwaway home, TRACE and NEUTER, at D_long.
- The comparison is the POOL's TickTrace rows (D11 A1.I `compare`, expect_ticks = the run's tick count). Brain and
  instrument pool trains must be byte-equal, else the instrument pool is not the engine pool and the verdict is
  VOID.
- The read ANSWERS can differ by design: the Brain path takes `neuron_mask` / `return_mask` / `return_neutered`
  and the readout's return into the brain. Answers are reported side by side, and a mismatch is a diagnosis item,
  not a VOID.

## 5. P3 runtime-use check (D-351 method)

- **Setup:** a throwaway home (`substrate/home.py` `require_isolated_home`, which `_g9_apply_source` itself calls at
  brain.py:5622; pattern `lanes\tickets\SHOWCASE-EXP\brain\brain_run.py`), `make_brain(seed=0)`, `.venv-lake`
  3.14t. The live lake is untouched.
- **Drive:** bind S1C0's reader, teach 2 epochs and read 1 episode through the Brain entrypoints above. The default
  `brain.tick()` loop alone is NOT assumed to reach the reservoir: kernel_tick.py:22-26 says the kernel joins the
  live snapshot only at cutover, and the posed path is the reservoir's live path.
- **Profiler:** `sys.setprofile` / `threading.setprofile` count calls into `KernelTick.tick`,
  `KernelTick._propagate`, `KernelTick._trace_update` and `KernelTick._deliver_and_rotate`.
- **KNOWN POSITIVE first:** `KernelTick._propagate` calls (existing code) must be > 0. A zero VOIDs the check: the
  pool is not on the path, which is a STRUCTURAL finding reported to the orchestrator before any campaign.
- **Charge, not just a caller:**
  - (i) `_trace_update` calls == `_propagate` calls on the trace pool;
  - (ii) at least one tick with a nonzero potentiation;
  - (iii) a neuter A/B on the same seed: the TickTrace of TRACE vs NEUTER must DIFFER (compare raises
    AssertionError). If it is equal, that is dormancy shape 5 (a constant wearing a signal's clothes), reported, and
    the row stops;
  - (iv) also reported: whether the read answers differ.
- Also reported: the D-351 default run shape (800 ticks, 33 nights) and its `KernelTick.tick` count. A zero there is
  a disclosed fact about where the reservoir lives, not a D5 failure.

## 6. Tests (written first, red proven before the code), gates, run class

### 6.1 Tests
- **`tests/test_kernel_tick.py`:**
  - T1: trace=None, and trace with an empty class set, give TickTrace byte-equality against the pre-D5 tick over
    200 ticks on the existing fixture, with the R6 flag-OFF red raising `TraceRefused`.
  - T2: hand-computed f after scripted pre/post spikes: decay, `max(1, .)` to exactly 0, the clip at |W| << G, and the
    G derivation for a tiny edge.
  - T3: byte-equal trains AND `_fast` across threads {1, 4} at fixed P (determinism).
  - T4: Dale: the effective weight sign never flips and |eff| <= 2|W|.
  - T5: capture/restore round-trip including fast/s_prev. A trace-free blob on a trace kernel (and the reverse) is
    REFUSED. A trace-free kernel's blob is byte-equal to the pre-D5 capture.
  - T6: the R3 plant breaks TickTrace equality, and the flag-OFF compare raises.
  - T7: the extended int32 bound REFUSES a table with 2 S_u > 2^31 - 1.
- **`tests/test_recurrent_pool.py`:**
  - T8: `reset_carriers` zeroes fast.
  - T9: lesion zeroes fast.
  - T10: `apply_join` keeps fast for rows < n by edge id and zeroes retargeted cells and row N. A planted wrong
    remap reds.
  - T11: `frozen()` stays True while f changes (the carrier, not a param).
  - T12: `fingerprint` changes when f changes.
  - T13: no `trace_baseline.json` record means REFUSED.
- **`tests/test_rule_composer.py`** (or the composer's harness): T14, the RuleSpec `equivalence_check` against the
  kernel on its exact cases.
- **Positive control for the tests themselves:** each new test is run once against the unmodified head and must FAIL
  there (red), except T1, which must pass on both.

### 6.2 Per-commit gate
- Environment: `D:\AI-project\spiking-neural-data-lake\.venv-lake\Scripts\python.exe` (3.14t),
  `PYTHONPATH=<worktree>\src`, `CUDA_VISIBLE_DEVICES=` (empty). Import path proven once:
  `python -c "import snn_data_lake;print(snn_data_lake.__file__)"` must print the worktree.
- D-20b: before EVERY python call, `ls` `D:\AI-project\lanes\engine-1024\HEAVY-RUN.lock` and `GATE-LIVE.txt` in a
  separate tool call. If either is present, nothing runs.
- `python -m pytest --no-cov -p no:cacheprovider -q tests/test_kernel_tick.py tests/test_recurrent_pool.py
  tests/test_rule_composer.py` + `ruff check` on the touched files.
- `-m snn_data_lake.gates.dormancy_gate --assert`
- `-m snn_data_lake.gates.method_dormancy_gate --assert`
- `-m snn_data_lake.gates.import_manifest --assert`
- `-m snn_data_lake.gates.replication_guard`
- `tools/p4c_ratchet.py --assert`
- `-m snn_data_lake.gates.p5b_gate --assert`
- `tools/p6_gate.py --assert`
- `tools/dependency_ledger.py --assert`
- `tools/red_reachability.py --assert`
- `-m snn_data_lake.gates.null_scale_gate --assert`
- `-m snn_data_lake.gates.eprop_transport_gate --assert`
- `-m snn_data_lake.gates.gradient_claim_gate --assert`
- `-m snn_data_lake.gates.determinism_gate --assert`
- `-m snn_data_lake.gates.replay_gate --assert`
- `-m snn_data_lake.gates.envelope_hash_gate --assert`
- Flags were read from each file's argparse at 2f5a9c22 (`--assert` present for all but the first four, which are
  `--assert` per ROW-AGENT-RULES and are confirmed by `--help` at build). Each rc is reported verbatim. The
  integrator's per-commit gate on rebase is the binding one.

### 6.3 Run class
- Each batch is LIGHT: one process, < 4 min, < 4 GB peak tree RSS (measured), on a throwaway home, never the live
  lake, with board LIGHTRUN start/end posts, avail RAM > 6,144 MB, and no other measurement process live.
- Estimate, to be measured in step 0: ticks per seed = arms x 30 epochs x 8 episodes x (D + 2). For 5 arms at D = 256
  that is about 310k ticks. The per-seed time is measured in step 0, and batches are sized to fit 4 min.
- The step-0 delay sweep and the 10x re-test (2,560 units) are expected to exceed LIGHT and go to g5-integrator's
  lock. The counted runs go in LIGHT batches of whole seeds.

## 7. Pre-mortem

- **The derived increment is too small.** At about 2% firing, pre(t-1) x post(t) coincidences are rare, f stays
  near 0, and D5 is a null. No retuning of inc after data is allowed. That is the honest outcome, recorded with its
  scale.
- **A slower leak simply wins (C1).** This is likely for a one-bit cue. P2 then adopts the decay and D5 is deleted.
  That is the licence working.
- **Positive feedback.** The trace raises co-firing, which raises potentiation. The cap bounds it at 2|W|, and rates
  are reported. A TRACE arm far outside NEUTER's rate band is disclosed beside its accuracy (the knee).
- **Stack drift.** D6 or D4 land with interfaces other than the ones written here (`delivered(key)`, per-unit
  decay). Line numbers and C2 availability are re-cited on the rebased head, and a material change is an amendment
  before data.
- **8-probe granularity.** It makes sigma large, so n0 becomes large, the 120-seed hard cap hits, and the row is
  INCONCLUSIVE-BY-DESIGN, recorded before counted data, not run anyway.
- **The reservoir is off the default tick.** P3 then credits only the posed path. This is disclosed, not hidden.

## 8. Open questions for the reviewer

- **Q1.** Is f correctly a CARRIER (wiped by `reset_carriers`, outside `params_fingerprint` and `frozen()`), or does
  a delivery-changing synaptic state count as a "parameter" under the R-b5 freeze contract?
- **Q2.** Is the RuleSpec declaration-of-record plus `equivalence_check` an acceptable P2 relation to rule_composer?
  The kernel rule is integer-vector and the composer is scalar float. The alternative is to give the composer an
  integer vector policy first.
- **Q3.** Do you agree that Benna-Fusi (consolidation) and R-STDP eligibility (a credit tag) are different jobs, not
  incumbents to merge with?
- **Q4.** Magnitude-Hebbian on inhibitory-sign edges strengthens inhibition between co-active units. Keep it, or
  restrict the synapse class to positive-sign edges? (That would halve E and is a scope change before data.)
- **Q5.** Eager O(E) decay with a measured 1.5x cost flag, vs a lazy closed-form decay (exact via a per-shift
  integer table plus an int32 last-touched tick, 8 B/edge) now?
- **Q6.** int32 f at 4 B/edge (2x D6's int16 weight; 4 GB at fan-in 1000 x 1M units). Acceptable, or should the
  trace class be a subset of edges?
- **Q7.** The P2 retirement statement: the membrane decay survives as the leak, and the long-memory job moves to the
  trace. Is that enough, or must the lambda grid shrink on a D5 win?
- **Q8.** If D4 slips, run without C2 (claim against C1 only, disclosed), or wait for D4?
- **Q9.** The null-scale axis is UNITS, 10x = 2,560. Should it be DELAY instead (ticks per run)?
- **Q10 (for the D6 author).** Confirm `Synapses.delivered(key)` and the bundle tuple `(posts, q, e)` + D5's `eid`,
  and that D6's 1e requant is recorded STRUCTURAL given 1c here.
- **Q11 (for D11).** Pending D11's amendment, confirm the `_kt.state.observer` install survives `_start`'s rebuild on
  `reset_carriers` (D11 T5) for the carry/reset forms used here.

## A1. Amendment 2026-11-06 17:42 CT (answers g5-reviewer-3 CHALLENGE #8619 on sha 352fd94d5e1e; orchestrator D-363; BEFORE any D5 data)
Append-only. No code was written and no python ran for this amendment. Every line below was re-read at `2f5a9c22`.
Where A1 and the text above disagree, A1 wins.

### A1.B1 The trace is OFF by default until a claim (supersedes T13, 1b "Where the spec lives", and 3 (a))
- **Default.** `KernelLsmPool(..., trace_shifts=None)` means M = 0, which is exactly today's pool.
  - `make_pool` (recurrent_pool.py:922), `pd_pool` (g5_readout_cells.py:702-721), every gate, test and campaign
    therefore build trace-free.
  - There is NO lineage-record default and NO refusal on a missing record. T13 is replaced by T13': a pool built
    without `trace_shifts` is byte-identical to the pre-D5 pool (TickTrace + `fingerprint`).
- **Who passes `trace_shifts`.** Only D5's arms, explicitly. The values come from the step-0 amendments, sha-posted.
  `tools/trace_baseline.json` is written only as the closing commit's record (below), never read before that.
- **Policy keys.** `policy_of` adds `trace_shifts`, `G` and `rule` ONLY when M >= 1. With M = 0 the policy dict is
  byte-identical to today's.
- **Recorded-policy consumers.** These compare policy dicts and are unchanged while the trace is off. Each is listed
  for the closing commit:
  - instruments/pool_selection.py:347-349 (the R-b7 `host_policy` check) and :409, :422;
  - instruments/memory_diagnostic.py:920 (binding), :2319-2320;
  - instruments/carried_state_report.py:608;
  - instruments/carried_state_stages.py:380;
  - tests/test_recurrent_pool.py:715-730;
  - tests/test_memory_diagnostic.py:1269, :1283-1284;
  - tests/test_pool_selection.py:196, :270, :356, :374, :391;
  - tests/test_carried_state_stages.py:318, :542, :598-604.
- **The closing commit (only on a CLAIM, per D-360/D-363).** A win becomes the default at merge; otherwise the row is
  deleted. The closing commit:
  - (a) writes `tools/trace_baseline.json`;
  - (b) makes the record the reservoir's default;
  - (c) makes `lineage_policy(config, trace=<the binding's own>)` verify a pre-flip binding (no trace keys means
    M = 0) against the trace-free policy, so past campaigns still replay on their own arithmetic;
  - (d) adds a MIGRATION in `restore`: a trace-free blob restores onto a trace kernel with f = 0 and s_prev all
    False, and the restore result names the migration. The reverse (a trace blob onto a trace-free kernel) stays
    REFUSED. This supersedes 1d's "refuses when kernel-has-trace != snapshot-has-trace" for that one direction.
    Lake-hydrated `PosedActor` carriers (posed_problem.py:95-106) therefore hydrate;
  - (e) updates every consumer listed above, in the same commit.

  Disclosed: a migrated carrier continues on the new arithmetic from f = 0. That is the same effect as the flip
  itself, not a hidden one.
- **No claim:** none of (a)-(e) happens. Nothing ever read the record, so nothing changes.

### A1.B2 R1 is a test on its own noise, not a fixed band (supersedes 4.3 R1)
- **R1'.** On the pilot seeds 9011-9020 with S1C0 labels permuted within each seed (rng = seed), compute
  d1_perm per seed and the one-sample t = mean / (SD / sqrt(10)).
- The red FIRES as designed if t < t_{0.95,9} = 1.833, the one-sided 0.05 critical value at 9 df, fixed now.
- If t >= 1.833, the criterion "passes" on labels that carry no cue. The criterion is then deleted (F11) and the row
  is deleted. Disclosed: under a valid criterion this deletes by chance with probability 0.05, not about 0.40.

### A1.B3 D-363: the engine charge is measured on a REGISTERED delay problem (supersedes 0.3, 4.2's D-filler variant, and 4.8)
- **Step 1 is a SEPARATE PREREQUISITE ROW, `D5-PRE` (registered delay problem)**, with its own PREREG at
  `lanes\tickets\D5-PRE\PREREG.md`. It is NOT inside D5. D5's build does not start until D5-PRE is AGREE'd and
  merged.
- **Outline of what D5-PRE owes (it is not pre-registered here; its PREREG binds):**
  - (i) a real `taught_problems.Problem` with delay_turns = k > 1 (today every delay problem has delay_turns = 1:
    taught_problems.py:164, :170-171), built from `delayed_cue`'s S1C0 labelling with k FILLER turns, with B1-B3
    construction checks and their reds;
  - (ii) k derived, not picked: the smallest k in 2, 4, 8, ... at which the CURRENT engine, through `make_brain` on a
    throwaway home, at the pre-registered budget (`FIRST_BUDGET`, `RETRY_K`; taught_problems.py), FAILS `solved`;
  - (iii) its red: the current engine provably fails it at that budget. If the current engine solves every k up to
    its cap, D5 PARKS as "no engine deficit", recorded, and D5 is not built.
- **Inside D5, as its FIRST commit: the Brain-path trace constructor, on the charge_probe pattern.**
  `PD_POOL_MODES` (g5_readout_cells.py:685-690) has no trace mode today. D5 adds "trace_carry" (trace on, shifts
  from the frozen amendment) beside "carry". "carry" stays the trace-neuter, because the default is OFF (A1.B1). A
  separate neuter constructor would be a second off-path.
- **The charge** (replacing 4.4's endpoint data): S1C0-k accuracy and `solved` on the D5-PRE problem, measured
  through `make_brain` on a THROWAWAY home via `bind_part_d_reader` / `learn_part_d_episode` / `read_part_d_episode`.
  - Arms TRACE ("trace_carry"), NEUTER ("carry") and the controls of 4.1 + A1.B5.
  - D_long := k (D5-PRE's registered delay). Step 0a no longer sweeps delays; it measures L_long on the D5-PRE
    problem. Step 0b is unchanged.
- **The lambda spread applies only to the NEW trace class.** TUNED's membrane lambda 0.9 and its dynamics are
  untouched, so the spread is not an owner call. C1 changes the leak only inside a control arm, never TUNED
  (A1.B4).
- **4.8 is superseded:** the Brain path IS the measured path now. The instrument-level pd_cell runs remain only as a
  cost-cheap DIAGNOSTIC, never a decision input.

### A1.B4 The control-win disposition, defined (supersedes 4.6 "C1/C2 WIN")
- **C-SUPERIOR.** At a pre-registered look, the reversed endpoint e2 = acc_C1(k) - acc_TRACE(k) crosses its OBF
  boundary at one-sided 0.05 for e2 >= delta. The same applies to e3 for C2. sigma comes from the pilot (enters
  max_j n0_j, A1.N7).
- **H2 futility or no crossing** is an H2 NULL, not a control win.
- **Classification.** Both C-SUPERIOR and an H2 NULL are P8 NULL-class outcomes for deletion purposes.
  - Each writes a NULL-RECORD and is off the live path: it is never promoted, and the default stays OFF.
  - Each owes the P8-amendment 10x re-test before the branch is deleted. Only MEASURED HARM (4.4) and STRUCTURAL
    nulls skip it (POLICIES.md P8 amendment item 4, read at :944-1000).
  - C-SUPERIOR is not deleted under P2 on its own authority, and "deleted as inferior" is not claimed.
- **"Adopt the slower leak" is NOT self-adopted.** Changing TUNED lambda 0.9 (carried_state_campaign.py:110,
  through `canonical`, recurrent_pool.py:250-256) is an OWNER decision per D-355(b). On C-SUPERIOR the record routes
  the C1 evidence to the owner, and nothing in src changes.

### A1.B5 STP incumbents adjudicated by JOB, plus the A_PRE arm (supersedes 2 items 5-6)
- **Same job, read and conceded.** Memory held in synaptic state across a delay is already done by two mechanisms:
  - `faculties/prefrontal_executive.py` carries Tsodyks-Markram facilitation u on tau_f as RETENTION (:70-77, :286),
    importing `short_term_plasticity.DynamicSynapse` (:133);
  - `faculties/wm_capacity.py` derives WM capacity from that store's synaptic constants. It records the T056 P2
    port-then-retire that left exactly one WM mechanism.

  These are the incumbents for "memory in synaptic state across a delay". They run on goal frames, not the
  reservoir. The dismissal "different substrate" is withdrawn, as it is not a P2 argument.
- **A_PRE arm (added).** `f += inc_e * s_prev[pre_e]` (presynaptic-only, the facilitation shape), with the same
  decay, cap and shifts as TRACE.
- **H4 joins the IUT claim:** d4 = acc_TRACE(k) - acc_A_PRE(k) >= delta.
  - The coincidence (Hebbian) term earns credit only if H4 crosses.
  - If A_PRE >= TRACE (H4 does not cross), the job belongs to STP. D5 is then not promoted (NULL-class per A1.B4),
    and a successor row would PORT `DynamicSynapse` onto the reservoir class rather than keep a second synaptic-WM
    rule (P2).
- A_NONHEBB stays descriptive. A_PRE is the decisive one.

### A1.N Non-blocking folds
- **N1 citations:** `canonical` is :250-256 (its refusal is at :256, not :250); `make_pool` is :922. In 1d's T1 and
  4.1, "pre-D5 head" means the D6 head (the trace's immediate base in the stack), not pre-D6.
- **N2 delivered():** every |W_e| in 1b (cap, increment, G) is D6's `Synapses.delivered(key)` F-lattice value (D6 A2).
  Delivery order per D6 A2: exponent shift, then the fast term, then ONE int32 scatter-add. The overflow guard is
  D6's single guard with multiplier m; D6 lands m = 1 and D5's commit sets m = 2 (supersedes 1c's "2 * max S_u"
  wording, same bound).
- **N3 G is fixed per lineage (supersedes 1b's G formula).** G := b_max, fixed with the shifts by the step-0
  amendment and never recomputed at compile.
  - Then inc_e = (|W_e| << b_max) >> b_c = |W_e| << (b_max - b_c) >= 1 for every nonzero integer |W_e|, so no
    increment vanishes.
  - A join or lesion recompile never rescales the carried f.
  - A zero-weight edge (lesion, or a zero delivered value) has cap 0, so f = 0, with no min() over an empty set.
- **N4 net-additive:** section 3 retires NO code. The row is net-additive: one carrier, one rule, one delivery term.
  The "retirement" is of the shared leak's role only, as Q7 asked. This is said plainly.
- **N5 null-scale axis = TICKS (supersedes 4.6 UNITS and Q9).** This follows the P8 default for a learning rule.
  The 10x re-test runs the D5-PRE problem family at 10x the registered delay's tick gap (10 x L_long), same endpoint,
  bar and controls. It is buildable now; the unbuilt n-parameterized `make_pool` is no longer needed. The units
  build item in 4.6 is dropped.
- **N6 s_prev is disclosed.** It duplicates `KernelLsmPool._s` (recurrent_pool.py:637, :692) at kernel level. It is
  needed because the pairing runs inside `_propagate(p)` across partitions, and `last_spike` is written concurrently
  by other partitions at kernel_tick.py:233, so `last == tick_index - 1` would race under threads > 1. Other
  KernelTick users have no `_s`.
- **N7:** the harm endpoint h ENTERS n0 = max_j n0_j (j over H1-H4, C-SUPERIOR's e2/e3 and h).
- **Snapshot keys (#8624, folded):** `fast`, `s_prev` and `trace` are TOP-LEVEL npz keys, optional, written only when
  M >= 1. A missing key means no trace. There is no `SNAPSHOT_VERSION` bump and nothing inside `params` (which
  restore requires to be exactly equal, replay_gate.py:136-149). They do not collide with D1's `n_active` (D1 A4).
  Restore's trace-spec check reads the top-level `trace` key. The one-direction migration is A1.B1 (d).
- **Q11 closed** by D11 A3 (sha 06EF6952D1DF). Q10 closed by D6 A2 (sha 24AE50477548). Q7 and Q9 are answered by N4
  and N5.

## A2. Amendment 2026-11-06 18:15 CT (orchestrator rulings relayed after #8644; BEFORE any D5 data)
Append-only. No code was written and no python ran. Cited file: D5-PRE PREREG
`D:\AI-project\lanes\tickets\D5-PRE\PREREG.md`, sha256
56F55CBB82ED4AD6F02B9C4919917A56B643168FF93A54E1FE45C805181C085D, verified with Get-FileHash at 18:15 CT. Sections
read: 1.4, A1.1, A2.B1, A2.B2. Where A2 and anything above disagree, A2 wins.

### A2.1 Charge budget = D5-PRE's budget (supersedes PD_EPOCHS = 30 in 4.2 and everywhere it feeds the charge)
Every D5 arm's charge run uses D5-PRE 1.4's budget, with nothing changed:
- **Attempts:** up to RETRY_K = 3 attempts of E_att = 400 epochs (8 episodes each), with a validation read after each
  attempt. Solved = solved at any of the three reads. An arm stops at its first solved read.
- **Growth and reader:** growth 0 (the constructed empty population of D5-PRE 1.4), engine arm `RSTDP_D` in pool mode
  `carry` (TRACE: "trace_carry", A1.B3).
- **Split and problem:** the same split, on the registered `i.S1C0.d<k*>`.
- `PD_EPOCHS = 30` (g5_part_d_cells.py:78) no longer enters any charge run, pilot or step 0b. It appears only in the
  diagnostic pd_cell runs (A1.B3), which are never a decision input.

### A2.2 The near-chance rule is CITED, not restated (supersedes 4.2's D_long rule and A1.B3's "D_long := k")
- **One rule.** D5's near-chance bar is D5-PRE A2.B1's joint rule, **0.5 + delta/2 = 0.5625**. D5 does not keep a
  second threshold.
- **D_long = k\*.** It is fixed by D5-PRE A2.B1's restated k\* rule and confirmed by its R-HEADROOM (the one-sided 95%
  t upper bound of ENG's mean validation accuracy at most 0.5625).
- **NEUTER is ENG.** Because the trace defaults OFF (A1.B1), D5's NEUTER is byte-identical to D5-PRE's ENG arm.
  D5 therefore does NOT re-measure NEUTER's headroom in step 0a; it cites D5-PRE's confirmatory record.
- **Step 0a is now pool-only.** It measures L_long, the kernel ticks from the cue's last tick to the probe's first
  tick on `i.S1C0.d<k*>`, from TickTrace rows, and from it b_0, b_max, M and G = b_max (A1.N3).
- **Reads go through the canonical builder.** D5-PRE A2.B2 is cited as binding on D5: episodes come only from the
  canonical builder (`problem.episodes(...)` via `read_split`, taught_problems.py:214, after D5-PRE's commit 1). D5
  has no episode builder of its own; the dev D-filler builder in 1d's harness list is removed.

### A2.3 pool.count delay assertion on D5's own charge reads (added)
- **Every** D5 charge run (step 0b, pilot, counted, every arm), and the pool-only step 0a, asserts the D5-PRE A2.B2
  rule, which rests on `pool.count` counting one per percept (recurrent_pool.py:460) and not resetting
  in `reset_carriers` (:682-685):
  - per teach effect, the actor's `pool.count` delta == k\* + 2;
  - per read-prefix effect, the delta == that prefix's turn count (1 .. k\* + 2).
- **One mismatch VOIDs the run.** It is a WIDTH-VOID-style fail-closed: the seed is excluded, it counts toward the
  total cap, and a second VOID in the same arm VOIDs the phase.
- This is the run-time proof that D5's reads carry k\* fillers. It sits beside A1.B3's Brain-path pins.

### A2.4 Growth-0 disclosure is binding on D5's charge (cites D5-PRE A1.1, "Q1 RULED")
- The disclosure binds verbatim: "the current engine cannot grow on (i)-kind problems; red and D5's charge both at
  growth 0".
- **Consequence.** D5's claim is credited only at growth 0. Section 0.2's "solved without growing units for it" is
  narrowed to: at growth 0, the trace's reservoir holds the cue where the trace-free reservoir does not.
- No D5 arm grows. A growing arm is out of scope for this charge. Growth on (i)-kind problems is D5-PRE's named
  separate row (growth_loop.py:666-669), not D5's.

### A2.5 Cost re-derived from the new budget (supersedes 6.3's per-seed estimate)
- **Unit of cost.** One G9 effect on the Brain path. Each teach episode is one lake-appended, snapshotted G9 event,
  and each validation read re-walks its prefixes (D5-PRE 1.5/6, brain.py:5663, :5676).
- **Count per arm per seed** (the worst case, never solved):
  - teach effects: 3 x 400 x 8 = 9,600;
  - read effects: 3 reads x n_val validation episodes x (k\* + 2) prefixes.
- **Kernel ticks per arm per seed:** about 9,600 x (k\* + 2) teach ticks plus the reads' prefix sums. That is
  (k\* + 2)-linear for teach and (k\* + 2)^2 for reads.
- **Arms per seed:** TRACE, NEUTER, C1, A_SINGLE, A_NONHEBB, A_PRE, which is 6 (7 with C2). NEUTER's counted runs
  cannot reuse D5-PRE's ENG runs, because D5's seeds are disjoint.
- **Wall time.** Let c_eff be D5-PRE step 0's measured per-effect wall time (its cost model, D5-PRE 4). Then
  - T_seed is about 6 x 9,600 x c_eff, about 57,600 x c_eff, plus the reads;
  - at c_eff = 4 ms, T_seed is about 3.8 min, already the LIGHT limit before the reads and the snapshots' RSS.
- **Expectation and placement.** D5's charge runs are therefore expected to be integrator-lock work, not LIGHT,
  unless the measured c_eff is below about 3 ms and peak RSS is below 4 GB.
  - **LIGHT:** step 0a (pool-only, TickTrace, no learner, a few hundred ticks). It runs as one process < 4 min under
    the 6.3 conditions.
  - **Step 0b** (C1's b\* over M values + A_SINGLE's b over M values, 5 seeds, full budget): 5 x 2M x 9,600 effects.
    Integrator's lock.
  - **Pilot** (10 seeds x 6-7 arms, full budget, plus the R1' permuted-label NEUTER/TRACE pair): integrator's lock.
  - **Counted seeds:** integrator's lock, one seed (all arms) per lock slot. A seed may run LIGHT only if step 0's
    measured per-seed time and RSS fit the LIGHT limits.
  - **The 10x ticks re-test (A1.N5):** integrator's lock.
  - **The P3 check (section 5):** 2 epochs, LIGHT, unchanged.
- **Feasibility gate before any counted data (P1, added).** After the pilot sets n0 and the cap (4.5), the driver
  reports T_total = cap x T_seed (from the pilot's measured T_seed).
  - If T_total exceeds the integrator's posted lock window for ARC7, the row is INCONCLUSIVE-BY-DESIGN. It is
    recorded before any counted run, and the budget question goes to the reviewer and orchestrator.
  - Arms are never dropped and epochs are never cut to fit.
- **Disclosure.** c_eff, n_val and k\* are not yet measured or registered here. The numbers above are the formula fed
  by an illustrative c_eff. The binding values are D5-PRE step 0's measurement and D5-PRE's frozen k\*.

## A3. Amendment 2026-11-06 18:20 CT (answers g5-reviewer-3 #8747 / #8666 N1; enforcer C2 #8656; D-367; BEFORE any D5 data)
Append-only. No code was written and no python ran. Re-read at `2f5a9c22`:
- readout/posed_problem.py:62-92 and :307-314;
- instruments/g5_part_d_cells.py:63, :91-135 (PD_MODES, LABEL_ARMS, ADAPTOR_ARMS), :145-163 (`_arms_of`),
  :180-190 (`_Drive`), :350-362;
- instruments/g5_readout_cells.py:685-721 (PD_POOL_MODES, pd_pool);
- `git.exe grep PD_POOL_MODES|LABEL_ARMS` over src + tests (readers: g5_part_d_cells.py:63, :112, :184, :358;
  g5_readout_cells.py:704-710; posed_problem.py:65-75, :307-313);
- gates/determinism_gate.py:80-96, recurrent_pool.py:1116-1150 (`_record`), tests/test_kernel_tick.py:49-70.

Where A3 and anything above disagree, A3 wins. The reviewer's ":557-562" is the line range of A1.B3's
'trace_carry' sentence in this file.

### A3.1 One mechanism: arms ride the EXISTING tables; no second registry (P2)
- **How the path works today.** `PosedActor` admits an arm only if it is in `cells.LABEL_ARMS` (posed_problem.py:70).
  It maps the arm through `cells.PD_MODES[arm]` (:73) to a mode that must be in `PD_POOL_MODES` (:75). `_Drive` builds
  that mode through `pd_pool` (g5_readout_cells.py:702-721). The factory validator also requires
  `f["arm"] in LABEL_ARMS` (posed_problem.py:313).
- **D5 adds no table.** Every D5 arm is an `RSTDP_D@<mode>` entry, the existing naming pattern of `RSTDP_D@reset` /
  `@neuter_carry` (g5_part_d_cells.py:100-102), in BOTH `PD_MODES` and `LABEL_ARMS`. Its mode is an entry in
  `PD_POOL_MODES`.
- **The one shape change.** `PD_POOL_MODES` values grow from `(form, neuter)` to `(form, neuter, host)`. `host` is
  the KernelLsmPool option set the mode declares: `{}` today, or a subset of
  `{"lambda", "trace", "trace_rule", "decay_spread"}`.
  - `pd_pool` (:710) unpacks three fields.
  - When `host` is non-empty, it rebuilds the pool through `KernelLsmPool(pool.pre, pool.w, dict(pool.config, ...),
    form, pool.w_in, window=0, s_settle=pool.s_settle, **trace options)`, the path the neuter arm already uses
    (:714-721). `canonical()` (recurrent_pool.py:250-256) is therefore never asked to admit an off-grid lambda.
  - `g5_part_d_cells.py:184` and `posed_problem.py:75` read only the KEYS, so they are unchanged.
- **Values, not names, live in one record.** `tools/d5_arms.json` is written by the step-0 amendment commits and
  sha-pinned in every run's pins. It holds the measured numbers (shifts S, j-indexed b values, b\*), keyed by
  PD_POOL_MODES name. A key that is not a PD_POOL_MODES name REFUSES (an orphan). A D5 mode whose record is absent
  REFUSES. Every pre-existing mode builds without the file, so A1.B1's default-OFF stands.
- **`_arms_of` (g5_part_d_cells.py:145-163) is NOT edited.** The registered pd_cell campaigns' arm sets and outputs
  are unchanged, because the D5 arms are reachable only by name through `PosedActor` (the Brain path) and D5's
  driver.
- **Closing.**
  - On a CLAIM, the closing commit keeps only `RSTDP_D@trace_carry`. It deletes every control and attribution entry
    (C1/C2/A_*) and the `trace_rule` variants "post"/"pre", and folds S into `tools/trace_baseline.json` (A1.B1).
  - On no claim, every D5 entry and the record are deleted with the row.

### A3.2 Per arm (entry, host option, commit, constructor red)
"Read-back" means: on a pool built through `PosedActor(problem, labels, seed, arm).drive._pool`, the arm's declaration
must equal what the pool reports, i.e. `host_policy()` (`decay_f32`, and with M >= 1 `trace_shifts`, `G`, `rule`),
plus, for C2 only, the state's per-unit decay field. This is one test, T-ARM, parameterized over the D5 arms.

T-ARM's reds, each of which must fire:
- (a) swap two D5 modes' `host` dicts in `PD_POOL_MODES` (monkeypatch), and the read-back fails for both;
- (b) map a D5 arm's `PD_MODES` entry to "carry", and its read-back fails;
- (c) put an orphan key in the record, and the build REFUSES;
- (d) delete the record, and every D5 mode REFUSES while "carry" still builds.

| Arm | LABEL_ARMS + PD_MODES entry -> PD_POOL_MODES entry | host option set | Commit |
|---|---|---|---|
| NEUTER | `RSTDP_D` (EXISTING) -> `"carry": ("carried", False, {})` | none (trace off, lambda 0.9) | **c1** (D-367, its own commit, no trace behaviour) |
| TRACE | `RSTDP_D@trace_carry` -> `"trace_carry": ("carried", False, {"trace": S, "trace_rule": "hebb"})` | M >= 1, S from the record | c3 |
| C1 (one per j) | `RSTDP_D@c1_<j>`, j = 0..M-1 -> `"c1_<j>": ("carried", False, {"lambda": 1 - 2^-(b_0 + j)})` | membrane lambda only, trace off | c4 |
| A_SINGLE (one per j) | `RSTDP_D@single_<j>` -> `"single_<j>": ("carried", False, {"trace": (b_0 + j,), "trace_rule": "hebb"})` | M = 1 | c4 |
| A_NONHEBB | `RSTDP_D@trace_post` -> `"trace_post": ("carried", False, {"trace": S, "trace_rule": "post"})` | potentiation on post only | c5 |
| A_PRE | `RSTDP_D@trace_pre` -> `"trace_pre": ("carried", False, {"trace": S, "trace_rule": "pre"})` | potentiation on pre only (A1.B5) | c5 |
| C2 (only if D4's per-unit decay exists) | `RSTDP_D@c2_spread` -> `"c2_spread": ("carried", False, {"decay_spread": S})` | per-unit lambda_i = 1 - 2^-S[i mod M], trace off | c6 |
| ORACLE | NO entry: it is the NEUTER arm (`RSTDP_D`) driven with ORACLE turns (A3.3) | none | the driver only, no src |

Per-arm detail:
- **NEUTER, c1 (first).** c1 is the three-field shape change with `host = {}` for EVERY existing mode, plus T-ARM's
  harness with NEUTER as its first case.
  - NEUTER's read-back: no trace keys in `host_policy()`, and `decay_f32 == float32(0.9)`.
  - Byte-identity: a D11 TickTrace of `pd_pool(seed, "carry")` before and after c1 is equal over one full teach
    episode, and the flag-OFF compare raises `TraceRefused`.
  - c1 adds no trace option, no kernel change and no new arm.
- **c2 (no arm).** The kernel trace (1b/1d) and the `trace_rule` field with values {"hebb", "post", "pre"}: one
  pairing mask chosen by a field of the ONE trace spec, not three rules. Default off.
- **TRACE, c3.** Its read-back: `trace_shifts == S`, `G == b_max`, `rule == "hebb"`, M == len(S). Lands after the
  step-0a amendment has written S.
- **C1 and A_SINGLE, c4.** Lands after step 0a (M is known) and before step 0b. C1's read-back is `decay_f32 ==
  float32(1 - 2^-(b_0 + j))` with no trace keys. A_SINGLE's is `trace_shifts == (b_0 + j,)`. After step 0b the
  counted C1 / A_SINGLE are the entries at the record's j\*; the other j entries stay until the closing commit
  (calibration provenance) and run nothing more.
- **A_NONHEBB and A_PRE, c5.** Lands before the pilot. Read-back: `rule == "post"` / `"pre"`, with shifts == S.
- **C2, c6.** Only if D4 has landed a per-unit decay field; otherwise no entry (A1.B4 / 4.1). Read-back: the per-unit
  decay array equals the declared spread under the i mod M rule.
- **ORACLE (no entry, no src).** Built in A3.3. Its constructor red is a turn check: each ORACLE turn's code differs
  from the canonical turn's code in exactly the cue's bucket, and only there (asserted per turn). Its pool read-back
  is NEUTER's.

### A3.3 Which path runs what (all on the Brain path; seeds as registered)
- **Step 0a (L_long):** pool-only, LIGHT. `pd_pool(seed, "carry")` walks the canonical `i.S1C0.d<k*>` turns with a
  D11 TickTrace installed. No learner and no Brain.
- **Step 0b:** the Brain path. `make_brain` on a throwaway home, then `bind_part_d_reader` / `learn_part_d_episode` /
  `read_part_d_episode`. The arms are `RSTDP_D@c1_<j>` and `RSTDP_D@single_<j>` for j = 0..M-1, on the registered
  `i.S1C0.d<k*>` (D5-PRE), seeds 9001-9005, at the A2.1 budget, with the A2.3 pool.count assert. Integrator's lock.
- **Positive control (i), D = 1 NEUTER above chance:** cited, not re-run. Because NEUTER is ENG (A2.2), it is D5-PRE's
  step-1 k = 1 known positive (D5-PRE 3.2): the Brain path, registered `i.S1C0`, `RSTDP_D`, D5-PRE's budget. A FAIL
  there VOIDs D5's step 0.
- **Positive control (ii), ORACLE >= 0.875 at k\*:** the Brain path, using D5-PRE A2.B2's route.
  - The turns come from the canonical builder (`Problem("fx.d<k*>", "i", cell="S1C0", delay_turns=k*)` via
    `episodes(seed, split)`), then each turn's text gets the episode's cue word appended.
  - The turns are posed through the REGISTERED actor `i.S1C0.d<k*>` with arm `RSTDP_D`. The typed source checks the
    turns' types only (posed_problem.py:349-390).
  - Seeds 9001-9005, the A2.1 budget, the pool.count assert. Integrator's lock.
- **Harm h (delay 1):** the Brain path, on the registered `i.S1C0` (delay_turns = 1, taught_problems.py:164), arms
  `RSTDP_D@trace_carry` vs `RSTDP_D`, on the counted seeds (and pilot seeds for sigma_h), at the A2.1 budget, with the
  pool.count assert at delta 3. TRACE's shifts are the k\*-derived S, unchanged at delay 1.
- **Every H1-H4, C-SUPERIOR and h run** uses the same route: the Brain path, the registered problem, the arms of
  A3.2 by name.

### A3.4 TickTrace and the existing train comparisons (enforcer C2 #8656)
TickTrace (D11 A1.I) is D5's only per-tick train recorder and comparator. D5 adds NO train collector of its own (no
`b"".join(kt.tick(...))`, no observer crc). The relation to each existing comparison:
- **`gates/determinism_gate.py` (:80-96, its own `fired.tobytes()` join plus `v` per thread count, and the FP64
  reference):** a DIFFERENT JOB. It is the CI gate's frac_bits and thread-invariance measurement at a constructed P,
  with its f32 broken arm in the same command. D5 neither edits nor reuses it. D5's thread-invariance test T3 compares
  thread counts {1, 4} through TickTrace (plus `np.array_equal` on `_fast`, 1e). The gate keeps running unchanged in
  the per-commit gate, which is where a trace-free regression would show.
- **`gates/replay_gate.capture` / `restore`:** a STATE SNAPSHOT, not a train recorder: a different job, REUSED as is.
  T5 round-trips the trace state through it with the A1/#8624 top-level keys. The trains after restore are compared
  by TickTrace, never by a new collector.
- **`tests/test_kernel_tick.py`'s own comparisons (e.g. :49-70, `b"".join(kt.tick(...).tobytes())`):** existing
  tests, left untouched. They are a test-local comparison inside the kernel's own suite. D5's NEW tests (T1-T7) use
  only TickTrace. Migrating the old tests onto TickTrace is not D5's change: one change per commit, and the
  migration is D11's consumer question.
- **`recurrent_pool._record` (:1116-1150, a crc tally via `pool.observer` plus `fingerprint` chain):** a DIFFERENT JOB.
  It is R-b3's registered reproducibility fingerprint, a crc over activity and a state chain across percepts. D11
  merges its observer into `KernelState.observer`. D5 does not call `_record` and never installs a pool callback
  beside a state recorder on one pool (D11 A1.I / A3 refuse the mix).
- **`KernelLsmPool.fingerprint()`:** state crc, not trains. It is reused by T12.

## Default-path restatement owed (D14 s8, filed 2026-12-05; append-only)
D14 landed on main (6701022e, 70f7c2cd, 382e43b8, 8873e7ba): the brain's default wake tick now drives the liquid
reservoir, so every KernelTick.tick this row touches is reached on the default feed tick, not only the posed path.
This row has NOT landed on origin/main (f37dd1bf). Before its build lands, its reach claim is restated to include the
default feed tick, and any charge measured on the posed path only is labelled so. Evidence of the default reach:
KP1: counted run 2026-11-11 05:15 -06:00 on a clean worktree of e0958ec3 (driver d14_reach.py sha12 eecec49b8c31), PASS rc 0, A 5211, B 1, KT 3145, P 393, TI 3144, KT-1 == TI == 8 x P, 800 ticks; log D14-RESERVOIR-DEFAULT/kp1_run.log sha256 f9b11e8784d292893016...; record D14-EVIDENCE.md s4 (A26.10). Gap, disclosed: e0958ec3 is the pre-merge branch tip, not an ancestor of origin/main (D14 landed as 6701022e/70f7c2cd/382e43b8/8873e7ba); KP1 has not been re-counted on main, and F32 has since changed posed reads to a fork of the pool.

## Default-path restatement (1a), 2026-12-10
Append-only; format of the 2026-12-10 1a split. Read on origin/main 6380fd80.
1. Original claim: 1a above: at D_long, S1C0 accuracy with the multi-timescale trace on `KernelLsmPool._edges` beats the trace-neutered pool and the best slower-membrane control by delta 0.125; harm at D = 1 at most delta. Path: the POSED path only (registered delay problem from D5-PRE, A1.B3 / A2.x). Built: nothing (branch claude/b1-d5-trace-1106 holds no D5 commit; tip 2f5a9c22). No measured number.
2. Default reach today: REACHES the code the row would change, structurally: Brain.tick (brain.py:4159) -> _wake_tick (:2728) -> _drive_reservoir (:2771, def :2846) -> reservoir.percept (recurrent_pool.py:565) -> percept_drive (:593) -> KernelLsmPool.step (:825) -> KernelTick.tick (kernel_tick.py:282) -> _propagate (:206); the pool is make_reservoir (brain.py:129) = make_pool("lsm", PD_POOL_CONFIG = carried_state_campaign.TUNED {k 8, w 0.25, lambda 0.9, g 4, T_in 1}, "carried", window 0). The trace would live inside `_propagate`, which every default wake tick with a unit runs. Nothing reads the trace's effect on the default path (the pool's output has no default consumer; D14 dormancy row UNCONSUMED), so the claim's endpoint is posed-only.
3. KP1 on main: OWED. The counted KP1 ran on e0958ec3 (pre-merge tip, not an ancestor of main). Re-count: `d14_reach.py` (sha12 eecec49b8c31, on Luan's PC under lanes/tickets/D14-RESERVOIR-DEFAULT, not in git) on a clean worktree of origin/main 6380fd80, `make_brain(seed=0)` on a throwaway NORD_HOME, 800 ticks, the frozen REACH-PROBE-PLAN rules (`TI == KT - 1`, `KT - 1 == 8 x P`). Seed 0 is KP1's own frozen seed (structural count), so no board block is claimed. The driver's head-moved rule VOIDs a run off its pinned tree, so a dated D14 A-section re-pins it to main first. Runs on Luan's PC through HEAVY-RUN.lock. F32 (posed reads a reset fork of the pool) is on PR 30, not on main; the re-count is of main as is.
4. Status on the default path: NOT MEASURED (row not built; A1.B1 keeps the trace OFF by default until a claim, so landing changes no default tick). Before any build lands, its reds must also run with the trace OFF on the default tick (byte-identical KP1 trains), which this line adds as owed.
5. P8: none.

### C+D fold, 2026-12-10 (append-only; supersedes the wording above where it differs)
- Line 3 (C+D): the dated D14 A-section that re-pins d14_reach.py commits the driver's bytes with their full sha256 beside the re-pin, since the driver is not in git.
- Line 2 term (D, all six rows): read "REACHES (structurally; row not landed)".
- Line 3 owed red (D): trace-OFF trains are compared against main's own int64 trains over the KP1 800 ticks, recorded in the same session on the same machine, never against a pre-recorded trace.

### KP1 on main, 2026-12-14 (append-only; supersedes line 3 above)
3. KP1 on main: CARRIED (kernel-reach clause), 25db1218. One counted run of driver v4.1 (d14_reach.py sha256 6ec7f0a66128...) on a clean worktree of main 6380fd80, make_brain(seed=0), 800 ticks: PASS, KT 394, TI 393, P 393 (KT - 1 == TI == 1 x P, T_in 1 on the TUNED pool), A 5211, B 1, no feed or drive refused, observe() width 64, same pool at the end; pre-data D14/A-REPIN-MAIN-1210.md (C+D confirmed), result D14/KP1-MAIN-RESULT-1214.md on branch claude/d14-repin-1210 (C+D signed). It carries the kernel-reach clause only: any "grower/learner reads the reservoir" claim stays NOT MEASURED, and the D14 d + 256 grower-feed clause is NOT ON MAIN. Line 4 is unchanged. The trace-OFF int64 train comparison (C+D fold above) stays OWED: the row is not built.
