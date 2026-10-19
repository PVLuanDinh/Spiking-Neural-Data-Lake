# hot-skills lane report (2026-10-19)

Route: `route: fix -> implement (context: SNDL lane)`. Skills run: hub, implement, code-style. Task-tracking tools (TaskCreate) absent; steps tracked in notes. STEP 0 done: POLICIES P2/P3/P5b + cross-cutting read; graphify query run; `graph-exists "save npz skill arrays uncompressed" --root <worktree>` run, only hit was the function being edited (no new def added). Worktree verified: `snn_data_lake.__file__` = this worktree; HEAD was d639bb87.

## Change (commit 38dd9e87)
`sleep/nightly_skills.py::save`: three `np.savez_compressed(` -> `np.savez(` (option a; smallest). Docstring sentence on line 47 updated. `load` unchanged (`np.load` reads both).
Option (b) skip-unchanged not done: needs a dirty flag across Domain/_NightKB and gains nothing once zlib is gone.

## Counts / size (small-config, 4 domains, one save(), `.lane-tmp/measure.py`)
- `zlib.compressobj` calls per save: 58 -> 0
- skills/*.npz total: 3,225,840 -> 3,369,518 bytes (+4.5%) on this synthetic (random-filled) state. Real trained state compresses differently; production size change NOT measured.

## Proof
- New `tests/test_nightly_skills_savez.py` (2 tests): (1) save writes only ZIP_STORED members; save->load restores arrays, rng state (keys, pos, gauss), tr_pos, competence/visits/baseline/registered exactly. (2) a file set written by the OLD call (savez_compressed, asserted ZIP_DEFLATED) loads with new code, and re-saving gives bit-identical arrays.
- rc: new tests PASS on new code (rc=0). Both FAIL on old code (red check run): storage-method assert.
- `tests/test_episode_durability.py`: rc=1 BEFORE and AFTER, same single failure `test_recall_reaches_past_working_memory` (episode `when` 615 != 0, durable-recall mismatch). Not caused by this change (identical on d639bb87 code). Cause not investigated. Possibly related to the borrowed `_native` below; unverified.

## Could not verify / deviations
- (SUPERSEDED by round 2 below: the borrowed pyd was replaced by the correct int3 build.) `src/snn_data_lake/_native.cp314t-win_amd64.pyd` is absent from the fresh worktree (gitignored build artifact; import of nightly_skills fails without it). I copied it read-only from `lanes/sndl-f2-pfc-1018` (native source differs there by a Rust module rename pfc/prefrontal_executive). Untracked/ignored, not committed. Did not build (battery load).
- No wall-clock claim made. test_episode_durability's ~50 s zlib share not re-timed.
- `board.py claim --ttl` is not supported by agent-board/scripts/board.py; claimed without it (claims #1, #2, thread HOTFIX).
- selfchecks of nightly_skills `main()` not run (not named; run_selfchecks is banned this window).

## Debt named
The learned arrays still live in `<home>/skills/*.npz` written by direct `np.savez`, outside brain_lake.bin and outside save_state (P4b: module docstring fact 3). Moving them is owner P4b work; not touched. Uncompressed files make that store ~4.5% larger on disk on the synthetic state.

## Round 2 (lead): re-run with the correct _native
Lead replaced the borrowed pyd with the int3 battery build; sha256 `f2108fbfba31...7f8b` confirmed (`sha256sum`). `snn_data_lake.__file__` = this worktree. NORD_HOME = `.lane-tmp/nh2`.
Runs (OMP/MKL=1, `--no-cov -p no:cacheprovider`, rc captured directly). HEAD = e89f8686 (code = 38dd9e87); BASE = nightly_skills.py from d639bb87 (HEAD~2), all else equal.

| test file | BASE (d639bb87 code) | HEAD |
|---|---|---|
| tests/test_nightly_skills_savez.py | rc=1 (both tests fail, as designed: old code compresses) | rc=0 |
| tests/test_episode_durability.py | rc=1, `test_recall_reaches_past_working_memory` | rc=1, same test |

Answer: `test_recall_reaches_past_working_memory` STILL FAILS with the correct pyd, identically at BASE and HEAD (assertion at test_episode_durability.py:150: durable episode `what` JOINT_ELBOW_FLEX_ROTATE(-6deg) != ENGAGE, `when` 615 != 0). So the borrowed pyd was not the cause and my change is not the cause. It is a pre-existing failure at d639bb87; root cause not investigated. The file's other tests did not fail.
Working tree restored after the BASE run (`git checkout`), clean apart from `.lane-tmp/`.
