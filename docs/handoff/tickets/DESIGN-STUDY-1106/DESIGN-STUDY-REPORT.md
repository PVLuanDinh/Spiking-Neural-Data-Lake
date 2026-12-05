# BrainCog + SpikingBrain design study for the SNDL engine

2026-11-06. Read-only source study by two Opus reviewers, with a synthesis by the orchestrator.

## Sources and method
- **BrainCog:** local clone `D:\AI-project\Brain-Cog`, commit f9b879f, upstream https://github.com/BrainCog-X/Brain-Cog.
- **SpikingBrain-7B:** `D:\AI-project\ext-src\SpikingBrain-7B`, commit ef99987, plus its English technical report.
- **Detail files:** [braincog-study.md](braincog-study.md) and [spikingbrain-study.md](spikingbrain-study.md).

**Why source reading, not REA:** REA is for shipped binaries and packages. Both projects publish their source, so reading it directly is more accurate.

**Nothing was executed and no model weights were downloaded.** Owner rule: no outside model weights in the brain.

**Orchestrator spot-checks of SNDL facts the proposals rest on:**
- `KernelTick.__init__` takes a fixed `n_units` and has no add-unit method (`reservoir/kernel_tick.py:153-157`).
- The reservoir threshold is a constant: `LSM_THRESH = 1.0`, `THR = LSM_THRESH` (`reservoir/recurrent_pool.py:98,550,594`).

**Not checked:** whether `neuron_zoo`, `criticality_regulator` and `similarity_sized_growth` are actually called at runtime. Each first needs a P3 check.

## What each project really is
- **BrainCog** is a PyTorch toolkit of separate spiking modules. It has no growth loop, no sleep and no durable store, and most of its learning is backprop. Its value to SNDL is structural: how a reservoir's wiring is selected, how connections are masked on and off, and how a neuron model plugs in.
- **SpikingBrain-7B** is a 7B language model. Its "spiking" is an inference-time activation quantizer (the README says "pseudo-spiking"), trained by backprop. Every measured speedup comes from its linear and sliding-window attention, not from spikes, and its energy savings are estimated, not measured. Its value to SNDL is three ideas: a population-adaptive threshold, a decaying outer-product memory, and int8 grouped weights.

## Ranked design adoptions for the engine
Each item lists what it replaces (P2: one mechanism survives) and a test with a reachable red (P8).

