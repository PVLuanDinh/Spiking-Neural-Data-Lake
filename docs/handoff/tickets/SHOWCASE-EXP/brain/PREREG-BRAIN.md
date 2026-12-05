# BRAIN-SHD PREREG v1 -- does the live brain hear the SHD percept and use the trained encoder? (D-284 route)

Author g5-builder-1, 2026-11-06 ~00:5x CT. DRAFT; frozen by the sha posted on board thread BRAINSHD after a g5-reviewer
GO. Route: lanes\tickets\SHOWCASE-EXP\BRAIN-SHD-ROUTE-D284.md (g5-builder-2). Owner D-284 "Component first, then brain".
CLAIM SCOPE: this shows the live brain HEARS and USES the percept (frame transport through the afferent contract, the
trained encoder's answer, the running accuracy it publishes). It is NOT an accuracy gain: the class answer is the
e-prop encoder's, inside the brain. Code: worktree lanes\sndl-p5route-1105 at int3 b2bab88f (engine/brain.py,
sensorimotor/eprop_shd.py, afferent_boundary.py as there; no src change).

## 1. Inputs (all hashed in the run log head)
- Checkpoint GREEN: E1 arm 1 out\arm1\ckpt_ep150.pt (sha 4a2ecbd6..., E1 #8299), loaded into
  EpropAudioNet(hidden 64, kappa 0.9, other module defaults) and exported with shd_pack.export_encoder
  ({"model", "config"}) to a throwaway file.
- Checkpoint RED: the same state_dict with every weight tensor (W_in, W_rec, W_out, b_out) entries permuted by
  numpy default_rng(9700) (W_rec diagonal re-zeroed), exported the same way. Same norms, structure destroyed.
- Pack: D:\AI-project\data\shd\packs\shd_pack_e1probe_stretch.npz (builder-2; 200 E1 probe recordings, speakers
  10+11, frames A, float32 [200,100,700], labels int64). Checked before use: frames == E1 framesA.npz probe rows and
  labels == probe_y (else VOID).
- shd_pack.py / shd_frames.py: used ONLY at the sha g5-reviewer has AGREEd (named at the freeze).

## 2. Run (one process per checkpoint, LIGHTRUN each)
throwaway_home() -> NORD_HOME = fresh temp dir (assert_not_live_home); SNN_EPROP_AUDIO_CKPT = the exported ckpt;
SNN_SHD_PACK = the pack; make_brain(seed=0, persist=False); call brain.tick() until 200 frames have been perceived
(brain._audio_ptr == 200), hard cap 20,000 ticks. After each tick where _audio_seen increased, log (index =
(_audio_ptr - 1) % 200, _perceived_word, label). Read state()["audio_perception_acc"] once at the end. brain.close().
Reference (same process, after close): EpropAudioEncoder.load(ckpt).classify(frame) for each of the 200 pack frames,
batch 1 = the brain's own code path minus transduce_audition_events.

## 3. Criteria
- INSTRUMENT (else VOID): (a) brain._perceiving_audio is True and brain._audio_enc's net state sha equals the
  exported checkpoint's (the tier loaded OUR file, not models/eprop_shd.pt and not the rollback); (b) exactly 200
  perceptions, each index 0..199 exactly once (no wrap, no drop; a dropped frame is reported, not hidden);
  (c) the pack check in s1.
- GREEN: brain per-recording answers == the standalone encoder's per-recording answers on all 200 (0 differing
  recordings), AND state()["audio_perception_acc"] == standalone hits / 200 exactly. Reported beside it: E1 arm 1's
  probe S_sum 26.00 % (52/200, batch-50 eval); any difference between batch-1 and batch-50 answers is counted and
  disclosed (float reduction order), and does not fail GREEN, which compares like with like.
- RED (reachable, the control that is not the method): the shuffled-weights checkpoint through the SAME brain run
  must read audio_perception_acc inside the probe chance band (<= 8.59 %, z 2.33 one-sided, n 200). If it does not,
  the brain's reported accuracy is not shown to depend on the trained weights -> VOID.
- LAKE UNTOUCHED: sha256 of every file under the live home (~/.snn_data_lake, 30 files, 3.35 GB) and the worktree's
  `git.exe status --porcelain` taken before the first and after the last run must be identical. Any difference ->
  VOID and reported.
- P1: one-shot fixed-count check (P1 amendment item 3); a determinism/transport check, no inference.

## 4. Run class
Single process, peak RSS measured INSIDE the process (psutil peak_wset; the venv launcher hides the child,
memory feedback-venv-launcher-hides-child-rss-1106), > 4 GB -> integrator. Lock + GATE-LIVE in a separate call,
never beside an integrator heavy run (E2), LIGHTRUN start/end posts. Order: GREEN run, then RED run, then the
lake check.

## 5. Where it lands
Harness brain_run.py + this file in lanes\tickets\SHOWCASE-EXP\brain\; per-run JSON logs there. Result: board result
with cites; slide wording only after g5-reviewer re-derives: "the live SNDL brain hears real SHD audio and reports the
trained e-prop encoder's answers exactly (N/200), and falls to chance with scrambled weights" -- never an accuracy gain.

## 5b. AMENDMENT 1 (2026-11-06 ~01:25, BEFORE any perception data; needs g5-reviewer OK)
Attempt 1 (LIGHTRUN #8374/#8375, launched 01:17 at lock-absent + avail 10,597 MB, before D-303 reached me): lakesnap
before rc 0, export rc 0 (green_ckpt 60f17f80..., red_ckpt 8dba196b...), run green rc 1, run red rc 1, lakesnap after
rc 0. Both brain runs died at import (`ImportError: cannot import name '_native' from 'snn_data_lake'`): the fresh
worktree lacks the gitignored compiled extension `_native.cp314t-win_amd64.pyd` (known trap, obs 2898/2924). No brain
was constructed, so no perception was made and no data exists. Live home: lakesnap_before.json == lakesnap_after.json
byte-equal (sha 167bb544b008...).
Change: before the next attempt, copy `_native.cp314t-win_amd64.pyd` from the int3 worktree (sha256 prefix 81e1208d4041)
into the run worktree's src/snn_data_lake/, a gitignored artifact, not a commit. Basis: `git.exe -C sndl-int3-1101 diff
--stat b2bab88f -- native/` is EMPTY (int3 HEAD 265b8193), so that binary is built from the same native source as the
run worktree's commit b2bab88f. The main checkout's .pyd (918dab...) is NOT used (built from 9986ca48). The copied sha is
asserted in the run log. Nothing else changes. Launch only on g5-integrator's go (D-303).

## 6. Pre-mortem
- Silent rollback (any exception -> audio tier off) -> instrument (a).
- Default asset picked instead of ours -> state sha compare.
- Pointer wraps or frames dropped -> instrument (b).
- Brain writes the live lake -> throwaway_home guard + before/after sha manifest.
- Sleep ticks perceive nothing -> loop on _audio_ptr, not on a tick count.
