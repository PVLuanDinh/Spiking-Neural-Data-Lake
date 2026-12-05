# D13 PREREG: the accuracy-vs-spike-rate knee instrument (PHASE 1, no src edits)

Row D13 of `lanes\tickets\DESIGN-ROWS-1106.md` (D-352), owner lane g5-builder-3, worktree `D:\AI-project\lanes\d13-1106`
(branch `claude/d13-1106` off int3 `2f5a9c22`, clean at write time). Rules: `ROW-AGENT-RULES.md` (sha 5fe7252c64c5).
Source idea: `DESIGN-STUDY-1106\DESIGN-STUDY-REPORT.md:42` and `spikingbrain-study.md:42,58-61` (SpikingBrain Table 11,
Pattern D: "pre-register every threshold or coding change as a curve of accuracy against spikes per unit per tick, and
choose the knee before the run"; control: "the same spike budget reached by a global threshold shift").

## 0. Phase-1 probe (read-only, CPU, done 2026-11-06) and what it changed

`D13\probe_shd_curve.py` (writes only `D13\probe_shd_curve.json`): eval-time `v_th` scale sweep (13 scales, 0.25..8)
on the four existing SHD DEV checkpoints `e2\out\A6C-BASE_s6..s9\best.pt` (hidden 64, 700 ch, n_dev 1787, speakers
10/11; TEST file never opened). Accuracy and rate come from ONE pass of `EpropAudioNet.forward`
(`plasticity/eprop_kernel.py:162-181`: `logits_sum` = shd_frames S_sum, `latent_sum` = per-unit spike counts).
Wall < 3 min total, import path proven = the worktree.

Findings that are now binding design inputs:
1. **The eval-time curve is an inverted U, not a saturating curve.** Accuracy peaks at the trained threshold (scale
   0.85-1.0 on all 4 seeds: 42.6 / 44.5 / 39.7 / 47.3 %) and falls on BOTH sides (scale 0.25: 22-28 %, rate 0.38-0.44;
   scale 8: 13-22 %, rate 0.035-0.050). A knee is therefore defined only on the RATE-LIMITED BRANCH (section 3.1).
2. **The naive method failed its own non-method control.** Isotonic fit + max normalized chord distance (Kneedle-like)
   gave D = 0.14 / 0.16 / 0.54 / 0.19 on the real branches but D95 = 0.90-0.92 on SHUFFLED rate-accuracy pairings
   (2000 shuffles each): shuffling makes the isotonic fit a step, which the chord statistic reads as a sharp knee. That
   is a REACHABLE RED that fired before any data run, and it forces the two-stage design of section 3 (curve existence
   first, knee significance against a measured-noise LINEAR null, never against a shuffle).
3. Seed SD at the trained threshold = 3.2 pp (4 seeds); the per-point dev-split SE at acc ~0.4 is
   sqrt(.4*.6/1787) = 1.16 pp. These are the noise bases of sections 3 and 6.

## 1. Engine part + engine outcome (D-353; P4d read in the file, `docs/POLICIES.md:542-621`)

- **Engine part.** D13 is an instrument of the engine's LIQUID RESERVOIR and of its EAR (the SHD audio encoder).
  It reads, per operating point, (a) the task accuracy of the READOUT driven by a population and (b) that population's
  spikes per unit per tick:
  - reservoir: the hosted `KernelLsmPool` (`reservoir/recurrent_pool.py:554`, threshold `THR = LSM_THRESH` at `:577`,
    written into `state.arrays["thr"]` at `:626`) as it drives the Part D label readout through
    `instruments/g5_part_d_cells.py::_Drive` / `pd_cell` (`:178`, `:325`) -- the SAME pool path the live G9
    `readout/posed_problem.py::PosedActor` builds (`:66-89`, called from `engine/brain.py:5538`);
  - ear: the e-prop SHD hidden layer (`sensorimotor/eprop_shd.py::EpropAudioNet`, `v_th` at `:180,194`, spike rule
    `:297-298`) as it drives its 20-class readout.
- **Engine decision its readout informs:** ACCEPT or REJECT a threshold/coding change to the reservoir or the ear.
  A change is accepted on D13's reading only if it beats the incumbent at matched spike rate (section 3.4); a change
  that merely slides along the incumbent's own curve (fewer spikes, proportionally less accuracy) is rejected as "no
  better than a global threshold shift".
- **First consumer:** row D3 (partition-level adaptive threshold `mean|drive|/k` replacing the constant `THR`). The
  run that charges D13 is D3's verdict run: D3's arms swept on the pool's Part D readout task, D13's comparison rule
  computing the accept/reject that D3's commit is gated on (a PROPOSED gate: D13 cannot bind D3 alone; open
  question 1 asks g5-builder-3 to make it so). Second consumer (pending, none open today): any SHD
  encoder threshold/coding row (training-tier sweep, GPU queue, section 7).
- **P3 consequence:** if D3 is dropped or does not consume D13's verdict by the arc's closing record, D13 has no
  consumer and is RETIRED (P3 disposition 2), not parked.

## 2. Exact scope (what changes, what does NOT)

Changes (phase 2 only, after GO):
- NEW `src/snn_data_lake/instruments/rate_knee.py` (pure numpy, brain-free, no lake): `branch()`, `curve_exists()`,
  `knee()`, `knee_ci()`, `compare()`, `pool_rate_tap()`, `self_check()` (the four reds of section 4). Registered in
  `snn_data_lake/__init__.py`'s instruments region list and `run_selfchecks` (so its reds run in CI).
- NEW `tests/test_rate_knee.py` (written first, red before the module exists).
- NEW ticket-side adapter `lanes\tickets\DESIGN-ROWS-1106\D13\shd_knee.py` (SHD DEV eval-tier sweep; depends on the
  SHOWCASE memmap + `shared\shd_frames.py`, which is NOT SNDL source, the same disposition as `e2\e2_run.py`).

NOT changed: `reservoir/recurrent_pool.py` (the threshold knob is D3's; D13 reads `s` through the pool's existing
observer, the one `feed_readout.pool_first_spikes` already uses, `growth/feed_readout.py:28-35`);
`shared\shd_frames.py` (its sha `fa48d79d2dd0` is pinned by `e2_run.py:41,66`); `eprop_kernel` / `eprop_shd` forward
(read only, so no pin capture needed); `instruments/energy.py`; `tools/fanout_bisect.py`; the five brainstem files.

