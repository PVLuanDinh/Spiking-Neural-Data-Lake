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