| # | Pattern (source) | Engine part | Replaces | Proof (red / control) |
|---|---|---|---|---|
| 1 | **Pre-allocated unit slots with an active bit**; growth flips the bit and writes the lake record, prune clears the bit and keeps the record (BrainCog CustomLinear masks, SD-SNN/DSD-SNN) | Growth into KernelState/KernelTick | Grow-by-rebuilding the kernel (n_units is fixed today) | Tick trace byte-identical to a lake rebuild; a planted divergent slot must fail; tick cost measured |
| 2 | **Reservoir wiring selected by task-free criticality (branching ratio) + small-world objectives under a synapse budget** (BrainCog ELSM `Evolve._evaluate`, `calc_f2`) | Reservoir, each time grown neurons are fed in | The random recurrent-mask draw in `recurrent_pool` | Paired seeds, same e-prop readout; a matched-density random draw and a degree-preserving shuffle must both lose, or the claim is deleted |
| 3 | **Partition-level adaptive threshold** `mean|drive|/k`, local, no gradient (SpikingBrain `dynamic_spikes`) | Reservoir neurons | Constant `KernelLsmPool.THR` | Memory capacity across an input-gain sweep (x0.3 to x3); a fixed threshold must go silent or saturate at the extremes; control = best fixed threshold per gain |
| 4 | **Pluggable (integrate, fire) dynamics over struct-of-arrays fields, plus a neuron factory in `make_brain`** (BrainCog `BaseNode`, `partial(node_type)`) | Neuron model | `neuron_zoo` per-cell adapters (only LIF is vectorized today) | LIF plug-in byte-identical to today's `_propagate`; a plug-in with a wrong reset must fail replay; then mixed models vs pure LIF at the same budget, with a shuffled assignment as control |
| 5 | **Multi-timescale decaying Hebbian synaptic trace** `w_fast <- lambda*w_fast + pre*post`, with a spread of lambda (the spiking form of SpikingBrain's GLA update) | Reservoir long memory | A single shared `decay` timescale | Memory-vs-delay curve; trace neutered must lose at long delays; control = a matched slower membrane decay |
| 6 | **Int8 per-group weights with int32 accumulation** (SpikingBrain `Quantizer`) | Kernel storage toward the 1M-neuron target (12.8 GB GPU) | int64 fixed-point weights (about 8x less memory) | Existing D6 frac_bits-vs-FP64 parity plus replay gates; a bad group scale must break parity. Needs a requantization rule so small local updates don't vanish |
| 7 | **DPAP leaky survival score** as the sleep prune score (BrainCog `Mask.get_filter_codebook`, `BCM_and_trace`) | Sleep / `candidate_lifecycle.prune_unearned` | The current scoring term only, not a second pruner | Held-out retention at a matched prune fraction; random pruning must lose |
| 8 | **k voting readout cells per class** (BrainCog `VotingLayer`) | Readout | One cell per class | Knock out one cell per class; voting must degrade less than k=1 at equal synapses |
| 9 | **Copy-and-rescale initialization for grown columns** (SpikingBrain section 6, weak evidence) | Grower | Random column init | Neurons grown before the problem is solved, and the held-out score, vs random-init and growth-OFF twins. **Needs an owner check**: is copying weights at growth time permitted transport under P4d? |
| 10 | **Apical-compartment entry for the readout's return signal** (BrainCog `ThreeCompNode`; inferred, not tested there) | Return path into named brain neurons | Additive return injection | The P4d port-charge check: neutering the return must change brain-neuron output |

**Instruments (they replace nothing, they measure better):**
- **SHD robustness axes:** spike deletion and timing jitter (BrainCog `Encoder.delete`/`shift`). Positive control first: deletion at p=1 must give chance. Relevant to the 94%-vs-56% overfit gap.
- **Accuracy-vs-spike-rate knee**, pre-registered for every threshold or coding change (SpikingBrain Table 11). Control: the same spike budget reached by a global threshold shift.
- **One recording flag on KernelState read by every instrument** (BrainCog `set_requires_fp`). Outputs must be byte-identical before and after.

## Already done in SNDL (do not re-port)
- SCA similarity-sized growth: `growth/similarity_sized_growth.py` (exists, but **dormant at runtime**, per D-351).
- A typed learning-rule composer with neuter attribution: `plasticity/rule_composer.py`.
- A firing-rate MoE with homeostatic balance and a three-factor rule: `readout/snn_moe_classifier.py`.
- A criticality homeostat: `reservoir/criticality_regulator.py` (runs, but only on its **own 64-unit pool**, as telemetry, per D-351). Adoption #2 would be the first use of criticality on the real reservoir.
- An exact recent window plus compressed old state: reservoir plus lake recall.
- Event-driven delivery: KernelTick is already closer to true event-driven computation than SpikingBrain's GPU path.

## Do not adopt
- **Anything trained by backprop:** BrainCog's surrogate-gradient nodes (`LIFNode` defaults to `QGateGrad`), BPTT, tdBN/TEBN, DPAP/SD-SNN weight training, the AdamW readout in ELSM; SpikingBrain's conversion pipeline, straight-through spike training, MoE upcycling and learned GLA projections.
- **SpikingBrain's model weights**, in any form (owner rule).
- **Regions as code classes or contiguous index ranges.** P4d forbids this; ranges also break once grown units join.
- **Membrane state outside persisted state**, and float sparse accumulation (non-deterministic).
- **`eval()` on strings** in node constructors.
- **Growth triggered by a new symbol** (musicMemory) instead of by error while a problem is unsolved.
- **Persistence-counted regrowth** (SD-SNN): already measured and refused in `sleep/structural_rewiring.py`.
- **Source defect:** BrainCog `RSTDP.__init__` passes the neuron as the connection. Do not port it.
- **±1 ternary spikes inside the brain:** they break Dale's sign. Allowed only at a sensory boundary.

## Follow-up checks (D-351, 2026-11-06)
Runtime check on a throwaway brain: 800 ticks, 33 nights, scratch home, live lake untouched. A profiler counted calls into each file; the known positive (criticality_regulator calls) was counted, so the detector fires.

| Module | Used when the brain runs? | Effect on the ideas |
|---|---|---|
| `growth/neuron_zoo.py` | **No.** Never imported. Actual importers (corrected, D-361): `growth/heterogeneous_microcircuit.py:42` and a lazy import in `readout/interaction_learning.py:487`; the instrument "importers" first listed were comments | #4 retires an instrument-side population, not live-brain code |
| `growth/similarity_sized_growth.py` | **No.** Never imported. Its only consumer, `wholistic_loop`, gates it behind `similarity_sized=True`, which is off by default. | The SCA port is effectively dormant (P3); it is not "already done" in the running brain |
| `reservoir/criticality_regulator.py` | **Yes, runs** at birth and every night, but on its own 64-unit pool; its sigma is read only by `state()` telemetry (`brain.py:488-519`, EXEMPT-with-reason) | #2 would be the first time criticality shapes the real reservoir; it is not a duplicate |

**Idea 9 ruling: permitted** as a one-time initialization. It is not e-prop "weight transport", which means routing the learning signal through forward weights.
Conditions:
- no later learning step reads the source column;
- the lake record carries the source id and the rescale factor;
- the rescale is derived, not a constant;
- the Dale sign comes from the source.

**Caveat:** grown units' input weights are frozen after admission (`grown_code.py:58`), so a copied column may never diverge from its source. Its PREREG must measure divergence on held-out inputs and write "no divergence -> delete" before data.

## Proposed next step
Turn the owner's chosen items into ARC8 rows. Each row is pre-registered, built in its own lane in parallel (D-348), reviewed, and checked by the enforcer. The orchestrator's recommendation is to start with #1, #2 and #3: they hit the engine's own core (growth, reservoir) and each has a cheap, sharp red.
