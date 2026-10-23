# og1-ingest4 REPORT (task OG1-INGEST-R4, branch claude/og1-ingest4-1023, base claude/og1-arc1-1023 @ 1a8883f2)

**ROUND 1 result: FAIL at item 5 (STOP rule). ROUND 2 (A5) below supersedes it: all 24 convert, result pass.**

Round 1 text, kept for the record:

 Items 1-4 and 6 are done and green. Gate (d) as A4.8 words it refuses
5 of the 24 real files. I did not weaken the gate; the request is board #4570 to og1-int.

Route: `fix/few-files -> implement (context: SNDL)`. Perception tier: not applicable (Stage 0 ingest; no Brain, no
perception encoder is touched).

## Commits (one change each; reds quoted in each message)

| # | sha | item |
|---|---|---|
| 1 | 86eb2337 | gate (c) refuses NaN / inf / negative spike times |
| 2 | 4d782c3c | gate (d) refuses any spike at or past `duration_s` |
| 3 | 2dcbffb0 | npz carries `x_pos` / `y_pos`; a file without positions is refused |
| 4 | a2cd0fc3 | manifest records `dup_timestamps` and `out_of_order` |

## Per item: change, red shown, tests

Reds were run with the NEW tests against the PREVIOUS commit's module (for commit 1 that is arc-head 1a8883f2).
- **1 (c):** NaN `[[0.1006, nan], [0.3009]]`, inf, and `-0.4 s` were converted, not refused. 3 failed / 27 passed
  before, 30 passed after. Self-check gains the NaN and -0.4 s reds.
- **2 (d):** units up to 1.9 s in a 1.0 s span (A-4 shape) converted; `gate_time_units([0.5, 2.0], 2.0)` returned.
  2 failed / 30 passed before, 32 after. Self-check gains the 1.9-in-1.0 red.
- **3 positions:** green control had no `x_pos`; a units table without `x_pos` or `y_pos` converted; wrong length and
  NaN positions are refused too (`read_positions`). 5 failed / 31 passed before, 36 after.
- **4 manifest:** planted unit `[0.1006, 0.1006, 0.7002, 0.5004]` gives `(dup_timestamps, out_of_order) == (1, 1)`;
  the unit-boundary step is excluded. 3 failed / 35 passed before, 38 after. Counts are computed from the npz.

## graph-exists dispositions (run with `--root` this worktree)

- "count within-unit duplicate timestamps and out-of-order spikes": 7 hits (`substrate/streaming_hub`,
  `growth/feed_readout`, `readout/predictive_coding`, `instruments/h01_distance_kernel`, `readout/snn_classifier`,
  `faculties/affective_appraisal`, `faculties/fear_conditioning`): all distinct (spike generation or per-channel
  views, none counts timestamp ties in a units table). New `order_counts` is 8 lines.
