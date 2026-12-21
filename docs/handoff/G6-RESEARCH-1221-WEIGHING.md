# G6: weighing the 2026-12-21 research suggestions (SRC arm + three sleep controls)

Source: /mnt/project-files/research-1221/SUMMARY-1221.md and G2-G6-G9-state-sleep-e2e.md (B4, T1, T2), a
lookup with sources, not Luan's words. Weighed by the G6 harness owner against the prereg
(g6-sleep-durable-memory.md) and amendments A-K. Nothing built from this note yet.

## Where these would land

Both suggestions target part (e), the staged sleep bout. (e) is NOT a separate G6 campaign: D1 (resolved) made
it R3's ONE campaign (`instruments/sleep_plasticity_ab.py`, family F5, R3's 16xxx seed block), with G6 owning
only the runner (`engine/staged_sleep_bout.py`), the participation census and the fabrication guard. The
2026-10-15 amendment says (e)/F5 is POST-DATA (A2(e)): F5 records already exist. So nothing here can join a
frozen confirmatory read; any addition is a new dated registration on fresh, board-claimed seeds.

## 1. Sleep Replay Consolidation (SRC) as an `nrem` challenger arm: NOT NOW

- It is a new learning rule (Hebbian increase/decrease on weights during sleep). Under P2 and the
  gradient-claim gate it is a challenger to the learner's own rule, with its own registration and both
  reviewers, not an arm added to F5.
- Its published hyperparameters (inc/dec, step count) were tuned by a genetic algorithm on validation data.
  Any port would need its own pre-data tuning protocol; copying the published numbers is fitting to someone
  else's task.
- The sources measure harm where data is plentiful (sleep alone cost 10-15% above about 10% of the data, and
  a fine-tune epoch was needed). CORRECTED (reviewer A, 2026-12-21): this bullet said the ring holds the
  brain's full interaction history, "the plentiful case". Wrong: the ring is the LAST 64 interactions
  (`_REPLAY_CAP`), the scarce regime where the sources say SRC helps most. "Not now" still stands on the
  other reasons; revisit trigger now also includes the outcome of the replay-ring row
  (docs/handoff/G6-REPLAY-RING-BOUND-ROW-1221.md).
- Owner ruling 2026-10-13 retired automatic replay/deposit; SRC could only ever be a registered arm.
- Revisit when: a P2 challenger slot for sleep rules is opened, with a pre-data tuning protocol on dev seeds.

## 2. The three controls (Golden 2022): two hold up, one already exists

- (a) Sleep on a NAIVE brain (no teaching before the bout). HOLDS UP. It is the positive-control floor for
  any sleep benefit (a benefit must need learned weights), and it is cheap. Note: with the real ring, a
  naive brain has an empty ring, so nrem starves by construction; the control is meaningful only for the
  synthetic stages (rem, and (b) below). It must be registered as a starvation-aware arm, not as "no gain".
- (b) Rate-matched synthetic drive against uniform-noise drive. HOLDS UP as a stage, `noise`: forward only
  plus the learner's own label-free `relax`, exactly rem's unit, but the code is a marginal-preserving
  surrogate (each element drawn from that element's values across the eligible ring) or, for the uniform
  twin, uniform over each element's ring range. It must pass the fabrication guard (synthetic, no label,
  no reward, never a lake event), like rem. It changes `engine/staged_sleep_bout.py`, which the persistent
  brain path also runs (`Brain._r2_run_bout`), so the new stage name must be refused on the persistent path
  until R2's carriers cover it.
- (c) Interleaved-real-episodes upper bound. ALREADY EXISTS: `nrem`/`flat` replay the learner's own stored
  ring with recorded labels, which is real stored episodes at equal presentations. Nothing to build; the
  registration should name FLAT as that bound, scoped (reviewer A) as the interleaved bound over the last
  64 interactions only.

## 3. GEM retention matrix (T2) for G6(d): a reporting addition, deferred

G6(d) reads retention on its registered old tasks; the full last row R(T, .) with BWT is a reporting
addition that belongs with G9's matrix (one helper for both). Not built here to avoid a second copy.

## Recommendation

Build (a) and (b) as R3-campaign arms under a dated registration on fresh seeds, exploratory until both
reviewers confirm the registration; runner change for (b) with its reds (guard refuses a labelled noise item;
persistent path refuses the stage). Owner of the registration: R3's campaign (sleep_plasticity_ab). The G6
thread can build both the runner stage and the arms on PR 116's line if routed here.

## Built (2026-12-21, exploratory, routed by the coordinator; reviewers' verdict to fold)

- Runner: `noise` (rate-matched marginal surrogate of the eligible ring; starves on an empty ring) and
  `noise_uniform` (each element uniform on [0, 1); needs no ring) in `engine/staged_sleep_bout.py`: rem's unit
  (forward only + `relax`), fabrication-guarded, runner RNG only. The persistent plan (`staged-bout.v1`) carries
  them, and R2's redo reproduces them exactly after a crash (pool red in test_r2_sleep_bout.py), so the
  "refuse on the persistent path" line above is replaced by "carried and redo-exact".
- Campaign: family `F5X` in `instruments/sleep_plasticity_ab.py`, NOT part of F5's post-data registration (no
  verdict table, no confirmatory set; `check_set` refuses anything but dev): STAGED-NOISE and STAGED-NOISE-U
  (rem's 64 presentations replaced by the drive), NAIVE-NOISE-U (nothing taught, 320 uniform-drive
  presentations) and NAIVE-NONE. Read beside F5's dev STAGED / FLAT / NONE. Reds: guard refuses a labelled
  drive item; noise starves on an empty ring; the naive arm teaches nothing.

### Reviewer B's folds (2026-12-21)

- Recorded deviation: Golden 2022 drove sleep with Poisson noise at each neuron's awake rate; here the drive
  is a stimulus code read through the rank-order encoder, so `noise_uniform` is iid uniform per element (a
  random spike order), not rate-matched Poisson. Also in the runner's docstring.
- One-way door red: a build without the drive names refuses a lake plan carrying them (by name).
- F5X records carry `f5.runner_profile` (always `staged-bout.v1`; red on config + the naive-arm pool run).

### Reviewer A's verdict (2026-12-21, at 8d09fc487)

CONFIRM, with the SRC-bullet correction above. Noise controls CONFIRMED as exploratory, on conditions now
built or written: `noise` is labelled a ring-marginal surrogate (each element drawn independently from at most
64 ring entries; neither rates nor spike orders matched); F5X conclusions are scoped to a 64-entry ring; the
drive stages share rem_v2's LIFECYCLE (`NEW_PLANS_REFUSED`: if not adopted, new plans refused, held plans still
redo; throwaway homes only).
