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
