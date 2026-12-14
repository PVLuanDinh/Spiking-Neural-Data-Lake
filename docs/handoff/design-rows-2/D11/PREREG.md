# D11-RECFLAG PREREG v1: one recording flag on KernelState, read by every kernel recorder (D-352)

Author: row-author subagent for g5-builder-1 (kernel group), 2026-11-06. Phase 1 only: no code was written and no python
was run to make this file. Every fact below is a static read of worktree `D:\AI-project\lanes\b1-d11-recflag-1106`
(branch claude/b1-d11-recflag-1106, HEAD int3 2f5a9c22, `status --porcelain` empty when read), plus one node call
(`graph-exists.js`).
STATUS: DRAFT for g5-reviewer GO and g5-reviewer-2 enforcer AGREE. Frozen by its sha256 before any D11 data (D-239):
the golden capture in section 4 is data, so it waits for the freeze too.
Pattern source: BrainCog `BaseModule.set_requires_fp`, one module-wide switch that decides whether nodes keep per-step
state (DESIGN-STUDY-REPORT.md, Instruments; braincog-study.md item 8).

## E. Engine part served (D-353, binding)
- **Part:** the engine's tick, `reservoir/kernel_tick.py::KernelTick.tick` over `reservoir/kernel_state.py::KernelState`.
  This tick runs the liquid reservoir `KernelLsmPool`. On the live engine it is reached through
  `engine/brain.py::_g9_stage_registry` / `_g9_replay_event` -> `readout/posed_problem.py::PosedActor` ->
  `OwnedPartDReader.drive` (`instruments/g5_part_d_cells._Drive`) -> `KernelLsmPool` -> `KernelTick`. That chain is
  the P4d path where the reservoir's e-prop readout returns to the brain.
- **What this row does to the engine's outcome: nothing, by design. Saying so plainly is the claim.** D11 is an
  instrument. Its success criterion is that the engine's tick output is byte-identical with the flag off and with it
  on, and byte-identical to int3 2f5a9c22. If D11 moved any engine outcome, that would be its red, not its win.
- **What it changes in the engine, and how that is measured:**
  1. The engine's own tick gets one hook that a measurement can read. That is the actual posed-problem pool's
     KernelState, not a bench kernel. Measured by the P3 engine arm (section 5, arm B): `KernelTick.tick` calls are
     counted on the posed-problem path in a throwaway home.
  2. The later kernel rows owe byte-identity and parity reds on this tick: D1 (a tick trace byte-identical to a
     lake rebuild), D4 (an LIF plug-in byte-identical to `_propagate`), D6 (parity), D5 and P5ROUTE v2. Each of them
     reads its trace through this flag instead of adding its own hook. Measured by the call-site scan (test T9): the
     observer call-site count stays exactly 2 across the stack. A rise is red at the later row's own gate.
  3. The cost with the flag off, on the engine tick, is reported without a bar. See section 4 R5 for why there is no
     bar.
- **Disclosure against the D-353 bar ("a row that only improves an isolated benchmark does not qualify"):** D11
  changes no engine outcome. It qualifies only as the engine tick's measuring instrument, serving the five kernel
  rows stacked after it. If the coordinator rules that this is not enough, D11 should be **dropped, not weakened**
  (open question Q1).

## 0. Raising-ambition self-apply (SNDL hook)
- **Axis:** SCOPE, meaning how many paths that record kernel activity end up behind the one flag.
- **Ladder:**
  1. Add `KernelState.observer` plus a call in `KernelTick.tick` and keep the pool's own hook. This is additive and
     P2 forbids it outright, so it is listed only to rule it out.
  2. **PICKED: MERGE.** The one existing recording hook, `ReservoirPool.observer`, moves its read site onto
     KernelState and its call site into `KernelTick.tick`. The pool keeps only a carrier with its public
     `(pool, activity)` signature unchanged, so every current consumer works untouched. Exactly one mechanism
     survives.
  3. Rung above: also route the direct-tick instruments (`instruments/episode_driver.py::run_trial`,
     `instruments/prior_drift_harness.py` `kt.tick(ext)` loops) through the flag, plus a full per-tick membrane
     recorder (`v`, `thr`, `refrac`), BrainCog's whole `mem` list.
- **Why rung 3 is out:**
  - P2's merge guard ("count the survivors"): those instruments read `KernelTick.tick`'s RETURN VALUE. That value
    is the tick's API and every caller keeps it, including `KernelLsmPool.step`. Routing them through an observer
    leaves two reachable ways to get one train, which adds a path instead of reducing.
  - P3 shape 4 (write-only consumer): a membrane recorder that no instrument reads would be dormant on arrival.
  - Rung 3 waits for a consumer that needs per-tick membranes, for example D4's wrong-reset replay red.
- **Range consulted:** BrainCog `set_requires_fp`, SNDL's own `home.set_append_observer` (one guarded, process-wide
  observer, restored on exit), and the replay gate's rule that a snapshot holds state, not attachments.
- **Outside judge:** golden hashes captured on the UNCHANGED int3 2f5a9c22 tree before the first edit (section 4,
  R3), the reviewer's GO, and the enforcer's AGREE.

## 1. Claim and exactly what changes
**CLAIM.** After D11:
- every recording of kernel activity goes through one switch, `KernelState.observer`. None means recording is OFF;
  a callable means ON.
- it is read in one place on the tick (`KernelTick.tick`), plus one red-only twin that re-implements the tick.
- flag OFF records nothing.
- every engine and instrument output is byte-identical to int3 2f5a9c22, with the flag both off and on.

**Touch points (int3 2f5a9c22 line numbers; diff kept minimal and local):**

