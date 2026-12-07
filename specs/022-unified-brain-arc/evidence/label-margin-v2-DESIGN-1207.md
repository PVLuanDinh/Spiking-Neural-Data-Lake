# label_margin_v2: a posed-reader rule that reaches a band-feasible separator (DESIGN r0, 2026-12-07)

Owner: G3 thread (PR 23). A+B ruled the row at 16:47Z, as relayed. PR 57's record gets a dated pointer here.
This draft is design only: no build, and no seed is claimed.

## 1. Why

On dev seed 0's staged state (PR 58 02f46ea5, "oak fox" admitted), the exact certificate reads
SEPARABLE_IN_CONE with margin 0.37719. The band-clipped separator gives 8/8 on the real held read. Even so,
label_margin_v1 and the centred thin step both fail by epoch 400 (4-7/8). Diagnosis
(`label-margin-v2-diag/README.md`):
- no band weight ever opposes the separator's sign;
- v1 drifts away from the separator (cosine 0.44 -> 0.38);
- centred closes in (cosine 0.81) but stalls at distance ~20 while the same 4 taught items keep firing the gate.

The cause is the step, not the band.

## 2. The rule (new marker `reader_teach: "label_margin_v2"`)

On every teach event of a v2-marked reader:
1. Read the drives `z_k = learner._drive(n_k, code)`. The out term is excluded, as in v1.
2. Let `y` be the taught label and `r = argmax_{k != y} z_k` be the strongest wrong label, with ties going to
   the lowest index. Compute `lead = z_y - z_r`.
3. If `lead >= D1`, do nothing. D1 is the bind-time constant `reader_d1` and does not change.
4. Otherwise, step two-sided with the same deposit body: `_deposit(y, code, +s_t)` and then
   `_deposit(r, code, -s_t)`. Each deposit is `lr x s_t x eligibility(code)`, i.e. pre-activity x step. The
   wrong case is the same as the thin case: r is the answer whenever the answer is wrong.
5. Projection: the existing ratchet clip (band ratchet_v1, w_max 4.0) runs at the end of each `_deposit`, as
   built. A v2 bind requires the band: a v2 bind without `reader_band` is refused.
6. Step schedule, picked now, before data: **B's form, `s_t = 1 / sqrt(1 + t / t0)`, with t0 = 256**. `t` is
   this reader's own count of v2 steps (step 4 events) taken before this one.
   - Why B's form: the first step equals v1's step (`s_1 = 1`), so D1 keeps its meaning as one step's drive
     change.
   - Why t0 = 256: dev-informed by the diagnosis, which saw about 4 gated steps per epoch, so t0 is about 64
     epochs. At 1,500 steps, s is about 0.38.
   - A's form, `0.05 / sqrt(t)` in absolute lr terms, gives a relative step of 0.0215 at t = 1,500, about 18x
     smaller. Not picked.
7. The counter `t` is carrier state. It is saved in the actor snapshot/state_dict and restored on rollback and
   load. Replay recomputes it from the events. It is deterministic: no RNG, and ties are fixed.

These stay as they are: T, w_max 4.0, and the per-problem teach cap. If the cap runs out, that is a cost
finding; the cap is never raised. The out term, the reward path (v2 takes none, like v1) and the freeze are
also unchanged.

## 3. Doors

- `READER_TEACH_V2 = "label_margin_v2"` joins READER_TEACH_GATED. Its bind needs `m_r` = D1, `teach_cap` (the
  registered one) and `reader_band`.
- One-way door: an older build refuses the marker by factory field set (red). Under this build, v1 binds and
  their replay are byte-unchanged (red: v1 golden rows).
- Live: dormant, like v1. READER_RULE_DORMANT covers v2. READER_BAND_LIVE is judged first.
- Pin: `_reader_label_1a` is not on PR 59's 20 pinned read-path functions, and `_effect_read_teach`'s source
  does not change. Q3 below asks A+B to confirm this. If a pinned function has to change, R-B and R-C are re-run
  with a pin bump on PR 59.

## 4. Reds (own commit, before the build)

1. A v2 bind without the band is refused, and a v2 bind without the teach cap is refused.
2. Thin and wrong steps touch exactly two rows, y with +s_t and r with -s_t. Every other row is byte-equal.
   Steps with lead >= D1 touch nothing.
3. `s_t` follows the schedule exactly (t = 0, 1, 255, 256, 1,023), and `t` counts only gated steps.
4. `t` survives snapshot -> rollback and state_dict -> load. A replayed v2 run is byte-equal to the live run
   (fresh process).
5. v1 unchanged: a v1 run's weights are byte-equal before and after this build (golden).
6. An older build refuses the v2 marker by factory field set.
7. A v2 marker on the live home is refused by READER_RULE_DORMANT.
8. Tie rule: when two wrong labels have equal drive, the lowest index is depressed.

