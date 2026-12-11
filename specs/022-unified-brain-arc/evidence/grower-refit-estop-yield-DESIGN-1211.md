# Grower refit yields to a pending E-STOP: design r0 (2026-12-11, PR 23 owner; for reviewers A and B)

Basis: A+B safety finding (relay 2026-12-11 12:13Z). The base grower refit (`NeurogenesisSelfImprove._refit`,
reached from `Brain.tick` via `self.grower.tick()` at brain.py:3805) holds the single tick thread for about 417 s
at 137 units, whatever the Gram flag says. The daemon pumps cockpit arm commands only between ticks
(learn_daemon.py:421, `acts.pump(b, budget=1)`), so an E-STOP pressed during sleep waits until the refit ends.
The Gram flag (about 100x) is a mitigation, not the fix. The brainstem files and the E-STOP execution path
(`Acts.pump` -> `arm.apply`) are NOT touched.

## 1. What yields, and where (code read at PR 23 705dc644b)

`_refit` in order, with whether the stage writes durable or live state:

| stage | solves | writes | abortable |
|---|---|---|---|
| guards, holdout split, `baselines.append`, gate read | none | in-memory list | yes (rolled back) |
| `commit_percept` judging (`heldout_prune` per birth group) | many | none | yes |
| `commit_percept` write phase (ledger rows, install) | none | durable + live model | NO |
| `admission("pre")` | none | slot flip counter (caller's) | see Q2 |
| `model.fit` (fresh NGSNN, grow-on-top) | one per block | none (new object) | yes |
| `prune_unearned` | many | `self._pruned` | yes (restored) |
| `admission("post")`, `label_percept`, `admit_percept` | none | durable ledger + placement | NO |
| `sign_resolve` (T4 deposit), `_full_history_solve` | m columns | model beta after admission | NO (see Q3) |
| predict, trajectory, `_refit_record` | none | in-memory | runs to the end |

The abortable region is everything up to the first durable write of each half. A yield there drops the fresh
model, keeps `self._model` (the old W, b and beta), and restores the in-memory fields touched so far
(`baselines`, `_pruned`, `_commit_pruned`, `slot_cause`).

## 2. Mechanism

- `engine.abort_check`: a zero-argument callable, default None, meaning no check and byte-identical behaviour.
  `ng_snn` gets a module-level cancel point, `_yield_point()`. It is called once per BVLS column in `_bounded_solve`
  (both paths), once per block in `NGSNN.fit`, and once per candidate in the prune loop. It reads a context-local
  token that `_refit` sets for the abortable region only, and it raises `RefitAbandoned` when the check is true.
- `_refit` catches `RefitAbandoned` only inside the abortable region. It rolls back the fields listed above,
  counts `refit_abandoned` (in memory, not in the blob; Q4), and returns. The non-abortable tail does not set the
  token, so a raise there is impossible by construction.
- The daemon wires the check without touching cockpit.py. It sets
  `b.brain.grower.abort_check = lambda: _estop_queued(acts)`, a read-only peek under the queue's own mutex for a
  queued `EMERGENCY_STOP` token. After the abandoned tick returns, the same loop iteration's `acts.pump` runs the
  E-STOP through the unchanged gate.
- Residual named: `Acts` is FIFO with budget 1 per tick, so an E-STOP queued behind other arm commands still waits
  one tick per command ahead of it. Reordering the queue IS the E-STOP path, so it is out of scope here and goes to
  A+B as a separate question.

## 3. The bound (what any one sleep tick may hold after an E-STOP is queued)

hold <= t_col + t_tail, where:
- t_col: the longest single solve unit between two yield points (one BVLS column, one fit block, one prune
  candidate);
- t_tail: the non-abortable tail of the half the refit is in (the commit write phase, or admission + T4
  `sign_resolve` + full-history solve). That is m BVLS columns over the kept units.

Pinned as a STRUCTURE in reds: at most one solve unit between yield points, and a tail with no yield point and
only the listed stages. Pinned as a NUMBER in a dated measurement row on the CI1 calendar slot: t_col and t_tail
at 137 units, flag off and on, on the cloud box and on Luan's machine. A pinned seconds value in a red would be
machine-keyed, so the number lives in the record with its platform key. Other work in the same sleep tick
(sleep consolidation and the rest of `Brain.tick`'s sleep branch) is NOT covered by this row and is named as
unmeasured.

## 4. Reds (intents; own commit before the build)

- Y0 abort_check None: refit results and growth_state_bytes are byte-identical to today (crc pin, as Gram S1).
- Y1 planted check true at the k-th BVLS column inside fit: `RefitAbandoned` is raised and caught. `_model` is the
  same object with the same beta bytes, the blob bytes equal the pre-tick blob, `refit_abandoned` is 1, and no
  ledger row is written.
- Y2 the same at a `heldout_prune` solve in the commit judging phase: no commit row, and the candidates stay PENDING.
- Y3 check true during the tail (planted from `sign_resolve`): the refit completes and the abort is honoured at the
  next yield point of the next refit, never mid-write.
- Y4 the yield-point count: with a planted slow `lsq_linear` (one sleep per call), the time from check-true to
  return is at most one call (structure, not wall).
- Y5 the daemon wiring: a queued EMERGENCY_STOP makes the check true; the peek never consumes or reorders the
  queue (queue contents byte-equal before and after).
- Mutant: remove the per-column yield point; Y1 and Y4 fail.

## 5. Questions for A+B

- Q1 Is the module-level token plus exception acceptable, rather than threading a callback through every solve
  signature? The token is the smaller diff and keeps `_bounded_solve`'s callers unchanged.
- Q2 `admission("pre")` runs before `fit` and its flip count is the caller's. Should a yield after it roll that
  count back (it needs a slot API), or record the flip as spent, disclosed?
- Q3 The T4 deposit (`sign_resolve`) runs AFTER `admit_percept`'s durable write, so it is in the tail. Move it
  before admission, on the staged model? That makes it abortable but reorders a signed T4 step, so it would need
  its own dated line. The alternative is to keep it in the tail and bound it in section 3.
- Q4 `refit_abandoned` in memory only (a restart forgets it), or carried in the blob? Carrying it in the blob changes
  state bytes, so it would need a blob-format line.
- Q5 The E-STOP queue order (section 2 residual) is a separate row, and its owner is not G3.

## 6. A+B round 1 (relay 2026-12-11 12:15Z): r1

A and B confirmed the direction with two HIGHs. The answers are folded below. They supersede the matching parts of
sections 2-5.

### 6.1 HIGH 1, the tail: measured; sign_resolve does NOT dominate; no reorder

Dev timing (grower-refit-estop-yield/README.md, script refit_phase_timing.py.txt): one base refit at 121 -> 152 units
takes 277.5 s on the idle cloud box. This is the same regime as G5's 137-unit / 417 s refit, but not G5's own
harness, which is not committed; disclosed. The non-abortable tail measures label_percept + admit_percept 0.008 s
and sign_resolve 0.294 s (10 BVLS calls, the longest 0.036 s). 99.9% of the refit sits in the abortable region, and
the longest single BVLS call there is 0.158 s (in fit). So:
- sign_resolve stays where it is, in the tail. No reorder and no amendment.
- The commit write phase (ledger rows + install) runs no solve. It is timed separately in the build.
- **Red Y6 (bound):** with E-STOP queued at a planted moment in each phase of this fixture, the refit returns within
  **2.0 s**, tail included. The red runs the fixture at reduced size so it can live in the suite (`timing` marker; a
  full-size run goes in the build record). The measured worst hold here is about 0.16 s + 0.30 s, so 2.0 s leaves
  4x margin for the busy box.

### 6.2 HIGH 2, replay equals live: refits are DERIVED FROM STATE, not replayed

Cited at PR 23 705dc644b:
- **Restart.** Brain construction (brain.py ~1969-1985) restores the substrate from the last saved growth blob
  (`load_growth` -> `restore_growth_state(blob, position=...)`). Ledger rows written after that blob's watermark are
  honoured at restart. The transition buffer is hydrated once at construction from the journal
  (`hydrate_transitions`; "construction-only and runs once", neurogenesis_engine.py ~822). The blob is written by
  `_save_growth` (brain.py ~5657).
- **Refits.** No journal replay re-runs a refit. A refit runs live only from `tick()` when
  `ticks % refit_every == 0` (neurogenesis_engine.py ~868), on whatever state is present.
- **So:** an abandoned refit that leaves the blob bytes, the ledger and the buffer unchanged is invisible to restart.
  The restarted engine equals a twin that never ran that refit. No write-ahead row is needed, and none is added: a
  row would itself be a durable write inside the abortable region.
- **Red Y7:** live engine A abandons refit k (planted check). Twin B runs the same history with refit k not due
  (the same tick count, check off, refit skipped by a test seam). Asserts: A's and B's `growth_state_bytes` are equal;
  A's and B's ledger rows are equal; and after a kill (drop A) and a restart (fresh engine, restore A's blob, hydrate
  the same journal) the restarted engine's next refit equals B's next refit byte for byte.
- Disclosed risk: tests/test_ng_snn_decide.py's persistence round trip already fails on f9492207b
  (restore_growth_state returns False on that fixture). Y7 uses the T4-sign fixture, whose round trip passes. If Y7
  hits the same refusal, it goes back to A+B; it is not worked around.

### 6.3 Answers

- **Q1:** thread the callback, default None, and no module token. `_bounded_solve(..., yield_check=None)`,
  `NGSNN.fit/prune_unearned(..., yield_check=None)` and `heldout_prune(..., yield_check=None)`, each called once per
  BVLS column, fit block or prune candidate. `_refit` passes `self.abort_check` only inside the abortable region; the
  tail calls pass None.
- **Q2:** `admission("pre")`'s effects are rolled back on an abort unless they are already durable. Code read
  (grower.py `slot`, ~862 and ~1000-1045): the standing slot's pre ask appends a reading (in memory). The FIRST pre ask of a
  process runs `_decide_mode`, which in restart mode writes ONE resync row to the ledger, and that row is durable.
  Proposal: the in-memory parts (readings, flip count, `slot_cause`) are rolled back. The resync row is a per-process
  row, written at the first pre ask whatever the refit's outcome, so it stays and is disclosed. The twin in Y7 also
  makes its first pre ask, so it writes the same row. **Q2' to A+B:** accept that, or keep the yield check unarmed
  on the one refit whose pre ask wrote the resync row (that refit then runs to the end once per process, a named
  exception to the bound)? Red **Y8**: a digest of the engine's state (blob bytes + in-memory refit fields + slot
  readings and counters) after an abort equals the digest before the refit, except `refit_abandoned` (and the resync
  row under the first option). A mutant that skips the rollback fails it.
- **Q4:** `refit_abandoned` is kept in memory only, plus one logged event line per abort
  (`[grower] refit abandoned: E-STOP queued (tick T, phase P)`). By 6.2 it is not needed for replay, so it is not in
  the blob.
- **Q5:** the stop-queue order is its own safety row, drafted separately (`estop-queue-order-DESIGN-1211.md`).
- The section 2 residual about the FIFO now points at that row.

### 6.4 Owed: every sleep-tick stage, measured on the busy box

`Brain._sleep_tick` (brain.py ~3799) runs these, in order: `grower.tick()` (this row); `_drives.tick("rest")`;
`_episode_consolidator.replay(steps=60)`; the `_plasticity` sleep block; `attractor.downscale_prune()` +
`attractor.accuracy(...)`; `buffer.replay(...)`; `_observe_self_sleep`. The daemon cycle also runs chat ingest
(learn_daemon.py step (2), `respond()` under a budget) between 20-tick cycles, so that holds the thread too. Each
stage's max hold, measured on Luan's machine under the usual load, is owed as a dated row before the build is
called done. Any stage over 2.0 s gets the same yield treatment or is named. None of them has been measured yet.

## 7. A+B CONFIRM r1 (relay 2026-12-11 12:24Z) and the build's reds (intents, committed before the build)

Q2' joint ruling: the yield stays armed and the resync row is kept and disclosed, provided the row is idempotent (it
records state that would be written anyway). If it is not idempotent, the arming question goes back to A+B. A (low):
the tail grows with L, so the dated measurement records L, and Y6 is re-checked once L passes about 1,000. The
queue-order row goes to the steps 6-8 owner, who owns acts, cockpit and the daemon loop.

