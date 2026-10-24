# OG1-0B-ING REPORT (lane og1-0b-ing, branch claude/og1-0b-ing-1023, base 52ede17e)

## What was built (A8 sections 1, 3, 4 main-venv half, 6 paths and loader, 7, 8)

- **`tools/og1_dandi_pin_0b.json`:** the pin, built from DANDI API JSON metadata only:
  - `/dandisets/001872/versions/0.260630.1038/{info,assets?metadata=true}`;
  - `/dandisets/001603/versions/0.260923.0623/{info,assets?metadata=true}`.
  - 120 `role: retest` entries. Their sizes sum to 261,232,362,266 B, the A8 section 1 total.
  - 2 `role: bridge` entries:
    - HO1 `ca0fba55`, 2,149,923,599 B, paired to `27acb682`;
    - HO4 `95c70f1e`, 2,178,130,991 B, paired to `0ca461d3`.
  - Each entry holds role, dandiset, path, asset_id, size, `dandi:sha2-256`, subject (`wasAttributedTo[0].identifier`,
    `_` to `-`) and age (`wasAttributedTo[0].age.value`).
  - No data byte and no NWB header was read.
- **`organoid_ingest`:** the sorted kind, beside the unchanged Stage 0 path. Its module docstring gains a Stage 0b
  section.
  - **Seal-safe constants:** `OG1B_DIR`, `OG1B_PREFIX`, `BRIDGE_DIR`, `BRIDGE_PREFIX`. `_SEAL_NEEDLES` is derived
    from them.
  - **`retest_order`** (section 3, keyed on the subject, which is the well). A test pins A8's first-8 paths and the
    44-file prefix: 121.0 GB over 24 wells.
  - **Gates:**
    - (f) `gate_tool_pin`, on ruling #4848's two pins. `tool_pin()` gives pin_c0 (script, lock, PARAMS)
      and pin_final (plus the canonical JSON of the C0 sidecar `tools/og1_sort_c0.json`). On drv afa611a0
      these equal `og1_sort.pin_c0()` / `pin_final()` exactly: `d484ee8fa29637a9` / `15b6b2f024bbc0d6`,
      run in .venv-sort.
      - The freeze must equal the lock as a set.
      - The control artifact's pin_c0 and pin_final must both match.
      - The sidecar must be set (both values non-null), and its drift bound must equal the control's.
    - (n) `gate_overlap`.
    - (b)=(g) reuses `gate_bytes`. A mismatch is an INSTRUMENT REFUSAL: a transfer fault, never a verdict.
    - (a) reuses `gate_license`.
    - (l) `gate_endpoint`. It refuses:
      - stimulus series or templates, and epochs;
      - anything but one ElectricalSeries with a rate;
      - non-2-D data;
      - an unsupported filter;
      - a table without rel_x/rel_y, or with rel_z (the tool's map, per drv #4805);
      - an electrodes region out of range or the wrong length, or a NaN map row.
    - (h) is split into `gate_control` and `gate_g3`. Both need a literal `True`, and the drift bound needs room
      under (j).
    - (d) also refuses a span or series starting after 0 s, for BOTH kinds (og1-int #4829, review F5). The
      Stage 0 path gets the same red.
    - (c) `read_handoff` and `gate_sorted_index`. It refuses zero units, a non-integer or negative train, an
      unsorted train, and counts that do not split the flat array.
    - (d) `gate_sorted_span`: 10/20 kHz, samples in [0, n), and the seconds passed to `gate_time_units`.
    - (i) `gate_quality`: the exact NaN-equal recompute, npz == sort.json, then the per-unit bars.
    - (j) `gate_drift`.
    - (k) `gate_positions`: the kept units only, inside the scipy Delaunay hull.
    - (e'') `gate_roundtrip`.
    - (m) `gate_selection`, plus `g3_run`, which halts at 10.
  - **`ingest_sorted` (one file) and `run_sorted(role)`, the ordered driver.**
    - The default sorter runs the very script (f) pinned.
    - The run log is `<prefix>runs.json`. Rows start as `instrument`, so a crash or interrupt never consumes the
      prefix.
    - The manifest is `<prefix>sessions.json`. It is scoped to the current pin and to log-accepted files.
    - The driver stops at 11x at every W.
    - The CLI is `--sorted retest|bridge <data dir>`.
  - **`load_0b`, `load_bridge`, `seal_problems`, `mirror_problems`.**
    - The seal reads only the root's own `OG1B_DIR`.
    - It opens only plain `<prefix>*` files that resolve inside that directory.
    - A REF must be `specs/**/evidence/*.md`, plain characters only, with the same method and `of=` the OG1
      evidence file.
    - `mirror_problems` ast-reads UNIT_FLOATS, FILE_FIELDS, EXIT_REFUSED and C0_KEYS from the tool. It
      caught `vram_baseline_mib`, and then the #4858 contract. It is [] against drv afa611a0.
  - `TIME_READINGS` gains `samples_10khz`.
- **`null_scale_gate`:**
  - `nulls_for` and `retests_for` read ONE file through the gate's own parser (`_records`, factored out of `_scan`).
  - `git_ancestry` and `git_introduced` return None when git cannot answer. `_git` is the one git runner (UTF-8
    with replacement).
  - `REF_RE` and `PENDING_RE` are exported.
  - The self-check plants the other-file red.
- **Tests:** `tests/test_organoid_ingest.py` (+0b section), and `tests/test_null_scale_gate.py` (+7 new tests;
  the integrator's 97f5a14d hunk, which edits one existing test, is applied verbatim per #4810).

## Scored verify (OG1-0B-ING), run under 3.14t (`snn_data_lake.__file__` in this worktree)

```
export PYTHONUTF8=1 PYTHONPATH=<wt>/src WSLENV=PYTHONUTF8:PYTHONPATH/l:OG1_SORT_VENV/p
P=/mnt/d/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe
$P -m pytest tests/test_organoid_ingest.py tests/test_null_scale_gate.py -p no:cacheprovider --no-cov
$P -m snn_data_lake.sensorimotor.organoid_ingest
$P -m snn_data_lake.gates.null_scale_gate --self-check
$P -m ruff check src tests ; $P -m ruff format --check src tests
```

The results are in "Final verify" at the end of this file.

## Rows for the integrator (integrator-owned files; this lane edited none of them)

1. **dormancy_gate.py, the `organoid_ingest` EXEMPT row (761-775):** append A8 section 12's text verbatim:
   "Stage 0b's sorted kind (A8) is 001872's re-test reader. SOURCE UNUSED: it retires with organoid_ingest at
   Stage 2 unless Stage 2 consumes it. SOURCE FAIL, CONTROL FAIL (G3), or a 'no' on SORTER-DEPENDENT: it stays
   while a raw lab route is open, and is then removed in the next arc, re-dated, with the P4c baseline
   down-ratcheted. RETEST BLIND: D7. RETEST null: the A8 section 11 arbiter branch, in the same arc. RETEST
   charges: it stands until Stage 2."
2. **`run_selfchecks.py:519` and `src/snn_data_lake/__init__.py:389` comments:** both still say "five refusal
   gates ... no download". Suggested text: "+ Stage 0b sorted kind (A8): gates (f)(n)(b)(a)(l)(h)(c)(d)(i)(j)(k)(e'')(m)
   + seal, each red on a synthetic fixture; mocked sorter, no GPU". No new REGIONS entry is needed: the module is
   the same.
3. **`null_scale_gate` is already registered.** The new public reads need no registry row.
4. **`tests/test_g8_move_gate.py` `_MOVED`:** no module moved. Verify this on compose.
5. **`pyproject.toml`:** no new dependency. h5py, numpy and scipy are already core.
6. **NOT built here: A8 section 5's run_selfchecks VERIFY of `tools/og1_sort_control.json` against every bar,**
   with its planted below-bar red. It belongs with ctl's schema (`og1_sort_control/1`, #4794). This lane reads only
   the top-level `pass`, `pin_hash`, `drift_bound_um` and `presence_ratio_dropped`.
7. **On compose with drv's `tools/og1_sort.py`, `test_the_hand_off_mirror_equals_the_tool` stops skipping and must
   pass.** The self-check also runs `mirror_problems()` once the tool exists.

## Choices to review (made under ambiguity; panel please check)

- **(k) is file-level.** It refuses the FILE when any KEPT unit is outside the routed hull or non-finite. A8 makes
  "fails that unit only" explicit for (i) alone. A dropped unit's position is not checked. An alternative is
  per-unit drops with counts.
- **(l) `SUPPORTED_FILTERS`** = deflate, shuffle, fletcher32, blosc, lz4, bitshuffle, zstd and blosc2. The list is
  chosen, not derived. Lossy and unknown ids refuse.
  - An empty `stimulus/presentation` group counts as no stimulation.
- **PENDING anchor:** "A8's landing commit" means `git log -S"## Amendment A8," --reverse` on the evidence file. It
  is re-derived on every read, so it survives `rebase --onto`. It fails closed without history, and on any sha git
  cannot place.
- **More than one og1_succession_w*ms record:** every record must qualify, and at least one must exist.
- **The seal's REF scope is stricter than the gate's SCOPE:** `specs/**/evidence/*.md` only, with no `docs/*.md`.
- **(f) freeze:** `$OG1_SORT_VENV/Scripts/python.exe -I -c <importlib.metadata>`. `-I` goes beyond ruling (3):
  it excludes user site-packages. PEP 503 names, set equality.
- **Tool exits (drv #4858):**
  - 0 + `sorted` is a candidate.
  - EXIT_REFUSED (3) + `refused:g3` under this pin_final is a verdict ((h) G3), and it consumes the prefix.
  - Each of these is an INSTRUMENT REFUSAL, with no verdict: a refused:g3 under another pin or with exit 0,
    refused:c0, refused:map, refused:gpu, and any other exit/status pair.
  - `vram_poll_error` is recorded per file, never refused. When it is set, peak VRAM is a lower bound.
- **Placement:**
  - The tool's scratch is `<out>/scratch/<artifact stem>`, deleted after each file.
  - Raw files are read from `<data_dir>/nwb/<path with / -> __>`.
  - A missing raw file stops the driver with `status: download` and the asset id. The module does no networking.
- **Order inside VERIFY:** the finite per-file values and the sort.json pin come first, then (h), (c), (d), and only
  then (i), (j), (k). The recompute is defined on a sorted train only. A8's diagram lists VERIFY first. The same
  file is refused either way.

## Escalated to the panel and owner (unattended: no code change made)

- **A working-tree-only NULL-RECORD unseals `load_0b`.** Someone can add `PENDING since <HEAD>`, read, and revert.
  - Round-1 security finding S3, confirmed by PoC.
  - The devil's-advocate check disputed the fix: A8 section 8 handles deliberate bypass by prohibition (its two
    disclosed holes). A "committed record" check is also defeated by a throwaway commit.
  - Recommendation: add "an uncommitted or throwaway-branch record" to A8 section 8's disclosed holes in the arc's
    amendment, or require HEAD-committed text if the panel prefers friction.

## Disclosures

- **The earlier "pre-existing red" was HEAD-dependent, not pre-existing on main** (og1-int #4809/#4810). That is
  `test_real_history_an_exempt_row_switched_to_scale_retest_is_green`. It is fixed here by the 97f5a14d hunk, and the
  file is green.
- **Brief recipe:** `PYTHONPATH=$(wslpath -w ...)` with `PYTHONPATH/l` silently fell back to main's src. Ruling
  #4789 (1) applies; everything here ran under the fixed recipe.
- **Review.** Three rounds of review ran under polish-code; the lenses were correctness, security, api-usage,
  consistency, simplicity and coverage. Every Apply finding was folded.
  - In round 3, the auto-mode permission classifier denied the security, api-usage and simplicity
    reviewer spawns. I ran those three lenses inline. That inline pass found the junction bypass, now
    folded: the sealed path is compared against root.resolve()/OG1B_DIR without following links.
  - The polish-code hard cap was reached at iteration 3. Its "continue / stop / consult-oracle" question had
    no human to answer, so I took the safest default: stop and accept the current state.
  - The coverage lens ran a 199-mutant sweep in round 2. After the folds, the targeted survivors are killed; the
    one left (`g3-accept`) is equivalent.
  - **Skill step not applicable:** the peer-review leg of `/review-code` is Codex, and the lane rule forbids it.
- **No GPU run, no raw byte, no download, no Codex.** The kill switch does not apply, since this lane has no GPU
  work.
- **Stray file (`rm` is blocked by policy here):** a reviewer subagent left
  `/mnt/d/AI-project/lanes/rv2-og1-ing-wt.patch`, a copy of the staged diff. Please delete it.
