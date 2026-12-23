# Records copied out before the zoo-adapter retirement (2026-12-05; C+D condition, coordinator relay 16:59Z)

Branch claude/project-thread-mk8trc, UNCERTIFIED. Git history is not a record; these are.

## (a) The Population thread-crossover table (from growth/neuron_zoo.py, verbatim)
- Provenance: the module comment above `_PROBE_STEPS` in growth/neuron_zoo.py, copied at branch head 470f8401 before
  deletion. The text names its machine and build: ".venv-lake, 3.14.6 free-threaded, 28 logical CPUs, median of
  repeated real steps, each sweep in a FRESH process" (Luan's machine). The measurement date is not stated in the
  text; the earliest commit in this repository's (squashed) history holding it is 5b843e6b, 2026-11-03, so it was
  measured on or before that date.

```
THE POPULATION UPDATE -- and the measured gate that decides whether to run it across cores.

A pool could be BUILT here (sample_population) but never STEPPED as a population: every caller
wrote its own `for cell in pool` loop. That loop is the one embarrassingly-parallel part of this
brain -- within a timestep each neuron integrates its OWN membrane from its OWN state, so the
neurons of a population are mutually independent and can run on separate cores. The free-threaded
build (3.14.6, Py_GIL_DISABLED=1) is what makes that a real option: MEASURED here, pure-Python
work scales 3.80x on 4 threads and 8.06x on 28, which the GIL made impossible regardless of how
the loop was written.

WHETHER IT PAYS IS A SEPARATE QUESTION, AND IT IS NOT A QUESTION ABOUT WIDTH. Measured on this
tree (.venv-lake, 3.14.6 free-threaded, 28 logical CPUs, median of repeated real steps, each
sweep in a FRESH process -- see the contamination note below):

  pool                              us/neuron   crossover N   best measured
  homogeneous LIF (DEFAULT_KINDS)      0.10       ~10,000      1.85x @ 10k, 2.76x @ 1,000,000
  mixed SAFE_KINDS (7 kinds)           0.85        ~1,000      1.26x @ 1k,  2.79x @ 100,000
  AdEx/Izhikevich 40-substep cells     6.1          ~12-24     4.02x @ 240, 10.03x @ 10,000

The crossover moves by ~400x in N (24 vs 10,000) across neuron kinds this project already uses,
because what actually decides it is the WORK PER STEP (N x us/neuron) against the measured
thread-dispatch floor (35.8 us at 4 workers, 65.0 us at 8, 113.9 us at 14 -- medians). A width
constant would therefore be wrong in BOTH directions: it would thread a 100,000-cell LIF pool
that loses, and skip a 240-cell AdEx pool that wins 4x. So there is NO width threshold in this
file. The gate RACES the two paths on the real steps it is already making, on the real pool, and
keeps whichever measured fastest (P1: derived from a measurement, never a hardcoded arbiter).

THE FIRST VERSION OF THAT TABLE WAS INFLATED AND THE CAUSE IS WORTH KEEPING. It was measured in
one process that had already allocated 1,000,000-neuron pools earlier in the same run, and the
resulting heap pressure raised the SERIAL baseline for the fat mix from 6.1 to 14.5 us/neuron --
so the speedup it reported at 240 cells was 6.61x where a fresh process measures 4.02x. The
parallel side was not measured wrong; the thing it was divided by was. Re-derived per-sweep in
separate interpreters, which is why the numbers above are lower at small N and HIGHER at large N
(10.03x, not 6.93x, at 10,000).

The race is safe to lose: both paths are BYTE-IDENTICAL, so the choice can only change how long a
step takes, never what it returns. And near the crossover a wrong pick costs almost nothing by
definition -- the decision is only ambiguous exactly where it does not matter.

DECOMPOSITION -- this is load-bearing and the naive version is much worse than serial. Threads
must own DISJOINT state: each gets its own slice of the pool and builds its OWN result list.
MEASURED, homogeneous LIF at N=1,000,000: threads indexing one SHARED pool list and writing one
SHARED output list ran 0.12x at 8 workers (8x SLOWER than serial, and it got worse with more
threads -- 0.04x at 14); the same work with disjoint slices ran 1.34x. Same neurons, same thread
count, ~11x apart. Do not reintroduce a shared output buffer.

THE PARTITION IS AN INDEX RANGE, NOT A CACHED LIST OF CELLS, and that is a CORRECTNESS choice
found by adversarial review rather than a style one. The first version cached `cells[lo:hi]`
inside the committed plan, which made the plan a SECOND copy of the pool: replacing a neuron in
`Population.cells` afterwards left the parallel path stepping the OLD object while the serial
path stepped the new one. MEASURED as a live divergence -- after committing to 4 threads, a
sentinel swapped into index 10 returned 0 through the committed path and 1 through the serial
loop, i.e. the two paths were no longer byte-identical, which is the one property this whole
mechanism rests on. Slicing per step instead re-reads the pool every time, so a mutated
population is visible to both paths by construction. It is not a trade: re-slicing was measured
against the cached form at 7 (mix, N, p) points from 24 to 100,000 cells and is free --
-18.6% to +4.1%, i.e. inside run-to-run noise and usually FASTER, because one slice per thread
per step is nothing beside N neuron steps. This is NOT the shared-list pathology above: that was
per-NEURON indexing into a shared list inside the inner loop; this is a single slice per thread
that hands each worker its own private list, exactly as before.
--------------------------------------------------------------------------------------------------
```

## (b) The A23 scalar reference fixtures (they stay)
- tests/fixtures/phase_b_scalar_reference.json sha256 0c79d8d70159024f2a7973077a6349e2fb8a5cb7b27fe7cb4f201315beaf2cee
- tests/fixtures/make_phase_b_scalar_reference.py sha256 ee303fe2e4d0350b22348e4debc04bbd92daf071fef0e66f199e455c27e59ee3
- The writer builds the UNTOUCHED scalar owners. The last commit at which it can regenerate the record is
  14824630 (fixtures committed); from 22174c0b the owners delegate to their SoA plug-ins, so a re-run after it is
  not the A23 reference and is never used. The fixtures are not regenerated after this retirement either.

## (c) heterogeneous_microcircuit self-check BEFORE the port (cloud, 2026-12-05, branch head 470f8401)
Run: `python -m snn_data_lake.growth.heterogeneous_microcircuit` (cloud container, 4 cores, uv python 3.14t).
```
pre=8 (RBF population)  post=6 (mixed types)  ticks=250
neuron                    type   spikes
LIF-regular                LIF      250
LIF-refractory             LIF       63
Izh-regular-spiking        IZH       34
Izh-fast-spiking           IZH      214
AdEx-adapting             ADEX       52
AdEx-tonic                ADEX      244
per-type totals   : {'LIF': 313, 'IZH': 248, 'ADEX': 296}
weight norm       : ||W0||=2.1916 -> ||Wf||=4.7534
divergence        : ||Wf - W0||=2.8255
bounded           : all weights in [0.0, 1.0] = True
deterministic     : same seed -> identical spikes + weights = True
population update : delegation faithful over 6x40 = True (reordered-population red fires : True)
  wide column     : 240 cells x 30 steps, raced path == serial : True  (1153 spikes)
  gate (raced)    : 4 threads, 2.04x over serial (62698.8 us/step)
```
These numbers stay here beside the re-recorded ones after the port.