Placement (P3/P4c): the core lands in `src/.../instruments/` because P4c (`POLICIES.md:442-453`) says every build is
governed from the start and a verdict-gating statistic must be gated itself; the SHD adapter stays ticket-side only
because its data harness is ticket-side. Dormancy: `rate_knee` is reachable from its consumer's campaign instrument
(D3) once that lands; until then it is not on any live root, so phase 2 must read `dormancy_gate --assert` and, if red,
add ONE `EXEMPT` row `("wire", "D13 accept/reject statistic; consumer D3 verdict run; retire on no consumer by arc
close", "<D3 row id>")`, never "permanent". No learning-verb method, so `method_dormancy_gate` is unaffected.

## 3. The method (pre-registered; frozen at this file's sha)

3.1 **Curve and branch.** Input: operating points p_1..p_K (a threshold scale or a coding parameter), each with
accuracy a_k (held-out: SHD DEV / Part D FUTURE split) and rate r_k = spikes / (units x counted ticks) of the
readout-driving population (settle ticks excluded for the pool, as `pool_first_spikes` excludes them). Refusals,
ported from `tools/fanout_bisect.py:20-26` (its two refusals) and `:78-91` (CENSORED):
(i) REFUSED if Spearman |rho(p, r)| < 0.9 (the parameter does not move the rate, so there is no rate curve);
(ii) REFUSED if max a_k < chance + 10 pp (SHD chance 5 %, Part D chance = 1/labels): a failing incumbent makes every
tolerance meaningless. The branch = points with r_k <= r at max a (ties to the lower rate); the over-firing branch is
reported, never knee'd. K_branch >= 6 or REFUSED (the probe gave 8-9).

3.2 **Stage 1, curve existence.** One-sided exact permutation test of Spearman rho(r, a) > 0 on the branch, p < .05.
Fails -> "NO CURVE" (no knee is reported).

3.3 **Stage 2, knee.** Isotonic (PAVA, nondecreasing in r) fit; normalize r and fitted a to [0,1] on the branch;
D* = max(a_n - r_n), r* = its rate (Kneedle/chord-distance). Significance against a MEASURED-NOISE LINEAR null: OLS
line through the branch, B = 2000 replicates line + N(0, SE_k) with SE_k the per-point dev-utterance bootstrap SE
(binomial fallback sqrt(a(1-a)/n)); knee iff D* > q.95 of the null D*. Else "NO KNEE (linear)". A knee at the
branch's lowest- or highest-rate point is CENSORED, never a value. Location CI: hierarchical bootstrap (seeds, then
dev utterances resampled with the SAME indices at every operating point, so the pairing across points is kept),
B = 2000, 95 % percentile CI of r*.

3.4 **Comparison rule between two curves (A = incumbent, B = change), paired seeds.**
- PRIMARY, accuracy at matched rate: r_m = A's pooled knee rate r*_A if A has a significant bracketed knee, else the
  median rate of A's branch (pre-registered fallback). Per seed, linear interpolation of each curve's raw branch at
  r_m (no extrapolation: r_m outside B's branch range -> that seed is REFUSED and counted). d_s = a_B(r_m) - a_A(r_m);
  the paired t is computed by `instruments/paired_contrast.contrast` (REUSED for the statistic only, not restated).
  ONE stopping rule decides: B is ACCEPTED iff, at a pre-registered look, t exceeds that look's Lan-DeMets
  O'Brien-Fleming critical t (section 6) and mean d >= +3 pp. `T_BAR` is NOT used as a second bar (no double gating).
- SECONDARY (descriptive, gates nothing alone): knee shift dr* = r*_B - r*_A, "moved" iff the paired-seed bootstrap
  95 % CI excludes 0 AND |dr*| >= half the median rate spacing of A's grid (the resolution floor).
- This IS the design study's control: A's curve is the global-threshold-shift sweep, so "B beats A at matched rate"
  means "B beats the same spike budget reached by a global threshold shift".

## 4. P8: reachable reds, the non-method control, attribution, fallback

Synthetic battery (`rate_knee.self_check`, run in CI): K = 12 rates uniform on [0.02, 0.40], noise SD 1.16 pp
(measured, section 0.3), 1000 replicates per curve, seeded:
- R1 LINEAR (a = 15 + 75 r): must read NO KNEE in >= 93.5 % of replicates (5 % FPR + MC tolerance). Red if not.
- R2 PLANTED KNEE (slope 300 pp/unit up to r0 = 0.12, slope 10 after): significant knee with |r* - r0| <= 0.035
  (one grid step) in >= 80 % of replicates. Red if not.
- R3 NOISE ONLY (a = 30 flat): NO CURVE or NO KNEE in >= 93.5 %. Red if not.
- R4 REFUSALS: a parameter that leaves r constant -> REFUSED; max a below chance + 10 -> REFUSED; knee planted at the
  branch edge -> CENSORED.
Each red is CONSTRUCTED and recorded by flipping the method: R1/R3 must fire red with the significance step removed
(the naive statistic, as section 0.2 already observed), R2 must fire red with r0 moved 3 grid steps.

**Control that is not the method: shuffled-rate pairing.** On every REAL curve the instrument reads (SHD and pool),
1000 permutations of the (r_k, a_k) pairing are run through the WHOLE pipeline; >= 93.5 % must read NO CURVE or
NO KNEE (expected ~95 % since stage 1 passes ~5 % of shuffles by construction; 93.5 % is the same MC tolerance as
R1/R3, so the control does not red on Monte Carlo noise). If the real curve's reading is not distinguishable from its shuffles, the reading is void.

**Real-data known positive (retrospective, CPU):** W128 s0/s1 (A) vs W512 s0/s1 (B), existing plain-architecture E2
checkpoints paired by seed index. Load path VERIFIED in phase 1 (all four load into plain `EpropAudioNet`; probe
curves): at matched rate ~0.17-0.18 spikes/unit/tick W128 reads 40.5 / 43.0 % and W512 reads 51.6 / 53.1 %, about
+10 pp. Width differs (128 vs 512), so this is a known positive for "the curve moved at matched per-unit rate", not
for a threshold rule. With 2 pairs it is DESCRIPTIVE: D13 must read every per-seed d > +3 pp, both curves pass
stage 1, and the shuffle control holds; if not, the instrument is insensitive and is deleted. (A8-XALL, first
considered, does NOT load: its state carries `D_in` delays, so the fixed-`v_th` forward cannot reproduce it.) Disclosed contamination
(P8 item 4): both checkpoints were early-stopped on DEV, so the DEV curve is not a clean held-out estimate; the bias is
shared by both arms of a paired comparison and is stated beside every SHD reading.

**Attribution:** the two stages are neutered one at a time on R1-R3 (stage 1 off; linear-null off -> shuffle null);
each neuter's change in R1/R3 FPR and R2 power is reported per item.

**Fallback:** any of R1-R4, the shuffle control or the real known positive fails after build -> the row is DELETED
(not weakened). A null of the instrument itself is STRUCTURAL (a constructed-input red), so no 10x re-test applies;
NULL-RECORD scale line: K = 12 points, 1000 replicates, 4 seeds (SHD), n_dev 1787.

## 5. P3 runtime-use check (D-351 method)

D13 is an instrument, not a tick path; what must be shown live is that its pool tap reads the live pool. Phase 2,
on a throwaway brain home (`SHOWCASE-EXP\brain\brain_run.py` throwaway_home / assert_not_live_home pattern): build the
brain, construct the G9 Part D reader's pool, step it, and show (a) `pool_rate_tap` totals equal an independent sum of
`pool.s` over the same counted ticks (known positive: equality on >= 100 ticks with nonzero spikes); (b) the tap is
sensitive: rate at `thr` x 0.5 > rate at `thr` x 1 > rate at `thr` x 2 on the same percepts (via D3's knob, or a
throwaway write to `state.arrays["thr"]` in the test only); (c) a profiler/counter shows the tap's observer was called
on every counted tick. Est. < 5 min CPU.

## 6. P1: sample size (measured basis, sequential)

- Basis: SHD DEV seed SD at the operating point 3.2 pp (probe, 4 seeds); unpaired SDs of E2 arms 2.3-3.2 pp (n = 4
  each; 5.2 pp worst, A8-XALL). Paired-difference SD not yet measured: the pre-registered worst case is the
  independent bound sqrt(2) x 3.2 = 4.5 pp.
- Effect the accept claim needs: +3 pp at matched rate (about one seed SD; a smaller gain is not worth replacing an
  incumbent threshold rule).
- Fixed-sample target, one-sided .05, power .8: n = ((1.645 + 0.842) x 4.5 / 3)^2 = 13.9 -> 14 seed pairs.
- Sequential: looks at 4, 8, 12, 15 pairs; Lan-DeMets O'Brien-Fleming alpha spending; non-binding futility (stop for
  futility only at a look whose mde <= 3 pp); hard cap 15 (14 x OBF inflation ~1.02, rounded up). Boundaries checked by
  simulation before any campaign (planted null keeps FPR <= .05; planted +3 pp crosses with power >= .8).
