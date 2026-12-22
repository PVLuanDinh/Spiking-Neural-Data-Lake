# DRAFT, pre-data -- G4 Part B frame redesign after REFUSED_FRAME (G4 Part D thread, 2026-12-05)

Status: DRAFT for reviewers A and B. No code change and no H01 read until both confirm. H01's connections (edges) are
still UNREAD. Record of the refusal: specs/022-unified-brain-arc/evidence/g4-partb/RECORD-partb-first-look-1205.md
(PR 36, 63cf2873).

## 1. Exposure: exactly what was and was not looked at

LOOKED AT (exposed; any redesign is fitted after these, and says so):
- H01 soma POSITIONS, LAYER bands and SIGNS. The planted stage reads these by design: it plants synthetic edges on
  H01's own population (rows on seeds 10300-10347, all held).
- The frame check's numbers on H01: soma-level violation fraction **0.197 (2,805 of 14,215)** at W = 5 against the
  5 % bar; the whole-band order check did not fire.
- Per-band median radius from the white-matter-circle centre (computed after the refusal, positions only): band 0:
  3,415 um; 1: 3,089; 2: 2,667; 3: 2,307; 4: 1,989; 5: 1,592; 6: 1,274; band counts 527 / 4,709 / 2,946 / 2,509 /
  2,015 / 1,040 / 469.

NOT LOOKED AT:
- No edge (pre_idx / post_idx), synapse count or any statistic over connections. `score_h01` returned at the frame
  check before loading the edge arrays. The confirmatory seeds 10350-10357 were never read.
- Disclosed handling with no statistic: the cloud rebuild of the npz earlier today (an ingest from the public shards)
  wrote edge arrays into a file, and the population fingerprint (positions, layers, signs only) was compared as a
  hash. That rebuilt file is not the pinned one and was not used.

## 2. What the check says

The bands are ordered outward as a whole (median r falls with band index), but about a fifth of somata have an
r-order neighbour in the wrong band. One fixed centre gives a radial coordinate that bends against the real laminar
surfaces across the 14k-soma block. So distance from one centre is not laminar depth, and "tangential = what is left"
is not tangential either.

## 3. Options

**F1. Fit a better single centre or ellipse** (refit the circle on the bands). Still one global radial coordinate.
It cheaply moves the 0.197, but the shape of the cortical sheet is not a circle, so it is likely to stay above 5 %.
Fitting the centre to the bands after seeing 0.197 is also tuning against the exposed statistic. Not recommended.

**F2. A local laminar-depth frame (recommended).** Fit a smooth DEPTH FIELD to positions and bands: an ordinal
(cumulative-logit) model of band on a degree-2 polynomial in (x, y, z), 10 coefficients plus 6 cut-points, with the
degree pinned now and never tuned. Depth(soma) = the linear predictor; the local normal n = grad depth at the pair's
midpoint. Per pair: d_rad = |(x_i - x_j) . n|, and **d_tan = |(x_i - x_j) - ((x_i - x_j) . n) n|** (the displacement
projected onto the local tangent plane). Validity check before any edge read: the SAME soma-level statistic (W = 5,
5 % bar, unchanged) on somata ordered by fitted depth, plus the whole-band order check on depth.
- Uses only positions and bands (already exposed). The fit is a pre-registered estimator, not a choice made by
  looking at its result.
- Why it matches the goal: what the brain's wiring prior needs is a kernel over distance ALONG the sheet. The grown
  brain places units on a sheet (W1's disc), where tangential distance is native. F2 measures that quantity on H01;
  a fixed centre does not.

**F3. No frame: T3's 3-D Euclidean distance with Part B's pathway cells.** No validity check is needed, and it is
robust to any geometry. But it is not tangential: radial offsets enter the distance. Within one pathway cell (a fixed
pair of bands), part of that is absorbed by the cell's amplitude, but not all. It answers a different question, so it
is the fallback, not the first choice.

## 4. Recommendation and pre-registered cascade

1. Build F2, with the frame and validity check as above. The 5 % bar and W = 5 are NOT changed. Moving them after
   seeing 0.197 would fit the bar to the data.
2. Re-run the planted stage on F2. Its identity changes, so the old planted record cannot authorise a read. Seeds:
   the plan's Part B repair re-run block **10900-10949** (g4-wiring-prior.md line 725; six rows of 8 = 48 seeds,
   10900-10947, same row order).
