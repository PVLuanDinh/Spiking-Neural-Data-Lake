# D4 A23 (2026-12-05, item 1 as settled by reviewers C and D in round 2): independent scalar references before any delegation (amends A1.B4)

Status: pre-data. Written before any fixture was recorded and before any scalar step delegates. Item 1 of
DEBATE-ITEMS-2-1205.md was settled by both reviewers in round 2 (coordinator relay 2026-12-05 09:46Z) as option A
plus the union of their additions, all folded here: the one-step criterion as the test of "same equation"; the
label "not parity-certified in free run"; the 32-bit fixture comparison; weak and near-threshold drives chosen now;
named non-equivalence with its first-divergence tick; a planted-error sensitivity red; and the list of scalar-class
consumers. Branch claude/project-thread-mk8trc, UNCERTIFIED.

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
  - Izhikevich through the adapter's stepping at scale 1 (regular-spiking, dt 0.5), with the
    generator asserting that `izhikevich_neuron.simulate` gives the same spike steps on every constant
    drive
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
- (a) **Same equation: the one-step criterion.** The record also holds the state before and after each of 50
  registered steps per owner (the first 50 steps of the 1.2x drive, as float.hex). The delegate, started from the
  recorded before-state, reproduces each after-state. At f64 the tolerance is 4 ulp per state variable (the
  shifted coordinates round, and np.exp may differ from math.exp by 1 ulp). At f32 it is the f32 rounding of
  the f64 result. This, not free-run equality, is the test that the delegate is the same equation.
- (b) **Free run at f64** (one-unit float64 arrays) against the record. Where the spike-step lists are equal on
  every drive, the owner is "parity-certified in free run". Otherwise it is labelled **"not parity-certified in
  free run"**, with each non-equivalent drive named and its first-divergence step reported. Exact final-state
  equality is asserted for alif and resonate.
- (c) **Free run at f32** (the kernel's precision) against the same record: R4's N6 bar (at least 99% of
  reference spike steps reproduced), with the first-divergence step reported. A drive below the bar is named
  under the same label. The disclosed case is Izhikevich at 1.02x and 1.2x, where the error grows about 20x per
  spike at dt 0.5.
- (d) **Reds:**
  - Each owner's neuter (beta 0, b 0, omega 0, eta0 0, d 0) run through the delegate must fail (b) on at
    least one drive (see the dated note below).
  - **Planted error:** a delegate whose after-state is perturbed by 1e-6 relative in its first state variable
    on every step must fail (a). This shows the one-step criterion is sensitive at that size.
  - The 0.9x drive must stay silent in every arm.

**Dated note (2026-12-05, after the record and BEFORE any comparison ran).** The one-step pairs (the first 50
steps of the 1.2x drive) contain spikes at step 17 for alif, 37 for resonate, 17/32/47 for srm and 25 for
izhikevich, and none for adex (its first spike on that drive is at step 421). So:
- for adex, (a) tests integration only, and its fire and reset paths are tested by (b)'s spike equality;
- a neuter that acts only at a spike or through the threshold (adex b, alif beta) cannot reliably fail (a).

(d)'s neuter red therefore moves to the free run: each neuter run through the delegate at f64 must produce a
spike list different from the record on at least one drive. The planted-error red stays on (a), where it is
reachable for every owner.

**Result (22174c0b, confirmed by reviewers C and D, 2026-12-05 10:06Z / 10:08Z).**
- At f64, all five owners are parity-certified in free run.
- At f32, Izhikevich is **"not parity-certified in free run"**. On x1.2, x2 and x4 its first divergences are at
  steps 1870, 1334 and 924; the counts are equal.
- **Consequence (reviewers' conditions):** the kernel runs 32-bit, so Izhikevich stays opt-in and outside every
  safe mixed spec. No claim may rest on its spike timing. The label travels in every table and record that
  uses Izhikevich at f32.

## A23.5 The scalar classes' consumers (found 2026-12-05, git grep at ca824571)
- `growth/neuron_zoo.py`: `_AdExCell` wraps `AdEx`, `_ResonateCell` wraps `ResonateFire`, `_SRMCell` wraps
  `SRMNeuron`, `_make_alif` builds `ALIFNeuron`, and `_IzhikevichCell` copies izhikevich_neuron's equations
  with REGIMES. All retire with the zoo adapters (A1.B4).
- `growth/heterogeneous_microcircuit.py`: `_AdExCell` wraps `AdEx(**kwargs)` and an Izhikevich shim mirrors
  `simulate`. A1.B4 ports the module onto one KernelTick. Its self-check is re-recorded, and the change is
  disclosed.
- `growth/brian2_backend.py` `CUSTOM_KERNELS`: a name list (ALIFNeuron, AdEx, SRMNeuron, the two `_AdExCell`
  classes, `_IzhikevichCell`, NeuronZoo). The entries stay, and entries for retired classes are dated.
- `plasticity/r_stdp.py`: `distinct-from` comments naming `ALIFNeuron.step` (text only).
- `run_selfchecks.py` and `__init__.py` REGIONS register the owner modules. Their self-checks then run through
  the delegate.

**Recorded 2026-12-05:** generator sha256-12 ee303fe2e4d0, on base commit 8d313058 (no dynamics file changed
there or in the fixture commit). Zero spikes on every 0.9x drive. Spikes at 1.02x / 1.2x / 2x / 4x: alif
3/5/12/27, adex 1/2/6/16, resonate 43/52/76/111, srm 71/133/285/614, izhikevich 1/8/15/30.

## A23.6 Never forgetting
Recording the fixtures writes no lake row and deletes nothing. Delegation replaces code, not data (A22.10).
