# RECORD -- G4 Part B, F3 planted stage (2026-12-05 21:07-22:25Z, cloud, 4 workers, 4,648 s)

- F3 = 3-D Euclidean distance with Part B's pathway cells, the labelled fallback after REFUSED_FRAME (F2)
  (docs/handoff/g4-partb-frame-redesign-DRAFT-1205.md sections 8-9.1). Spec CONFIRMED by A+B at 4a0b85d2; folds at
  84cf4abf; run at PR 36 head 84cf4abf (instrument identity carries `"frame": "euclid"`).
- Artifact: the pinned H01 file (sha256 a1d0491a...0549), positions, layer and sign only. No edge was read. Seeds
  10350-10357 were NOT used.
- Record: planted-f3-1205.json (this folder).

| row | seeds | reading | holds | tangential run (planted-1205.json) |
|---|---|---|---|---|
| flat_calibration | 10900-10907 | (bands) | - | (bands) |
| flat_validation | 10908-10915 | RED_PATHWAY_FLAT | yes | yes |
| gauss100 | 10916-10923 | RED_PATHWAY_FLAT_REGION | **NO** (region block 0 G-F state -1) | yes |
| exp100 | 10924-10931 | RED_POOL | yes | yes |
| pathway_widths | 10932-10939 | (pooling gate) | **NOT SIGHTED** (neuron P-G state -1) | sighted |
| pathway_flat | 10940-10947 | RED_PATHWAY_FLAT_REGION | **NO** (region block 0 G-F state -1) | yes |

**Reading: the F3 planted stage does NOT hold** (`all_rows_hold` false, `pooling_sighted` false). Under the order
the plan enforces, no planted record authorises an H01 read under F3: **the H01 read does not run, and seeds
10350-10357 stay unread.** By the cascade (section 4 item 4, 8.1), Part B ends REFUSED and the density question
goes to the owner. No retuning was done.

What the rows show (mechanism notes, not verdicts):
- **Pooling cannot be seen under Euclidean distance on H01's geometry (verified on positions).** The planted
  pathway cells are the two most populous cross-band pairs, class 3 -> 7 and back (bands 1 and 3; median radial gap
  789 um). Among their 6.2 million ordered pairs, tangential distance puts 170,910 pairs under 60 um and 851,894
  under 160 um. Euclidean distance puts **none under 250 um**. So a planted 60 um vs 160 um width on those cells
  leaves no short-range pairs to tell the widths apart. P's fitted offsets stay at zero on every seed (fitted widths
  100 / 100 um, against 60-68 / 151-167 um under the tangential frame). This is the F3 bias stated in section 4
  ("flattened up to roughly the radial gap between the two bands") showing up as a structural blind spot.
- **Region block 0 fails on the Gaussian rows.** On 2 of 8 seeds per failing row, the held-out G-F in polar-angle
  block 0 is very large and negative (-155k to -336k nats), while the other three blocks and the neuron, interior and
  aggregate scorings are all +1. That looks like a held-out extrapolation failure of the fitted kernel into that
  block's distance range, not a flat world. Not diagnosed further: a fix would be a new design and a fresh seed
  block, never a rerun on 10900-10947.
- The global width IS recovered (sigma 100 um on every seed of gauss100), so F3's kernel factor works on a
  same-band-dominated world. What fails is what Part B exists to measure: pathway-specific structure.

Owed: the owner's call on the density question (W1's provisional placement keeps its fixture density, marked,
with its dated expiry, until then).