- This design binds D13's SHD-tier comparisons. For the RESERVOIR tier the paired SD on the Part D task is not
  measured; D3's campaign owes a 4-seed pilot under this same rule before its look schedule is fixed (open question 3).
- Bootstrap B = 2000 everywhere (MC error of a .95 quantile ~ .005); synthetic replicates 1000 per curve.

## 7. Runs

| run | where | est. | peak RAM | who |
|---|---|---|---|---|
| synthetic battery + attribution | CPU | ~2 min | < 0.5 GB | row agent, phase 2 |
| retrospective SHD eval-tier (A6C-BASE s6-s9, W128 s0/s1, W512 s0/s1) x 13 scales + shuffles | CPU | ~8 min (phase-1 probe: < 1 min per hidden-64/128 checkpoint, ~2 min per hidden-512) | ~1.5 GB (dev frames 0.5 GB) | row agent |
| P3 live tap check, throwaway home | CPU | < 5 min | ~2 GB | row agent |
| D3 verdict sweep on Part D (consumer) | CPU, D3's | per D3 PREREG | - | D3 |
| SHD TRAINING-tier threshold sweep (6 v_th scales x 15 seeds x 2 arms, ~2.5 min/run) | GPU | ~7.5 h | ~3.5 GB RSS, 2.3 GB VRAM | integrator queue, only when an SHD threshold/coding row exists |

Every python call re-checks `HEAVY-RUN.lock` / `GATE-LIVE.txt` first (D-20b).

## 8. Raising-ambition (self-applied, Depth axis)

Rungs: (1) a knee with a bootstrap CI; (2) a curve-level accept/reject rule at matched rate with a sequential design,
a red battery and a shuffle control, validated on a real known positive; (3) reproduce adversarially the design-study
belief that threshold/coding changes move the knee, across every existing E2 arm, and predict the knee from a
task-free pool statistic. **Picked: rung 2** (plus the one retrospective known positive). Rung 3 ruled out by P8's
debt rule ("proportional to how load-bearing its output is") and the one-row scope: a task-free predictor is its own
invented method owing its own pre-registration. Outside judge: the synthetic reds and the real known positive in CI
(instant), then g5-reviewer GO and g5-reviewer-2 AGREE on D3's verdict.

## 9. P2 (tree check: origin/main 847706a7 and int3 2f5a9c22, `git.exe grep`)

Patterns: `kneedle|knee_|def .*knee|spikes?_per_unit|rate_accuracy|accuracy_vs|acc_vs_rate`; `spike[_ ]?rate`,
`firing[_ ]rate`, `sparsity`, `energy_per|synops`. Known positive: `knee` fires 9x in `tools/fanout_bisect.py` on both
refs; `THR = LSM_THRESH` fires in `recurrent_pool.py`. graph-exists ("accuracy vs spike rate knee", "rate accuracy
curve", "spike rate sweep threshold scale"): lexical hits only (faculties computing rates as signals); "knee detection
kneedle bootstrap": NO MATCH. No existing accuracy-vs-rate curve or knee instrument on either ref.
Neighbours and dispositions:
- `tools/fanout_bisect.py` (`f_star`, `sweep`, `cliffs`): a tolerance band against a dense baseline over a fanout
  grid, no curvature, no CI, fixed 5 seeds. Different job (smallest fanout preserving function); its two refusals and
  its CENSORED rule are PORTED as ideas (3.1, 3.3). Not merged; `# distinct-from: tools/fanout_bisect.py -- a
  tolerance band vs a reference, not a curvature knee on a rate curve`. (Open question 4 offers the merge.)
- `instruments/energy.py::activation_sparsity` (`:118`): a NeuroBench ratio, no task axis. REUSED for nothing it
  does not do; D13's rate is the same quantity per unit per tick and phase 2 checks numeric agreement on one fixture.
- `instruments/paired_contrast.py::contrast` / `T_BAR`: REUSED as the comparison statistic.
- `e2_run.py:148` logs a TRAIN-batch `spike_rate`; D13 reads DEV rate from the same pass as DEV accuracy. Nothing
  retired: nothing in the tree does this job, so nothing is replaced. D13 replaces a PRACTICE (accuracy-only verdicts on
  threshold changes), not a mechanism.

## 10. Pre-mortem

1. Part D readout accuracy may be too coarse or too noisy for a 12-point sweep to show any curve: then D3's curves read
   NO CURVE and D13 decides nothing (the matched-rate fallback still applies; report it, do not loosen 3.2).
2. D3's adaptive threshold may change rate non-monotonically in its own knob, tripping refusal (i): D3 then needs a
   global scale on top of its rule, decided in D3's PREREG, not here.
3. The DEV early-stop contamination could favour one arm if the arms were early-stopped differently; mitigated only by
   pairing, stated beside every SHD reading.
4. The linear-null knee test may be underpowered at K = 8-9 real branch points; R2 measures power at K = 12 only, so
   phase 2 also reports R2 at K = 8.
5. An instrument without a landed consumer is dormancy; if D3 slips past the arc, D13 is retired, not exempted.

## Open questions g5-builder-3 must answer before GO

1. D3's knob: will D3 expose a global threshold scale on `KernelLsmPool` (e.g. `thr_scale`) that D13's sweep drives,
   or does D3's PREREG own the sweep and hand D13 (p, a, r) tuples? (D13 must not edit `recurrent_pool.py`.)
2. The reservoir task: confirm the pool's readout task for D13/D3 is Part D `pd_cell` held-out accuracy (the G9 live
   path), not `memory_diagnostic`'s `ReferenceReadout` replay or D3's own memory-capacity metric.