| File:line | Change |
|---|---|
| `reservoir/kernel_state.py:80-100` (`KernelState.__init__`) | After `self._np = np` (`:100`), one attribute: `self.observer = None`, with a docstring line: not a FIELD and never persisted. `FIELDS` (`:56-62`), `to_blob` (`:108-118`), `from_blob` (`:125-148`) and `_FRAME` (`:51`) are untouched, so the `kernel_state.v1` frame stays byte-identical. A rebuilt state (`from_blob`) starts with the flag OFF. |
| `reservoir/kernel_tick.py:306-307` (`KernelTick.tick` tail) | Between `self.tick_index += 1` and `return fired`: `obs = self.state.observer` / `if obs is not None: obs(self, fired)`. This is the ONLY kernel_tick.py change. `_propagate`, `_route`, `_deliver_and_rotate`, `compile_bundles`, `Synapses` and `__init__` are untouched. |
| `reservoir/recurrent_pool.py:404` (`ReservoirPool.__init__`) | `self.observer = None` stays textually. It now goes through the subclass property below. |
| `reservoir/recurrent_pool.py:474-477` (`ReservoirPool._tick`) | **RETIRED call site:** the `if self.observer is not None: self.observer(self, activity)` pair is deleted. `_tick` becomes `return self.step(u)`. |
| `reservoir/recurrent_pool.py:595-601`, `:624-637` (`KernelLsmPool.__init__`, `_start`) | `_observer = None` is set before `super().__init__`. `_start` installs `state.observer = self._adapter if self._observer is not None else None` on every rebuilt KernelState, so the flag survives `reset_carriers`, in the same way `_signs` already does at `:627-628`. |
| new, beside `:655-680` (the carriers' properties) | `observer` property: the getter returns the user callback and the setter stores it and re-installs it on the live state if one exists. `_adapter(kt, fired)` builds the float64 activity mask exactly as `step` does (`:690-693`), sets `self._s` to it (see pre-mortem M2), then calls `self._observer(self, activity)`. The public signature `(pool, float64 activity)` is unchanged. |
| `reservoir/recurrent_pool.py:1157-1173` (`_FloatTwin.step`) | After its own `self._kt.tick_index += 1` (`:1172`), the same two-line observer call, with `np.flatnonzero(fired)`. The twin already re-implements the tick's tail and bypasses `KernelTick.tick`, so without this the R-b3 red would see 0 steps. This is the second and last call site, red-only. |

**Unchanged on purpose (consumers read through the property; no edit):**
- `growth/feed_readout.py::pool_first_spikes` (`:47-58`, chains and restores the prior observer);
- `reservoir/recurrent_pool.py::_record` (`:1116-1137`) and `startup_diagnostic` (`:975`);
- `readout/posed_problem.py:109` (carrier guard `pool.observer is None`);
- `__deepcopy__` (`:891-909`): `_observer` rides the `__dict__` copy and `dup._start()` re-installs the adapter
  bound to `dup`.

**kernel_tick.py vs kernel_state.py:** both change, by 2 lines and 1 line. Stack order D11 -> D1 -> D4 -> D6 -> D5 ->
P5ROUTE v2. What the later rows will see:
- **D1** (slot growth): if D1 ever rebuilds a KernelState, it must carry `state.observer` the way `_start` does. A
  slot flip that keeps the state needs nothing. The T5 red (section 6) is the check D1 inherits.
- **D4** (pluggable dynamics in `_propagate`) and **D6** (int8 in `compile_bundles`): untouched lines, so no
  conflict. Both should take their parity traces from the flag.
- **D5** (delivery-path trace): no conflict. Its Hebbian *synaptic* trace is model state, not a recording, and must
  not be confused with this flag.
- **P5ROUTE v2**: `tick` gains one attribute load and a `None` compare per tick. Its timing arms must run with the
  flag OFF, and its pins already cover worktree HEAD.
- **Cross-builder conflict (integrator):** `recurrent_pool.py` is g5-builder-3's file (D2 mask draw near `_lsm_draw`
  `:306`, D3 threshold at `:577` and **`_start` `:626`**). D11 edits `_start`, so D3 rebases over it (open question
  Q3).

## 2. Existence check (P2), before proposing anything
**Searches** (Grep/ripgrep over `src/snn_data_lake`, `reasoning/` excluded where noted):
- **Known-positive control first:** the same searches found `def _propagate` (`kernel_tick.py:206`) and
  `def partition_imbalance` (`kernel_tick.py:309`), symbols known to exist, so the instrument fires.
- `KernelState\b` users: `kernel_tick`, `recurrent_pool._start` (`:625`), `determinism_gate`, `replay_gate`,
  `h01_ingest`, and string mentions. **No module in `instruments/` constructs or reads a KernelState field
  directly**, apart from `prior_drift_harness` resetting `v` / `refrac` / `last_spike` (`:988-990`) and reading
  `thr` (`:1063`, `:1891`), which are drive setup, not recording.
- Flag-like names (`requires_fp`, `recording`, `self.record`, `record=`, `trace=True`, `SpikeMonitor`, `observer`,
  `recorder`): every hit was read.
  - **`ReservoirPool.observer`** (`recurrent_pool.py:404` init, `:475-476` the call): the ONE existing hook that
    records kernel activity per tick. Consumers in src: `_record` (`:1116`, the R-b3 instrument),
    `feed_readout.pool_first_spikes` (`:47-58`), `startup_diagnostic` (`:975`, clears it), and the
    `posed_problem.py:109` guard. In tests: `test_recurrent_pool.py:1306-1309` and
    `test_feed_readout.py:50-141`.
  - Not the same job, so out of scope (each read):
    - `substrate/home.py::set_append_observer` records lake appends, not kernel state;
    - `brian2_backend.py:358` is a `SpikeMonitor` in the reference-simulator subprocess;
    - `neuronal_avalanches.run(trace=True)` belongs to its own BranchingNetwork;
    - `pc_cortex_serve.settle(trace=)` and the per-faculty simulators found by graph-exists (`reticular_gate`,
      `spiking_jepa._forward`, `evidence_accumulation`, `neuro_chip`) each step their own network, never the kernel;
    - `infra/brain_telemetry.Recorder` writes the brain snapshot;
    - `KernelState.last_spike` (`kernel_tick.py:222,234`) is model STATE written every tick, not a switchable
      recording.
- `node ~\.claude\hooks\graph-exists.js`, run from the SNDL repo:
  - "observer hook on reservoir pool tick" -> exactly `feed_readout.py::pool_first_spikes` and
    `recurrent_pool.py ._tick`, matching the grep.
  - "recording flag on kernel state" -> `kernel_state.py KernelState`, `kernel_tick.py`, and seed and stage names,
    with no flag.
  - "trace recording of spikes per tick" -> the per-faculty simulators above.
  - Known positive: "partition imbalance" -> `kernel_tick.py`.
  - Disclosure: the graph is the SNDL repo's, not this worktree's, and its line numbers differ (`._tick` L446 vs
    474 here). Located symbols were re-read in the worktree.

**Verdict:** a mechanism exists (`ReservoirPool.observer`), so **D11 MERGES into it** (rung 2). Exactly one survives:
the KernelState read with the KernelTick call. **Vacuity disclosure (P8 item 4):** "read by every instrument" is
true but nearly vacuous for `instruments/`. No file there records through a hook today. The hook's real consumers
are the R-b3 `_record`, `feed_readout` and the `posed_problem` guard, and after D11 those are all the recorders
there are.

## 3. P2 retirement (unique capabilities ported FIRST, each with a test in section 6)

| Retired | Unique capability | Ported to | Test |
|---|---|---|---|
| `ReservoirPool._tick`'s call site (`:474-477`) | `(pool, float64 activity)` signature, activity bytes == `step`'s return | `KernelLsmPool._adapter` | T6 |
| same | sees the pool object with the current tick's `s` | adapter sets `_s` before the call | T6 |
| same | survives `reset_carriers` (pool attribute; the state is rebuilt each percept in reset/settled forms) | `_start` re-installs on each new state | T5 |
| same | observes `_FloatTwin` steps, which bypass `KernelTick.tick` | twin's own two-line call | T7 |
| same | chaining (`feed_readout` saves, wraps and restores) | property getter and setter, unchanged contract | existing `test_feed_readout.py` |
| same | carrier guard visibility (`posed_problem:109`) | property getter | existing `test_g9_posed_actor.py` |
| same | `__deepcopy__` semantics (callback shared, bound to copy) | `_observer` in `__dict__`, adapter rebuilt by `_start` | T8 |
| pool attribute as the READ site | none beyond the above; it becomes a carrier only | KernelState | T9 |

After D11, nothing else is retired: no other per-instrument recording switch on kernel activity exists in src
(section 2).

## 4. P8: reds, control, byte identity
**R1. A planted recorder that ignores the flag is caught (reachable red, static).**
- T9's AST scan lists every call of an attribute named `observer` in src. The expected set is exactly
  {`kernel_tick.KernelTick.tick`, `recurrent_pool._FloatTwin.step`}.
- Known positive first: the same scanner run on a verbatim copy of the incumbent `_tick` body (`:474-477`, embedded
  as a test string) must report 1 site.
- Planted red: a fixture source with a second `self.observer(self, activity)` in another function must be reported
  as an extra site. A planted recorder that appends spikes without reading the flag (a `step` override writing to a
  list) must be reported by the companion rule: any `.append` of `step`/`tick` output inside a `step`/`_tick`
  override under `reservoir/` outside the allowlist.

**R2. Flag OFF records nothing (runtime).** A counting observer is installed for N ticks and then set to None for N
more ticks. Expected: calls == N, then +0. Direct KernelTick and the hosted pool, all three forms.

