# D3 PREREG: a pool-level adaptive threshold `thr = mean|drive| / k` replaces `KernelLsmPool.THR`

Row D3 of DESIGN-ROWS-1106 (owner D-352; design-study idea #3, SpikingBrain `dynamic_spikes`). Author: row agent D3
for g5-builder-3. Worktree `D:\AI-project\lanes\d3-1106`, branch `claude/d3-1106`, base int3 `2f5a9c22`. PHASE 1:
no src edit made. Probes (read-only, CPU, under 15 s each, outputs in this folder): `probe_k_basis.py/.out`,
`probe_red.py/.out`, `probe_k_engine.py/.out`. These probe numbers are EXPLORATORY and fix the basis only. The
confirmatory runs below use fresh DEV seeds 200..215 that no probe has seen.

## 0. Line re-derivation (the orchestrator cited 98, 550, 594, which come from a stale graph)

In this worktree at `2f5a9c22` (`src/snn_data_lake/reservoir/recurrent_pool.py`, 1828 lines):
- `LSM_THRESH = 1.0` is at **L99**. It is NOT replaced. `check_r_b0_lsm` (L1041-1066) asserts
  `LSM_THRESH == spiking_ssm.THRESH`, `LsmPool` (L491-528) is the g1 reference, and L520 uses it for the noise kick.
- `THR = LSM_THRESH` is at **L577** (class attribute of `KernelLsmPool`, L554).
- The `thr` array is written at **L626** (`_start`: `state.arrays["thr"][:] = self.THR`). It is read by the kernel at
  `kernel_tick.py:220,230` (`can_fire = (v[m] >= thr[m]) & ~gated`). `v` is float32, synaptic accumulation is int64.
- Other `thr` consumers: `policy_of` L872 (`"thr": float(np.float32(cls.THR))`) and `_FloatTwin.step` L1180
  (`fired = v >= self.THR`, the R-b3 float-accumulation red twin).
- `fingerprint()` L841-854 already CRCs EVERY `state.arrays` entry, `thr` included.
- Constructor `__init__` is L582-601 (the orchestrator's "594" is its signature end).

## 1. Engine part + engine outcome (D-353, P4d)

- **Part:** the LIQUID RESERVOIR, the engine's second network. Its live host is `KernelLsmPool`, built for the engine by
  `instruments/g5_readout_cells.py:702 pd_pool` (`make_pool("lsm", PD_POOL_CONFIG, seed, form, window=0)`,
  `PD_POOL_CONFIG = {k: 8, w: 0.25, lambda: 0.9, g: 4, T_in: 1}`). It is read through
  `pool_features -> g5_part_d_cells._Drive.walk -> learner` by `readout/posed_problem.PosedActor`, which the brain
  constructs (`engine/brain.py:5538`).
- **The engine outcome if D3 works:** the reservoir's activity, which drives the readout neurons that return to the
  brain, keeps its information content when the drive scale moves (input gain, grown or transported rows, joined units)
  instead of going silent or collapsing to a sign code. **Engine-level read (E2):** PosedActor held-out accuracy on the
  taught problems with a test-time input-gain shift (x0.3, x3), adaptive against constant, plus non-inferiority at the
  unshifted operating point.
- **Honest limit:** today's live engine has no natural drive-scale shift. The PD encoder scale is fixed and
  `transported_encoder` (L208) norm-matches transported rows to the random rows. At the operating point (gain 1, k
  matched below) the adaptive and constant pools have the same mean threshold in expectation. So the engine-level
  difference is reachable only under a CONSTRUCTED shift, or later through growth and transport changing the drive scale.
  The pool-level gain at gain 1 in probe 2 (section 4) came from a synthetic stream, not the engine's percepts.
- **Fallback (P4d binds it, P8 item 5 does not):** the reservoir is owner-drawn and is never deleted. On a null or a
  harm, D3's implementation is REVERTED (L577 `THR = LSM_THRESH` restored, the helper removed), it is not claimed, a
  NULL-RECORD with its scale is written, and the owner decides.

## 2. Exact scope (P2-aware; D2 and D11 collisions)

**Changes, all in `src/snn_data_lake/reservoir/recurrent_pool.py`:**
1. **L577-580** (class attributes): `THR` stays as the initial and anchor value. Two attributes are added:
   `THR_K_BITS = 16` and `THR_K_Q = 43186` (k = 0.65896 in Q16, see section 6). This is above D11's 595-637 range.
2. **L687-693** `KernelLsmPool.step`: before `self._kt.tick(ext_q)`, call a new method `_adapt_thr(ext_q)` (inserted
   at about L694). The method:
   - `S = sum over partitions p of sum over members m of |acc_p[m] + ext_q[m]|`, all int64. Each partition's partial
     sum covers its own members only (the single-writer layout). The partial sums are added in partition order into one
     int64. Integer addition is order-free, so S is independent of P and of the thread count.
   - `thr_q = max(1, (S << THR_K_BITS) // (self.n * THR_K_Q))`. Rounding is floor, by integer division. The floor of 1
     quantum stops a zero drive from setting thr to 0, where `v >= 0` would fire every unit; 1 quantum is the smallest
     positive value the host can represent, so it is not a picked number.
   - The rule refuses (raises) if `thr_q >= 2**24`, the float32 exact-integer bound, so `thr_q / 2**frac_bits` stays
     exact.
   - `state.arrays["thr"][:] = np.float32(thr_q / 2**self.frac_bits)`.
   - It reads `_acc` BEFORE the tick because `_propagate` zeroes it (`kernel_tick.py:226`). `step` is single-threaded
     around `tick`, so no thread writes `thr` concurrently. The rule is instantaneous: this tick's |drive| only, no
     running mean, and **no new state**.
3. **L857-873** `policy_of`: `"thr"` becomes `"thr_rule": "pool_mean_abs_drive"`, `"thr_k_q"`, `"thr_k_bits"`, and
   `"thr_init": float32(THR)`. The threshold is now derived and is no longer a policy constant.
4. **L1168-1183** `_FloatTwin.step`: it mirrors the same `_adapt_thr`, using `rint(delivered * 2**fb) + ext_q` as the
   twin's integer drive. R-b3's float red then differs from the host in its accumulation ORDER alone. Without this
   change, a constant-threshold twin would confound the red with a second difference.
5. Docstring prose at L561 ("threshold 1.0") and L571-573 is updated to name the rule.
6. A new test file `tests/test_d3_adaptive_threshold.py`.

**Not changed:** `LSM_THRESH` (L99); `LsmPool` / g1 (L491-528); `check_r_b0*`; `_start` (L624-637), whose init stays
`thr = THR` and is overwritten by the first tick; `_tick` / observer (L473-477, D11's); the mask and draw code
`_lsm_draw` / `join_stream` / `_dale` (L306-337, D2's); `kernel_tick.py`; both gates; all brainstem files.
**D11 overlap (D-354): none.** D3 touches L577-580, L687-694, L857-873 and L1168-1183. None of these is in
474-477 or 595-637, and the threshold does NOT need to live inside `_start` or `_tick`.

## 3. P2: tree check and the one-survivor rule

Tree check: `git.exe grep` over `origin/main` and `2f5a9c22` for
`adaptive.?thresh|homeostatic|intrinsic.?plasticity|criticality.?regulat|thr_adapt|dynamic_spikes|threshold_adapt`.
Both revisions return the same 40+ files. `git.exe diff --stat 2f5a9c22 origin/main -- reservoir/ plasticity/` is
empty. Positive control: `git.exe grep -c LSM_THRESH 2f5a9c22 -- recurrent_pool.py` returns 4, so the grep fires. The
`arrays["thr"]` writers are `determinism_gate:85`, `replay_gate:196`, `h01_ingest:1468`, `kernel_tick:334,394` (all
constant fixtures) and `recurrent_pool:626`. **None of them adapts the pool's `thr`.** `graph-exists.js` returned no
adaptive-threshold implementation on this pool.

| Existing mechanism | Its job | Verdict |
|---|---|---|
| `growth/alif_neuron.py` | Per-unit, spike-triggered, slow (tau_a 200) threshold rise; SFA / working memory; float; growth zoo | Distinct mechanism (own spikes, not population drive) |
| `plasticity/intrinsic_plasticity.py` | Per-neuron Triesch gain/bias, learned toward a rate distribution; on the R-STDP stack | Its "input-scale invariance" overlaps this row's GOAL. Distinct because it is slow, learned, per neuron, float, and not on this pool |
| `plasticity/homeostatic_scaling.py` | Slow multiplicative SYNAPSE rescaling to a rate set-point | Distinct (synapses, set-point) |
| `reservoir/criticality_regulator.py` | Slow integrator on ONE inhibitory-gain knob of ITS OWN side pool (n=64), branching ratio | Closest by job (regime control). Not on `KernelLsmPool`, which has no input port for it |
| `faculties/divisive_normalization.py` | Instantaneous r_i = d_i^n / (sigma^n + sum d^n), float, rate level; live at `autonomous_loop:1271` | **Closest by math.** D3 is that primitive with n=1 and sigma=0, applied at the threshold, in integer. Open question Q2 |

D3 replaces only the constant `KernelLsmPool.THR`. That constant has no unique capability to port. Its one property,
the threshold equal to the spiking_ssm source, is kept by `LSM_THRESH` and R-b0 on `LsmPool`. Retirement step: L577's
constant stops being the live threshold in the same commit, so no flag or mode switch survives. The constant arms below
live only as test/instrument subclasses (the `_FloatTwin` pattern), never as a host option. In phase 2, each sibling
named by the src hook gets a `# distinct-from:` marker giving the difference in the table, and every marker is reported.

## 4. P8: criterion, reachable RED, control, attribution

**E1 (pool level, primary, CPU).** The endpoint is memory capacity MC = sum over d = 1..5 of R^2 for a ridge readout
(lambda 1e-2) of a scalar x(t-d) from the spike raster. Training uses the first half of 600 ticks and scoring the
second half. The input is the frozen stream of `probe_red.py`: x(t) ~ U(0,1) times one fixed 64-pattern, on the
engine's `PD_POOL_CONFIG` pool, at gains G = {0.1, 0.3, 1, 3, 10}. The arms, all on identical streams:
- `adapt`: the method.
- `const`: the incumbent, thr = 1.0.
- `cmatch`: neuter-A/B. A constant thr equal to the adapt arm's MEASURED mean thr at the same gain and seed. It keeps the
  scale and removes the tick-level adaptation.
- `cfix`: a constant thr equal to the adapt arm's measured mean thr at gain 1, used for every gain. It removes both.

**Criteria (one-sided, paired by seed):**
- **C1 (the row's claim):** the per-seed mean over G of (MC_adapt - MC_const) > 0.
- **C2 (attribution, the control that is not the method):** the per-seed mean over G of (MC_adapt - MC_cmatch) > 0.
  C2 credits the per-tick rule. (MC_cmatch - MC_const) credits scale tracking alone. If C1 passes and C2 fails, a
  global threshold rescale would do the job and D3's per-tick rule is not credited.
- **Non-regression:** at gain 1, MC_adapt >= MC_const - MDE.

**RED (reachable, constructed, recorded).** `probe_red.out`: at gain x0.01 the constant-THR pool is SILENT (rate
0.0000 on 4/4 seeds, MC 0.000). As drive grows it drifts toward a sign code (rate 0.48 and MC 0.023 at x100; it cannot
saturate past about 0.5 because W_in is signed). The probe's adaptive arm (k 1.889, the pre-engine basis) held MC 0.63
to 1.47 over x0.1 to x100. Disclosed: the adaptive arm also fails at x0.01 (MC 0.044) because recurrent spike current
does not scale with input gain, so no claim is made below x0.1.

**Probe (exploratory, k = 1.889, mean +- seed sd, n = 4):**

| Gain | adapt | cmatch | cfix | const |
|---|---|---|---|---|
| 1 | 1.18 +- 0.10 | 0.42 +- 0.19 | 0.42 +- 0.19 | 0.34 +- 0.11 |
| 3 | 1.07 +- 0.13 | 0.10 +- 0.03 | 0.29 +- 0.06 | 0.17 +- 0.05 |

**E2 (engine level, D-353):** PosedActor held-out accuracy, adapt against const, with the test-time x scaled by 0.3 and
3 in a harness wrapper of `pool_features`. Teaching is at gain 1. Non-inferiority is required at gain 1. The
`cmatch` neuter is repeated for attribution.

**Fallback:** if C1's RED does not fire, the row is not built (deleted, not weakened). On a null for C1, C2 or E2,
section 1's P4d revert applies, with a NULL-RECORD: 256 units, 600 ticks per run, seeds n, mde, re-test axis = units
(capacity). The P8 amendment's 10x re-test axis is units, 256 -> 2560, and the owner decides.

## 5. P3 runtime-use check (D-351 method)

On a throwaway brain home (`brain_run.py`'s `throwaway_home` / `assert_not_live_home`), make_brain(seed) and pose one
taught problem so PosedActor builds `pd_pool`. Run cProfile over N brain ticks.
- **Known positive (the detector must fire first):** `KernelLsmPool.step` shows up in the same profile. As a second
  positive, `pool._kt.state.arrays["thr"]` after a tick differs from 1.0, and it reads 1.0 under the `const` twin.
- **Claim:** `KernelLsmPool._adapt_thr` ncalls equals `step` ncalls, both greater than 0.
- If PosedActor is not on the live tick of a throwaway brain, D3 is reachable but not charged. That gets reported, not
  hidden.

## 6. P1: numbers and their bases

- **k = 0.65896 (Q16 43186).** It equals mean|drive| on the ENGINE's own percepts at gain 1 divided by LSM_THRESH. The
  measurement (`probe_k_engine.out`) used pd_pool `carry` mode, every taught problem's teach texts (220 percepts per
  seed) and DEV seeds 100..103: mean|drive| 0.65896, seed sd 0.00564, constant-THR rate 0.149. The basis is
  rate-neutrality in expectation against the incumbent at the operating point, so that E1 and E2 measure adaptation and
  not a threshold-level change. Choosing the threshold LEVEL (the k sweep) is D13's knee, not D3's.
  - The input distribution moves k: random patterns gave 1.889 (`probe_k_basis.out`) and the scalar stream gave about
    0.99. E1 therefore uses the engine k and reports the arms' measured mean thr.
- THR_K_BITS = 16: k's relative quantization error is below 2e-5, well under the seed sd of k (0.9%).
- **Sample size, E1:** sequential. Looks at n = 4, 8 and 16 fresh seeds (cap 16), Pocock one-sided nominal alpha
  0.0221 per look (total 0.05), futility stop if the mean difference is <= 0 at look 2. Basis: probe seed sd of MC
  0.10 to 0.19 and a paired difference sd of about 0.2 (conservative). MDE at n = 4 (one-sided .05, power .8) is about
  (2.35 + 0.98) x 0.2 / 2 = 0.33. MDE at n = 16 is about 0.15.
- **Sample size, E2:** variance is unknown. A 4-seed pilot measures accuracy sd under each arm, the seeds then come from
  a power calculation for the pre-stated effect (accuracy-drop difference >= 0.05 at x0.3 / x3), and the run follows
  the same sequential rule. Nothing is set by habit.

## 7. Runs

| Run | Hardware | Time | Peak RAM | Who |
|---|---|---|---|---|
| E1 | CPU | about 1 to 4 min | under 1 GB | Me, phase 2 |
| Determinism (`check_r_b3`, hosted (1,1)/(8,1)/(8,4)) and the tests | CPU | minutes | | Me |
| E2 (PosedActor learner; the torch learner may use the GPU) | Likely GPU | Unmeasured; pilot first, estimated 10 to 30 min | | Integrator's queue |
| P3 profile | CPU | about 2 min | | Me, on a throwaway home |

Gate coverage of the new rule, stated plainly:
- `check_r_b3` exercises it across P and threads, with the float red mirrored.
- `fingerprint()` and `replay_gate.capture` (used by `posed_problem.state_dict`) already carry `thr` and `_acc`, so a
  snapshot holds everything the rule reads.
- **`gates/determinism_gate.py` and `gates/replay_gate.py` do NOT exercise D3.** They build raw KernelTicks with
  `thr = 1.0` (`determinism_gate.py:85`, `replay_gate.py:196`). Adding a KernelLsmPool arm to each is Q4.
- The phase-2 test adds a snapshot, restore and continue byte-equality at P = 8, T = 4, with a re-seeded divergence
  control.

## 8. Raising-ambition (self-applied)

- **Rung picked:** a pool-level, integer, instantaneous adaptive threshold, credited on gain-swept MC with a neuter
  that splits scale tracking from per-tick adaptation, and judged at the engine level by PosedActor accuracy under a
  gain shift.
- **Rung above:** a per-partition or per-unit local threshold, or a k that learns (a homeostatic integrator on rate).
  - Per-partition was ruled out by R-b3's cross-P equality: `R_B3_HOSTED` includes P = 1 and P = 8, and a partition
    mean differs between them (Q1).
  - A learned k was ruled out by P2: a rate homeostat is intrinsic_plasticity's and criticality_regulator's job, and it
    would be a second tuning rule.
- **Above that:** credit through the G9 engine-works campaign. Ruled out by P4d: G9 is counted once, by its own
  campaign.
- **Outside judge:** D13's knee instrument (another agent) and the policy-enforcer lane.

## 9. D13 hand-off

D13 gets the following:
1. The constant arms as test subclasses (`_ConstThrTwin(thr)`), keyed by the threshold value.
2. The adaptive pool with `THR_K_Q` as the only knob, sweepable via a subclass attribute.
3. One record per (arm, k or thr, gain, seed): `{spike_rate, mean_thr, thr_sd_ticks, mc, posed_acc (when E2 exists),
   ticks, units, P, frac_bits}`.
4. The pairing rule: the constant arm whose spike rate matches the adaptive arm's at each gain. That is D13's "same
   spike budget by a global threshold shift" control.

D13 needs to tell D3 the accuracy endpoint it uses. If that is not MC or PosedActor accuracy, D3's records add it.

## 10. Pre-mortem

1. The engine has no natural gain shift, so E2 at the operating point is a tie and D3 is honestly uncredited at the
   engine level (P4d revert).
2. C1 passes but C2 fails because a constant at the right level does as well. Then a global rescale (D13's control)
   wins and the per-tick rule is the wrong mechanism.
3. thr_t tracks x(t) itself, so the threshold leaks the current input amplitude. The MC delays d >= 1 avoid scoring
   that leak, but a reviewer may still call the gain an artefact; the cmatch arm is the guard.
4. The policy_of change breaks replay of recorded bindings that carry `"thr": 1.0` (R-b7), which Q3 must rule on, or
   their replays are refused.
5. P2: a reviewer rules D3 a divisive_normalization duplicate (Q2), and the work becomes a merge, not an add.

## Open questions for g5-builder-3 before GO (Q1 and Q2 block)

- **Q1 (blocks):** "partition-level" against R-b3. I propose ONE pool-level threshold reduced from partition-owned
  int64 partial sums, which holds equality across P and threads. A true per-partition mean breaks `check_r_b3`'s
  P = 1 / P = 8 equality. Rule which.
- **Q2 (blocks P2):** is D3 a merge with `faculties/divisive_normalization.py` (n=1, sigma=0, at the threshold) or
  distinct (integer, threshold-side, on the reservoir)?
- **Q3:** `policy_of` changes the host policy. How are recorded bindings with `"thr": 1.0` handled (refuse, or policy
  versioning)?
- **Q4:** add KernelLsmPool arms to `gates/determinism_gate.py` and `gates/replay_gate.py`? Those are edits outside the
  row file. Without them, the only coverage is `check_r_b3` plus the posed_problem round-trip and my test.
- **Q5:** is a test-time input-gain shift an acceptable CONSTRUCTED red for the engine read (E2), given that the live
  engine has no natural shift? Who runs E2 (GPU queue)?
- **Q6:** k = 0.659 matches the incumbent's rate at the operating point. D13 owns the level. Confirm.
- **Disclosure (rule 4):** one non-probe `python` call (system python, editing probe_red.py in this folder) ran before
  its lock re-check. The lock files were absent in the checks immediately before and after it. All three probes ran
  after a fresh check.

## A1 builder rulings (before GO)

Appended 2026-11-06 at g5-builder-3's rulings. The text above is unchanged: its sha256 prefix is `0638ab87829f` over
18767 bytes. Where a ruling below changes a statement above, the ruling governs.

**Q1: one pool-level threshold, built from partition-owned integer sums. This is a FORCED DEVIATION from the brief.**
The brief (DESIGN-ROWS-1106.md:36 and design-study idea #3) says "partition-level".
- The DETERMINISM CONTRACT outranks that wording here. `check_r_b3` (recurrent_pool.py:1206) runs the hosted pool at
  every setting in `R_B3_HOSTED = ((1, 1), (8, 1), (8, 4))` (L114) and requires the final state and the percept-boundary
  chain to be equal across them (L1216-1241).
- A per-partition mean gives P=1 and P=8 different thresholds, which turns R-b3 red for the wrong reason.
- Each partition sums |acc_p + ext_q| over its own members in int64. The partial sums reduce to ONE int64 S, and S gives
  ONE threshold. The result is identical across P and across thread counts.
- g5-builder-3 is informing the orchestrator.

**Q2: DISTINCT from `faculties/divisive_normalization.py`. This is provisional, and g5-reviewer re-derives it.**
- **(a) Live callers.** `git.exe grep "divisive_normalization|DivisiveNormalization" 2f5a9c22 -- src tests` returns
  exactly four sites besides the module itself:
  - `__init__.py:681,799`: name lists only.
  - `instruments/eligible_circuit_census.py:767`: a prose string.
  - `engine/autonomous_loop.py:1271,1275`: the one live caller, `_attend` (L1261-1290).
  - `_attend` normalizes four scalar modality energies (visual, temperature, audio, distance; L1278-1284). The result
    feeds the ReticularGate attention mask and `_attn_gain` on the AutonomousArm learner's percept.
  - The reservoir's path is `pd_pool -> pool_features(pool, text) -> pool.percept(x)` (g5_readout_cells.py:702-736).
    It encodes text with `inseparable_mapping.code` and never reads `_attn_gain` or `_dnorm`.
  - Verdict on (a): divisive_normalization is NOT on this pool's path.
- **(b) Arithmetic.** `DivisiveNormalization.normalize` (divisive_normalization.py:40-44) is Python float math:
  `d**n`, then `sigma**n + sum(p)`, then a division. Under the contract its float sum depends on order, and it carries no
  fixed point. D3's rule is int64 S, then floor division by `n * k_q` (Q16), then one exact int-to-float32 map, which
  the contract requires of the substrate tick.
- **(c) Job.** divisive_normalization normalizes the RESPONSE of four attention channels inside a faculty
  (`r_i = d_i^2 / (0.25 + sum d^2)`, sigma 0.5 and n 2.0 at L37). D3 sets the SPIKE THRESHOLD of 256+ reservoir
  neurons, and it never rescales a response.
- **Fallback, written now:** if g5-reviewer finds divisive_normalization on the pool's path, D3 becomes a MERGE.
  1. One integer pool-sum primitive is built that both callers use: D3 at n=1 and sigma=0 at the threshold, and
     `_attend` at its own n and sigma.
  2. The float `normalize` is retired after an A/B on `_attend`'s four drives shows equal masks.
  3. Exactly one survives.
- A `# distinct-from: faculties/divisive_normalization.py -- ...` marker carrying (a) to (c) goes on `_adapt_thr`, and
  it is reported.

**Q3: OPT-IN. This supersedes section 2 item 3 and section 3's "no flag or mode switch survives".**
- Policy field `thr_rule`, values `"const"` (the default) or `"adaptive"`.
  - `"const"` keeps L577's `THR` as the live threshold, byte-identical to today.
  - `"adaptive"` runs `_adapt_thr` with `THR_K_Q`.
- `policy_of` gains `"thr_rule"`, and `"thr_k_q"` / `"thr_k_bits"` for an adaptive host only. `"thr"` stays.
- A recorded binding that has `"thr": 1.0` and no `thr_rule` reads as `"const"` and restores unchanged.
- An adaptive binding records `thr_rule` and `k_q`. Restoring onto a host with a different rule or k_q is REFUSED
  (raise), never switched silently. The refusal sits where host policy is compared: `lineage_policy` / `host_policy`
  equality, plus `readout/posed_problem.py`'s state_dict "pool" block, which gains the field.
- **D11 constraint:** the opt-in is NOT a new `__init__` keyword, because the constructor body L595-601 is in D11's
  595-637 range. It is a class attribute `THR_RULE = "const"` (L577-580) plus a method
  `use_adaptive_threshold(k_q=THR_K_Q)`, inserted after `step` near L694. The method:
  - is refused after the first tick (`self.count > 0` or `tick_index > 0`);
  - sets the instance's rule;
  - updates `self.boundary` if one is recorded, so `params_fingerprint` and policy stay consistent.
  The opt-in callers (the verdict run, and PosedActor's adaptive arm via a harness wrapper of `pd_pool`) call it right
  after construction.
- **P2 debt, disclosed:** until the default is ruled on the verdict, two threshold rules are reachable on one host. This
  is the additive state P2 forbids, held open by ruling with an exit: the verdict either flips the default and deletes
  `"const"`'s live use, or reverts D3 under P4d.
- **P3 consumer until then:** the verdict run plus PosedActor's opt-in arm.
- **Scope added by this ruling:** `readout/posed_problem.py` (the state_dict "pool" block, about L126-135, records
  `thr_rule` / `k_q`, and restore refuses a mismatch).

**Q4: yes. Gate arms land FIRST as a separate preceding change (gate before rule).**
- **Change A**, its own diff, before any D3 code. In `gates/determinism_gate.py` and `gates/replay_gate.py`, add a
  KernelLsmPool arm. Both arms run at a constructed fixed P (8) with threads (1, 4), on the CONSTANT-threshold pool.
  - determinism_gate: spike trains and end membranes must be byte-equal across threads. The red fires first:
    `_FloatTwin` order arms on the same pool must diverge.
  - replay_gate: snapshot mid-run via `capture`, `restore`, then continue byte-identically. The red fires first: a
    re-seeded divergence control on the pool must differ.
  - Both reds are shown firing on the constant-threshold pool, with their rc recorded, before Change B.
- **Change B** (D3) then reuses the same arms with `use_adaptive_threshold()`. The gates must stay green with the reds
  still firing.
- Those arms are the new coverage. Section 7's "do NOT exercise D3" is replaced by this.

**Q5: yes.** The constructed red for the engine read (E2) is a test-time gain shift of x0.3 and x3, plus no regression
at x1.
- **Pilot:** 4 DEV seeds, run by me on CPU. It measures the accuracy sd of each arm (const, adaptive, cmatch) and the
  minutes per seed.
- **Integrator queue job E2-full:** "D3 E2 PosedActor gain-shift verdict". Arms: const, adaptive, cmatch. Shifts: x0.3,
  x1, x3. Seeds: from the pilot sd, by power for an accuracy-drop difference of at least 0.05, with the sequential rule of
  section 6 (cap 16). GPU. Estimate 30-60 min, a planning number that the pilot replaces with a measured one before the
  job is queued.

**Q6: confirmed.** k = 0.65896 (Q16 43186) matches the incumbent's mean rate, so the test isolates adaptation.
Threshold-LEVEL questions belong to D13's knee (accuracy at matched rate). D13's knee is reported beside D3's verdict but
does not gate D3's merge.

**Rule 4 lapse:** kept as written in the open-questions section above.

**D-354 (restated):** D11 owns `_tick` L474-477 and `_start` L595-637 and merges first. D3's ranges after these rulings:
- recurrent_pool.py L577-580 (class attributes);
- recurrent_pool.py L687-694 plus the new `_adapt_thr` and `use_adaptive_threshold` after `step`;
- recurrent_pool.py L857-873 (`policy_of`) and L1168-1183 (`_FloatTwin.step`), plus the docstrings at L561 and L571-573;
- `readout/posed_problem.py` (the state_dict "pool" block);
- the two gate files (Change A);
- the new test file.

None of these is in 474-477 or 595-637.

## A2 merge disposition and D13 requests (orchestrator D-360; D13 PREREG A1), written before any data

Appended 2026-11-06. Bytes 0..26525 are unchanged: the original text keeps sha12 `0638ab87829f` (18767 bytes), and the
file after A1 had sha12 `f283aecdad67` (26526 bytes). A2 governs wherever it differs from A1's Q3.

**Pool-level threshold and gate-before-rule (Change A, then Change B):** ACCEPTED by D-360.

**`thr_rule` is opt-in DURING THE EXPERIMENT ONLY. Nothing ships with a flag.**
- A1 Q3's "Flipping the default is a later ruling" and its "P2 debt held open" are SUPERSEDED.
- `use_adaptive_threshold()` and the `"const"` value exist only on the experiment branch, so that the verdict run and
  D13's sweep can use one host.
- A flag that ships default-OFF would be P3 dormancy plus P2 two-mechanisms. So no shipped flag.

**MERGE DISPOSITION (pre-registered; the verdict is section 4's C1 + C2 on E1, plus A1-Q5's E2):**
- **PASS** (the red fires, C1 and C2 pass, E2 shows no regression at x1 and is better under the x0.3/x3 shift): the
  adaptive rule becomes THE host threshold, and constant THR is RETIRED in the same row, as ONE change set. In order:
  1. **Port and re-point first (P2).** Constant THR's unique capabilities and where each goes:
     - (i) R-b0's source-threshold equality (`check_r_b0_lsm` L1041-1066, `LSM_THRESH == spiking_ssm.THRESH`). It
       guards `LsmPool`, the g1 float reference (L491-528), not the host, so it stays untouched. `LSM_THRESH` stays
       as R-b0's anchor and as the adaptive host's INITIAL `thr` before tick 1 (`_start` L626, which D3 does not edit).
       An initial value and a reference constant are not a second threshold rule.
     - (ii) The fixed-threshold fixtures in `kernel_tick.py:334,394`, `determinism_gate.py:85` and `replay_gate.py:196`
       build raw KernelTicks, not the pool. They test the kernel's arithmetic, and the kernel keeps reading
       `state.thr`. They stay. Change A's pool arms move to the adaptive pool.
     - (iii) `policy_of`'s `"thr"`, re-pointed to `"thr_init"`, plus `"thr_rule": "pool_mean_abs_drive"`, `"thr_k_q"`
       and `"thr_k_bits"`.
     - (iv) Controls. The constant arms (`cmatch`, `cfix`, `const`, D13's level sweep) survive only as an
       instrument/test-only subclass in the `_FloatTwin` pattern (L1151). That is a neuter twin for reds, never a host
       option or a policy value.
  2. Delete `THR_RULE`, `use_adaptive_threshold` and the `"const"` branch, then rename `_adapt_thr` into `step`'s one
     path.
  3. Run the full gate battery (rules file PHASE 2), with Change A's arms on the adaptive pool and their reds firing.
- **FAIL** (C1 or C2 null, E2 regression, or a measured harm): the adaptive rule is DELETED. Change B is reverted in
  full (no parked flag, no `thr_rule`), a NULL-RECORD with its scale is written (section 4), and the owner decides
  (P4d). The reservoir is never deleted. Change A's gate arms stay, because they test the constant host, which is then
  the only host.
- **INCONCLUSIVE** (mde above the claimed effect at the cap): treated as FAIL for merging. Reverted, not parked. The
  record is INCONCLUSIVE, not a null (P8 amendment item 4).

**Old bindings recording `"thr": 1.0` after retirement: REFUSED, with a clear reason. A one-way re-pose is the user's
path.**
- After a PASS merge, restoring a PosedActor state, or a pool binding whose host policy lacks
  `thr_rule == "pool_mean_abs_drive"` or carries a different `thr_k_q`, raises:
  `REFUSED: binding recorded under the retired constant threshold (thr=1.0); its learner was fit on features the current host does not produce -- re-pose the problem`.
- The check is in `readout/posed_problem.py`'s restore of the "pool" block and in the `host_policy` / `lineage_policy`
  equality (R-b7).
- **Why refuse rather than restore:** the stored learner's weights were fit to constant-threshold spike features.
  Restoring them onto the adaptive host silently misreads every feature. Keeping a constant path alive just to restore
  them would be a second live threshold mechanism, which is exactly what P2 and D-360 forbid. A refusal keeps one
  mechanism and fails loudly.
- **Re-pose:** the problem's data lives in the lake (P4b/P4d), so the existing pose path re-teaches it on the current
  host and writes a new binding. That path is one-way and it is not a second mechanism.
- **Historical campaign records** (evidence files, R-b7 replays) are replayed at their own recorded commit, as
  lineage-pinned replays already are. The refusal is their correct answer at HEAD.
- **Count owed in phase 2:** the number of existing bindings that will refuse. The count reads a throwaway copy or the
  integrator's listing, never a write to the live lake (rule 2). It goes in the merge commit's record so the owner sees
  the re-pose cost before the merge.

**k is a FITTED value, disclosed.**
- k = 0.65896 (Q16 43186) was fitted as mean|drive| on the ENGINE's own percepts at gain 1, on DEV seeds 100..103
  (`probe_k_engine.out`, seed sd 0.0056, 220 percepts per seed, all taught problems' teach texts, pd_pool `carry`).
  It is fitted, not derived, and is credited only at that config.
- **Re-measured:**
  - (a) by a named check, `check_thr_k()` in `recurrent_pool.py`, which promotes `probe_k_engine.py`. It re-fits k on
    the same percepts and seeds and fails if `|k_fit - THR_K_Q / 2**16|` exceeds 3 seed sd (0.017). It also pins a
    crc32 of (`PD_POOL_CONFIG`, `w_in` law, the taught-problem text set), so a change to the pool config, encoder,
    problem set, `frac_bits` or `N` reds the test until k is re-fitted and the pin updated in the same commit.
  - (b) at every arc battery, through that test.
  - (c) on the owner's or D13's knee ruling, if D13 names a different level. That is a level change, made by
    re-fitting under D13's record, never by hand.

**D13 request (1): the constant arm sweeps at least 6 threshold levels, at least 2 below and at least 2 above the
adaptive arm's measured rate. ACCEPTED.**
- Per (gain, seed), the constant levels are thr = m x {0.5, 0.7, 0.85, 1.0, 1.2, 1.5, 2.0}, where m is the adaptive
  arm's measured mean thr at that (gain, seed). That is 7 levels, and the x1.0 level is `cmatch`. Threshold and rate are
  monotone (a higher thr gives a lower rate), so the low multipliers give rates above the adaptive arm and the high ones
  give rates below.
- **Pre-stated extension rule:** if any (gain, seed) has fewer than 2 levels strictly on either side of the adaptive
  rate, add x0.35 and then x0.25 (below) or x3.0 and then x4.0 (above) until it has 2. Cap: 11 levels. If the cap still
  leaves fewer than 2 on a side, that cell is reported as UNBRACKETED and D13 refuses its knee there. It is never
  dropped.
- The incumbent `const` (thr 1.0) and `cfix` remain separate arms.
- **Cost:** E1 goes from 4 arms to 11-15 arms, which is still CPU, roughly 4-12 min at the 16-seed cap. E2's GPU job
  adds the 7 constant levels at x1 only, roughly x2.5 on E2's planning estimate. This is re-stated after the pilot.

**D13 request (2): an independent spike count. ACCEPTED, as a test.**
- **Test:** `tests/test_d3_adaptive_threshold.py::test_emitted_rate_equals_independent_count`. The emitted per-run rate
  is the mean of `step()`'s returned vector.
- **The independent counter** reads the kernel's raw spike state after each tick: the number of units whose
  `state.arrays["last_spike"]` equals that tick's index. `kernel_tick.py` writes `last[fired] = self.tick_index` in
  `_propagate` (L234), which is a different array from the fired list `step` returns.
- **The test asserts:**
  - equality per tick and over the run, for the adaptive arm and one constant level;
  - a KNOWN POSITIVE: a planted extra entry in the emitted vector makes the comparison fail, so the detector is shown to
    fire.
- Before writing the test, it re-reads whether `last_spike` is written before or after `tick_index` increments, and
  cites the line.
- It does not use D11's observer path (L474-477).

**Per-run record (one JSON line per run; the harness in this row folder emits it):** `{seed, arm, gain, thr_level`
(constant arms; null for adaptive)`, k_q` (adaptive; null for constant)`, mean_thr, spike_rate, spike_count_indep,
memory_capacity, pd_cell_heldout_acc` (null until E2 runs that cell)`, ticks, units, P, frac_bits}`.
- `spike_rate` and `spike_count_indep / (ticks * units)` must be equal, and the harness refuses to write a record where
  they are not.

## A3 reviewer-4 challenge #8628 + D-360 restore (before data)

Appended 2026-11-06. Bytes 0..35040 are unchanged: the file up to A2 had sha12 `ac82e067c59d` (35041 bytes). A3 governs
wherever it differs from the text above.

**New evidence: probe #4, `probe_a3.py`.** CPU, read-only, run on SELECTION seeds 300..303, which are disjoint from the
probes' 100..103 and from confirmatory 200..215. Outputs are `probe_a3_engine.out`, `probe_a3_rank1.out` and
`probe_a3_multi.out`. The multi stream ran in three gain batches because of the 2-minute cap, so its "best single
constant" line is per batch, not global. The probe uses the A3 formula below with c_q = round(2**16/0.65896) = 99454.

**Measurements (mean over 4 seeds; MC = memory capacity):**

- **Engine percepts (pd_pool carry, all teach texts).**

  | Arm | Rate | Seed sd |
  |---|---|---|
  | Adaptive | 0.1434 | 0.0018 |
  | Constant | 0.1479 | 0.0024 |

  This replaces A2's "same rate in expectation": at the fitted k the adaptive rate is 3.0% lower.

- **Rank-1 stream (E1 as written).**

  | Gain | Adaptive MC | Broken (thr from \|ext\| only) MC | Best constant MC (its thr) | Paired sd, adapt vs best constant |
  |---|---|---|---|---|
  | 0.1 | 1.19 | 1.22 | 1.26 (thr 0.125) | 0.11 |
  | 0.3 | 1.45 | 1.59 | 1.24 (thr 0.0625, grid EDGE) | 0.10 |
  | 1 | 0.94 | 0.99 | 0.74 (thr 0.125) | 0.11 |
  | 3 | 0.50 | 0.60 | 0.52 (thr 0.25) | 0.20 |
  | 10 | 0.50 | 0.48 | 0.24 (thr 0.25) | 0.17 |

- **Multi-pattern stream** (4 channels, sum over j of x_j(t) p_j, MC summed over channels).

  | Gain | Adaptive MC | Broken MC | Best constant MC (its thr) |
  |---|---|---|---|
  | 0.1 | 1.05 | 1.05 | 1.41 (thr 0.0625, grid EDGE) |
  | 0.3 | 0.80 | 0.90 | 0.83 (thr 0.25) |
  | 1 | 0.80 | 0.83 | 0.46 (thr 0.5) |
  | 3 | 0.69 | 0.73 | 0.32 (thr 2.0) |
  | 10 | 0.70 | 0.68 | 0.28 (thr 0.125) |

  Paired sd: adaptive vs best constant 0.11 to 0.30; adaptive vs broken 0.02 to 0.10.

**What the evidence says, unprompted:**
- (i) The broken rule matches or beats the method on BOTH streams. A multi-pattern stream does NOT separate them, so the
  recurrent-charge term of S carries no measured credit on MC.
- (ii) The best constant per gain sits at LOW thresholds (0.0625 to 0.5), two of them at the grid's bottom edge. MC
  prefers a lower threshold than the rate-matched k gives. That is a LEVEL effect, which is D13's question.
- (iii) The adaptive arm beats the best constant per gain at gains 1, 3 and 10 (multi) and at 0.3, 1 and 10 (rank-1),
  and loses at the lowest gain.

These are selection-seed numbers. They set the criteria below and are not results.

### B1: C3 against the best fixed threshold PER GAIN, chosen by a written rule

- **Wide grid:** thr = 2^(j/2) for j = -14, -12, ..., +10, i.e. 0.0078 to 32, 13 levels. This extends the probe's
  bottom edge (0.0625) by three steps and its top edge by one.
- **Edge extension rule:** if a gain's selected level is the bottom or top grid level, add 2 more levels on that side
  (j -= 2 or j += 2 each time), with a cap of 19 levels. If the selection is still at an edge at the cap, the row records
  UNCONTAINED for that gain, and C3 at that gain counts as FAIL for the method. It is never dropped.
- **Selection rule (written, before data):** for each (stream, gain), the best constant is
  `argmax over levels of mean over SELECTION seeds 300..303 of MC`. Ties go to the lower thr. It is frozen into the
  record before any confirmatory seed runs. The best single constant over all gains is selected the same way on the
  mean over all gains.
- **C3a, oracle non-inferiority:** per seed on the confirmatory seeds, mean over G of
  (MC_adapt - MC_best_per_gain) >= -margin, where margin = 0.10 MC, fixed here. The basis is about 10% of the adaptive arm's MC at gain 1 on
  the selection seeds (0.94 rank-1, 0.80 multi).
- **C3b, superiority over any single constant:** mean over G of (MC_adapt - MC_best_single) > 0, one-sided.
- C3 is evaluated on BOTH streams. PASS needs C3a and C3b on both.
- From the probe, C3b is expected to pass and C3a is uncertain at low gain. This is stated so that neither is weakened
  after data.

### C4: mechanism attribution against the broken rule (the CONDITION)

- E1's rank-1 stream is rank-1: x(t) times one pattern. So a broken rule that takes thr from |ext| alone passes C1 and
  C2 just as the method does. Probe #4 shows the multi-pattern stream does not separate them either.
- **C4, pre-registered:** mean over G of (MC_adapt - MC_broken) > 0, one-sided, on both streams, plus in E2 (accuracy).
- **Decision rule, written now:**
  - **C4 FAILS** (the probe predicts this): the recurrent term of S is not credited. If C1 to C3 pass for the BROKEN
    rule too, the rule that ships is the minimal one carrying the credit, `S = sum |ext_q|` (P8 item 3). The row records
    the deviation from the brief's "mean|drive|", and the method as briefed is not claimed.
  - **E2 carries the mechanism credit at the engine level** for whichever rule ships. E1 credits only the pool-level
    gain-robustness.
- Phase 2 builds ONE rule, not both. The broken/ext-only arm exists only as a test twin until the verdict picks the
  survivor.

### CONDITION: the E2 statistic is appended after the pilot and before E2-full

After the 4-seed E2 pilot and BEFORE any E2-full data, an addendum A4 states:
1. the decision statistic: per-seed paired difference in held-out accuracy drop (shift minus x1), adaptive minus
   constant, plus the same against best-constant-per-gain and against broken;
2. the non-inferiority margin at x1, from the pilot's measured paired sd;
3. the two-shift multiplicity rule: Holm across x0.3 and x3, family alpha 0.05 one-sided.

E2-full is not queued until A4 is appended and its sha is reported.

### D-360 RESTORE: exact restore of live-lake bindings recorded under the constant THR

**Answer: exact restore IS possible, but only by keeping the constant threshold's DYNAMICS reachable.** Nothing can
reproduce a constant-threshold trajectory byte-exactly unless the host can run a constant threshold. I propose to keep
it as a parameter point of the ONE formula, not as a second code path. Whether that counts as "a second mechanism" is
the owner's call, and the case both ways follows.

- **ONE formula, on one code line, for every host:**
  `thr_q = max(floor_q, (S * c_q) // (n << 16))`, with S a Python int (see N5).
  - The adaptive point: `c_q = round(2**16 / k)` = 99454, `floor_q = 1`.
  - The legacy point: `c_q = 0`, `floor_q = round(THR_recorded * 2**frac_bits)` = 4096 at frac_bits 12. That gives
    `thr_q = floor_q` on every tick, so the threshold is float32(1.0), the same float32 array the constant host writes
    today. The kernel then runs byte-identically.
- **Policy shape (this also answers B2 "is the rename needed"): NO rename.**
  - `policy_of` keeps `"thr"`, now the float32 of `floor_q / 2**frac_bits`, which is exactly 1.0 at the legacy point.
  - It adds ONE key, `"thr_c_q"`.
  - A recorded binding without `"thr_c_q"` reads as `thr_c_q = 0`, so old dicts restore as the legacy point, and the
    R-b7 comparator gets the missing key filled in by that one normalization (in `pool_selection.binding_problems`,
    L347-349).
  - `posed_problem`'s schema `g9.part_d.owner.v1` records no policy, so a v1 binding reads as the legacy point.
    `v2` records `thr_c_q` and `floor_q`.
- **Who can reach the legacy point after a PASS merge:** only `restore` of a binding recorded without `thr_c_q` (or
  with `thr_c_q == 0`). Every new pool built by make_pool or pd_pool is at the adaptive point, and a constructor
  request for `c_q = 0` outside restore is REFUSED. No flag reaches it and no default selects it.
- **Why it is not a second mechanism (the case for):** one formula, one code line, one policy schema. The legacy point
  is a parameter value of that formula, exactly as `frac_bits` 16 against 12 is today (both are hosts the same code
  runs; test_recurrent_pool L699-701 already holds non-lineage options). Its consumer is live: the restore of recorded
  bindings, so it is not dormant (P3).
- **The case against, stated so the owner sees both:** behaviourally the legacy point IS the constant-threshold rule,
  kept alive for old records. If the owner reads P2 as one behaviour, then exact restore and full retirement cannot
  both hold. The alternatives are A2's refuse-and-re-pose, or re-posing every legacy binding at merge time once (one
  migration run) and then deleting the legacy point.
- **Count owed:** how many legacy bindings the live lake holds. This comes from a read-only listing by the integrator,
  because rule 2 forbids me the live lake. If the count is 0, the legacy point is deleted at merge and the question is
  moot.
- **Replay test (byte-equality on a recorded binding):** `tests/test_d3_adaptive_threshold.py::test_legacy_binding_restores_byte_exact`.
  1. Fixture: on THIS base commit (2f5a9c22, before any D3 code), a PosedActor on a throwaway home is taught one taught
     problem for 2 epochs. Its `state_dict()` (v1) and the fingerprint chain of the next 64 pool ticks on a fixed
     percept list are frozen to `tests/fixtures/d3_legacy_binding.json`. That generator runs in phase 2 as the first
     action, before Change A.
  2. On the D3 head, the test restores that v1 state, runs the same 64 ticks, and asserts the fingerprint chain and
     every `state.arrays` byte-equal to the frozen ones.
  3. Red, fired first: the same restore forced to the adaptive point must diverge within 64 ticks.
- Supersedes A2's "REFUSED with a clear reason" for live-lake bindings, pending the owner's reading above. A2's refusal
  remains the answer for a binding whose recorded `thr_c_q` or `floor_q` differs from what it claims, i.e. a
  contradictory policy.

### B2: the complete reader list for `thr` / `THR` / the host policy (re-derived)

`git.exe grep` on 2f5a9c22 over src, tests and tools, for `\bTHR\b|"thr"|policy_of|host_policy|lineage_policy|POLICY_FIELDS`.
The positive control is the known hit `recurrent_pool.py:577`.

| Reader (file:line) | Effect of D3 (no rename; `thr_c_q` added) | Action |
|---|---|---|
| recurrent_pool.py:577 `THR` | Becomes the legacy floor anchor and the initial value | Kept |
| recurrent_pool.py:626 `_start` `thr[:] = THR` | Initial value before tick 1 (D11's range) | Not touched |
| recurrent_pool.py:872 `policy_of` `"thr"` | Becomes floor_q / 2**fb (0.000244 at the adaptive point, 1.0 legacy); `"thr_c_q"` added | Edit (L857-873) |
| recurrent_pool.py:1180 `_FloatTwin.step` `>= self.THR` | Must read the state `thr` the rule writes | Edit (L1168-1183) |
| recurrent_pool.py:1057 `LSM_THRESH == src.THRESH` (R-b0) | Unaffected (LsmPool reference) | None |
| tests/test_recurrent_pool.py:688-697 exact default policy dict | Gains `"thr_c_q": 99454`, and `"thr"` becomes 2**-12 | Test edit |
| tests/test_recurrent_pool.py:657-659 `_StrictThreshold` and :708, :712 | At the adaptive point THR only sets tick 0, so the wrong host loses its behavioural difference after tick 1 | REPLACED, see below |
| tests/test_recurrent_pool.py:696 `"thr": 1.0` | As in row :688 | Test edit |
| tests/test_recurrent_pool.py:917 state field set | Unchanged (no new array) | None |
| tests/test_recurrent_pool.py:1511 joined unit `thr == THR` | Still true at join time: join writes the initial value and the next tick overwrites every unit | Unchanged; one added assert that after one tick the joined unit's thr equals the pool's thr |
| tests/test_pool_selection.py:428-437 `POLICY_FIELDS` and :453 | `"thr_c_q"` appended as the 9th field; :453 then holds | Test edit; the :460-468 parametrized refusal also covers `thr_c_q` (changed and dropped) |
| instruments/pool_selection.py:347-349 R-b7 comparator | Missing `thr_c_q` normalizes to 0 (legacy point) | Edit, 1 line |
| instruments/pool_selection.py:409, 422 | Read host_policy; pass | None |
| instruments/pool_selection.py:463 `"thr": 99.0` refusal case | Still refused (`"thr"` kept and compared) | None |
| instruments/memory_diagnostic.py:920, 2319-2320 | Bindings carry host_policy; the equality assert holds at HEAD | None |
| instruments/carried_state_report.py:608, carried_state_stages.py:380 | Read `frac_bits` / `host` only | None |
| tests/test_pool_selection.py:196, 270, 356, 374, 391, 404-498, 1160 | Build bindings from the live lineage_policy | None (they follow the live policy) |
| tests/test_carried_state_stages.py:318, 542, 598-604; tests/test_memory_diagnostic.py:1264-1284 | `host` / `frac_bits` / equality only | None |
| readout/posed_problem.py "pool" block (~L126-135) | v2 records `thr_c_q` and `floor_q`; v1 reads as legacy | Edit |

Out of scope (a different `thr`, not this pool's, and not touched): `kernel_tick.py:334,394`,
`determinism_gate.py:85`, `replay_gate.py:196`, `h01_ingest.py:239,1468,1516,1529`,
`prior_drift_harness.py:1063,1891`, `ar_spiking_lm_serve.py:57,169,217`, `learned_matcher.py:44,49`,
`test_kernel_tick.py:30,98`, `test_h01_ingest.py:634`, `test_interoceptive_specialist.py:171`.

**Replacement for the `_StrictThreshold` wrong-host red:** `_StrictGain(rp.KernelLsmPool)` with
`THR_C_Q = 99454 + 99454 // 256` (+0.4%).
- Policy: it differs in exactly one key, `"thr_c_q"`, which preserves the :704-711 "exactly one key" structure.
- Behaviour: it must diverge from the host within 64 ticks on `cycled_fixture`. The test asserts the divergence, and
  the step size is checked against the probe: mean thr_q at fb 12 is about 4096 quanta (mean thr about 1.0), and +0.4% is about 16 quanta.
- A second wrong host, `_StrictFloor`, uses `floor_q` + 1 at the legacy point. It keeps the old `>`-for-`>=` intent
  for legacy restores.

### D13 A2: dense rate-matched levels (spacing <= 0.0137 in rate)

**Placement rule, adaptive in rate and fixed before data.** For each (stream, gain, seed), let r_a be the adaptive arm's
measured rate.
1. Start at thr_0 = the adaptive arm's measured mean thr (cmatch).
2. Step multiplicatively by 2^(1/8) (+9.05%) in both directions until there are at least 3 levels strictly above r_a
   and at least 3 strictly below.
3. Wherever two consecutive levels' rates differ by more than 0.0137, insert the geometric midpoint. Repeat, with at most
   4 bisections per gap. A gap still above 0.0137 after 4 bisections is recorded, and D13 refuses there.
4. Cap: 16 dense levels per cell.
- **Basis for 2^(1/8):** from probe_red.out the rate slope is about 0.12 per unit ln(thr) (cfix against const at gain
  1). A step of ln 2^(1/8) = 0.087 then gives about 0.010 in rate, which is under 0.0137, so most cells need no
  bisection.

**Run count implied:** per (stream, gain, seed), at most 16 dense levels + 13 wide-grid levels (up to 19 with edge
extension) + adaptive + broken + const (1.0, which is the j=0 wide level) + cfix, about 33 runs and at most 39.
- E1: 2 streams x 5 gains x 39 = 390 runs per seed, at most.
- Measured cost: about 0.45 s per run on rank-1 and about 1.3 s per run on multi (probe #4: 220 rank-1 runs in about 100 s;
  multi, 88 runs per 2-gain batch in under 118 s).
- Per seed: 195 x 0.45 + 195 x 1.3, about 6 min CPU. Selection seeds (4): about 24 min. Confirmatory cap (16): about
  96 min.
- This exceeds the 2-minute probe class, so it is a phase-2 CPU job run by me in chunks under the lock rule, or queued
  if the integrator prefers.
- E2's dense levels run at x1 only (D13's comparator), adding up to 16 constant arms to the E2-full job. The estimate is
  re-stated after the pilot.

### Non-blocking items, folded in

- **N1, rate at k = 0.659:** measured above (0.1434 against 0.1479). D13's matched-rate comparison uses the dense levels,
  not an assumed equality.
- **N2, paired sd:** measured above. The confirmatory MDEs use the pilot's paired sd per contrast (adaptive vs const,
  cmatch, best-per-gain, best-single and broken), not 0.2.
- **N3, MDE:** the reviewer is right. My (t_.95,3 + t_.80,3) x sd / sqrt(n) shortcut understates the MDE at df = 3. The
  exact noncentral-t value at n = 4, one-sided .05, power .8, sd 0.2 is about 0.43. Phase 2 computes every MDE with
  `scipy.stats.nct` and writes it into the record before look 1.
- **N4, sequential looks:** equally spaced looks at n = 4, 8, 12, 16, with one-sided overall alpha 0.05 and
  Pocock-type Lan-DeMets spending alpha(t) = 0.05 ln(1 + (e - 1) t) at t = 0.25, 0.5, 0.75, 1. The nominal boundaries
  are computed by numerical recursion in phase 2 and appended before look 1. Futility: stop if the mean difference is
  <= 0 at any look from the second on.
- **N5, overflow:** S and S * c_q are Python ints. `S = int(np.abs(acc + ext).sum(dtype=np.int64))` is bounded first:
  the code refuses if any |acc + ext| exceeds 2**62 / n. Then thr_q = max(floor_q, (S * c_q) // (n << 16)) in Python
  arithmetic, which cannot wrap. The existing `thr_q >= 2**24` refusal stays.
- **N6, P3:** the runtime-use check runs on the MERGED single-path head (after the verdict's retirement step), not on
  the experiment branch.
- **N7, known-answer test:** `test_adapt_thr_known_answer`. With n = 4, frac_bits 12, acc = [100, -50, 0, 7],
  ext = [-20, 30, 5, 0], we get S = 80 + 20 + 5 + 7 = 112.
  - At the adaptive point (c_q 99454, floor 1): thr_q = max(1, (112 x 99454) // (4 << 16)) = max(1, 11138848 // 262144)
    = 42, so thr = float32(42/4096).
  - At the legacy point: thr_q = 4096.
  - Plus an S = 0 case, where thr_q = floor_q = 1.

**Rule 4 disclosure (A3):** one malformed shell command invoked a system `python3`/`py` with an empty script, meant to
edit this addendum scratch text and nothing else. It ran without its own lock re-check. It was stopped and nothing in it
executed (all edits were then made with the Edit tool). The lock files were absent at the checks before and after it.
Every probe-#4 python call had its own preceding check.

## A4 orchestrator ruling D-369 (2026-11-06, recorded by g5-builder-3, before any D3 build or data)
(1) The restore-only point (c_q = 0, floor_q = 4096 -> thr 1.0 byte-identical) is NOT a second mechanism under P2:
    one formula; the old behaviour is a PARAMETER POINT, not a code path; P4b favours exact replay. Binding
    conditions, checked at code review: (a) no separate branch for it -- the same line computes thr_q for every
    binding; (b) the constructor REFUSES c_q = 0 (only a recorded-binding restore reaches it); (c) the frozen-v1
    replay test (v1 binding frozen on the base commit, restored byte-exactly on the D3 head) with its divergence red.
(2) If D3 PASSES: the LIVE brain's binding re-poses ONCE to the adaptive rule as a journaled lake event (append; the
    old record is kept and stays exactly replayable under (1)). It takes effect only when the new code runs in the
    daemon after the owner-gated push; no session writes the lake. If D3 FAILS: the formula is deleted (full revert,
    NULL-RECORD; the reservoir stays, P4d).
(3) The integrator records a read-only count of affected live-lake bindings, for the record (no decision hangs on it).
(4) C4 (the method must beat the broken |ext|-only rule on both streams and in E2) is ACCEPTED. If C4 fails, the
    minimal rule (S = sum|ext_q|) ships as a recorded deviation from the brief's "mean|drive|", and the recurrent
    term is not credited.
Supersedes A2's refuse-restore text and A3's "owner question" wording wherever they conflict.

## A5 orchestrator ruling D-371 (2026-11-06, recorded by g5-builder-3, before any D3 build or data; supersedes A4 (1)-(2))
The integrator's read-only count found 0 live-lake bindings under constant THR (board #8691, with a positive control).
So PREREG :578 applies: there is NO legacy restore point. One formula, thr_q = max(1, (S*c_q) // (n<<16)) with the
fitted c_q; no c_q = 0 / floor_q = 4096 point exists in the code, and the constructor refuses c_q = 0 (no path to a
degenerate threshold). No re-pose of a live binding is needed. The frozen-v1 replay test is DROPPED (no binding to
replay); the restore path is still covered by the ordinary snapshot/restore round-trip test on an adaptive binding,
and a restore of any record lacking thr_c_q is REFUSED with a stated reason (a test asserts the refusal). If a test
fixture binding under constant THR exists in tests/, it is updated or refused by the same rule, never served by a
constant path. C4 stands (A3, A4 (4)). On FAIL the formula is deleted (full revert, NULL-RECORD; reservoir stays, P4d).

## A6 frozen problem-id list (D-373, before data)

Appended 2026-11-06. Bytes 0..55487 are unchanged; the file through A5 has sha12 `14ed51937282` (55,488 bytes).

**Derivation (read-only, at int3 2f5a9c22).** The registry is `src/snn_data_lake/instruments/taught_problems.py:163-172`.
`PROBLEMS = {...}` spans L163-172, and its first entry expands `delayed_cue.CELLS` through
`taught_problems.py:41` (`from snn_data_lake.instruments import delayed_cue as dc`).
- `git.exe diff --stat 2f5a9c22 -- src/snn_data_lake/instruments/taught_problems.py` is empty, so the worktree file is
  the 2f5a9c22 file.
- I ran one python read under the lock rule (locks absent; `-I`, PYTHONPATH = the worktree, which printed its own
  `taught_problems.py` path): `sorted(tp.PROBLEMS)`.
- It returned 11 ids, matching the expected 11: four `i.*` from `dc.CELLS = ['S0C0', 'S1C0', 'S0C1', 'S1C1']`, plus
  seven literals.

**FROZEN LIST (11 ids, verbatim, sorted):**
`U`, `U_S`, `ac1d`, `aii`, `c1d`, `i.S0C0`, `i.S0C1`, `i.S1C0`, `i.S1C1`, `ii.twin`, `ii.xor`

**k's fit set.** k = 0.65896 (Q16 43186; c_q = round(2**16/k) = 99454) was fitted by `probe_k_engine.py` over exactly
these 11 ids.
- That probe iterated `sorted(tp.PROBLEMS)` (probe_k_engine.py:41) imported from this worktree at 2f5a9c22, whose
  registry is this list.
- Each seed covered 220 percepts, from one teach epoch of every listed problem.
- `probe_a3.py`'s engine-rate part (probe_a3.py:99) iterated the same registry, so the same 11 ids.
- Every existing probe output (`probe_k_basis.out`, `probe_red.out`, `probe_k_engine.out`, `probe_a3_engine.out`,
  `probe_a3_rank1.out`, `probe_a3_multi.out`) was produced against the then-registry of 11. That set EQUALS the frozen
  list.
- `probe_k_basis`, `probe_red`, and the rank1/multi streams of `probe_a3` use no problem at all; they use random or
  scalar streams.

**Rule (binding on every D3 probe and the phase-2 harness):**
1. A D3 probe or harness iterates THIS list only. It never iterates `tp.PROBLEMS` / `sorted(tp.PROBLEMS)`.
2. Any registered id NOT in the list (for example D5-PRE's 12th) is REPORTED in the run output as id plus a count of
   unlisted ids. It is never silently included and never silently dropped without the report line.
3. A listed id missing from the registry makes the run VOID. The run halts with the missing id named, and it is not
   re-fitted or substituted.
4. The k re-fit check (`check_thr_k`, A2) pins this list in its crc32 input, replacing A2's "the taught-problem text
   set". A change in the list reds the check until k is re-fitted under a new pre-registered list.

The probe scripts are not edited now (D-373). The phase-2 harness implements the rule. The existing probes are
exploratory basis-setters and are not re-run against a grown registry.

## A7 reviewer-4 #8718 (before data)

Appended 2026-11-06. Bytes 0..58287 are unchanged; the file through A6 has sha12 `b4e40006bfcc` (58,288 bytes).

**Issue.** C4's broken-rule twin (S = sum |ext_q|) reused C_Q, which was fitted for sum |acc + ext_q|. That makes the
twin run at a different threshold LEVEL, so a C4 FAIL could ship the twin on a level effect rather than a mechanism.

**Fix: k_ext is fitted by k's own procedure.** Probe #5 is `probe_k_ext.py` (sha12 `4fc90f4dad16`). Its output is
`probe_k_ext.out` (sha12 `f538876bc341`). It is CPU and read-only, ran under the lock rule, and exited with rc 0.
- Procedure: identical to k's fit (`probe_k_engine.py`) except for the statistic.
  - pd_pool(seed, "carry"), on the constant-threshold pool.
  - One teach epoch of every FROZEN id (A6), iterating the frozen list only. It reported `unlisted registered ids: 0 []`.
    No listed id was missing.
  - DEV seeds 100..103, 220 percepts and 220 ticks per seed.
  - Statistic: mean_u |ext_q| / 2**frac_bits per tick.
- Per-seed mean |ext|: 0.65676, 0.64450, 0.65582, 0.65790.
- **k_ext = 0.65374, seed sd 0.00622.** C_Q_EXT = round(2**16 / k_ext) = 100247; the method's C_Q is 99454.
  The twin's threshold is `thr_q = max(1, (sum|ext_q| * C_Q_EXT) // (n << 16))` and the constructor refuses c_q = 0, as
  A5 requires for every arm.

**Rates on the engine percepts (same procedure, same seeds and percepts; measured, mean with seed sd):**

| Arm | Mean rate | Seed sd | Per seed |
|---|---|---|---|
| method (C_Q 99454) | 0.1486 | 0.0032 | 0.1441, 0.1488, 0.1501, 0.1516 |
| twin (C_Q_EXT 100247) | 0.1488 | 0.0036 | 0.1445, 0.1499, 0.1480, 0.1529 |
| const (thr 1.0) | 0.1490 | 0.0040 | 0.1464, 0.1464, 0.1483, 0.1548 |

The twin's and the method's mean rates differ by 0.0002. That is far inside either arm's seed sd (0.0032 to 0.0036), so
the two are rate-matched at the engine operating point.

The method rate here (0.1486, seeds 100..103) differs from A3's 0.1434 (seeds 300..303, same procedure) by more than one
seed sd. That is a seed-set difference, disclosed, and this is the reason the backstop below compares per seed.

**Disclosed and unprompted: the recurrent term is about 0.8% of |drive| on engine percepts.** k = 0.65896 is
mean |acc + ext| and k_ext = 0.65374 is mean |ext|. At the engine operating point (T_in = 1, the pool reset at every
episode boundary), the recurrent charge adds only about 0.8% to sum |drive|.
- At the engine level, the method and the twin are therefore expected to be near-identical, and C4 in E2 is expected to
  be NULL.
- Under A3's C4 decision rule, a C4 fail means the minimal rule (sum |ext|, now with its own fitted k_ext) is what
  ships, and the brief's "mean|drive|" is not claimed.
- This is stated so the expected null is not read as a surprise after data.
- The pool-level streams in E1 have a larger recurrent share, because they run without episode resets. There, C4 is
  decided on its own data.

**C4 as amended.**
- C4 uses the twin at C_Q_EXT = 100247, frozen here. It is not re-fitted after data.
- **Matched-rate backstop:** for any (stream, gain, seed) cell, the backstop applies when the twin's and the method's
  rates differ by more than the measured seed sd. That threshold is the larger of the two arms' seed sds on that cell's
  selection seeds. On engine percepts it is 0.0036; for E1 cells it comes from the selection-seed run.
- When the backstop applies, C4 compares the two arms at matched rate using D13's matched-rate comparator: each rule is
  compared through the dense constant levels (A3, spacing <= 0.0137) that bracket its own rate, and D13's
  interpolation reads MC (or accuracy) at a common rate.
- C4 PASSES only if the method beats the twin both raw and, wherever the backstop applies, at matched rate.
- D13's refusal on a cell (a bracket wider than 0.0274) makes that cell's matched-rate C4 VOID, never a pass.
- The ext-only twin stays a test/instrument twin until the verdict. Phase 2 builds ONE rule (A3).

## A8 enforcer challenge #8749 (before any selection or confirmatory run)

Appended 2026-11-06 18:27 -0600. Bytes 0..62297 are unchanged (the file through A7 has sha12 `4abefd3338da`, 62,298
bytes). I re-read `docs/POLICIES.md` "P1 amendment" (L172-209) in the worktree, from the file itself. A8 governs where
it differs from section 6, A3 N3/N4 and A7. Clock times go on every A-header from here on.

**No selection or confirmatory run has happened.** Selection seeds 300..303 were used ONLY by exploratory probe #4
(A3). The "pilot" below is the pre-registered selection run on 300..303, which re-runs under the frozen rules.

### B1. Sample size (P1): claimed effects, derived caps, multiplicity, futility, simulation guard

**Per-seed statistics.**
- E1: one value per seed, the mean over the 5 gains of the per-gain MC difference, per stream.
- E2: per seed, the held-out accuracy difference, taken over the 11 frozen ids (A6).

**(a) Claimed effects, written before data.** The method family F_M and the ext-only twin family F_T are listed below.

The E1 rule is `delta_c = max(0.10 MC, 0.5 x pilot mean difference_c)`.
- **Floor 0.10 MC (engine reason).** About 10% of the adaptive pool's MC at gain 1 on the selection seeds (0.94
  rank-1, 0.80 multi). It is the size A3 already treats as material through C3a's margin.
- **Factor 0.5 (pilot fraction).** It halves a 4-seed pilot estimate against winner's-curse inflation.
- A pilot mean difference <= 0 gives the floor.

The E2 rule is `delta_E2 = max(0.05, 2 / N_heldout_min, 0.5 x pilot mean difference)`.
- **Basis for 0.05 (engine reason).** A problem's solved predicate is ALL-correct on the held-out read
  (`taught_problems.py:186 solved`). A 0.05 accuracy change is the size that flips "solved" for any held-out read of up
  to 20 probes, which is the engine outcome the readout returns to the brain.
- **2 / N_heldout_min** keeps the claim at two items or more on the smallest held-out read. N_heldout_min is read from
  the pilot, over the 11 frozen ids.

| Contrast | Family | Claimed effect for sizing |
|---|---|---|
| C1 adapt - const | F_M | E1 rule |
| C2 adapt - cmatch | F_M | E1 rule |
| C3a adapt - best-const-per-gain (non-inferiority) | F_M | true difference 0 against margin 0.10 (A3); sizing effect 0.10 |
| C3b adapt - best-single-const | F_M | E1 rule |
| C4 adapt - twin (C_Q_EXT 100247) | F_M | E1 rule |
| E2-a drop difference at x0.3 (adapt - const) | F_M | E2 rule |
| E2-b drop difference at x3 | F_M | E2 rule |
| E2-c non-inferiority at x1 | F_M | margin 0.05 (same engine basis); sizing effect 0.05 |
| E2-d C4 at engine level (adapt - twin) | F_M | E2 rule |
| T1 twin - const, T2 twin - twin-cmatch, T3b twin - best-single | F_T | E1 rule |
| T3a twin - best-const-per-gain (non-inferiority) | F_T | margin 0.10 |
| T-E2 a, b, c (as E2-a, b, c with the twin) | F_T | E2 rule / margin 0.05 |

The E1 contrasts each run on both streams (rank-1, multi). Family sizes: m(F_M) = 5 x 2 + 4 = 14, and
m(F_T) = 4 x 2 + 3 = 11. A2's INCONCLUSIVE rule (cap without crossing and mde > delta_c) reads these deltas.

**(b) Derived cap. This replaces "cap 16" (section 6 and A3 N4).** It is a RULE, applied to the pilot before any
confirmatory seed:
1. `sigma_plan,c` = the pilot's paired SD of contrast c's per-seed statistic times the 80% upper-confidence factor
   `sqrt((n_p - 1) / chi2_{0.20, n_p - 1})`. For n_p = 4 that factor is about 1.73.
2. Target power per contrast = `1 - 0.2 / m(F)`: 0.986 for F_M and 0.982 for F_T. By the union bound, the family's
   all-must-pass power is then at least 0.8.
3. `n_fixed,c` = the smallest n whose noncentral-t power reaches the target, at one-sided alpha_f = 0.025.
4. `n_cap,c` = the smallest n >= n_fixed,c whose SIMULATED sequential power reaches the target (`seq_design.guard`).
   The inflation factor is IF = n_cap,c / n_fixed,c, and power at the cap is therefore at least the target.
5. The campaign cap is the maximum of n_cap,c over the campaign's contrasts (E1 and E2 are separate campaigns).
6. Feasibility check: if the E1 cap is over 64 seeds (about 6.4 h CPU at A3's measured cost), or the E2 cap is over the
   integrator's queue budget, it is ESCALATED to g5-builder-3 / owner before any confirmatory seed. The cap is never
   trimmed or re-derived after data.

**Multiplicity.**
- Across the two candidate rules: Bonferroni, so each family is tested at alpha_f = 0.025 one-sided, and
  P(any false ship) <= 0.05.
- Within a family: all-must-pass (intersection-union). A false family PASS needs every member's null to be falsely
  rejected, so it stays <= alpha_f with no further split.
- A3's Holm across the two E2 shifts is SUPERSEDED. Both shifts must pass, which is an intersection-union test needing
  no Holm.
- Ship logic:
  - The method ships iff all of F_M passes, including C4.
  - The twin ships iff F_M fails on C4 with a NULL (not INCONCLUSIVE, not VOID) AND all of F_T passes.
  - Otherwise nothing ships (P4d revert).

**(c) Futility, rewritten. A3 N4's "stop if mean d <= 0 at any look from the second" is WITHDRAWN.**
- Futility is NON-BINDING and is allowed only at a look k < K (never the cap) whose
  `mde(n_k; sigma_plan,c, alpha_f, power .8) <= delta_c`.
- At such a look, contrast c stops for futility if its observed mean difference is below 0 (for a non-inferiority
  contrast: below -margin).
- A family stops for futility when any member does, because it can then no longer PASS.
- At any other look the campaign continues.
- A cap reached without crossing is reported with its mde. It is a NULL if that mde <= delta_c, and INCONCLUSIVE
  otherwise (P8 amendment item 4). By construction (b) the cap has power >= the target, so the cap mde is <= delta_c
  whenever sigma_plan holds.
- Efficacy alpha accounting ignores futility, so the alpha is unaffected.

**(d) The boundary-computing rule and the simulation guard are FIXED NOW** in `D3\seq_design.py`
(sha12 `0fbdedf730f6`).
- Spending: Lan-DeMets O'Brien-Fleming type, one-sided alpha_f = 0.025.
- Looks: K = max(1, min(4, n_cap // 4)), equally spaced, every look n_k >= 4.
- Boundaries: z-scale, by Monte Carlo of standardized Brownian motion, 400,000 paths, seed 20261106.
- Statistic: paired t mapped to z through its t CDF.
- Cap search and guard: 20,000 reps, seeded. The guard checks:
  - a planted null keeps rejection <= alpha_f + 2 MCSE;
  - a planted effect delta_c crosses with power >= target - 2 MCSE;
  - a heavy-tailed (t, df 5) variant and the full outcome table (efficacy / futility / cap NULL / cap INCONCLUSIVE) are
    reported.

**Demonstration run** (CPU, under the lock rule): `seq_design_guard_demo.out`, sha12 `c3f3ff832782`. It uses
standardized sigma 1 and is NOT the real guard. Four settings were run, and all four guards PASS:

| d | m | n_fixed | n_cap | Looks | Null rejection | Power | Target |
|---|---|---|---|---|---|---|---|
| 1.0 | 1 | 10 | 11 | 6, 11 | 0.0254 | 0.845 | 0.8 |
| 1.0 | 10 | 19 | 19 | 4 looks | 0.0263 | 0.985 | 0.98 |
| 0.6 | 1 | 24 | 25 | 4 looks | 0.0266 | 0.818 | 0.8 |
| 2.0 | 10 | 7 | 7 | one-shot | 0.0264 | 0.992 | 0.98 |

- Disclosed: null rejection runs about 4-6% (relative) above alpha_f because of the t-to-z mapping at small n. It is
  inside the 2 MCSE (0.0022) tolerance the guard allows. If any real guard FAILS on this, the remedy is
  pre-registered: replace the mapping with exact t-quantile boundaries at each look's df. It is never a widened
  tolerance.
- **The real guard runs per contrast with the pilot's sigma_plan and delta_c. It is posted, sha included, before look 1.
  A guard FAIL blocks that campaign.**

### Conditions

**C1. VOID makes C4 INCONCLUSIVE.** A matched-rate C4 cell (A7 backstop) is VOID in either of two cases: D13 refuses
it, or it is read before D13's #8720 fix (#8739, prefix `ffd719160261`) is GO'd.
- One VOID cell makes C4 INCONCLUSIVE. Then: no merge, NOTHING ships (neither the method nor the twin), and the P4d
  revert applies.
- It is never a FAIL, so the twin can never ship through a VOID.
- This supersedes A7's "VOID, never a pass" as the C4-level reading.

**C2. The twin's own confirmatory plan.**
- The ext-only twin has its own pre-registered family F_T: T1, T2, T3a and T3b on both E1 streams, plus T-E2 a, b and
  c, sized by (a)-(b) at alpha_f = 0.025.
- `check_thr_k` pins BOTH constants, `THR_C_Q = 99454` and `C_Q_EXT = 100247`. Its crc32 input is the A6 frozen list,
  `PD_POOL_CONFIG`, the `w_in` law, `frac_bits` and `N`.
- A twin swap (shipping the ext-only rule instead of the method) is its OWN reviewed code change: a panel and the full
  gate battery, made after the verdict, never a silent switch inside D3's build.
- Phase 2 builds the method only. The twin exists only as a test/instrument twin.

**C3. The null's 10x re-test axis is the RECURRENT SHARE. This replaces section 4's "units 256 -> 2560".**
- rho = 1 - k_ext / k is the fraction of sum |drive| the recurrent charge contributes. Measured at the engine operating
  point: rho = 1 - 0.65374 / 0.65896 = 0.0079 (A7; T_in 1, reset every episode).
- The 10x re-test runs at rho >= 0.079, which is to be reached by an in-grid setting: T_in 8 (L92's grid) or a no-reset
  episode stream.
- rho is MEASURED at the chosen setting before the re-test. If no in-grid setting reaches 0.079, the re-test is
  reported as unreachable and the owner decides.
- The NULL-RECORD names rho, not units.

**C4. One restore rule.**
- **SUPERSEDED by A5:**
  - A3's "legacy point" paragraph and its case for and against (the D-360 RESTORE section);
  - A3's B2 rows that normalize a missing `thr_c_q` to the legacy point (the R-b7 comparator row and the
    posed_problem row);
  - A4 conditions (1)-(2) (the restore-only point, and the v1 replay test).
  - What stands is A5: one formula, `c_q = 0` refused, no legacy point, no re-pose, and a record lacking `thr_c_q`
    REFUSED with a reason.
- **posed_problem v2 bump (added to scope).** `readout/posed_problem.py:117` writes and `:162` requires
  `"schema": "g9.part_d.owner.v1"`, and the "pool" block (about :126-135) records no policy.
  - Phase 2 bumps the writer to `g9.part_d.owner.v2` and records `thr_c_q` in the pool block.
  - The reader accepts v2 only, and a v1 record raises `REFUSED: schema v1 predates the adaptive threshold (no thr_c_q)`.
  - A test proves the refusal, and a positive test proves a v2 round-trip.
- **Count of constant-threshold fixtures in `tests/` (read-only).** The grep was
  `git.exe grep -nE 'LSM_THRESH|\.THR\b|\bTHR =|"thr": 1\.0|_StrictThreshold|arrays\["thr"\]' 2f5a9c22 -- tests`.
  Known-positive check: it hits `test_recurrent_pool.py:659`, the known `_StrictThreshold` fixture.
  - **Pool fixtures: 7 grep lines in `tests/test_recurrent_pool.py`.** They are :656/:659 (`_StrictThreshold`), :696
    (`"thr": 1.0` in the exact policy), :708, :712, :1060 (`_StrictThreshold` in the fires-on->= test) and :1511
    (joined-unit thr == THR).
  - Reading :1050-1067 adds **3 implicit constant-threshold assertions** that the grep cannot see:
    - :1053-1056, the delay-chain spike ticks;
    - :1062-1064, "one lsb below never fires" at thr 1.0;
    - :1065-1067, a supra-threshold 1.5 drive fires every tick.
  - Each of the 10 is UPDATED to the adaptive rule as a known-answer drive where v meets the rule's thr exactly. None is
    served by a constant path. `_StrictThreshold` becomes `_StrictGain`.
  - Not counted, out of scope (raw-kernel fixtures; the kernel keeps reading `state.thr`): `test_kernel_tick.py:30,98`.
  - Not countable by grep: tests that pin trajectories or CRCs of a KernelLsmPool run. Phase 2's FIRST action after the
    rule lands is the full existing suite. Every newly failing test is listed with file:line and each one is updated
    or refused; none is skipped.

### Minor items, folded in

- **The `c_q = 0` refusal sits outside D11's L595-637.** `KernelLsmPool.__init_subclass__` and a module-level assert,
  placed beside the class attributes at L577-580, refuse `THR_C_Q <= 0` at class definition. `_adapt_thr` (after
  `step`, about L694) re-checks before the first use. There is no edit in `__init__` or `_start`.
- **`policy_of`'s `"thr"`** records the formula's FLOOR, `float32(floor_q / 2**frac_bits)` with floor_q = 1, so
  2**-12 at frac_bits 12. It varies only with `frac_bits` and is harmless. It is kept so that `"thr"`-keyed refusal
  cases (`pool_selection.py:463`) still bind. `"thr_c_q"` carries the rule.
- **Stale names.** `THR_K_BITS = 16` and `THR_K_Q = 43186` (section 2, A2) are SUPERSEDED. The final names are
  `THR_C_Q = 99454` (= round(2**16 / 0.65896)), floor 1, and the A5 formula
  `thr_q = max(1, (S * THR_C_Q) // (n << 16))`, with the twin's `C_Q_EXT = 100247`. The `check_thr_k` spec uses these
  final names.
- **B2 reader list: add `reservoir/kernel_state.py:58` `("thr", "<f4")`.** It is a persisted KernelState field. There
  is no format change, because the rule overwrites `thr` every tick and adds no field.
- **Clock times** go on every A-header from A8 on.

**Rule 4:** three python calls in this addendum's work (seq_design demo runs), each preceded by its own lock check
(lock files absent).

## A9 enforcer #8773 conditions + #8772 scope (2026-11-06 18:35 -0600, before any selection or confirmatory run)

Bytes 0..75470 are unchanged (the file through A8 has sha12 `827ba3c38759`, 75,471 bytes). A9 governs where it differs
from A3, A7 and A8. No selection or confirmatory run has happened.

**E1: the NULL bar does not move with the data.**
- A8's pilot-scaled `delta_c = max(floor, 0.5 x pilot d)` is used for SIZING ONLY. It feeds sigma_plan's target,
  n_fixed, n_cap and the guard's planted effect.
- Reading NULL vs INCONCLUSIVE at the cap uses FIXED engine floors, which no data can move:
  - E1 contrasts: **0.10 MC**. This applies to C1, C2, C3b, C4 and T1, T2, T3b. For the non-inferiority contrasts C3a
    and T3a it is the margin, 0.10.
  - E2 contrasts: **0.05**, the fixed engine floor (`taught_problems.py:186`, all-correct solved predicate). 2/N_heldout_min
    is NOT used as the bar, because N_heldout_min is read at the pilot. It may raise the SIZING delta only. If
    2/N_heldout_min exceeds 0.05, the 0.05 bar is unreachable at sub-item resolution and the cap reads INCONCLUSIVE,
    which is the safe direction.
  - The E2 non-inferiority margin at x1 stays 0.05, also fixed.
- So at the cap: **NULL iff mde(n_cap; sigma_plan, alpha_f, .8) <= the fixed floor; otherwise INCONCLUSIVE.**
  - sigma_plan is the pre-registered planning SD. It is fixed from the pilot before any confirmatory seed and is never
    re-estimated from confirmatory data for this reading.
- A8's futility gate (a look whose mde <= delta_c) likewise uses the FIXED floor, not the pilot-scaled delta. That makes
  the futility gate data-independent too.

**E2: the real guard and its remedy.**
- If the REAL per-contrast guard (`seq_design.guard` with the pilot's sigma_plan) fails because the t-to-z mapping
  inflates the null rejection, the remedy is exact t-quantile boundaries at each look's df. A widened tolerance is
  never the remedy.
- The changed `seq_design.py` then gets a new sha, recorded in an addendum before look 1.
- The real guard's output file and its sha are posted before look 1, and no confirmatory seed runs before that post.

**E3: SUPERSEDED citation.** A7 PREREG.md:809 cites D13's bracket refusal ("a bracket wider than 0.0274"). It is
SUPERSEDED by D13 A3 (local curvature fit) and D13 A4 (two-arm contrast, in progress). The governing refusal is the one
below (D13 C1).

**#8772 rulings for D3 (g5-builder-3):**
- **B2 scope, disclosed: the matched-rate C4 backstop (A7) applies ONLY to E2** (pd_cell held-out accuracy).
  - E1's C4, on the MC streams for both rank-1 and multi, is decided on the RAW per-seed MC difference (method minus
    twin at C_Q_EXT 100247) only, with no matched-rate reading.
  - Consequence, disclosed: on E1 a residual rate gap between method and twin is NOT corrected. The A7 probe measured
    that gap at 0.0002 on engine percepts. On the MC streams it is unmeasured until the pilot, which reports it. Any
    rate-mediated difference on E1 is therefore credited to the mechanism. E2's matched-rate C4 is the backstop for
    that confound.
- **C2: one stopping rule.** D3's `seq_design.py` (sha12 `0fbdedf730f6`, or its successor under E2 above) governs every
  D3 contrast, including the matched-rate C4 in E2.
  - D13 supplies only the per-seed two-arm matched values, LB(method) - UB(twin), as defined in D13 A4.
  - D13's own O'Brien-Fleming design does NOT apply to D3's decision.
  - D3's looks, boundaries, futility and cap apply to the series of those per-seed values.
- **D13 C1: refusal and VOID.** A matched cell is REFUSED only when fewer than 4 seeds survive D13's per-seed screening.
  A REFUSED cell is VOID, which makes C4 INCONCLUSIVE as in A8 C1: no merge, nothing ships, and never a FAIL.

## A10 -- refused matched cell: non-cap look vs cap (2026-11-06 19:55 CST; D-380, enforcer #8824 condition; before look 1, no data)

Replaces the A9 line "A REFUSED cell is VOID, which makes C4 INCONCLUSIVE" with this exact rule (A9's other text stands):
- A matched C4 cell REFUSED (fewer than 4 seeds survive D13's per-seed screening) at a NON-cap look gets no boundary test
  at that look: no alpha is spent and the campaign continues to the next look. Skipping a look under fixed O'Brien-Fleming
  boundaries is conservative.
- A matched cell REFUSED at the CAP, or at a look where the campaign stops on another contrast, is VOID -> C4 INCONCLUSIVE:
  no merge, nothing ships, never a FAIL.
- A cell that is not refused is judged on its survivors; the survivors' n sets that look's df; the refused fraction is
  reported beside the verdict.
- This matches D13 A4 C1 (819946e3f831: "a refused cell at the n = 4 look is read at the next look"). D13 states only the
  n = 4 case; the cap case is decided here, because D3's seq_design.py is the one stopping rule (D13 A4 C2).

## A11 -- skipped-look alpha (2026-11-06 19:55 CST, written at this clock time; D-381, reviewer-4 #8850 note; before look 1, no data)

- A look skipped under A10 (a refused matched cell at a non-cap look) does not move any later look: every later look keeps
  the boundary pre-computed in seq_design.py for its planned information fraction, and the skipped look's alpha is never
  re-spent, carried forward, or redistributed.
- Header correction, disclosed: A10's header reads "19:55 CST", but the file was saved at 19:53:26 CST (mtime), and the
  clock read 19:53 when it was written. The header time was wrong; the text and its before-data status are unaffected.
  A10 is not edited (append-only).

## A12 -- existing-fixture inventory and redesigns (2026-11-06 20:51 CST, written at this clock time; phase-2 build finding; before any counted D3 data)

Corrects A-section text "Each of the 10 is UPDATED to the adaptive rule as a known-answer drive where v meets the rule's
thr exactly": that wording assumed every fixture could be re-numbered. The phase-2 run of the existing suite (22
pool-consuming test files; logs D3\logs\B3-B5, C1-C5) gives this inventory. No test is skipped, xfailed or loosened.
- **(a) Re-numbered (9: test_recurrent_pool :122, :144 x4, :152, :162, :397, :824, :832, :686; test_pool_selection
  :428-437/:453).** Each new expected value comes from an INDEPENDENT integer model, D3\oracle_handvalues.py (it does
  not import snn_data_lake). Its old-threshold column reproduces every original hand value (the faithfulness check).
  Old and new values side by side: logs\C1-oracle.log (531f315167e6). :686/:428 gain thr_c_q; _StrictThreshold becomes
  _StrictGain.
- **(b) Redesigned, SAME property, measured on the rule (C5, a3fc8f7c5776):**
  - :1052 delay chain / >= boundary: a lone unit CAN meet thr exactly with carried charge (lambda 1: tick-1 drive 65536 q
    -> thr_q = THR_C_Q; tick-0 drive THR_C_Q - 65536 q makes v == thr). It is kept as a lone unit and passes; the
    refraction case uses a 2-unit pool.
  - :258 period-2 startup diagnostic: a 2-unit pool (unit 0 self-weight -1e3, all-ones encoder; unit 1 zero row).
    Measured: T_in 1 -> {0.25, 0.25, 0.25} flagged; T_in 2 -> 0, not flagged; the leaky twin {0.406, 0.094, 0.094}
    differs.
  - :414 front_end zero-synapse: the phis are kept, plus an assert that front.v != carried.v. On U1 the front_end phi
    now equals carried's.
  - :880 and :1025 bundle in flight: step with drive [0, 0.5, 0] (unit 1 fires, a bundle is in flight).
  - :897 refracting host: a 2-unit pool [[0],[1]], eye encoder, percept [1.5, 0]. Refrac [0,0] vs [1,0], next tick
    [1,0] vs [0,0].
  - :963 float32 product: v0 in [0, 0.1), u in [0.35, 0.4), so thr >= 0.531 > max v 0.49 and nothing fires by
    construction.
- **HOSTED_SMALL (:1120), the R-b3 float red:** the exercise floor of 100 is UNCHANGED. The input grows from 64 to 128
  percepts (measured spread 64 -> 85 False, 96 -> 107 True, 128 -> 129 True; log C3 50930f5f6a18). The cross-P/thread
  red still fires through state_chain; the full 512-percept red fires too.
- **Behaviour changes of the ROW (not test edits), disclosed:**
  - :162 "Reset never fires" no longer holds: Reset now fires once. The stateful difference the test exists for holds.
  - The rule's 2**24 overflow refusal refuses any pool whose mean |drive| exceeds about 2700 (the old -1e6 self-weight
    fixture hits it, C4 1913a09e7195). The engine's mean |drive| is about 0.66, so the engine is unaffected; the refusal
    is loud, never silent.
- **Scope deviations from the declared lines, disclosed:** check_thr_k / thr_k_pin sit after step; a class-level
  __init_subclass__ replaces the module-level c_q assert; a GRADIENT_CLAIM NOT_A_RULE block above class KernelLsmPool
  declares _adapt_thr (gradient_claim_gate rc 1 without it, rc 0 with it). D11's lines (_tick :474-477, _start :595-637)
  and D2's mask code are untouched.
- **Order disclosure:** :1052 and :1120 were edited before g5-builder-3's hold message reached the row agent; their
  edits are exactly the ones above.
- **Open, not verified:** test_grower.py:248 (brain_five_arm_matches_t0) fails with "STDLIB perception tier ... launch
  fault" (B5 da3e216e3354). It reads as the arm subprocess failing to load the perception tier under
  CUDA_VISIBLE_DEVICES=, not D3, but it is checked on the base 2f5a9c22 before D3 can be called green. The D11 rebase is
  pending (D11 is not on int3).

## A13 -- #13 observable, as built (2026-11-06 21:23 CST, written at this clock time; before any commit and any counted D3 data)

- A12 said #13 (test_recurrent_pool :414, front_end window 0) keeps the phis "plus an assert that front.v !=
  carried.v". The independent oracle (D3\oracle_handvalues.py, log C6 15798e4954d3) shows front_end's v after U1
  EQUALS carried's ([0.75, 0, 1.125]), so that assert would prove nothing.
- As built, the SAME property (front_end has zero synapses from construction) is asserted on the charge in flight:
  front_end acc [0, 0, 0] vs carried acc [2048, 0, 2048]. The phis are renumbered from the oracle. Same property,
  different observable.
- Build review by g5-builder-3 (before commit): test_recurrent_pool asserts 364 (base 2f5a9c22) -> 367, tests 89 -> 89;
  test_pool_selection 355 -> 355, tests 85 -> 85. No skip, xfail, approx or tolerance in the added lines.
- #18 (test_grower.py:248) fails IDENTICALLY on the base 2f5a9c22 with no D3 code (logs D18 de19a4012ca2 base /
  3fc9fda83308 D3 worktree, "STDLIB perception tier at seed 0 arm live_a: launch fault"). It is pre-existing and
  env-bound, NOT D3; reported for its own fix outside this row.

## Default-path restatement (D14 s8 / D-411(2), filed 2026-12-05; append-only)
D3's live-path claim waited on D14 (D-411(2)); D14 supplies the default-path reach D3 found missing (D-409). D14 landed
on main (6701022e, 70f7c2cd, 382e43b8, 8873e7ba): Brain.tick -> _drive_reservoir -> reservoir.percept -> percept_drive
-> KernelLsmPool.step -> KernelTick.tick. D3 itself has not landed (98bafdae, Change A only, not on origin/main
f37dd1bf; no Change B found), so this restates the reach D3 may claim once built; it credits no D3 charge.
KP1: counted run 2026-11-11 05:15 -06:00 on a clean worktree of e0958ec3 (driver d14_reach.py sha12 eecec49b8c31), PASS rc 0, A 5211, B 1, KT 3145, P 393, TI 3144, KT-1 == TI == 8 x P, 800 ticks; log D14-RESERVOIR-DEFAULT/kp1_run.log sha256 f9b11e8784d292893016...; record D14-EVIDENCE.md s4 (A26.10). Gap, disclosed: e0958ec3 is the pre-merge branch tip, not an ancestor of origin/main (D14 landed as 6701022e/70f7c2cd/382e43b8/8873e7ba); KP1 has not been re-counted on main, and F32 has since changed posed reads to a fork of the pool.

## Default-path restatement (1a), 2026-12-10: format lines for the 2026-12-05 section above
Append-only; adds the 2026-12-10 1a format's missing lines to the section above, changes none of it. Read on origin/main 6380fd80.
1. Original claim: as quoted above; D3 credits no charge (98bafdae holds Change A only; not on main). D3 thread outcome since (PR 34 87c5e71e, 2026-12-05): constant threshold STAYS, adaptive twin NOT ADOPTED and moved off the live pool to reservoir/d3_per_tick.py.
2. Default reach today: REACHES (chain above, re-read on main: Brain.tick (brain.py:4159) -> _wake_tick (:2728) -> _drive_reservoir (:2771, def :2846) -> reservoir.percept (recurrent_pool.py:565) -> percept_drive (:593) -> KernelLsmPool.step (:825) -> KernelTick.tick (kernel_tick.py:282) -> _propagate (:206); the pool is make_reservoir (brain.py:129) = make_pool("lsm", PD_POOL_CONFIG = carried_state_campaign.TUNED {k 8, w 0.25, lambda 0.9, g 4, T_in 1}, "carried", window 0)). No D3 code is on that chain on main.
3. KP1 on main: OWED. The counted KP1 ran on e0958ec3 (pre-merge tip, not an ancestor of main). Re-count: `d14_reach.py` (sha12 eecec49b8c31, on Luan's PC under lanes/tickets/D14-RESERVOIR-DEFAULT, not in git) on a clean worktree of origin/main 6380fd80, `make_brain(seed=0)` on a throwaway NORD_HOME, 800 ticks, the frozen REACH-PROBE-PLAN rules (`TI == KT - 1`, `KT - 1 == 8 x P`). Seed 0 is KP1's own frozen seed (structural count), so no board block is claimed. The driver's head-moved rule VOIDs a run off its pinned tree, so a dated D14 A-section re-pins it to main first. Runs on Luan's PC through HEAVY-RUN.lock. F32 (posed reads a reset fork of the pool) is on PR 30, not on main; the re-count is of main as is.
4. Status on the default path: NOT CARRIED (no D3 charge exists; the twin is off the live path).
5. P8: NULL-RECORD d3-ext-only-twin (32 seeds, mde 0.037) in PR 34's d3-per-tick-null-record.md, with its >= 2,560-unit scale re-test owed; that record governs, not this file.

### C+D fold, 2026-12-10 (append-only; supersedes the wording above where it differs)
- Line 3 (C+D): the dated D14 A-section that re-pins d14_reach.py commits the driver's bytes with their full sha256 beside the re-pin, since the driver is not in git.
- Line 2 term (D, all six rows): read "REACHES (structurally; row not landed)".

### KP1 on main, 2026-12-14 (append-only; supersedes line 3 above)
3. KP1 on main: CARRIED (kernel-reach clause), 25db1218. One counted run of driver v4.1 (d14_reach.py sha256 6ec7f0a66128...) on a clean worktree of main 6380fd80, make_brain(seed=0), 800 ticks: PASS, KT 394, TI 393, P 393 (KT - 1 == TI == 1 x P, T_in 1 on the TUNED pool), A 5211, B 1, no feed or drive refused, observe() width 64, same pool at the end; pre-data D14/A-REPIN-MAIN-1210.md (C+D confirmed), result D14/KP1-MAIN-RESULT-1214.md on branch claude/d14-repin-1210 (C+D signed). It carries the kernel-reach clause only: any "grower/learner reads the reservoir" claim stays NOT MEASURED, and the D14 d + 256 grower-feed clause is NOT ON MAIN. Line 4 is unchanged.
