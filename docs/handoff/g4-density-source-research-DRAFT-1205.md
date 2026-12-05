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

## ADOPTION (A+B DECIDED round 1, relayed 22:38Z; owner's standing delegation, reported after)

Both reviewers checked S2 (PMC3432236) and S1 via Walloe 2014 (PMC4097828) themselves; the arithmetic
21e9 / (2 x 97,300 mm^2) = 1.08e5 holds. No second fetched round needed.

**ADOPTED: C1 = 1.1 x 10^5 neurons per mm^2 of midthickness sheet, through the full thickness, one constant, tagged
"assumed, not measured"** (`placement.DENSITY_ASSUMED_PER_MM2`, source string `DENSITY_ASSUMED_SOURCE`).
Losing position, recorded: A's 1.0 x 10^5 (one significant figure; near the female value 0.98 x 10^5, H01's donor
being a 45-year-old woman). A accepted 1.1 x 10^5 because B preferred the sex midpoint.

Conditions (all six in force):
1. **The fixture's 2.7e4 is retired** (it undercounts by construction). The old name `DENSITY_FIXTURE_PER_MM2` is
   kept only so importers merge cleanly; it carries the adopted value. The dated line's trigger "a density source is
   adopted" FIRED: the runtime growth stop (`PLACEMENT_EXPIRES`, `label_percept` refusal) is removed before it ever
   applied. **Still provisional:** the site and centre (the G7 D6 fixture cell) and the no-reader lock on positions.
   The gate's KNOWN_PROVISIONAL row keeps 2027-01-31 as a battery-red date for those, not a growth stop.
2. **C3 is dropped** (its thickness is not cited). C2 stays as a lower cross-check only.
3. **Caveats, added to the four above:**
   - (5) The count is neocortex only, while the area includes some non-neocortical cortex, so the figure is pulled
     slightly low.
   - (6) The cohort mismatch in its specific form: Danish autopsies across adult ages, against MRI of the young.
   - (7) The individual range alone is 14.7-32 x 10^9, about 2x.
4. **The 0.8-1.2 x 10^5 range is reported beside the constant and is never a reader input.** Per-area density is a
   new row if the brain ever gets areas.
5. **Density is adopted ALONE**, with no paired kernel length (no H01 kernel exists). Whatever reader first combines
   this density with a kernel width must state both sources (same species and scale). It must also check that the
   result gives a plausible number of partners per unit: 2x tighter spacing means about 4x the neighbours inside the
   same kernel.
6. **Nothing reads it today.** A live read of the density and the first live write of positions stay the owner's own
   yes.

### ADOPTION folds (A+B, relayed 23:07Z and 23:13Z)

1. **Name.** The src call sites (grower.label_percept and the birth row, growth_loop, batch_reconciler, the gate's
   self-check) use `DENSITY_ASSUMED_PER_MM2` / `DENSITY_ASSUMED_SOURCE`. `DENSITY_FIXTURE_PER_MM2` is a deprecated
   tests-only alias with a dated removal line (renamed in the test importers after PR 23 merges, at the latest
   2026-12-31). A red refuses any src use of the old name outside its own definition.
2. **Red (A):** `test_the_density_change_moves_only_the_disc_radius`. place_labeled's (depth, layer, sign) are
   byte-identical at 2.7e4 and 1.1e5. Only x and y move, by sqrt(2.7e4 / 1.1e5) = 0.495, because density enters only
   radius_um and the x/y offsets come from their own RNG stream.
3. **Re-pin before data (dated note, 2026-12-05).** Birth-row x and y and `placement_inputs.density_per_mm2` /
   `density_source` change. What includes them:
   - **Cloud-visible:** none of the 45 test files that touch placement pins a value that moved, except the birth-row
     assertion in test_one_grower_admission (updated). growth_fingerprint (the T0/T1 and test_grower fingerprints)
     is a crc over W / b / beta plus counters, with no positions or density, and (depth, layer, sign) do not move,
     so the T0 placement record does not move either.
   - **Machine-pinned (Luan's machine; cannot be checked here), RE-PIN BEFORE DATA, never silently:** any G9 dev
     fingerprint or golden that serialises percept label records (position x_um / y_um) or birth rows; any
     lake-level digest over birth rows; journal or replay goldens that include `placement_inputs`. No birth row with
     the old density exists on the real lake (the first live admission is still Luan's yes).
4. **Earlier results are unchanged.** G3, G6 and G7 results that placed units were measured at the 2.7e4 fixture and
   say so; nothing measured is re-read under 1.1e5.
5. **Pre-existing failures:** in BATTERY-OWED-PR23.md (19 tests, base b2bbf8f0, owners and causes).
6. **Readers of x / y, stated exactly (G3's check of the stack, 23:13Z):** there is **one reader in code: PR 45's
   grown_cascade.link_distance_um** (hypot of x_um / y_um), whose one caller check_wiring requires
   delay = floor(distance / um_per_step). It refuses every placement whose source is not registered in
   MEASURED_PLACEMENT_SOURCES. That set is empty, and this source string ("... density assumed, not measured") is not
   in it, so no link or delay can exist today. (On PR 23 head ebc22ab2 the module is absent: it lives on open PR 45,
   based on PR 23.) Other src readers: wiring_prior.py (dormant; refuses non-Part-B records) and unit_organization
   (layer term only). **If the density were ever registered as measured, distances scale by 0.495 and delays roughly
   halve.** An assumed density must not be registered as measured.
