# D12 PREREG -- SHD robustness axes (spike DELETION p, spike-timing JITTER sigma) for the brain's ear

Row D12 (instrument), g5-builder-3 reservoir-pool group, D-352 / D-353. Author: row agent D12 (Opus subagent). Phase 1 only:
no src edit. Rules: `ROW-AGENT-RULES.md` sha 5fe7252c64c5. Worktree `D:\AI-project\lanes\d12-1106` (branch claude/d12-1106 off
int3 2f5a9c22). Source: DESIGN-STUDY-REPORT.md "Instruments" (BrainCog `Encoder.delete` / `shift`; "Positive control first:
deletion at p=1 must give chance. Relevant to the 94%-vs-56% overfit gap").
Basis probe: `D12/probe_basis.py` -> `D12/probe_basis.json` (CPU, 13.8 s wall, read-only, TRAIN gz only, 300 dev recordings,
checkpoint E2-G_s0 h64). Every number below cites it, a file:line, or says "session pick".

## 0. Engine part + engine outcome (D-353, P4d)

- **Engine part:** the EAR -- the brain's auditory afferent. Path on int3 2f5a9c22: `engine/brain.py:799`
  `_model_asset("SNN_EPROP_AUDIO_CKPT", "models/eprop_shd.pt")` -> `EpropAudioEncoder.load` (`sensorimotor/eprop_shd.py:354-368`,
  needs `{"model", "config"}`); frames from `SNN_SHD_PACK` (`brain.py:808-811`, float32 [N,100,700]); per wake tick
  `_perceive_audio` (`brain.py:1908-1937`) runs `transduce_audition_events(frame)` (`afferent_boundary.py:287-291`, identity on a
  valid (100,700) float32 non-negative frame) then `encode(frame)` and `classify(frame)`. The encoder's latent feeds the
  brain's prototype learner (`_consume_perception`), so the ear's failure modes propagate into cognition.
- **Engine decision it informs:** which checkpoint the brain loads as its ear (`SNN_EPROP_AUDIO_CKPT`), i.e. whether an
  E2 / E2-PORT candidate (A8-XALL h512 + learnable delays + channel-shift aug; A6C-CHAN h64 + channel-shift aug) may replace the
  reference. Pre-registered decision rule for the consumer (section 0): a candidate that wins clean dev accuracy (E2's own
  criterion) is ACCEPTED as the ear only if its deletion robustness R_del and jitter robustness R_jit are each not below the
  reference's by more than delta (delta = the larger of 0.05 and the measured seed-to-seed mde of R, section 5); otherwise
  REJECTED with the robustness deficit named. A secondary readout -- the timing reliance 1 - f_rate (section 3.4) -- tells the
  engine whether the learnable-delay mechanism actually made the ear use spike TIMING (delays are a timing mechanism; if
  A8-XALL's timing reliance is not above A8-BASE's, the delay path's charge is not on timing and that is reported to E2-PORT).
- **Standalone or through the afferent path:** measured on the encoder through the EXACT functions the brain calls
  (`transduce_audition_events` + `EpropAudioEncoder.classify`), batched, NOT through the tick loop for the full grid. Why:
  `classify` is a pure function of the frame (`brain.py:1921-1925`: no brain state enters it), so the tick loop adds cost, not
  information; the equivalence is not assumed but PROVEN once per run family by the P3 brain check (section 4: a throwaway brain
  fed a perturbed pack must give per-frame answers identical to the instrument's, answers_differ = 0).
- **First consumer (P3: an instrument with no consumer is dormant):** g5-builder-3's E2-PORT promotion decision (the
  `SNN_EPROP_AUDIO_CKPT` swap from the reference to an A8-XALL checkpoint once claude/e2port-1106 a9ef6a7b lands), applying the
  section-0 rule. Second named consumer: the E2 paired question "does channel-shift augmentation buy robustness" (A6C-CHAN vs
  A6C-BASE, seeds 6-9). The instrument is a P3 **exempt: benchmark harness** (not on the live tick by design); if neither
  consumer reads its output within the arc, it is retired (P2 applied to dormancy).

## a) Scope

**Adds (phase 2, ALL in the row folder `lanes\tickets\DESIGN-ROWS-1106\D12\`, harness, not SNDL source):**
- `shd_robustness.py` -- the instrument: dev event loader, `perturb(rec, rid, axis, level, draw)`, anchored re-binning,
  checkpoint intake adapters, scoring through `transduce_audition_events` + `EpropAudioEncoder.classify`, controls, JSON out.
- `test_shd_robustness.py` -- the planted reds R1-R5 (section c) and the negative / positive controls, red before green.
- `brain_check.py` -- the P3 throwaway-brain equivalence check (section d), in `SHOWCASE-EXP/brain/brain_run.py`'s pattern.
- outputs `out/<ckpt-tag>.json` (+ `out/<ckpt-tag>.events-sha` record).

**Does NOT change:** any file under `src/` (no eval hook in `eprop_shd.py` is needed: batched `classify` (`eprop_shd.py:394-399`)
returns per-sample argmax of the forward's logits, which `shd_frames.readouts` pins as S_sum, `shd_frames.py` docstring);
`SHOWCASE-EXP\shared\shd_frames.py` (E1 GO pins it at fa48d79d2dd0; imported BY PATH and its sha asserted, never edited);
the memmap; any training harness; the brainstem envelope; the live lake. The official TEST file is never named or opened
(dev split only: speakers 10, 11 inside the TRAIN gz, `e2_run.py` `DEV_SPK`).
**Dependency (stated):** the A8-XALL checkpoints are bare `state_dict`s of `EpropDelayAudioNet` (`e2g_run_all.py:183`), built
by `dmech` from `b2-delays-1106 ... eprop_shd_delays.py` sha 6449739b98 (`A8-XALL_s6/log.jsonl` head `dmech`), max_delay 25,
sigma 2.0. `EpropAudioEncoder.load` on int3 2f5a9c22 cannot build that net. Measuring A8-XALL **through the brain's encoder**
needs the E2-PORT build (claude/e2port-1106 a9ef6a7b) whose `EpropAudioEncoder.load` accepts the delay config. Intake adapter:
convert `best.pt` + the run's log head into `{"model": sd, "config": cfg}` (target format = `shd_pack.export_encoder`), then a
**conversion equality check**: on all 1787 dev frames the converted encoder's S_sum equals `dmech.delay_readouts` (bit-equal,
same device) and its accuracy equals the log's `best_dev_sum` exactly on CUDA (the device the log was scored on); a mismatch
VOIDs that checkpoint. h64 BASE-G checkpoints (no delays) work on int3 today through the same adapter.
**Instrument is checkpoint-generic:** any `EpropAudioEncoder`-loadable checkpoint (`{"model","config"}`) is measured as is; a
bare state_dict needs its run log head (hidden, kappa, primary, dmech) and goes through the adapter + equality check.

## b) P2 -- existing mechanisms for the same job (tree check)

Greps (`git.exe grep`, both refs int3 2f5a9c22 and origin/main, over `src tools`; known positive: `SNN_EPROP_AUDIO_CKPT` in
`engine/brain.py` hits 1 at 2f5a9c22, so the grep fires): `spike[_ ]?(deletion|dropout|drop)|timing[_ ]jitter|jitter_sd|
def (delete|shift|jitter)\b|encoder\.delete|torch\.binomial|thinning`; `graph-exists.js` for "spike deletion robustness" and
"SHD robustness sweep" -> NO LEXICAL MATCH; "spike timing jitter perturbation" -> 12 lexical hits, inspected:
- `faculties/synfire_chain.py:25,178` -- jitter of an internal volley (a measured property), not an input perturbation. Distinct.
- `sensorimotor/population_encoding.py:53-55` `_add_noise` -- integer count jitter on a scalar population code in its own
  self-test. Distinct job (self-test noise on a different code).
- `readout/tempotron.py:114`, `reasoning/sparse_distributed_memory.py:80`, `sensorimotor/lca_sparse_coding.py:115`,
  `learned_matcher.py:53`, `rank_order_coding.py:65`, `recognizer_bank.py:476`, `substrate/proximity_*.py` -- uniform noise on
  feature vectors inside self-tests. Distinct (vectors, not event streams; no accuracy-vs-level curve).
- `tools/fanout_bisect.py:67,186`, `instruments/neuronal_avalanches.py:145` -- "thinning" vocabulary only. Distinct.
- **The real incumbent (outside src):** `SHOWCASE-EXP\e2\e2g_run_aug.py:53-69` `augment(..., aug_noise=True)`: binomial
  thinning of FRAME counts at keep 1-P_DROP (+ Poisson insertion, + bin / channel shifts) for TRAIN batches. Different job
  (train-time regularizer), but its thinning IS deletion in distribution: under fixed anchors (section 3.1) event-level
  deletion with prob p gives per-bin count ~ Binomial(n, 1-p), exactly `torch.binomial(frame, 1-p)`. **Why the instrument does
  not reuse it as its deletion path:** jitter needs sub-bin event times, which frames do not hold; one event-level path for
  BOTH axes is the single surviving mechanism inside this instrument. **The P2 proof, pre-registered:** at p in {0.3, 0.6,
  0.9} on A8-BASE_s6, mean dev accuracy under event deletion and under `augment`-style frame thinning (imported from
  `e2g_run_aug.py` 2fd594709420 unchanged, P_DROP overridden per call, insertion OFF) agree within 3 x the pooled draw SE; a
  disagreement is an instrument defect (STOP, report). Insertion and shifts are out of scope (not D12's axes).
- Nothing is replaced in src (the instrument replaces nothing; DESIGN-STUDY "Instruments ... replace nothing"). No retirement
  step; `augment` keeps its train-time job.

## c) P8 -- criteria, controls, reds

**3.1 Where the perturbation applies (decision + justification).** On the **event stream, before binning**, with the frame
grid **anchored on the CLEAN recording's [t0, t1]** (`t0, t1 = min, max` of the unperturbed times; bin = clip(floor(100 (t -
t0)/(t1 - t0)), 0, 99)). Justification against the afferent path: the cochlea model emits events; deletion (fibre failure)
and jitter (spike-time noise) happen there; the brain receives frames binned from those events (`shd_pack.build_pack`
`rep="stretch"`, `AUDITION_FRAME_SHAPE = (100, 700)`). Perturbing after binning cannot express sub-bin jitter. Anchoring on the
clean span is required because `stretch_frame` re-anchors on min/max (`shd_frames.py` `stretch_frame`): re-stretching a
perturbed recording would add a global time rescale and conflate it with the perturbation. **Basis:** probe rebuilt 300/300
dev frames byte-equal to memmap `framesA_f32.npy` at p = 0, sigma = 0 (`rebuild_equal_count` 300).
**Jitter boundary rule:** t' = t + N(0, (sigma x span/100)^2), REFLECTED into [t0, t1] (triangle-wave fold, so spike count is
preserved and jitter stays orthogonal to deletion; clipping would pile events into bins 0 and 99). sigma = inf is defined as
t' = t0 + U(0, span) independently per event (the reflected-Gaussian limit) = the RATE-ONLY floor (counts per channel kept,
timing destroyed).
**RNG:** `numpy.random.default_rng([1206, axis, level_index, draw, rec_id])` per recording (axis 0 = deletion, 1 = jitter,
2 = inf); order-independent, so any subset replays byte-exactly.

**3.2 Grid (fixed now).** Deletion p in {0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, .99, 1}. Jitter sigma (bins of the
recording's own span) in {0, 0.5, 1, 2, 4, 8, 16, 32, 64, inf}. Basis: probe shows no measurable loss for h64 at sigma 0.5-2
(41.75 / 41.38 % vs 41.33 % clean) and at p = 0.3 (41.50 %), a clear loss at p = 0.8 (22.83 %); the grid therefore extends to
span-scale jitter and to the deletion tail.

**3.3 Controls.**
- **NEGATIVE (p = 0 and sigma = 0):** the perturbed frames are byte-equal to memmap framesA rows for all 1787 dev ids, AND dev
  accuracy equals the checkpoint's logged `best_dev_sum` exactly (same device and scorer as the log; the h64 E2-G CPU vs GPU
  question is settled by scoring on the log's device). Probe basis: acc_memmap = acc_rebuilt_p0 = 41.333 % on 300.
- **POSITIVE (deletion p = 1) = the instrument's sensitivity proof.** All-zero frames make every score T x b_out (no input
  bias, `eprop_shd.py:202-209`; v stays 0 < v_th), so accuracy is DETERMINISTIC: it must EQUAL exactly the dev share of class
  argmax(b_out) for that checkpoint, which lies in the dev chance band [4.309, 5.708] % (dev class shares, 1787 recordings,
  measured). Probe: argmax 15, 6.333 % = 19/300 = the probe's share of class 15 (full-dev share of class 15 = 5.652 %).
  Exact equality is pre-registered in place of "about 5 %" (open question Q2). This control proves only the deletion path; it
  says nothing about jitter.
- **JITTER positive control:** at sigma = inf every recording's frames must change (fraction of events whose bin moved >= the
  analytic expectation minus 3 binomial SD per recording), and the sigma = inf accuracy must equal the accuracy on a
  within-recording uniform redraw computed by an independent second implementation (frame-level: each channel's count
  multinomially re-spread over 100 bins) within 3 draw SE. The jitter axis's floor is the rate code, not chance.
- **REACH checks (per level, per recording):** deletion: removed fraction per recording within its binomial 99.9 % interval
  for >= 99 % of recordings; jitter: fraction of events changing bin matches its analytic value (Gaussian-fold) within the same
  rule. These catch wrong-axis bugs the p = 1 control cannot.
- **Controls that are not the method:** (i) **untrained twin** -- the same-seed init net (`EpropAudioNet(seed=9500+s)`,
  `e2_run.py` init seed) scored on the full grid: its raw accuracy must stay inside the chance band +/- the binomial 99 %
  interval at every level (a flat curve; the instrument does not manufacture shape); (ii) **label-permutation null** -- on
  each trained checkpoint, 1000 label permutations of the p = 0 predictions give the chance distribution; the clean accuracy
  must lie above its 99.9th percentile (else the checkpoint has no margin to measure robustness on: excluded, reported).
- **Determinism / replay:** one deletion level (p = 0.5) and one jitter level (sigma = 8) are run twice in separate processes,
  torch 1 thread: frames sha and per-sample predictions byte-identical. A mismatch VOIDs the run.

**3.4 Success criterion + summary statistics (primary, pre-registered).** Per checkpoint, c = its p = 1 accuracy, a0 = its
clean accuracy; normalized margin m(l) = (acc(l) - c)/(a0 - c), each acc(l) the mean over K draws.
- **R_del** = trapezoidal area of m(p) over p in [0, 1] (m(0) = 1, m(1) = 0 by construction). Secondary: p50 = smallest p
  where linearly interpolated m = 0.5.
- **R_jit** = trapezoidal area of m(sigma) over log2 sigma in [log2 0.5, log2 64], divided by the axis length (so 1 = no loss).
  Secondary: sigma50; **rate floor f_rate = m(inf)**; **timing reliance = 1 - f_rate**.
- Reported per checkpoint with per-level SE over draws; arm means with seed SD.
- **Instrument success (the row's GO criterion):** all five reds R1-R5 fire, the negative and positive controls pass exactly,
  the untrained-twin curve is flat, the P2 thinning cross-check agrees, and replay is byte-identical.

**3.5 Reachable reds (constructed, recorded in `test_shd_robustness.py`, each must FAIL the named check):**
- **R1 no-op** (perturb a copy, return the clean frame): p = 1 accuracy = a0 >> chance band -> positive control RED; reach
  check RED.
- **R2 inverted p** (keep with probability p): p = 1 -> clean -> positive control RED; p = 0 -> empty frames -> negative
  control RED.
- **R3 wrong axis: recording-level deletion** (drop whole recordings with prob p, i.e. the mask drawn over the recording axis):
  p = 1 PASSES the positive control (disclosed: the p = 1 control alone cannot catch this) -> the per-recording reach check
  RED (removed fractions are 0 or 1, never ~p).
- **R4 wrong axis: jitter applied to unit ids instead of times**: time-bin reach check RED (no event changes time bin), and
  the channel histogram changes (asserted as the diagnostic).
- **R5 unseeded RNG**: replay check RED.
**Fixed fallback:** if any of R1-R5 does not fire, the corresponding check is deleted from the instrument, not weakened; if the
p = 1 positive control or the negative control cannot be made to fire red, the ROW IS DELETED (no robustness number ships).
**Per-item attribution:** each axis is reported separately; within jitter, the rate floor separates "timing used" from "counts
used". A null (R flat at 1, no loss anywhere on the grid) is a finding about the encoder, named with its scale: hidden units,
100 ticks per sample, seeds, dev N = 1787, and the R mde (section e).

## d) P3 runtime-use check (D-351 method)

The instrument is P3-exempt (benchmark harness); what must be proven live is that its measurement IS the ear's behaviour on
the brain's tick. `brain_check.py`, pattern of `SHOWCASE-EXP\brain\brain_run.py:77-135`: `throwaway_home()`, assert the
package path is the D12 worktree (or the E2-PORT worktree for A8-XALL), `make_brain(seed=0, persist=False)`,
`SNN_EPROP_AUDIO_CKPT` = the converted A8-BASE_s6 checkpoint, `SNN_SHD_PACK` = a pack of 200 dev recordings built by the
instrument at (i) p = 0.5 and (ii) p = 1. Tick until `_audio_ptr >= 200` (cap as brain_run's TICK_CAP). Pass:
`perceiving_audio` True, encoder state sha equals the checkpoint's, each index seen once, `audio_seen` = 200, and per-frame
`_perceived_word` equals the instrument's prediction for the same frame (answers_differ = 0). **Known positive that the
detector fires:** pack (ii) p = 1 -> every brain answer is argmax(b_out) and `audio_perception_acc` equals that class's share in
the 200 exactly; plus the pack-(i) sha differs from the clean pack's (the perturbation reached the brain's input). The live
lake is never written (throwaway home only).

## e) P1 -- numbers and sample sizes

- **Draws K per stochastic level:** measured draw SD at N = 300 (probe): deletion p = 0.3: 1.21 pp, p = 0.8: 1.45 pp; jitter
  sigma 0.5 / 2: 0.66 / 0.70 pp. Scaled to N = 1787 by sqrt(300/1787) = 0.41 (sampling over recordings; an approximation, re-
  measured in phase 2): about 0.59 pp worst case. Target per-level SE <= 0.25 pp (session pick: an order below the 2.6-5 pp
  seed SD it sits under) -> K = ceil((0.59/0.25)^2) = **6**. Written rule: phase 2 measures the full-dev draw SD on the first
  checkpoint; if any level's SD > 0.61 pp, K = ceil((SD/0.25)^2), cap 16, applied to every checkpoint before any is reported.
- **Per-checkpoint numbers are descriptive** (draw SE stated). **Arm comparisons are inferential and ONE-SHOT at n = 4 seeds**
  (the checkpoints that exist: A8-BASE / A6C-BASE / A6C-CHAN / A8-XALL seeds 6-9), with power stated now: the paired SD of R
  between arms is UNMEASURED; mde (one-sided .05, power .8, paired t, df 3) = (2.353 + 0.978) x SD_d / 2 = 1.67 SD_d. Any arm
  difference below that mde is reported INCONCLUSIVE (P8 item 4), never a null. The measured SD_d is the basis a consumer uses
  to pre-register a sequential design (P1 amendment) if it needs a decision more powerful than 4 seeds; extra seeds would be
  GPU training jobs, not this row's.
- Clean dev accuracies quoted, not re-derived here: A8-BASE (= A6C-BASE, identical logs) s6-9 = 42.42 / 44.54 / 39.68 / 47.29;
  A6C-CHAN s6-9 = 50.20 / 44.99 / 49.75 / 48.29; A8-XALL s6-9 = 58.25 / 62.95 / 68.72 / 57.25 (each run's `log.jsonl` `done`).
- Chance band [4.309, 5.708] %, dev class counts measured from `labels.npy` / `speakers.npy`.

## f) Runs (none by the row agent except the cheap probe already done; all others queue)

| job | ckpts | where | est. min | peak RAM | basis |
|---|---|---|---|---|---|
| J0 tests R1-R5 + controls (pytest, synthetic + 50 dev recs) | E2-G_s0 | CPU | 2 | < 1 GB | probe pass 0.12-0.32 s / 300 recs |
| J1 grid | A8-BASE_s6..s9 (h64, int3 today) | CPU, 1 thread | 4 x 5 = 20 | ~1 GB (chunks of 256) | 122 passes x ~2 s full-dev + ~30 s event read |
| J2 grid | A6C-CHAN_s6..s9 (h64, int3 today) | CPU | 20 | ~1 GB | same |
| J3 untrained twins | init seeds 9506..9509 h64 | CPU | 20 | ~1 GB | same |
| J4 P2 thinning cross-check | A8-BASE_s6 | CPU | 2 | < 1 GB | 3 levels x 6 x 2 paths |
| J5 replay pair | A8-BASE_s6 | CPU, 2 processes | 2 | < 1 GB | 2 levels x 2 |
| J6 P3 brain check (2 runs) | A8-BASE_s6 converted | CPU | 2 x 10 (est.; brain_run's 200-frame run is the template, re-measured) | ~3 GB | brain_run pattern |
| **J7 grid (GPU queue)** | A8-XALL_s6..s9 (h512 + delays) | **GPU** (integrator), after E2-PORT lands or with the dmech pin | 4 x 6 = 24 | VRAM < 1 GB eval; RSS ~2 GB | rebinning ~0.5 s/pass CPU + GPU forward |
| **J8 conversion equality (GPU queue)** | A8-XALL_s6..s9 | **GPU** | 4 x 1 | as J7 | one full-dev pass each |
| J9 report-only | incumbent `spiking-neural-data-lake/models/eprop_shd.pt` (h128) | CPU | 5 | ~1 GB | CONTAMINATED, see Q4 |

The GPU queue (J7, J8, about 30 min) goes to the integrator; J0-J6, J9 are CPU (about 95 min total) and also go to the
integrator's queue under D-20b (no python while HEAVY-RUN.lock / GATE-LIVE.txt exists).

## g) Raising-ambition block (self-applied)

- **Rung picked:** event-level, anchored, seeded, replayable perturbation measured through the ear's exact afferent
  functions, with a rate-floor decomposition (timing reliance) and a live-brain equivalence proof, over four checkpoint
  families, feeding a pre-registered accept/reject rule for the brain's ear.
- **Rung above:** run every grid level through the live brain tick (true end-to-end). Ruled out by cost (122 passes x
  1787 frames through the tick loop is hours per checkpoint) and made redundant by the purity argument (`brain.py:1921-1925`)
  plus the section-d equivalence proof; rule: P5a/verify-first -- spend runtime only where it adds information.
- **Rung above that:** robustness as a selection or training objective for the ear (perturbation-trained encoders). Ruled
  out for THIS row by the design study's line "Instruments ... replace nothing" and by e-prop-only training (no new trainer
  here); the A6 augmentation arms already exist, and this instrument is what judges them.
- **Outside judge:** g5-builder-3 (review + GO), then the standing `policy-enforcer` lane on the build.

## h) Pre-mortem (5 lines)

1. The p = 1 control passes trivially (zero input) and hides a wrong-axis bug -> mitigated by the per-recording reach checks
   and R3/R4.
2. h64 BASE-G is flat to sigma = 64 (counts carry everything) and R_jit reads 1 for all arms -> reported as a measured
   finding with timing reliance ~0, not as instrument failure; the sigma = inf control still proves the jitter path moved bins.
3. The A8-XALL conversion does not reproduce `best_dev_sum` (GPU nondeterminism or a config key mismatch) -> that checkpoint
   is VOID, not approximated; J7 waits for E2-PORT.
4. Four seeds cannot separate arms (mde 1.67 SD_d) -> INCONCLUSIVE stated, SD_d handed to the consumer for a sequential
   design.
5. Event reading from the gz differs from the memmap build (an h5py / shd_frames drift) -> the 1787/1787 byte-equal negative
   control stops the run before any number.

## Open questions g5-builder-3 must answer before GO

- **Q1 E2-PORT dependency:** will claude/e2port-1106 a9ef6a7b's `EpropAudioEncoder.load` accept a delay `config` (which
  keys: max_delay, sigma, D_in naming?) so A8-XALL converts into `{"model","config"}` and loads through the brain's own loader?
  Until then, may J7 score A8-XALL through `dmech.load()` (the pinned b2-delays file, sha 6449739b98) as a pre-port reading,
  labelled "not through the ear"?
- **Q2 positive control:** accept EXACT equality with the dev share of class argmax(b_out) (deterministic) in place of the
  orchestrator's "5 % with a band"? The band [4.309, 5.708] % is kept as the range any checkpoint's value must fall in.
- **Q3 jitter boundary:** reflect at [t0, t1] (count-preserving, pre-registered here) vs drop-and-count?
- **Q4 incumbent:** the main repo's `models/eprop_shd.pt` (h128) was trained by `eprop_shd._make_shd_loaders`
  (`eprop_shd.py:433` `tonic.datasets.SHD(train=True)`), so dev speakers 10, 11 are IN its training set: its dev curve is
  contaminated, and tonic `ToFrame` binning is not shown equal to `stretch_frame`. Proposal: report-only (J9), and the section-0
  reference for the ear decision = A8-BASE (uncontaminated BASE-G). Agree? Is the brain's current ear that file (rpe_charge.py
  pins `SNN_EPROP_AUDIO_CKPT` 6b32f9eb38beeca3)?
- **Q5 sample size:** one-shot at 4 seeds with mde 1.67 SD_d (INCONCLUSIVE below it), or should GPU seed-training jobs be queued
  now for a sequential arm comparison?
- **Q6 location:** row-folder harness (proposed; no src change), or must the instrument live in `src/snn_data_lake/instruments/`
  for P6 reachability? If src, the duplicate-hook check and the import path change, and phase 2 re-preregisters scope (a).
- **Q7 delta for the section-0 rule:** delta = max(0.05, measured mde of R) is a session pick; confirm or set.

## A1 builder rulings (before GO)

From g5-builder-3, answering Q1-Q7 (recorded in substance; the text above this heading is unchanged, prefix sha 8550631edb97).
- **Q1 (E2-PORT dependency):** E2-PORT is commit a9ef6a7b on claude/e2port-1106 (worktree `D:\AI-project\lanes\e2port-1106`).
  There `EpropAudioNet` takes `max_delay`; its `config()` carries `max_delay` only when > 0; `EpropAudioEncoder.load(path)` reads
  `{"model": state_dict incl. D_in, "config": net.config()}`. The A8-XALL checkpoints in that format will be written by
  `lanes\tickets\SHOWCASE-EXP\e2port\port_run.py` export to `e2port\out\ckpt_s{6..9}.pt` during the E2-PORT run (not yet run),
  which asserts state sha == the logged best_sha. D12 reads A8-XALL ONLY through those exported checkpoints and the port src
  (PYTHONPATH = `e2port-1106\src` until int3 has it), NOT through the dmech-pinned file: one served forward, no second path.
  This supersedes section a's bare-state_dict intake adapter for A8-XALL (the adapter stays for the h64 BASE-G checkpoints only).
  J7/J8 are gated on the E2-PORT R pass; if that R fails, A8-XALL is dropped from D12.
- **Q2 (positive control):** accepted. The p = 1 pass = EXACT equality with the dev share of class argmax(b_out), per
  checkpoint. The [4.309, 5.708] % band is reported descriptively, not as the bar.
- **Q3 (jitter boundary):** reflect at the span edges (count-preserving), as pre-registered. Additionally report, descriptively,
  the out-of-span fraction (events whose unreflected jittered time fell outside [t0, t1]) per sigma.
- **Q4 (current ear):** `models/eprop_shd.pt` is REPORT-ONLY (J9), its dev-speaker contamination disclosed in the result. Its
  sha256 is verified against `6b32f9eb38beeca3` (the `rpe_charge.py:215` pin) and the match or mismatch stated. g5-builder-3
  reports the contamination to the orchestrator. The reference for the ear-swap decision is A8-BASE (same seeds 6-9, clean
  dev). Cited finding: A6C-BASE_s6..s9 and A8-BASE_s6..s9 logs give identical best_dev_sum (42.42 / 44.54 / 39.68 / 47.29), the
  same runs; A8-BASE only is used as the reference (A6C-BASE is not measured separately; J1 covers it). A6C-CHAN (J2) is still
  compared against A8-BASE for the channel-shift question.
- **Q5 (sample size):** one-shot at 4 seeds, INCONCLUSIVE below the mde (1.67 SD_d). No new GPU training jobs: the E2-PORT runs
  have GPU priority.
- **Q6 (location):** the harness stays in the row folder. P3 is met by its named first consumer, the E2-PORT ear-swap decision
  (section 0), not by src placement.
- **Q7 (delta):** delta = max(0.05, the measured mde in R), confirmed.

## A2 reviewer C1 + notes (before data)

g5-reviewer's GO is conditional on C1 (board #8597); ruling relayed by g5-builder-3. Text above this heading is unchanged
(prefix sha ba63c93f745c, 26812 B). **C1 supersedes the section-0 accept/reject wording and Q7's phrasing as the DECISION rule;
the mde and power statements of section e stay as context only.**

**C1 -- the ear-swap robustness decision (exact statistic, threshold, INCONCLUSIVE branch).**
- For each score R in {R_del, R_jit}, separately: d_s = R(reference, seed s) - R(candidate, seed s), seeds s = 6, 7, 8, 9,
  paired by seed index. Reference = A8-BASE (A1 Q4). A positive d means the candidate is LESS robust.
- U = mean(d) + t_{0.95,3} x SD(d) / sqrt(4), t_{0.95,3} = 2.353, SD with ddof 1: the one-sided 95 % upper bound on the deficit.
- **ACCEPT** (robustness non-inferior) iff U <= delta for BOTH R_del and R_jit.
- **REJECT** iff mean(d) > delta for EITHER score.
- **INCONCLUSIVE** otherwise (mean(d) <= delta < U for at least one score, and no REJECT). INCONCLUSIVE does NOT accept the
  candidate as the ear on robustness grounds; it is reported as INCONCLUSIVE, and a consumer wanting a decision must run a
  pre-registered sequential design with more seeds (P1 amendment).
- delta = max(0.05, measured mde in R) (A1 Q7), fixed from the measured SD before any candidate's d is computed.

**Note (a) -- jitter reach check reference.** The expected bin-change fraction is computed EXACTLY per recording from that
recording's actual event times under the reflect rule (for each event, P(reflected t' leaves its clean bin) = 1 - sum over the
reflected images of the Gaussian mass on the bin interval, images summed until the remaining tail is < 1e-12), averaged over the
recording's events. The analytic Gaussian-fold approximation in section 3.3 is replaced by this exact value; the independent
frame-level implementation stays only as the sigma = inf rate-floor cross-check. Pass rule unchanged: observed fraction within
the binomial 99.9 % interval around the exact expectation for >= 99 % of recordings.

**Note (b) -- delta in R units.** R_del and R_jit are normalized to 0-1 (1 = no loss anywhere on the axis; 0 = at chance
everywhere). delta = 0.05 therefore means a deficit of 5 % of the clean-to-chance margin, area-averaged over the axis -- not
5 accuracy points.

**Note (c) -- untrained twin expectation.** At p = 1 the untrained twin's expected accuracy is EXACTLY its own argmax(b_out)
class's dev share, the same exact rule as the trained checkpoints' positive control. (Its b_out is all zeros at init, so
argmax resolves the tie to the first index, class 0, dev share 4.477 %; the test asserts that tie rule rather than assuming it.)
At the other grid levels the twin is scored descriptively: the [4.309, 5.708] % band (and its binomial interval) is reported,
not used as a pass bar.

## A3 reviewer-4 challenge #8629 (before data)

g5-reviewer-4 challenge (board #8629), ruled by g5-builder-3. Text above this heading is unchanged (prefix sha 6a6f02711728,
29686 B). Where A3 conflicts with earlier text (section 0 decision wording, section e, A1 Q7, A2 C1), **A3 governs**.

**B1 (BLOCKING) -- delta is FIXED.** delta = 0.05 in R units (5 % of the clean-to-chance margin, A2 note (b)), fixed now,
before any data. delta does NOT depend on any SD: not the paired SD_d, not the seed SD, not the draw SD, and not the measured
mde. A1 Q7's "max(0.05, measured mde in R)" and A2's "fixed from the measured SD" are WITHDRAWN. The mde (1.67 x SD_d at n = 4)
and power statements stay as context, reported beside the decision, never feeding it.

**Decision rule, final (supersedes A2 C1's REJECT line; ACCEPT unchanged).** Per score R in {R_del, R_jit}, paired seeds s,
d_s = R(A8-BASE, s) - R(candidate, s); n = number of seeds with BOTH checkpoints valid; t = t_{0.95, n-1} (n = 4: 2.353);
U = mean(d) + t x SD(d)/sqrt(n); L = mean(d) - t x SD(d)/sqrt(n) (SD ddof 1).
- **ACCEPT** iff U <= 0.05 for BOTH R_del and R_jit.
- **REJECT** iff L > 0.05 for EITHER score (the one-sided 95 % lower bound on the deficit is above delta).
- **INCONCLUSIVE** otherwise, including a point estimate mean(d) > 0.05 with L <= 0.05. INCONCLUSIVE does not accept the
  candidate as the ear; a consumer wanting a decision pre-registers a sequential design with more seeds.
- **Fewer than 4 paired seeds** (a VOID conversion, A1 Q1's dropped checkpoint, a failed negative control): df = n - 1 with
  t_{0.95, n-1} (n = 3: 2.920); **n < 3 -> INCONCLUSIVE** without computing U or L.

**Timing reliance A8-XALL vs A8-BASE (section 0) is DESCRIPTIVE**: reported per seed and as arm means with seed SD, no
decision rule and no claim about the delay path's charge attached to it.

**Added job J10 -- brain_check on A8-XALL through the E2-PORT loader.** One `brain_check.py` run (section d's p = 0.5 pack,
plus the p = 1 known positive) with `SNN_EPROP_AUDIO_CKPT` = `e2port\out\ckpt_s6.pt` and PYTHONPATH = `e2port-1106\src`,
package path asserted to that worktree. Gated exactly like J7/J8 (after the E2-PORT R pass; dropped with A8-XALL if it fails).
CPU, about 2 x 10 min (est., as J6), queued to the integrator.

**Device pin for the p = 0 reproduction.** The A8-BASE / A6C-CHAN `best_dev_sum` values were scored on cuda
(`e2g_run_all.py` `accs_gpu`). The exact "p = 0 accuracy == logged best_dev_sum" check is therefore run on **cuda via the
integrator queue** (new job J11: one full-dev p = 0 pass per h64 checkpoint, 8 checkpoints, about 1 min each, GPU). The CPU grid
runs (J1-J3) carry their own exact self-baseline instead: CPU p = 0 accuracy on rebuilt frames == CPU accuracy on memmap
frames (bit-equal inputs, same device, same thread count), and the CPU-vs-cuda p = 0 difference is REPORTED (in recordings) per
checkpoint, no tolerance claimed. Each checkpoint's normalization a0 and c are taken on the SAME device as its grid.

**Untrained twin bar (replaces "flat" in 3.3 and the descriptive wording of A2 note (c) for levels p < 1).** A label-
independent predictor's expected dev accuracy is a mixture of class shares, so it lies in [4.309, 5.708] %. Bar: at every
grid level, each twin's accuracy lies in [4.309 - z x s_lo, 5.708 + z x s_hi] %, s = binomial SD at n = 1787 (s_lo = 0.480 pp,
s_hi = 0.549 pp), z = 3.46 (two-sided Bonferroni over 23 levels x 4 twins = 92 tests at familywise .05), i.e. **[2.65, 7.61] %**.
At p = 1 the exact rule of A2 note (c) still applies (class 0 share, 4.477 %). A twin level outside the bar is an instrument
defect: STOP and report, no robustness number ships until explained.

**Probe disclosure.** `probe_basis.py` (`anchored()`, the `np.clip` of bins, used by the jitter path at its line 42) CLIPPED
jittered events into bins 0 / 99 instead of reflecting them. The probe's jitter numbers (sigma 0.5 / 2) are therefore a clip-
rule basis for the draw SD only; the instrument reflects (3.1, A1 Q3). The deletion and p = 0 / p = 1 probe numbers are
unaffected (no times move).

**Phase-2 test added:** `test_shd_robustness.py` asserts the D12 harness files (`shd_robustness.py`, `brain_check.py`) never
reference `TEST_GZ`, `shd_test` or `test_read` (source-text scan, with a planted-positive string proving the scan fires), and
that no code path in them calls `shd_frames.read_recordings` with any path other than `shd_frames.TRAIN_GZ`.

## A4 enforcer #8770 conditions (2026-11-06 18:35 CST, before data)

Enforcer AGREE on 911404c25b92 with conditions (board #8770), relayed by g5-builder-3. Text above this heading is unchanged
(prefix sha 911404c25b92, 34168 B). C1-C2 are written here before any phase-2 data; C3 binds the result. Where A4 conflicts
with earlier text, **A4 governs**. Header GO / ruling numbers: rows-rules 5fe7252c64c5; A1 = builder rulings; A2 = reviewer GO
conditional on C1 (#8597); A3 = reviewer-4 challenge (#8629); A4 = enforcer AGREE (#8770). Phase-2 GO: not yet issued.

**C1 -- silent audio skip.** `afferent_boundary.py:252-276` (`_transduce_events`) returns (None, False) for any audio frame
that is not an ndarray, float32, shape (100, 700), finite and non-negative, and `brain.py:1921-1923` then skips it with no
counter. Therefore:
- every pack the instrument builds asserts at build AND at `brain_check.py` load: `frames.dtype == float32`,
  `frames.shape == (N, 100, 700)`, all finite, all >= 0, `labels.dtype == int64`, `labels.shape == (N,)`;
- every brain_check run (J6, J10) has `audio_seen == N` (N = 200, the pack length) as a HARD pass condition; any shortfall
  makes that run **VOID**, never a pass with a smaller denominator. (`each_index_once` and answers_differ = 0 stay as well.)
- the instrument's own batched scorer applies `transduce_audition_events` to every frame and counts skips; skips must be 0.

**C2 -- untrained-twin bar (replaces A3's [2.65, 7.61] % bar).** An untrained twin is not a label-independent predictor in
general (its outputs depend on the input, which correlates with the label), so the class-share band is not its null.
- **Twin config:** `EpropAudioNet(channels=700, num_classes=20, hidden=64, kappa=0.9, alpha/v_th/gamma/damp = module
  defaults, seed=9500+s)`, s = 6, 7, 8, 9: the init of A8-BASE_s{s} (`e2_run.py` `make_net`, `SEED_INIT0 = 9500`; kappa 0.9 =
  the A8-BASE_s6 log head value, asserted at load). Scored on the CPU in the same harness as J1.
- **Bar per level (p < 1 and every jitter level, including p = 0):** the twin's accuracy is compared with ITS OWN label-
  permutation null at that level: 100000 permutations of the 1787 dev labels against the twin's fixed predictions. Pass iff
  the observed accuracy lies inside the null's two-sided [a/2, 1 - a/2] quantiles, a = 0.05 / 84. 84 = 21 non-exact levels x
  4 twins: the grid has 22 distinct levels (13 deletion levels + 9 jitter levels; sigma = 0 is the same pass as p = 0),
  minus p = 1. A twin outside its null = STOP and report (instrument or harness defect), no robustness number ships until
  explained.
- **p = 1 keeps the exact rule** (A2 note (c)): the twin's accuracy equals its own argmax(b_out) class's dev share, class 0,
  4.477 %, with the tie rule asserted.

**C3 -- reporting (binds the result).** For each score R in {R_del, R_jit} the result reports: n, mean(d), SD_d (ddof 1),
U, L, the verdict, and **whether ACCEPT was reachable at this n**: at n = 4, ACCEPT needs mean(d) + 1.18 x SD_d <= 0.05
(2.353 / sqrt(4) = 1.1765); it is reported as "ACCEPT reachable only if SD_d <= 0.0425 even at mean(d) = 0", with the observed
SD_d beside it. An INCONCLUSIVE is reported as INCONCLUSIVE with that reachability line, never read or written as a weak
REJECT.

**Minor disclosures.**
- delta = 0.05 (A3 B1) was fixed AFTER the scored checkpoints' clean dev accuracies were known (each run's `log.jsonl`); no R
  value, perturbed accuracy or paired d of any scored checkpoint was known when delta was fixed (only the 300-recording probe on
  E2-G_s0, which is not a scored checkpoint).
- ACCEPT / REJECT mean "robustness vs clean BASE-G (A8-BASE)", NOT vs the brain's live ear (`models/eprop_shd.pt`, report-only,
  contaminated, A1 Q4).
- J4 (the P2 thinning cross-check) imports `e2g_run_aug.py` unchanged but PATCHES its module globals `P_DROP` (set to p per
  call) and `P_INSERT` (set to 0, insertion off) inside the J4 process, restoring them afterwards; the patch is logged in J4's
  output head.
- A3's Bonferroni count (23 levels x 4 = 92) wrongly included p = 1, which uses the exact rule, and double-counted the shared
  zero level; it is superseded by C2's 84.
- Headers from A4 on carry the clock time and GO / board numbers (A1-A3 headers predate this rule and are not edited).

## A5 -- label-blindness check replaces the permutation-null STOP (2026-11-06 19:56 CST; D-380, enforcer #8825; before data)

Enforcer #8825 corrected its own C2 remedy: an untrained twin's predictions are a fixed function of label-correlated frames,
so a CORRECT twin can sit outside its label-permutation null (about 1.7 pp suffices at a = 0.05/84, n = 1787). A4 C2's STOP
would then halt a correct instrument (P8: a control must not red a correct method). What the twin bar must catch is a LABEL
LEAK through the instrument or harness, and that has an exact test. A4 C2 is amended as follows (twin config line stands):
- **(a) Labels never reach the prediction path.** The perturbation instrument and the batched scorer predict through one
  function `predict(frames) -> int64 (N,)` whose signature takes no labels (asserted with `inspect.signature`), and a call
  record on every call of it asserts no argument is the dev-labels array (identity and equal-bytes check). Labels are read
  only after the level's predictions are written.
- **(b) Label-blindness check, BEFORE the instrument's first counted level.** For each of the 4 twins, at every grid level
  (all 22 distinct levels, p = 1 included), run the full prediction path once with the dev labels permuted
  (`numpy.random.default_rng(1206).permutation`, fixed) and once unpermuted. The predictions must be BYTE-IDENTICAL (sha256 of
  the int64 bytes). Any mismatch = STOP, leak; no robustness number ships until explained.
- **(c) The check's known positive (it must fire on a leak).** Before (b), a planted leaky predictor that returns the label
  it is given for the frame must FAIL (b) on the same harness; if it passes, the check is blind and the run is VOID.
- **(d) The label-permutation null becomes REPORT-ONLY.** Per level and twin, report the observed accuracy, the null's
  [a/2, 1 - a/2] quantiles at a = 0.05/84, and the two-sided p. It measures the twin's random-feature signal: information,
  not a defect, and never a STOP.
- **(e) p = 1 exact rule unchanged and still a hard STOP:** the twin's accuracy equals its argmax(b_out) class's dev share,
  class 0, 4.477 %, tie rule asserted.

## A6 -- planted leak path + header correction (2026-11-06 19:55 CST, written at this clock time; D-381, reviewer-4 note; before data)

- A5 (c) clarified: the planted leaky predictor keeps the signature predict(frames) -> int64 (N,) and reaches the dev
  labels by closure (or a module global), never by an argument. It therefore passes A5 (a)'s signature and call-record
  assertions, and only A5 (b)'s byte-identity check can catch it. That is the leak path (b) exists to detect, and (b) must
  FAIL it, else the run is VOID.
- Header correction, disclosed: A5's header reads "19:56 CST", but the file was saved at 19:53:26 CST (mtime), and the
  clock read 19:53 when it was written. The header time was wrong; the text and its before-data status are unaffected.
  A5 is not edited (append-only).
