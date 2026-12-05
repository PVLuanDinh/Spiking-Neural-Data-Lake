# D4 A23 (DRAFT for round 2, 2026-12-05): independent scalar references before any delegation (amends A1.B4)

Status: DRAFT text, pre-data. No fixture has been recorded and no scalar step delegates yet. It is written to
reviewers C and D's round-1 condition on debate item 1 (DEBATE-ITEMS-2-1205.md): option A is acceptable only as a
dated pre-data amendment that keeps an independent reference. Branch claude/project-thread-mk8trc, UNCERTIFIED.

## A23.1 What changes in A1.B4
A1.B4's parity test "scalar-before vs scalar-after, byte-equal" is replaced by A23.2-A23.4. The rest of A1.B4
stands: each owner's scalar step delegates to its SoA function as a one-unit call, and no dynamics live in
neuron_zoo.py.

## A23.2 The reference, recorded BEFORE delegation
- **Recorded from:** the untouched scalar owners at the commit that records them. That commit changes no
  dynamics file and is named in the record.
- **The five owners:**
  - `ALIFNeuron(tau_m=10, tau_a=200, v_threshold=1, beta=1.5, v_reset=0, v_rest=0, refractory=0)`
  - `AdEx()` (class defaults)
  - `ResonateFire(10.0)`
  - `SRMNeuron()`, stepped as the zoo adapter does: t = 1, 2, ..., one weighted input per step
  - Izhikevich through `izhikevich_neuron.simulate` for constant drives (regular-spiking, dt 0.5), and the
    adapter's stepping for the varying drive, at scale 1
- **What is recorded per owner and drive, as JSON:** the spike-step list over 2000 steps; the final state as
  `float.hex` (exact); and the generating script's sha256-12.
- **Fixture file:** `tests/fixtures/phase_b_scalar_reference.json`.
- **Generating script:** `tests/fixtures/make_phase_b_scalar_reference.py`, a test-side fixture writer, not a
  tool (P4c: no new file under tools/).
- **The record is never regenerated after delegation.** A regeneration is a new dated amendment.

## A23.3 Registered drives (native units of each owner; chosen now, before any data)
Each owner's native rheobase was measured at 2026-12-05 by bisection: the least constant current that fires within
1000 steps from rest. The constant drives are 0.9 (silent), 1.02 (near-threshold), 1.2 (weak), 2 and 4 times that
rheobase, rounded to 4 significant figures:

| owner | rheobase | constant drives |
|---|---|---|
| alif | 0.09516 | 0.08565, 0.09707, 0.1142, 0.1903, 0.3807 |
| adex | 234.8 | 211.4, 239.5, 281.8, 469.7, 939.3 |
| resonate | 9.440 | 8.496, 9.628, 11.33, 18.88, 37.76 |
| srm | 0.1675 | 0.1508, 0.1709, 0.201, 0.3351, 0.6701 |
| izhikevich | 3.452 | 3.107, 3.521, 4.142, 6.904, 13.81 |

Varying drives, one per owner: `numpy.random.default_rng(20261205).random(2000) * 3 * rheobase`, drawn once per
owner in the table's row order from one generator. For resonate, add sines `2 * rheobase * sin(2 pi f t dt)` at
f = 5, 10 and 15 Hz with dt 0.001.

## A23.4 The comparison after delegation (each owner, each drive)
- (a) **f64 delegate** (one-unit float64 arrays) against the record. Required: the spike-step lists are equal,
  and where the arithmetic allows, the final state is exactly equal. Exact equality is asserted for alif and
  resonate. For adex, izhikevich and srm the first-divergence step is reported beside the result.
- (b) **f32 delegate** (one-unit float32 arrays, the kernel's precision) against the record. Required: R4's
  N6 bar, at least 99% of reference spike steps reproduced, with the first-divergence step reported.
  Izhikevich's weak drives (1.02 and 1.2) are disclosed as model-sensitive: the error grows about 20x per spike
  at dt 0.5. For those two, the spike count is required to be equal and the timing is reported, not barred.
- (c) **Reds:** each owner's neuter (beta 0, b 0, omega 0, eta0 0, d 0) run through the delegate must fail (a)
  on at least one drive. The 0.9x drive must stay silent in every arm. A delegate that fires there is a red.

## A23.5 Never forgetting
Recording the fixtures writes no lake row and deletes nothing. Delegation replaces code, not data (A22.10).
