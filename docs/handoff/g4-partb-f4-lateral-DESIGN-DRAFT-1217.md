# DRAFT r0, pre-data -- G4 Part B-L: a measured lateral kernel and sheet density over H01 (frame F4)

Thread "Build a measured G4 wiring instrument", 2026-12-17. Base: main b4480db3. Status: DESIGN ONLY, nothing built,
no seed claimed, no H01 edge read. For reviewers A and B (through the coordinator).

Goal: an instrument that can see an effect, so that ONE measured placement source can be proposed for
`grown_cascade.MEASURED_PLACEMENT_SOURCES` and G4 T2 proper can run on a measured kernel instead of the planted one.

## 0. Exposure (exactly what this draft looked at)

- The pinned artifact `h01_c3_graph.npz` in the project files folder, sha256 a1d0491a...0549 (= `tools/h01_c3_graph_pin.json`).
- Read: `xyz_nm` (positions) and `layer` (band labels) of the 14,215 somata. Counted pairs of somata by band pair and
  lateral distance (positions only).
- NOT read: no edge statistic was computed for output. Disclosure: one unused line at the end of the scratch script
  computed the edges' displacement vectors in memory; nothing from it was printed, saved or looked at.
- No seed was drawn. Every number below is deterministic geometry. Scripts: `/mnt/project-files/g4-partb-f4/`.

## 1. Why the Dec 5 instrument was blind (each cause checked on positions)

1. **The frame check could not test what it claimed to test.** H01's band labels are not observations with noise.
   They are a deterministic function of position through `placement.layer_of`, which reads three non-concentric
   circle pairs. Checked: `layer_of(x, y)` equals the artifact's `layer` on 14,215 of 14,215 somata. So:
   - with one centre (the white-matter circle) the violation fraction is **0.1973**, which reproduces the 0.197 of
     RECORD-partb-first-look-1205 exactly. That number measures how far apart the three circle centres are. It says
     nothing about H01's biology;
   - a depth coordinate built from the same circles (section 3) gives **0.000** violations by construction;
   - F2's "model noise floor 0.094" was a degree-2 polynomial failing to represent three circles. It was not
     label noise.
   No smooth one-centre frame could pass the 5 % bar, and a frame built from the circles passes it trivially.
   Either way the check is not a validity test. The real question is whether the circle fit matches the true
   laminar boundaries. These labels cannot answer it, because they ARE the circle fit, and the fit's own error is
   not quantified upstream (cortical_prior.LAYER_CIRCLES `accuracy_bound`). That has to be disclosed, not gated.
2. **F3 (3-D Euclidean) hid every short cross-band pair.** That was structural (RECORD-partb-f3-planted-1205).
3. **The gate was coupled to the hardest question.** The record was written only if all six planted rows held,
   including pathway-specific widths (pooling). T2 does not read pathway widths. It needs the global kernel
   (`a`, `sigma_um`, `c`, `lambda_um`), the pathway amplitudes, `density_per_mm2` and `um_per_step`
   (`g4_t2_cascade.planted_record`, `wiring_prior._check`). The pooling question blocked the record T2 needs.
4. **F3's region block 0 failure** (-155k to -336k nats on 2 of 8 seeds) looks like the held-out kernel being
   extrapolated outside the distance range the training blocks saw. This was not diagnosed on Dec 5 and is not
   re-run here. Section 4 removes the cause by construction.

## 2. Scope (simplicity first)

Part B-L measures ONE thing that is needed: a lateral (tangential) distance kernel with pathway amplitudes, plus the
tangential soma density, on H01 as released. Pathway-specific widths (arm P) are **report-only**. They never gate
the record. Part B2 (beta) is out of scope. Nothing here touches G3's files, the brainstem files or the live home.

## 3. Frame F4: boundary-interpolated laminar depth

- Signed distance to boundary k: s_k(p) = |p - c_k| - r_k (x-y in um, circles from `cortical_prior.LAYER_CIRCLES`).
- Band b(p) = the first k with s_k <= 0 (6 = Layer 1), which is `layer_of`'s rule.
- Depth u(p): for 1 <= b <= 5, u = (b - 1) + s_{b-1} / (s_{b-1} - s_b), a fraction across the band. White matter:
  u = s_0 / 300. Layer 1: u = 6 + s_5 / 300.
- Normal n(p) = grad u / |grad u| in x-y (central difference, h = 1 um, pinned). z is tangential.
- Per pair: n = the normalised mean of the two endpoint normals. d_rad = |dxy . n|,
  d_lat = sqrt(|d|^2 - d_rad^2) (3-D, z included).

Positions-only facts (section 0 scripts):

| fact | value |
|---|---|
| boundaries nested at every soma (boundary k inside k+1) | yes, 0 exceptions for all 5 pairs |
| u range over somata | -2.46 to 7.69 |
| angle between F4 normal and one-centre normal | median 3.1 deg, p90 9.6 deg, max 27.8 deg |
| slab extent (um) | x 638-3,810, y 340-2,290, z 0-168 |
| pairs with d_lat < 60 / 160 / 250 um (1/4 of somata as pre) | 1.45 M / 7.20 M / 12.0 M of 50.5 M |
| same-band pairs, same bins | 0.33 M / 1.59 M / 2.63 M |
| cross-band example, bands 5<->3 (L2/L4 in deep-to-superficial index) | 77.6 k / 386.7 k / 648.1 k (5->3) |

Unlike F3, short cross-band pairs come back, so pathway amplitudes (and P, report-only) can be seen.

**F4 validity checks (each one can fail):**
- V1 nesting: every soma has s_k <= 0 implying s_{k+1} <= 0 (a crossing makes u undefined). Currently 0 exceptions.
- V2 curvature: a pair whose endpoint normals differ by more than 10 deg is excluded. The count is recorded and
  D_CURV is the largest d_lat with fewer than 10 % excluded.
- V3 frame sensitivity (planted row R5, section 5): F4 must recover a kernel planted in the one-centre frame. This
  bounds the error of a frame mistake as large as the one we can measure (median 3 deg, max 28 deg).
- Disclosed, not gated: agreement with true lamination is untestable from these labels.

## 4. Model and scoring

