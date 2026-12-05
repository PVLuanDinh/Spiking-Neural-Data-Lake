# Rung 5a m = 320 sized read (seeds 48500-48664, run 18:08-18:55Z, 2026-12-05)

- Run and frozen reader at 097f3377; C and D confirmed the pre-data line r2 plus the cap
  escalation to 165.
- Rows: m320-097f3377.jsonl, 2,805 lines, sha256 d4b617f4046170d3. A host line comes first per
  seed and is identical on all 165. Output: reading.json.
- About 60-80 s per seed, 4 in parallel; slower while R4 tests shared the CPU.

## Result (both co-primaries required for NO-HARM)

| stream | gates (mean / gain 1) | P1 five-gain mean | P2 gain 1.0 | H |
|---|---|---|---|---|
| rank1 | all four HARM, READ | -0.0010 [-0.0067, +0.0046], margin 0.0224 | -0.0127 [-0.0258, +0.0003], margin 0.0310 | **NO-HARM** |
| multi | all four HARM, READ | -0.0009 [-0.0070, +0.0051], margin 0.0348 | +0.0023 [-0.0136, +0.0182], margin 0.0417 | **NO-HARM** |

- The binding per-gain rate guard never fired at any seed or gain.
- Reads as stated up front: **320 joins (a pool mostly rewired through joined units) cost the
  born units less than 10% of capacity on two synthetic streams, on the five-gain mean and at
  gain 1.0.**
- **The m = 32 gain-1.0 loss did not replicate** (pre-registered, rank1): -0.0093
  [-0.0209, +0.0023], NO-HARM at margin 0.0310. Multi (report): +0.0028.
- **No outcome licenses the live join, which stays Luan's own yes.** The record is owed again
  if D3's twin replaces the constant threshold.

## Report-only and secondary

- **C1, JOIN - ISOLATED at m = 320 (secondary):** rank1 +0.031 [+0.026, +0.036], multi +0.034
  [+0.028, +0.039]. DIFFERENT on both: wiring the 320 units in adds capacity over the same units
  left unwired.
- **H per gain on the mean margin:** rank1 at gain 1.0 is NOT SHOWN against 0.0224 (it is
  NO-HARM against its own 0.0310); every other cell is NO-HARM.
- **C2, JOIN - BASE on total MC:** -0.074 / -0.078. Not like for like: 576 features on about
  295 training rows. BORN_LARGE shows the same drop (-0.079 / -0.077), so this is a readout-size
  effect, not a join effect.
- **C3, JOIN - BORN_LARGE:** +0.005 / -0.001.
