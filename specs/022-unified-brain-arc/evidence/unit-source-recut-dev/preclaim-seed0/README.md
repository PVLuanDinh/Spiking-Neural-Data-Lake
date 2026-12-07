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