- Binomial over all eligible ordered soma pairs (T3's eligibility, 2.2), binned at 1 um in d_lat and 25 um in d_rad:
  log p = log A_cell + log K(d_lat; theta) + log R(d_rad).
  - A_cell: pathway amplitude per (pre band x sign, post band x sign), as Part B's G arm.
  - K: T3's adopted form (the mixture: a, sigma, c, lambda), refit in d_lat. If the lateral form comparison picks
    another form, that is disclosed and the record carries the lateral pick (Part B amendment item 2, unchanged).
  - R: a free step function over d_rad bins (a nuisance factor). It soaks up laminar fall-off, so radial structure
    cannot pass as lateral width.
- Arms: **G** (above). **F** = lateral-flat twin (K = 1, same A and R). **P** = log-widths pooled by pathway,
  REPORT-ONLY.
- Scoring domain: d_lat <= D_MAX. D_MAX = min(D_CURV, the largest d_lat that every polar-angle region block holds
  in its training folds), pinned from positions before any edge is read. No held-out score is extrapolated beyond
  the training support (cause 4).
- Inference: unchanged from T3/Part B. Neuron folds decide (T_BAR 1.895), polar-angle region blocks must agree,
  the A4 degeneracy rule applies, and the null band is calibrated on planted-flat seeds (2.14 A5). The scoring
  code is reused from `h01_distance_kernel` and nothing is rewritten.
- Reading (first row that applies): REFUSED_FRAME (V1 fails) / REFUSED (the planted stage does not hold) /
  RED_LATERAL_FLAT (G does not beat F; the kernel factor goes out of the rule, the owner is told) / PASS (record
  written).

## 5. Positive control and sensitivity, run FIRST (positions, bands, signs and degree marginals only)

Every planted world has 70,001 edges (H01's count), A_cell drawn from `CONN_PROB`, and a planted radial factor
R*(d_rad) = exp(-d_rad / 200 um), so every row has strong radial structure the instrument must not mistake for
lateral width. 8 seeds a row.

| row | planted lateral kernel | must read | why |
|---|---|---|---|
| C | flat (calibration, 16 seeds) | (bands) | null band, locked by hash |
| R1 | flat lateral, R* only | RED_LATERAL_FLAT on >= 7/8 | radial leakage would be a false positive |
| R2a/b/c | Gaussian sigma 30 / 60 / 100 um | PASS, sigma within 10 % on >= 7/8 | recovery across the T2-relevant range |
| R3 | T3's mixture (sigma 42.8, lambda 104.3) | PASS, form = mixture, both widths within 10 % | the form T2 will read |
| R4 | Gaussian 60 vs 80 um (paired seeds) | fitted 95 % intervals disjoint on >= 7/8 | resolution: it can see a 33 % change |
| R5 | Gaussian 60 um planted in the ONE-CENTRE frame | PASS, sigma within 15 % | robust to a frame error as large as the measured one |

The stage HOLDS only if every row holds. If it does not, Part B-L ends REFUSED with no retuning on these seeds.

**Constructed reds (each mutant must make the planted stage FAIL, otherwise the build halts):** (a) units trap (nm
not divided by 1000); (b) normal rotated 90 deg (lateral and radial swapped): R2 must fail; (c) a held-out fold
seen by the fit (2.11 (d) disjointness assertion); (d) the score domain set past D_MAX: the training-support guard
refuses; (e) a record without `um_per_step`, or with an assumed density, is refused by `wiring_prior._check` and by
`grown_cascade.check_wiring`.

## 6. Density (written beside the kernel, from the same positions)

Tangential soma density per mm^2 of sheet, pooled and per band. Strip estimator: arc coordinate = integral of the
tangent along the u = 3 (mid-depth) iso-line. Count = somata (all depths, all z) in a 200 um arc strip. Area =
200 um x z extent (167.6 um). Only interior strips are used, and the strip width is pinned. Disclosed beside it:
Dec 5's projection of 2.7e4 per mm^2, and the adopted ASSUMED 1.1e5 per mm^2 (`placement.DENSITY_ASSUMED_PER_MM2`).
If the measured value differs from 1.1e5, the record states the distance scale factor sqrt(1.1e5 / measured). The
adopted assumed constant is not changed by this row. That would be a separate reviewed change.

## 7. The blocker this design cannot solve alone: `um_per_step`

The Dec 5 rule (grown_cascade.py, A+B 23:20Z) says a measured source "must state its density AND its um_per_step
from the same measurement". **No static EM connectome measures conduction speed**, so H01 can never satisfy that
sentence, and neither can any other volume EM dataset. Options for A+B:

- **(a) recommended:** amend the rule so a measured source states its density and kernel from the measurement and
  `um_per_step` as a separately cited constant, tagged `um_per_step_source: "assumed: <citation>"`. The record must
  also state that delays rest on it. A research round picks the value (unmyelinated intracortical axons, roughly
  0.1-0.5 m/s; the planted record's 300 um/step = 0.3 m/s at 1 ms/step is in range).
- (b) keep the rule. Then no measured source can ever exist, and T2 proper stays blocked for good.
- (c) a delay-free measured source (every link delay 0). This changes T2's design, and is not recommended.

## 8. Seeds, runs and where they happen

- New planted block: 80 seeds (16 calibration + 8 x 8 rows), claimed through the coordinator on the board. The G4
  block 10000-10999 is nearly used up and 10900-10947 is exposed.
- The ONE H01 read: Part B's confirmatory partitions 10350-10357 are still unread and unspent. They were reserved
  for a single H01 read under exactly one frame, and no frame has read them. Proposed: F4 is that one frame. A+B to
  confirm.
- Everything runs in the cloud. The pinned H01 file is already in the project files (sha verified). Part B's planted
  stage took 93 min on 4 workers, so this one should take about the same. The H01 read takes minutes. **Nothing is
  needed from Luan's PC** apart from the seed board claim.

## 9. Build plan (after A+B confirm this design)

1. `instruments/h01_partb_lateral.py`: the F4 frame (u, n, d_lat, d_rad, V1, V2, D_MAX), the R factor, and the
   planted rows. It reuses `h01_distance_kernel`'s fit and scoring. Tests with the reds of section 5 first.
2. Planted stage on the claimed seeds, then A+B read the planted record.
3. Only if it HOLDS: the one H01 read on 10350-10357 gives `tools/g4_partb_lateral_campaign.json`.
4. Only on PASS and after the section 7 ruling: a reviewed change adds `"part_b_lateral"` to
   `MEASURED_PLACEMENT_SOURCES` with its reds. For a live home that also needs Luan's yes (standing rule:
   approved as recommended).

## 10. Questions for A and B

1. Do you accept cause 1, that the soma-order check is not a validity test for circle-derived labels, and V1-V3
   as its replacement?
2. Should the record be decoupled from pathway pooling (P report-only)?
3. Section 7: option (a)?
4. Should 10350-10357 be the one F4 H01 read?
5. Are the R4 resolution bar (60 vs 80 um) and the R5 15 % tolerance right?

## 11. r1 (2026-12-17 ~23:45Z): folds of reviewers A and B (both CONFIRM WITH CHANGES on r0 e3c02e72). Where r1 differs from sections 0-10, r1 wins.

1. **Claim label (A, B).** Every record and claim calls the result "a lateral kernel in the circle-fit laminar frame".
   The record states that F4 is built from the same circles as the band labels, so its agreement with the labels
   is by construction, and its agreement with true lamination is untested.
2. **What V3 bounds (A).** R5 bounds a frame error only as large as the gap between the one-centre normal and the
   F4 normal (median 3.1 deg, max 27.8 deg). It does not bound the circle fit's own error, which is unknown. The
   record says so.
3. **No P fields in the record T2 reads (A, B).** P stays report-only and goes in a separate report block. Red:
   any pathway-width field reaching `wiring_prior._check` or `grown_cascade.check_wiring` from a Part B-L record
   is refused.
4. **um_per_step, option (a) (A, B).**
   - A dated amendment of the Dec 5 rule in grown_cascade.py goes in, with its research round, BEFORE any H01 edge
     is read. A measured source states its density and kernel from the measurement. `um_per_step` comes from a
     cited constant.
   - The record carries `um_per_step_source: "assumed: <citation>"` and the sentence "delays rest on an assumed
     speed". `check_wiring` requires that tag on any measured source, with a red. No text may call such a source
     "fully measured".
   - Red (e) is replaced. An assumed DENSITY is still refused. An assumed `um_per_step` passes only with its tag,
     and is refused without it.
   - Sensitivity line, pre-written into T2 proper's read: T2 is reported at 100 and 500 um/step (1 ms/step) beside
     the chosen value. If the reading flips inside that range, it is labelled "delay-dependent".
   - **Research round 1 (this thread, 23:4xZ):** Olah et al., "Accelerated signal propagation speed in human
     neocortical dendrites", eLife 2024;13:RP93781. In human L2/3 pyramidal axons (paired soma and axon-bleb
     recordings, n = 9, preprint v2), AP propagation was 0.851 +/- 0.387 m/s, with rat 0.848 +/- 0.291 m/s,
     P = 0.28. A reviewer showed that the v2 calculation overestimates speed, because the AP starts at the AIS. The
     authors' corrected formula (AIS at 35 um) is in the revised text. Classic short unmyelinated cortical axons
     are often given as about 0.3 m/s. **Value: open until round 2** reads the corrected figure from the version of
     record. The recommended default stays 300 um/step (0.3 m/s at 1 ms/step), which is inside 100-500, unless the
     corrected human figure falls outside that range. A and B sign the value before any edge read.
5. **10350-10357 (A, B).** Used only if the keeper confirms they are unread and unexposed, including by the Dec 5
   first look. They are single-use: if F4 ends REFUSED_FRAME, or REFUSED at the planted stage, they stay unread,
   and no later frame gets them. The record never calls the read independent confirmation. H01's edges were
   already fit by T3 in 3-D, and R3 plants T3's widths, so this is a re-analysis of an exposed dataset under a new
   frame.
6. **Why 33 % resolution (A).** T2 compares the kernel against its position-shuffled twin, a much larger change
   than 33 %. The finer change T2 is sensitive to is the density scale: distances scale with sqrt(density ratio).
   **Density gap, named up front as a T2 sensitivity (B):** Dec 5's projection of 2.7e4 per mm^2 against the
   adopted 1.1e5 per mm^2 is a factor of about 2 in distance (sqrt 4.1 = 2.02). A 33 % resolution sees a change
   one third of that size, so the instrument can tell which side of that gap the H01 kernel lies on.
7. **Density (A).** The record discloses edge effects from the 168 um z slab: z is fully counted in the strip and
   no z interior exists at a 200 um scale. Densities near the x ends of the arc and in band-edge strips are
   reported beside the pooled value.
8. **Scratch scripts (A, B).** The scripts are committed as run, with their sha256, in
   `specs/022-unified-brain-arc/evidence/g4-partb-f4/`. That includes `geo3.asrun.py.txt`, the as-run file with the
   unused edge-displacement lines. `geo3.cleaned.py.txt` drops those lines and is the only copy kept as working
   code (the project files copy is the cleaned one). The as-run tail defined `pre`/`post` and computed the
   displacement array; nothing was printed or saved.
   - geo.py.txt 07b36894...3548, geo2.py.txt 56d6e434...19ea, geo3.asrun.py.txt d6190292...898d,
     geo3.cleaned.py.txt 52a1131b...bd299, geo4.py.txt a81ed70a...b170a.
9. **Seeds (A).** 80 planted seeds are claimed on the board before any run. Ask: one contiguous unclaimed block of
   80 (candidate 56000-56079, which the keeper checks). Layout: calibration +0..+15, R1 +16..+23, R2a/b/c
   +24..+47, R3 +48..+55, R4 (60 and 80 um share seeds) +56..+63, R5 +64..+71, spare +72..+79.

## 12. r2 (2026-12-17, build sizing found while starting the build; pre-data, no seed, no edge). Where r2 differs, r2 wins.

The r1 model as written (a free radial step at 25 um per pathway cell, 1 um lateral bins over the whole sheet) does
not fit in memory. The Part B histograms are [group, group, cell, bin] with 196 cells and about 4,500 one-micron
bins. They already take about 176 MB per fold array. A per-cell radial step at 25 um (about 80 bins) would multiply
that by 80. The changes below keep the model's meaning and fit in about 1 GB per worker (cloud box: 4 cores, 15 GB):

1. **R is shared across cells, not one per cell:** log p = log A_cell + log R(d_rad) + log K(d_lat). A_cell keeps
   per-pathway amplitude. R carries the laminar fall-off common to all pathways. Fit: alternating closed-form
   profiles (A given R and K, then R given A and K) inside the same Nelder-Mead over K's parameters, stopped at a
   relative change of 1e-9 in log-likelihood, and capped at 50 sweeps with a red if the cap is reached.
2. **Radial bins:** 100 um wide over 0-1,000 um, plus one overflow bin (11 bins).
3. **Lateral bins:** 2 um wide up to D_MAX. D_MAX is pinned from positions (V2 and block support) and is expected
   to be 500-1,000 um. The width grid's top (3,162 um) is clipped to D_MAX. A fitted width within 10 % of D_MAX
   reads "degenerate" under the A4 rule.
4. **Sizing:** [25 fold pairs x 196 cells x 11 radial bins x up to 500 lateral bins] x int64 = about 216 MB per fold
   array, and 6 arrays (n and k for folds, blocks and interior) = about 1.0 GB per worker. The planted stage runs on
   4 workers in the cloud.
5. **R1's planted R*** (exp(-d_rad / 200 um)) is then a shape the shared R can represent up to bin width. R5 and R2
   are unchanged.
6. **Red added:** a planted world with R* only and no lateral kernel (R1) must also read RED_LATERAL_FLAT when R is
   REMOVED from the fit, OR show the leak. This is reported, not gated. It shows what the nuisance factor buys
   (a sham of the fix).

## 13. r3 (2026-12-17 ~23:45Z): folds of A (CONFIRM WITH CHANGES) and B (CONFIRM WITH ONE ADDITION) on section 12. Where r3 differs, r3 wins.

1. **New gated planted row R6 (A, B): radial fall-off that differs by pathway.** Gaussian lateral kernel at 60 um.
   Planted R* = exp(-d_rad / L_cell), with L_cell = 100 um in half the cells and 300 um in the other half. The
   halves are split by band pair (cells sorted by pre band, then post band, split at the pair-count median, so each
   half holds about half the pairs). Bar: PASS with sigma within **10 %** on >= 7/8 seeds. That is B's tolerance,
   the stricter of the two (A asked for 15 %). The planted spread, 100 vs 300 um, is B's, and it is wider than A's
   150 vs 300, so passing this row also covers A's reading. If R6 fails, the shared R is disclosed as a limit and
   the planted stage does NOT hold. Seeds: the spare block, 56072-56079 (layout 11.9: +72..+79). The spare is now
   used up.
2. **Convergence (A).** An alternating sweep converges when the relative change in total log-likelihood is
   < 1e-9. A fit that hits the cap of 50 sweeps first is REFUSED and never scored: it reads REFUSED (no
   convergence), and the seed is reported. Red: a planted case run with the cap forced to 1 sweep must read
   REFUSED, not a score.
3. **Degenerate width (A), numbered before any data:** a fitted sigma or lambda above **D_MAX / 3** reads
   DEGENERATE. This replaces r2's "within 10 % of D_MAX".
4. **Pinned bin edges (A):** radial edges 0, 100, ..., 1,000 um plus overflow. Lateral edges 0, 2, 4, ... um up to
   D_MAX. D_MAX is written into the record with its derivation (D_CURV and the block-support value).
5. Unchanged and agreed by both: shared R, 100 um radial bins, 2 um lateral bins, the R-less sham as report-only,
   about 1 GB per worker. R1 stays gated.

## 14. r4 (2026-12-18 ~00:1xZ): V2 as written cuts at 316 um; replaced by a laminar shell and a frame-ambiguity rule (positions only, no seed, no edge). Where r4 differs, r4 wins.

While pinning D_MAX from positions (scripts `dmax*.py.txt` in the evidence folder, sha256 in git), I found:

| measurement (all ordered soma pairs, positions only) | result |
|---|---|
| V2 as written (endpoint normals > 10 deg apart): largest D with < 10 % excluded | **316 um** (5 deg: 0; 15: 528; 20: 740; 30: 1,216) |
| same-band pairs only, 10 deg: share excluded below 600 / 1,000 um | 0.37 / 0.57 |
| frame ambiguity, \|d_lat(n_i) - d_lat(n_j)\| > max(5 um, 10 % d_lat), all pairs, below 300 um | 0.63 |
| the same, pairs with d_rad <= 100 / 200 / 300 / 500 um, below 1,000 um | 0.000 / 0.056 / 0.235 / 0.449 |
| pairs with d_rad <= 200 um and d_lat < 1,000 um | 37.7 M ordered pairs |

Reading: the 10 deg rule measures the sheet's own curvature (normals turn about d / r, so 600 um on a 1.5 mm
circle is 23 deg). That is not a frame fault, and with D_MAX/3 as the degenerate bar it would make the T3 lambda
(104 um) degenerate. The quantity that matters is how much d_lat changes between the two endpoint normals. That
change is small for pairs close in depth and large for pairs far apart in depth, whatever their lateral distance.
This is the same geometry that blinded F3.