- "read per-unit x_pos y_pos from NWB units table": hits `growth/placement`, `readout/*`, `h01_distance_kernel`
  distinct; `organoid_ingest.read_units` is the sibling: extended by a sibling `read_positions` (changing
  `read_units`' return arity would have touched a passing test).
- "refuse non-finite or negative spike times": 3 hits (`learning_progress.query`, `afferent_boundary`,
  `mossy_relay.step`): distinct. Reused `IngestRefused` and the existing `gate_index` / `gate_time_units`.
- The graph itself returned nothing for this module (stale); the module was read directly.

## Item 5: re-run `--convert` on the 24 real files (STOPPED)

`python -m snn_data_lake.sensorimotor.organoid_ingest --convert D:\AI-project\lanes\og1-data` (rc 1, about 3 s):
**19 ok, 5 REFUSED** by gate (d), all "last spike at or past the recorded span":

| file | span (s) | last spike (s) | spikes >= span |
|---|---|---|---|
| HO3 ses-20250916T190928 | 180.149 | 180.14945 | 2 |
| HO3 ses-20250929T121914 | 180.149 | 180.14945 | 2 |
| HO5 ses-20250924T002125 | 600.018 | 600.0184 | 1 |
| HO7 ses-20250924T002328 | 599.94 | 599.9404 | 1 |
| HO8 ses-20250924T002134 | 599.97 | 599.9701 | 1 |

The overshoot is 0.1-0.45 ms, under one 1 ms raster bin (the span is `time_bins / rate`, so a last spike inside the
final partial bin lies past it). A4.8 and the integrator probe said "last spike <= duration_s on all 24"; that does
not hold at the stated rule. It needs a dated amendment (for example a tolerance of one raster bin, `1/rate`) or a
ruling. Nothing was tuned.

**State of `D:\AI-project\lanes\og1-data`:** 19 new npz with `x_pos`/`y_pos`, and a 19-entry `og1_sessions.json`
(the refused files are absent from it). The 5 refused files still hold STALE npz from the earlier run, without
positions, not in the manifest. The campaign's coverage check (24 assets) therefore refuses on this folder, as it
should. Rerun `--convert` once the rule is amended.

### Per-file counts of the 19 converted (duplicate_of is the A1.2 grouping)

| subject | session | units | duration_s | duplicate_of | dup_timestamps | out_of_order |
|---|---|---|---|---|---|---|
| HO1 | 20250924T002125 | 131 | 180.000 | - | 0 | 0 |
| HO2 | 20250916T190927_obj-1s1jcwl | 173 | 180.000 | - | 0 | 0 |
| HO2 | 20250916T190927_obj-vm83mt | 90 | 180.000 | - | 0 | 0 |
| HO2 | 20250916T190928_obj-86y47o | 90 | 180.000 | - | 0 | 0 |
| HO2 | 20250916T190936 | 74 | 180.000 | - | 2 | 0 |
| HO2 | 20250924T002113 | 173 | 180.000 | 20250916T190927_obj-1s1jcwl | 0 | 0 |
| HO2 | 20250926T121741 | 74 | 180.000 | 20250916T190936 | 2 | 0 |
| HO2 | 20250926T121745 | 90 | 180.000 | 20250916T190928_obj-86y47o | 0 | 0 |
| HO2 | 20250929T123538 | 90 | 180.000 | 20250916T190927_obj-vm83mt | 0 | 0 |
| HO2 | 20250929T123754 | 173 | 180.000 | 20250916T190927_obj-1s1jcwl | 0 | 0 |
| HO3 | 20250916T190930_obj-2sqh9d | 80 | 180.000 | - | 0 | 0 |
| HO3 | 20250916T190930_obj-ikzmsj | 116 | 180.000 | - | 0 | 0 |
| HO3 | 20250916T190937 | 49 | 180.000 | - | 1 | 0 |
| HO3 | 20250924T002116 | 80 | 180.000 | 20250916T190930_obj-2sqh9d | 0 | 0 |
| HO3 | 20250926T121741 | 116 | 180.000 | 20250916T190930_obj-ikzmsj | 0 | 0 |
| HO3 | 20250926T121744 | 80 | 180.000 | 20250916T190930_obj-2sqh9d | 0 | 0 |
| HO3 | 20250926T121746 | 49 | 180.000 | 20250916T190937 | 1 | 0 |
| HO4 | 20250924T002126 | 123 | 180.000 | - | 0 | 0 |
| HO6 | 20250924T002106 | 50 | 600.012 | - | 12 | 0 |

Per-file (a)-(e') outcomes of the 19 are in the run output (all passed). Gate (e') passed on every converted file.
The convert run read only gate readings, counts and positions; no Stage 1 statistic was computed.

## Item 6: final verify (run on the final head a2cd0fc3)

- `pytest tests/test_organoid_ingest.py`: 38 passed, rc 0
- `python -m snn_data_lake.sensorimotor.organoid_ingest`: self-check OK, rc 0
- `ruff check .`: All checks passed; `ruff format --check .`: 665 files already formatted
- `tools/dependency_ledger.py --assert`: gate OK, rc 0

## Unverified / notes

- `git` in WSL fails on this worktree (gitdir is a Windows path); all git was `git.exe`.
- The commit staging was rebuilt stage by stage; the final module equals the verified one except the order of two
  comment blocks in the self-check.
- Registry rows for the integrator: none new. The module docstring and self-check text changed; no REGIONS,
  run_selfchecks or EXEMPT line changes.
- Tests were not run while a P8 battery was open: the board digest showed no `BATTERY START` without a `DONE`.


## ROUND 2 (Amendment A5, commit 7c8e0f91 on claude/og1-arc1-1023; brief section "ROUND 2 for og1-ingest4")

**R2.1 change** (commit aa241dae): `recorded_span` returns `(n_rows + 0.5) / rate`, the upper edge of the A2.1 raster
(row = floor(t x rate - 0.5)); gate (d)'s refusal `t >= duration_s` is therefore exactly "A2.1 row >= n_rows" (all 24
files have `starting_time` 0). No tolerance added. Module docstring and `recorded_span` docstring updated.
- Red shown against the previous commit 09373b2f: 5 failed / 36 passed; 41 passed after.
  - `test_d_span_is_the_a21_raster_edge_n_rows_plus_half_over_rate` (span 1.0, wanted 1.0005)
  - `test_d_spike_just_below_the_raster_edge_is_accepted` (spike at 1.0004 in 1000 rows was refused)
  - `test_d_spike_at_exactly_the_raster_edge_is_refused` (spike at 1.0005; refused with the old "span 1 s" text)
  - `test_d_spikes_past_the_recorded_span_are_refused` and the green control (span 2.0005).
