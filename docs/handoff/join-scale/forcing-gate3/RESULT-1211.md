# Forcing gate 3 (shadow-born reference): result (Dec 11)

**Verdict: both candidates are VOID by rule. The x3 plant did not fail on either stream, for either
candidate. Neither candidate passes as a gated read. There is no lift: JOIN_GROWTH_LIMIT stays
1,024, neither amendment takes effect, joins stay off, the coin stays held, and live joins are
Luan's yes.**

**Run.**
- Line: FORCING-GATE3-SHADOW-PREDATA-1211.md r0, frozen by C+D at 07:31Z.
- Driver: 7e02d620. gate3_read.py sha256 begins f04173ae6e51. It ran from a detached checkout,
  OMP_NUM_THREADS=1.
- Seeds: 50415-50422 gated and 50423 plant (SEEDS.md line 147, board 43bd5c3).
- Order: phase 1 (all seeds, then the summary), then phase 2, then the anchor, then the read.
- No smoke run on claimed seeds. The reds ran on dev seed 0 only, not counted.
- Files are in this folder: null-*.json, null-summary.json, run-*.json, plant-*.json, anchor.json and
  read.json. Shadow rates are kept in the null files.

## Instrument

- **Reds (i)-(v) hold on all 9 seeds:**
  - (i) born raster byte-equal with shadows;
  - (ii) joiner raster unchanged with and without the shadow build;
  - (iii) the shadow row function reproduces born rows 0..255 byte-equal;
  - (iv) shadow pres lie in 0..255;
  - (v) no shadow encoder row equals a joiner row.
- **Born rates** are byte-equal to phase 1's in every arm, mark and seed. Shadow rates match phase 1
  in phase 2.
- **Anchor 48487:** max |diff| 0.0 against the signed drift file. Its shadow-reference BASE overall
  gaps (report-only) are rank1 .036 / .055 / .062 and multi .029 / .048 / .057.
- **Multi gain 0.1 is gated:** born p90 is .34-.42 on every seed.
- **Bins:** M_m = 80 / 102 / 118 and c(M_m) = 5 / 6 / 7, the same for every arm. The plant has
  M = 10, c = 1.
- **BASE FAILS rank1 at every mark** (overall breaches 3 / 3 / 7; B 4 / 8 / 15 of 40 / 51 / 59), so the
  read is **not VOID** on the instrument rule.
- **Plants: x3 does NOT FAIL** at 1,024 on 50423, on either stream, for either candidate. Both
  candidates are VOID by section 4.

## Plant (why VOID)

| Plant seed 50423, 1,024 | MAG_RMS | PRES |
|---|---|---|
| Overall gap vs shadow, rank1 / multi | .035 / .015 | .042 / .018 |
| Overall bar, rank1 / multi | .050 / .051 | .050 / .051 |
| Born-reference gap, rank1 / multi (gate 2's measure, report-only) | .046 / -.008 | .053 / -.005 |
| Band breaches (c = 1) | 0 | 0 |

Under these balanced rules, x3 scaling of the joiner rows moves the p90 by about .04 at 1,024 on this
seed. That is below the fixed .05. On its overall cells, gate 2's born reference would not have caught MAG_RMS here either.

In gate 2 the plant fired on 50414 at about .06-.09. Part of that came from that seed's born offset.
Section 2 below shows offsets of that size between born and shadow (up to .06).

The band bars are wide at small n (.14-.33 for 21-78 units, from the two-sample null on n shadows). The
plant therefore had no band route either.

**Reading:** on this plant seed, the gate cannot see a x3 plant on balanced rows against the honest
reference. Section 4 makes that a VOID, so the candidate passes below are not a gated result.

## Candidates (as run; not a gated result, both VOID)

- **Both candidates pass every mark:** no overall breach, and band B under c.
  - MAG_RMS: B = 2 / 2 / 2.
  - PRES: B = 1 / 1 / 1.
- **Overall gaps vs shadow at 4,096 (8 seeds):**
  - MAG_RMS: -.010 to +.012 (rank1) and -.010 to +.015 (multi).
  - PRES: -.017 to +.013 (rank1) and -.017 to +.015 (multi).
  - BASE: +.045 to +.073 (rank1) and +.043 to +.073 (multi).
- **PRES/BASE max-I out-degree ratio:** 3.66 / 3.73 / 3.69. It is flat this time, not rising.

## Report-only: the reference change, per seed

Shadow p90 - born p90 at n = 3,840 measures the born sample's own error. It runs from -.027 to +.031
(rank1) and from -.024 to **+.062** (multi, 50421).

On 50421 the candidates' multi gap is +.067 / +.072 against born (it would breach gate 2's .025) but
+.005 / +.010 against the shadows. Encoder row-sum means:

| | born | joiners | shadows |
|---|---|---|---|
| range over seeds | -.120 to +.103 | -.018 to +.039 | -.025 to +.020 |

The born reference moves about as much as the effect being gated. This is the design note's reading,
now seen on fresh seeds.

## For C+D

The gate is VOID on the plant. It is not a FAIL. The x3 plant was sized in the stage-1 era against
BASE-like forcing, and on balanced rows it mostly adds variance. A plant sized to the gate's own bar
would be a new line, the fourth gate on this question.

One example: a mean-shift plant that adds a fixed positive offset to every joiner row, chosen before
data so it moves p90 by about 2x the fixed slack on dev seeds. With it, the same shadow reference could
read MAG_RMS and PRES on fresh seeds.

Nothing is re-read here, and no candidate value informs a choice.
