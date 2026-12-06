# GAP5 battery-owed log (the rest of GAP5, cloud thread "Build the rest of GAP5", 2026-12-05)

Branch claude/project-thread-7j1l56, stacked on PR 18 (claude/project-thread-1sesx2, head 062796df).
UNCERTIFIED, NOT TO MERGE. Luan's Dec 5 rule: no battery between pieces; one full battery before
anything heads for main. What ran here (targeted only, cloud, Python 3.14t): the new and touched
test files listed below, ruff check + format on touched files, and the self-checks of
port_charge_probe, wiring_manifest, signal_ring, manifest_gate --assert and competence_executive.

GAP5 = gap 2.3 item 5 (the six owner-drawn engine connections on the wiring manifest). Lane E5
declared them on PR 18. This branch adds measured charge, the key dtype (V1) and the shared signed
conversion with its teaching port (V2). Decisions: specs/022-unified-brain-arc/evidence/GAP5-OPEN-VALUES-1205.md.

| part | commit | what the final battery owes |
|---|---|---|
| open values V1/V2 | af88092a, 7c027ff8 | docs only: doc_budget_gate, citation_guard |
| charge, five edges (red, then build) | 1ac211cb, 4b27279a | full pytest; run_selfchecks (port_charge_probe now measures the engine edges: about 10 s more); region_charge_gate (new evidence rows; regions already charged, so the census should not move); p6_gate (new imports in instruments only); dormancy_gate; the interaction_learning suites, because grown_argmax was extracted from _argmax_label with no behaviour change (test_growth_loop, test_g5_readout_cells, test_grown_code, test_feed_readout, test_g0*, test_r2_*) |
| key dtype (red, then build) | 019a6aa3, c648fb43 | manifest_gate --assert (artifact regenerated); wiring_manifest and signal_ring self-checks on Luan's machine; every signal_ring consumer suite (frame header: producer names over 127 bytes are now refused, and the high bit marks key frames); test_manifest_gate, test_wiring_manifest, the NIR round trip with nir installed |
| posed-problem charge (red, then build) | 8a29a940, a1b0b15a | as for the five edges |
| ONE signed conversion | ebd3aeb8 | competence_executive self-check; g5_readout_cells suites and the Part D cells (BrainProducer.to_signed now delegates, same arithmetic); test_signed_factor |
| teaching port (red, then build) | 28df0f4d, 3a28284a | manifest_gate --assert (51 ports, 27 edges); test_wiring_manifest census pin; test_fcc_e5_engine_ports |
| live loop reads the nucleus's tonic with no literal fallback | 50b0afdf | the autonomous_loop / habenula opponent suites; rpe_charge |

| review folds (reviewers C + D on a958d976) | bdec27c1 | test_signed_factor (clip + tonic-at-a-bound; the strict xfail R-DA-REST); the autonomous_loop dopamine suites (a failed read now increments `_da_read_failures` instead of passing silently); port_charge_probe self-check (provenance text changed, measured values unchanged) |

Dated owed rows (2026-12-05, reviewer C):
- **R-DA-REST** (fix or re-rule by **2026-12-31**), the named red `tests/test_signed_factor.py::test_resting_da_out_converts_to_zero`
  (strict xfail, failing today). A resting da_out stream must convert to zero within 0.01. Today
  da_out rests at the phasic population rate (0.1326) while the conversion's zero is the tonic
  LEVEL (0.2), so it converts to about -0.34. The fix is the PRODUCER's: either the port carries
  the level the modulator uses, or the conversion's zero is the measured rest. No reader of da_out
  through the conversion lands on a live path before this is fixed. The probe's readout harness is
  not a live reader, and it discloses the offset.
- **KeyFanIn disposition.** No tick-path consumer polls a key port today, so KeyFanIn propagates
  and fails loud. The first tick-path key consumer must catch it, count it, and take no verdict
  that tick.
- **R-KEY-UNIQUE for problem ids** (built on PR 18 at 9416996a for UNIT ids) must exist before any
  second producer of problem_out or teach_out. The steps 6-8 thread owns it.
- **Evidence scope.** Each engine attribution shows that charge EXISTS, not how large it is
  (recorded at one fixture seed; seeds 0-9 swept before recording). It is measured in the probe,
  not on the brain's tick path. Both facts are written into every provenance string.

Owed elsewhere (not in this branch):
- R-KEY-UNIQUE (V1 condition 2: problem ids lake-unique and permanent) belongs to whoever mints
  ids. The steps 6-8 thread owns it.
- FINDING: da_out's rest value (the phasic population rate at rpe 0, 0.1326 at fixture seed 5) is
  not the signed conversion's zero (tonic level 0.2). Read as a level, a resting da_out stream
  converts to -0.34. The readout harness discloses it, and its response still holds 10/10 seeds.
  A baseline from a persisted running tonic estimate is logged open (reviewers C and D: not
  required now).
- The default tick reaches none of the engine connections (DESIGN-E5.md section 5). That work is
  F32 / G9 / G6, not GAP5.
- The fingerprints and the measured `response` values were recorded on the cloud box. If the
  final battery on Luan's machine gets a different `measured` for any engine edge, re-record with
  `python -m snn_data_lake.instruments.port_charge_probe --record-engine` in the same commit.