## 5. Dev gates (before any seed; report-only; all on exposed or spent seeds)

- G1: dev seed 0's staged state (as in the diagnosis), v2 from epoch 51 to 400 under the band and the
  registered cap. The gate is SOLVED-HELD: all 8 right and floored by 360, held to 400. The diagnosis columns
  (stuck, distance, cosine, items stepped) are reported per epoch.
- G2: the Stage B twin (L1) and L3 under v2 on spent dev seeds 50182-50189. Expected: SOLVED-HELD and PATH
  SHOWN-HELD as under v1. The twin floor epoch is reported beside v1's 202-267 (stage B) and 196-240 (stage A).
- G3: xor (L2) under v2. Expected: still not solved, bounded at the band, stopped by the teach cap at 1,600
  with exactly one POSED_TEACH_CAP.
- If G1 fails: report with the diagnosis. No fourth rule without a reviewers' round; per A, that choice then goes
  to Luan.

## 6. Then

The rule row gets its own intents and a fresh-seed run, like stage B. Only after that comes the unit-source GO
on 50190-50197 under the v2 marker, for all three arms.

## 7. Scale line

For margin eps, a hinge subgradient method needs about (R / eps)^2 steps. Here R^2 = |phi|^2 x lr scale, so
smaller margins cost quadratically more teaching. The decaying step makes the step size depend on how long the
reader has been taught: a reader that has taken many steps learns new items more slowly. Both are reported. The
t counter grows by one per gated step, with no growth in memory beyond one int per reader.

## 8. Questions for A+B

- Q1: Is t0 = 256 with t counted in gated steps right? The alternative is t counted in teach events.
- Q2: v2 deposits through `_deposit` directly, not through `learner.interact`. That skips `_remember`, the
  learner's replay-buffer record, as the centred candidate did. The alternative is to remember the teach once,
  as v1's interact does. Which?
- Q3: Confirm the pin reading in sec 3.
- Q4: G1's horizon is 51-400 from the staged epoch 50, with the registered cap counted from the bind. Is that
  OK, or should it be 400 fresh epochs from the stage?

## 9. r1 (A and B confirmed r0 for dev gates, 17:20Z, relayed; folds, pre-data)

- **Minimality (B).** G1 reads three variants, report-only, in this order:
  (a) DECAY ONLY: v1's steps scaled by s_t (thin: +s_t on the target; wrong: +s_t target, -s_t answer);
  (b) RUNNER-UP ONLY: the two-sided step of sec 2, with a fixed step s = 1;
  (c) BOTH: sec 2 as written.
  v2 is the first variant that passes G1, then G2, then G3, in that order. If none passes, report and stop.
  Disclosed: dev-informed.
- **t0 (A).** t0 = 256 is labelled dev-informed. Report-only sensitivity runs G1 at t0 = 64 and t0 = 1,024 for
  the picked variant, if it decays. If G1's verdict flips, the reading says "t0-dependent", and t0 is NOT
  re-chosen.
- **Q1.** t counts gated steps, per reader (per problem). Red: a restart mid-teach restores t exactly, and the
  next step's size is byte-equal to the no-restart run.
- **Q2.** v2 does exactly what v1 does on `_remember`. v1 calls `learner.interact(features, label, _key,
  _event_id)` only when the gate fires, and interact calls `_remember(stimulus, feedback, key, event_id)` once
  (interaction_learning.py `interact`, `if _record: self._remember(...)`). So v2 calls `_remember` once per
  gated step with the same arguments. The centred candidate skipped this, which was a deviation. Red: v1 and v2
  write byte-identical remembered rows on the same inputs.
- **Q3.** The pin list is PR 59's `_reach_path()` at d1e38be6. It holds 20 functions: grown_code `_psp`,
  `_drive`, `latency`, `segment_psp` and `GrownReturnPort.context`; posed_problem `PosedActor._turn_features`,
  `read_held`, `held_output`, `_effect`, `_effect_read_teach`, `grown_drives` and `OwnedPartDReader.lines`;
  g5_readout_cells `pool_features`; recurrent_pool `KernelLsmPool.percept_fed`; interaction_learning
  `SpikingInteractionLearner.encode`, `_drive` and `respond`; and Brain `_g9_held`, `held_output_record` and
  `_g9_composite_probe`. `_reader_label_1a` is not on the list. Red (once PR 59 is merged into PR 23):
  reach_path_digest() == REACH_PATH_PIN on the v2 build, and enable_reach_filter accepts.
- **Q4.** G1 runs on the staged state over epochs 51-400 (the real budget). Also report-only: a FRESH reader
  with both units present, taught over epochs 0-400.
- **Order.** The variants run as dev patches first: G1 for (a), (b), (c), then G2 and G3 for the first variant
  that passes G1. The picked variant is then built under the v2 marker, with the reds in their own commit
  first. G1-G3 are re-run on the build to confirm byte-equality with the dev patch.