- Reds kept: the 1.0 s raster with spikes to 1.9 s is refused; a spike at exactly (n_rows + 0.5) / rate is refused.
- graph-exists: no new def or class (one expression and docstrings changed); nothing to dispose.

**R2.2 re-convert:** `--convert D:\AI-project\lanes\og1-data` rc 0, **24 of 24 ok** (gates a, b, c, d, e' all pass,
including the 5 formerly refused). Every npz was rewritten this run (all 24 carry `x_pos`/`y_pos`, none older than
the run); manifest rewritten with 24 entries, 10 marked `duplicate_of`. No Stage 1 statistic computed.

| subject | session | units | duration_s | duplicate_of | dup_timestamps | out_of_order |
|---|---|---|---|---|---|---|
| HO1 | 20250924T002125 | 131 | 180.0005 | - | 0 | 0 |
| HO2 | 20250916T190927_obj-1s1jcwl | 173 | 180.0005 | - | 0 | 0 |
| HO2 | 20250916T190927_obj-vm83mt | 90 | 180.0005 | - | 0 | 0 |
| HO2 | 20250916T190928_obj-86y47o | 90 | 180.0005 | - | 0 | 0 |
| HO2 | 20250916T190936 | 74 | 180.0005 | - | 2 | 0 |
| HO2 | 20250924T002113 | 173 | 180.0005 | 20250916T190927_obj-1s1jcwl | 0 | 0 |
| HO2 | 20250926T121741 | 74 | 180.0005 | 20250916T190936 | 2 | 0 |
| HO2 | 20250926T121745 | 90 | 180.0005 | 20250916T190928_obj-86y47o | 0 | 0 |
| HO2 | 20250929T123538 | 90 | 180.0005 | 20250916T190927_obj-vm83mt | 0 | 0 |
| HO2 | 20250929T123754 | 173 | 180.0005 | 20250916T190927_obj-1s1jcwl | 0 | 0 |
| HO3 | 20250916T190928 | 117 | 180.1495 | - | 0 | 0 |
| HO3 | 20250916T190930_obj-2sqh9d | 80 | 180.0005 | - | 0 | 0 |
| HO3 | 20250916T190930_obj-ikzmsj | 116 | 180.0005 | - | 0 | 0 |
| HO3 | 20250916T190937 | 49 | 180.0005 | - | 1 | 0 |
| HO3 | 20250924T002116 | 80 | 180.0005 | 20250916T190930_obj-2sqh9d | 0 | 0 |
| HO3 | 20250926T121741 | 116 | 180.0005 | 20250916T190930_obj-ikzmsj | 0 | 0 |
| HO3 | 20250926T121744 | 80 | 180.0005 | 20250916T190930_obj-2sqh9d | 0 | 0 |
| HO3 | 20250926T121746 | 49 | 180.0005 | 20250916T190937 | 1 | 0 |
| HO3 | 20250929T121914 | 117 | 180.1495 | 20250916T190928 | 0 | 0 |
| HO4 | 20250924T002126 | 123 | 180.0005 | - | 0 | 0 |
| HO5 | 20250924T002125 | 308 | 600.0185 | - | 63 | 7 |
| HO6 | 20250924T002106 | 50 | 600.0125 | - | 12 | 0 |
| HO7 | 20250924T002328 | 30 | 599.9405 | - | 14 | 0 |
| HO8 | 20250924T002134 | 35 | 599.9705 | - | 10 | 1 |

**R2.3 final verify (head aa241dae + this report):**
- `pytest tests/test_organoid_ingest.py`: 41 passed, rc 0
- `python -m snn_data_lake.sensorimotor.organoid_ingest`: self-check OK, rc 0
- `ruff check .` clean; `ruff format --check .` clean
- `tools/dependency_ledger.py --assert`: gate OK, rc 0