3. If F2's validity check passes and every planted row holds: the H01 read on the registered confirmatory seeds
   10350-10357 (unread), as before.
4. If F2's validity check FAILS on H01: no tuning and no second frame of the same kind. The reading is REFUSED_FRAME
   (F2), and the cascade moves to F3 by a dated line, with F3's record marked "Euclidean, not tangential" and the
   owner told. If F3 is not wanted, Part B ends REFUSED and the density question goes to the owner.
5. Stated now: the label noise in H01's own layer assignment may put the 5 % soma-level bar out of reach of ANY smooth
   frame (somata near a boundary violate under label noise alone). This draft does not move the bar for that reason.
   If F2 fails, the record reports the violation fraction F2 reached so the reviewers can see the gap.

## 5. Cost at scale and never-forget

- At millions of neurons the frame is a property of the source data (H01), fitted once; the brain never computes it
  live. The record it produces (kernel, pathway amplitudes, density) is a frozen value W1 reads; per-unit cost is
  unchanged.
- Nothing in the brain is removed or changed by this design. The density PR 23's provisional placement waits on
  stays provisional with its dated expiry until a Part B record exists.

## 6. Questions for the debate

1. Degree 2 for the depth field: enough to follow the sheet across a ~3 mm block without overfitting band noise? Is
   degree 1 (a planar normal) the safer pin?
2. Should the validity check on F2 also report the fraction under a per-band jitter control (labels shuffled within
   +/- one band near boundaries) as a disclosed reference, never a bar?
3. Is F3 an acceptable fallback for the W1 prior, or should Part B end REFUSED if F2 fails?

## 7. r1 (2026-12-05, after round 1 of A and B, relayed 20:07Z). Where r1 differs from sections 1-6, r1 wins.

