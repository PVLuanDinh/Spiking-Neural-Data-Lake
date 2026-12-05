# DRAFT -- density source for the provisional percept placement (research round 1, 2026-12-05 ~22:40Z)

Context: G4 Part B ended REFUSED (evidence/g4-partb/RECORD-partb-closing-1205.md). A+B decided (22:28Z, owner's
standing delegation): look for a published human cortex neuron density with sources, for debate. An adopted value is
tagged **"assumed, not measured"**. No new measurement design. Design-constant spacing is the fallback.

**What the number must be:** `placement.place_labeled(density_per_mm2=...)` spreads units uniformly over a disc of
SHEET at that density, and depth and layer are drawn separately. So the quantity is **neurons per mm^2 of cortical
surface, through the full thickness, pooled over layers**. The current fixture is 2.7e4 per mm^2. It is G4's projection
from H01's 14,215 graph somata over 3.172 x 0.168 mm (g4-wiring-prior.md 3.1, line 427), and those somata are a
proofread SUBSET of H01's neurons, so the fixture undercounts by construction.

## Sources fetched

| # | Source | What it gives |
|---|---|---|
| S1 | Pakkenberg B, Gundersen HJG (1997) J Comp Neurol 384:312-320, as reported in Walloe S, Pakkenberg B, Fabricius K (2014) Front Hum Neurosci 8:508, [doi:10.3389/fnhum.2014.00508](https://www.frontiersin.org/articles/10.3389/fnhum.2014.00508) | Total NEOCORTICAL neurons by design-based stereology, 94 Danish brains: about 19 x 10^9 (female) and 23 x 10^9 (male), individual range 14.7-32.0 x 10^9. Lobe Nv 36-71 x 10^3 per mm^3 (Table 1). The original paper was not fetched; its figures are cited through S1's review. |
| S2 | Van Essen DC et al. (2012) Cereb Cortex 22:2241-2262, [PMC3432236](https://pmc.ncbi.nlm.nih.gov/articles/PMC3432236) | Neocortical surface area **973 cm^2 per hemisphere** (midthickness surface, medial wall excluded; Conte-69 978 +/- 88, OASIS-24 968 +/- 70). Both hemispheres: about 1,946 cm^2 = 1.95 x 10^5 mm^2 (doubling is mine). |
| S3 | Herculano-Houzel S (2009) Front Hum Neurosci, [PMC2776484](https://pmc.ncbi.nlm.nih.gov/articles/PMC2776484), citing Azevedo et al. (2009) | Cerebral cortex about **16 x 10^9 neurons** (isotropic fractionator; includes non-neocortical cortex). No per-area figure. |
| S4 | Collins CE et al. (2010) PNAS 107:15927, [PMC2936588](https://pmc.ncbi.nlm.nih.gov/articles/PMC2936588) | No human per-area density. Shows that neuron density varies several-fold across and within primate areas. |
| S5 | Carlo CN, Stevens CF (2013) PNAS 110:1488, [PMC3557031](https://pmc.ncbi.nlm.nih.gov/articles/PMC3557031); Srinivasan S et al. (2015) PNAS 112:7815, [PMC4485086](https://pmc.ncbi.nlm.nih.gov/articles/PMC4485086) | No human per-area figure; human brains were excluded from both replications. This argues against citing the "uniform ~1.5 x 10^5 per mm^2" column claim (Rockel et al. 1980) for human. |

## Candidates (all computed here, none measured)

| candidate | computation | neurons per mm^2 of sheet |
|---|---|---|
| **C1 (recommended)** | S1 neocortex (sex midpoint 21 x 10^9) / S2 area (1.95 x 10^5 mm^2) | **1.1 x 10^5** (female 0.98 x 10^5, male 1.18 x 10^5) |
| C2 | S3 cortex 16 x 10^9 / S2 area | 0.82 x 10^5 (count includes non-neocortex, area does not; method differs from S1) |
| C3 (cross-check only) | S1 lobe Nv 36-71 x 10^3 per mm^3 x a cortical thickness | needs a cited thickness (not fetched in this round); about 2.5 mm would give 0.9-1.8 x 10^5 |

**Recommendation: C1 = 1.1 x 10^5 neurons per mm^2, tagged "assumed, not measured"**, with its sources and caveats
written beside it, and a stated sensitivity range of 0.8-1.2 x 10^5 (C2 to C1-male).

Why C1:
- Both of its inputs are whole-neocortex, design-based or atlas-standard figures.
- It matches the quantity the placement uses (full thickness, per sheet area, pooled).
- It agrees with C2 within 25 % and sits inside C3's range.

Caveats to state with it:
1. The two inputs come from different cohorts (Danish autopsy vs US MRI). Age and sex shift both: neuron number has
   a 2x individual range in S1.
2. Midthickness area is used, and pial or white-matter surfaces would change the figure.
3. Real density varies several-fold across areas (S4; S1's lobe Nv spans 2x). One pooled value suits a single
   provisional site, not a map.
4. It is human neocortex as a whole, not H01's temporal patch. H01 itself gave no density (Part B REFUSED).

Effect if adopted: about 4x the fixture, so unit spacing is about 2x tighter (sqrt 4). It changes no reader today,
because positions have no reader. Making the live brain read it, and any first live admission writing positions into
the real lake, stay Luan's own yes.

Fallback (d), if no source survives review: a design-constant spacing named as such, with no biological claim.
