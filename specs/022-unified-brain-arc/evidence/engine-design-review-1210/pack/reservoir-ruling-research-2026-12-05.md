# Research round: what "the reservoir" means for G5 D1 and the posed-problem path (2026-12-05)

Asked by Luan (project chat): "Run a research and debate round using /webgrab and /agents-fleet". Topic is the
coordinator's reading: the two open points under the 2026-12-05 ruling (RULING-THE-RESERVOIR-1205.md, PR 21).
This file is research and a recommendation. The ruling stays Luan's. Nothing here builds or retires code.

## The two questions

1. May G5 Part D1 measure on a factory copy of the brain's reservoir (`make_reservoir(seed)`, own state, CARRY reset
   each episode)? AMD-1 (draft PR 25, 8092784) does exactly this and discloses three gaps: (a) text-code input, not the
   wake percept; (b) reset at each episode, while the live pool never resets; (c) a scratch instance, not the persisted
   one, and the live lake is never read.
2. Must the live posed-problem path read `brain.reservoir` itself? Today `readout/posed_problem.py::PosedActor` builds
   `g5_part_d_cells._Drive(seed, mode, problem)`, which builds its own pool via `pd_pool` (after AMD-1, a fresh
   `make_reservoir(seed)` per actor).

## Facts from the tree (read 2026-12-05, branch claude/project-thread-2qdymg)

- `g5_readout_cells.pd_pool`: carry mode returns `make_reservoir(seed)`; reset and neuter twins are `KernelLsmPool`
  built from that pool's draws. One path for fixtures, registered reads and the posed reader.
- `posed_problem.PosedActor.__init__`: `self.drive = cells._Drive(seed, mode, problem)`. No reference to
  `brain.reservoir`.
- SUPERSEDED by the debate (see below): `join_fed_unit` has no live caller on origin/main (f37dd1bf) or the branch, so no live path grows the pool yet. The divergence is future, not present.

## What the literature says (sources fetched with webgrab)

1. **One pool, many readouts is the founding design of reservoir computing.** Maass, Natschlager, Markram 2002
   (Neural Comput., PubMed 12433288): the model "does not require a task-dependent construction of neural circuits";
   readouts "extract in real time from the current state of such recurrent neural circuit information ... needed for
   diverse tasks". Per-task copies of the pool are not part of the method. Bereska and Gavves 2022 (arXiv 2206.13336)
   use the fixed shared reservoir for continual learning precisely because fixed recurrent weights "cannot be
   forgotten", with multiple competing heads. **Supports the ruling and question 2 (read the one pool).**
2. **Trained multi-task RNNs share one recurrent population and reuse its dynamics.** Yang et al. 2019 (Nat.
   Neurosci., PubMed 30643294): one network, 20 tasks, units cluster by process. Driscoll et al. 2024 (Nat. Neurosci.,
   PubMed 38982201): dynamical motifs (ring attractor etc.) "were reused across tasks", cluster lesions give modular
   deficits. Mante et al. 2013 (Nature, PubMed 24201281): the same PFC population does both contexts. **The brain
   analogue of "separate pool per posed problem" does not exist; shared substrate is the norm.**