1. **Degree 2, pinned; no degree 3 later.** Reason (B's correction of section 3): degree 2 is one pinned family that
   CONTAINS the refused single-centre frame and F1 (ordering by r^2 equals ordering by r, and r^2 about any centre is
   a degree-2 polynomial in x, y), fitted once. F1 is not rejected as "tuning"; it is inside F2's family.
2. **Fork line (A):** F2 was chosen after the 0.197 result. That is tolerable because F2 is fitted from positions and
   bands only, the edge statistic stays unread, the bar and W are unchanged, and only ONE redesign is allowed: F2
   failing goes to the cascade, never to an F2'. (B: this is a fork on the gate, not on the outcome.)
3. **Out-of-sample validity check.** Spatially blocked cross-fitting: 5 blocks cut at equal-count quantiles of the
   polar angle theta about the white-matter centre (the tangential extent), pinned now. Each soma's depth comes from
   the fit on the other 4 blocks. The 5 % bar and W = 5 apply to the CROSS-FITTED fraction; the in-sample fraction is
   reported beside it. The kernel scoring itself uses the single full fit (the frame is fitted once).
4. **Vanishing normal (B):** on a pinned grid (20 um spacing) over the convex hull of the somata, if |grad depth|
   falls below **0.05 x its median** anywhere, the result is REFUSED_FRAME (F2).
5. **Long pairs on a curved sheet (B):** for every pair the angle between the two endpoint normals is computed. Pairs
   above **30 degrees** are excluded from the fit, and their count and share are reported, before any edge is read
   (the share is computed on all pairs, not on edges).
6. **Noise references, reported, never a bar:**
   - (a) Model noise floor (B): bands drawn from the fitted model's own probabilities, the statistic computed on
     them, 20 draws, median reported. If it is above 5 %, the stated limit of section 4 item 5 is shown to hold.
   - (b) Boundary shuffle (A): somata whose cross-fitted depth lies within the nearest 10 % of the depth gap to a
     cut-point get labels shuffled by +/- 1 band, 20 draws, median reported.
7. **F3 only as a labelled fallback,** recorded as "Euclidean, not tangential", with its bias stated in the record:
   the short-range kernel is flattened up to roughly the radial gap between the two bands; Euclidean distance is never
   smaller than tangential, so its kernel length is an upper bound; density is per VOLUME, not per sheet area. W1 may
   read an F3 record only marked as such.
   - **F3 planted block:** 10900-10947 again, with the stated reason. F3 runs only if F2 FAILED, so the two never
     both read H01. The planted worlds are synthetic draws on positions, with no H01 edge information. The same seeds
     give paired planted worlds across the two frames, which makes their planted rows comparable. (If the reviewers
     prefer fresh seeds, the coordinator claims a block by dated line.)
8. **Seeds 10350-10357 are read ONCE, under exactly one frame.** If F2 passes and the H01 read runs, F3 never runs on
   H01. If F2 fails, F3 gets those seeds, and F2 never reads them.
9. **Planted re-run for F2 on 10900-10947.** The record says the planted stage plants edges in the frame it measures,
   so it cannot catch a wrong frame; frame validity rests on the soma check alone.
10. **Hash gate:** the reader refuses any npz whose full sha256 is not the pinned one (a1d0491a...), so the rebuilt
    file holding edge arrays can never be read. (Already true of `t3._verified`; a red is added with the build.)

### 7.1 r1 SIGNED by A and B (relayed 20:09Z), with three folds. Where 7.1 differs from 7, 7.1 wins.

1. **Item 4, the gradient grid:** the grid covers only points within **50 um of a soma** (20 um spacing). The
   0.05 x median rule is unchanged. The smallest gradient anywhere in the full convex hull is reported beside it as a
   note only, because a curved sheet's hull includes empty space where a stationary point says nothing. A's 100 um is
   recorded as the losing value.
2. **Item 5, long pairs:** the record states D_MAX, the largest tangential distance up to which fewer than 10 % of
   pairs are excluded by the 30-degree rule. The kernel and density are claimed only up to D_MAX, and the record says
   the kernel says nothing beyond it. The excluded share is reported by distance bin, computed on all pairs, never on
   edges.
3. **Cascade order (A):** F2's validity check (cross-fitted soma statistic, whole-band order, vanishing normal,
   30-degree share and D_MAX, noise references) runs on H01 POSITIONS FIRST, since it needs no seeds. Planted rows are
   written only for a frame that passed. F3 reusing 10900-10947 is accepted by both: F3's rows carry F3's identity,
   and F2's rows, if any, are kept and never overwritten.

Accepted as pinned: 5 equal-count theta blocks with the bar on the cross-fitted fraction and kernel scoring on the
single full fit; both noise references at 20 draws, median, never a bar; npz hash refusal; "the planted stage cannot
catch a wrong frame".

## 8. RECORD -- F2's validity check on H01 positions (2026-12-05 ~20:2xZ, head dd0a8676; A+B go 20:10Z)

Rows: specs/022-unified-brain-arc/evidence/g4-partb/f2-validity-1205.json. Read: positions (xyz_nm) and layer bands
only. The hash gate (`t3._verified`) checks the full sha256 (a1d0491a..., matched) and compares the edge array's
LENGTH to the pinned count, as the planted stage's loader always has. No edge identity, endpoint or statistic was
used. No seed was used.

