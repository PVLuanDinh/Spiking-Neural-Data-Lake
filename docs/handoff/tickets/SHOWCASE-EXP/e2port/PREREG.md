# E2-PORT PREREG v1: today's SHD learner into the brain's auditory encoder (D-344, P4c)
Author g5-builder-3, 2026-11-06 ~16:0x CT. DRAFT until a g5-reviewer-2 GO names this file's sha. Written BEFORE any
port code and BEFORE any E2-PORT data. Dev only: the official SHD TEST is spent (PREREG-E2 A8.7) and is never opened.

## 0. What is ported, what is not
- PORTED (inference only, by order): (a) hidden width read from the checkpoint config (already supported:
  EpropAudioEncoder.load builds EpropAudioNet(**cfg)); (b) learned per-connection INPUT delays in the forward:
  I_j(t) = sum_i W_in[j,i] x_i(t - d_ji), d_ji = round(D_in[j,i]) clamped to [0, max_delay - 1], exactly the forward of
  `claude/b2-delays-1106` src/snn_data_lake/sensorimotor/eprop_shd_delays.py (`_run`, `_delayed_drive`, `_gather`,
  `_pad_front`, `delay_taps`), which is the dmech-pinned file 6449739b9828 (branch tip, worktree clean; the sha differs
  from `git show` only by line endings).
- NOT PORTED: channel-shift augmentation (training-time; D-343 null at 4 seeds); the three-factor delay TRAINER
  (`delay_eprop_grads`, `apply_delay_grads`, Gaussian-derivative eligibility) stays on b2 by order. Disclosed: the
  learned delays the brain will serve were produced by that unlanded trainer; this row lands the SERVING half only.
- NOT EDITED: the lanes copy (lanes\b2-delays-1106 working file = dmech pin). No commit in that worktree.