3. Reservoir-tier sample size: approve the rule that D3 runs a 4-seed paired pilot to measure the Part D paired SD
   before its looks are fixed (section 6), or name an existing measured SD.
4. P2 merge offer: should `tools/fanout_bisect.f_star/cliffs` move into `rate_knee` with fanout_bisect as a consumer
   (one bracketing implementation), or stay distinct as written?
5. The +3 pp accept effect and the matched-rate fallback (median of A's branch): approve or set.
6. Placement: core in `src/snn_data_lake/instruments/rate_knee.py` with a `wire` EXEMPT row until D3 lands, SHD
   adapter ticket-side: approve.

## A1 builder rulings (before GO)

g5-builder-3's rulings on open questions 1-6, received 2026-11-06 in PHASE 1. Everything above this heading is
byte-exact at sha12 `ee7d3f0a06c1` (19558 bytes). Where this section conflicts with an earlier section, this section
governs. Consequences D13 draws from the rulings are marked "consequence" so g5-reviewer can check each one.

**A1.1 (Q1) D3 owns the sweep; D13 consumes its records and does not gate D3.**
- D3 emits one record per run: (parameter, held-out accuracy, spike rate, mean threshold, seed). D13 reads only these
  records. D13 never edits `reservoir/recurrent_pool.py`, and D3 adds no global-scale knob for D13.
- The incumbent curve A is D3's constant-THR arms at rate-matched levels, which D3 is pre-registering. The
  "parameter" of refusal 3.1(i) is the constant THR level.
- D13's verdict is REPORTED beside D3's verdict. It does NOT gate D3's merge, because D3 has its own P8 criterion.
  This replaces the "proposed gate" wording in section 1.
- Consequence (matched rate when B is a single point): if D3's adaptive arm B is one operating point per seed rather
  than a curve, the matched rate for that seed is B's own measured rate. A's curve is interpolated there; a rate
  outside A's branch range is REFUSED for that seed and counted, never extrapolated. Section 3.4 still applies as
  written when B is itself a curve.
- Consequence (too few levels for a knee): stage 2 (the knee) needs at least 6 branch points (section 3.1). If D3
  pre-registers fewer constant-THR levels, the knee and knee-shift readings report REFUSED (K < 6). Only the PRIMARY
  matched-rate comparison runs, and it needs at least 2 A-levels bracketing B's rate. D13 asks D3 to pre-register at
  least 6 constant-THR levels, but that is D3's call.

**A1.2 (Q2) Task confirmed.** The reservoir task is Part D `pd_cell` held-out accuracy (the FUTURE split), on the live
G9 `PosedActor` path. It is the same task as D3's engine read, so D3 and D13 share runs and D13 adds no reservoir
runs of its own.

**A1.3 (Q3) Reservoir-tier sample size approved.**
- D3's 4-seed paired pilot measures the paired SD on the Part D task.
- The look schedule is then fixed by section 6's formula (+3 pp effect, one-sided .05, power .8, O'Brien-Fleming,
  non-binding futility, cap = fixed-sample target x 1.02 rounded up). It is written into D13's record BEFORE any
  confirmatory data. Pilot seeds are not confirmatory seeds.

**A1.4 (Q4) No merge with `tools/fanout_bisect.py`.**
- `fanout_bisect` and D13's `rate_knee` stay separate because they do different jobs. `fanout_bisect.f_star` finds
  the smallest grid value whose task metric stays within a fixed tolerance (MEAN_TOL / MIN_TOL) of a dense
  reference. It has no rate axis, no curvature and no CI.
- `rate_knee` locates curvature on an accuracy-vs-spike-rate curve and compares two curves at matched rate.
- D13 ports only two ideas from `fanout_bisect`, the refusals and the CENSORED rule, and copies none of its code.
- Re-derive: `git.exe grep -n "def f_star\|def sweep\|def cliffs" 2f5a9c22 -- tools/fanout_bisect.py` returns its
  only three primitives, and none takes a rate.

**A1.5 (Q5) Approved.** The accept effect is +3 pp at matched rate. If A has no significant bracketed knee, the
matching rate falls back to the median rate of A's (the incumbent's) branch. Both stand as written in section 3.4.

**A1.6 (Q6) Placement CHANGED: everything stays in the row folder; no src module.** This supersedes section 2's
"Changes" list and placement paragraph, section 5, and the D13 rows of section 7.
- Phase 2 files:
  - `D13\rate_knee.py`, the core: `branch`, `curve_exists`, `knee`, `knee_ci`, `compare`, `self_check` with the four
    reds of section 4. It imports `snn_data_lake.instruments.paired_contrast.contrast` from the worktree `src`, the
    same pattern as D12.
  - `D13\test_rate_knee.py`, written first, red before `rate_knee.py` exists.
  - `D13\shd_knee.py`, the SHD DEV eval-tier adapter.
- No `src/` file, no `__init__` region entry, no `run_selfchecks` entry, and no dormancy-gate EXEMPT row. Section
  2's "NOT changed" list now covers all of `src/`.