Changes:
1. **Laminar shell:** only pairs with d_rad <= **200 um** enter the fit, the planted draw's scoring and the
   record. The claim label becomes "a lateral kernel in the circle-fit laminar frame, within a 200 um laminar
   shell". Pathway amplitudes exist only for cells with shell pairs. Cells with none take the pooled amplitude,
   as now.
2. **V2 is replaced by frame ambiguity:** a pair with \|d_lat(n_i) - d_lat(n_j)\| > max(5 um, 0.10 d_lat) is
   excluded, and the count is recorded. D_AMB = the largest D with < 10 % of shell pairs excluded (positions:
   3,000 um+, 5.6 % below 1,000 um). The 10 deg endpoint-normal angle is reported, not gated.
3. **D_MAX = min(D_AMB, block support, 1,000 um).** Positions give 1,000 um (block support 1,836 um; 1,000 is the
   memory cap of section 12). The DEGENERATE bar is D_MAX / 3 = 333 um.
4. **Radial bins:** 25 um over 0-200 um (8 bins, no overflow: the shell has none). This is finer than r2's 100 um,
   which answers B's point that coarse bins leave R* variation inside a bin. Lateral bins stay at 2 um.
   Sizing: 25 x 196 x 8 x 500 x int64 = 157 MB per fold array, about 0.75 GB per worker.
5. **Planted rows unchanged.** Every planted world still draws edges over all pairs at H01's count. Only shell
   pairs are scored. R6's 300 um radial cells are then seen only out to 200 um. R6 keeps its bar.
6. Red added: a fit fed one pair with d_rad > 200 um refuses.

## 15. r5 (2026-12-18): folds of A and B (both CONFIRM WITH CHANGES) on section 14. Where r5 differs, r5 wins.