3. **Reset between episodes is standard in models and wrong for the brain.** Reservoir practice discards an initial
   transient (washout) and, for many independent sequences, resets or washes out per sequence (Lukosevicius 2012, "A
   practical guide to applying echo state networks", initial-transient section; the PDF text did not extract through
   webgrab, so this is cited from the guide's known content, not quoted). Trial-based RNN models start each trial from
   a fixed state. Cortex does not: Arieli et al. 1996 (Science, PubMed 8791593) found evoked responses deterministic
   and the trial-to-trial variability "resulted from the dynamics of ongoing activity", predictable by "linear
   summation of the deterministic response and the preceding ongoing activity". **So a reset copy measures the
   deterministic part. It cannot measure what carried state does to a readout. Both are real quantities.**
4. **A reduced preparation answers a different question than the intact one.** In vitro vs in vivo: in vivo animals
   "drift across different brain states" that slices lack (Okamoto 2014, PMC10717955). BMI work separates offline
   decoding from closed-loop control (the closed-loop decoder adaptation line, e.g. Berkeley EECS-2013-229). The field
   does both, labels which one was measured, and does not let the reduced result stand in for the intact one.
   (Search only; no claim here is quoted beyond the snippet.)

## What this means for the two questions

- **Q1 (D1 on a factory copy): yes, as the registered measurement, with the license narrowed as AMD-1 already writes
  it.** It is the reservoir-computing control condition (fixed substrate, washout, independent episodes) and the
  in-vitro analogue: clean, repeatable, seed-isolated, and it keeps D.1's isolation (no live lake reads, P4b safe). It
  answers "does this readout work on the brain's reservoir as the brain builds it". It does not answer "on the brain's
  reservoir as it is now" once growth has happened (gap c widens with every grown unit), nor what carried state does
  (gap b, Arieli). Those are later measurements, not reasons to block D1.
- SUPERSEDED in part by the debate: read THE reservoir via a fork, never drive the live instance. Original text: **Q2 (live posed path reads brain.reservoir): yes, as its own build row.** P4 (one brain, no replication) and the
  ruling already imply it, and the literature's design is one pool, many heads. A per-actor `make_reservoir(seed)` is a
  second instance of the brain's pool: the same draws, but none of the growth and none of the ongoing state. That is
  P3-shaped (looks live, reads a substrate the brain never runs).

## Debate round (agent-fleet board, sndl board, plan #9; reviews #10 and #11)

Two reviewers, judged blind, each posted a cited `challenge`.

- **RES-VERIFIER (#10, code re-derivation).** Claims 1, 2, 4 and 5 HOLD on branch 2qdymg (453 commits past main's
  c4c10b28). Claim 3 is only PARTLY true. `Brain.reservoir` exists only on the branch: it is built at brain.py:791 and
  driven by `_wake_tick` -> `_drive_reservoir`. `join_fed_unit` has **no live caller** (EXEMPT in dormancy_gate:136,
  awaiting owner task T117a). **So "the factory copy diverges from the grown live pool" is a future fact, not a present
  one.** The live pool never resets, and it persists through `_flush_reservoir` / `_restore_reservoir`.
  `restore_reservoir(reservoir_carrier(live, seed, ticks), seed)` is a pure in-memory fork: it writes nothing to the lake.
- **RES-SKEPTIC (#11, adversarial plus a probe on a scratch copy of branch source, no Brain built).** Ran
  `make_reservoir(0)` with 10 wake percepts, then one posed read the way `PosedActor._effect` does it
  (`reset_carriers` + `pool_features`):
  - The posed features match a fresh factory copy bit for bit. **But the read permanently changes the live pool's
    state**: the wake trajectory diverges from a twin that never saw the read, and `_flush_reservoir` would persist it.
  - Carried state matters. A read without the reset differs from a reset read by L1 = 15 over 256 units, so the Arieli
    effect is real here.
  - Maass 2002 is many readouts on ONE input stream. Posed problems push their own input, so they take turns on the
    pool rather than reading it in parallel. The plan over-read the citation for Q2.

**Board state:** RES-LEAD answered both (#12, #13) accepting them. Both challenges are still OPEN on the board (only a challenger resolves), and the revised Q2 below has not been reviewed.

**Corrections the lead verified after the debate (git grep on origin/main f37dd1bf):**
- The verifier was wrong that `Brain.reservoir` is branch-only. On origin/main, `make_reservoir` is at brain.py:123, `restore_reservoir` at :170, `self.reservoir = make_reservoir(self._seed)` at :791, and the tick drive at :2810. (The local `main` checkout is behind origin.) What is true on both is that `join_fed_unit` has no live caller, so growth is not wired.
- The skeptic's probe is ONE seed (0) and ONE episode, not rerun by the lead. Treat L1 = 15 as an existence hint, not a measurement. The script is copied to research/reservoir-ruling-probe-2026-12-05.py.
- The two fork routes are not equivalent. `restore_reservoir` (brain.py:170) calls `make_reservoir(seed)` and REFUSES any record bound to other parameters, so it breaks the day growth lands. `copy.deepcopy` (the idiom at posed_problem.py `snapshot`/`rollback`) preserves every parameter, grown or not. The fork must be the deepcopy. Caveat from #10: `fingerprint()` refuses while a delay ring holds an in-flight bundle, so the equality assert must run at a quiescent tick.
- Replay is unexamined. `PosedActor` is constructed inside `Brain._g9_replay_event` (brain.py:5767, :5794, :5883). A reset fork reproduces the factory copy bit for bit (probe), so replay stays deterministic. A CARRIED-state fork depends on the live state at event time, which would have to be recorded for replay. This gates the carried-vs-reset choice.

## Recommendation for Luan to rule on

**Q1 (D1 on a factory copy): YES, with three amendments to AMD-1.**
1. Sunset clause: the D1 license holds only while the live pool's parameters equal `make_reservoir(seed)`'s (today
   they must: `restore_reservoir` refuses any other parameters). It is re-read the day growth into the pool (T117a)
   lands.
2. Name the claim exactly: "readouts on pools from the brain's reservoir factory at registered seeds 11410-11425". No
   live brain runs on those seeds.
3. Bind the seed: the posed factory's seed is caller-supplied and only type-checked (posed_problem.py:306). Disclose
   that, or bind it.

**Q2 (live posed path): YES to reading THE reservoir, NO to driving the live instance. Share the structure, fork the
state.** The build row becomes: each posed episode runs on a fork of `brain.reservoir`, made by `copy.deepcopy(brain.reservoir)` (not `restore_reservoir`, which re-runs the factory and refuses grown
parameters). The row asserts that the fork's `params_fingerprint` equals the live pool's, and that the live
pool's state and the lake are unchanged after the episode (red: drive the live instance and watch it diverge, as
probed). This satisfies P4: no second factory call per actor, so the structure and any future growth come from the one
pool. It satisfies P4b: no posed state is persisted. It keeps the wake trajectory intact.

**New open question raised by the debate (measure, do not assume):** posed reads reset carriers at
posed_problem.py:637. A fork CAN keep the live ongoing state instead. Whether it should (carried vs reset on the fork)
is a measured comparison that gates the Q2 row, together with replay determinism (a carried fork needs the event-time state recorded). It is not settled here. The fork's seed is `Brain._seed` (it is the live pool), which also retires the unbound caller seed for this path.


## Owner ruling, 2026-12-05 04:56Z

Luan, in the research thread: "I approve all 3 as recommended". Read as (the coordinator's reading matches): (1) D1 measures on factory copies, with AMD-1's three conditions (sunset at T117a, exact claim name, seed bound or disclosed); (2) posed problems run on a per-episode `copy.deepcopy(brain.reservoir)` with the live pool and the lake unchanged; (3) keep-state versus reset on that copy is measured (with replay determinism) before the F32 build. Routed by the coordinator to the G5 instrument thread (PR 25) and the steps 6-8 thread (F32).

