# D2 PREREG: reservoir recurrent mask selected by task-free criticality plus small-world objectives

Row D2 (owner D-352, design study idea #2). Worktree `D:\AI-project\lanes\d2-1106`, branch `claude/d2-1106`
off int3 `2f5a9c22`. Phase 1: pre-registration only. No src edit has been made.
Rules file `ROW-AGENT-RULES.md` sha `5fe7252c64c5`. The D-353 section was added at g5-builder-3's request.
Basis probe: `probe_basis.py` (sha `d559a0a25f22`) and its output `probe_basis.json` (sha `90a6d23dd8b1`),
both in this folder. CPU only, 15 s, read-only.

## 0. THE BLOCKING FINDING (read first)

At the live configuration, choosing a different mask cannot bring the pool near criticality.
The live pool uses `carried_state_campaign.TUNED` = {k 8, w 0.25, lambda 0.9, g 4, T_in 1}.

The probe measured sigma_damage (defined in section c) at N=256 on recording seeds 100-103:

| mask (same drawn weights, in-degree k=8) | C | L | sigma_damage mean (sd, min-max) |
|---|---|---|---|
| random, the incumbent `_lsm_draw` | 0.055 | 2.30 | 0.384 (0.043, 0.331-0.424) |
| ring lattice, beta 0 | 0.643 | 16.44 | 0.385 (0.104, 0.298-0.534) |
| small world, beta 0.1 | 0.465 | 3.24 | 0.375 (0.069, 0.303-0.442) |
| small world, beta 0.3 | 0.243 | 2.62 | 0.361 (0.030, 0.328-0.399) |
| self-loop (constructed subcritical red) | 0 | unreachable | 0.113 (0.028, 0.087-0.150) |
| random mask at `R_B3_WITNESS` k32/w1/g8 (constructed supercritical red) | n/a | n/a | 1.070 (0.006, 1.062-1.075) |

Two results follow:
- Varying the mask moves sigma by about as much as varying the seed (about 0.05 vs 0.04).
- Every mask sits near 0.38, far below the criticality band [0.95, 1.02].

The levers that reach sigma ≈ 1 are the weight scale w and the gain g, not the mask. Under a mask-only scope, the
criticality objective has no admissible candidate. That is a structural null by P8 amendment item 4, and the probe is
that argument's own check. I will not weaken "near 1" into "closer to 1 than random". g5-builder-3 picks one of:
- **(a) mask-only, as the row is written.** Criticality is recorded as a structural null at TUNED. The row reduces to
  small-world-only selection, which is not idea #2. Recommended disposition: do not build. Revert, do not claim, and
  the owner decides.
- **(b) select over (mask, w) or (mask, g) at the fixed synapse count N·k.** This can reach the band (the k32/w1/g8
  witness overshoots it), but it changes TUNED, which lies outside "the mask draw". It needs an explicit scope
  widening, and an owner ruling because TUNED is a G1(b) campaign result.
- **(c) measure on the D3-stacked head first.** D3's threshold `mean|drive|/k` changes the effective gain and
  therefore sigma. A mask selected before D3 lands can be invalidated by D3. This is a real ordering dependency, not
  just a line-range conflict.

The sections below pre-register the build under (b) or (c). Under (a), only sections b, c-red and h apply, and the
fallback fires immediately.

## a) Exact scope

Changes, all in `src/snn_data_lake/reservoir/recurrent_pool.py` at int3 2f5a9c22:
- **New code after L314** (after `_lsm_draw`, before the BLAS-limiter markers at L317):
  - `select_stream(seed)`: a named, seeded `random.Random` stream, `f"d2-select|{seed}"`, on the same pattern as
    `join_stream` L324.
  - `damage_sigma(pool, percepts, ...)`: the perturbation trace, scored by the reused estimator.
  - `small_world(pre)`: C and L, computed with a sequential sum.
  - `select_mask(seed, n, k, w, config, M)`: draws M candidates, rejects any with sigma outside the band, then
    ranks the rest by small-world index.
- **`make_pool` L922-945:** the `_lsm_draw` call at L940 feeds the selector when `mask="selected"` is passed. The
  selection is **opt-in**. The default stays the incumbent random draw until the lineage question (open question Q4)
  is answered.

Not changed:
- `_lsm_draw` (L306-314) stays as it is. It is the control's generator and R-b0's parity source.
- **D3's lines are not touched:** `THR = LSM_THRESH` (L577), `_start`'s `thr` fill (L626), and `policy_of`'s
  `"thr"` (L872).
- `KernelLsmPool`'s step, carriers, `host_policy`/`lineage_policy` (L857-889) and fingerprints (L841) are not
  touched. `kernel_tick.py`, which builder-1 owns, is not touched.
- Weights are unchanged under (a) and (c). Under (b), the w or g factor is chosen at build time and recorded.
- `w_in`, joins (`draw_join`/`apply_join`), `brain.py`, `criticality_regulator.py` and `neuronal_avalanches.py` are
  not touched.

Snapshots and lineage:
- `pre` is in `params()` (L516) and `_live_edges()` (L639). So `params_fingerprint` and `fingerprint` already cover
  the selected mask, and `host_policy`/`lineage_policy` (arithmetic, not draw law) do not change.
- Consequence: `readout/posed_problem.py:190` refuses a restore when `params_crc != pool.params_fingerprint()`. Any
  lake record built under the random law refuses under a new law. That is correct, and it is why the default must not
  be swapped silently.
- The selection is a pure function of (realization seed, config, M, band). P4d's "rebuilt at start" therefore holds:
  the seed is the lake record, and `select_mask` rebuilds the same `pre` bit for bit.
- The objective runs under `_blas_threads(1)`, P fixed by the lineage (`_lineage_host`), with no `urandom`. The
  selected mask must be byte-identical across thread counts (determinism gate) and across save and restore (replay
  gate).
- The selection's record is a lineage flag or a new realization index (Q4). It carries the selection seed, M, the
  chosen candidate index, its sigma, C and L, and the `pre` CRC.

## b) P2: existing mechanisms for the same job

Tree check, run with `git.exe grep` on `origin/main 847706a7` and int3 `2f5a9c22`:
- Pattern `small_world|smallworld|clustering_coef|path_length|watts|strogatz|branching_ratio|networkx|
  average_clustering|degree_preserv|double_edge_swap`.
- **Known positive, the grep fires:** `branching_ratio` hits `instruments/neuronal_avalanches.py:128` and
  `reservoir/criticality_regulator.py:30,177,195,355` on both refs.
- **No small-world or graph-objective implementation exists** on either ref. `sleep/episode_consolidation.py:220`
  only mentions small-world as decoration. `graph-exists.js` returned one unrelated hit
  (`world_kb_stream.py:738`, a masked-slot domain).

The mechanisms considered:
1. **`_lsm_draw` (recurrent_pool.py:306)**, the incumbent random draw. The row replaces its role as the live pool's
   mask law.
   - Its unique capabilities: R-b0 parity with `spiking_ssm.build_reservoir`, the campaign's realization seeds, and
     prefix stability for joins.
   - These are kept by keeping `_lsm_draw` as the candidate generator and the control's generator. Candidate 0 of
     every selection is exactly the incumbent draw.
   - Retirement step: when the downstream check (section c) and the owner GO make the selected law the default, the
     random law stays only as the named control's generator, not as a live alternative. No mode flag survives on the
     live path.
2. **`criticality_regulator.CriticalityRegulator` (criticality_regulator.py:62)**, a different job: closed-loop
   control of a knob on its own 64-unit side pool. It is REUSED, not duplicated:
   - The estimator `BranchingNetwork.measured_branching_ratio` (`neuronal_avalanches.py:128`) is called as is.
   - The band `CriticalityRegulator.band = (0.95, 1.02)` (criticality_regulator.py:87) is read, not restated.
   - Its cascade protocol (`measure`, L174-196) does **not** transfer, and this is measured. Under TUNED, an undriven
     single spike delivers at most w = 0.25, below THR 1.0. So the cascade sigma reads 0.000 on all four live masks
     and all four seeds. That reading means "no undriven propagation is possible", not "sigma = 0".
   - What is ported is the estimator applied to a damage-spreading trace. Pairs are the Hamming distances
     (d_t, d_t+1) between a pool and its once-kicked twin under the same drive. The trace is fully observed (every
     unit is compared), which satisfies the estimator's stated precondition at L132.
   - Planned marker: `# distinct-from: reservoir/criticality_regulator.py -- its measure() L174 drives undriven forced
     cascades on its own pool; here the SAME estimator (neuronal_avalanches.py:128) scores a damage trace on the
     driven live pool, where its cascade protocol reads 0 by construction (probe_basis.json)`.
3. **`sleep/structural_rewiring.py`** does sleep-time DEEP-R rewiring on other substrates and was refused twice in
   its own header. It is not the reservoir's build-time mask, so there is no overlap.
4. **R-b4 `pool_noise_red` / `LsmPool.perturb` (recurrent_pool.py:519, 1313)** is reused for the kick's form.
   `perturb` uses `urandom`, so the selector uses a seeded kick from `select_stream` instead. The rest of the twin
   method (`copy.deepcopy`, L891) is reused.

## c) P8: success criterion, reachable red, control, attribution, fallback

- **Criterion 1, criticality admission (task-free).** A candidate mask is admissible only if its sigma_damage lies
  inside `CriticalityRegulator.band` [0.95, 1.02]. sigma_damage is pooled over a fixed seeded battery of P kicks on a
  fixed seeded random-percept stream, after BURN percepts. The selector picks the admissible candidate with the
  largest small-world index S = (C/C_rand)/(L/L_rand). C_rand and L_rand come from the incumbent draw at the same
  seed. If no candidate is admissible, the selector REFUSES. It never falls back to a nearest-sigma candidate.
- **Band transfer, disclosed.** The band was calibrated on undriven cascade sigma of a 240-unit pool, and here it is
  transferred to driven damage sigma. The two constructed reds below are what justify the transfer.
- **Reachable reds, both measured in the probe:**
  - self-loop mask (subcritical by construction): 0.087-0.150, rejected.
  - k32/w1/g8 witness (supercritical): 1.062-1.075, rejected.
  - Both are built by test code and recorded. The live TUNED masks (0.30-0.53) are a third, natural red: they are
    rejected too.
- **Instrument red, recorded verbatim.** The first probe run kicked v = 1.0. That decays to 0.9 before the threshold
  test, so every sigma read 0, including the supercritical witness. KICK = 2.0 fixed it. The witness reading 1.07 is
  the known positive that proves the detector fires. The selector's tests carry this kick-below-threshold twin as a
  red.
- **Control, which is not the method.** A degree-preserving (in AND out) edge-swap shuffle of the SELECTED mask with
  the same weight multiset and N·k synapses:
  - swaps exchange the pre entries of two edges;
  - multigraph semantics are kept (duplicates and self-loops are allowed exactly as `_lsm_draw` allows them, in both
    arms);
  - the swap stream is seeded `d2-shuffle|seed`.
  The incumbent random draw at the same density is a second control.
- **Downstream check, which never touches SHD labels.** SHD does not consume this pool: there are zero
  `recurrent_pool` references in `sensorimotor/`, and building that path is out of scope. The reachable read is
  `instruments/memory_diagnostic.py`'s pool arm (L880-898, `rp.make_pool`), its registered reference readout for
  this pool. The arms are selected, shuffle control and incumbent, at equal N·k, on paired seeds. The selected arm
  must beat BOTH controls one-sided, or the claim is not made.
- **Per-item attribution** uses three neuters:
  - criticality term off (rank by S only);
  - small-world term off (any admissible candidate, the first in draw order);
  - selection off (incumbent).
  Each is compared with the full selector on the same paired seeds.
- **Fallback (P4d, D-353 binding).** The reservoir is an owner-drawn part. A measured null never deletes it, or the
  incumbent draw. On a null or an unreachable red, D2's implementation is REVERTED and not claimed, a NULL-RECORD is
  written, and the owner decides. The scale is named:
  - the units the method acted on (256);
  - ticks per run;
  - seeds;
  - the mde;
  - re-test axis = units (capacity mechanism), so the 10x re-test is at 2560.
  A measured harm (selected below incumbent past the bar) means revert with no re-test.

## Engine part + engine outcome (D-353)

- **Engine part.** D2 serves the LIQUID RESERVOIR, the engine's second network (P4d). It changes how the
  reservoir's recurrent wiring is drawn at build time. It changes nothing in the brain network, the grower or the
  return path.
- **What the reservoir feeds.** The live chain, at int3:
  1. `g5_readout_cells.pd_pool` (L702) calls `rp.make_pool`.
  2. `pool_features` (L725) produces the 256-vector.
  3. `g5_part_d_cells._Drive` (L196-198) and `readout/posed_problem.OwnedPartDReader` (L54) take it; these are the
     readout neurons driven by the reservoir.
  4. The posed actor follows.
  5. `engine/brain.py:5522-5534` runs `_g9_publish_context` / `_g9_sync_context`, which return into `brain._ixn`.
- **Engine outcome if D2 works.** A reservoir nearer criticality should give the readout more separable, longer-lived
  pool features. The engine-level read is a posed problem's held-out solve score on a throwaway home, in three
  arms (selected, degree-preserving shuffle, incumbent) on paired seeds. Its P4d neuter is the existing `pd_pool`
  neuter mode (zeroed `w`, L713-720), which must lose.
- This is an **integrator-queue run**, not a cheap probe. No engine-level claim is made from the pool metric or
  `memory_diagnostic` alone. If the posed-problem harness cannot run three arms at equal budget, the engine outcome
  is stated as NOT YET REACHABLE, and the row claims only the reservoir read.

## d) P3 runtime-use check (D-351 method)

- On a throwaway home (`substrate.home.throwaway_home`, `assert_not_live_home`; harness pattern
  `tests/test_g9_posed_actor.py` L50-123, which builds a brain with a posed problem), pose one problem.
- A profiler or counter must show `select_mask` and `damage_sigma` are called on the path
  `make_pool → pd_pool → _Drive` during the live tick.
- The selected `pre` CRC must appear in the actor's snapshot `params_crc`.
- Known positive: the same counter on `rp.make_pool` itself, which the incumbent path already calls, must read ≥ 1.
- Without a posed problem, the pool is never built (`brain.py:5496`), and the check says so.

## e) P1: numbers and their basis

- The band (0.95, 1.02) is read from `criticality_regulator.py:87`.
- KICK = 2.0 is above threshold after one decay (1.0 / 0.9 = 1.11). The basis is the measured instrument red.
- The probe's 160 kicks give 92-541 pairs per pool.
- The seed-to-seed sd of the incumbent's sigma_damage is 0.043 (n = 4, measured). Under (b)/(c), the battery size
  is set so the selection's sigma SE is ≤ 0.01 (about 20x fewer than the across-seed sd, from a pilot at GO).
- Candidate count M and the S terms come from the pilot's admissible-fraction measurement, not a habit number.
- The downstream readout seed count is NOT set now: there is no measured variance of the readout metric. A pilot at
  GO gives it, and the campaign runs as a pre-registered sequential design (looks, alpha spending, futility bound,
  hard cap) per the P1 amendment.

## f) Runs

| run | where | est. time | peak RAM |
|---|---|---|---|
| basis probe (done) | CPU | 15 s | < 1 GB |
| selector unit tests and reds | CPU | < 2 min | < 1 GB |
| pilot (admissible fraction, sigma SE, M) | CPU | ~5-10 min | < 2 GB |
| `memory_diagnostic` 3-arm sequential campaign | CPU | ~30-90 min; the bound comes from the pilot | < 4 GB |
| engine-level posed-problem 3-arm read on a throwaway home | integrator queue | unknown until the harness is sized | brain-sized |

No GPU run.

## g) Raising ambition (self-applied)

- **Rung picked:** build-time selection under a band reused from the regulator, with a degree-preserving control and
  three-neuter attribution.
- **Rung above:** closed-loop regulation of the LIVE pool's sigma, merging `criticality_regulator`'s knob into the
  real reservoir (a P2 merge).
  - **Ruled out by:** the R-b5 freeze contract. The pool's parameters are fixed at the boundary fingerprint
    (`_at_boundary` L479, `frozen` L409), and a live knob breaks it. Selection at build time keeps the contract.
- **Outside judge:** `memory_diagnostic`'s registered readout, plus the engine-level posed-problem read. Neither is
  computed by the selector.

## h) Pre-mortem

1. At TUNED, no mask is admissible (measured). Building mask-only produces a selector that always refuses. That is
   why the scope decision sits at the top.
2. Under (b), changing w or g may help sigma but hurt the readout. The downstream check catches this, and it may
   null.
3. D3's adaptive threshold lands after D2 and moves sigma, which invalidates the selected masks. Stack order matters
   (Q3).
4. The damage sigma's pair count at near-silent drive is small and noisy, so selection could chase noise. The pilot
   must measure the SE before M is fixed.
5. A new mask law breaks restore for existing lake records (`posed_problem.py:190`). Making the selected law the
   default silently would fail every replay of earlier records. It stays opt-in until Q4.

## Open questions for g5-builder-3 (before GO)

1. **Scope:** (a), (b) or (c) from section 0. (a) means do not build. (b) needs a scope widening, and an owner
   ruling because TUNED is a G1(b) campaign result.
2. **Under (b): which lever?** w or g, at fixed N·k synapses. The synapse budget is unchanged in all arms.
3. **Stack order with D3.** Must D2's selection be measured on the D3-stacked head? If yes, D2 waits for D3's
   threshold code.
4. **Lineage record of the selection:** a lineage flag vs a new realization index (`INDEX`/`realization_seed`
   L158), and when, if ever, the selected law becomes `make_pool`'s default given the `posed_problem.py:190` restore
   refusal.
5. **Downstream metric:** is `memory_diagnostic`'s pool arm (which endpoint, which bar) the registered pool-level
   read? Who sizes the engine-level posed-problem 3-arm run in the integrator queue?
6. **Band transfer:** accept the regulator's (0.95, 1.02) on driven damage sigma, given the two measured reds, or
   require the band to be re-derived for the driven pool first?

## RULING D-355 (orchestrator, 2026-11-06 ~17:xx CT; recorded by g5-builder-3, before any D2 build or data)
Option (c). D2 is PARKED until D3 merges to int3. Then sigma vs mask is re-probed on the D3-stacked head with the
SAME reds (supercritical k32/w1/g8 witness, self-loop mask) and the same probe script (probe_basis.py d559a0a25f22,
pointed at that head). If the mask still cannot move sigma into the band, D2 is recorded as a NULL at that scale
(TUNED + D3 threshold, mask-only, 256 units) and is NOT built. Option (b) (a w or g lever) changes the G1(b) TUNED
campaign result: owner's call, asked only if (c) nulls. Option (a) (small-world only) is not idea #2 and does not
run under that label. If (c) passes, this PREREG is re-issued with the engine-level read sized by power from a
measured SD (P1, sequential) on the engine's posed problem, three arms (selected / degree-preserving shuffle /
current draw), before GO.
