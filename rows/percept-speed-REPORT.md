# percept-speed-1019 REPORT

STATUS: code changes made and verified in the worktree, UNCOMMITTED. The shell refused every `git` command in this
session (PreToolUse deny hook `Bash(git:*)`), so no commit, no board result post, no claim release. Lead must commit.
Changed files: `src/snn_data_lake/faculties/vsa_reasoning.py`, `src/snn_data_lake/faculties/empowerment.py`
(board claims #4204 empowerment.py, #4208 vsa_reasoning.py still held, 4h TTL).
Suggested messages (one per commit):
- `perf(vsa): cache hv(label) atomic spike codes; rng.choice calls 1,026,892 -> 57,164 on a 300-tick L1C cell, cell digest bit-identical`
- `perf(empowerment): share predict calls across action-sequences with a common prefix; JEPA predict calls 39,965 -> 32,415 on a 300-tick L1C cell, cell digest bit-identical`

## Finding
The four slow tests are 8 seeds x arms of `_l_cell` = whole-brain `make_brain` + 800 `tick()`. No cross-test duplicate
arm (ORACLE_PREVCAT / NEUTER_PERCEPT+SYNTH / LIVE+L1C+L1C_CTRL / CAP1,CAP16,+SHUF are all distinct), so no
module fixture can share a brain. cProfile of LIVE seed 0 (59.6 s, 1 thread): `jepa_world_model._predict_pre` 10.7 s
cum (1.7M pure-Python `dot`), `vsa_reasoning.hv` 5.5 s cum (2.56M `rng.choice`), `episode_consolidation._settle` 4.0 s,
mujoco `mj_step` 3.9 s. Scripts: `.lane-tmp/prof/` (cell.py, parity.py, cnt.py, cnt_old.py).

## Changes
1. `hv(label)`: pure in `label` (crc32-seeded) -> per-process cache, returns a copy. `random.Random.choice` calls
   1,026,892 -> 57,164 (L1C seed 1, 300 ticks; hv calls 1959 both).
2. `Empowerment.empowerment`: sequences sharing an action prefix reuse its `predict` result (memo per z0).
   `JepaWorldModel.predict` calls 39,965 -> 32,415 (-19%), same cell.

## Parity
`.lane-tmp/prof/parity.py`: sha256 of the full `_l_cell` result dict, old behaviour vs new, L1C seed 1, 300 ticks:
both `7822dc2c5434521103cdd58fa03e8187015bc041828b14f56cc48240a4203438` (identical; unchanged after change 2 as well).
Direct check: `hv(l)` equals the reference draw for 3 labels; mutating a returned code does not leak into the cache.
Self-checks rc=0: `python -m snn_data_lake.faculties.vsa_reasoning`, `python -m snn_data_lake.faculties.empowerment`.
Tests: `tests/test_vsa_structure_mapping.py` passes; `tests/test_real_percept_stream.py` rc=0 (4 passed, 4 skipped).
"Before" pytest run was not made (old code not restorable without git); the digest comparison is the before/after proof.

## Could NOT verify
- The 4 target tests SKIP here (`_require_the_live_packs`: real perception packs absent in this worktree, `unified=False`),
  so their asserts did not run. Digest parity on the cell is the proof; re-run on a machine with the packs.
  Side finding: they skip only AFTER computing every arm, so a pack-less clone pays the full cost for nothing
  (checking `unified` on one cheap cell first would avoid it; not changed, not requested).
- No wall-clock claim (no `resource:timing` claimed; machine loaded). The durations from the 8-thread run are of skipped tests, not a speedup.
- Not done: JEPA `_predict_pre` pure-Python matvec, the largest remaining cost (10.7 s/cell). numpy matmul changes float
  summation order, so it is not bit-identical. Only a P5b Rust candidate after all six criteria are recorded; not built.
  Criteria status: 1 hot (neuter not yet run), 2 python-bound yes, 3 coarse boundary borderline (per-call matvec is small; batching a whole
  rollout would be needed), 4 charged (not measured), 5 python fix done first (memo, -19%), 6 parity oracle = cell digest.