**Build facts found while writing the intents, disclosed:**
- The refit has TWO abortable halves. Half 1 is `commit_percept`'s judging, up to its first write. Half 2 runs from
  after the commit through `prune_unearned`. A yield in half 2 keeps the commit, which is its own durable transaction
  (A12 order), so Y8's "before" for half 2 is the state just after the commit, not the state at the start of the refit.
- The pre ask can write more than the resync row. `_opening_rule` -> `_open` can also write an opening row at pre.
  One rule covers both. If the pre ask wrote any ledger row in this refit (ledger row count before vs after),
  the slot's in-memory state is KEPT, so it stays consistent with the durable row and the next refit's pre writes
  no second row. If it wrote none, the slot's in-memory state (readings, events, mode, allowance, spend, _last_k,
  _last_r, _c0, _resumed, the GrowthStop) is restored to its value before the ask. Rollback applies to the standing
  slot (`PerceptProblem`) only. Any other `admission` callable gets no rollback, disclosed.
- Q1 form. The callback is threaded as an explicit argument at the solve, `_bounded_solve(..., yield_check=None)`,
  once per BVLS column (and once before an unsigned closed-form solve). It reaches `_solve_beta` through the solving
  model's `yield_check` attribute. `_refit` sets that attribute on the model being solved (the retained model for the
  commit's judging, the fresh model for fit and prune) and clears it before every write and before the tail. There is
  no module-level or global state. `fit` / `prune_unearned` / `heldout_prune` signatures stay as they are.