| quantity | value | role |
|---|---|---|
| cross-fitted soma violation fraction (W = 5) | **0.364 (5,173 of 14,215)** | the bar: <= 0.05 |
| in-sample fraction | 0.096 | reported |
| whole-band order on depth | holds | gate |
| vanishing normal (min near-soma gradient / median) | 0.69 (no) | gate (refuse below 0.05) |
| full-hull minimum / median (note) | 0.68 | note only |
| model noise floor (bands drawn from the fit, 20 draws, median) | **0.094** | reference, never a bar |
| boundary shuffle (+/- 1 band near cut-points, 20 draws, median) | 0.42 | reference, never a bar |
| D_MAX (first 25 um bin with >= 10 % of pairs over 30 degrees) | 825 um | claim limit if F2 had passed |

**Reading: REFUSED_FRAME (F2).** The cross-fitted fraction is 0.364 against the 5 % bar. Pre-registered (section 4
item 4, 7 item 2): no tuning, no F2'. Seeds 10350-10357 are not read under F2 (7 item 8).

What the references show (not a verdict):
- **The stated limit holds (section 4 item 5).** The fitted model's OWN noise floor is 0.094. Bands drawn from the
  model that best explains them already violate the soma-level W = 5 statistic on 9.4 % of somata. So on H01's
  labels the 5 % soma-level bar is out of reach for this smooth-frame family, not just for this fit. The in-sample
  fraction (0.096) sits on that floor.
- **Cross-fitting doubles it again** (0.364 vs 0.096). Degree-2 extrapolation from four polar-angle blocks into the
  fifth bends the depth field, so out of sample F2 is worse than the refused single centre (0.197).
- **Disclosure (A, 20:26Z): a harsh check.** The equal-count polar-angle blocks make the two END blocks an
  extrapolation, not an interpolation, which inflates the cross-fitted fraction (0.364 against 0.096 in-sample). This
  does not change the outcome: the model's own noise floor (0.094) is already above the 5 % bar.
- Mechanism, seen while building, on a synthetic tilted sheet with 20 um label noise: in-sample 0.09, noise floor
  0.07. The statistic sits above 5 % at modest label noise. And in a thin slab (H01 is ~150 um in z), the fitted z
  terms tilt the normals, so many pairs exceed 30 degrees even on a plane.