- **When it moves to src:** only once a SECOND engine consumer exists AND a new PREREG says so.
- **P3:** met by the named consumer, D3's verdict run, and not by placement. The charge is that D13's matched-rate
  verdict is computed on D3's records and REPORTED beside D3's verdict, where g5-reviewer reads both before the GO.
  - Disclosed weakness (P8 item 4): because D13 does not gate D3's merge, a reported verdict nobody acts on is P3
    shape 2, "return value discarded".
  - Retirement condition: if D3's verdict record, the reviewers' GO or the integrator's merge note does not cite
    D13's reading by the arc's closing record, D13 is retired (its row-folder files are deleted, with the record kept
    in this PREREG).
- **P4c:** the row folder is a ticket harness, outside the governed tree, like `SHOWCASE-EXP\e2\e2_run.py`. That is
  the builder's ruling. The cost is that no gate runs D13's reds in CI, so phase 2 runs `rate_knee.self_check()` by
  hand and records its output with the verdict.
- **Section 5 replaced:** D13 has no pool tap, because D3 emits the rate. D13 asks D3 to carry the live-tick
  known positive: D3's emitted rate equals an independent sum of `pool.s` over the same counted ticks. On D3's pilot
  records D13 checks refusal 3.1(i): the rate must move monotonically with the constant-THR level (Spearman
  |rho| >= 0.9).
- Phase-2 src gates: since D13 changes no `src/` file, the phase-2 gate list (dormancy, method_dormancy,
  import_manifest, p4c_ratchet, determinism, replay and the rest) is run once on the untouched worktree, and each
  rc is reported verbatim as a no-change baseline. ruff and the tests run on the row-folder files.

**A1.7 Runs (replaces section 7's D13 rows).**

| run | where | est. | peak RAM | who |
|---|---|---|---|---|
| `self_check` synthetic battery + attribution | CPU, row folder | ~2 min | < 0.5 GB | row agent, phase 2 |
| retrospective SHD eval-tier (A6C-BASE s6-s9, W128 s0/s1, W512 s0/s1) x 13 scales + shuffles | CPU | ~8 min | ~1.5 GB | row agent, phase 2 |
| reservoir pilot + confirmatory runs | CPU, D3's shared runs | per D3 PREREG | - | D3 |
| D13 reading of D3's records (curve, knee, matched-rate compare, shuffles) | CPU | < 2 min per look | < 0.5 GB | row agent, at each of D3's looks |
| SHD training-tier sweep | GPU, ~7.5 h | integrator queue | ~3.5 GB RSS | only when an SHD threshold/coding row exists (unchanged) |

## A2 reviewer-4 challenge #8630 (before data)

Relayed by g5-builder-3 in PHASE 1. Everything above this heading is byte-exact at sha12 `706930671ce2` (26140 B); where
this section conflicts with an earlier one, this section governs. Evidence files (row folder, CPU-only, D-20b locks
checked before the python run): `sim_a2.js` (sha12 `c00fed672318`) -> `sim_a2.json` (`81c321c52162`; console copy
`sim_a2.out.txt`), Node, seeded xorshift, 40,000 simulations per design, 300 replicates per knee cell;
`probe_kp_w128_w512.json` (`0e69531a0064`) + `probe_kp_w128_w512.log` from `probe_shd_curve.py` (now `fcfcfd324861`:
the only change is a `D13_OUT` env var naming the output); the base `probe_shd_curve.json` is unchanged at
`6515514afa54`.

**A2.1 (B1) One decision bar, sized with t.** The "+3 pp mean d" bar is DROPPED from 3.4 / A1.5; the 3 pp effect
lives only in the sizing. B is ACCEPTED iff, at a pre-registered look, the paired t on d_adj (A2.3) is at or above
that look's critical t. The critical t values come from Lan-DeMets O'Brien-Fleming one-sided .05 spending, calibrated
ON THE t STATISTIC by simulation (not z). Reviewer confirmed: fixed-sample t power at paired SD 4.5, effect 3 is .765
at n = 14 and .818 at n = 16, and looks 4/8/12/15 give power .768. Worst case for sizing: the A2.3 bias correction
removes up to 0.5 pp, so the effect is sized at 2.5 pp. **SHD-tier design: looks 7/14/21/27, cap 27** (critical t
9.14 / 2.89 / 2.11 / 1.83; FPR .047; power .865 at 2.5 pp; mean n 21.1). 6/12/18/24 (power .828, FPR .052) was
rejected because its FPR sits ~2 MC-SE above .05. Phase 2 re-runs the chosen design at 200,000 simulations before any
data. Cap basis: the last look of a design whose simulated power is >= .8 at the worst-case effect.
**Futility (concrete, non-binding):** only at looks 21 and 27 (at or past the fixed-sample target, about 22 at
2.5 pp): stop iff mean d_adj <= 0. Such a stop reads INCONCLUSIVE unless that look's mde <= 2.5 pp (P1 amendment
item 2).
**Reservoir tier (non-blocking item 3):** D3's 4-seed pilot paired SD has a 95 % CI of x0.57 to x3.7, so the sizing
uses its upper 80 % one-sided limit, SD_plan = pilot SD x 1.73 (chi-square 3 df, .20 quantile 1.005). n_fixed = the
smallest n with simulated power >= .8 at 2.5 pp. Looks at quarters of ceil(n_fixed x 1.02); critical t, FPR <= .05
and power >= .8 are confirmed by the same simulation as `sim_a2.js`. Hard ceiling 40 seeds (CPU budget): if
n_fixed > 40, the reservoir tier is declared underpowered BEFORE confirmatory data and D13 reports DESCRIPTIVE
matched-rate numbers only. All of this is written before the first confirmatory seed; pilot seeds are not reused.

**A2.2 (B2) The knee is DEMOTED to DESCRIPTIVE.** Reproduced on s6's branch grid, 1.16 pp noise, 300 replicates
(fraction reading "knee"):

| curve | 3.3 test: chord vs linear null, K=9 / K=8 | alternative tried: two-segment vs QUADRATIC null, K=9 / K=8 |
|---|---|---|
| linear | .063 / .050 | .070 / .053 |
| sqrt (smooth, no knee) | 1.00 / 1.00 | .73 / .71 |
| log(1+4x) (smooth, no knee) | .99 / .99 | .23 / .19 |
| mild quadratic (smooth, no knee) | .87 / .86 | .057 / .050 |
| planted elbow | 1.00 / 1.00 | .93 / .91 (the K = 8 R2 power bar B2 asked for) |

The quadratic-null test keeps power on the planted elbow but still reads a knee on sqrt in 71-73 % of replicates. No
definition tried separates a knee from smooth concavity at this noise and grid. The knee (3.2-3.3, R1-R3 and the
"moved" reading of 3.4) is therefore REPORTED ONLY, with its CI and the label "not separable from smooth
concavity". It is never called "found" and never decides anything. **Matched-rate accuracy (A2.3) is the only
decision.**
- Pooling (non-blocking 1): the descriptive r*_A comes from the POOLED curve (mean accuracy and mean rate per
  constant-THR level across seeds), with a seed-bootstrap CI.
