# D8 PREREG: k voting readout cells per class on the engine's readout (D-352 row D8, g5-builder-2)

Status: PRE-REGISTRATION, written before any D8 code or data. sha owed (the row's first commit pins it).
Worktree: `D:\AI-project\lanes\b2-d8-1106`, branch `claude/b2-d8-1106`, off int3 `2f5a9c22`. Line numbers below are at that base.
Data: SHD **dev only** (E2's dev split, train-file speakers 10 + 11, n 1787). The official SHD TEST file is spent (D-340) and no D8 step opens it. Throwaway homes only, never the live lake.

## 0. Engine framing (D-353)
1. **Engine part served:** the P4d READOUT, "readout neurons ... tuned by the brain through a learning rule, return to the brain". In code that readout is `NGSNN.beta`, the grown units' rates mapped to class scores. The one grower, `Brain.grower` (`engine/brain.py:678`), owns it, and it is fed on every wake tick (`brain.py:2589-2591` -> `growth/grower.py:45` -> `growth/neurogenesis_engine.py:498`). It learns online through `readout/online_readout.py:91-113` and is re-solved at open-gate sleep refits (`growth/ng_snn.py:328-334`).
2. **Engine outcome if D8 succeeds:** the engine's answers hold up when some grown units are lost. A unit can be lost by going silent on drifted input between refits, the shape `online_readout.py:37-40` already records, or by being removed before a re-solve. **Engine-level quantity:** the engine's own `live_accuracy` (`neurogenesis_engine.py:554-556`, predict-next-category). The matched-lesion drop (section 4) is measured with and without voting. The secondary engine endpoint E2 is the fall in `live_accuracy` when one unit block per class is silenced.

## 1. Target, what is replaced, P2
**Existence (known positive first).** `Grep "class EpropAudioEncoder"` hit `sensorimotor/eprop_shd.py:340`, so the detector fires. `graph-exists.js` was run with 3 phrasings ("several output cells per class voting readout", "population readout multiple neurons per class", "k output neurons per label summed score"). Its hits were `instruments/deep_stdp.py::assign_labels` (unsupervised neuron-label vote, an instrument), faculty population codes (theta_gamma, LC, spiking_pid, recursive_tom), and `readout/tempotron.py` (`per_class` = training samples, not cells). `Grep voting|per_class|n_per_class` over `src/` found no readout with several trained output cells per class. `sleep/lifelong_consolidation.py:276 MODES = 2` is sub-PROTOTYPES per class in a consolidation learner, not readout cells. **No voting readout exists, so nothing is merged. This is P2-new for the readout job.**

**Readouts in the tree, and which is live:**
| Readout | Live? | Why not the target |
|---|---|---|
| `NGSNN.beta` + `OnlineReadout("delta")` (`neurogenesis_engine.py:413-417, 557-558`; `ng_snn.py:280, 602`) | LIVE on every wake tick + sleep refit | **TARGET**: the engine's own readout (D-353) |
| `LaminarLocalReadout` (`brain.py:1834-1838`) | live only when vision assets load | a percept-confidence GATE, not the engine readout |
| `EpropAudioEncoder.W_out` (`eprop_shd.py:205-209, 395-399`; `brain.py:803-805, 1927`) | inference-only, FROZEN checkpoint, needs `models/eprop_shd.pt` | perception tier; changing it means retraining the checkpoint |
| `growable_readout`, `snn_classifier`, `snn_moe_classifier`, `tempotron`, `language_readout_slda` | not on the brain tick | dormant or bench-side |

**What is replaced.** The "one cell per class" readout: `NGSNN.beta (L, m)` (`ng_snn.py:280`), the single argmax `decide` (`ng_snn.py:602`), and the single-cell delta rule `OnlineReadout.learn` (`online_readout.py:91-113`). **P2 plan:** a REPLACE in place, not a second readout. `beta` keeps its shape (L, m). A recorded per-unit head index `head_of_unit (L,) int` and `k` are added. With k=1 every unit is in head 0, and `decide` and `learn` are bit-identical to today (test T1). The single-cell code path is deleted, and k=1 becomes a VALUE of the one mechanism, never a second branch kept behind a flag. The unique capabilities ported first are `decide`'s abstain-to-prior rule, `widen`'s zero-column growth, `sign`/`mu` controls, and the decoupled `batch_beta` instrument; each gets a test.

## 2. Mechanism
- **Cells.** k heads. Head h owns a disjoint, balanced block of grown units `U_h = {i : head_of_unit[i] == h}`. Units are assigned by admission order (`i mod k`): deterministic, no new RNG, and recorded so a restart restores it. The voting cell (h, c) is class c's cell in head h, with fan-in `beta[U_h, c]`.
- **Equal synapses (exact arithmetic).** Use L_k = k*floor(L/k) units in BOTH arms (the L mod k remainder units go unused in both).
  - k=1 arm: m cells x L_k synapses = **L_k*m**.
  - Voting arm: k*m cells x L_k/k synapses = **L_k*m**.
  - Same synapses, same grown W and b (growth is untouched), so the arms differ only in readout structure and learning. The test asserts both counts (T2).
- **Aggregation (soft vote, nonlinear).** `p_h = softmax_c(s[U_h] @ beta[U_h, :])`, `score_c = sum_h p_h[c]`, then `decide` = argmax, keeping `decide`'s abstain rule (a head with all-zero rates contributes nothing). This is why soft vote rather than linear sum: under a LINEAR sum on disjoint fan-in, `sum_h s[U_h] @ beta[U_h]` equals `s @ beta`, so voting would be identical to k=1 at inference and could only differ through learning. That is disclosed, and the linear-sum form is attribution arm A2. Because every lesion removes one cell from every class, sum and mean have the same argmax, so no knowledge of which cells survive is needed.
- **Local rule (no backprop).** Each head learns as its own one-cell-per-class readout, with the error formed inside the head: `e_h = softmax_c(s[U_h] @ beta[U_h]) - onehot(cat)`, `beta[U_h] -= lr_h * outer(s[U_h], e_h)`, `lr_h = mu / (||s[U_h]||^2 + 1)`. This is `OnlineReadout`'s rule restricted to the head's own fan-in.
  - Each cell reads only its own presynaptic rates, its own head's lateral normalization, and the category (the third factor).
  - Nothing is transposed, and no error crosses a head. It stays LOCAL under `GRADIENT_CLAIM`.
  - At open-gate refits `_solve_beta` (the incumbent closed form, whose locality status is unchanged and already declared in `ng_snn.py:58`) is applied per head on `S[:, U_h]`. That is k smaller solves in place of one, not a new solver.
- **k is derived (P1).** At each open-gate refit, `k* = argmax_k` over k in {1..floor(L/2)} of held-out accuracy on `val_idx` (rows the solve never fit, already computed in `fit`), averaged over the k single-block lesions. This is subject to: intact held-out accuracy >= k=1's intact accuracy minus 1 binomial SE on those rows (a derived tolerance). Ties go to the smaller k.
  - The floor of 2 units per head is CHOSEN and disclosed: a 1-unit head is a single rate.
  - When L < 4, k*=1.

## 3. P3 runtime-use check (D-351 method)
Throwaway `NORD_HOME` scratch dir; `.venv-lake`; `make_brain(seed=0)`; 800 `tick()` calls with nights; the live lake hash is checked unchanged before and after. A sys/threading profiler counts calls into `ng_snn.decide`, the new head-softmax helper, `online_readout.learn`, and `ng_snn._solve_beta` (per head).
- **Known positive:** `reservoir/criticality_regulator.py` calls must be counted > 0, or the run is void.
- **Report** L at each refit, `k*`, the number of learn calls with a non-zero step, and the total |dbeta| per head.
- **Pre-registered disposition:** if `k*` = 1 at every refit, because the throwaway brain grows L < 4 (the record cites 1 silent unit at 09-06), D8 is **reachable, not charged** on the live tick. It does not land as charged; it is a scale-dependent candidate on the **units** axis (P8 amendment item 2), re-checked at 10x units. Called calls without charge are not "wired + charged".

## 4. P8 criterion
- **Primary endpoint, matched lesion at equal synapses.** For a lesion draw, pick one head h*_c per class c (uniform, from a named RNG stream; 32 draws per seed; the same draws for both arms) and zero `beta[U_{h*_c}, c]`.
  - In the voting arm that removes **one cell per class**.
  - In the k=1 arm it zeroes the **same synapses** (the same unit block onto the same class cell).
  - `drop = acc_intact - acc_lesioned` on dev. Statistic per seed: `D = mean drop(k=1) - mean drop(vote)`. Claim: D > 0.
  - The literal report endpoint (k=1 loses its only cell, so it falls to the prior class) is **reported and disclosed as degenerate**: it is satisfied by construction and decides nothing.
- **E1 (SHD dev):** `NGSNN.fit` on train-file rows excluding speakers 10 and 11, then `decide` on dev. **E2 (engine):** `NeurogenesisSelfImprove(online_readout="delta")` on the frozen `instruments/g5_readout_cells.py::planted_chain(kind="drift")`, with the lesion applied after a refit, scoring `live_accuracy` over the next window.
- **Reachable reds (each fired in a test before data):**
  - R1 tied voting: heads built by slicing the k=1 solve (`beta_h = beta_joint[U_h]`), so voting in form and joint in learning. Under linear sum this must give **D == 0 exactly** (bit-identical scores). Under soft vote it must not exceed the E1 bar. If the harness reports a win here, the harness is broken.
  - R2 silent knockout: a lesion mask that zeroes 0 synapses, or only synapses from never-firing units, must trip the harness assert. The assert is synapses zeroed == L_k/k * m, and at least 1 dev row's score changes.
  - R3 constant-k: forcing k=1 through the voting code must give D == 0 and bit-identical beta/decisions to the incumbent.
- **Non-method controls:** k=1 at equal synapses under the matched lesion (the main contrast); a random-cell lesion (h* random per class, the primary) beside a fixed-h* lesion (the same head for all classes), reported both ways.
- **Attribution (per-item neuter):** A1 = soft vote + head-local error (the method); A2 = linear sum + head-local error (learning only); A3 = soft vote + SHARED error (the aggregate softmax error broadcast to every cell of class c, BrainCog-literal). The gain is attributed to whichever item it needs.
- **Harm co-endpoint:** intact dev accuracy (vote minus k=1). If it is below `-delta` beyond the one-sided .05 bound, that is a MEASURED HARM, deleted without a re-test.
- **Null scale:** a NULL-RECORD with units L (the axis: redundancy is a capacity mechanism), ticks, seeds, mde, and re-test state. On a powered null, D8 leaves the live path with a `scale-retest` EXEMPT entry and one re-test at >= 10x L.

## 5. Sample size (P1)
- **Measured SD:** none exists for D. A **pre-registered pilot**: seeds 0-5, E1 and E2, which also exercises R1-R3. The pilot is excluded from the campaign. The campaign seeds are a fresh block `18300+`.
- **Effect:** delta = 0.02 absolute accuracy on D (CHOSEN, disclosed: the smallest robustness gain that pays for k*m readout cells instead of m).
- **Multiplicity:** Holm over E1 and E2, at one-sided .05 overall (.025 first).
- **Target:** `n_fix = ceil(((z_.975 + z_.8) * SD_pilot / delta)^2)` per endpoint; the larger one governs.
- **Sequential design:** 4 looks at n_cap/4, n_cap/2, 3n_cap/4, n_cap. Lan-DeMets O'Brien-Fleming spending. Non-binding futility only at a look whose mde (from SD_pilot) is <= delta. Cap = `n_fix x` the inflation factor read from the simulation.
- **Simulation before data** (reusing the `SHOWCASE-EXP/design.py` pattern): a planted null keeps FPR <= .05, and a planted delta crosses with power >= .8. A cap reached without crossing, with mde > delta, is INCONCLUSIVE.

## 6. TDD tests first (each red seen failing before code)
- T1 k=1 equivalence: the voting code at k=1 gives beta, decisions, and live_accuracy bit-identical to the int3 incumbent on L1c's `_run` chain. Red: any diff.
- T2 synapse count: the two arms are equal for L in {4, 7, 12} and k in {2, 3}. Red: a planted extra head.
- T3 R1 tied-voting gives D == 0. Red: the harness reports D > 0.
- T4 R2 silent knockout is caught. Red: a no-op mask passes.
- T5 locality: `learn` on head h leaves `beta[U_{h'}]` (h' != h) bit-identical. Red: a shared-error planted rule moves them.
- T6 P1 k derivation: L < 4 gives k=1; a planted 2-cluster dataset gives k* > 1. Red: k typed as a constant.
- T7 the record round trip restores `head_of_unit` and `k`. An old blob with neither restores as k=1, with bit-identical behaviour.
- T8 ported capabilities: abstain-to-prior, `widen` per head, `mu=0` gives a bit-identical neuter, `sign=-1` reads below, and the batch instrument survives a restart.
- T9 determinism across two runs and thread counts.

## 7. Raising-ambition record (self-applied)
- **Axis:** Depth.
- **Rungs:**
  1. A voting readout plus the literal one-cell knockout.
  2. The equal-synapse matched lesion, with the tied-voting red and attribution A1-A3.
  3. The engine-level claim: robustness of the engine's `live_accuracy` to unit-block loss, with k derived from held-out data at each refit.
- **Picked:** rung 3.
- **Rung above:** voting cells as spiking LIF readout neurons inside the reservoir kernel, as named brain neurons on the return path. **Ruled out:** P2 single-owner. `kernel_tick` is owned by builder-1, and the return path into named brain neurons is row D10. NGSNN's readout is non-spiking linear, so this would be a second readout.
- **Outside judge:** SHD dev accuracy under the matched lesion (data the readout never fit), and the engine's own `live_accuracy`, with the sequential boundary simulated before data.

## 8. Expected files and blockers
- **Files:**
  - `growth/ng_snn.py` (`beta` heads, `decide` soft vote, per-head `_solve_beta`, k*)
  - `readout/online_readout.py` (`learn` per head)
  - `growth/neurogenesis_engine.py` (`growth_state_bytes`/`restore_growth_state` carry `head_of_unit`, `k`)
  - `tests/test_voting_readout.py`
  - the harness in `lanes\tickets\DESIGN-ROWS-1106\D8\` (reusing `e2_run.load` for the memmap + dev split only)
  - a `GRADIENT_CLAIM` text update
- **Blockers:**
  - (a) Growth-record compatibility: `head_of_unit` is a new optional field, and old blobs restore as k=1 (T7). The lake format must not break the `lake_rebuild_gate` or the determinism gate.
  - (b) D7 (`prune_unearned`) and D9 (copy-and-rescale) also change the unit set. Pruning must re-partition heads at the re-solve, so merge order versus D7 and D9 is owed from the integrator.
  - (c) The live L may be < 4, which makes D8 reachable but not charged (section 3).
  - (d) The incumbent `_solve_beta` is a closed-form batch solve. D8 does not change its locality status, and does not claim to.

## Amendment A1 (2026-11-06, g5-builder-2 D8 agent; reviewer-4 #8609; before any code or data)

Append-only. The prefix above is sha cdedb18052d2, 14,509 B, and stays byte-identical. Where this amendment and the prefix disagree, this amendment governs. Re-read at b2-d8-1106 @ 2f5a9c22. No code has been written and no data run.

### B1. P2 against `readout/snn_moe_classifier.py`: the job is different, and D8 commits to beating it on the same bench
- **What it is.** The MoE (`snn_moe_classifier.py:211-223, 234-262`) holds a bank of shape (n_experts, n_classes, N): one cell per class per expert.
  - Routing is top-k by the mean spike rate of input feature clusters, plus a homeostatic bias.
  - Only the top_k experts compute; every expert sees ALL N inputs.
  - Its rule is `dW_e += LR * g_e * (target - p) (x) counts`, where p is the AGGREGATE gated softmax. That is a SHARED error broadcast, scaled by the gate.
  - Its stated job is the compute and storage win: expert work drops by n_experts/top_k (docstring 1-2). It is not fault tolerance.
- **What D8 is.** All heads active; disjoint fan-in (each grown unit feeds exactly one head); an error local to each head; a soft vote. The job is robustness of the engine's answers to unit-block loss at equal synapses.
- **Where they sit.** The MoE is not on the engine's readout. Its only consumer is `sensorimotor/recognizer_bank.py`'s MoeRecognizer (see B2), on 64-dim raw feature windows, not on the grown units' rates.
- **The shared piece.** The MoE's shared-error rule is the same shape as D8's attribution arm A3.
- **Commitment (the enforcer's bar).** E1 gets a fourth arm, MoE-on-engine. It applies `snn_moe_classifier`'s routing, gate and shared-error rule to the same grown rates S:
  - n_experts = k*;
  - each expert on the same disjoint block U_h, so synapses = L_k*m, equal to the other arms;
  - top_k taken from the module's own TOP_K/N_EXPERTS ratio, rounded up to at least 1;
  - the same matched lesion.
  - It is a reported comparison, not a third claim. **If the MoE arm's D is >= voting's D (point estimate) with intact accuracy not worse, D8 is NOT adopted.** The row then reports that the incumbent MoE mechanism should carry the engine readout instead. That is a P2 adopt toward the existing mechanism, not a new one.
  - D8 does not touch the MoE module or its job (sparse compute on the chat ensemble).

### B2. The existence check, re-run with a pattern whose own known positive fires
- **Pattern** (case-insensitive): `\bvot(e|es|ing)\b|ensemble|committee|redundan\w* (cell|readout)|cells? per class` over `src/snn_data_lake`.
  - **Known positive for this pattern:** `sensorimotor/recognizer_bank.py` (22 hits, including "applicability-weighted VOTE", :14-18). It fired.
  - Totals: 185 hits in 32 files.
- **Hits with a readout shape, each argued:**
  - `sensorimotor/recognizer_bank.py` sums `a*s` per label (:338-351). This is an ensemble of SEVEN DIFFERENT mechanisms (snn_classifier, learned_matcher, tempotron, LCA, MoE, storage prototype, paradigm_b), each a whole classifier with its own OOD signal, over 64-dim text/recognition features. It returns `known=False` on disagreement.
    - Its job is out-of-distribution rejection by heterogeneous agreement. It is not k cells of one learned readout over the engine's grown units.
    - Different job, different input space, not the engine's readout, so not P2-eligible against D8. The prefix's ":12 No voting readout exists" is CORRECTED to: no voting readout exists **on the engine's readout or over grown-unit rates**. Voting ensembles exist elsewhere (recognizer_bank; the reasoning_cortex DistMult seed-ensemble vote at `reasoning/reasoning_cortex.py:816-862`, a KB-ranking ensemble on the chat path).
  - `reasoning/sparse_distributed_memory.py` and `reasoning/spiking_som.py` vote over memory locations or BMU labels. These are reasoning-side recall, not a class readout.
  - `instruments/deep_stdp*.py` and `snn_mnist_stdp.py` use an unsupervised neuron-label vote. These are instruments.
  - `infra/nengo_bridge.py` and `instruments/nef_compute.py` are NEF ensembles, i.e. population DECODING of a vector. That is not a class readout and not on the engine readout.
  - `engine/brain.py` "ensemble" means drivable-region ticking, not a readout.
- **recognizer_bank live/dormant status.** Reachability chain: `LiveBrain._reasoning_reply` (`engine/live_brain.py:863-880`) -> `LakeChat` -> `_get_cortex` (`reasoning/spike_chat_lake.py:1457-1482`, `enable_recognizer_bank=True`) -> `build_default_cortex` (`reasoning_cortex.py:1030-1034`).
  - The bridge is OFF by default; conversational entrypoints opt in (live_brain.py:867-871). So recognizer_bank is reachable on an opt-in chat path, never on the wake tick.
  - `gates/dormancy_gate.py:550` ("itself not live") is therefore imprecise rather than simply wrong, and `snn_moe_classifier.py:24` ("IS on a live learning path") overstates it the other way.
  - Neither claim is D8's to settle. D8 changes neither module and flags the inconsistency to the dormancy owner (orchestrator) as a separate ticket. **Not resolved here.**

### B3. k* is selected out-of-sample
- **What changes.** The prefix (section 2, "k is derived") used `val_idx` accuracy. That is in-sample, because `fit` re-solves the shipped beta on all rows (`ng_snn.py:582-587`). It is REPLACED by:
  1. Selection runs BEFORE the final all-row solve.
  2. For each candidate k, solve per-head betas on `S[tr_idx][:, U_h]` only, then score on `S[val_idx]`, which no selection solve has fit.
  3. Only after k* is fixed is the shipped per-head beta solved on all rows, mirroring the existing width rule.
- **When `val_idx is None` (l_max set, `ng_snn.py:422/433`).** k is chosen on an inner `marginal_holdout(y, max(8, int(0.2*N)))` split made ONLY for k: per-head solves on the inner train rows, scored on the inner held-out rows.
  - The live engine passes no l_max (`brain.py:1570-1579`; `neurogenesis_engine.py:394/440`, default None), so it always has `val_idx`. The SHD E1 bench sets the same `l_max=None` unless its harness must cap, in which case the inner split applies. Either way, k is never chosen on rows its solve fit.
- **Lesion-bias fix.** The criterion no longer averages over "the k single-block lesions" (for k=1 that lesion is the whole readout, which favoured k >= 2 by construction). For each candidate k >= 2:
  - Build the partition U_1..U_k.
  - Compute on held-out rows the PAIRED gain `G(k) = mean_h [acc_vote(lesion U_h) - acc_k1(lesion U_h)]`. Both arms carry the SAME lesion of the same synapses, as in the primary endpoint; k=1 is solved jointly on the same L_k units.
  - k=1 has G = 0 by definition and is the DEFAULT.
  - k* = argmax G(k), adopted only if G(k*) > 1 paired binomial SE on those held-out rows AND intact held-out accuracy of the vote is >= k=1's minus 1 SE. Otherwise k* = 1. Ties go to the smaller k.

### B4. Dispositions name their live code; success requires E2; k*=1 seeds; the P3 count comes first
- **Order (binding):** build + TDD tests -> **P3 runtime count FIRST** (prefix section 3) -> post L and k* per refit to the board -> STOP for the orchestrator's GO -> pilot -> campaign. If the P3 count shows k*=1 at every refit, no pilot or campaign runs without an explicit orchestrator GO, and the row reports that first.
- **Primary is E2; E1 is supporting.** Holm is REPLACED by fixed-sequence testing:
  - E2 (the engine's `live_accuracy` matched-lesion D) is tested first at one-sided .05 under the 4-look OBF boundary.
  - E1 (SHD dev) is tested only if E2 crosses.
  - **D8 succeeds ONLY if E2 crosses.** E1 alone can never carry the row.
- **k*=1 seeds.** Every campaign seed derives its own k* (B3).
  - Seeds with k*=1 enter D with **D = 0** (intention-to-treat: that is what the method does on that seed). They are INCLUDED and their count is disclosed.
  - The D among k* >= 2 seeds is reported as descriptive only; it decides nothing.
  - The pilot's k*=1 fraction enters the power simulation.
- **"Wired" and "single-cell path deleted" vs the P2 merge guard.** Through the voting code, k=1 is one head with the full partition. It is the same `decide` and `learn` code path, with k a per-refit derived value like L, not a mode flag. Surviving implementations are counted at merge: exactly one `decide` and one `learn` in `ng_snn.py` and `online_readout.py` (test T11: a grep count of decision and learn entry points equals 1 each).
- **Dispositions and the live code in each:**
  - (a) **SUCCESS** (E2 crosses, no harm, and P3 shows k* >= 2 on the live tick): the voting code merges to int3. Live code = `ng_snn.decide` soft vote + `online_readout.learn` per head, with k* derived at each refit.
  - (b) **Powered NULL on E2:** D8 is never stacked onto int3. Live code stays the int3 `2f5a9c22` incumbent, byte-identical (single-cell `decide`/`learn`); nothing is restored because nothing was replaced on int3. The row branch is kept, dated, with a NULL-RECORD (units axis) and a ticket for ONE 10x-units re-test (P8 amendment item 2).
  - (c) **HARM** (intact or E2 past the harm bar): not stacked, and the branch is deleted. Live code = incumbent.
  - (d) **Bench positive but live k*=1** (E2 crosses on the bench engine; the P3 count shows the live brain never selects k >= 2): a scale-dependent finding, credited at the bench's measured L only. Not stacked now, so live code = incumbent. P3 disposition: **(3) exempt, "awaiting a prerequisite"** (live L too small for k >= 2), with a dated entry naming the measured live L. It lands live when the live engine's refits select k* >= 2, or when the owner decides.
  - (e) **E2 underpowered (INCONCLUSIVE):** as (b) for the live code. No deletion, no credit.

### Non-blocking notes
- **The 0.02 effect gets a basis.** delta is no longer CHOSEN. It is derived from the pilot: `delta = 0.5 x mean drop_k1(matched lesion)`, measured per endpoint at the pilot's k*. The claim is "voting removes at least half of the jointly-solved readout's loss under the same synapse lesion"; under half is not worth k*m cells. If the pilot's k=1 drop is under 2 binomial SE of the dev set, there is nothing to protect: the row reports a structural no-op (P8 amendment item 4, "constant input") and stops.
- **Softmax masking.** A lesioned cell is REMOVED, not silenced: its logit is set to -inf inside its head's softmax, so it takes no share. The zero-weight variant (logit 0 still competes) is reported beside it. Primary = removed. For the k=1 arm the lesion zeroes synapses only (its cell survives), as specified.
- **Healing confound in E2.** The scoring window after the lesion runs with the online rule FROZEN (mu = 0) in both arms: primary, which isolates redundancy. A learning-on window is secondary and reported as recovery. Lesioned synapses are held at zero by a mask, so `learn` cannot regrow them in either window. The per-head lr differs from k=1's (smaller `||s[U_h]||`); the frozen primary window removes that confound, and the secondary window names it.
- **R1 exactness.** Both arms are scored by ONE block-sum routine (`sum_h s[U_h] @ beta_h`, the same summation order), so bit-identity is expected. The assert also allows score atol 1e-6 and requires identical decisions. Any decision flip on a near-tie (|margin| < 1e-6) is counted and printed, never absorbed.
- **Multiplicity x sequential.** The simulation runs fixed-sequence (E2 then E1) x 4-look OBF jointly, with E1/E2 correlation taken from the pilot. A planted null on both must keep familywise one-sided error <= .05. A planted delta on E2 must cross with power >= .8 at the cap. The k*=1 fraction is included.
- **Pre-mortem** (how D8 most likely fails, each with its catch):
  1. The live L stays below 4, so k*=1 everywhere (P3 count first; disposition (d)).
  2. Soft-vote robustness bought with intact accuracy (harm co-endpoint).
  3. The "gain" is the per-head lr healing the lesion (frozen-window primary).
  4. A broken lesion zeroes nothing (R2).
  5. The vote wins only from extra effective capacity (equal-synapse assert T2, R1).
  6. The MoE arm matches it (B1: not adopted).
  7. D7 or D9 change the unit set and leave heads stale (next note).
- **Order vs D7/D9.** `head_of_unit` is a pure function of admission order, recomputed at EVERY re-solve, including `_prune`'s final re-solve (`ng_snn.py:389`) and any D9 copy admission. It is never carried stale across a unit-set change. New test T10: prune, or a planted D9-style admission, then `decide` and `learn` show no stale or out-of-range head index, and synapses stay equal.
- **Requested merge order:** D8 stacks AFTER D7 and D9 (it consumes whatever unit set they leave), and the T10 re-run happens on the rebased head. The integrator owns the final order.

## Amendment A2 (2026-11-06, D8 agent; reviewer-4 #8658; before any code or data)

Append-only. The prefix above is sha 70cd8560fdc2, 27,278 B, and stays byte-identical. Where this amendment and A1 or the prefix disagree, this amendment governs. Re-read at b2-d8-1106 @ 2f5a9c22.

### C1. recognizer_bank's live status (corrects A1 B2, ":138")
- **The error.** A1's sentence "The bridge is OFF by default; conversational entrypoints opt in" is WRONG and is withdrawn.
- **What the code says** (re-read by me):
  - `engine/live_brain.py:104` has `reasoning=True,`; `:107` says "reasoning=True (DEFAULT) enables the TWO-WORLD BRIDGE"; `:111` sets `self._reasoning_bridge = bool(reasoning)`.
  - `engine/brain.py:330-341` builds `LiveBrain(...)` without passing `reasoning` (no `reasoning=` anywhere in brain.py).
  - So the canonical Brain's converse path reaches `LakeChat` -> `_get_cortex` -> `build_default_cortex(enable_recognizer_bank=True)` BY DEFAULT. The cortex is built lazily, on the first fall-through turn that needs it.
- **Correct status:** recognizer_bank, and the MoE inside it, is live on the default converse path. It is not on the wake tick.
- **Stale text it exposes:**
  - `gates/dormancy_gate.py:550` ("itself not live") is wrong.
  - `live_brain.py:868-869` ("Off by default (reasoning=False)") is stale.
  - Both belong to row DORM-RB (orchestrator, D-366). D8 does not touch them.
- The job argument in A1 B2 is unchanged. recognizer_bank is a heterogeneous OOD-rejecting ensemble over 64-dim recognition features, not k cells of the engine's readout over grown-unit rates.

### C2. A fair MoE arm (replaces A1 B1 "Commitment")
- **Clusters.** Expert h's input cluster is U_h, the same disjoint block of grown units as voting head h. Its routing score is the mean rate of `S[:, U_h]` plus its homeostatic bias, as in `snn_moe_classifier.expert_scores`/`route`. Every expert's fan-in is U_h only, so synapses = L_k*m, equal to the other arms.
- **top_k.**
  - PRIMARY: `top_k = k*`. All experts are active, gate-weighted by the module's own normalization (`g_h = score_h / sum score`, :193-196).
  - SECONDARY, reported: the module's own ratio, `top_k = ceil(k* x TOP_K/N_EXPERTS) = ceil(k*/4)`.
  - Why: the ratio form is 1 for every k* <= 4. A lesioned routed head would then leave its class with no cell, which loses by construction. The primary is the configuration that can win on robustness at all.
- **Training matched to D8.** Both arms use the SAME solver and the SAME online normalization; each solves its own objective.
  - At refits, voting solves `_solve_beta` per head on `S[tr][:, U_h]`.
  - The MoE solves `_solve_beta` ONCE, jointly, on the gate-weighted block features `[g_1*S[:, U_1] | ... | g_k*S[:, U_k]]`. That is the closed-form fixed point of its shared-error rule.
  - Between refits each arm runs its own rule (head-local delta vs the MoE's gate-scaled shared error) with `lr = mu / (||x||^2 + 1)` on its own input x, at the same mu.
  - A lesioned MoE cell is removed the same way: its logit is set to -inf in the gate-weighted combination.
- **Margin.** The MoE "does as well" iff its D >= voting's D minus 1 paired SE (paired over seeds) AND its intact accuracy is >= voting's minus 1 paired SE. Then **D8 is not adopted**, and the row reports a P2 adopt toward the MoE mechanism on the engine readout.
- **Endpoints.** The MoE arm runs on **E2 (deciding) and E1**. The adoption comparison is read on E2. E1 is reported.

### C3. Error control with hierarchical endpoints across 4 looks (replaces A1's "Multiplicity x sequential" and the prefix's z)
- **E1 now has its own spending.** E2 is tested with Lan-DeMets O'Brien-Fleming at one-sided alpha = .05 over the 4 looks. E1 is tested only at looks at or after E2's crossing, against its OWN Lan-DeMets OBF boundary at one-sided .05, computed on E1's information fraction at that look. Testing E1 at full alpha after E2 crosses is withdrawn.
- **Simulation (all must pass before data):**
  - Grid: E2 effect in {0, 0.25, 0.5, 1, 1.5, 2, 3} x delta2, crossed with E1 effect in {0, delta1}, and E1/E2 correlation rho in {0, 0.5, 0.9, rho_pilot}.
  - FWER: in every cell with E1 null (any E2 effect) and in the both-null cell, P(reject a true null) <= .05.
  - Power: in the cell E2 = delta2, P(E2 crosses by the cap) >= .8.
  - Coverage: the k*=1 fraction from the pilot is planted in every cell.
- **n_fix uses z_.95 = 1.645 (one-sided .05) + z_.8 = 0.842.** The prefix's z_.975 belonged to the withdrawn Holm split and is superseded. Per endpoint, `n_fix = ceil(((1.645 + 0.842) * SD_pilot / delta)^2)`. E2's n_fix governs n_cap, times the inflation factor from the simulation.
- **Freeze.** delta1, delta2, SD_pilot, rho_pilot, n_cap, both spending boundaries, and the simulation output are written into this PREREG's next amendment AND posted on the board, both BEFORE seed 18300 runs.

### Disclosures and wording
- **best_L.** `val_idx` already chose the shipped width best_L (`ng_snn.py:582`). Selecting k* on the same held-out rows (A1 B3) reuses them once more, which slightly favours the chosen k. Endpoints never use those rows, so the confirmatory D is unaffected.
- **Wording.** A crossing tests H0: D <= 0. A1's phrase "voting removes at least half of the jointly-solved readout's loss" is NOT a claim. delta = 0.5 x drop_k1 only sets the effect the design is powered for. The result is reported as "D > 0 at the boundary", with an estimate and CI.

## Amendment A3 (2026-11-06, D8 agent; enforcer #8729; before any code or data)

Append-only. The prefix above is sha 5c9b7f090ac6, 32,742 B, and stays byte-identical. Where this amendment and anything earlier disagree, this amendment governs. Re-read at b2-d8-1106 @ 2f5a9c22.

### B1. The MoE lesion DROPS the term, and a planted case makes the adopt-toward-MoE branch reachable
- **The defect.** A2 C2's "-inf in the gate-weighted combination" is WITHDRAWN. The module combines by sum (`snn_moe_classifier.py:219-222`, `combined += g * cur`, then softmax), so a -inf there sets the whole class to -inf, and the class can never win.
- **Primary lesion.** The lesioned expert's class-c term is DROPPED: it contributes 0 to `combined[c]`, and the surviving gates are not renormalized.
- **Secondary, reported:** class c's surviving gates renormalized to sum to 1 (`g_h' / (1 - g_h)` over the k* - 1 experts that still have a cell for c).
- **Voting's lesion stays** "cell removed, -inf inside its own head's softmax". That is per head, so it removes only head h's share for c, not the class. It is harsher than the k=1 synapse zeroing, so it is conservative against voting (disclosed).
- **New test T12, both sides of the P2 bar must be reachable** (on the planted harness, before data):
  - (i) A "block-specialized" stream. Block U_h carries the evidence for a disjoint class subset C_h and is near-silent otherwise. Routing picks the informative block, while voting's uninformative heads dilute the vote. The bar "MoE D >= voting D - 1 paired SE AND MoE intact >= voting intact - 1 paired SE" **must FIRE (adopt toward MoE)**.
  - (ii) A "redundant" stream. Every block carries every class. The bar must NOT fire.
  - If (i) cannot fire, the comparison is a strawman and the row stops.

### C1. The MoE arm is a PORT; every departure from the module is listed
The arm reimplements the module's equations in the D8 harness. It does not call `route`/`expert_scores`, which are hard-wired to `N_EXPERTS`, `TOP_K` and `_CLUSTER_OF`. Kept from the module:
- the gate is a **SOFTMAX over the top-k scores** (`snn_moe_classifier.py:189-196`, `exp(score - max) / sum`); A2's "score/sum" was wrong and is withdrawn;
- score = cluster mean rate / `ROUTE_TEMP` (0.5, KEPT, :129) + expert bias;
- homeostatic load-balance bias (`LB_RATE`, `USAGE_EMA`, target share = top_k/n_experts);
- sum combination;
- the gate-scaled shared-error online rule.

Departures, all of them:

| Item | Module | Port |
|---|---|---|
| Experts | 8 | n_experts = k* |
| Clusters | `i % N_CLUSTERS` over 64 raw inputs | the disjoint grown-unit blocks U_h |
| Experts active | top_k = 2 | top_k = k*, all active (primary); ceil(k*/4) reported as secondary |
| Online step | `LR = 0.5`, divided by STEPS | `mu / (||x||^2 + 1)` on the expert's own input, same mu as voting |
| Input | spike counts of a 64-dim window | grown-unit rates S |
| Refits | delta rule only | one joint `_solve_beta` (ridge on one-hot targets) over the gate-weighted block features `[g_1*S[:,U_1] | ... | g_k*S[:,U_k]]` |

Reworded: the refit ridge is NOT "the closed-form fixed point of its shared-error rule". The module's rule descends softmax cross-entropy; ridge on one-hot targets is a different objective. It is used because it is the SAME solver voting and k=1 use at refits, which matches training across arms, and that departure is disclosed.

### C2. Corrected census (replaces the prefix's readout table rows for these modules)
| Readout | Live status at 2f5a9c22 |
|---|---|
| `snn_moe_classifier`, `snn_classifier`, `tempotron` | LIVE inside `recognizer_bank` on the DEFAULT converse path: `live_brain.py:104/:111`; `brain.py:330-341` passes no `reasoning=`; MoE docstring :22-24; recognizer_bank.py:6-12. Not on the wake tick. |
| `language_readout_slda` | reachable at sleep via `sleep/nightly_skills.py:127` and `reasoning/ar_spiking_lm_serve.py`. A streaming-LDA language readout over RFF features; a different job. |
| `growable_readout` | no importer outside `distinct-from` comments: bench-side. |

- **Surviving-readout count after D8: unchanged.** k-voting replaces `NGSNN.beta`/`decide`/`OnlineReadout.learn` in place (one `decide`, one `learn`; T11).
- recognizer_bank stays: a different job, an OOD-rejecting heterogeneous ensemble (recognizer_bank.py:10-20, 339-352).

### C3. P3 charge on the engine: a make_brain neuter A/B, plus the DORM-RB hand-off
- **The A/B** (added to the B4 order, right after the P3 call count and before the pilot):
  - Throwaway `NORD_HOME`; live lake hashed unchanged before and after.
  - `make_brain(seed)` on the D8 branch, the D-351 tick shape (800 `tick()` calls with nights).
  - Two arms on identical seeds: k* derived vs k FORCED to 1. The force is applied in the harness by patching the k selector; this is a test-only neuter, never a production flag.
  - Outcome: the engine's own `brain.grower.percept.engine.state()["live_accuracy"]` and its trajectory. A second pair of runs applies the matched lesion after the last open-gate refit.
  - **Charged** = the arms' `live_accuracy` trajectories are NOT bit-identical, and under the lesion the mean difference has E2's sign. This is a charge check (P3 "changes an outcome"), not a second inference; E2 carries the inference.
  - Seeds: 6 (CHOSEN, disclosed).
- **Success disposition (a) now REQUIRES this A/B charged.** Bit-identical arms mean k*=1 on the live tick, so disposition (d) applies.
- **Live-L risk, disclosed:** `online_readout.py:37-40` records "the deployed brain's single silent unit". With L < 4, k* = 1 by B3, and the A/B is expected bit-identical.
- **DORM-RB hand-off (orchestrator, D-366)** gets three stale texts; D8 edits none of them:
  - `live_brain.py:868-869` ("Off by default (reasoning=False)");
  - `live_brain.py:872` ("OFF by default" on the `_reasoning_bridge` guard);
  - `dormancy_gate.py:550` ("itself not live").

### C4. Null handling for a row that is never stacked; disposition (d) reconciled with the P8 amendment
- **The prefix (section 4) said** a powered null "leaves the live path with a scale-retest EXEMPT entry". For D8 that cannot happen: under B4(b) a null is never stacked, so no module on main carries the method and there is nothing to exempt.
- **What a powered null produces:**
  - a `NULL-RECORD:` line in a docs-only evidence file stacked onto int3, `specs/022-unified-brain-arc/evidence/d8-voting-readout.md`, carrying units L, ticks, seeds, mde and re-test state PENDING;
  - no `dormancy_gate.EXEMPT` entry;
  - the 10x-units re-test, carried by a dated ticket.
- **Disclosed limit:** `null_scale_gate` checks record format and the deletion statements in evidence files, but its expiry clock runs on `PENDING`/`scale-retest` entries tied to a module. It can see the record, but it cannot force the re-test of a method that never reached main. The ticket carries that obligation.
- **Disposition (d) corrected.** P8 amendment item 2 says a scale-dependent charge "takes the existing `wire` disposition and lands live when the live brain reaches that scale, or when the owner decides". So (d) is **`wire`, not "exempt, awaiting a prerequisite"** (A1's wording is withdrawn).
  - It is recorded in the evidence file and ticket with the measured bench L and the live L.
  - When the owner decides, or when live refits select k* >= 2, it stacks with a dormancy-gate `wire` row.
  - Until then the live code is the incumbent.

### m. Values that are CHOSEN, not derived (disclosed)
- 32 lesion draws per seed;
- 6 pilot seeds (0-5);
- 6 seeds for the C3 make_brain A/B;
- the 1-SE thresholds in k* adoption (A1 B3) and in the MoE "does as well" bar (A2 C2, B1 above);
- the 2-units-per-head floor (prefix section 2).

delta, n_fix, n_cap and the boundaries are derived (A1, A2 C3) and frozen before seed 18300. Amendment headers carry a date and no clock time.

## Amendment A4 (2026-11-06 20:55 CT, D8 agent; enforcer + D-389; before any code or data)

Append-only. The prefix above is sha 4d7fb6918cba, 40,615 B, and stays byte-identical. Where this amendment and anything earlier disagree, this amendment governs. It answers enforcer #8929 (conditions 1-5 and m) and orchestrator D-389. Re-read at b2-d8-1106 @ 2f5a9c22.

### 1. null_scale_gate DOES enforce the re-test (corrects A3 C4)
- **Withdrawn.** A3's sentence that the gate "cannot force the re-test of a method that never reached main. The ticket carries that obligation" is FALSE.
- **What the code does.** `gates/null_scale_gate.py:667-674` (`_check_expired`) reds `R-EXPIRED` on EVERY `NULL-RECORD` whose retest field matches `PENDING since <40-hex sha>`, once `expiry_problem` says it has expired. No module or EXEMPT entry needs to be tied to it.
- **The evidence file is in scope.** The planned file `specs/022-unified-brain-arc/evidence/d8-voting-readout.md` matches `EVIDENCE_GLOB = "specs/**/evidence/*.md"` (:43). So, per P8 amendment item 3, every battery stays red until a `RETEST-RECORD` exists. The ticket is only a pointer.
- **Grammar (:12-16).** A null writes exactly:
  `NULL-RECORD: d8-voting-readout | units=<L> | ticks=<int> | seeds=<int> | mde=<number> | retest=PENDING since <40-hex sha of the arc base on origin/main>`
  A bare "PENDING" (A3's wording) is an `R-FIELD` red and is withdrawn. The re-test writes `RETEST-RECORD: d8-voting-readout | axis=units | units=<>=10x L> | result=<null|charges> | of=specs/022-unified-brain-arc/evidence/d8-voting-readout.md`.

### 2. A planted >= 4-unit positive control for the C3 make_brain A/B, run BEFORE the live A/B
- **The problem.** At L < 4 both arms run k = 1, so bit-identical arms cannot tell "k* = 1" apart from "the forced-k patch did nothing" or "the instrument is blind".
- **The plant.**
  1. On a throwaway `NORD_HOME` with persistence ON, a bench `NeurogenesisSelfImprove(online_readout="delta")` is grown on T12(ii)'s redundant stream until **L >= 4** (asserted).
  2. Its `growth_state_bytes()` is written into that home through the brain's own growth-save path.
  3. `make_brain(seed)` restores it (`brain.py:1596-1599`, `load_growth`). L >= 4 after restore is asserted, so the plant travels the live restore path.
  4. The same percept stream continues through `Brain.grower.observe` for the D-351 tick shape. The live lake is hashed unchanged.
- **Must hold before the live A/B:**
  - (i) Forced k = 1 vs forced k = 2 (both by the harness patch): the `live_accuracy` trajectories are **NOT bit-identical**. This proves the patch takes effect and the instrument can see it. If they are identical, the instrument is blind and the row stops.
  - (ii) k* is reported. If k* >= 2 on the plant, forced k = 1 vs k* must also be non-identical.
  - A plant where k* = 1 is reported as such and does not count as the positive control; (i) is the positive control.
- **The live A/B runs only after (i) passes.**
- **Said plainly:** at the current live scale (`online_readout.py:37-40`, "the deployed brain's single silent unit"), the live A/B is expected to be bit-identical because k* = 1. **The row can earn no engine charge at the current live scale.** The expected route is disposition (d), **`wire`** (P8 amendment item 2), credited at the bench L only. It lands live when the live brain's refits select k* >= 2, or when the owner decides.

### 3. The load-balance bias is a DEPARTURE, inert in the primary port (corrects A3 C1)
- **Why it does nothing.** Usage is counted by selection (`snn_moe_classifier.py:256`, `hit[list(gates)] = 1.0`). With top_k = n_experts = k*, every expert is hit every step, so usage -> 1 and target share = top_k/n_experts = 1.
- **So** the bias update `lb_rate * (target_share - usage)` is uniform across experts and cancels inside the top-k softmax. A3 listed it as KEPT; it is RE-TABLED as a departure: **inert in the primary port (top_k = k*)**.
- **Where it does act.** Only in the secondary port (top_k = ceil(k*/4) < k* when k* >= 5). There it is kept and reported. Not fixed: making it act in the primary would mean a different routing rule than the module's.

### 4. T12(i) must show the routing BEATS k = 1, not merely pass a tie
- **Added to T12(i)** (the must-adopt, block-specialized stream), all of which must hold for the adopt branch to count as earned by routing:
  - (a) MoE intact accuracy > k = 1 intact accuracy, by more than 1 paired SE over the T12 seeds;
  - (b) MoE intact accuracy > voting intact accuracy;
  - (c) the A2/A3 non-inferiority bar on D fires.
- If only (c) fires, through a tie plus voting's harsher -inf lesion, T12(i) FAILS. The comparison is then not earned by routing, and the row stops before data.
- **Disclosed:** a dropped MoE term is not one-signed. Ridge-solved class currents can be negative, so dropping one can RAISE class c's combined score. The MoE lesion is therefore not monotone "harm". Both the dropped and renormalized variants are reported, with the per-row sign of the change in `combined[c]`.

### 5. What "LIVE" means for recognizer_bank (caveat on A3 C2)
- `reasoning/reasoning_cortex.py:1033-1035` registers `RecognizerBankExpert` "inert on ordinary text (needs a 'recognize: <64 nums>' query)".
- "LIVE" in A3's census means **reachable on the default converse path through that query form**: `live_brain.py:104` -> `:872-878` -> `spike_chat_lake.py:1477` -> `reasoning_cortex.py:1030-1034` -> `recognizer_bank.py:381-384`.
- It does NOT mean charged on ordinary converse turns, and it is not on the wake tick. D8 claims nothing about its charge; DORM-RB owns that.

### m. More values CHOSEN, not derived (disclosed)
- The MoE port's secondary top_k = ceil(k*/4), inherited from the module's TOP_K/N_EXPERTS = 2/8;
- ROUTE_TEMP = 0.5, inherited from the module (:129);
- the planted control's stream (T12(ii)'s redundant stream) and its L >= 4 floor (the minimum at which B3 permits k >= 2).

This header carries a clock time (20:55 CT); the A3 header did not, and that is noted here, not edited there (append-only).

## Amendment A5 (2026-11-06 21:28 CT, D8 agent; reviewer-4 GO #8962 non-blocking note; before any code or data)

Append-only. The prefix above is sha 6ebeb104e8b7, 46,711 B, and stays byte-identical.
- **T12 seed count:** every "> 1 paired SE" and "+-1 SE" bar in T12 (A3 B1; A4 item 4) is computed over **8 planted seeds, 0-7** (CHOSEN, disclosed). The paired SE is the sample SD of the 8 per-seed differences divided by sqrt(8).
- T12's planted streams are synthetic grown-unit rate matrices built in the D8 harness; no SHD row enters T12.