Positions-only counts (`cellcount.py.txt`, `shell-counts.json` in the evidence folder, under r4's rules):
35,468,942 ordered shell pairs are kept and 5.98 % of shell pairs are excluded as ambiguous. 73 of 196 cells have
any shell pair, 60 have >= 10,000, and those 60 hold 99.86 % of the kept pairs.

1. **Measured vs not measured, per cell (A 1, B 1).** Minimum = **10,000 kept shell pairs**, fixed now, before any
   edge read. A cell at or above it has a MEASURED amplitude (the record gives the count). A cell below it reads
   NOT MEASURED. In the record such a cell carries its planted value, tagged `"assumed: CONN_PROB"` (A's wording).
   The pooled amplitude the fit gives it is internal to the fit and is never exported. This reconciles B's
   "pooled": pooled is how the fit treats it, and CONN_PROB is what the record and T2 carry. T2's read lists which
   amplitudes it used as measured and which as assumed.
2. **Depth extrapolation (B 2).** The kernel is measured within 200 um of depth only. The record says so. If T2
   wires units farther apart in depth than that, T2's record says the kernel is extrapolated there, or T2
   restricts its claim to the shell.
3. **Same restriction for the planted stage (A 2, B 3).** R1-R6 run through the same code path (`f4_bins`: shell,
   D_MAX, ambiguity) as the H01 read. Every R2-R6 bar is read on shell pairs only. Each planted record reports
   the shell-pair count (35,468,942 kept, the same for every world because it depends on positions only), the
   shell edges drawn per seed, and the excluded share per d_lat bin.
4. **D_MAX (A 3)** = min(1,000 um, the section 4 region-block training-support limit, D_AMB). The support guard
   still sits on top. Positions give 1,000 um.
5. **R4's interval (pinned here, used by the build):** over the five neuron-fold training fits,
   mean +/- t(0.975, 4) x sd / sqrt(5), with t = 2.776.

## 16. r6 (2026-12-21 ~06:4xZ): dbar, density fix, um_per_step value. For A and B. Where r6 differs, r6 wins.

1. **dbar (D22), asked by the G4 wiring-check thread (PR 128).** The H01 read's record writes `dbar` as defined in
   the 2026-10-04 amendment: 2E/N of the symmetrised simple graph induced on L2-L6, with N, E, the reciprocal pairs
   and the reconstruction-density disclosure. It uses the existing `dbar()`. It is an aggregate edge read, so it is
   taken only inside `score_h01_f4`, after `validate_planted_f4` passes, and is written on PASS only. The check that
   a recompute reproduces E exactly carries over.
2. **Density: the strip estimator as built is not a sheet density (found on positions, `density-f4.json`).**
   Pooled 2.63e4 per mm^2, but the 16 interior strips range from 477 to 54,254 per mm^2 (SD 2.2e4). The rectangular
   slab cuts the curved sheet, so strips at the low-arc end hold only part of the depth column. Fix proposed:
   pooled density = the mean over **full-depth strips only**. A strip is full-depth when every band 1-5 (L6-L2)
   has somata spanning at least 80 % of its own thickness inside it. Interior full-depth strips sit on a plateau
   at about 5.0e4 per mm^2 (strips 10-15). That is a scale factor of about 1.48 against the assumed 1.1e5, and 0.73
   against Dec 5's 2.7e4. The tapered strips are reported, never pooled. A red: a synthetic slab that cuts a
   uniform sheet must give the true density under the full-depth rule and must not under the all-strips rule.
   Positions only; nothing here reads an edge.
3. **um_per_step, research round 2** (`/mnt/project-files/g4-partb-f4/UM-PER-STEP-RESEARCH-R2.md`). No corrected
   human value is published. Every version of Olah et al., up to the version of record (eLife 13:RP93781,
   2025-04-24), prints 0.851 +/- 0.387 m/s. Corrections recomputed from their group means give about 0.65-0.76 m/s.
   Other direct measurements: mouse PV 0.46 and SST 0.38 (Li 2014); mouse FS 0.6 and SOM 0.9 (Casale 2015); mouse
   PV 0.13 at room temperature (Micheva 2021); macaque V1 in vivo median 0.33 (Girard 2001, taken from a
   re-analysis). The human figure falls **outside** the pre-registered 100-500 um/step. Proposal for A and B:
   - chosen value 600 um/step (0.6 m/s), tagged "assumed: median of direct body-temperature measurements";
   - T2 sensitivity line moves to 300 and 900 um/step (was 100 and 500);
   - at links under 1 mm this is 1-4 steps of delay.

## 17. r7 (2026-12-21 ~07:3xZ): fold of B (CONFIRM WITH CHANGES) on r6. A's verdict pending. Where r7 differs, r7 wins.

1. **dbar gate (B).** dbar is taken right after `validate_planted_f4` passes, **whatever the H01 lateral
   verdict** (built: `score_h01_f4` returns `dbar` in every outcome after validation; it is also in the PASS
   record). **Truncation (B, MEDIUM):** `f4_dbar_by_z` adds the mean symmetrised degree of L2-L6 somata in the
   central z third against the outer thirds, and by distance to the nearest z face in three equal bins. If the
   central value is higher, the record labels dbar **"LOWER BOUND"**, and Part E carries that label.
2. **Density (B).** Cover sweep on positions (`density-cover-sweep.json`):
   - at cover 0.7: 7 strips (9-15), 4.85e4 per mm^2. Strip 9 enters with its L2 span at 0.71;
   - at cover 0.8 and 0.9: the same 6 strips (10-15), 5.12e4 per mm^2.
   So 80 % does not decide the value. The plateau rests on 6 strips (10-15).
   **Somata counted: neurons only.** The c3 graph's nodes are of types pyramidal, interneuron, spiny stellate and
   atypical spiny (codes 7 / 4 / 8 / 3), with no glia, so this is a neuron density and Part E's N rule reads it as
   one.
3. **um_per_step (B).**
   - **Median rule:** the median of direct axonal measurements at body temperature, one value per cell class per
     study: Olah human pyramidal (recomputed 0.65-0.76, tagged "recomputed, unpublished"; the published 0.851 is
     kept beside it), Li PV 0.46 and SST 0.38, Casale FS 0.6 and SOM 0.9. The median is 0.60.
   - **Excluded:** Micheva (room temperature). Girard (in vivo macaque horizontal connections, median 0.33) is
     excluded from the rule; r8 (section 18, item 3) replaces the reason given here, which was wrong. With Girard included, the median is 0.53 m/s (530 um/step).
   - **Cell types:** PV/FS and SST/SOM interneuron axons mixed with pyramidal axons. The most link-like sources,
     Olah's pyramidal axons and Girard's horizontal connections, sit at the two ends of the range.
   - **Delay rounding (as built):** `grown_cascade.delay_of` = floor(distance / um_per_step), with no one-step
     minimum. At 600 um/step, links under 600 um get delay 0 and links of 600-1,000 um get 1. At 300, the delays
     are 0-3. r6's "1-4 steps" assumed a ceiling and is corrected here.
   - **T2 sensitivity:** T2 reports its verdict at 300, 600 and 900 um/step, and also under a ceiling-rounding
     variant at 600. It says so if any of these flips the verdict.

## 18. r8 (2026-12-21 ~07:5xZ): fold of A (CONFIRM WITH CHANGES) on r6/r7. Where r8 differs, r8 wins.

1. **dbar label is unconditional (A).** The slab is 167.6 um thick and the reconstruction is incomplete, so
   every soma loses partners and dbar can only be read low. `f4_dbar_by_z` now always sets `lower_bound: True` and
   the label "LOWER BOUND", and the label states the central-third and outer-thirds degrees with their n. The
   z-thirds comparison is kept as a disclosure, not as the trigger. Red: a distance-dependent graph in a thick box,
   cut to the slab, must read a lower dbar than the box, with the central third higher than the faces
   (`test_f4_dbar_slab_cut_reads_lower_and_centre_higher`). **dbar is usable by Part E only alongside a PASS
   planted record** (it is taken after `validate_planted_f4`; a REFUSED planted stage means no dbar at all).
   Key names stay `dbar["lower_bound"]` and `dbar["label"]` (PR 128 reads them).
2. **Density in the record with its plateau SD (A).** `score_h01_f4`'s record now carries
   `density = f4_density_full_depth(pop)`: pooled 5.12e4 per mm^2 over strips 10-15, SD across those strips
   about 2.8e3 (5.5 %), lowest strip 15 at 4.66e4. Strip 9 passes at cover 0.7 but reads 3.26e4 (36 % low); with
   it the pooled value is 4.85e4, a 3 % change in the distance scale (sqrt ratio). A population with no full-depth
   strip records the refusal inside the record (`pooled_per_mm2: None`), and the kernel record stands. The
   assumed constant (`placement.DENSITY_ASSUMED_PER_MM2`, 1.1e5) moves only on a separate A+B decision.
   **Neurons only, enforced:** `f4_load_pop` asserts every type code lies in {3, 4, 7, 8} at load and refuses
   otherwise (`f4_check_types`; red `test_f4_types_outside_neurons_fail_closed`). The pinned file passes.
3. **Girard's exclusion, verified reason (A).** Checked against the source re-analysis (arXiv 2510.23391, of
   Girard, Hupe & Bullier 2001): the V1 horizontal velocities are **orthodromic** latencies of single units,
   timed from the start of the stimulation artifact to the foot of the recorded spike, with **no collision
   test**, so the recorded spike is most likely post-synaptic. Each latency therefore contains the synaptic
   delay and the time to threshold as well as conduction. The cascade adds its own integration step on top of
   `delay_of`, so including Girard would count that time twice. Antidromic recording with a collision test was
   used only for the V1-V2 pathway (one intracortical pair), which is not a horizontal V1 link. Girard stays
   out; the UNVERIFIED mark is dropped. With Girard in, the median would be 0.53 (530 um/step), inside T2's
   sensitivity range.
   **Constant speed is an assumption:** in that re-analysis apparent speed rises with distance (about 1.38 m/s
   near 3 mm, about 3.4 m/s beyond 5 mm). Within F4's D_MAX of 1 mm a constant is the simplest reading, and it
   is labelled assumed.
   **Cell classes:** four of the five values in the median rule are interneuron axons (Li PV, Li SST, Casale FS,
   Casale SOM). The one pyramidal value is Olah's, entering as the recomputed 0.65-0.76 (the published 0.851
   beside it). Using either end, or the published value, the median stays 0.60.
4. **Delay rule and what T2 tests (A).** `delay_of` stays floor with no one-step minimum. Consequence, written
   down now: at 600 um/step most kernel-weighted links get delay 0, so **T2 at the chosen value tests wiring,
   not timing**. `f4_delay_histogram` is pre-written and goes in the record: share of kernel-weighted links
   (kept shell pairs per lateral bin times the measured kernel) at each delay, floor at 300 / 600 / 900 and
   ceiling at 600. **T2's verdict sentence states the delay-0 share** at its chosen value.
5. **Record status.** `um_per_step` stays None and OPEN in the record until A and B sign 600 um/step with its
   tag `um_per_step_source: "assumed: <citation>"`; `usable_by_t2` stays False until every `F4_OPEN` item closes.