**Cascade, next:** per section 4 item 4 and 7 item 7, Part B moves to **F3** (T3's 3-D Euclidean distance with Part
B's pathway cells, recorded "Euclidean, not tangential", with its bias stated) by this dated line. Alternatively,
Part B ends REFUSED and the density question goes to the owner. F3 needs its planted rows on 10900-10947 under F3's
identity, then the ONE H01 read on 10350-10357. Its record is marked: kernel length an upper bound, density per
volume.

### 8.1 Reviewers' reading (relayed 20:26Z)

A and B both CONFIRM REFUSED_FRAME (F2) at bad12624 and both choose F3 over ending Part B REFUSED. No F2'. Seeds
10350-10357 stay unread until F3's single read. The density question goes to the owner only if F3 also fails.

## 9. F3 build (no run) -- spec for A+B's confirmation

Code: `h01_partb_tangential.py`, `kind="euclid"` (CLI `--frame euclid`). Nothing about the tangential path changes:
its identity, plan and record are byte-identical to before (a test pins `"frame" not in identity()`).

1. **Distance:** `d_tan` on an F3 population is the 3-D Euclidean norm of the soma positions (T3's distance). The
   bins, histograms, folds, region blocks, interior mask, arms F / G / P and the reading are Part B's, unchanged.
2. **No frame check.** F3 has no frame, so `score_h01(kind="euclid")` skips the soma violation check and whole-band
   order. F3 cites no frame validity.
3. **Planted rows:** PLAN_F3 = Part B's six rows, same truths and order, on 10900-10947 (7 item 7, 7.1 item 3).
   The planted record carries `identity("euclid")` = the tangential identity plus `"frame": "euclid"`. A tangential
   planted record cannot authorise an F3 read, and an F3 record cannot authorise a tangential read (tested both ways).
   The planted stage plants edges in the distance it measures, so it cannot catch a wrong distance (7 item 9).
4. **Record (only on PASS / RED_POOL):** `"frame": "euclidean, not tangential"`; `density_per_mm3` (somata per
   convex-hull volume, pooled and per band); no `density_per_mm2` and no `frame_violation`. `growth/wiring_prior.py`
   refuses any record whose frame is not "tangential", so W1 cannot read an F3 record until a W1 change reads one
   only as marked (a separate, later row; not built).
5. **Claim lines, written into every F3 record (`claim_lines`):**
   - Euclidean, not tangential: radial offsets enter the distance, so the short-range kernel is flattened up to
     roughly the radial gap between the two bands.
   - Pathway (cell-to-cell) contrasts are attenuated by band-label noise at about the 9 % level (the depth model's
     own noise floor, 0.094), so they are LOWER BOUNDS on the true contrast.
   - The kernel length is an UPPER BOUND. Correction found while building: Euclidean is not strictly "never smaller
     than tangential". The chord is shorter than the arc by 1 - sin(t/2)/(t/2), t = arc / radius. **Fold (A,
     21:01Z):** this grows with distance and with smaller radius (band 6 near 1.27 mm: a 2 mm arc gives about 10 %,
     not 2 %), so the record lists the margin per distance bin at the smallest band median radius
     (`chord_margin`, with its value at the largest bin read). The radius borrows the REFUSED single-centre geometry
     as a rough scale only.
   - Density is per VOLUME and a LOWER BOUND (**fold, B 21:01Z**): the convex hull of a curved slab includes
     non-tissue on the inner side, so the volume is too large. Pooled and per band alike; the record key is
     `density_per_mm3_lower_bound`. Density is not part of the planted truths.
   - F3 cites no frame validity of any kind.
   - The 5 % soma bar was unreachable for the whole smooth-frame family on these labels: a finding about the bar,
     not a pass for any frame.
6. **Order after confirmation:** F3 planted stage on 10900-10947. A+B read that planted result. Then the ONE H01
   read on 10350-10357 under F3.

### 9.1 A+B CONFIRMED F3 at 4a0b85d2 (relayed 21:01Z)

Both accept the chord-vs-arc correction. Folds A (margin per distance bin, at the smallest band radius) and B
(hull density labelled a lower bound) are in section 9 item 5 and the code. Low (B): the F3 record has no reader
until the W1 row exists, and that row carries its own dated line when opened. With the folds committed, the planted
stage on 10900-10947 under `--frame euclid` runs with no further round; A+B read the planted result before the
single H01 read on 10350-10357.

## 10. RECORD -- F3 planted stage (2026-12-05 21:07-22:25Z, head 84cf4abf)

Rows: specs/022-unified-brain-arc/evidence/g4-partb/planted-f3-1205.json; record RECORD-partb-f3-planted-1205.md.
**The F3 planted stage does not hold:** gauss100 and pathway_flat read RED_PATHWAY_FLAT_REGION (region block 0),
and the pathway-width gate is not sighted (P-G state -1). flat_validation and exp100 hold. So no H01 read under F3;
**10350-10357 stay unread**, and per 4 item 4 / 8.1 Part B ends REFUSED and the density question goes to the owner.
Verified mechanism for the pooling gate: the planted pathway cells (bands 1 <-> 3) have no Euclidean pair closer than
250 um (radial gap ~790 um), against 170,910 tangential pairs under 60 um, so pathway widths are invisible in 3-D
distance on H01's geometry. Region block 0's failures (2 of 8 seeds per row, huge negative held-out G-F) are not
diagnosed.

### 10.1 A+B CONFIRMED (relayed 22:28Z): Part B ends REFUSED

Blind instrument, not a null (P8 item 4). Closing record: specs/022-unified-brain-arc/evidence/g4-partb/
RECORD-partb-closing-1205.md (instrument facts only; no H01 density, width or pathway figure; A's stricter form,
B's positions-only volume note NOT included).
