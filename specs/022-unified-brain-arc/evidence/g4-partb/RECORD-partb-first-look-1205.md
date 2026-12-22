# RECORD -- G4 Part B, first look at H01 (2026-12-05, cloud; Luan's go 08:54Z "Run the first G4 Part B look at the H01 data in the cloud")

- Artifact: data/h01/h01_c3_graph.npz copied from Luan's machine (via the project files folder, kept out of git),
  sha256 a1d0491a...0549 = the pin in tools/h01_c3_graph_pin.json (verified in this checkout before the run).
- Instrument: src/snn_data_lake/instruments/h01_partb_tangential.py at head 2cc4d76d (PR 36 branch, which carries PR 23).
  T3 reference: tools/g4_t3_campaign.json, blob sha dc5e341d... = the committed blob at cbd8ce14 (the clone was
  unshallowed to reach it; the first H01 attempt refused on the missing commit before computing anything).

## Planted stage (positions, layer and sign only; 18:27-20:00Z, 4 workers, 5,595 s)

Record: planted-1205.json (this folder). All six rows hold as pre-registered; pooling sighted:

| row | seeds | reading | holds |
|---|---|---|---|
| flat_calibration | 10300-10307 | (bands) | - |
| flat_validation | 10308-10315 | RED_PATHWAY_FLAT | yes |
| gauss100 | 10316-10323 | RED_POOL | yes |
| exp100 | 10324-10331 | RED_POOL | yes |
| pathway_widths | 10332-10339 | (pooling gate) | sighted |
| pathway_flat | 10340-10347 | RED_POOL | yes |

## H01 read (20:0xZ): **REFUSED_FRAME**

Record: tools/g4_partb_campaign.json (reading REFUSED_FRAME, artifact sha, git head, harness hashes).
- The frame check runs before any edge is read (g4-wiring-prior.md 3.1 item 1). The soma-level violation fraction
  on the 14,215 H01 somata is **0.197 (2,805 somata)** against the pre-registered 5 % bar. The whole-band order check
  (amendment (f) F3) does NOT fire: median r falls monotonically with band index (band 0: 3,415 um; 1: 3,089;
  2: 2,667; 3: 2,307; 4: 1,989; 5: 1,592; 6: 1,274 um).
- Reading: the bands are ordered outward as a whole, but at the soma level about a fifth of somata have an r-order
  neighbour (within 5 each side) in the wrong band. So the single white-matter-circle centre does not give a radial
  coordinate that is monotone in layer at the soma level. Per the plan: **Part B takes no edge read; seeds
  10350-10357 were not read; no kernel, pathway or density record is produced.**
- Per the plan (line 903), the owner is told.

## Consequences (stated, not decided here)

- PR 23's provisional percept placement waits on Part B's density record. That record is not produced by a
  REFUSED_FRAME reading, so the provisional placement stays provisional with its dated expiry.
- W1 / Part D read `density_per_mm2` from Part B's record; still fixture-only.
- What follows a REFUSED_FRAME (a frame redesign, a different centre or a per-band frame) is a new dated design. The
  0.197 statistic was not seen before this run, and any redesign is fitted after it, which must be disclosed.
