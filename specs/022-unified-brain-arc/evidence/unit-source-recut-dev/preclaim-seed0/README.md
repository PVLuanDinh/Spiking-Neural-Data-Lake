# Pre-claim dev read, dev brain seed 0, GROWTH (report-only; no claimed seed)

Driver `tests/unit_source_recut.py` at 3b937e35 (unchanged since; head 114b5e24), `--dev`, +1 gated_v1 draws,
real certificate, producer column (dale=+1), real shared-admit door with a2 scope. 400 epochs, checkpoint 25.

| epoch | certificate | offer | outcome | judged lift |
|---|---|---|---|---|
| 25 | CAPACITY_IN_BAND 0.1008 (S 1,3,6,7) | draw 1: "oak owl" detector (fires on that own text only, 0 loud negatives) | admitted | **no** (recert IN_BAND 0.1110) = **HARM** |
| 50 | CAPACITY_IN_BAND 0.1110 (S 1,3,5,7) | draw 2: "oak fox" detector (fires on that own text only, 0 loud negatives) | admitted | **yes**: SEPARABLE_IN_CONE 0.3772 >= T 0.2112 |
| 75-400 | SEPARABLE_IN_CONE 0.380 -> 0.402 | none (no licence) | | |

- Jitter on the lifting admit: enumerated 27 cases over the 3 support texts; **1 distinct key set** (every
  +-1 shift leaves the posed keys unchanged), reading "robust". Checked: the shift reaches the posed path
  (grown_code.latency is looked up at call time). Reading, not measured: the posed key is a rank code, and
  a one-tick shift of this unit does not reorder it on this fixture. So the jitter check is non-binding here.
- **Tier: NOT SOLVED.** The reader (label_margin_v1 + band) reads 4-6/8 from epoch 25 to 400 (min lead
  -0.74 at 400), and max |w| sits on the band 4.0. The certificate says a solution exists in band from
  epoch 75, but the reader's rule does not reach it in 400 epochs. This is the same reader limit measured
  before (484f33f2: i.S1C0 under label_margin_v1 + band NOT SOLVED).
- Harm: 1 non-lifting admit (oak owl), reported, never netted against the lift. As A noted, this path
  scores admits minus k* = 1, so about one harm per seed is expected.
- 0 faults, 0 held moved, 0 resumes.

## Recorded (A+B 16:17Z, both): "the certificate-gated source supplied capacity on dev seed 0 (k* text drawn and admitted, lift certified)."

NO GO yet; claim stands, 50190-50197 unread. Report-only checks on the staged state after the "oak fox" admit
(resumed from these rows at draw:2): (1) is the lift band-feasible under |w| <= 4.0 (exact in-code certificate,
14 perturbations); (2) the certificate's primal separator, clipped to the band, installed as the reader's weights,
all 8 items through the real held read (expected 8/8, every lead >= D1; else a certificate-vs-read instrument
finding); (3) the centred thin step pre-stated in g10-posed-reader-band-DESIGN-1207.md sec 8 Q4.1 (+1 on the
target, -1/(n-1) on each other label; wrong steps unchanged), same band and 400 cap + 40 held. Outcomes as ruled.
Script: /tmp/l2/chk/checks.py (copied here with its result).

### Checks 1-3 result (report-only; `tests/unit_source_preclaim_checks.py <rows-to-draw:2> <out.json>`, `checks-result.json`)

1. **Band-feasible: yes.** In-code exact certificate on the staged state (segment 50, 51, 52): SEPARABLE_IN_CONE
   14/14 perturbations, exact margin 0.37719 >= T 0.21125, w_max 4.0 (canonical, via label_band), separator
   max |w| = 4.0 (band edge). SEPARABLE_IN_CONE already is the band-bounded witness (`exact_cone_decide`:
   WITNESS_IN_BAND, |w| <= w_max, margin verified in Fractions, plus a real read) -- B's reading held.
2. **Certificate vs read agree.** The LP's primal separator, clipped to the band (no entry moved: max 4.0),
   installed as P's reader weights: the real held read (held_output_record) gives **8/8, min lead 0.37719 >=
   D1 0.21125** (leads 0.377-2.20). No instrument finding. State rolled back (read 4/8 after, as before).
3. **Centred thin step (label_margin_v2 candidate, band DESIGN sec 8 Q4.1)** from the same staged state, same band,
   cap 400 (+40 held): **NOT SOLVED**. 4-7/8 at every 25-epoch read from 75 to 400 (min lead -0.71 to -1.15),
   max |w| on the band 4.0 from epoch 175; 662 centred thin steps applied.

**Outcome (B's table): band-feasible, the reader fails under both rules tried -> finding: "capacity supplied; no
posed reader rule tried reaches it" (label_margin_v1 and the centred thin step, under the band, 400 epochs).
The block 50190-50197 stays claimed and unspent.** For the posed-reader rule row (owner): a reachable in-band
separator exists at margin 0.377 on this staged state, and neither rule finds it. Reading, not measured: the
separator sits on the band edge, and both rules saturate |w| at 4.0 before the margin forms.
