# OG1-0B-DRV report (lane og1-0b-drv, branch `claude/og1-0b-drv-1023`, base 52ede17e)

Law: Amendment A8 (`specs/022-unified-brain-arc/evidence/og1-organoid-stream.md`, last section). Brief:
`lanes/og1-1023.STAGE0B-BUILD-BRIEF.md`, section og1-0b-drv.

## What landed

| Commit | What |
|---|---|
| 9c872e8e | SKELETON (posted #4782): `tools/og1_sort.py`, `tools/og1_sort.lock`, `rows/og1_sort.lock.in` |
| 2d8f288a | review fold 1: refusal contract, seeded SI, NaN-safe motion, rel_x/rel_y map, `REPORT.md` |
| 47db2598 | polish iteration 2: `VramMeter` (device-polled), GPU-free pre-gates, `rel_z` refusal |
| d8d64cf1 | polish iteration 3: `VramMeter` seam, CPU reds for `sort_file`'s refusal half |
| 08d75098 | comment and REPORT simplification; proposed CHANGELOG line |
| 27c90b7b | round-1 RESULT (#4833): REPORT results + PATCH.diff |
| 68f6f832 | ROUND 2 (ruling #4848): C0 sidecar `tools/og1_sort_c0.json`, `pin_c0`/`pin_final`, `refused:c0`/`gpu`, `vram_poll_error` (N1), `tools/og1_sort.lock.in` shipped (N2) |
| 5838fbbc | round-2 review fold: self-check independent of the live sidecar; `main` pin-dict reds |
| (last) | `rows/PATCH.diff` (`git diff 52ede17e 5838fbbc`; it cannot contain itself) and the results below |

`tools/og1_sort.py`:
- argparse subcommands `self-check`, `sort <raw> <out>`, `c0 <out>`, `control <out>`. Exit 0 = done,
  `EXIT_REFUSED` = 3 = refused, and any other code is a crash (A8 section 11: INSTRUMENT REFUSAL).
- Pinned `isi_violation_fraction(spike_samples, rate)` = `count(diff < round(0.0015*rate)) / (n-1)`. It is NaN for
  n < 2 and raises ValueError on an unsorted train. A same-sample duplicate (diff 0) counts as a violation.
  `firing_rate_hz(n_spikes, n_samples, rate) = n_spikes / (n_samples / rate)`.
- **Two pins (ruling #4848, round 2).**
  - `pin_components()` gives four sha256 digests:
    - the script bytes and the lock bytes, both with CRLF normalised to LF (ruling #4789);
    - the canonical JSON of `PARAMS` (sorted keys, `allow_nan=False`, compact separators);
    - the canonical JSON of the C0 sidecar `tools/og1_sort_c0.json`'s values.
  - `pin_c0()` = sha256 of the script, lock and params digests, each followed by `\n`, in that order.
  - `pin_final()` = the same over those three plus the sidecar digest.
  - C0 records `pin_c0`; the control, the bridge and `sort` record `pin_final`.
  - **The C0-set values (`C0_KEYS` = `batch_seconds`, `drift_bound_um`) are NOT in PARAMS.** They live in the
    tracked sidecar, which ships with both values `null`. Only the integrator's addendum commit writes it, after
    panel and owner approval. Writing it moves `pin_final` only; any script or lock byte still moves both pins.
  - **`pin_c0` never reads the sidecar** (`pin_components(c0=None)` adds no sidecar digest), so C0 runs whatever
    state the sidecar is in. For the `c0` subcommand, `main` hands `run_c0` only `params` and `pin_c0`. For
    `sort` and `control`, it reads the sidecar ONCE and computes `pin_final` from those same values.
    `pin_final(c0=...)` takes loaded values only, and calls `load_c0()` when given none.
  - `load_c0()` raises ValueError on a malformed sidecar (keys other than exactly `C0_KEYS`), which is a crash.
    `require_c0()` refuses `c0` unless both values are floats from A8's sets:
    - `batch_seconds` in {4.0, 2.0, 1.0};
    - `drift_bound_um` in {5.0, 10.0, 20.0, 40.0}, which is `PARAMS["drift_bound_choices_um"]`. A8.5's doses are
      {0, 2.5, 5, 10, 20}, plus 40 only if all up to 20 pass, and bound - 2.5 <= 0 is CONTROL FAIL.

    A JSON `true` (== 1.0), an int or a string in a well-formed sidecar is `refused:c0`. A sidecar FILE that
    is malformed (wrong keys) or carries NaN/inf is a crash: `load_c0` or `pin_final`'s canonical JSON
    raises, which A8 section 11 counts as INSTRUMENT REFUSAL. For `sort`, `main` clears the earlier hand-off
    BEFORE it reads the sidecar, so even that crash leaves no stale verdict. The float-only rule also keeps
    one spelling, so `pin_final` cannot depend on how the integrator typed the number.
  - **Self-check never compares against the live sidecar.** Every pin red is built from explicit null or
    set values. Measured: the self-check is green with the shipped null sidecar, with `{2.0, 10.0}` and with
    `{4.0, 40.0}` written into a copy. So writing the approved addendum cannot turn the hashed script's own
    check red.
  - `PARAMS` stays a pure literal dict, because og1-0b-ing reads it with `ast.literal_eval`.
- **Hand-off (A8 section 4).**
  - `sort.npz` holds:
    - `unit_id` int64;
    - `spike_samples` int64: all units concatenated, each unit ascending;
    - `spike_counts` int64: the split;
    - float64 `x_um`, `y_um`, `isi_violation_fraction`, `firing_rate_hz`, `snr`, `amplitude_cutoff`,
      `presence_ratio`.
  - `sort.json` holds:
    - `status`: `sorted`, or `refused:<gate>` with gate `c0`, `map`, `gpu` or `g3`;
    - `rate_hz`, `n_samples`, `motion_peak_um`, `g3`, `pin_final` (round 2: was `pin_hash`);
    - `peak_vram_mib` (A8 section 4's per-file peak VRAM) and `vram_baseline_mib` (beyond A8: the device's
      used memory at meter entry; see `VramMeter`);
    - `vram_poll_error` (round 2, review N1 #4846): null, or the error that stopped the VRAM poller, in which
      case `peak_vram_mib` is a lower bound;
    - `units`: `unit_id` plus the same floats, written through Python `json` repr, with NaN written as `NaN`.
  - **A refused hand-off has no units, NaN for the numeric per-file values it never computed, and `g3: null`
    when G3 never ran. `refused:c0`, `refused:map` and `refused:gpu` happen before any CUDA context opens, so
    their VRAM fields are NaN too. Readers check `status` first.**
  - `sort` deletes any earlier `sort.json`/`sort.npz` in `<out>` before it starts, so a crash cannot leave a
    stale verdict.
- **Peak VRAM, one definition: `VramMeter`.** This is a module-level context manager, so `sort` and ctl's C0
  and control all use the same meter.
  - `vram_baseline_mib` = the device's used memory at entry. The first `mem_get_info` call initialises CUDA,
    so this process's context is included.
  - `peak_vram_mib` = the maximum device used memory, polled with `torch.cuda.mem_get_info` every 0.1 s during
    G3 + KS4 + motion + analyzer, and read once more at a clean exit (skipped after an exception, so a sticky
    CUDA error cannot mask the real crash). The sort venv has no NVML.
  - `peak_vram_mib` is absolute device-wide used memory: it counts other processes and this process's CUDA
    context. C0's batch rule (card total - 1 GB) compares against it, with the card otherwise idle under
    `resource:gpu`. `peak - baseline` excludes the context, so it is not comparable with the smoke's nvidia-smi
    delta below, which included it.
  - **Why a poller:** Kilosort 4.1.7 calls `torch.cuda.reset_peak_memory_stats()`
    after every stage (`kilosort/utils.py:266`, through `log_performance(reset=True)`). So torch's
    `max_memory_reserved()` at the end covers only the last stage. Torch's counters also miss the CUDA context
    and any memory allocated outside torch.
  - **Known ceiling:** a spike shorter than 0.1 s, between two polls, is missed. If C0's batch rule ever sits
    within one poll's growth of the limit, the upgrade is an allocator callback.
  - **Measured on the GPU** (a `VramMeter`-only check with no KS4 call, under `resource:timing` #4824 and `resource:gpu` #4825):
    - inside a `VramMeter` block, a 1 GiB torch tensor was allocated, freed, and then
      `reset_peak_memory_stats()` was called, mimicking KS4;
    - `baseline` = 1,165.4 MiB, `peak` = 2,227.4 MiB, so +1,062 MiB was caught;
    - torch's `max_memory_reserved()` read 0.0 MiB afterwards.
- **SpikeInterface post-processing is reproducible under one pin.** `PARAMS["seed"]` (20261023) reaches every
  random draw SpikeInterface makes AFTER the sorter:
  - `create_sorting_analyzer(seed=)`: sparsity's main channel;
  - `random_spikes`;
  - `noise_levels(random_slices_kwargs)`: the SNR denominator;
  - the motion noise estimate, through SI's per-recording `noise_level_mad_raw` cache. `compute_motion` takes
    no seed; it reads the cached property back (`preprocessing/motion.py:361`, `core/recording_tools.py:546`).

  Measured: two CPU runs of `preprocess` + `motion_peak_um` + `unit_table` on the same toy GT gave bit-identical
  `motion_peak_um`, `snr`, `x_um` and `amplitude_cutoff`. **Kilosort4's own GPU determinism is NOT claimed.** The SI
  wrapper seeds numpy and torch, but GPU kernels may still differ between runs; A8 (m)'s "first completed verdict
  binds" does not rely on it.
- Plug-in points for og1-0b-ctl raise `NotImplementedError`: `control_g3(recording, probe, pin)`, `run_c0(out, pin)`
  and `run_control(out, pin)`. Each docstring states the contract and names the helpers to call, so that C0 and the
  control measure the instrument `sort` runs:
  - `control_g3` sorts through `run_kilosort4` (in its own `tempfile` dir);
  - `run_c0` records `pin_c0` and uses `preprocess` + `motion_peak_um`,
    `run_kilosort4(recording, folder, PARAMS, <candidate batch_seconds>)` and `VramMeter`. It returns
    `vram_poll_error` with its peak: a non-null one makes the peak a lower bound, so it cannot clear a batch;
  - `run_control` records `pin_final`, refuses through `require_c0` first, and uses `run_kilosort4` with the
    sidecar's `batch_seconds`, `unit_table`, `motion_peak_um` and `VramMeter` (peak VRAM with its
    `vram_poll_error`).

  The save-first rule for synthetic recordings is stated once, in `run_kilosort4`'s docstring.
- **The `sort` pipeline:**
  1. C0 sidecar check (`require_c0`), BEFORE the raw file is opened (A8 section 5: no raw byte before the C0
     addendum): `refused:c0`, with `rate_hz` and `n_samples` NaN.
  2. NWB: SpikeInterface `read_nwb_recording`, with `hdf5plugin` imported first.
  3. Electrode map `channel_map()`: `recording.get_channel_locations()`, which SI builds from the electrodes
     table's `rel_x`/`rel_y` ONLY (`nwbextractors.py:885-891`). With no probe, or with `rel_z` present
     (`has_3d_probe()`; SI would silently drop z), the file is `refused:map` (see hazard 4).
  4. `cuda_ready()` (`torch.cuda.is_available()`, which opens no context): `refused:gpu` with no device (round 2,
     ctl note #4847: a clean refusal instead of a crash).
  5. Inside `VramMeter`: G3 (`control_g3`); a fail gives `refused:g3`.
  6. `run_sorter("kilosort4")`.
  7. Bandpass 300-4000 Hz + global median reference.
  8. `compute_motion` (preset `dredge_fast`; it runs SI's `estimate_motion`) in x and in y. The peak |displacement|
     is NaN if any value is NaN, so a non-finite estimate can never pass (j).
  9. Analyzer (sparse, 500 random spikes).
  10. `analyzer.compute("unit_locations", method="monopolar_triangulation")` (SI's default; A8 calls it
     `compute_unit_locations`).
  11. `snr`, `amplitude_cutoff` and `presence_ratio` from SI's `quality_metrics`, iterated from
      `PARAMS["quality_metrics"]`. `amplitude_scalings` is computed, so `amplitude_cutoff` avoids SI's
      deprecated `spike_amplitudes` fallback, which goes away in 0.106.0.
  12. ISI and FR from the pinned functions.
  13. Hand-off.
- **Drift correction OFF:** `nblocks=0` (KS4 4.1.7's switch, `kilosort/datashift.py:194`) and `do_correction=False`
  (SI 0.105.3's wrapper, `sorters/external/kilosort4.py:380`) are both pinned, so neither layer can turn it back on.
  The GPU smoke's KS4 log confirms it.
- **The sidecar's values are `null`** until the C0 addendum pins them (A8 section 5's rules). `sort` refuses
  (`refused:c0`, exit 3) while any value is null, so no real file can be sorted before C0.
- **`amplitude_cutoff` on short units:** on a 20 s toy it read NaN for all 5 units, and on 60 s it read 0.0. SI
  needs enough spikes for its amplitude histogram. A NaN fails that unit only, under (i) (A8). It is disclosed so
  C0's presence-ratio and quality counts are read with it in mind.
- **Spikes past the recording end:** `create_sorting_analyzer` wraps such a sorting in `RemoveExcessSpikesSorting`,
  but the hand-off trains come from KS4's sorting with no excess-spike removal (only sorted ascending). (d) on the main-venv side refuses them; they are not
  dropped silently here.

## The sort venv and the lock

- `uv venv --python cpython-3.12.13 D:\AI-project\.venv-sort` (uv 0.11.21).
- Input `tools/og1_sort.lock.in` (round 2, review N2: it ships beside the lock; it was `rows/og1_sort.lock.in`):
  `spikeinterface[preprocessing,postprocessing,metrics,comparison,generation,sortingcomponents,tridesclous2]==0.105.3`,
  `kilosort==4.1.7`, `torch==2.14.1+cu130`, `hdf5plugin`, `pynwb`, `h5py`.
- Compile: `uv pip compile tools/og1_sort.lock.in --generate-hashes --python-version 3.12 --python-platform windows
  --extra-index-url https://download.pytorch.org/whl/cu130 --index-strategy unsafe-best-match -o tools/og1_sort.lock`.
  uv's header omits the `--extra-index-url`; it is needed to resolve `+cu130`, so the `.in` records both flags in a
  comment line. Round 2 re-compiled from the moved `.in`: the lock changed ONLY in its `-r`/header path comments,
  and all 67 pins and hashes are identical.
- Install: `uv pip sync --python D:\AI-project\.venv-sort\Scripts\python.exe --extra-index-url
  https://download.pytorch.org/whl/cu130 --index-strategy unsafe-best-match --require-hashes tools/og1_sort.lock`.
- 67 pins. Key ones: torch 2.14.1+cu130, numpy 2.5.4, numba 0.68.0, faiss-cpu 1.15.1, hdbscan 0.8.44,
  hdf5plugin 7.1.0, pynwb 4.2.0, h5py 3.16.0. `KS4.is_installed()` and `Tridesclous2.is_installed()` are both True;
  torch sees CUDA, capability (12, 0).
- **Gate (f)'s freeze normalisation.** The uv venv has **no pip** (`python -m pip` -> "No module named pip"), so
  `pip freeze --all` cannot run inside it. Use `uv pip freeze --python %OG1_SORT_VENV%\Scripts\python.exe`
  (or `importlib.metadata` in that interpreter). Normalise each side to the set `{canonical(name)==version}`,
  where `canonical` = lowercase with runs of `-_.` replaced by `-` (PEP 503); for the lock, keep the lines
  that start with an alphanumeric and contain `==`, and drop the ` \` continuation. Measured: 67 == 67,
  sets equal. No pip, setuptools or wheel is installed, so `--all` adds nothing.

## CPU dev check of the non-GPU sort halves (not part of self-check, not evidence)

On a tiny CPU GT (`generate_ground_truth_recording`, 16 ch on a 4-column 35 um grid, 10 kHz, 20 s, 5 units, seed 1),
with the GT sorting standing in for KS4: `preprocess`, `motion_peak_um`, `unit_table` and the hand-off ran end to
end (5 units, FR 13.95-15.85 Hz, SNR 8.9-27.5, ISI fraction 0). **`motion_peak_um` read 59.6 um on a recording
with NO drift.** On a 16-channel toy that is estimator noise, not a result. But it is exactly what C0's
estimator-recovery check (every planted dose recovered within 2.5 um) must decide on the real geometries. If the
pinned preset cannot recover dose 0 within 2.5 um, the result is CONTROL FAIL; it is not a reason to retune after
seeing data.

## GPU smoke (brief step 5): PASS

The ONE smoke ran under `resource:timing` (#4795) and `resource:gpu` (#4796), both released after it (#4800, #4801).
The kill switch was checked first: no OG1-STAGE1 RESULT was on the board. Script: `D:\AI-project\lanes\og1-0b-drv-scratch\ks4_smoke.py`
(untracked; it imports `og1_sort` and calls the then-3-argument `run_kilosort4` with the shipped PARAMS, plus
`batch_seconds = 2.0` for the smoke only. Since round 2 the call is `run_kilosort4(rec, folder, PARAMS, 2.0)`, so the
script as kept is historical).
- Input: synthetic `generate_ground_truth_recording`, 1,020 channels (30 columns x 34 at 35 um), 10 kHz, **120 s**
  (the brief's ceiling is 10 min), 300 GT units, noise 2.2, seed 20261023.
- **Result:** exit 0. torch 2.14.1+cu130 on an RTX 5070, capability (12, 0) = sm_120. KS4 ran in 235.8 s and returned
  282 units. The KS4 log shows `kilosort.datashift INFO nblocks = 0, skipping drift correction`.
- **Peak VRAM:**
  - torch `max_memory_reserved` = 4,838 MiB. **CORRECTION (iteration-2 review): this is NOT KS4's peak.** It covers
    only the last stage, because KS4 resets torch's peak counters after every stage (see `VramMeter` above);
  - nvidia-smi 1 Hz peak = 6,754 MiB device-wide, against a 1,525 MiB idle baseline: **+5,229 MiB**, which
    includes the CUDA context;
  - torch `max_memory_allocated` read 41.3 MiB, which does not credibly cover KS4's peak, so it is not used.
  - **The honest peak for this smoke is nvidia-smi's: 6,754 MiB device-wide, +5,229 MiB over the idle
    baseline.** `sort` records the device-wide figure through `VramMeter`.
  - The smoke ran on the skeleton's script. Later commits changed neither the KS4 call path nor its params, but
    they moved the pin, so the smoke is a toolchain and VRAM check, not a run under any shipped pin (`pin_c0`/`pin_final`).
- **Finding:** `run_sorter("kilosort4", rec)` on an in-memory GT recording REFUSES ("This recording is not
  serializable and so can not be sorted", `basesorter.py:153`). `rec.save(format="binary")` (39.1 s here) fixes it.
  A raw NWB recording is file-backed, so `sort` is unaffected; C0 and the control are (told to og1-0b-ctl, #4799).
  The first smoke attempt died on this before any GPU work, so the board count of KS4 smokes is one.

## Rows for the integrator

- **D6, P4c:** `tools/p4c_ungoverned_baseline.json` +1 for `tools/og1_sort.py` (`zones.tools` +1, `total` +1, path
  inserted in sorted order into `paths.tools`). `p4c_ratchet --assert` reds in this worktree until then (expected).
- No `run_selfchecks.py` or `__init__.py` row from this lane: gate (f) and its reds are og1-0b-ing's.
- **CHANGELOG (proposed Unreleased line, for the push commit; this lane does not edit CHANGELOG.md):**
  "Add `tools/og1_sort.py`, the Stage 0b sorter: Kilosort4 4.1.7 with drift correction off, run in its own hashed
  CPython 3.12 env (`tools/og1_sort.lock`). It writes a pinned hand-off (`sort.npz` + `sort.json`), refuses a file
  until the C0-set values are approved (`tools/og1_sort_c0.json`), without a 2-D map, a CUDA device or a passing
  G3, and records device-wide peak VRAM."

## Hazards found (for og1-0b-ing and the integrator)

1. **CRLF changes the pin. RESOLVED** by integrator ruling (2), #4789. Git warned "LF will be replaced by CRLF the
   next time Git touches it" for `tools/og1_sort.py` and `tools/og1_sort.lock`. `pin_components()` now hashes both
   files with `b"\r\n"` replaced by `b"\n"` (`_lf_bytes`), and the self-check plants CRLF copies of the script and
   the lock and asserts an equal pin for each. The ingest-side recompute must do the same.
2. **The brief's env recipe imports main's package. RESOLVED** by integrator ruling (1), #4789. With
   `PYTHONPATH=$(wslpath -w <wt>/src)` and `WSLENV=...PYTHONPATH/l`, `snn_data_lake` resolved to
   `D:\AI-project\spiking-neural-data-lake\src`: the `/l` flag re-translates an already-Windows path. Both
   `PYTHONPATH=<wt>/src` with `/p` and the ruling's `PYTHONPATH=<wt>/src` with `/l` resolved to the worktree
   (checked with `snn_data_lake.__file__`; the scored verify below used the ruling's form).
3. **ctl changes the pin.** Any edit to `og1_sort.py` (ctl's c0/control included) moves both `pin_c0` and
   `pin_final`. C0 must run on the final composed script (ruling #4797), and ctl drops its own
   `_c0_script_bytes` line-stripping and calls drv's `pin_c0`/`pin_final` (ruling #4848).
4. **og1-0b-ing's (l) should require `rel_x`/`rel_y`.** SI builds the map from those columns only
   (`nwbextractors.py:885-891`), so an x/y-only file would pass (l) and then be `refused:map` by `sort`.

## Scored verify (OG1-0B-DRV)

Commands (worktree root):

    .venv-lake\Scripts\ruff.exe check tools/og1_sort.py
    .venv-lake\Scripts\ruff.exe format --check tools/og1_sort.py
    .venv-lake\Scripts\python.exe -c "import ast; ast.parse(open('tools/og1_sort.py', encoding='utf-8').read())"
    D:\AI-project\.venv-sort\Scripts\python.exe tools/og1_sort.py self-check

Results at 5838fbbc (round 2; the last commit after it touches `rows/` only, so the pins are unchanged):
- Env: the integrator's recipe, `PYTHONPATH=<wt>/src` with `WSLENV=PYTHONUTF8:PYTHONPATH/l`;
  `snn_data_lake.__file__` = `D:\AI-project\lanes\sndl-og1-0b-drv-1023\src\snn_data_lake\__init__.py`.
- `ruff check`: "All checks passed!".
- `ruff format --check`: "1 file already formatted".
- 3.14t `ast.parse`: "ast ok 3.14.6".
- `self-check` in the sort venv: "og1_sort self-check: green; pin_c0
  d484ee8fa29637a991a6082143c5bb7b76e1558ab10832c50a7a0f85a5d458a4; pin_final
  15b6b2f024bbc0d60c8ea8d04fef3646052d315e0073b7232766fa1ae88639c7" (shipped null sidecar), rc 0. It imports neither
  SpikeInterface nor torch.
- `tools/instrument_guard.py`: "gate OK", 15 of 15 reds, 9 of 9 rule tags.
- Mutation checks on copies of the tool, every planted defect killed:
  - round-2 iteration 1: 7 + 3, covering the vacuous `pin_c0` red, bool acceptance, gpu, c0-after-read and
    `pin_final` ignoring c0;
  - iteration 2: 6, covering `pin_final` = `pin_c0` in `main`, values that differ from the hashed ones, a sidecar
    re-read, c0 reading the sidecar, `pin_c0` reading the file directly, and no stale-clear in `main`.
- Self-check green with the live sidecar set to `{2.0, 10.0}` and to `{4.0, 40.0}` (copies).
- Round-1 numbers (08d75098) are superseded: `pin_hash` 1e61ae4d... no longer exists.
- **Dropped from the gate list, per the brief:** `p4c_ratchet --assert`, which reds here until D6's baseline +1.

## Round 2 process (ruling #4848, review #4846, ctl note #4847)

- **KILL SWITCH FIRED during round 2:** og1-acc posted OG1-STAGE1 RESULT overall FAIL (#4854, 17:01), seen at
  the iteration-2 smoke's claim check. Per the brief (STOP: commit, post state, wait):
  - the `resource:gpu`/`resource:timing` claims taken for that smoke (#4861/#4862) were released at once
    (#4863/#4864), with no GPU work run under them;
  - nothing after that point touched a GPU.
- **Steps not run, and why:**
  - polish-code iteration 2's smoke delegation: denied by the permission classifier after the kill switch;
  - polish iteration 3 and finalize phases 2-5 (simplify-docs, update-changelog, self-improve, ship): stopped
    by the kill switch.

  The code is complete against #4848 (1)-(3) and the owners list. The last CPU verify above is green, and the
  iteration-1 smoke was 4/4.
- **Round-2 review:** two polish iterations, each with 6 internal reviewers (no Codex). Iteration 1 found and
  fixed:
  - the vacuous "sidecar edit leaves pin_c0" red;
  - `pin_c0` reading the sidecar;
  - bool/int/off-list sidecar values accepted;
  - c0 refusing only after the raw file was opened.

  Iteration 2 found and fixed:
  - the self-check depending on the LIVE sidecar (a P1: an addendum writing `{2.0, 10.0}` would have turned it
    red and forced a C0 re-run);
  - `main`'s pin dict being untested;
  - a stale hand-off surviving a bad-sidecar crash;
  - `poll_error` missing from the ctl docstrings.
- **Relays:** contract to og1-0b-ing #4858; to og1-0b-ctl #4859, corrected by #4860 (`pin_final` takes loaded
  values only).

## Process disclosures

- **Skill chain:** hub, then implement, code-style, python-patterns, finalize, polish-code (3 iterations, each with
  6 internal reviewers), evaluate-findings, apply-findings, smoke-test, simplify-docs, update-changelog and
  self-improve.
- **Codex peer review was skipped** in every review-code run, because lanes never use Codex (observation 2617).
- **polish-code hit its iteration-3 hard cap with structural changes.** No human answers in a lane, so the safest
  default was taken: stop and accept (observation 2618). Iteration 3's own changes were smoke-tested (4/4 green,
  including the GPU `VramMeter` check) and verified above, but no fourth review pass ran on them.
- **`/ship` was not run:** it pushes and opens a PR, and the brief forbids lanes from pushing. The commits are
  local on `claude/og1-0b-drv-1023`.
- **CHANGELOG.md was not edited:** the line is proposed above for the push commit.
- **`graphify update .` was not run:** the code is on a lane branch, not on main; it belongs to the promotion.
- **Brief-path graph-exists:** run before writing the tool (ISI/FR, pin hash, hand-off). Dispositions:
  - ISI/FR hits: distinct-from, unrelated faculties;
  - `carried_state_report.digest_of`: distinct-from, because the tool cannot import `src/` (A8 D3). This is
    recorded in the code.
- **One CUDA context opened for under a second without `resource:timing`** (smoke iteration 1, test 3). The
  `CUDA_VISIBLE_DEVICES=` hide did not cross WSLENV. No kernel or sort ran.
- **The skeleton smoke's first KS4 attempt** died on the serializable-recording refusal before any GPU work.
- **GPU runs, all under both claims after a kill-switch read:**
  - ONE KS4 smoke: #4795/#4796, released #4800/#4801;
  - one `sort` refusal on a tiny NWB (CUDA init only): #4814;
  - one `VramMeter` 1 GiB check: #4824/#4825, released #4826/#4827.