## 1. P2 tree check (main origin/main + every unlanded branch, git.exe, 2026-11-06 ~15:4x)
Instrument check: the pattern found the known positive (`class EpropAudioEncoder`, eprop_shd.py:340; and
`EpropDelayAudioNet` on b2). Findings:
| site | where | status |
|---|---|---|
| reasoning/delay_learning.py | main history | RETIRED efdd99a8 (self-check-only stdlib toy; its order task already ported into b2's test) |
| reasoning/rsnn_delays_torch.py | 39 stale branches | RETIRED on main 48e9912d (torch/GeNN experiments with governed twins) |
| sensorimotor/rsnn_encoder.py | **main, live** | DCLS per-synapse delays + adaptive LIF, BPTT-trained offline, stdlib frozen serve; dormancy row "permanent TRAIN-TIER"; no brain consumer. MISSED by the ticket's hit list |
| sensorimotor/eprop_shd_delays.py | claude/b2-delays-1106 only | the e-prop delay net (A5 GO, dmech pin) |
| reasoning/sn_p_system.py | stale branches | FALSE POSITIVE (spiking P-system delay generator, no learned delay) |
| engine connectome.py | main | fixed tract conduction delay, not learned, not per-synapse input taps |
Rulings (orchestrator D-345, 2026-11-06):
- (1) AGREED: port HOME = sensorimotor/eprop_shd.py `EpropAudioNet`, one optional `D_in` path in ONE forward
  (max_delay > 0 -> delayed drive; max_delay == 0 -> the current forward, unchanged behavior). No second class.
- (3) AGREED: b2's three-factor delay trainer stays on b2. b2's `EpropDelayAudioNet` forward becomes redundant once
  this lands (rebasing b2's trainer onto the base class is a later row, not this one).
- (2) OPEN ITEM -> row E2-P2 (after this port lands), NOT a disposition here: rsnn_encoder.py is not touched by the
  E2-PORT commit (one change per commit). E2-P2 = a pre-registered dev-only SHD benchmark of rsnn_encoder vs the
  ported e-prop delay encoder (same split, frames, seeds); rsnn_encoder's unique capabilities (stdlib-only frozen
  serve, multi-layer stack, adaptive LIF) are listed and ported first; retirement only on that benchmark.

## 2. Build (after the GO; claims on board thread ARC7 before any write)
- Fresh worktree off int3 (claude/int3 265b8193 or the integrator's current head, named at build time), branch
  claude/e2port-1106. Files: see the fold bullet below; tests in a new tests/test_eprop_shd_port.py.
  `node graph-exists.js` run before the src write and its output quoted in the result.
- The serving forward lives in plasticity/eprop_kernel.py `EpropLIFBase.forward` (`x_proj = x @ self.W_in.t()`,
  logits = S_sum, the A8 primary). Fold = that line becomes `x_proj = self.input_drive(x)` with the base method
  returning exactly `x @ self.W_in.t()` (shared by eprop_nmnist; behavior unchanged, T1). EpropAudioNet(...,
  max_delay=0): if > 0, `self.D_in = nn.Parameter(zeros(hidden, n_in))`, config() carries max_delay, and
  `input_drive` returns b2's `_delayed_drive(x, W_in, delay_taps())` (ported verbatim with `_delay_taps`). b2's own
  `_run` was pinned `torch.equal` to the base forward at D = 0 (b2 tests/test_eprop_shd_delays.py:91), so the
  ported forward is the A8 scorer's arithmetic. Files touched: eprop_shd.py, eprop_kernel.py (one line + one
  method), one test file. `sigma` in a b2 config is a trainer constant: the loader drops it
  (stated, not silent). EpropAudioEncoder.load needs no new branch (cfg carries max_delay; state_dict carries D_in).
- Regression test (in-gate, CPU): (T1) max_delay=0 net == the pre-change forward bit-exact on a seeded random batch
  (D=0 equivalence, mirrors b2's pin); (T2) max_delay>0 with D_in = 0 == T1's output bit-exact; (T3) hand-derived:
  one synapse, tap d, a single input spike at t0 -> drive appears at t0 + d and nowhere else; (T4, RED of the test)
  T3 with the delay ignored must FAIL T3's assertion (run in the test as a constructed wrong forward).
- Checkpoint export (throwaway dir under e2port\out\): A8-XALL_sN best.pt (raw state_dict) -> {"model", "config"}
  with config = hidden 512, kappa 0.9 (head), channels 700, num_classes 20, seed 9500 + N, max_delay from the run head;
  assert exported state sha == the run's logged best_sha (else VOID).

## 3. P8 obligations (dev only; seeds 6, 7, 8, 9 = the four A8-XALL checkpoints)
Dev set: E2's dev split (n 1787) from the training memmap, the same rows a8_read check (3) scored. Harness must not
import a8_read.test_read nor reference shd_frames.TEST_GZ; `grep -n "shd_test\|TEST_GZ\|test_read"` on the harness
is empty before the GO request (quoted in the GO request).
- (R) REPRODUCTION: EpropAudioEncoder.load(exported ckpt, device cuda) -> forward on dev in batches of 256 (the
  runner's accs_gpu eval batch); dev S_sum accuracy vs the run's logged best_dev_sum. PASS per seed: |diff| <= 0.06 pp (one
  recording of 1787; expected 0). Basis: same device, same batch, same op order as the runner's scorer except the
  module path; a8_read check (3) reproduced < 1e-3 pp on the lanes path. All 4 seeds must pass, else the port is
  WRONG and nothing below runs. CPU (descriptive only, not a criterion): seed 7 on CPU, difference reported.
- (RED) REACHABLE RED, a control that is not the method: on the same exported checkpoints, (a) D_in zeroed,
  (b) D_in scrambled = each row of the rounded taps permuted across input channels by numpy default_rng(9702 + N)
  (same tap multiset per neuron, wrong channels). PASS per seed and per arm: dev S_sum <= intact - 5.0 pp.
  Basis of 5.0 pp: about half the smallest A8 per-seed X-ALL minus BASE-G gap (+9.96, seed 9); no clean prior for a
  delays-only effect exists (X-ALL vs W2-512 +7.53 is confounded with aug-chan), so the margin is set below the
  smallest measured effect of the composed recipe. FALLBACK, fixed now: any seed/arm misses the margin -> red NOT
  reached -> the P8 claim "the ported delays carry the dev accuracy" is VOID, reported as such; the port may still
  land as a reproduction (R) only if the orchestrator rules so; the bar does not move.
- (C) CHARGE: BRAIN-SHD re-run through make_brain on a THROWAWAY home with the seed-7 exported checkpoint (seed 7 =
  the A8 dev value closest to the 4-seed mean, 62.95 vs 61.79). Same harness pattern and criteria as
  PREREG-BRAIN s2-s3 (brain_run.py, copied into e2port\, WORKTREE = the port worktree, `_native.cp314t-win_amd64.pyd`
  copied from int3 per PREREG-BRAIN amendment 1 with its sha asserted): GREEN = brain answers == standalone encoder
  answers on all 200 pack recordings and audio_perception_acc == standalone hits / 200; RED = the weights-permuted
  checkpoint (rng 9700, as BRAIN-SHD) within the chance band <= 8.59 %; instrument (a) the brain's encoder state sha
  == the exported checkpoint's and its net has max_delay 25 (the delayed path, not the default asset); LAKE UNTOUCHED
  by the before/after manifest. D-287 disclosure carried verbatim: "brain accuracy = encoder accuracy".
- P1: R, RED and C are one-shot fixed-count checks on fixed checkpoints (P1 amendment item 3), no inference across
  seeds is claimed beyond "all 4 pass".

## 4. Done criterion (orchestrator's order)
Per-commit gate green on the port commit in the CPU gate venv (3.14t): P3 method_dormancy_gate, P6 p6_gate,
tools/red_reachability.py --assert, plus the tests above. Then g5-reviewer AGREE and g5-reviewer-2 (enforcer, ARC7)
AGREE; then the integrator promotes to int3. R + RED + C pass is necessary, not sufficient.
Gate risks named now: (i) the default asset models/eprop_shd.pt has no D_in, so the delayed path is reachable but
UNCHARGED at default (P3, reachability is not charge); its charge is C only, unless the orchestrator rules a new
default asset (open item, not self-picked). (ii) red_reachability is static (criterion-named functions returning
literal verdicts); the port adds no criterion-named function. (iii) method_dormancy_gate may count the delayed-drive
helpers as methods reached only on the non-default path: if it reds, report, do not exempt.

## 5. Run class
R and RED: one GPU process, 4 seeds x 3 arms x 1787 dev, minutes; via g5-integrator's queue (it owns HEAVY-RUN.lock),
LIGHTRUN start/end posts. C: one process per checkpoint as BRAIN-SHD. No python of any kind while HEAVY-RUN.lock or
GATE-LIVE.txt exists (D-20b), re-checked immediately before each call. Gate: the integrator's per-commit gate.

## 6. Ambition (self-apply)
Axis: depth. Rung picked: land the serving half in the ONE src forward (fold, not a second class) with an exact
reproduction, a two-arm reachable red, and a brain charge. Rung above: also land the three-factor delay trainer so
the brain can LEARN delays on-line (P0), ruled out by the orchestrator's inference-only order (D-344) and P2's
follow-up sequencing. Outside judge: the A8 run logs' best_dev_sum (written before this row existed) and the
brain's own audio_perception_acc vs the standalone encoder.

## 7. Pre-mortem
- Fold changes the max_delay=0 forward -> T1 bit-exact.
- Export drops D_in or mis-sizes hidden -> state sha == logged best_sha.
- Brain loads the default asset -> instrument (a) state sha + max_delay check.
- A scorer mismatch (S_final vs S_sum) -> R compares S_sum to best_dev_sum, the A8 primary.
- TEST touched -> harness grep + no TEST path in the harness.

## A1 (2026-11-06 ~16:3x CT, after the GO #8473, before any E2-PORT data; build-time, no criterion changes)
- P2 table additions (GO #8473 asked for the first; the second came up while the src write hook was checking):
  faculties/polychronization.py `DelayNetwork` = FIXED per-synapse conduction delays (Izhikevich PNGs), not learned:
  distinct, like connectome. reservoir/recurrent_pool.py = a synapse table with a FIXED delay of 1: distinct.
- GO #8473 build requirements, as built: (a) `refuse_delayed(net, what)` in plasticity/eprop_kernel.py raises
  ValueError on max_delay > 0 at the top of eprop_shd.eprop_grads, eprop_kernel.bptt_grads and _fwd_bwd (the
  :357 site is `_TinyNet.eprop_grads`, a fixture class that never has delays); test T5 asserts all three raise and
  that the undelayed net still trains. (b) port_run.score computes R for all 4 seeds first and returns
  "RED: NOT RUN" unless R_all. (c) e2_run.load's dv is np.flatnonzero (ascending), so np.sort(dv) == dv: the
  harness asserts it, so scoring order equals the runner's accs_gpu order.
- Deviation from s2 text: the loader does NOT drop a `sigma` key. The export writes `net.config()`, which has none,
  and a b2-format config carrying `sigma` raises TypeError at EpropAudioNet(**cfg) (loud, not silent).

## A2 (2026-11-06 ~17:xx CT, D-353, before any E2-PORT data; framing only, no criterion changes)
Owner verbatim (relayed by the orchestrator): "SNDL engine is the entire project". Engine part (P4d): E2-PORT serves
the BRAIN's audio encoder -- the engine's ear (make_brain -> EpropAudioEncoder, SNN_EPROP_AUDIO_CKPT). Engine outcome:
the brain's audio percept (state()["audio_perception_acc"], the answer the brain acts on) moves from the h64 default
encoder to the h512 + learned-delay encoder; C measures exactly that, through the brain, on a throwaway home. D-287's
disclosure stands: "brain accuracy = encoder accuracy" -- no grown neuron, reservoir or readout of the engine is
credited by this row.

## A3 (2026-11-06, D-358, before any E2-PORT data; reference only, no criterion changes)
The default asset models/eprop_shd.pt (h128) was trained on tonic SHD train=True (eprop_shd.py:433), which includes
E2's dev speakers 10 and 11 (found by row D12, confirmed by the orchestrator). Corrections to A2: (i) the default ear
is h128, not h64; (ii) any dev number read through the default asset is REPORT-ONLY; (iii) the clean incumbent
reference for the ear-swap decision is A8-BASE (same seeds 6-9, clean dev). A6C-BASE and A8-BASE are ONE measurement
and are never counted or pooled as two. R, RED and C are unchanged (they read only the A8-XALL checkpoints and, in C,
BRAIN-SHD's weights-permuted red).

## A4 -- ear-swap decision (2026-11-06 20:01 CST, written at this clock time; D-382; before any R/RED/C/score data, after the export + the C3 probe)

D-382: the delayed path runs on the live tick only with a delayed asset loaded (C3 probe, #8868: 40 vs 0 calls), so it
is dormant by default (P3). The port promotes only if the ported ear REPLACES the default ear asset, decided here:
- **Candidate (pick rule, fixed in s3 C before any data):** out/ckpt_s7.pt ONLY ("the A8 dev value closest to the 4-seed
  mean, 62.95 vs 61.79"). No best-of over s6-s9 after scoring; s6, s8 and s9 run R/RED only.
- **Instrument (which run decides):** D-382 says "counted run C, harness adb428c8ee38". adb428c8ee38 is port_run.py, the
  dev scorer; s3 C (BRAIN-SHD) is an EQUIVALENCE check (brain answers == standalone answers), not a comparison. So the
  decision is made by port_run.score on E2's dev split (n 1787, ascending ids, batch 256, the device of R), and s3 C
  stays the charge proof at the swap.
- **Incumbent:** models/eprop_shd.pt (sha256 prefix 6b32f9eb38beeca3, the brain's default ear), loaded through the same
  EpropAudioEncoder.load, on the same 1787 dev recordings. This supersedes A3 (ii) (default-asset dev numbers
  REPORT-ONLY) for this ONE use. Direction, disclosed: the default was trained on dev speakers 10/11 (D-358), so its dev
  number is inflated, and beating it is a HARDER bar (conservative).
- **Control that is not the method (frame format):** the default ear was trained on tonic ToFrame(n_time_bins=100)
  frames (eprop_shd.py:462); E2's dev frames are shd_frames.stretch_frame. If these differ, the default could score low
  for a format reason and inflate the win. So the incumbent is scored TWICE: on the stretch dev frames, and on dev frames
  built with ToFrame(n_time_bins=100) semantics from the same recordings (shd_frames.read_recordings on the TRAIN file,
  never TEST). That builder is tonic's algorithm re-implemented in the harness, cited by version and line (tonic is not
  in the venv), and pinned by a byte-equality test on a known case before use. The count of byte-equal frames between
  the two builds is reported. **Incumbent number = max of the two.** If the ToFrame build cannot be made and pinned, the
  decision is VOID and nothing swaps.
- **Decision rule:** SWAP iff acc(ported s7, stretch dev) > max(incumbent formats) + 0.06 pp (one recording of 1787 =
  0.056 pp; strict by at least one recording). P1: one-shot fixed-count comparison on fixed checkpoints (P1 amendment
  item 3); no inference beyond these 1787 recordings is claimed.
- **Reported beside it, report-only:** ported s7 vs A8-BASE s7 (A3's clean reference); with the incumbent contaminated
  and A8-BASE clean, both appear and neither replaces the other.
- **Miss (null) disposition, fixed now:** no swap -> the port does NOT promote; branch claude/e2port-1106 is HELD, not
  merged (no dormant path lands on main, P3); the delay capability stays on claude/b2-delays-1106 for E2-P2
  (lanes\tickets\E2-P2-RSNN-ENCODER.md), which decides keep-or-delete under P8. Scale of the null: one checkpoint, one
  dev split, n 1787.
- **The swap commit (only on a SWAP), its own commit:** the asset (models/eprop_shd.pt := ckpt_s7.pt, gitignored; its
  location and copy step recorded); the sha256[:16] pins in instruments/memory_diagnostic.py:62 and
  instruments/rpe_charge.py:215 moved old 6b32f9eb38beeca3 -> new (same formula, sha256(file)[:16], verified at
  memory_diagnostic.py:183 / rpe_charge.py:281); those instruments' tests and self-checks re-run in that commit's full
  gate; a D-351 runtime probe AT THE SWAP SHA proving that make_brain's live tick runs the delayed forward with NO env
  override (default load). Also reported: audio_perception_acc on the brain's default pack models/shd_pack.npz for
  both ears (that pack's frame format is the open question above, so this is report-only). Code review by reviewer-4 and
  enforcer AGREE on that commit. The swap retires the D-358 contaminated default.

## A5 -- enforcer #8881 conditions on A4 (2026-11-06 20:19 CST, written at this clock time; D-384; before any score)

D-384 confirms: port_run.score (the dev scorer) is the ONE number that decides the swap; s3 C stays the charge proof.
- **C1, the swap rule, replacing A4's rule:** SWAP iff R_all PASS AND ckpt_s7's RED PASS on BOTH arms (D_in zeroed and
  D_in scrambled, each <= intact - 5.0 pp) AND acc(s7) > max(incumbent formats) + 0.06 pp. Otherwise no swap. A
  checkpoint whose delays are not shown to carry its accuracy never becomes the default ear.
- **C2, the frame-format pin comes from REAL tonic output:** pin_toframe.py runs tonic 1.6.0 itself (in
  D:\AI-project\spiking-neural-data-lake\.venv-nmnist; transforms.ToFrame over events built exactly as
  tonic.datasets.SHD.__getitem__ builds them, hsd.py:23-28) on every one of the 1787 dev recordings, from the TRAIN file.
  It compares bytes with toframe.py, records the frames' sha256, and has a planted one-bin shift that must compare
  unequal. The harness refuses (VOID, no swap) unless out/pin_toframe.json shows 1787/1787 byte-equal, the planted
  shift unequal, the same toframe.py sha and the same dev-ids sha. The re-implementation is never its own reference.
- **C3, what is already known (D-239):** s7's dev value 62.95 % (A8 logs) was known when A4 was written. For
  models/eprop_shd.pt, I searched the tickets tree (*.md/*.json/*.out/*.txt), the board messages and the project memory.
  NO E2-dev (n 1787) accuracy of it was found or read. One accuracy of it is on record: **73.14 % on the official SHD
  TEST split** (memory project-snn-013-eprop-merge-lane.md:42, the W3c build era). That is a different split, different
  frames and not dev, and it was known when A4 was written. The C3 probe (#8868) ran the default ear on 20 BRAIN-SHD
  probe-pack frames but recorded no hits (c3_probe.json has no accuracy field). D12's PREREG names the live ear
  report-only and reads no number of it. Limit: a read in a session's private transcript that never reached the board
  or tickets cannot be excluded by this search.
- **C4, words:** the two numbers carry OPPOSITE biases. s7's dev value is a best-epoch DEV selection (biased up,
  favours the swap). The incumbent was trained on dev speakers 10/11 (biased up, disfavours the swap). The net direction
  is unknown; A4's "harder bar" holds for the incumbent side only. On a swap the result says "the pre-registered swap rule
  fired on E2 dev (n 1787)", never "the ported ear is measured better". A8-BASE s7 stays report-only.
- **m, engine cost (descriptive, P4d):** beside the decision, the encode time per frame for both ears (h512 + delays
  vs h128): EpropAudioEncoder.encode on single frames, the same device, 1 warm-up then the median of 200 frames, the
  device named. Never a criterion.
