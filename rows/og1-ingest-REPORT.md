# og1-ingest REPORT -- OG1 Stage 0 (frozen section 2), branch claude/og1-ingest-1023 off ccf6a45b

Python: `.venv-lake` 3.14t, `snn_data_lake.__file__` = this worktree (checked after a first run that resolved
to the main repo because WSLENV lacked `PYTHONPATH/l`; no module code ran in that state). No Brain, no lake,
no network from the module. No activity statistic (rate, burst, MI) was computed on any real file; gate (d)
reads only the last spike time and the file's recorded span.

## Result in one line
Gates (a)-(d) built, each with a tested red; the pin equals the freeze census; 24 of 24 files pass (a)-(d)
and are written as npz. **Gate (e) is NOT built (STOP rule, request #4421 to og1-int).**

## I1 Pin -- `tools/og1_dandi_pin.json`
- Built from the DANDI API: dandiset 001603, version 0.260923.0623, license `spdx:CC-BY-4.0`, DANDI's
  citation string verbatim, 24 assets (HO1 1, HO2 9, HO3 9, HO4 1, HO5-HO8 1 each; 637.11 MB), each with
  path, asset_id, size, `dandi:sha2-256` (field `sha256`), subject, split (dev HO1-HO4, held-out HO5-HO8).
  111 assets exist in the version; the 24 are `sub-HO[1-8]/` without `_ecephys`.
- vs freeze census `organoid-og1-1023/og1_dandi_assets_freeze.json`: **0 differences** on 24 paths and 24
  sha256. **Size is compared at the census's precision only**: it stored sizes as MB rounded to 0.1, so
  `check_pin_against_freeze` allows 0.051 MB. All 24 agree at that precision (an exact byte comparison is
  impossible from the census). Red: `test_pin_differing_from_freeze_is_refused` (one sha replaced by zeros,
  and one asset dropped -> `IngestRefused: pin != freeze`).
- The census file has a UTF-8 BOM (read with `utf-8-sig`).

## I2 Download
24 files, 637,110,416 B, `curl -L --fail -sS -o` from `/api/assets/<asset_id>/download/` into
`D:\AI-project\lanes\og1-data\nwb\`. Disk: 750 GB free. Local name = pin path with `/` -> `__`
(`sub-HO1__sub-HO1_ses-....nwb`). Every file then passed gate (b) (streamed sha256 + size = pin).

## I3 Structure probe (HO1; then shapes only on all 24)
HO1 tree: `units/{id (131,) i8, spike_times (31756,) f8, spike_times_index (131,) **u2**, x_pos, y_pos}`;
`processing/curated_binning/t_spk_mat/{data (180000,131) u1, starting_time () f8 attrs rate=1000.0 unit=seconds}`
(description: "bin_width_seconds=0.001; rate=1000.0 Hz; 1 means >=1 spike in bin"); `session_start_time`
(`2025-09-24T00:21:25.106-07:00`), `session_description` "Curated spikes", `identifier` `HO1_sorted.mat`,
`general/{experiment_description, experimenter, institution, keywords, related_publications, subject/*}`,
`acquisition`/`analysis`/`stimulus` empty groups. NWB core 2.9.0.
- **No `obs_intervals`, no `electrodes`, no `general/devices`, no `general/extracellular_ephys`.** The
  recording span the files carry is `t_spk_mat` bins / rate: 180000 bins = 180 s (HO1, HO2, HO3 x6, HO4;
  HO3's two `T190928`/`T121914` files 180149 bins = 180.149 s), HO5 600018, HO6 600012, HO7 599940,
  HO8 599970 bins = ~600 s. So **gate (d) is buildable**; its duration is that span (the depositors' own,
  stored beside the spikes), not an independent clock.
- Sorter text in `experiment_description`: "band-pass 300-6000 Hz; Kilosort2; units filtered by ISI violation
  > 0.3, firing rate < 0.05 Hz, and/or SNR < 5". Institution string: UCSB for HO1-HO4 (the freeze says UCSC;
  the files say "University of California, Santa Barbara"), Johns Hopkins for HO5-HO8.
- `spike_times_index` is stored as **uint16** for 7 of the 8 subjects (HO5 uint32); `read_units` casts to
  int64, and gate (c) refuses a wrapped index (test `test_c_uint16_wrap...`). Max spikes in a uint16 file is
  20769, so no real file wraps.

## I4 Gates -- reds (all in `tests/test_organoid_ingest.py`, repeated in the `__main__` self-check)
| gate | constructed red | refusal |
|---|---|---|
| (a) | pin `license` "" / "spdx:Proprietary" | `(a) license '' refused by ingest_guard.license_ok` |
| (b) | copy with one byte flipped; `_open_h5` patched to raise | `(b) flipped.nwb: ... sha256 != pinned`; h5py never called, no output dir |
| (b) | pinned size + 1 | `(b)` |
| (c) | index `[3,5,5]` on 6 spikes | `(c) last index 5 != len(spike_times) 6 (truncated or wrapped index)` |
| (c) | decreasing `[4,2,6]`; zero units; uint16-wrapped last entry | `(c) decreases` / `zero units` / `(c)` |
| (d) | spike times x 1000 | `(d) last spike 1900 fits 'milliseconds', not seconds, against span 2 s (distances {'seconds': 1898.0, 'milliseconds': 0.1, 'samples_20khz': 1.905})` |
| (d) | samples at 20 kHz | `... fits 'samples_20khz'` |
| (d) | no `processing/*` series | `(d) the file records no recording span to compare against` |
Gate (d) rule: the seconds reading's |last spike - span| must be STRICTLY smaller than both others.
Reachability, shown by weakening each gate in turn (mutants, then restored; diff clean): (a) `if False` ->
2 tests fail; (b) sha ignored -> 2 fail; (b) h5py opened first -> 1 fail; (c) last-index check dropped -> 3
fail; (d) always passes -> 4 fail. Reuse: `IngestRefused` from `growth/h01_ingest.py:260`
(carries `.readings`; fits exactly), `license_ok` from `sensorimotor/ingest_guard.py`.

### Gate (e): STOP, not built
Searched (webgrab, full text) Sharf 2022, Alam El Din 2025, van der Molen 2025; the bioRxiv preprint is
unreachable (bioRxiv returns a stub, Europe PMC has no full text, PPR780654). No per-recording unit count:
- Sharf 2022: "224 units ... from four different organoids" (aggregate over a stringent-filtered subset).
- Alam El Din 2025: one unlabelled recording, "one out of 40 units".
- van der Molen 2025: no unit counts in text or legends.
For the integrator's amendment, the counts the files DO hold are in the table below. Note the pin is
sessions-by-subject, while the papers count per organoid.

## I5 Convert -- 24/24 pass (a)-(d); record `og1-data/ingest_record.json` (full per-file readings)
npz in `D:\AI-project\lanes\og1-data\og1_<subject>_<session>.npz`. Device string in every file:
**none recorded** (no device group) -- the freeze's "MaxTwo, secondhand" for HO5-HO8 is neither confirmed
nor contradicted by the files.

| subject | session | units | duration_s |
|---|---|---|---|
| HO1 | 20250924T002125 | 131 | 180.0 |
| HO2 | 20250916T190927_obj-1s1jcwl / 20250924T002113 / 20250929T123754 | 173 each | 180.0 |
| HO2 | 20250916T190927_obj-vm83mt / 20250916T190928_obj-86y47o / 20250926T121745 / 20250929T123538 | 90 each | 180.0 |
| HO2 | 20250916T190936 / 20250926T121741 | 74 each | 180.0 |
| HO3 | 20250916T190928 / 20250929T121914 | 117 each | 180.149 |
| HO3 | 20250916T190930_obj-2sqh9d / 20250924T002116 / 20250926T121744 | 80 each | 180.0 |
| HO3 | 20250916T190930_obj-ikzmsj / 20250926T121741 | 116 each | 180.0 |
| HO3 | 20250916T190937 / 20250926T121746 | 49 each | 180.0 |
| HO4 | 20250924T002126 | 123 | 180.0 |
| HO5 | 20250924T002125 | 308 | 600.018 |
| HO6 | 20250924T002106 | 50 | 600.012 |
| HO7 | 20250924T002328 | 30 | 599.94 |
| HO8 | 20250924T002134 | 35 | 599.97 |

**Disclosure for the integrator (not acted on): HO2's 9 and HO3's 9 files fall into groups with identical
unit counts, spike counts, byte sizes and last-spike times but different sha256 and different session
stamps** (HO2: 3+4+2 groups; HO3: 2+3+2+2). These look like the same sorted result stored under several
session stamps (or filtered copies). The multi-session rule (E per session, median over sessions) then
counts the same recording several times. I did not compare spike contents and did not dedupe: the frozen
rule says "the pin lists every session file used". Whether duplicates collapse is a pre-data amendment.

## I6 Self-check
`python -m snn_data_lake.sensorimotor.organoid_ingest` runs reds (a)(b)(c)(d)(d-span)(pin) plus a green
control on synthetic HDF5, no download: rc 0. `--convert <data dir>` is the real-file run.

## Final verify (rc)
| command | rc |
|---|---|
| `pytest tests/test_organoid_ingest.py -p no:cacheprovider --no-cov -o addopts=` (15 passed) | 0 |
| `python -m snn_data_lake.sensorimotor.organoid_ingest` | 0 |
| `ruff check .` | 0 |
| `ruff format --check .` | 0 |
| `tools/dependency_ledger.py --assert` | 0 (UNDECLARED 0, UNUSED 0) |
| `tools/citation_guard.py` | 0 |
| `tools/doc_command_guard.py --assert` | 0 |

## graph-exists dispositions
- "NWB spike times units reader HDF5 ingest", "read HDF5 file group dataset h5py", "pinned manifest ...
  sha256", "sha256 of a file streamed in chunks": NO LEXICAL MATCH -> built (`read_units`, `load_pin`).
- "streaming sha256 ... before opening": `sleep/nightly_skills.py::_ensure_lake` -- distinct (lake proximity
  index). Source-inspected sha256 helpers: `gates/selfcheck_cache.py::_sha256_file` (private to a gate,
  hashes only) and `growth/h01_ingest.py::_sha256_of` (`read_bytes`, whole file): distinct from
  `stream_sha256`, which streams AND returns the byte count the gate compares.
- "refusal exception ingest pinned data gate": `growth/h01_ingest.py::IngestRefused` -> REUSED;
  `sensorimotor/ingest_guard.py` -> `license_ok` REUSED; `LicenseRefused` not used (the gate must carry
  `.readings`); the other six hits are unrelated gates.
- "detect whether spike times are seconds/ms/samples": `growth/adex_neuron.py::run` -- distinct (a
  simulator). "write npz artifact": `growth/h01_ingest.py::write_artifact` -- distinct (graph arrays; the
  contract here is plain `np.savez`). "compare pin against a freeze census": `gates/move_gate.py::observed`
  -- distinct (move-gate home census).

## Not verified / declined
- Gate (e) (above). Device of HO5-HO8 (files carry none). Whether HO2/HO3 session duplicates are true
  duplicates (not compared). The freeze says HO1-HO4 are UCSC; the files say UCSB (disclosed, no gate).
- Pin size equals the census only at 0.1 MB precision.
- The campaign (census) was not run; no real-file activity statistic exists.

## Registry rows for the integrator (I did not edit any shared registry)
- `__init__.py` REGIONS: `"organoid_ingest"` in the sensorimotor group, next to `"ingest_guard"`
  (the module is `sensorimotor/organoid_ingest.py`; mirror how `h01_ingest` appears at lines ~470/771).
- `run_selfchecks.py`: `"sensorimotor.organoid_ingest",  # OG1 Stage 0: pinned DANDI NWB -> npz, gates (a)-(d) with reds, offline`.
- `gates/dormancy_gate.py` EXEMPT (until the census instrument imports `load` of the npz or Stage 2 wires it):
  `sensorimotor/organoid_ingest.py` -- "OG1 Stage 0 ingest: its only caller is the Stage 1 instrument
  (og1_succession reads its npz, not its code); EXEMPT-with-reason until Stage 2 wires the afferent lane."
  Decide against the gate's own output; if the campaign entry point imports `convert_all`, no EXEMPT.
- Dependency ledger: `h5py` is imported lazily inside `_open_h5`, `read_units`, `write_fixture_nwb`
  (already declared in the `nir` extra); `dependency_ledger.py --assert` rc 0 with no ledger edit.
- CHANGELOG paragraph: "Added `sensorimotor/organoid_ingest` (OG1 Stage 0): pinned DANDI 001603 spike-sorted
  NWB files (`tools/og1_dandi_pin.json`, 24 files, CC-BY-4.0) pass licence, byte, index and time-unit refusal
  gates before an npz is written; gate (e) awaits a pre-data amendment."

---
# ROUND 2 (Amendment A1, 5816663c) -- result: (e') FAILS ON ALL 24 REAL FILES; STOP, request to og1-int

Hold lifted (`ended.txt` present 02:28). My real-file conversion at ~01:35-01:38 ran inside the hold
(I had not re-read the board after claiming); disclosed on the board (#4433), as the integrator did (#4429).

## R2.1 Gate (e') -- built exactly as A1.1, reds green, real files red
Code: `rebuild_raster`, `gate_reproduce` (floor convention, exact equality, extremum rule against round and
a one-column shift either way, refusal reports fraction + first 10 (bin, col) cells and every agreement).
Reds (tests, mutation-free): times x1000, unit-index off-by-one (`np.roll` of columns), planted single-bin
flip at (777, 1) -> refusal names `(777, 1)`; plus a round-convention raster, a data set where floor ==
round (extremum rule refuses: "not decided by the data"), and an `ingest_file` refusal that writes nothing.
Tests: `pytest tests/test_organoid_ingest.py` 25 passed rc 0; self-check rc 0.

**Real files, `--convert` (gates a-d pass, (e') refuses ALL 24):**
mismatch fraction 0.0004-0.0008 of cells (HO1 31940 / 23,580,000 = 0.00135; HO2 0.00050-0.00081; HO3
0.00042-0.00071; HO4 0.00057; HO5 85293 / 184,805,544 = 0.00046; HO6 0.00070; HO7 0.00081; HO8 0.00081).
Nothing was adjusted. Diagnostics (read-only, not used to change the gate):
- Stored and rebuilt rasters have almost the same number of ones (HO1 31752 vs 31752 of 31756 spikes; HO5
  84998 vs 84999 of 85100) but the mismatches split equally into stored-only / rebuilt-only cells
  (HO1 15970 / 15970; HO4 6273 / 6270; HO5 42646 / 42647; HO7 7295 / 7295): about half of all ones sit in a
  different bin than floor((t - 0) x 1000) puts them in (HO1: 15970 of 31752).
- Cell mismatch counts under other conventions on HO1 / HO5: floor 31940 / 85293, round 62006 / 161482,
  ceil 63470 / 169888, floor-1 31556 / 84620, floor+1 63466 / 169885. No tested convention is exact; the
  floor family is best, and the fraction of spikes with a sub-ms remainder is 0.47 / 0.45.
- First mismatched cells come in adjacent-bin pairs (e.g. HO1 (807, 48), (808, 48)).
Reading: the stored raster is not a floor/round binning of `units/spike_times` at starting_time 0 and 1000 Hz;
the depositors' raster and the spike times appear to come from slightly different time bases or
sample-to-time conversions. Per A1.1 this is a REFUSAL; the convention is not tuned. The old npz in
`og1-data` (written BEFORE (e') existed, gates a-d only) remain on disk but are stale: they did not pass the
current gates. `ingest_record.json` now holds the refused run. I removed the empty `og1_sessions.json`
that the run wrote (no file converted, so the manifest was `[]`).

## R2.2 Duplicates (A1.2) -- built, tested, preliminary groups on the stale npz
`session_manifest` writes `og1_sessions.json` with the 8 fields; reds: identical arrays -> duplicate
(lexicographically first kept); one spike moved 1e-9 s -> not; equal counts with different spikes -> not.
Real-file groups (exact `array_equal` of the decoded arrays, from the a-d-passing npz; NOT a manifest since
(e') refused everything):
- HO2: 9 files -> 4 distinct recordings. 173-unit: {20250916T190927_obj-1s1jcwl (kept), 20250924T002113,
  20250929T123754}; 90-unit A: {20250916T190927_obj-vm83mt (kept), 20250929T123538}; 90-unit B:
  {20250916T190928_obj-86y47o (kept), 20250926T121745} (the two 90-unit groups have different arrays, so
  they are distinct); 74-unit: {20250916T190936 (kept), 20250926T121741}.
- HO3: 9 files -> 4 distinct. 117: {20250916T190928 (kept), 20250929T121914}; 80: {20250916T190930_obj-2sqh9d
  (kept), 20250924T002116, 20250926T121744}; 116: {20250916T190930_obj-ikzmsj (kept), 20250926T121741};
  49: {20250916T190937 (kept), 20250926T121746}.
- HO1, HO4-HO8: one file each, no duplicates.
So every count-group is a true array-equal group (no count-equal, array-different pair inside a group), and
the distinct recordings are HO1 1, HO2 4, HO3 4, HO4 1, HO5-HO8 1 each = 14.

## graph-exists (Round 2)
"rebuild binned spike raster from spike times": `faculties/quality_diversity.py`, `readout/snn_classifier.py`,
`reasoning/burst_multiplexing.py` -- distinct (a rollout descriptor, a classifier loop, event grouping by
burst); none rebuilds a depositor's raster from NWB units. "group duplicate recordings by exact array
equality": no match. "session manifest json": `engine/learn_daemon.py`, `reasoning/gf.py::Library`,
`policy_manifest`, `infra/brain_bundle.py` -- distinct (telemetry path, a program library, policy and
bundle manifests).

## Final verify (Round 2): pytest 25 passed rc 0; module self-check rc 0; ruff check . rc 0; ruff format
--check . rc 0; dependency_ledger --assert rc 0; citation_guard rc 0; doc_command_guard --assert rc 0.
The real-file (e') run is the failing item; no PASS result is claimed for Round 2.

---
# ROUND 3 (Amendment A2, b6e3fc9e) -- RESULT: all 24 real files pass (a)-(d) and (e'), 0 mismatched cells

## R3.1 (e') convention replaced (A2.1)
Declared row = floor((t - starting_time) x rate - 0.5); rows below 0 are dropped (the stored raster drops
them). `rebuild_raster(..., mode="declared")` is the default; `ROW_RULES` = declared, floor, round
(half-even `np.rint`), floor_plus_half. `gate_reproduce` requires exact equality of the declared rebuild
and that floor, round, floor(x+0.5), shift +1 and shift -1 are each STRICTLY worse (all five listed in the
readings). Reds (tests): plain-floor raster -> `(e') rebuilt raster != stored` (the NEW red: A1.1's old
declaration is now refused); times x1000, unit-index off-by-one (columns rolled), planted flip at (777, 1)
(unchanged); data whose remainders are all >= 0.5 ms (floor == declared) -> `not decided by the data`;
rows below 0 dropped / row 0 kept (spike at 0.4 ms dropped, 0.6 ms kept). Mutant: declared rule set to plain
floor -> 8 tests fail (green control, plain-floor red, extremum, rows-below-0, 3 duplicate tests, self-check);
restored, diff clean.

## R3.2 Real files (`--convert D:\AI-project\lanes\og1-data`)
24 of 24 pass (a)-(d) and (e'): `mismatch_cells` = 0 on every file. Strict margins, per-file mismatch
FRACTION of the best alternative (agreement of plain floor, e.g.): HO1 floor 0.998645, round 0.997370; HO5
floor 0.999538, round 0.999126; HO7 floor 0.999189, round 0.998476; every alternative < 1.0 on every file
(per-file values in `og1-data/ingest_record.json`, key `e_reproduce.agreement`). The integrator's measured
total of 0 mismatched cells is reproduced independently by the lane's own code path. The npz were all
re-written (stale ones from before (e') replaced); `ingest_record.json` updated.

## R3.2 `og1_sessions.json` (A1.2) -- 24 entries, 14 distinct, 10 duplicates
Written from the decoded arrays (`np.array_equal` on spike_times f8 and spike_times_index i8). Groups, with
the kept (lexicographically first) session first:
- HO2 (9 files -> 4): 173 units {20250916T190927_obj-1s1jcwl, 20250924T002113, 20250929T123754}; 90 units A
  {20250916T190927_obj-vm83mt, 20250929T123538}; 90 units B {20250916T190928_obj-86y47o, 20250926T121745}
  (A and B have equal counts and different arrays, so they are DISTINCT, as the rule says); 74 units
  {20250916T190936, 20250926T121741}.
- HO3 (9 -> 4): 117 {20250916T190928, 20250929T121914}; 80 {20250916T190930_obj-2sqh9d, 20250924T002116,
  20250926T121744}; 116 {20250916T190930_obj-ikzmsj, 20250926T121741}; 49 {20250916T190937, 20250926T121746}.
- HO1, HO4, HO5, HO6, HO7, HO8: one file each, `duplicate_of` null. Splits: 20 dev entries (HO1-HO4), 4
  held-out. Distinct recordings: HO1 1, HO2 4, HO3 4, HO4 1, HO5-HO8 1 each = 14.
These groups equal the preliminary ones in Round 2 (taken from the pre-(e') npz).

## Final verify (Round 3), rc
pytest tests/test_organoid_ingest.py (27 passed) 0; `python -m snn_data_lake.sensorimotor.organoid_ingest`
0; ruff check . 0; ruff format --check . 0; dependency_ledger --assert 0; citation_guard 0;
doc_command_guard --assert 0.

## graph-exists (Round 3)
"MATLAB 1-based round raster rows from spike times": NO LEXICAL MATCH; round-2 dispositions for the raster
and manifest queries stand (this round changes a row rule inside the one `rebuild_raster`, no new mechanism).

## Superseded / still open
The Round 2 STOP is resolved by A2.1. Still disclosed from earlier rounds: no device group in any file,
UCSB not UCSC for HO1-HO4, pin size match at 0.1 MB precision, session duplicates (now grouped), and my
~01:35 conversion inside the insula hold. The registry rows listed above are unchanged.