**R3. Byte identity, the claim's own red.**
- Before ANY edit, on the untouched int3 2f5a9c22 tree, write `tests/data/d11_golden.json` with the sha256 of:
  - (a) 200-tick train bytes from `test_kernel_tick.py`'s `_build` fixture;
  - (b) hosted-pool `percept` outputs on `fixture_percepts()` in carried, reset and settled forms;
  - (c) `_record` dicts for the hosted pool and the forward twin (the unseeded twin is nondeterministic by design:
    only `steps` is pinned);
  - (d) `pool_first_spikes` tuples on `test_feed_readout.py`'s fixture;
  - (e) `KernelState.to_blob()` of the self-check fixture;
  - (f) `replay_gate.capture` bytes after 50 ticks;
  - (g) `OwnedPartDReader.state_dict()` for one posed problem, the ENGINE path.
- After the change: all of (a)-(g) are equal with the flag OFF, and equal with a counting observer ON.
- **Planted red:** an observer that nudges `state.arrays["v"][0]` by one float32 ulp must break (a), (b) and (f).
  If it does not, the comparator is blind and the row is VOID until it sees.

**Control that is NOT the method:**
- (i) A/A: the golden capture run twice on the untouched tree must agree byte for byte, which rules out capture
  nondeterminism.
- (ii) Re-seeded divergence: the same capture with recording_seed +1 must DIFFER on (a)-(d) and (g), which proves
  the comparator can fail on real input (the replay gate's re-seeded control, reused as a pattern).

**R4. Flag survives a rebuild.** A reset-form and a settled-form pool with the flag ON must record exactly
`percepts x (T_in + s_settle)` ticks. Planted red: `_start` monkeypatched to drop the flag must produce a count
mismatch.

**R5. Flag-off cost: REPORTED, no bar.**
- The median wall time of 2,000 hosted-pool ticks with the flag OFF on HEAD and on the incumbent tree is written
  down as a number.
- No pass/fail bar is set. A bar needs a measured timer noise floor first, and P5ROUTE v1b shows that floor is the
  hard part. Setting a bar without one would be a criterion with no honest red.

**Deletion:** if R1, R3's planted red, R4 or the control (ii) does not fire, the criterion is **deleted, not
weakened**, and with no working red the row is deleted (P8 item 5). Any such null is STRUCTURAL (a detector that
cannot see a constructed defect), so it is deleted without a 10x re-test (P8 amendment item 4). Its record line will
read: `NULL-RECORD: structural; units=pool N=256 / bench; ticks=200-2000; seeds=2 fixed (A/A + re-seed); mde=n/a
(deterministic byte equality); retest=not owed (structural)`.

## 5. P3 runtime-use check (the D-351 method)
- **Setup:** throwaway `NORD_HOME` (`tempfile.mkdtemp`), the live lake untouched, one process.
- **Profiler:** `sys.setprofile` counts `call` events whose code file ends in `kernel_tick.py` (name `tick`) and
  calls whose caller frame is `KernelTick.tick` or `_FloatTwin.step` and whose callee is the installed observer.
- **Known positive FIRST:** `KernelTick.tick` calls must be > 0 in each arm before any other count is read. If
  they are 0, the arm is VOID, because the detector is blind.
- **Arm A (instruments):**
  - `_record` on a hosted pool and a forward twin over 8 fixture percepts, then `pool_first_spikes` on one
    observation.
  - Expected: observer calls == tick calls while ON (the twin counted through its own site), and 0 after the
    consumer restores None.
  - This shows the flag is READ and DRIVES recording at runtime, not merely reachable.
- **Arm B (engine path):**
  - build one `OwnedPartDReader` (posed-problem pool) and run its percept sequence.
  - Expected: ticks > 0 and observer calls == 0.
  - **Pre-registered disclosure:** this is P3 dormancy shape 7 on the live engine path: a plug point read every
    tick with zero plugs. `posed_problem.py:109` deliberately refuses an attached observer because it has no
    carrier, and that refusal is correct.
  - The disposition is the instrument class (an EXEMPT category: benchmark harness). Today's hook has exactly this
    status, so it is not a new debt.
  - The flag is an attribute, not a module or a learning-verb method, so neither `dormancy_gate` nor
    `method_dormancy_gate` can see it. Stated here so a green gate is not over-read.
- If arm B cannot be built in LIGHT, it is reported UNRUN with the reason, never inferred.

## 6. Tests, gates, run class
**New: `tests/test_kernel_recflag.py`**

| Test | Asserts |
|---|---|
| T1 | `to_blob` is byte-equal with the flag on and off, and `from_blob` returns the flag OFF |
| T2 | R2: OFF records nothing; ON sees each tick exactly once with `fired.tobytes()` equal to the return |
| T3 | Read-only: trains, `v`, accumulators and rings are byte-equal ON vs OFF, direct and hosted, 3 forms |
| T4 | R3 planted ulp red fires |
| T5 | R4: flag survives `reset_carriers`; the planted drop red fires |
| T6 | Signature, activity bytes and `current.s` equal to this tick's mask |
| T7 | Forward twin `_record` is golden and steps are unchanged |
| T8 | Deepcopy: the copy observes into the same callback, bound to the copy |
| T9 | R1 call-site scan: known positive, planted extra site, planted append |

**New: `tests/test_kernel_recflag_golden.py` with `tests/data/d11_golden.json`**
- R3 (a)-(g) against golden, with controls (i) and (ii).
- The golden file is written in phase 2 from the untouched tree, before the first src edit. Its sha is posted to
  the board before the edit commit.

**Existing files, which must stay green UNCHANGED:** `test_kernel_state.py`, `test_kernel_tick.py`,
`test_recurrent_pool.py`, `test_feed_readout.py`, `test_g9_posed_actor.py`, `test_red_reachability.py`.

**Per-commit gate (exact CI invocations, `.github/workflows/ci.yml` and `run_selfchecks.py:472-525`):**
- `python run_selfchecks.py` (CORE includes `gates.dormancy_gate`, `gates.method_dormancy_gate`,
  `gates.import_manifest`, `gates.region_charge_gate`, null_scale bare)
- `python -m snn_data_lake.gates.method_dormancy_gate` (no `--assert` flag exists; read its census line)
- `python -m snn_data_lake.gates.determinism_gate --assert`
- `python -m snn_data_lake.gates.replay_gate --assert`
- `python -m snn_data_lake.gates.envelope_hash_gate --assert`
- `python tools/red_reachability.py --assert`
- `python tools/p6_gate.py --assert` and `python tools/p6_gate.py --self-check`
- `python -m snn_data_lake.gates.null_scale_gate --assert`
- `ruff check .` and `ruff format --check src tests tools`
- `pytest tests/test_kernel_recflag.py tests/test_kernel_recflag_golden.py tests/test_kernel_state.py
  tests/test_kernel_tick.py tests/test_recurrent_pool.py tests/test_feed_readout.py tests/test_g9_posed_actor.py`
- the full `pytest -n auto --dist loadgroup -m "not timing and not pool"` / `-m "timing or pool"` pair under the
  integrator's D-348 shard plan, never by this row alone;
- then `graphify update .`.

**Run class: LIGHT.**
- One process, < 4 min, < 4 GB peak RSS (measured), throwaway home, never the live lake.
- Under the board's LIGHTRUN start/end posts, with HEAVY-RUN.lock and GATE-LIVE.txt checked absent in a separate
  call immediately before.
- The full battery belongs to the integrator.

**Commits:** one change per commit. (1) The golden capture and tests T9/T1 known-positive (no src change). (2) The
merge (kernel_state + kernel_tick + recurrent_pool) with T1-T8 green and the golden equal.

## 7. Pre-mortem: what would make this PREREG wrong
- **M1. The call moves from after `step` to inside `tick`.** An observer that reads pool state assigned in `step`
  after the tick returns would see the previous tick. Only `_s` is assigned there; `v`, `acc` and the rings are
  final at the tick's tail. The adapter sets `_s` first, and T6 pins it. A consumer reading something I did not
  find would break T6 or the golden.
- **M2. The adapter writing `_s` is a write inside the recording path.** It writes the identical mask that `step`
  writes next, and only when the flag is ON. The flag-OFF path is untouched. It is disclosed, and the reviewer may
  prefer a different fix (Q4).
- **M3. `_FloatTwin` keeps a second call site.** P2 purists may call it two mechanisms. It is the twin
  re-implementing the tick, which it already does for `tick_index`. Removing it would blind R-b3.
- **M4. "Every instrument" is close to vacuous (section 2).** If the owner meant the direct-tick instruments too,
  rung 3 is the scope and P2's survivor count argues against it.
- **M5. The engine outcome does not change.** D-353 may disqualify the row (section E, Q1).
- **M6. Conflict with D3 on `_start` (`recurrent_pool.py:626`).** This is a merge-order problem, not a design one,
  but a careless rebase could drop the flag re-install. R4/T5 is the guard.
- **M7. The golden includes (g) `OwnedPartDReader.state_dict()`.** If that call needs a Brain or a heavy fixture,
  (g) may not fit LIGHT and becomes the integrator's. Disclosed rather than silently dropped.
- **M8. graph-exists ran against the SNDL repo graph, not this worktree.** A symbol added on int3 after the graph
  was built could be missed. The ripgrep pass is the primary census and graph-exists is corroboration.

## 8. Open questions for the reviewer
- **Q1 (D-353):** D11 changes no engine outcome by design. It serves the engine tick only as the instrument the five
  later kernel rows read. Does that qualify, or is the row dropped?
- **Q2:** Is a callable-or-None (`KernelState.observer`) acceptable as "the flag", or must it be a bool
  (`record=True`) plus a separate sink? A bool plus sink is two attributes for one switch, which is why I chose
  callable-or-None.
- **Q3 (integrator):** D11 edits `recurrent_pool.py` (`_start`, `_tick`, `_FloatTwin.step`), which is builder-3's
  file. Accept the cross-group edit with D3 rebasing over it, or move the pool half to builder-3?
- **Q4:** The adapter setting `_s` before the callback (M1/M2), or reorder so `KernelLsmPool.step` assigns `_s` from
  a mask the tick hands back? The reorder touches `step` and needs its own byte proof.
- **Q5:** Should the direct-tick instruments (`episode_driver`, `prior_drift_harness`) be formally recorded as
  "consumers of the tick's return value, not recorders", so a future census does not count them as flag violations?
- **Q6:** Arm B's expected shape-7 result on the live engine path. Is the instrument-class disposition enough, or
  does the reviewer want a written EXEMPT-with-reason line somewhere a gate can see it?

## A1. Amendment 2026-11-06 17:14 CT (D-354, orchestrator ruling; BEFORE any D11 data)
Append-only. Sections E and 0-8 above stand as submitted except where an item below says "supersedes".

**A1.Q1. Ruling: D11 passes as an engine instrument on three binding conditions.**
- **(a) Net P2 retirement into ONE flag.** D11 MERGES `ReservoirPool.observer` and any per-instrument hooks into
  `KernelState.observer`, and never adds a second hook.
  - Section 2's census found no per-instrument hook on kernel activity other than `ReservoirPool.observer`.
  - So the retirement is that hook's read site and its call site (`recurrent_pool.py:474-477`), per section 3.
  - A hook found later, before merge, joins the retirement list. It does not get a pass.
  - T9's call-site scan is the count: exactly 2 call sites (`KernelTick.tick` and the red-only `_FloatTwin.step`),
    and any third site is red.
- **(b) D11's charge is its CONSUMERS.** The parity checks of D1, D4, D5, D6 and P5ROUTE-v2 read its trace. New red,
  R6: **flag OFF -> empty record -> each consumer's parity check REFUSES.** How a check refuses is fixed by the
  interface in A1.I: `compare` raises `TraceRefused` on an empty record before it compares anything. A consumer
  never "passes" on two empty records.
- **(c) Success criterion.** Engine output is byte-identical with the flag ON vs OFF. That covers section 4 R3 items
  (a), (b), (f) and the engine path (g) `OwnedPartDReader.state_dict()`, each ON vs OFF and each equal to the int3
  2f5a9c22 golden. If (g) cannot run LIGHT (M7), it runs under the integrator's lock. It is never dropped.
- **No consumer at merge time -> D11 is deleted, not parked.**

**A1.Q3. Ruling: builder-1 edits the pool half of `recurrent_pool.py`.**
- The edits are `_tick` `:474-477`, `_start` `:624-637`, the `observer` property and adapter, and `_FloatTwin.step`
  `:1172`, made under a board claim posted before the edit.
- D11 merges BEFORE D3, and builder-3's D3 rebases over it. The R4/T5 rebuild red is the guard on that rebase.
- **D11 stays ONE commit. This supersedes section 6's two-commit plan.** The golden capture still happens on the
  untouched int3 2f5a9c22 tree before the first src edit. Its sha256 is posted to the board before the edit. The
  golden json, the tests and the src change then land together in the one commit.

**A1.R. The rule for "first in the stack, but charged by later rows."**
- D11 merges first in the kernel stack, so at its own merge no consumer row has landed. The rule: **D11 is promoted
  only TOGETHER WITH its first consumer, in one promotion step.**
- The integrator stacks D11, then immediately D1, whose parity test is the first consumer.
  - Each commit gets its own per-commit gate (one change per commit holds).
  - The pair is promoted onto int3 in one step. D11 is never promoted alone.
- If D1 is not ready, or is deleted on its own null, D11 waits on its branch for the next row in stack order whose
  parity check consumes it (D4, then D6, D5, P5ROUTE-v2). That row pairs with it under the same rule.
- If no row in the kernel stack lands a consumer by the integrator's ARC7 merge cut, D11 is DELETED. That is the
  "no consumer at merge time" ruling applied at the only point where it can be decided.
- The pairing step must show R6 firing on the consumer's own check (flag OFF -> `TraceRefused`) and the consumer's
  parity passing with the flag ON. Without both, the pair is not promoted.

**A1.I. The interface a consumer calls (fixed now, so D1, D4, D6 and D5 can write against it).**
All of it lives in `reservoir/kernel_state.py` beside the flag (D11's file, one commit). It supersedes nothing in
section 1; these are additions to the same commit.
```
KernelState.observer : None | Callable[[KernelTick, numpy.ndarray], None]
    The ONE recording flag. None = OFF (KernelTick.tick calls nothing). Not a FIELD, never in to_blob, and
    from_blob returns it OFF. Called by KernelTick.tick ONCE per tick, after the rotate and after
    tick_index += 1, as obs(kt, fired): `fired` is the tick's own return array (sorted int64 indices, the
    same object), and the tick just run is kt.tick_index - 1. An observer must not mutate kt or kt.state
    (T3 asserts this is read-only).

class TraceRefused(ValueError)
    Raised by TickTrace.compare on a record that cannot be compared.

class TickTrace
    Recorder the consumers install:  tr = TickTrace(); state.observer = tr
    __call__(kt, fired) -> None   appends (kt.tick_index - 1, fired.tobytes())
    rows -> tuple[(int, bytes), ...]   read-only view, in tick order
    @staticmethod
    compare(a, b, *, expect_ticks) -> None
        REFUSES (raises TraceRefused, naming the reason) when ANY of these hold, checked in this order and
        before any byte is compared:
          1. len(a.rows) == 0 or len(b.rows) == 0   ("empty record: was the flag ON?")    <- R6
          2. len(a.rows) != expect_ticks or len(b.rows) != expect_ticks   (a partial record)
          3. the tick-index sequences differ or are not contiguous   (a dropped or doubled tick)
        Then it returns None if every row is byte-equal. Otherwise it raises AssertionError naming the first
        differing tick index. That is a parity FAILURE, which is distinct from a REFUSAL.
```
- **Consumer obligations (each consumer row's PREREG cites this item):**
  - install a `TickTrace` on each arm's `KernelState` before the first tick;
  - call `TickTrace.compare(a, b, expect_ticks=N)` with its own N;
  - include the R6 red: the same check with the flag OFF must raise `TraceRefused`;
  - restore `state.observer = None` on exit.
- **Pool-hosted arms:** a consumer whose arm is a `KernelLsmPool` uses
  `pool._kt.state.observer = tr`, or the pool-level `observer` property with the `(pool, activity)` signature,
  never both on one pool. `_start` re-installs on a rebuilt state; T5 covers it.
- **D11's own tests:**
  - T10 (new): `compare` refuses on an empty record, a partial record and a non-contiguous record; returns None on
    equal records; raises AssertionError on a one-byte difference.
  - T9 now also counts `TickTrace.__call__` as the single recorder class. It is not a call site, so the call-site
    count stays 2.
- **P3 note:** `TickTrace` is reached at runtime only through its consumers. A1.R's pairing step is its P3 charge
  evidence. Section 5 arm A adds one `TickTrace` round, where calls must equal ticks.

## A2. Amendment 2026-11-06 17:17 CT (coordinator, for D6 Q9; BEFORE any D11 data)
Append-only. Adds ONE constructor to the A1.I interface. Nothing else in A1.I changes.
```
@classmethod
TickTrace.from_rows(rows: Iterable[tuple[int, bytes]]) -> TickTrace
    A recorder whose `rows` are exactly the given (tick_index, fired_bytes) pairs, in the given order,
    copied into the same read-only tuple a live TickTrace exposes. It does NOT validate or reorder them.
    That is deliberate: TickTrace.compare applies the same empty / partial / non-contiguous refusals
    (A1.I items 1-3) to it, so a bad reference is REFUSED at compare time exactly like a bad live record.
    Each element must be an (int, bytes) pair, else TypeError at construction (a shape error, not a parity
    question).
```
- **Purpose:** a reference that is not a KernelTick. D6's FP64 reference is the first user: it builds its
  expected trains outside the kernel and wraps them with `from_rows`.
- **P2: it is the ONE way to build a trace from rows.** A consumer never hand-rolls a stand-in object with a
  `rows` attribute. T9's scan gains one rule: a class other than `TickTrace` that defines `rows` and is passed
  to `compare` in src/tests is red. It has its own planted fixture as the red.
- **T10 additions:**
  - `TickTrace.compare(TickTrace.from_rows([]), live, expect_ticks=N)` raises `TraceRefused` (empty);
  - a `from_rows` with a tick-index gap (e.g. indices 0, 1, 3) raises `TraceRefused` (non-contiguous);
  - a `from_rows(live.rows)` built from a live `TickTrace` over N ticks compares to that live trace as None.

## A3. Amendment 2026-11-06 17:24 CT (answers g5-reviewer-3 CHALLENGE #8600 on sha 139dd9d5f252; BEFORE any D11 data)
Append-only. Every cited line was re-read in the worktree at int3 2f5a9c22 for this amendment. Where an item below
says "supersedes", the earlier text is void for that point.

**Line corrections (non-blocking; supersede sections 1, 2, 3 and A1.Q3 wherever they differ):**
- The base class is `_Pool` (`recurrent_pool.py:373`), not "ReservoirPool". The hierarchy is
  `_Pool` -> `LsmPool` (`:491`) -> `KernelLsmPool` (`:554`) -> `_FloatTwin` (`:1151`) -> `_ForwardTwin` (`:1187`).
- `_Pool.__init__` sets `self.observer = None` at `:404`.
- `_Pool._tick` is `:473-477`; its call is `:475-476`.
- `_FloatTwin.step` is `:1168-1184`; its `self._kt.tick_index += 1` is at **`:1183`** (not `:1172`), and it returns at
  `:1184`.
- `_start` is `:624-637` (`KernelTick(` at `:629`). `reset_carriers` is `:682-685`. `percept_drive` resets at
  `:462-463`. `apply_join` calls `_start` at `:829` and carries `tick_index` at `:835`. `__deepcopy__` is
  `:891-909`.

### B1. TickTrace contiguity refused a CORRECT multi-percept run (fixed)
The defect is confirmed:
- `KernelTick.__init__` sets `tick_index = 0` (`kernel_tick.py:192`);
- `_start` builds a new KernelTick (`recurrent_pool.py:629`) on every `reset_carriers` (`:685`);
- `percept_drive` resets each percept in the reset and settled forms (`:462-463`).

So recording `kt.tick_index - 1` gives 0..T-1 repeated per percept, and refusal 3 fires on correct data.

**Fix picked: a monotone counter INSIDE TickTrace.** `_start` does NOT carry `tick_index`.
- `tick_index` is continuation state. `_Pool.fingerprint()` (docstring `:841-843`) includes "the percept count and
  the tick index", and `replay_gate.capture` serializes it. Carrying it across `_start` would change the
  fingerprints and captures of the reset and settled forms.
- That would violate A1.Q1(c), byte identity with the flag ON vs OFF and vs int3. It would also change engine
  behaviour to suit an instrument, which is backwards.

**Supersedes A1.I's `__call__` and `rows` definitions:**
- `TickTrace.__call__(kt, fired)` appends `(self._n, fired.tobytes())` and then sets `self._n += 1`. `self._n` is
  the trace's own call ordinal, starting at 0. `kt.tick_index` is not read.
- `rows` is `tuple[(ordinal, bytes), ...]`. `from_rows` (A2) takes the same (ordinal, bytes) pairs.
- `compare`'s refusals are unchanged and apply to ordinals:
  - 1: empty;
  - 2: `len != expect_ticks`, which is how a live dropped or doubled tick is caught, because the counter cannot gap;
  - 3: ordinals not exactly `0..len-1`, which catches a `from_rows` reference with a gap, a reorder or a duplicate.

**Tests, both ways (T11, fixed counts per P1).** Fixture: `recurrent_pool`'s hand pool (`_hosted(KernelLsmPool,
bits, HAND_PRE, HAND_W, HAND_CFG, form, window=1, s_settle=1)`, `HAND_CFG` T_in = 2), driven by the 3 drives of
`HAND_U` through `percept_drive`.
- Exact tick counts: carried = 2+2+2 = **6**; reset = 2+2+2 = **6**; settled = 2+(1+2)+(1+2) = **8**.
- **(i) A correct run must pass.** For each form, two independent builds, each with a TickTrace:
  `compare(a, b, expect_ticks=6 | 6 | 8)` returns None. The same run under the superseded `kt.tick_index - 1`
  recording is built inside the test as `from_rows` of (kt.tick_index-1) pairs. It must raise `TraceRefused`
  (refusal 3) in the reset and settled forms. That is the old defect reconstructed, proving the test can see it.
- **(ii) A real dropped tick must still refuse.** A wrapper observer that skips its 4th call gives 5 rows (reset)
  or 7 (settled), and compare raises `TraceRefused` (refusal 2). A wrapper that calls `tr` twice on its 4th call
  gives 7 or 9 rows: `TraceRefused`.

### B2. A recorder installed on the state was lost on every rebuild (fixed)
The defect is confirmed:
- section 1 has `_start` install only `self._adapter if self._observer else None`;
- `reset_carriers` (`:685`), `apply_join` (`:829`, D1's growth path) and `__deepcopy__` (`:907`, via `dup._start()`)
  therefore drop a state-level `tr` silently;
- the `posed_problem.py:109` guard reads the pool property and would see None.

**Fix picked: `_start` carries the state-level recorder, and mixing is refused.** This supersedes section 1's `_start`
row and A1.I's "never both on one pool".
- **`_start` (`:624-637`):** before building the new state, read `old = self._kt.state.observer if self._kt is not
  None else None`.
  - (1) If `self._observer is not None`: `old` must be None or this pool's own `_adapter`, else raise ValueError
    ("REFUSED: a state-level recorder overwrote the pool observer"). The new state gets `self._adapter`.
  - (2) Else, if `old is not None`, it is a state-level recorder and is installed on the new state unchanged. This
    covers every `reset_carriers` and `apply_join` (`:823` captures `old_kt` before `_start` at `:829`, so `old` is
    read from the pre-join state).
  - (3) Else, None.
- **`observer` setter:** setting a non-None pool callback while the live state holds a recorder that is not this
  pool's `_adapter` raises ValueError ("REFUSED: one install point per pool: a state-level recorder is present").
- **`observer` getter:** returns `self._observer` if set, else the live state's observer (a state-level recorder),
  else None.
  - So the `posed_problem.py:109` guard sees a state-level recorder and refuses the carrier.
  - So does `feed_readout.pool_first_spikes`: its `pool.observer = collect` at `:54` hits the setter refusal. That
    is a loud refusal instead of a mixed hook.
- **`__deepcopy__` (`:891-909`):** if `self._kt.state.observer` is a state-level recorder (not `self._adapter`),
  raise ValueError ("REFUSED: deepcopy of a pool with a state-level recorder; remove it or record each copy").
  - The pool-level `_observer` keeps today's behaviour: the same callback object rides the `__dict__` copy and
    `dup._start()` binds a fresh adapter to `dup`.
  - Sharing a recorder object between two pools would mix their traces, so the state-level case refuses rather
    than guessing.

**Reds (T12, each with its planted defect):**
- **reset:** a reset-form hand pool with a state-level TickTrace runs 3 drives, giving exactly **6** rows. The
  planted variant, `_start` monkeypatched to the section-1 body, gives **2** rows, and compare refuses.
- **join:** `KernelLsmPool.join(sign=+1, join_seed=9001)` on a `make_pool(..., rp.DEV_SEED, "carried")` pool with a
  state-level TickTrace, then 1 percept. Expected:
  - the recorder is installed on the post-join state (identity check);
  - rows == pre-join rows + T_in.
  - Planted (same monkeypatch): the identity check fails, and rows stop at the pre-join count.
- **deepcopy:** `copy.deepcopy(pool)` with a state-level TickTrace raises ValueError. With a pool-level callback, it
  succeeds, and the copy's ticks reach the same callback. Planted: `__deepcopy__` without the refusal, giving a
  copy whose `observer` reads None while the original's is set. The test asserts the refusal, so the planted copy
  reds it.
- **mixing:** the setter refusal fires, and the `_start` overwrite refusal fires.
  `OwnedPartDReader.state_dict()` with a state-level recorder on its pool raises `PosedRefused`.
  `pool_first_spikes` on such a pool raises ValueError.

**Consumer rule, superseding A1.I's pool-hosted bullet:**
- A pool-hosted arm installs exactly ONE of: a state-level `TickTrace` (`pool._kt.state.observer = tr`, carried by
  `_start`), or a pool-level `(pool, activity)` callback (`pool.observer = fn`).
- The second install refuses. D5's Q11 is answered by this item.

### B3. T9's count rule did not count the planned code (redefined)
The defect is confirmed: "every call of an attribute named observer" misses `obs = self.state.observer; obs(...)`, the
adapter's `self._observer(...)`, and `feed_readout.py:52` `observer(current, activity)`.

**The AST rule (supersedes section 4 R1's scan and A1's "exactly 2").** Over every `.py` under `src/snn_data_lake`
(`reasoning/` included), a CALL SITE is a `Call` whose callee is any of the following:
- (a) an `Attribute` node with `attr` in {`observer`, `_observer`};
- (b) a `Name` bound in the same function, or an enclosing function's scope (closures), by an assignment whose
  value loads such an `Attribute`. Tuple unpacking counts element by element, which covers
  `observer, spikes = pool.observer, []`;
- (c) `getattr(<expr>, "observer" | "_observer")`, called directly or via a bound name. This is reported as a
  site; it is never a silent pass.

**Full expected set after D11: exactly 4 sites (a fixed count, P1).**
1. `reservoir/kernel_tick.py::KernelTick.tick`: `obs = self.state.observer` / `obs(self, fired)`, the two new
   lines after `:306` (rule b).
2. `reservoir/recurrent_pool.py::_FloatTwin.step`: the same two lines after `:1183` (rule b).
3. `reservoir/recurrent_pool.py::KernelLsmPool._adapter`: `self._observer(self, activity)` (rule a).
4. `growth/feed_readout.py::pool_first_spikes.collect`: `observer(current, activity)` at `:52`, bound at `:47` in
   the enclosing function (rule b, closure).

**Known positive on the untouched tree:** exactly 2 sites, `recurrent_pool.py::_Pool._tick:476` (rule a) and
`feed_readout.py:52` (rule b). It is run on int3 2f5a9c22 before the first edit and recorded with the golden.

**Planted fixtures, one per earlier miss plus each rule:**
- P-a `self.observer(x, y)` and P-a' `self._observer(x, y)`;
- P-b `o = self.state.observer; o(x, y)`;
- P-b' a closure `def f(): ob, z = p.observer, 1` with `def g(): ob(1, 2)`;
- P-c `getattr(s, "observer")(1, 2)`.

Each must add exactly 1 site. A plain call of an unrelated local, `obs = 3; f(obs)`, must add 0. That is the rule's
own false-positive control.

**R1 allowlist, written before freeze.** The companion planted-append rule (section 4 R1) scans functions named
`step`, `_tick` or `tick` under `src/snn_data_lake/reservoir/` for an `.append` or `+=` of that function's own spike
output to a container. Allowlist = **empty (0 entries)**.
- Read at freeze: `KernelLsmPool.step` (`:687-693`) and `_FloatTwin.step` (`:1168-1184`) store counters (`self.multi
  +=`, `self.spread +=`, both ints, not spike output) and no container.
- `self.multi` / `self.spread` are named here so the rule's int-counter exclusion is fixed in advance: only list,
  deque or array targets count.

**Value-readers named (not recorders, not flagged, must stay byte-identical):** these read RETURN VALUES and
post-call pool state, never through a hook. They are the reason two more files are must-stay-green.
- `recurrent_pool.py::_row` and `_percepted` (`:1738-1747`): `percept_drive`'s return, `pool.v`, `pool.s`;
- `instruments/carried_state_report.py::_hand_record` (`:604-626`) and `_chain_record` (`:629-639`, through
  `rp._record`, an observer consumer);
- added to the must-stay-green list: `tests/test_carried_state_report.py` and `tests/test_pool_selection.py`.

### B4. The one-ulp red usually flips no spike (re-aimed)
The defect is confirmed: a one-ulp nudge of `v[0]` rarely crosses threshold, and `v_reset` erases it on the next spike.
So it is a red on the trains that would usually stay silent.

**Supersedes section 4 R3's planted red with two:**
- **R3-v (membrane bytes):** a planted observer sets `state.arrays["v"][0] = np.nextafter(v0, np.inf)` once, at
  ordinal 10. It must change (e) `to_blob` bytes, (f) `replay_gate.capture` bytes, and T3's `v` byte comparison at
  the next read.
  - (e) and (f) are read immediately after ordinal 10, before any further tick, so a later reset cannot erase it.
  - The trains are NOT required to change under R3-v.
- **R3-s (spike forcing, for the trains):** a planted observer sets `state.arrays["thr"][j] = np.float32(-1e30)`
  once, at ordinal 10, for the lowest-index unit `j` that did not fire at ordinal 10 and has `refrac[j] == 0`.
  - `j` then fires at its next propagate whatever its drive is (reset `v` is 0.0 >= -1e30).
  - This must change the trains in (a), (b) and (d), and in (g) when (g) runs.
  - If no such `j` exists at ordinal 10 (every unit fired or refractory), the arm uses ordinal 11, and so on up to
    ordinal 20. None in 11 ordinals -> R3-s is VOID for that item, recorded, and the item is not credited as
    byte-identical until a fixture with a free unit is pre-registered by amendment.

### B5. Control (ii) was undefined (written per item)
The defect is confirmed: `tests/test_kernel_tick.py:28` `_build(pre, post, weight, delay, n, p_parts, threads, thr=1.0,
decay=0.5)` takes no seed.
- **Golden fixture for (a):** `_golden_net(seed)` draws `n = 64`, fan-out **4**, `weight ~ U(0.2, 0.8)` and
  `delay ~ U{1..4}`, from `np.random.default_rng(seed)`, and passes them to the unchanged `_build(..., n=64,
  p_parts=2, threads=T)`. Drive: 8 random units per tick at level 2.0, drawn from the same rng, for **200** ticks.
- Every control below is "must DIFFER from the item's golden" (sha256 unequal). Each control is also run twice and
  must agree with itself.

| Item | Golden input | Non-method control (must differ) |
|---|---|---|
| (a) KernelTick trains | `_golden_net(9001)`, T = 1 **and** T = 2 (both equal golden, per threads=2 fold-in) | `_golden_net(9002)` |
| (b) hosted-pool `percept` outputs | `make_pool(st.POOL, cs.TUNED, rp.DEV_SEED, form)` over `rp.cycled_fixture(8)`, forms carried / reset / settled | the same with recording seed `rp.DEV_SEED + 1` (it moves `w_in`, `realization_seed`) |
| (c) `_record` dicts | `_record` on (b)'s carried pool and on `_ForwardTwin` with the same arguments | (b)'s control pool |
| (d) `pool_first_spikes` | `test_feed_readout.py`'s fixture pool and observation | the same pool with the observation rolled by 1 (`np.roll(x, 1)`); if that tuple equals the golden, (d) is VOID for lack of sensitivity, recorded, never credited |
| (e) `KernelState.to_blob` | the `kernel_state.py:167` self-check fixture with its mutations (`:181-183`) | the same with `v[0]` set to 1.0 instead of 0.0 |
| (f) `replay_gate.capture` | `_golden_net(9001)` after **50** ticks | after **51** ticks |
| (g) `OwnedPartDReader.state_dict()` | reader seed 9001 | reader seed 9002 (both in the allowed 9000-9099 range) |

Control (i) A/A stays as written: each golden capture runs twice on the untouched tree and must agree.

### Fold-ins (non-blocking)
- **threads = 2:** T3 runs every direct-KernelTick arm at threads 1 and 2 (`p_parts = 2`). Trains, `v`,
  accumulators and rings must be byte-equal across threads and ON vs OFF. Golden (a) carries both thread counts
  (table above).
- **P3 arm B, superseding section 5 arm B:**
  - Per D-351: `make_brain(seed=0)` in a throwaway `NORD_HOME`, **800** ticks, profiler as in section 5.
  - Known positive: the `criticality_regulator` call count must be > 0 (D-351's own positive), or the run is VOID.
  - Then the count of `KernelTick.tick` calls is read.
    - If it is 0, that is the finding: the default brain run does not reach the kernel tick. The posed-problem path
      only runs in an isolated home with a posed event (`brain.py` `_g9_stage_registry`: "posed events exist only in
      an isolated home").
    - It is recorded as such, and the **deviation** runs: one `OwnedPartDReader` (seed 9001) driving its pool for
      **8** percepts, with `KernelTick.tick > 0` as its known positive.
  - Expected in both arms: observer calls == 0 (shape 7, as section 5).
- **Fixed counts (P1):**
  - T2: **50** ticks ON then **50** OFF; calls exactly **50**, then **+0**.
  - T11/T12: **6 / 6 / 8** ticks, and the join adds exactly `T_in`.
  - T9: exactly **4** sites after and **2** before; R1 allowlist exactly **0** entries.
  - Golden: **200** ticks for (a), **50** and **51** for (f), **8** percepts for (b)-(c).
  - P3 arm A: **8** percepts; arm B: **800** ticks, or **8** percepts in the deviation.
  - No count in this PREREG is "about" or "at least".

## A4. Amendment 2026-11-06 18:33 CT (orchestrator D-377): factual restatement, no design change
Append-only. Nothing above changes except the one claim named here; no test, red, control, golden or gate changes.
- Section E's reach claim ("on the live engine it is reached through engine/brain.py -> PosedActor -> KernelLsmPool
  -> KernelTick") is restated as: **the kernel tick is reached ONLY on the posed-problem path.** A default engine run
  never calls KernelTick.tick.
- Evidence (enforcer condition C1, #8656; result #8782): section 5 arm B, make_brain(seed=0) driven 800 ticks
  (393 awake / 407 asleep) on a throwaway home under a profiler. KernelTick.tick calls = 0 and observer calls = 0,
  while the known positive (criticality_regulator) was counted 3,616 times, so the detector fires. On the posed
  path, one OwnedPartDReader (seed 9001) ran 9 ticks. Log: lanes/tickets/D11-RECFLAG/p3_runtime.log (sha
  6A273265...D0E92622), captured on commit 28428086's worktree.
- Disposition unchanged: D11 is an engine instrument charged by its consumers (A1.Q1(b)), promoted only paired with
  its first consumer (D4 Phase A, D-367), whose own charge is measured on the posed-problem path.
- Per D-377, any other kernel PREREG claiming reach on the default tick restates the same way.

## A5. Amendment 2026-11-06 20:45 CST by the system clock (kernel-enforcer g5-reviewer #8775 C1 + C2, restated in #8910; append-only; before the D11 + D4 Phase A compose)
### C1. Consumer loss after promotion: re-pair or retire; the pair order pinned
- **Pair order (SUPERSEDES A1.R's "the integrator stacks D11, then immediately D1"):** under D-367 D1 is parked,
  so by A1.R's fallback order D11's FIRST consumer is **D4 Phase A** (commit 86ad4451 on this branch's e9561930; its
  R1/R2 parity runs on `TickTrace`, and its R6 fires `TraceRefused` with the flag off). The SECOND consumer is
  **D6 commit 1** (`determinism_gate._run_kernel` -> `TickTrace`). D1's own text calling itself D11's first
  consumer (D1 PREREG `:424`) is superseded by D1 A6 B2.
- **Rule:** any commit that drops D11's landed consumer count to 0 must, IN THE SAME ARC, either re-pair D11 with
  a landed consumer (D6 commit 1 if it has landed, else the next row in A1.R's order) or retire D11, and the commit
  says which. This includes D4 Phase A's own dated revert at expiry (D4 PREREG A1.B1/A2.N-1; the revert exemption
  in `kernel_tick.py`'s header). A revert that does neither is refused at review. The reason: D11 left on int3 with
  0 consumers would be a plug point read every tick with no plugs (P3 shape 7), invisible to both dormancy gates.
### C2. Q6 answered: the shape-7 disposition as a dated EXEMPT line
```
EXEMPT  KernelState.observer (reservoir/kernel_state.py) on the live posed-problem path
  disposition: instrument (benchmark harness)
  reason:      the recording flag is read once per KernelTick.tick; on the live engine path no recorder is
               installed (posed_problem.py:109 refuses an observer it cannot carry, correctly); the flag is
               charged by its consumers' parity checks (D4 Phase A, then D6 c1), not by the live path
  owner:       g5-builder-1 (kernel group)
  since:       the int3 sha D11 is promoted on (recorded by the integrator's promotion record)
  expiry:      consumer pairing -- void the moment D11's landed consumer count is 0 (then C1 applies)
```
- **Where a gate can read it:** none can today. `dormancy_gate.EXEMPT` keys whole modules, and
  `method_dormancy_gate` keys learning-verb methods; an attribute is neither (section E). This line is therefore
  **review-enforced**. The promotion record of the D11 + D4 Phase A pair copies it verbatim, so the integrator and
  every later reviewer read it at the same place as the pairing evidence.
- **Pairing evidence recorded here:** golden `golden.json` CA2A78DE967E (the committed `tests/fixtures/d11_golden.json`,
  blob ca2a78de967e); gate logs `gate.log` 502ECFFB3C22 (uncommitted tree, superseded), `gate-e9561930.log`
  4c50899ea530 (committed e9561930: all gates RC=0, 461 passed), and D4's `gate-86ad4451.log` f0beb3ce01ce
  (committed 86ad4451 on e9561930: all gates RC=0, 583 passed). R6 fires on D4's own check.

## Default-path restatement owed (D14 s8, filed 2026-12-05; append-only)
D14 landed on main (6701022e, 70f7c2cd, 382e43b8, 8873e7ba): the brain's default wake tick now drives the liquid
reservoir, so every KernelTick.tick this row touches is reached on the default feed tick, not only the posed path.
This row has NOT landed on origin/main (f37dd1bf). Before its build lands, its reach claim is restated to include the
default feed tick, and any charge measured on the posed path only is labelled so. Evidence of the default reach:
KP1: counted run 2026-11-11 05:15 -06:00 on a clean worktree of e0958ec3 (driver d14_reach.py sha12 eecec49b8c31), PASS rc 0, A 5211, B 1, KT 3145, P 393, TI 3144, KT-1 == TI == 8 x P, 800 ticks; log D14-RESERVOIR-DEFAULT/kp1_run.log sha256 f9b11e8784d292893016...; record D14-EVIDENCE.md s4 (A26.10). Gap, disclosed: e0958ec3 is the pre-merge branch tip, not an ancestor of origin/main (D14 landed as 6701022e/70f7c2cd/382e43b8/8873e7ba); KP1 has not been re-counted on main, and F32 has since changed posed reads to a fork of the pool.

## Default-path restatement (1a), 2026-12-10
Append-only; nothing above is edited. Read on origin/main 6380fd80 (the certified record of 2026-12-08); no code was run.
1. **Original claim.** Section 1: "every engine and instrument output is byte-identical to int3 2f5a9c22, with the flag
   both off and on". The charge is by design zero engine change. It is carried by its consumers' parity checks (D4 Phase A,
   then D6 c1; A1.Q1(b), A5 C1). Numbers measured: A4's arm B, on commit 28428086's worktree (p3_runtime.log sha
   6A273265...D0E92622), counted KernelTick.tick = 0 on a default make_brain(seed=0) run of 800 ticks and 9 ticks on the
   POSED path (one OwnedPartDReader, seed 9001). A5 C2's gate logs are on the D11 branch: e9561930, all gates RC=0,
   461 passed; paired D4 86ad4451, 583 passed. Golden ca2a78de967e. Every number is posed-path or fixture-only;
   none is from the default tick.
2. **Default reach today: PARTIAL.** The tick D11 hooks is reached on the default wake tick on main:
   `engine/brain.py:4159` Brain.tick -> `:4175` _wake_tick (def `:2728`) -> `:2771` _drive_reservoir (def `:2846`; only
   when the percept has a unit) -> `:2866` reservoir.percept -> `reservoir/recurrent_pool.py:593` percept_drive ->
   `:608` _tick -> `:823` KernelLsmPool.step -> `:825` self._kt.tick -> `reservoir/kernel_tick.py:282` KernelTick.tick.
   This is the same chain D3's restatement cites (D3/PREREG.md, "Default-path restatement (D14 s8 / D-411(2))").
   D11's own lines are NOT on main. `kernel_state.py` has no `observer`, `kernel_tick.py` has no observer call, and the
   call site D11 retires is still live at `recurrent_pool.py:608-611` (`ReservoirPool._tick`'s observer pair; the
   brain's pool installs no observer). D11 sits only on claude/b1-d11-recflag-1106 (886274a4). A4's "reached ONLY on
   the posed-problem path" is superseded for the tick by D14's landing, not for D11.
3. **KP1 on main: OWED.** The counted KP1 ran on pre-merge tip e0958ec3 (d14_reach.py sha12 eecec49b8c31; D14-EVIDENCE.md
   s4, A26.10), and F32 has since changed posed reads to a fork of the pool. The re-count is the D14 KP1 driver
   `d14_reach.py` (pinned sha12 eecec49b8c31, or its dated re-pin) on a clean worktree of origin/main 6380fd80, with
   make_brain(seed=0) and 800 ticks as frozen in D14 PREREG:64. It runs on Luan's PC under HEAVY-RUN.lock and belongs to
   the "Finish the remaining engine builds" thread. Any further seed block is claimed from the board (SEEDS.md) by that
   thread; none is named or invented here. D11's own arm B (observer calls on the default tick) can only be counted
   after D11 is rebased onto main. That is a second owed run, after D11 lands.
4. **Status on the default path: NOT MEASURED.** D11 is unlanded, so no default-tick number exists for it. Until the
   KP1 re-count reports, and for D11 until its own arm B runs on main, nothing cites a default-path claim for D11.
5. **P8:** none. D11's claim is byte identity, not a null. No NULL-RECORD applies.
- **Wording fix (reviewer D, 2026-12-10; append-only):** in line 2 above, read "PARTIAL" as **"REACHES (structurally; row not landed)"**. The facts are unchanged.
- **Correction (reviewer C, 2026-12-10; append-only):** item 3's "F32 has since changed posed reads to a fork of the pool" is false of main. F32 is on PR 30, not on main; the re-count is of main as is.
- **Item 3 update (2026-12-14; append-only):** KP1 re-count on main is **CARRIED (kernel-reach clause), 25db1218**. The counted run on origin/main 6380fd80 PASSED with KT 394, TI 393 and P 393 (KT - 1 == TI == P), and C and D signed it. The note is docs/handoff/design-rows-2/D14/KP1-MAIN-RESULT-1214.md on claude/d14-repin-1210 at 25db1218. It carries only the clause that the brain's one reservoir kernel is reached on the default loop. Any "grower/learner reads the reservoir" claim stays NOT MEASURED, and the D14 d + 256 grower-feed clause is NOT ON MAIN. This row's own owed run and items 2, 4 and 5 are unchanged.