- Daemon wiring. learn_daemon.py belongs to the steps 6-8 owner, so this build ships the engine API
  (`abort_check`, `refit_abandoned`, the log line) and a read-only helper, `grower.estop_queued(acts)`. The one wiring
  line in the daemon, and its red (r1's Y5), are handed to that owner.

**Reds** (tests/test_grower_refit_estop_yield.py):
- Y0: `abort_check` None gives a refit, blob bytes and trajectory byte-identical to today (crc pin as Gram S1, cloud
  platform), and `refit_abandoned` stays 0.
- Y1: check true at the k-th BVLS column in fit (half 2). `_model` is the same object with the same beta bytes, the
  blob bytes equal the pre-refit blob, no ledger row is written, `refit_abandoned` is 1, and the log line is printed.
- Y2: check true at a judging solve in `commit_percept` (half 1). No commit row is written, the due candidates stay
  PENDING, and the blob is unchanged.
- Y3: the tail is unarmed. A check that turns true once `prune_unearned` has returned does not abort; the refit
  completes. The next refit's first armed solve aborts.
- Y6: on the reduced-size fixture (`timing`), a check that turns true at a planted moment returns within 2.0 s,
  tail included. The full-size number is recorded with L.
- Y7: abandon, kill, restart. After the abort, the blob plus the ledger restored into a fresh engine with the same
  buffer gives a next refit equal, byte for byte, to a twin whose same refit was never asked.
- Y8 (per half): the digest (blob bytes + engine refit fields + slot state) after an abort equals the digest at the
  start of that half, except `refit_abandoned`. A mutant that skips the rollback fails it.
- Y9 (Q2', idempotent row): a pre ask that writes a row, then an abort, then the next refit gives exactly one such
  row, equal to the row the unaborted path writes.
- Y10 (Q2'): abort, restart, finish. The result equals a twin that wrote the row and completed normally.
- Y11: `grower.estop_queued(acts)` is true for a queued EMERGENCY_STOP and false otherwise, and the queue's contents
  and order are byte-equal before and after the peek.
- Mutant: drop the per-column call; Y1 and Y6 fail.

## 8. Build record (2026-12-11)

- `ng_snn`: `RefitAbandoned` and `_yield(check)`. `_bounded_solve(..., yield_check=None)` yields once before the Gram
  path and before every BVLS column after the first. `NGSNN.yield_check` defaults to None; `_solve_beta` passes it in
  and also yields once before the unsigned closed-form solve.
- `grower`: `commit_percept` disarms (`m.yield_check = None`) right before its first write. `estop_queued(acts)` is a
  read-only peek under the queue mutex. The daemon wiring line is owed by the steps 6-8 owner.
- `neurogenesis_engine`: `abort_check` and `refit_abandoned`. `_refit` wraps `_refit_once` and is unchanged when
  `abort_check` is None.
  - Half 1 arms the retained model for the commit's judging.
  - Half 2's rollback point is taken right after the commit, before the baseline append. It arms the fresh model for
    fit + prune and disarms it after `prune_unearned`.
  - The slot's state is captured before its pre ask and restored only if that ask wrote no ledger row.
  - The rollback restores `baselines`, `_pruned`, `slot_cause` and `_commit_pruned`, counts the abort and prints
    one line.
- Found while building, disclosed: the growth blob carries `ticks`, which the tick itself advances. Y8's digest
  therefore compares the blob without `ticks`, since a twin's tick advances it too.
- Reds tests/test_grower_refit_estop_yield.py: 10 pass (Y0, Y1, Y2, Y3, Y6 [timing, serial], Y7+Y10, Y8 mutant, Y9,
  Y11, and the no-per-column-yield mutant). The Y7/Y10 harness restart rebuilds from the ledger and the journal;
  the blob is compared before the kill. The blob round trip itself is the separate 19-field row.
- Related run (-n 4, not timing/pool): grower, Gram, full-history, gap4 step 11, T4 sign, T5 commit, growth stop
  wire, standing problem pause, ng_snn*: 135 pass. 2 fail, both pre-existing: five_arm, and the
  test_ng_snn_decide restore round trip (fails on f9492207b).
- Owed: the dated tail measurement with L recorded (Y6 re-check at L ~1,000); the Brain._sleep_tick stage holds on
  Luan's machine; the daemon wiring + Y5 (steps 6-8 owner).

### 8.1 A+B confirm of the build (relay 12:38Z) and adds

- Kept-row case (Q2'). Y9/Y10 cover an OPENING row written at the pre ask; the resync row is a different row, so
  the new red **Y12** covers it. After a lost-tail boot (restart mode), the first refit's pre ask writes the resync
  row and then the check fires in fit. The next refit leaves exactly one resync row, equal to the unaborted twin's.
  Abort, restart, finish: the resync and opening rows equal the twin that wrote the row and completed. 11 reds pass.
- `ticks`, cited (PR 23 59967b1fc). `ticks` is advanced only by `tick()` (neurogenesis_engine.py ~870), outside
  `_refit`. Its one decision read is the refit schedule, `ticks % refit_every` (~874), taken before `_refit` is
  called. Inside a refit it is only a label: the baseline, trajectory and refit-record rows (~1047, ~1195, ~1381),
  the slot's readings, and the commit and opening rows' "tick" (grower.py ~220, ~365, ~383, ~965, ~991, ~1033). So it
  feeds no decision inside the refit. It is left out of Y8's digest because an aborted run and its twin advance it
  identically, one tick per `tick()`. It is not left out because it is irrelevant to the schedule.
- Reachability. The yield is NOT reachable from the live daemon yet. It waits on the steps 6-8 owner's wiring line
  (`b.brain.grower.abort_check = lambda: GR.estop_queued(acts)`) and red Y5. Y7 is re-run once the 19-field restart
  row lands, because the blob round trip is that row's subject.

Dated line, 2026-12-11 ~14:35Z: Y7 RE-RUN after the restart-state row (PR 23 e686a8020, design
grower-restart-state-DESIGN-1211.md sec 11-12). The existing Y7/Y10 red still passes. Y7 as written here (blob
plus ledger restored into a fresh engine) is now a red of its own:
`test_Y7_blob_round_trip_after_the_restart_state_row`. After the abort at refit 140, the restored engine's next
two refits equal, byte for byte, those of the twin whose refit 140 was never asked (twin cut at the kill). It
passes in the cloud and needs no machine run.