- Correction (non-blocking 2): section 0 item 2 lists D out of order. The probe printed s6 0.186, s7 0.155, s8 0.535,
  s9 0.137 (`probe_shd_curve.json`); read 0.19 / 0.16 / 0.54 / 0.14.

**A2.3 (B3) A bias-bounded matched-rate comparator.** For each seed, A is interpolated linearly between the two
constant-THR levels that bracket B's rate r_B, which are h apart.
- If h > H_MAX = 0.0274 spikes/unit/tick, the seed is REFUSED and counted.
- Otherwise d_adj = a_B - a_A(r_B) - h^2 x C_MAX / 8, with C_MAX = 5329 pp/unit^2: the largest |second difference|
  on the probe's four real branches. Measurement noise inflates it, which makes the bound conservative.
- H_MAX is the gap at which that bias bound equals 0.5 pp. The correction never favours B on a concave stretch.
Constructed case (B 0.165 / 33.6 %; A 0.091 / 21.7 % and 0.290 / 42.6 %): naive d = +4.13 pp, which 3.4 accepted.
Now h = 0.199 > H_MAX, so the seed is REFUSED, NOT ACCEPTED (`sim_a2.json` B3 `rule: null`); even unrefused,
d_adj = 4.13 - 26.4 < 0. Requirement passed to D3 (its call): its rate-matched constant-THR levels must sit
<= 0.0274 apart around the adaptive arm's rate; unbracketed seeds are refusals and cost power.

**A2.4 (B4) The non-method control is the global threshold shift itself.** The shuffled-pairing control is
withdrawn as a control (stage 1 stays only inside the descriptive knee). The new control is the design study's own:
"the same spike budget reached by a global threshold shift", supplied by D3's constant-THR sweep. Each INTERIOR
constant-THR level j, in turn, is fed to the A2.3 comparator as a pseudo-change B against A without level j, through
the full sequential rule. It must NOT be accepted: the control reds if any held-out level is accepted at its final
look, or if more than 5 % of (level, look) readings cross.
- Simulation (`sim_a2.json` B4): sqrt-concave worst case, 11 levels at 0.012 spacing (held-out gap 0.024 <= H_MAX),
  seed SD 3.2 pp + 1.16 pp per point, 2000 campaigns on looks 5/10/15/19: accepted .0075-.008, 0 refused seeds.
- A first run at 0.02 spacing refused every seed (held-out gap 0.04 > H_MAX). So D3's levels need spacing <= 0.0137
  wherever the control is applied.

**A2.5 (B5) Known positive re-run to its own file, and disclosed.** `probe_kp_w128_w512.json` (sha12
`0e69531a0064`) reproduces the curves. The pair W128 vs W512 was PICKED AFTER VIEWING the E2 logs and the phase-1
probe, so it is a sensitivity check, not evidence. At W512's trained point (scale 1.0):

| seed | B (W512) rate / acc | A (W128) bracket | h | naive d | d_adj | A2.3 |
|---|---|---|---|---|---|---|
| s0 | 0.2009 / 52.7 % | 0.172 / 0.217 | 0.0452 | +9.5 | +8.1 | REFUSED (h > H_MAX) |
| s1 | 0.1845 / 55.2 % | 0.179 / 0.218 | 0.0395 | +11.7 | +10.7 | REFUSED |

Under the new comparator the 13-scale grid is too coarse for this known positive. Phase 2 (CPU, < 5 min) re-sweeps
W128 densely: scales whose rates land within +-0.03 of each W512 rate, at spacing <= 0.01. Both seeds must then give
d_adj > 0, or the comparator is insensitive and the row is deleted. With 2 pairs it stays descriptive.