Build: head after this section; 18 F4 tests pass by direct import (cloud has no torch for pytest's conftest).
The planted stage (88 units on 56000-56079) is running on code 78f55f24; nothing in r8 touches the planted path.

## 19. r9 (2026-12-21 ~08:1xZ): A and B CONFIRM r8; um_per_step signed; amendment built; Part E keys agreed.

1. **um_per_step = 600 um/step, signed by A and B**, with B's wording precision. `F4_UM_PER_STEP` and
   `F4_UM_PER_STEP_SOURCE` in the instrument; the record writes both, and the um_per_step item leaves `F4_OPEN`.
2. **Dated amendment of the Dec 5 rule** (in `grown_cascade.py` above `MEASURED_PLACEMENT_SOURCES`): a static
   connectome measures no conduction, so um_per_step is measured or a cited assumed value, and its tag says which.
   `check_wiring(..., um_per_step, um_per_step_source)` refuses a linked batch unless the tag reads
   `measured: <what>` or `assumed: <citation>` with a non-empty body (`check_um_per_step_source`);
   `GrowthLoop(um_per_step_source=)` carries it. Red: `test_check_wiring_refuses_an_untagged_um_per_step`. The
   density half of the Dec 5 rule is unchanged; `MEASURED_PLACEMENT_SOURCES` stays empty until the H01 read.
   B's note: the chain rule charges each link delay + 1 steps (grown_cascade.py:88-92), so a delay-0 link is
   never instantaneous.
3. **Part E keys (agreed with the PR 128 thread):** the record adds `frame: "f4_laminar_lateral"`; Part E
   accepts `part_b_lateral` only with that frame. Density keys stay as written (`density.per_band_per_mm2`,
   `density.pooled_per_mm2`, `density.refused`). Cross red: whichever PR lands second builds a real
   `score_h01_f4` record and feeds it to `g4_part_e.t4_inputs`; this PR will save one planted-population record
   under `tests/fixtures/` once the planted stage ends.

## 20. r10 (2026-12-21 ~08:3xZ): B's r9 conditions (B CONFIRMS r9; A's narrow look pending).

1. **Fixture vs real read (done in code).** `score_h01_f4(..., edges_source=)` is keyword-required and must be
   `"h01"` or `"planted: <what>"` (else ExposureRefused). The record carries `planted` (True unless "h01"),
   `edges_source`, and `edges_sha256` (item 2), and a planted record's exposure note reads "PLANTED FIXTURE:
   edges are not H01's; never a reading of H01". The saved fixture will be named
   `tests/fixtures/f4_record_PLANTED_FIXTURE.json`. Part E's cross red checks both ways: refused as saved,
   accepted once the test strips the marker and sets `synthetic: true`. **Seed board:** 10350-10357 are F4's
   fold-partition seeds; running them on planted edges exposes no H01 edge, so it does not spend the single
   H01 read. It is still a use of those seed values, so the keeper gets a board note ("fixture use on planted
   edges, H01 unread") before the fixture is built. `run_planted_f4`'s own record is a different shape, and Part E
   never reads it.
2. **Edges fingerprint (done):** `edges_sha256` over the int64 pre/post arrays.
3. **Tag journaled and taken from one wiring record (owed, with the consumer change):** journal the tag or the
   wiring record's id with the links; GrowthLoop takes value and tag from the one wiring record, not two free
   arguments; red: a pair that differs from the record is refused.
4. **Tag wording (done):** the 600 tag ends "median 0.60 m/s, one step = 1 ms, so 0.6 m/s = 600 um/step".
5. **B's LOW on r10 (done):** `edges_source="h01"` is refused unless `artifact_sha256=` equals the pinned
   artifact sha (the value `t3._verified` returned when the driver loaded the file); the record writes it.
   Planted records write `artifact_sha256: None`.

## 21. r11 (2026-12-21 ~08:3xZ): A CONFIRMS at 62ecb4c1; A's two lows.

1. **Owed with the consumer change:** `check_um_per_step_source` accepts any `measured: <text>` today. Once value
   and tag come from one wiring record (section 20 item 3), a `measured: ` tag names that record by id or sha;
   red: a `measured: ` tag with no matching record is refused.
2. **Done now:** the H01 read driver `read_h01_f4(path, planted_record)` does ONE `t3._verified` load and takes
   the population, pre / post and the sha from that same load, then calls `score_h01_f4(..., edges_source="h01",
   artifact_sha256=sha)`. Red: a file that is not the pinned artifact is refused at load
   (`test_f4_read_h01_refuses_a_file_that_is_not_the_pinned_artifact`). Not run; runs only on the go after A+B
   read the planted record.

## 22. r12 (2026-12-21 ~08:4xZ): D's code read at fdf8a505 (CONFIRM WITH CHANGES); C queued.

1. **Edges tied to the file (D medium, option a):** the public `score_h01_f4` refuses `edges_source="h01"`;
   only `read_h01_f4` reaches the H01 branch, through the private `_score_f4`, with the population, pre / post
   and sha of its one verified load. Red: a direct call with "h01" and planted edges refuses.
2. **Provenance (D medium):** an H01 record carries `provenance()` (git head + harness hashes, as T3's record
   does) so Part E can gate on it the way `check_t3_record` does. Planted records write `provenance: None`.
3. **Single use built (D low-medium, coordinator's preference):** `read_h01_f4` refuses while
   `F4_H01_RECORD` (`specs/022-unified-brain-arc/evidence/g4-partb-f4/RECORD-f4-h01.json`) exists. Red:
   `test_f4_read_h01_is_single_use`.
4. **Lows:** the `except ImportError: assumed = 1.1e5` fallbacks are gone (density reads
   `placement.DENSITY_ASSUMED_PER_MM2` only); the record's `density_scope` reads "neurons in the c3 graph only
   (types 3, 4, 7, 8); a LOWER BOUND for detection, as dbar". The one-wiring-record pair and the
   `measured: ` record match stay owed with the consumer change (sections 20.3 and 21.1).
5. **D's note for the record:** today every `SILENCING_SITES` row that is still open refuses every linked batch
   before `check_wiring` reaches the tag check, so the um_per_step tag gate fires only in tests until those
   sites are closed.
6. **D's low on r12 (built, stronger than the procedural rule):** `read_h01_f4` writes `RECORD-f4-h01.json`
   itself (exclusive create) before it returns, so the read is spent the moment it returns; committing that file
   is the next step, with nothing between. Red: `test_f4_read_h01_writes_its_record_and_the_second_read_refuses`.

## 23. r13 (2026-12-21 ~09:5xZ): C's code read at 49fe4cb6 (CONFIRM WITH FOLDS); the one required fold.

`read_h01_f4` serializes the result fully, writes it to a temp file beside the record (exclusive create, fsync),
then links it into place with `os.link` (atomic; refuses an existing record) and removes the temp file. A failed
or killed write leaves no record and no temp file, so the read is not spent. Red:
`test_f4_read_h01_a_failed_write_does_not_spend_the_read` (a failed link leaves nothing; the next read runs and
writes its record).

## 24. RECORD: the F4 planted stage (2026-12-22 ~03:45Z). For the A+B read.

Run on code 78f55f24 (planted path unchanged since), H01 positions only (no edge read), 88 units on seeds
56000-56079 (board line 183), 4 cloud workers, 2026-12-21 06:21Z to 2026-12-22 03:4xZ (restarted after container
stops; units are resumable and deterministic). Record: `evidence/g4-partb-f4/planted-f4.json`
(sha256 076434f5c2ed...), assembled by `/mnt/project-files/g4-partb-f4/aggregate_f4.py`, which reads every row
with the instrument's own `read_partb_f4` / `f4_row_holds` and then `validate_planted_f4` (passes).

**ALL ROWS HOLD.** Calibration (16 seeds) bands: G-F neuron 7.17, interior 7.26, region 1.49-3.18.

| row | reading | fitted sigma per seed (um) |
|---|---|---|
| R1 radial only (flat) | RED_LATERAL_FLAT (the red fires) | - |
| R2a gauss 30 | PASS | 29.9-30.1 |
| R2b gauss 60 | PASS | 59.8-60.1 |
| R2c gauss 100 | PASS | 99.8-100.4 |
| R3 mixture (sigma 42.757) | PASS | 42.4-42.8 |
| R4 gauss 60 vs 80 (same seeds) | PASS, resolved | 59.7-60.1 vs 79.7-80.2 |
| R5 gauss 60 planted in the one-centre frame | PASS (15 % bar) | 60.3-60.6 |
| R6 split radial (100/300 um by band pair) gauss 60 | PASS (10 % bar) | 59.7-60.2 |

Next, each on its gate: the A+B read of this record; the planted fixture
(`tests/fixtures/f4_record_PLANTED_FIXTURE.json`, board line 199); then the one H01 read on 10350-10357 on the
coordinator's go, via `read_h01_f4` and the job note.

## 25. r14 (2026-12-22 ~04:2xZ): DATED PRE-DATA AMENDMENT, A's read of the planted record (A SIGNED: it holds). Before the H01 read; H01 edges and 10350-10357 still unread.

1. **Degenerate is judged per part (A, medium).** The H01 record's two-part kernel (Gaussian + rho x
   exponential) flagged DEGENERATE if either width exceeded D_MAX / 3. On the 7 Gaussian-only planted worlds the
   exponential part has no data, and A found the flag firing on 48 of 280 fits, each carrying under 1.7e-7 of
   the kernel. Now (`f4_degenerate_parts`): each part's share of the kernel's expected links over the scored
   domain (kept shell pairs per lateral bin x the part, the delay histogram's weights) is computed; a part with
   share < 1 % (`F4_PART_MIN_SHARE`) is "not identified" and never judged; DEGENERATE iff a judged part's width
   exceeds D_MAX / 3. The record writes `degenerate` (still a real bool for Part E), `part_shares`,
   `parts_judged`, `parts_not_identified`, `part_min_share`. Red:
   `test_f4_degenerate_judges_only_parts_carrying_one_percent`. The planted rows' own check (`f4_degenerate` in
   `f4_row_holds`, signed record) is not changed; A's latent low on it (it reads lambda although a Gaussian fit
   has no use for it) is disclosed here: it can only over-flag, and no planted row was flagged.
2. **Form label (A, medium-low).** The record carries `form_note`: on 3 of the 7 Gaussian-only planted worlds
   form selection picked the two-part form, so a two-part form on H01 is not evidence for a second part, nor for
   agreement with T3. (A, r14 follow-up, pre-read:) it also says that on 26 of the 280 Gaussian-world fits the
   exponential part carried 1-3.5 % of the kernel and so was judged, so a judged exponential part is no evidence
   of one either.
3. **Provenance of the planted verdicts (A, low).** Units were computed by code at 78f55f24 (the first 15 from the
   branch tree at 78f55f24-110fb3b5, the rest from a worktree pinned at 78f55f24; the planted path did not change
   between them). Bands and row verdicts were computed by `aggregate_f4.py` importing the branch at 3e9dd4ba.
   Run scripts committed beside the record, sha256 prefixes: run_f4w ff7d4bbd09a6, run_f4rev e01091a972b3,
   run_f4mid 2731a4813d2e, run_f4low c6d74a7f5f5e, run_f4one 5556d8329219 (single-unit helpers for the tail),
   aggregate_f4 f86fd55bbe02, fixture_f4 e9991393e035.
4. **R-less sham (A, low): not run, owed, report-only.** The agreed sham (R1's world fitted with the radial factor
   removed, to show what R buys) is planted-only and gates nothing; it can run after the H01 read without
   touching the read's rules. It needs a fixed-R option in the fit, built after the read with its own small review
   and kept off on the H01 path, with a test that the H01 path is unchanged.

## 26. r15 (2026-12-22 ~04:3xZ): B SIGNS the planted record (at 23d3452b) and CONFIRMS r14 with one change. Dated pre-data; H01 edges and 10350-10357 still unread.

1. **A part that is not identified is dropped from the exported kernel (B, medium).** `wiring_prior.kernel_shape`
   divides by (a + c), and T2 and Part E both read it. B found 30 of the 280 Gaussian-row fold mixture fits on a
   spike (rho > 1, up to 3,590; lambda under about 1 um): r14 marks them not identified, yet with c = rho the
   served kernel at 50 um fell to 0.0003-0.0059 of the true value. Now (`f4_export_weights`): the record exports
   a = 1 if the Gaussian part is judged, else 0; c = rho if the exponential part is judged, else 0; the fitted rho
   is kept as `rho_fitted` (report only). a = 0 is for the consumer to refuse (Part E's T4 N gate). Red:
   `test_f4_export_drops_a_part_that_is_not_identified` (spike fit exports c = 0, kernel within 10 % of the true
   Gaussian at 20 and 50 um, where c = rho served under 1 %; both parts judged keeps c = rho). Caveat (B): this
   rests on the fold fits; the record has no all-pairs mixture fit on the Gaussian rows.
2. **The 1-3.5 % exponential parts (B low 1): A's option is kept**, not a 5 % bar: the threshold stays 1 % and
   `form_note` says a judged exponential part is no evidence of one (section 25 item 2, added at 308a5781).
3. **Section 24 wording (B low 2):** the R4 interval is not a calibrated CI (jackknife SE 0.22 vs the 0.153
   half-width at 60 um); R5's frame error biases sigma up by 0.86 %; R1 only replicates the calibration's null
   world (it tests the radial leak, not a new null).
4. **D_MAX (B low 3):** D_MAX is the hard-wired 1,000 um cap; r3 item 4's derivation in the record and the
   training-support guard are still owed (disclosed, not built before the read).
5. **Per-unit provenance (B low 4):** from the next run, each unit records its git head and a dirty flag (owed).
6. **Which form is exported (B low 5), dated line:** the record exports the mixture fit (`SCORED_KIND`, the form
   the verdict was earned by), whatever `form_selected` says; `form_selected` is disclosed only. Section 4's
   "the record carries the lateral pick" means it is disclosed, not exported.

## 27. r16 (2026-12-22 ~04:4xZ): A CONFIRMS r15; B CONFIRMS r15 with one more change. Dated pre-data; H01 edges and 10350-10357 still unread.

1. **A judged part narrower than one lateral bin is DEGENERATE (B, medium).** Under 2 um only
   rho x exp(-1/lambda) reaches the data, through the first bin, so rho and lambda are not measured apart and the
   exported c would be arbitrary while it still sets T2's scale through 1/(a + c). `f4_degenerate_parts` now
   reads DEGENERATE when a judged part's width is under `F4_LAT_BIN_UM` (2 um) as well as over D_MAX / 3. Planted
   readings are unaffected (narrowest judged part in all 320 mixture fold fits: 13.7 um, per B). Reds, both on
   the planted record's own shell census (`test_f4_export_drops_a_part_that_is_not_identified`): (a) R4_gauss80
   seed 56060's fold fit (sigma 80.1, lambda 0.115, rho 3589): exponential share 0.0004, not identified, c = 0,
   served kernel within 10 % of truth at 20 and 50 um; (b) the sigma 60 / lambda 1 / rho 3590 spike: share 0.66,
   judged, DEGENERATE. R3's widths read not degenerate. r15's red no longer hard-codes `parts_judged`.
2. **Delay histogram on the exported weights (A).** `f4_delay_histogram` is fed (a, c) from `f4_export_weights`,
   the kernel T2 is served, not the fitted rho.
3. **Numbers (A, B):** with unidentified parts dropped, all 280 Gaussian-world fold fits serve 0.916-1.019 of the
   true kernel; the low end (R2a) comes from the 26 fits whose spurious exponential part carries 1-3.5 % and is
   still exported, about 3 % in width terms, inside the 10 % bar. Section 26 item 1 should read: the served kernel
   at 50 um fell as low as 0.0003 of the true value (median 0.0059).
4. **Where the kernel is normalised (B), for T2 and the consumer change:** T2 puts CONN_PROB at d = 0, so the
   served shape is divided by (a + c); even a measured short-range part with large rho shrinks every distance by
   1 / (1 + rho). T2's record states the exported (a, c) and this scale.

## 28. The planted fixture for Part E (2026-12-22 ~06:2xZ). H01 edges still unread.

`tests/fixtures/f4_record_PLANTED_FIXTURE.json`, built by `fixture_f4.py` (section 25) through the public
`score_h01_f4` at the r16 code: H01 positions, 69,960 edges drawn from the R2b world (sigma 60 um), seeds
10350-10357 as fold seeds only (board line 199). It carries `planted: true` and its `edges_source`. Reads PASS:
sigma 60.11 um, exponential part not identified (share 0.6 %), so a = 1, c = 0; not degenerate; density
5.12e4 per mm^2. Delay-0 share is 1.000 at 300, 600 and 900 um/step (floor) and 0 under the 600 ceiling variant,
so for a kernel this narrow T2 tests wiring, not timing.

## 29. Sample size (P1)

**When this was written.** 2026-12-22T07:40Z, LATE: the one H01 read started at 2026-12-22T06:19:25Z and was still running, so this
section was not part of what A and B signed before the read. No output of the read existed or had been seen: no
record file, and the only log line looked at was "READ START". What was already known about H01's edges is T3's
earlier exposed fit (its mixture is row R3's planted world). Every number below comes from the planted record
(`planted-f4.json`). Reviewer B asked for the section; A and B rule on it together with the result.

**One-shot design: this is a fixed count of 8 units because H01 is one tissue sample and its edges may be read only once.**
Looks: one. There is no spending function, no futility stop and no added seeds.

**What the 8 units are.** Seeds 10350-10357 are eight fold partitions of the SAME edge set. Their spread measures
partition noise only. They are not eight samples of tissue: across people or cortical areas, n = 1.

**Measured SD** (held-out log-likelihood gain G - F, in nats per unit; the larger SD of the two flat worlds,
calibration n = 16 and R1 n = 8), and the smallest effect (mde) the frozen rule detects at 8 units. The rule is
mean > calibration band AND paired one-sided t > 1.895 (alpha .05, 7 d.f.); the mde is simulated with 200,000
normal draws.

| scope | null SD | band | mde at power .8 | mde if all five gating scopes must pass at joint power .8 (independence assumed) |
|---|---|---|---|---|
| neuron folds | 2.98 | 7.17 | 8.06 | 8.97 |
| region block 0 | 0.85 | 1.77 | 2.02 | 2.28 |
| region block 1 | 1.15 | 3.10 | 3.44 | 3.79 |
| region block 2 | 0.76 | 1.49 | 1.72 | 1.95 |
| region block 3 | 1.48 | 3.18 | 3.62 | 4.08 |

**Effect the claim needs, and the target.** The claim is a lateral kernel as strong as the planted ones. The weakest
planted neuron-fold gain is 134,642 nats (R2c, 100 um), about 15,000 times the mde. In every planted kernel row the
smallest gain is at least 147 times that row's SD. The fixed-sample target at power .8 is therefore the smallest
count that gives an SD, 2 units; 8 are used to match the 7-d.f. bar.

**Precision of the width.** Between planted worlds, sigma's SD is 0.17-0.35 %. The half-width of the neuron-fold
interval is at most 0.43 %; it is not a calibrated CI (section 26 item 3). A wrong frame adds +0.86 % (R5).

**Outcomes that read INCONCLUSIVE** (proposed here; the frozen verdict code is unchanged):
- `REFUSED_NO_CONVERGENCE`, `NOT_READ_BOUNDARY`, `NOT_READ_DISAGREE`, or a PASS that is DEGENERATE.
- `RED_LATERAL_FLAT` or `RED_LATERAL_FLAT_REGION`, for any kernel weaker than the planted ones. A flat reading rules
  out a kernel of the planted strength and form, not a weak one.
- The width of a PASS whose neuron-fold interval has a half-width above 14.3 % of its centre: 60 and 80 um could
  then no longer be told apart (60 x 1.143 = 80 x 0.857).

**Absent, stated as absent:** the SD of any of these on real H01 edges; the power for kernels weaker than the planted
amplitude; the effect of real edges being clustered by neuron (planted edges are independent draws, so the true
uncertainty is larger than the numbers above); and any between-subject SD.

## 30. RECORD: the one H01 read (2026-12-22 06:19:25Z to 14:04:21Z). For the A+B read. Seeds 10350-10357 are SPENT.

`evidence/g4-partb-f4/RECORD-f4-h01.json`, committed at 026bc3c1 and pushed before it was opened. One run, no crash,
all 8 units converged. **Reading: PASS** (every gating scope at state +1), not degenerate. `usable_by_t2` stays False.
The record's git_head is 576d5d91 because the driver stamps it at the end; the code was loaded at dbb6f392 and
only section 29 was committed in between.

| scope | mean gain (nats) | band |
|---|---|---|
| neuron folds | 170,296.8 (SD 197.2 over partitions) | 7.17 |
| interior | 69,795.4 (SD 93.8) | 7.26 |
| region blocks 0-3 | 26,938 / 40,229 / 44,236 / 28,879 | 1.77 / 3.10 / 1.49 / 3.18 |

**Kernel (all pairs):** Gaussian sigma 21.2 um plus rho 2.83 x exponential lambda 54.1 um. Relative to d = 0 it is 0.68
at 20 um, 0.31 at 50, 0.116 at 100, 0.018 at 200. Fold-interval half-widths, largest over the 8 seeds: sigma 7.2 %,
lambda 1.4 %, rho 10.2 %. All are under section 29's proposed 14.3 % bar. 60 of 196 cells have a measured amplitude.
dbar 10.12 (LOWER BOUND; central third 12.11, outer thirds 9.11). Density 5.12e4 per mm^2.

**Limits to rule on before any use:**
1. **The exponential part carries 92.4 % of the kernel's expected links, the Gaussian 7.6 %.** No planted world looks
   like this: they had sigma 30-100 um, and R3 had rho 0.352. So the instrument is validated for seeing a lateral
   kernel, but its recovery of THESE parameters (sigma 21, rho 2.8) has not been tested. A planted world at the H01
   fit, on fresh planted seeds, would test it. That would be post-data and must be labelled so.
2. **Two parts or one?** The mixture beats a lone exponential by 322-336 nats (band 5.5); the lone exponential beats
   a lone Gaussian by about 9,900. No exponential-only world was planted, so whether that margin can arise without
   a second part is unknown. `form_note` stands.
3. **Part E's N rule reads sigma_um only.** 6 x sigma = 127 um fits its 289 um sheet, but the main part's 6 x lambda =
   325 um does not. The rule was written for a Gaussian-dominated kernel, so passing it here would mislead.
4. **T2 tests wiring, not timing:** delay-0 share is 0.995 at 300 um/step, 1.000 at 600 and 900, and 0 under the
   600 ceiling variant (every link then gets delay 1).
5. Scope as in sections 14-16: one tissue sample, a re-analysis of exposed data, not independent confirmation, within
   200 um of depth, circle-fit laminar frame.

**Correction to section 29 (made after opening the record).** Its region-block rows applied the t-test, but the frozen
rule for region blocks is only mean > band, and the four blocks are fixed, so all 8 seeds give the same value: one
number, not eight. The mde at power .8 for one value (band + 0.84 SD) is 2.5 / 4.1 / 2.1 / 4.4 nats for blocks 0-3, a little
larger than section 29 states. Each H01 block exceeds its value by more than 6,000 times, so no reading changes.

## 31. ROW (2026-12-22, POST-DATA): two planted worlds at the H01 fit. A and B CONFIRM at 1de4e32e with changes, folded here; no seed drawn yet.

Chosen after the H01 read was opened, because of what it showed. It cannot change section 30's PASS. It decides only
what may be said about the kernel's parameters and form. New record `evidence/g4-partb-f4/planted-f4-h01fit.json`;
`planted-f4.json`, `PLAN_F4` and `RECORD-f4-h01.json` are not edited. Code: `f4_fit_plan`, `f4_fit_errors`,
`read_f4_fit_worlds`, `f4_fit_record` (refuses units from different commits, a dirty tree or seeds outside the plan);
scripts `run_fit_worlds.py.txt` and `build_fit_record.py.txt`.

| | World 1: two parts | World 2: one exponential |
|---|---|---|
| truth | sigma 21.219, lambda 54.104, rho 2.832 | lambda 50.2 (H01's lone-exponential fit) |
| seeds | 12: 261118-261129 | 8: 261130-261137 |
| passes when | the 90 % interval of the mean error is inside +/-10 % for sigma, lambda, rho and the exported curve at 20, 50, 100 and 200 um; the mixture beats both single forms on every seed, with and without the cells with no training edge; the frozen verdict reads PASS | the mixture's gain over the lone exponential is under 32 nats on every seed, with and without those cells |
| fails when | an interval is wholly outside +/-10 %, or either other condition fails | checked first: any seed gains 32 nats or more without those cells (they can also hide a gain) |
| INCONCLUSIVE when | an interval straddles the bar, or a unit does not converge | every seed is under 32 without those cells but not with them, or a unit does not converge |
| a pass allows | "the instrument recovers a kernel of this size and form in planted data, without average error above 10 %", followed by the spread of single fits (`single_fit_sd`) | "one pooled exponential, with edges treated as independent, does not describe this kernel"; nothing about two parts |

**How A's and B's versions were joined.** World 1 takes B's count and mean-error bar and applies it to A's and B's curve
check too; A's "7 of 8 within 10 %" is dropped because a sound fit would often fail it. World 2 is A's bar and count.
rho has a bar, as B asks. A asked for none, but A's objection was to a per-seed bar. Per-seed errors are all reported.

**DATED RULE, 2026-12-22 15:2xZ, committed before the scoring runs (asked by B, agreed by A).** H01's stored fits are
scored once, report only, by `score_h01_unlit.py.txt`:
- the stored fold fits only, on the same eight splits (10350-10357), with no refit;
- each split must first reproduce its stored score for all three forms (within 0.001 nats), or the scorer stops and
  writes nothing;
- the output is the share from cells with no training edge, per form and split, in `h01-unlit-share.json`. The spent
  record is not edited and the PASS cannot change;
- world 2's sentence applies to H01 only if the mixture's gain over the lone exponential, without those cells, is at least
  32 nats on every split. Otherwise it is not used for H01.
The scorer was checked on two exposed rehearsal units and reproduced their form scores and shares.

**Same as the planted stage:** fold scoring, frozen bands, radial factor exp(-d_rad / 200), 70,001 drawn edges. With
that count the expected kept edges are 55,141 and 55,132, against H01's 55,156, so nothing is re-tuned. H01's own
radial factor falls faster (about 137 um); it is a nuisance factor and is not matched.

**A flaw in the scoring, found while sizing world 2.** In a cell with no training edge, the fitted amplitude can
predict a held-out pair near certainty, and each such pair costs 34.5 nats. In the Gaussian worlds this hits the
steep Gaussian and spares the mixture: replaying exposed seed 56034, 412.8 of the mixture's 413.1-nat gain comes from
such cells. This is a cause of the wrong form picks that `form_note` discloses. The G-against-F verdict is far above
it. For exponential kernels both forms pay the same cost, so it cancels (below). Each unit now also reports these
cells' share (`forms_unlit`). The scoring is unchanged. H01's record has no such share, and only the one report-only scoring above may supply it.

### Sample size (P1)

**Fixed counts, one look, no added seeds.** World 1's spreads are A's 16 exposed small worlds (sigma 4.2 %, lambda 0.8 %,
rho 7.1 %, full-data fits); simulated with no bias, 20,000 draws, errors taken as independent.

| seeds | joint power at A's spreads | joint power if every spread is at its upper 95 % limit (x 1.44) |
|---|---|---|
| 8 | .94 | .60 |
| 12 | .996 | .87 |

So 12 is kept: 8 is enough only if A's spreads are right. rho is the binding quantity; every other one has power near 1.
World 2 has no planted spread under fold scoring. A's largest gain in 8 full-data worlds was 2.2 nats and the
rehearsal gave none (the mixture lost by 3-4), so 32 nats is a wide bar; 8 seeds of 8 under it bounds the rate of worlds over the
bar at 31 % (one-sided 95 %), not lower.

**Absent, stated as absent:** clustering of real edges by neuron (planted edges are independent), so real uncertainty
is larger; any world that is neither form; any between-subject spread.

### Rehearsal on exposed seeds (never counted)

| world, exposed seed | kept edges | mixture minus lone exponential | errors: sigma / lambda / rho | largest curve error |
|---|---|---|---|---|
| 1, 56032 | 55,398 | 334.4 | -2.7 % / -0.9 % / -1.6 % | 3.7 % |
| 1, 56033 | 54,950 | 292.3 | +7.2 % / -0.1 % / +6.9 % | 3.5 % |
| 2, 56032 | 55,393 | -2.7 | | |
| 2, 56034 | 54,916 | -3.9 | | |

The no-training-edge cells cost 208-240 nats in each form here, and differ between mixture and exponential by at most
0.5 nats.

World 1's two gains sit around H01's 322-336 nats, so H01's margin is about what a two-part kernel of this fit gives.
Units took 16-28 minutes on four workers, so about 2 hours for the 20. Every unit stores its git head and a dirty flag, and the runner refuses a dirty tree.

## 32. The record's two open items (2026-12-22). A and B CONFIRM at 1de4e32e with changes, folded here.

**1. Density: KEEP the assumed 1.1e5 per mm^2; use the record's own density with the record's kernel.** The
constant is an average over the whole neocortex, and one sample should not move it. Missed neurons do not explain the
gap (A's correction of this section's first text): the graph keeps 14,215 of the paper's 16,087 neurons, 88 %, which
would give about 5.8e4. **H01 falls below the constant's stated range of 0.8 to 1.2e5.** A consumer that wires with this
kernel reads the same record's density for the layers its units are placed in: Part E sums Layers 2 to 6, 48,020 per
mm^2, not the pooled 51,187. This item is closed with no code change.

**2. Consumers: built, fail closed** (the flag rule in the first bullet is replaced by section 34's clearance).
- `wiring_prior._check` now reads a (`part_b_lateral`, `f4_laminar_lateral`) record, only if it states
  `usable_by_t2` True, `planted` False, `degenerate` False and a > 0. The H01 record is therefore still refused, by test.
- `GrowthLoop` takes one `wiring_record` in place of a separate um_per_step and tag, so the two cannot come from
  different records (`grown_cascade.wiring_um_per_step`). No caller passed the old arguments.
- `g4_part_d` still refuses this record: it wants `density_per_mm2` and sizes its reach from sigma alone, which would be
  wrong for a kernel that is 92 % exponential. That belongs to T2's redesign and is left refusing on purpose.

**What turns `usable_by_t2` True.** Not an edit of the spent record. After section 31 passes and item 1 is ruled, a
separate clearance file naming the record's sha is proposed for A and B, together with the entry in
`MEASURED_PLACEMENT_SOURCES`. Until then nothing is registered.

**Conditions for that clearance:** (1) a test that refuses this kernel on units placed at any density other than the
record's for their layers (A and B); (2) wiring is limited to within 200 um of depth, or the extrapolation is stated (B).
Still owed with that change: journaling the tag, a
"measured:" tag that names its record, and (a, c) stated in T2's record.

## 33. RECORD: section 31's worlds and H01's no-training-edge share (2026-12-22, 16:36Z to 18:3xZ). For the A+B read.

Seeds 261118-261137 are SPENT. All 20 units converged, all at 033801ec on a clean pinned tree; none was dropped or
rerun. Record: `evidence/g4-partb-f4/planted-f4-h01fit.json`. Post-data; section 30's PASS is not affected.

**World 1: RECOVERED** (12 of 12 worlds).

| quantity | 90 % interval of the mean error | spread of single fits (SD) |
|---|---|---|
| sigma | -1.3 % to +1.4 % | 2.7 % |
| lambda | -0.3 % to +0.4 % | 0.7 % |
| rho | -2.8 % to +4.2 % | 6.8 % |
| curve at 20 / 50 / 100 / 200 um | all inside -0.7 % to +1.1 % | 0.6 / 1.6 / 1.1 / 1.6 % |

The largest single-fit errors were 5.6 % for sigma, 1.6 % for lambda and 14.8 % for rho (2 of 12 worlds missed rho by more
than 10 %). The mixture beat both single forms in every world; over the exponential by 256-414 nats, a range that holds
H01's 322-336.

**World 2: NO_MIXTURE_GAIN** (8 of 8 worlds). The mixture lost to the lone exponential in every world, by 0.9-5.2 nats,
with and without the cells with no training edge.

**H01's share, scored once, report only** (`h01-unlit-share.json`). All eight splits reproduced their stored scores. Without
those cells the mixture's gain is 322.2-335.7 nats, against 322.1-335.5 with them, so none of H01's margin comes from the
flaw. The dated rule's condition (at least 32 nats on every split) is met.

**What may now be said:**
- The instrument recovers a kernel of this size and form in planted data, without average error above 10 %; single
  fits spread by 2.7 % (sigma), 0.7 % (lambda) and 6.8 % (rho).
- One pooled exponential, with edges treated as independent, does not describe H01's kernel.

**What still may not be said:** that the kernel has two biological parts, or that any of this holds beyond this one tissue
sample. Planted edges are independent and real ones are not, so H01's own uncertainty is larger than these spreads.
`usable_by_t2` stays False; section 32's clearance and its two conditions are still open.

## 34. The clearance (2026-12-22, A and B CONFIRM at 5b6cd03f with changes, folded here). Nothing is registered and the kernel is still refused.

A and B confirmed section 33 at 770962d2 and allowed this draft. The file is `evidence/g4-partb-f4/CLEARANCE-f4-lateral.json`.
It names the H01 record, the planted record, section 31's record and the no-training-edge file by sha256. It also
holds the sentences that may and may not be said, and the limits in words.

**1. The clearance is the only way in.** `wiring_prior._check` serves a Part B-L record only if it equals, field for
field, the record the clearance names, every named file has the stated sha256, and `confirmed` holds both A's and B's
entry. Both entries are empty now. The record's own `usable_by_t2` flag opens nothing and stays False for good, so the
spent record is never edited. Tests: a copy with the flag set True, a changed number, the planted fixture, a wrong or
missing sha, and one missing confirmation are all refused. The old Part B path refuses any record that carries
`usable_by_t2`, so the H01 record relabelled as "part_b" / "tangential" cannot skip the clearance (A).

**2. Density.** `attach_probabilities` refuses this kernel unless the placed units' density is within **15 %** of the
record's, summed over the layers those units are in (Layers 2-6: 48,020 per mm^2). The placed density is
n / (2 pi x mean squared distance from their centre), which is exact for the disc `place_labeled` draws and about 4 % low
for a square (corrected by B). The tolerance is fixed here, before any use. At the 100-unit minimum the estimator's SE is 6.0 % (simulated, 20,000 discs), so a
correct sheet is refused about 2 % of the time there and never in 20,000 at 400 units. 15 % is also wider than the 5.5 % spread across H01's own strips. The assumed 1.1e5 and the old 2.7e4 are refused by
test. **Limit:** 15 % cannot tell 48,020 from the pooled 51,187. Units over more than one site are refused.
The check does not look at the mix of layers, and it counts old and new units together. `g4_part_d.twin_weights`
makes the same check.

**3. Depth: stated as extrapolated.** No cortical thickness is stated, because it would not help. A placed unit's depth is
a share of neurons from pia to white matter (`placement._depth_bands`), not a length, so multiplying it by a thickness
would give wrong distances. The 200 um limit therefore cannot be checked, and every use must say "extrapolated in depth".

**4. Fall-off with depth: left out, for the same reason.** `radial_factor` (0.27 at 175-200 um) needs a depth in um. The
effect: pairs far apart in depth are wired as if only their layers mattered, so they are overstated against pairs
close in depth. `CONN_PROB` carries part of the layer dependence, not the fall-off inside a layer. Applying it needs a
depth in um for placed units, which is its own row.

**5. T2 may not run on this kernel** until its own row has a sheet-size rule that counts the exponential part, its
positive control passes at this kernel and density, and its prereg with a sample-size section is confirmed.
`g4_part_d.sheet_size` now refuses the kernel by name.

**6. Section 32's owed items: built.**
- A linked unit's birth row carries `um_per_step_source`. Rows of unlinked units are unchanged.
- A "measured:" tag must contain the first 12 characters of its record's `edges_sha256`.
- The clearance lists what T2's record must state: a = 1, c = 2.832, scale 1 / (a + c) = 0.261, and every limit.

**After both confirm,** one commit fills in the two confirmations, each naming its commit and date, and nothing else.
`MEASURED_PLACEMENT_SOURCES` **stays empty**: `check_wiring` compares only the name, so units placed at 1.1e5 could pass
as measured. "part_b_lateral" is registered with the first code that places units at the record's density, with a test
that refuses the label at another density. That commit also moves the test in `test_g4_t2_cascade.py`, and a live home
still needs Luan's own yes. Linked units stay refused until then, and `SILENCING_SITES` has open rows besides.

**For T2's own row (noted, not built):** it must plan for growth, since 64 units added at the centre of a 1,000-unit sheet
fail the density check 18 % of the time (the reviewers' figure). It must also say which density it means: its sheet is all
excitatory, while 48,020 counts every neuron.

### Sample size (P1)

No run and no seed: this section reads no new data. The only numbers chosen are the 15 % tolerance and the 100-unit
minimum, sized in item 2.