**A2.6 Non-blocking folds.**
- **P3 trigger (5):** D13 is retired unless, by the arc's closing record, a decision record names D13's matched-rate
  reading as a reason for a decision that was made (a reviewer GO condition, D3's arm or level choice). Being cited
  is not a charge. This replaces A1.6's "cite".
- **Scope (6):** "run on every later threshold or coding change" is DROPPED (no enforcer exists). D13's scope is
  D3's verdict; any other use needs its own PREREG.
- **Freeze disclosure (7):** the SHD sweep (A6C-BASE s6-s9, W128/W512) was viewed before this freeze. The freeze
  covers D3's reservoir data only, and every SHD reading in this PREREG is exploratory.
- **Pilot updating n (3) and futility (4):** see A2.1.

## A3 reviewer-4 #8720 (before data)

Relayed by g5-builder-3 in PHASE 1. Everything above this heading is byte-exact at sha12 `781f5c3b7649` (33861 B). This
section REPLACES A2.3's global C_MAX = 5329 and H_MAX refusal. The finding is accepted: C_MAX was the largest
curvature OBSERVED, not a bound, and the W128/W512 curves already exceed it. Evidence: `sim_a3.js` (sha12
`ca3e5c26e69c`) writes `sim_a3.json` (`ae57aa26e277`); the console copy is `sim_a3.out.txt`. It is Node, seeded
xorshift (seed 20261107), CPU-only, and it reads `probe_kp_w128_w512.json` (`0e69531a0064`).

**A3.1 The local-curvature rule, one seed at a time.** Inputs: A's constant-THR levels (rate, accuracy) for this
seed, each with its per-point SE; B's (r_B, a_B).
- Per-point SE: a bootstrap over the held-out items at that level (SHD: DEV utterances; reservoir: Part D FUTURE
  items), B = 2000. Fallback is the binomial sqrt(a(1-a)/n).
1. **Window.** The 3 levels nearest below r_B (rate <= r_B) and the 3 nearest above. Fewer than 3 on either side:
   REFUSE ("not computable").
   - Any rate gap inside the window above 0.0274: REFUSE. That is twice D3's planned spacing of 0.0137, so a
     held-out level in A2.4's control still fits.
2. **Local curvature.** An OLS quadratic in (r - r_B) on the 6 window points. The estimate is c_loc = 2 x beta_2.
   - Its SE comes from the KNOWN per-point SEs: Var(beta) = sigma^2 (X'X)^-1, with sigma the mean of the 6 per-point
     SEs. The few-point residual is not used, because with 3 df it is itself unstable.
3. **Stability.**
   - Lack of fit: if the sum of squared standardized residuals exceeds the chi-square(3 df) .99 quantile, 11.345, the
     curvature is not locally quadratic. REFUSE ("unstable").
   - Too loose: if the resulting bias bound exceeds 1.0 pp, REFUSE ("curvature too uncertain"). That is 40 % of the
     2.5 pp sizing effect.
4. **Upper bound, one-sided 95 %.** c_loc_upper = max(0, -(c_loc - 1.645 x SE(c_loc))). Only CONCAVITY biases
   linear interpolation in B's favour; convexity biases it against B and is not credited.
5. **Comparator.** Interpolate A linearly between the bracketing levels (gap h) at r_B.
   d_adj = a_B - a_A(r_B) - h^2 x c_loc_upper / 8. A2.1's sequential t rule on d_adj is unchanged.
6. **Global sanity bound (optional, adopted, a flag not a cap).** From D3's 4-seed pilot, take m = the largest
   |c_loc| over all windows of the pilot's constant-THR sweeps. A seed whose c_loc_upper exceeds 3 x m is REFUSED
   and flagged. It is never capped, because capping would make the bound less conservative.
   - This bound does not exist until D3's pilot runs, so the simulation below does not apply it.
Every REFUSE is counted per reason and reported beside the verdict. Refused seeds do not enter the t statistic.

**A3.2 Re-run results (`sim_a3.json`).**
- **Reviewer-4's constructed case** (A at 0.091 / 21.7 % and 0.290 / 42.6 %, B at 0.165 / 33.6 %): REFUSED, "fewer
  than 3 levels per side". NOT ACCEPTED.
- **Global-shift control (A2.4).**
  - Setup: 11 constant-THR levels; pseudo-B is the held-out interior level 5, which leaves 3 per side.
  - Noise: seed SD 3.2 pp shared across levels, plus 1.16 pp per point.
  - Runs: 2000 campaigns on looks 7/14/21/27.
  - Result: never accepted above .008, against a .05 bar.

| true curve | spacing 0.0137 | 0.012 | 0.008 |
|---|---|---|---|
| sqrt (concave) | accepted .0035, mean correction 0.267 pp | .008 / 0.264 | .0055 / 0.253 |
| log(1+4x) | .0055 / 0.283 | .004 / 0.276 | .008 / 0.259 |
| linear | .007 / 0.239 | .004 / 0.240 | .008 / 0.240 |

   - Refusals: about 1 % of seeds per cell (488-576), all "lack of fit", the expected chi-square .99 rate.
   - A first version refused every seed at exactly 0.0137 because of a float-equality edge (gap 0.0274000001). The
     0.0274 bound is now compared with a 1e-9 tolerance.
- **Power check (true +3 pp, sqrt curve, spacing 0.0137, B halfway between two levels):** power 1.00, mean
  correction 0.085 pp.
  - Disclosed: in this simulation the seed shift is shared by A and B, so the paired SD is about 1.4 pp, not the
    4.5 pp the design is sized on. This shows the local correction does not eat the effect; it is not the design's
    power. That remains A2.1's .865 at 2.5 pp and SD 4.5.
- **W128/W512 dense re-sweep plan (A2.5).**
  - Truth: W128's local OLS quadratic through its 4 measured points nearest each W512 rate (curvature -2328 / -2159
    pp/unit^2).
  - Planned sweep: 6 dense levels at offsets -0.03, -0.02, -0.01, +0.005, +0.015, +0.025 from r_B, so 3 per side,
    spacing 0.01, bracket gap 0.015. Noise 1.16 pp; 2000 replicates.

| seed | W512 point (B) | W128 truth at r_B | d_adj > 0 | refused | mean d_adj |
|---|---|---|---|---|---|
| s0 | 0.2009 / 52.7 % | 43.91 % | 99.15 % | 17 | +8.56 pp |
| s1 | 0.1845 / 55.2 % | 43.20 % | 99.15 % | 17 | +11.82 pp |

   The plan still works. Phase 2 runs that sweep with the offsets above, which changes A2.5's "+-0.03 at <= 0.01" to
   these six points. Its pass bar is unchanged: both seeds give d_adj > 0, or the row is deleted.

**A3.3 What D3 must supply (its call; restated from #8720).** At least 3 constant-THR levels on each side of every
adaptive-arm rate, with spacing <= 0.0137. Per-level, per-seed held-out item correctness, so the per-point SE can be
bootstrapped. The pilot sweep that sets the A3.1(6) sanity bound.

## A4 enforcer #8772 (2026-11-06 18:36 CST, before data)

Relayed by g5-builder-3 in PHASE 1. GOs: #8759, #8764. Everything above this heading is byte-exact at sha12
`ffd719160261` (39243 B). The earlier headers (A1-A3) carry no clock time and are not back-filled, because a guessed time is not a record; all
were written on 2026-11-06 before this one. From A4 on, every header carries its time.

Evidence: `sim_a4.js` (sha12 `51c00cbaf8c4`) writes `sim_a4.json` (`1eea3029e9f0`); the console copy is
`sim_a4.out.txt`. It is Node, seeded xorshift (seed 20261108), CPU-only, with no python.

**A4.0 Governance (g5-builder-3's ruling, recorded verbatim in substance).**
- D13 governs the comparator DEFINITIONS: B1, C1, C3, C4 below.
- D3's `seq_design.py` governs the STOPPING RULE for D3's use (C2).
- D3 restricts its backstop's scope (B2).

**A4.1 (B1, BLOCKING) The two-arm matched-rate contrast for D3's C4.** Method M and twin T are both read against the
SAME constant-level incumbent A, seed by seed.
- **One arm's matched value.** v = a_arm - a_A(r_arm), with A interpolated linearly between the bracketing levels
  (gap h, weight w). The window, local quadratic, curvature SE and refusals are exactly A3.1 steps 1-3.
- **Two one-sided 95 % curvature bounds** from A3.1's local fit: concavity c_cc = max(0, -(c - 1.645 SE)) and
  convexity c_cx = max(0, c + 1.645 SE).
  - LOWER bound of the matched value: LB = v - h^2 c_cc / 8. Concavity is credited against the arm; this is A3's
    d_adj.
  - UPPER bound: UB = v + h^2 c_cx / 8. Convexity is credited to the arm.
  - A seed whose correction exceeds 1.0 pp on either bound is REFUSED (A3.1 step 3).
- **Per-seed two-arm value:** LB(M) - UB(T). Per-seed SE = sqrt(SE_M^2 + SE_T^2), where each arm's
  SE = sigma x sqrt(1 + (1-w)^2 + w^2).
  - Here sigma is the mean per-point SE of that seed's six-level window; the formula treats the two arms' brackets as
    independent. That is conservative when the arms share bracketing levels, because then the shared noise cancels.
  - A seed is refused if either arm is refused.
- **Hand-off:** D13 gives D3 per-seed (two-arm value, SE, refusal reason). D3's sequential rule reads their paired t.
- The naive d_adj(M) - d_adj(T) is NOT used. It subtracts T's concavity correction, which flips the conservative
  direction for T.
- **Simulation (16 seeds, D3's cap):**
  - Incumbent: 11 constant-THR levels at 0.0137 spacing.
  - Arm rates: M at 0.159 and T at 0.177, in different brackets, each with 3 levels per side.
  - Noise: seed SD 3.2 pp shared by A, M and T, plus 1.16 pp per point.
  - Runs: 4000 cells per row. Acceptance is a one-sided t at .05 with n = 16 (t15 = 1.753), a fixed-sample proxy
    for seq_design's total alpha.

| incumbent curve | M = T (no difference): accepted | naive form accepted | mean LB(M)-UB(T) | M = T + 3 pp: accepted (mean value) | seeds refused |
|---|---|---|---|---|---|
| concave (sqrt) | .031 | .052 | -0.165 pp | 1.000 (2.84 pp) | 1.5 % |
| convex (u^2) | .028 | .055 | -0.157 pp | .9998 (2.84 pp) | 1.5 % |
| linear | .024 | .050 | -0.154 pp | .9998 (2.84 pp) | 1.5 % |

- A no-difference M = T is not accepted under incumbents of both signs (rates .024-.031, all under .05).
- The bound contrast is conservative: its mean is negative when there is no difference.
- The 3 pp power case loses only about 0.16 pp to the bounds.
- Disclosed: the shared seed shift makes this simulation's paired SD small, so the power column shows that the
  bounds do not eat the effect. It is not D3's design power, which seq_design sets.

**A4.2 (B2) Scope.** D13 reads only `pd_cell` held-out accuracy (A1.2, A2.6). There is no memory-capacity (MC)
extension. D3 restricts its backstop to E2 accuracy, and E1's C4 is decided raw only. That restriction is D3's, and
D13 states nothing about E1.

**A4.3 (C1) The refusal unit is a CELL with fewer than 4 surviving seeds.**
- n_min = 4 is seq_design's minimum look size. A cell (one D3 contrast at one look) is REFUSED only when fewer than 4
  seeds survive.
- Otherwise the cell is judged on its survivors, and the refused fraction is reported beside the verdict.
- P(cell refused) = P(survivors < 4), binomial, at D3's looks n = 4/8/12/16 (`sim_a4.json` C1):

| per-seed refusal p | n = 4 | n = 8 | n = 12 | n = 16 |
|---|---|---|---|---|
| .01 (one arm, A3's lack-of-fit rate) | .039 | 5.5e-9 | 2.1e-16 | 5.4e-24 |
| .02 (two arms; the simulation measured 1.5 %) | .078 | 1.7e-7 | 1.1e-13 | 4.3e-20 |
| .05 (stress) | .185 | 1.5e-5 | 3.7e-10 | 5.9e-15 |

- The only non-negligible risk is at the n = 4 look. A refused cell there is not a stop: it is read at the next look
  with its refusals reported.
- These probabilities count lack-of-fit refusals only. Window and gap refusals depend on D3's level placement and are
  reported as measured.

**A4.4 (C2) One stopping rule.**
- For D3's use, D3's `seq_design.py` governs the looks, boundaries, futility and cap. D13 supplies per-seed values
  only.
- D13's own O'Brien-Fleming design (A2.1: looks 7/14/21/27) applies ONLY to D13's standalone SHD reading, which is
  exploratory (A2.6).

**A4.5 (C3) Guard against a vacuous pass.**
- The A2.4 global-shift control is VOID unless at least 80 % of its (level, seed) readings are COMPUTED, not refused.
- The computed fraction is reported every time. A VOID control is not a pass, so D3's C4 hand-off is withheld until
  the control is computed.
- Simulation: held-out interior levels 3-7 one at a time, 16 seeds, 1000 repeats.

| incumbent curve | computed fraction | accepted (correction on) |
|---|---|---|
| concave | .990 | .014 |
| convex | .990 | .011 |
| linear | .990 | .013 |

**A4.6 (C4, P8 attribution) The local-curvature correction NEUTERED** (h^2 c / 8 set to 0, everything else
unchanged).
- Global-shift control, accepted:
  - concave .057 (on: .014)
  - convex .031 (on: .011)
  - linear .055 (on: .013)
  - The computed fraction is unchanged at .990.
- Neutered, the control reaches or exceeds the .05 bar on the concave and linear incumbents. So the correction is
  load-bearing: it is what holds the control's false acceptance under .05.
- Reviewer-4's constructed case is REFUSED with the correction on and with it neutered ("fewer than 3 levels per
  side"). Its non-acceptance is attributed to the WINDOW rule (A3.1 step 1), not to the correction.

**A4.7 Minor items.**
- **The "3 x" sanity factor (A3.1 step 6) has no basis and is WITHDRAWN.** The pilot-based global flag is dropped.
  Only A3.1 steps 1-5 refuse.
- **Delete triggers today** (the knee is descriptive and the shuffle control is withdrawn, so R1-R3 and the shuffle
  no longer delete). The row is DELETED, not weakened, if any of these reds fire:
  1. The A2.4 global-shift control is accepted, with the correction on, on D3's real constant-THR data: any held-out
     level accepted at its final look, or more than 5 % of (level, look) readings crossing. It must also be
     computed (C3); a VOID control is re-run, not passed.
  2. The two-arm M = T no-difference battery of A4.1, re-run by phase 2's `self_check`, is accepted above .05 under
     any incumbent shape.
  3. Reviewer-4's constructed case is accepted.
  4. The W128/W512 dense re-sweep (A3.2) gives d_adj <= 0 on either seed.

  Separately, P3 (A2.6) RETIRES the row if, by the arc's closing record, no decision was made on D13's reading.

## A5 -- phase-2 M = T re-run through seq_design (2026-11-06 19:55 CST, written at this clock time; D-381, reviewer-4 note; before data)

- A4's M = T (no-difference) battery was simulated with D13's per-seed LB(M) - UB(T) alone. In phase 2, before any counted
  D3 C4 use, the M = T battery is re-run with those per-seed values fed through D3's seq_design.py (its looks, boundaries,
  futility rule and cap, pinned by sha). The false-acceptance rate is reported against the 0.05 target. If it exceeds 0.05,
  the matched C4 hand-off is withheld and the result is reported, never shipped.
