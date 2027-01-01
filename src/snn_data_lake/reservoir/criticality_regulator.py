"""
Self-organized criticality regulator -- a homeostat that holds a spiking substrate at the EDGE OF CHAOS
so it stays maximally learnable (ladder rung L7).

A recurrent LIF pool has a BRANCHING RATIO sigma = the average number of downstream spikes each spike
triggers. sigma < 1 (subcritical) -> activity dies, the raster goes silent, there is nothing to learn
from; sigma > 1 (supercritical) -> activity saturates, every stimulus evokes the same runaway response,
so nothing is separable; sigma ~= 1 (critical, held slightly SUB at ~0.95-1.02) = the edge of chaos,
where dynamic range and stimulus separability are maximal. Real cortex self-regulates to this band.

This closes the open loop noted in docs/SELF_IMPROVEMENT_RESEARCH.md (L7 / SI-11): the validated homeostats
(homeostatic_scaling, intrinsic_plasticity, inhibitory_stdp) and the branching-ratio measurement
(neuronal_avalanches) both existed but were IMPORTED NOWHERE -- nothing measured the regime from a spiking
raster and fed it back. Here we do:

WHOSE RASTER -- read this before quoting the loop as closed (wording corrected 2026-08-05; the sentence
above said "the LIVE raster", which invites exactly one misreading and this tree has already paid for it
once elsewhere). The raster measured here is THIS OBJECT'S OWN pool, built in __init__ below. The loop is
genuinely closed -- sigma measured off spikes drives the knob that changes those spikes -- but it is closed
on a self-contained pool, NOT on the Brain's LiveBrain neurons. `engine/brain.py` constructs one of these
(n=64) as a MONITORED SIDE-POOL and reports its sigma as `criticality`; that number describes this pool's
regime, never the brain's. Regulating the brain's own neurons would need an input port this class does not
have, and building one is open work -- not something the sentence above should be read as claiming.

  1. a recurrent LIF pool (reuses growth.lif_neuron.LIFNeuron) with sparse random heterogeneous
     excitatory weights and E/I-balanced, activity-proportional global inhibition; seed a cascade, step
     it, record the integer spike raster. The activity-dependent inhibition makes the excitatory->silent
     transition SECOND-ORDER (a smooth, tunable critical region) rather than a bistable all-or-nothing
     jump -- that is what gives a real edge-of-chaos band to sit in.
  2. MEASURE sigma from the raster (reuses BranchingNetwork.measured_branching_ratio, merged into this module
     over the unsaturated onset window of seeded cascades).
  3. REGULATE: a slow, slew-rate-limited homeostatic integrator nudges ONE global knob -- the inhibitory
     gain -- by the error (sigma - target): MORE inhibition when sigma runs hot, LESS when it runs cold.
     regulate=False freezes the knob (the control).

HONEST SCOPE. Self-organized criticality / homeostatic regulation holding the spiking substrate slightly
sub-critical (the edge of chaos) = maximally learnable. This is a bounded substrate-HEALTH mechanism: it
keeps the network the OTHER learners write into learnable; it is NOT itself intelligence, NOT AGI, NOT
consciousness. "Criticality" here is nothing more than the MEASURED branching ratio of a small finite
network -- finite-size sigma-CONTROL, not a claim of physical criticality; power-law != criticality; the
regulator earns no task-accuracy by itself (the arm regime is band-linear, the bottleneck is the encoder,
not the regime). It regulates the substrate; it does not think.

Per-instance random.Random(seed); zlib.crc32 for child seeds (never
hash()); deterministic; ASCII-only output.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.reservoir.criticality_regulator   # (run_selfchecks.py)

MERGED 2026-11-19 (GAP7 commit 10, DESIGN-GAP7-IMPORT-DIRECTION.md section 2): the former
`instruments/neuronal_avalanches.py` -- `BranchingNetwork` and its statistics -- lives HERE now, so this
engine module no longer imports an instrument (P4d); the instruments file is deleted and this is the one
mechanism (P2). Its own module docstring, kept as written (minus its stale run line):

    Neuronal avalanches / critical branching -- scale-free cascade statistics with the branching ratio
    as the explicit control parameter.

    A homogeneous network of N units. An AVALANCHE is a cascade seeded by ONE spontaneously-active unit:
    at each generation every currently-active unit independently activates some downstream units, tuned so
    the EXPECTED descendants per active unit equals the branching ratio sigma -- THE control parameter.
    Each active unit spawns Binomial(fanout, sigma/fanout) descendants (mean exactly sigma, finite nonzero
    variance); the next generation's active count is that sum, capped at the available N so a cascade can
    never exceed the network. The avalanche runs until no unit is active; its SIZE = total activations and
    its DURATION = number of generations. This is the reduced Galton-Watson / mean-field reading of the
    Beggs & Plenz cortical-avalanche result (J Neurosci 23:11167, 2003; branching interpretation after
    Harris's Galton-Watson process). sigma is the knob:

        sigma < 1 (subcritical)  : cascades die out fast -> small avalanches, an approximately exponential
                                   size tail;
        sigma = 1 (critical)     : scale-free -> the avalanche-size distribution is an approximate POWER
                                   LAW P(s)~s^-1.5 (the mean-field Galton-Watson exponent) spanning many
                                   orders of magnitude;
        sigma > 1 (supercritical): cascades tend to explode -> giant avalanches bounded only by N and a
                                   runaway size cutoff (a heavy / bimodal upper tail).

    DISTINCTNESS (read wilson_cowan / kuramoto_sync before writing this):
    - `wilson_cowan.py` is a DETERMINISTIC two-population rate ODE integrated with forward-Euler whose
      signature is ATTRACTOR structure -- a stable fixed point, a limit cycle, OR bistable hysteresis under
      hand-picked parameters. THIS is a STOCHASTIC branching process whose signature is the AVALANCHE-SIZE
      DISTRIBUTION and its POWER LAW at criticality, with the branching ratio sigma as an explicit control
      parameter driving a subcritical -> critical -> supercritical transition. A different object entirely:
      critical statistics of random cascades, not fixed points of a rate field. No ODE and no attractor
      here; no branching ratio, no avalanche statistics and no power law there.
    - `kuramoto_sync.py` is phase-oscillator SYNCHRONIZATION (order parameter r) -- a coherence transition
      of N coupled phases. Not that: not phases, not an order parameter, not a single-neuron model. This is
      network-level CRITICALITY / scale-free cascade statistics (Beggs-Plenz), the regime that maximizes
      dynamic range -- absent from the core until now.

    A REDUCED Galton-Watson / mean-field branching process on a HOMOGENEOUS network -- no spatial
    structure, no real synaptic weights, no refractory dynamics -- the avalanche-STATISTICS level of
    criticality, not spiking biophysics. Small enough scale (modest N and avalanche counts) that the
    fixed-seed statistics are reproducible; a runaway size cutoff terminates supercritical cascades. Not
    cognition.

Its self-check is `_avalanche_selfcheck`, run at the end of `main` (the merged main).
"""

import math
import random
import zlib

from snn_data_lake.growth.lif_neuron import LIFNeuron
from snn_data_lake.infra._mathutils import finite_nest


def _lstsq_slope(xs, ys):
    """Least-squares slope of ys vs xs (both already log-transformed). Needs >= 2 points."""
    m = len(xs)
    mx = sum(xs) / m
    my = sum(ys) / m
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx


class BranchingNetwork:
    """Galton-Watson branching network: cascades of unit activations with mean offspring = sigma.

    avalanche() runs ONE cascade from a single seed unit and returns (size, duration). run(k) runs k
    cascades, returns their (size, duration) records, and stores a per-generation (ancestors,
    descendants) trace in `self.branching_trace` for measured_branching_ratio(). Each active unit
    spawns Binomial(fanout, sigma/fanout) descendants (mean exactly sigma); the next generation's
    active count is that sum capped at N. A cascade ends on extinction OR at the runaway size cutoff
    `max_size` (which bounds supercritical giants). Deterministic given seed: a private
    random.Random(seed) drives every Bernoulli trial."""

    def __init__(self, n=1000, sigma=1.0, fanout=4, seed=0, max_size=4000):
        if fanout < 1:
            raise ValueError("fanout must be >= 1")
        if not 0.0 <= sigma <= fanout:
            raise ValueError("need 0 <= sigma <= fanout so p = sigma/fanout is a probability")
        self.n = n
        self.sigma = sigma
        self.fanout = fanout
        self.p = sigma / fanout  # per-target activation prob; Binomial(fanout, p) has mean sigma
        self.seed = seed
        self.max_size = max_size  # runaway cutoff: truncate a cascade once it reaches this size
        self.rng = random.Random(seed)
        self.branching_trace = []  # list of (ancestors, descendants) generation pairs from run()

    def _one(self):
        """One cascade. Returns (gen_active, gen_raw): per-generation active counts (post-cap; first
        entry = 1, the seed) and the RAW descendants those units spawned (pre-cap). Ends on extinction
        (active -> 0) or the runaway size cutoff. Raw (pre-cap) descendants are what makes the measured
        branching ratio an unbiased estimate of sigma even where the per-generation cap N binds."""
        rnd = self.rng.random
        p, fanout, cap, max_size = self.p, self.fanout, self.n, self.max_size
        gen_active, gen_raw = [], []
        active = 1
        size = 0
        while active > 0:
            gen_active.append(active)
            size += active
            raw = 0
            for _ in range(active * fanout):  # active units x fanout Bernoulli(p) = Binomial(., p)
                if rnd() < p:
                    raw += 1
            gen_raw.append(raw)
            if size >= max_size:  # runaway (supercritical): truncate the giant cascade
                break
            active = (
                raw if raw <= cap else cap
            )  # cap the active set at the available network size N
        return gen_active, gen_raw

    def avalanche(self):
        """Run one cascade from a single seed unit; return (size, duration)."""
        gen_active, _ = self._one()
        return sum(gen_active), len(gen_active)

    def run(self, n_avalanches, trace=True):
        """Run n_avalanches cascades; return a list of (size, duration). When trace is True, store the
        flat per-generation (ancestors, descendants) pairs in self.branching_trace."""
        records = []
        tr = []
        for _ in range(n_avalanches):
            gen_active, gen_raw = self._one()
            records.append((sum(gen_active), len(gen_active)))
            if trace:
                tr.extend(zip(gen_active, gen_raw))
        self.branching_trace = tr
        return records

    @staticmethod
    def measured_branching_ratio(trace):
        """Empirical branching ratio = sum(descendants) / sum(ancestors) over a (ancestors,
        descendants) per-generation trace (as recorded in self.branching_trace). Approaches sigma.

        PRECONDITION -- THE TRACE MUST BE FULLY OBSERVED. This is the naive ratio-of-sums, and it is
        accurate only when every activation in the cascade was counted. Measured against known-sigma
        ground truth, `BranchingNetwork(sigma=s, seed=0).run(4000)` for s in
        {0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.2}: max |error| 0.0074 (worst at s=0.8). That is ONE DRAW,
        not a bound, and this docstring asserted "|error| <= 0.008" until the sweep was re-run:
        repeating it over seeds 0..11 puts 5 of the 84 points outside 0.008, worst 0.0117 at s=0.7.
        The across-seed picture is unbiased-with-sampling-noise, not accurate-to-0.008 -- mean error
        -0.0005 / +0.0017 / +0.0006 / +0.0005 / +0.0001 and sd 0.0055 / 0.0060 / 0.0052 / 0.0044 /
        0.0019 at s = 0.7 / 0.8 / 0.9 / 0.95 / 1.0, i.e. the bias is under a tenth of the spread and
        the spread shrinks as sigma rises because a critical cascade contributes far more pairs.
        Either way this is the regime both live callers are in, so it is CORRECT for every use today.

        It degrades badly under SUBSAMPLING -- observing only a spatial fraction f of the activations.
        WHAT BIASES IT IS THE SELECTION, NOT THE THINNING: an observer can only record a generation in
        which it saw at least one ancestor, and pairing that selected-large ancestor count against an
        unselected descendant count is what drags the ratio down (Priesemann et al.; the
        multistep-regression MR estimator is the published correction). The control proves it -- keep
        EVERY thinned pair with no condition at all and the estimator stays unbiased at every f
        (1.0004 / 1.0007 / 1.0022 / 1.0050 / 1.0033 / 1.0015 for f = 1, .5, .2, .1, .05, .02).

        MEASURED on 6,000 sigma=1.0 cascades (`BranchingNetwork(sigma=1.0, seed=0)`, pairs built as
        `run()` builds them, each side thinned by an independent `random.Random(0)` Bernoulli(f)):

          f                        1.0     0.5     0.2     0.1     0.05    0.02
          SKIP zero-ancestor gens  1.0004  0.9792  0.9159  0.8260  0.6781  0.4362
          TRUNCATE at the first    1.0004  0.9498  0.2860  0.1018  0.0521  0.0154
            zero-ancestor gen

        Both rules are real observers and they differ by 8x at f=0.1, which is why the protocol is
        spelled out here: the row this docstring used to carry was the SKIP row while its prose
        described the TRUNCATE rule ("a generation in which no observed unit fired reads as the end of
        the avalanche"), so the mechanism sentence and the number table came from two different
        harnesses. Under either rule a critical system reports as clearly subcritical by f=0.1.
        NO live caller subsamples -- `BranchingNetwork.run()` records every generation, and
        `reservoir.criticality_regulator.measure()` counts every neuron in its pool -- so this is a
        precondition for future callers, not a live defect.

        Deliberately NOT an assert: this is a staticmethod over an (ancestors, descendants) trace and
        f is not recoverable from that argument, so no check here could have a reachable red. Per F11
        the honest move is to state the precondition, not to add a criterion that cannot fire."""
        tot_a = 0
        tot_d = 0
        for a, d in trace:
            tot_a += a
            tot_d += d
        return tot_d / tot_a if tot_a else 0.0

    @staticmethod
    def size_distribution(sizes, normalize=False):
        """Histogram of avalanche sizes -> {size: count}, or {size: probability} when normalize."""
        dist = {}
        for s in sizes:
            dist[s] = dist.get(s, 0) + 1
        if normalize:
            total = sum(dist.values())
            return {s: c / total for s, c in dist.items()}
        return dist

    @staticmethod
    def powerlaw_slope(sizes, s_min, s_max, n_bins=12):
        """Least-squares log-log slope of the avalanche-size DENSITY over the scaling range
        [s_min, s_max]. Sizes are collected into n_bins logarithmically-spaced bins; each bin's density
        is count / bin_width, and the slope is a least-squares fit of log(density) vs log(geometric bin
        center) over the bins that have support. Dividing by bin width is what makes a true
        P(s)~s^exponent recover a fitted slope ~ exponent (raw log-binned counts would be off by +1).
        Returns (slope, n_bins_with_support)."""
        dist = BranchingNetwork.size_distribution(sizes)  # {size: count}
        lo, hi = math.log(s_min), math.log(s_max)
        edges = [math.exp(lo + (hi - lo) * i / n_bins) for i in range(n_bins + 1)]
        xs, ys = [], []
        for i in range(n_bins):
            a, b = edges[i], edges[i + 1]
            count = sum(c for s, c in dist.items() if a <= s < b)
            if count > 0:
                xs.append(math.log(math.sqrt(a * b)))  # geometric bin center
                ys.append(math.log(count / (b - a)))  # density = count / bin width
        if len(xs) < 2:
            return 0.0, len(xs)
        return _lstsq_slope(xs, ys), len(xs)


def _child_seed(base, tag):
    """Deterministic child seed from a base seed + a string tag via crc32 (never hash())."""
    return zlib.crc32(f"{base}:{tag}".encode("ascii"))


class CriticalityRegulator:
    """Recurrent LIF pool whose branching ratio sigma is measured from THIS POOL'S OWN raster and held
    in a slightly-subcritical band by a slow homeostatic integrator on ONE global inhibitory-gain knob.

    ("the live raster" stood here until 2026-08-05. The module docstring's identical wording was
    corrected in the same pass that left this copy standing -- one claim in two places, one of them
    fixed, which is the drift `docs/POLICIES.md` names by that description. See WHOSE RASTER above.)

    The knob (`inhib_gain`) scales E/I-balanced, activity-proportional global inhibition: every neuron
    gets -inhib_gain * (spikes_last_step / n) of inhibitory current, so the more the pool fired, the
    harder it is pushed back. Raising inhib_gain lowers the pool's steady activity and its branching
    ratio -- a smoothly monotone map (the activity-dependence turns the transition second-order, so there
    is a real critical band, not a bistable cliff). run(regulate=True) drives the knob toward `target`;
    regulate=False freezes it. All state is deterministic given `seed`."""

    def __init__(
        self,
        n=240,
        k=12,
        w_max=1.7,
        tau_m=8.0,
        v_threshold=1.0,
        refractory=1,
        inhib_gain=18.0,
        target=0.99,
        band=(0.95, 1.02),
        lr=40.0,
        max_step=5.0,
        seed=0,
        steps=30,
        n_seed=4,
        seed_current=5.0,
        sat_frac=0.6,
        ema=0.6,
        n_meas=12,
    ):
        self.n = n
        self.k = k
        self.v_threshold = v_threshold
        self.inhib_gain = inhib_gain  # THE KNOB: gain of activity-proportional global inhibition
        self.target = target
        self.band = band
        self.lr = lr
        self.max_step = (
            max_step  # slew-rate limit: |knob change| per control epoch (slow homeostasis)
        )
        self.ema = ema
        self.seed = seed
        self.steps = steps
        self.n_seed = n_seed
        self.seed_current = seed_current
        self.sat_cap = max(
            2, int(sat_frac * n)
        )  # ancestor generations >= this are saturated: excluded
        self.n_meas = n_meas  # cascades per (deterministic) sigma measurement
        self.g_lo, self.g_hi = 0.0, 120.0  # knob bounds
        self.sigma_ema = None
        self.sigma_history = []
        self.knob_history = []
        rng = random.Random(seed)
        # sparse random recurrent excitatory connectivity with HETEROGENEOUS weights
        self.out_edges = []
        for _j in range(n):
            targets = rng.sample(range(n), k)
            self.out_edges.append([(i, rng.uniform(0.0, w_max)) for i in targets])
        self.neurons = [
            LIFNeuron(tau_m=tau_m, v_threshold=v_threshold, refractory=refractory) for _ in range(n)
        ]

    # ---- live spiking substrate -------------------------------------------------------------------
    def state_dict(self):
        """What the control loop has learned; the wiring follows from `n`, `k` and `seed`."""
        return {
            **{k: getattr(self, k) for k in ("n", "k", "seed")},
            "inhib_gain": self.inhib_gain,
            "sigma_ema": self.sigma_ema,
        }

    def load_state_dict(self, d):
        """Restore `state_dict()`; False (unchanged) on other wiring or a bad value."""
        if not isinstance(d, dict) or any(d.get(k) != getattr(self, k) for k in ("n", "k", "seed")):
            return False
        gain, ema = d["inhib_gain"], d["sigma_ema"]
        if not (finite_nest(gain) and self.g_lo <= gain <= self.g_hi):
            return False
        if not (finite_nest(ema) and ema >= 0.0):
            return False
        self.inhib_gain, self.sigma_ema = gain, ema
        return True

    def _seed_units(self, tag):
        """A deterministic distinct set of seed neurons for one cascade (crc32-derived, per instance)."""
        return random.Random(_child_seed(self.seed, tag)).sample(range(self.n), self.n_seed)

    def _cascade(self, seed_units):
        """Run ONE seeded cascade at the CURRENT knob through real LIF membranes.
        Returns (raster, response): raster = per-step integer spike counts A(t); response = per-neuron
        total spike counts (the stimulus-response vector). Every step, activity-proportional global
        inhibition -inhib_gain*A(t-1)/n hits every neuron; a t=0 seed current forces the seed set to
        spike; propagation is recurrent and E/I-balanced."""
        for nu in self.neurons:
            nu.reset_state()
        response = [0] * self.n
        raster = []
        prev_spikes = list(seed_units)  # gen 0 = the seed set (forced to fire below at t=0)
        a_prev = 0
        seed_set = set(seed_units)
        for t in range(self.steps):
            inh = (
                self.inhib_gain * a_prev / self.n
            )  # E/I-balanced global inhibition (activity-proportional)
            cur = [-inh] * self.n
            if t == 0:
                for i in seed_set:
                    cur[i] += self.seed_current  # force the seed neurons over threshold
            else:
                for j in prev_spikes:  # deliver last step's spikes along the synapses
                    for i, w in self.out_edges[j]:
                        cur[i] += w
            spikes = []
            for i in range(self.n):
                if self.neurons[i].step(cur[i]):
                    spikes.append(i)
                    response[i] += 1
            raster.append(len(spikes))
            a_prev = len(spikes)
            prev_spikes = spikes
            if not spikes and t > 0:
                break  # cascade extinguished -> stop early
        return raster, response

    # ---- readouts ---------------------------------------------------------------------------------
    def measure(self, n_cascades=None, tag="meas"):
        """Average (sigma, mean_activity) over a FIXED deterministic battery of seeded cascades at the
        current knob. Deterministic given the knob, so the controller and the evaluator agree exactly.
        sigma reuses BranchingNetwork.measured_branching_ratio over the pooled unsaturated-window trace
        (walk generations from t=0 while the ancestor count is alive and unsaturated -- captures the
        onset expansion, excludes the finite-size collapse); mean_activity = mean fraction of the pool
        spiking per step (0 = silent, ~1 = saturated)."""
        nc = self.n_meas if n_cascades is None else n_cascades
        a_tot = 0
        d_tot = 0
        act = 0.0
        for c in range(nc):
            raster, _ = self._cascade(self._seed_units(f"{tag}:{c}"))
            for t in range(len(raster) - 1):
                a = raster[t]
                if a <= 0 or a >= self.sat_cap:
                    break
                a_tot += a
                d_tot += raster[t + 1]
            act += sum(raster) / (self.n * len(raster))
        trace = [(a_tot, d_tot)] if a_tot else []
        sigma = BranchingNetwork.measured_branching_ratio(trace)
        return sigma, act / nc

    def sigma(self):
        """Stable branching-ratio estimate at the current knob (the fixed measurement battery)."""
        return self.measure()[0]

    def activity(self):
        """Mean pool firing fraction per step (dead ~0, critical low, saturated ~near max)."""
        return self.measure()[1]

    def separability(self, n_stim=6, tag="sep"):
        """Dynamic-range / separability readout: mean pairwise L2 distance between the per-neuron
        spike-count responses to n_stim DISTINCT seed stimuli. Peaks at the edge of chaos -- a dead
        subcritical pool answers every stimulus with ~zeros, a saturated supercritical pool answers every
        stimulus with ~the same maxed-out burst, and BOTH collapse the distances; only a critical pool
        maps distinct inputs to distinct spike patterns."""
        responses = [self._cascade(self._seed_units(f"{tag}:{s}"))[1] for s in range(n_stim)]
        total = 0.0
        pairs = 0
        for a in range(n_stim):
            for b in range(a + 1, n_stim):
                ra, rb = responses[a], responses[b]
                d = sum((ra[i] - rb[i]) ** 2 for i in range(self.n))
                total += d**0.5
                pairs += 1
        return total / pairs if pairs else 0.0

    # ---- the homeostatic control loop -------------------------------------------------------------
    def run(self, epochs=55, regulate=True):
        """Run the control loop for `epochs`. Each epoch: measure sigma from the live raster, update its
        EMA, and (when regulate) nudge the inhibitory-gain knob by lr*(sigma_ema - target) -- MORE
        inhibition when sigma runs hot, LESS when it runs cold -- slew-limited to +/-max_step per epoch
        and clamped to the knob bounds. regulate=False freezes the knob. Returns the final sigma_ema."""
        for _e in range(epochs):
            sigma, _act = self.measure()
            self.sigma_ema = (
                sigma
                if self.sigma_ema is None
                else self.ema * sigma + (1.0 - self.ema) * self.sigma_ema
            )
            self.sigma_history.append(sigma)
            self.knob_history.append(self.inhib_gain)
            if regulate:
                step = self.lr * (self.sigma_ema - self.target)
                step = min(
                    self.max_step, max(-self.max_step, step)
                )  # slow homeostasis: slew-limited
                self.inhib_gain = min(self.g_hi, max(self.g_lo, self.inhib_gain + step))
        return self.sigma_ema


def _in_band(x, lo, hi):
    return lo <= x <= hi


def main():
    lo, hi = 0.95, 1.02  # the slightly-subcritical target band
    sub_init, super_init = 90.0, 0.0  # knob inits: over-inhibited (dead) / un-inhibited (saturated)
    epochs = 55

    print("=" * 82)
    print("CRITICALITY REGULATOR -- self-organized criticality / edge-of-chaos homeostat (L7)")
    print("=" * 82)
    print(
        "pool: recurrent LIF (n=240, k=12 sparse heterogeneous exc, E/I-balanced global inhibition)"
    )
    print(
        f"target band [{lo:.2f}, {hi:.2f}] (slightly sub); knob = inhibitory gain (activity-proportional)"
    )
    print(
        "knob scan on the FIXED substrate (seed=0): more inhibition -> lower sigma (smooth, monotone)"
    )
    print("  inhib_gain    sigma    activity   separability")
    for g in (0.0, 10.0, 16.0, 20.0, 35.0, 90.0):
        r = CriticalityRegulator(inhib_gain=g, seed=0)
        print(f"    {g:6.1f}    {r.sigma():6.3f}    {r.activity():7.4f}   {r.separability():9.2f}")

    # (1) REGULATION TO THE BAND from BOTH a subcritical and a supercritical init -----------------
    reg_sub = CriticalityRegulator(inhib_gain=sub_init, seed=0)
    sub_sigma0, sub_act0 = reg_sub.measure()
    reg_sub.run(epochs=epochs, regulate=True)
    reg_sub_final = reg_sub.sigma()

    reg_super = CriticalityRegulator(inhib_gain=super_init, seed=0)
    super_sigma0, super_act0 = reg_super.measure()
    reg_super.run(epochs=epochs, regulate=True)
    reg_super_final = reg_super.sigma()

    # controls: SAME inits, knob FROZEN (regulate=False) -> must stay out of the band ---------------
    ctl_sub = CriticalityRegulator(inhib_gain=sub_init, seed=0)
    ctl_sub.run(epochs=epochs, regulate=False)
    ctl_sub_sigma, ctl_sub_act = ctl_sub.measure()

    ctl_super = CriticalityRegulator(inhib_gain=super_init, seed=0)
    ctl_super.run(epochs=epochs, regulate=False)
    ctl_super_sigma, ctl_super_act = ctl_super.measure()

    # (2) DYNAMIC RANGE / SEPARABILITY: critical vs the two frozen controls -------------------------
    reg_sep = reg_sub.separability()
    sub_sep = ctl_sub.separability()
    super_sep = ctl_super.separability()

    # (3) DETERMINISM: a fresh identical run reproduces the outcome exactly -------------------------
    det = CriticalityRegulator(inhib_gain=sub_init, seed=0)
    det.run(epochs=epochs, regulate=True)
    det_final, det_knob = det.sigma(), det.inhib_gain

    print("")
    print(
        "  init            init sigma  init act   regulated sigma   frozen-control (sigma / act)   separability"
    )
    print(
        f"  subcritical      {sub_sigma0:7.3f}   {sub_act0:6.3f}      {reg_sub_final:7.3f}"
        f"          {ctl_sub_sigma:6.3f} / {ctl_sub_act:.3f}         reg  {reg_sep:6.2f}"
    )
    print(
        f"  supercritical    {super_sigma0:7.3f}   {super_act0:6.3f}      {reg_super_final:7.3f}"
        f"          {ctl_super_sigma:6.3f} / {ctl_super_act:.3f}         dead {sub_sep:6.2f}  sat {super_sep:6.2f}"
    )
    print(
        f"  regulated knob (inhib_gain): sub-init {sub_init:.0f} -> {reg_sub.inhib_gain:.2f}, "
        f"super-init {super_init:.0f} -> {reg_super.inhib_gain:.2f}"
    )
    print("=" * 82)

    # ---- self-check: deterministic asserts, each claim + a control that FAILS ----------------------
    # (1) regulator pulls BOTH extreme inits into the band; both frozen controls stay OUT.
    assert sub_sigma0 < lo, (
        f"subcritical init must start dead below the band ({sub_sigma0:.3f} < {lo})"
    )
    assert super_act0 > 0.15 and super_sigma0 > hi, (
        f"supercritical init must start saturated above the band ({super_sigma0:.3f}, act {super_act0:.3f})"
    )
    assert _in_band(reg_sub_final, lo, hi), (
        f"regulator must pull the subcritical init INTO the band ({reg_sub_final:.3f})"
    )
    assert _in_band(reg_super_final, lo, hi), (
        f"regulator must pull the supercritical init INTO the band ({reg_super_final:.3f})"
    )
    assert ctl_sub_sigma < lo and ctl_sub_act < 0.02, (
        f"frozen subcritical control must STAY dead below the band ({ctl_sub_sigma:.3f}, act {ctl_sub_act:.3f})"
    )
    assert ctl_super_act > 0.15 and ctl_super_sigma > hi, (
        f"frozen supercritical control must STAY saturated above the band ({ctl_super_sigma:.3f}, act {ctl_super_act:.3f})"
    )

    # (2) the regulated (critical) pool has a far wider dynamic range than either frozen control.
    assert reg_sep > 2.0 * sub_sep, (
        f"critical separability must dwarf the dead control ({reg_sep:.2f} vs {sub_sep:.2f})"
    )
    assert reg_sep > 2.0 * super_sep, (
        f"critical separability must dwarf the saturated control ({reg_sep:.2f} vs {super_sep:.2f})"
    )

    # (3) spiking + determinism + ASCII.
    assert det_final == reg_sub_final and det_knob == reg_sub.inhib_gain, (
        "same seed -> identical regulated outcome"
    )
    # `assert isinstance(reg_sub.measure()[0], float)` stood here, messaged "sigma is computed from
    # integer spike cascades". REPLACED 2026-08-04 (P8 falsifier F11): measured_branching_ratio
    # returns a float on every input including an empty trace (checked: [] -> 0.0, [(0,0)] -> 0.0,
    # [(10,12)] -> 1.2), so the criterion had NO reachable red -- and isinstance-float cannot test
    # the sentence it carried in any case. This asserts the claim the message actually makes: the
    # raster sigma is derived from is a sequence of INTEGER per-step spike counts. RED: a graded
    # (non-spiking) pool would put floats in the raster and this fires.
    _raster, _resp = reg_sub._cascade(reg_sub._seed_units("assert"))
    assert _raster and all(isinstance(a, int) for a in _raster), (
        f"sigma must be computed from INTEGER spike counts; raster carries "
        f"{sorted({type(a).__name__ for a in _raster})}"
    )
    # `_resp and` added 2026-08-05: `all()` over an empty sequence is vacuously True, and the
    # sibling assert above guards its sequence while this one did not. RED re-run for both:
    # returning a float raster fires the first only; a float response fires this one only.
    assert _resp and all(isinstance(c, int) for c in _resp), (
        "the per-neuron stimulus response must be integer spike counts"
    )

    print(
        f"self-check OK: subcritical {sub_sigma0:.2f} -> regulated {reg_sub_final:.3f} (band); "
        f"supercritical sat(act {super_act0:.2f}) -> regulated {reg_super_final:.3f} (band); "
        f"frozen controls stay dead {ctl_sub_sigma:.2f}/sat(act {ctl_super_act:.2f}); "
        f"dynamic range {reg_sep:.1f} >> {sub_sep:.1f}/{super_sep:.1f}; deterministic"
    )

    _avalanche_selfcheck()


def _avalanche_selfcheck():
    n, fanout, seed, max_size = 1000, 4, 0, 4000
    n_test1, n_scaling = 4000, 20000  # avalanches per sigma (test 1); critical/subcritical run
    fit_min, fit_max = 4, 256  # power-law scaling range for the log-log slope fit

    # ---- 1. branching ratio is the real control parameter: measured sigma matches, mean size grows ----
    rows = []  # (sigma, measured_sigma, mean_size, max_size)
    for sigma in (0.8, 1.0, 1.2):
        net = BranchingNetwork(n=n, sigma=sigma, fanout=fanout, seed=seed, max_size=max_size)
        records = net.run(n_test1)
        meas = BranchingNetwork.measured_branching_ratio(net.branching_trace)
        sizes = [s for s, _ in records]
        rows.append((sigma, meas, sum(sizes) / len(sizes), max(sizes)))
    sub_mean, crit_mean, super_mean = rows[0][2], rows[1][2], rows[2][2]

    # ---- 2. scale-free avalanches at criticality: power-law slope + critical tail >> subcritical ----
    crit = BranchingNetwork(n=n, sigma=1.0, fanout=fanout, seed=seed, max_size=max_size)
    crit_sizes = [s for s, _ in crit.run(n_scaling, trace=False)]
    slope, n_bins = BranchingNetwork.powerlaw_slope(crit_sizes, fit_min, fit_max)
    crit_max = max(crit_sizes)
    sub = BranchingNetwork(n=n, sigma=0.8, fanout=fanout, seed=seed, max_size=max_size)
    sub_sizes = [s for s, _ in sub.run(n_scaling, trace=False)]
    sub_max = max(sub_sizes)
    tail_ratio = crit_max / sub_max

    # ---- 3. determinism: same n/sigma/seed -> identical records across fresh instances ----
    det_a = BranchingNetwork(n=n, sigma=1.0, fanout=fanout, seed=seed, max_size=max_size).run(200)
    det_b = BranchingNetwork(n=n, sigma=1.0, fanout=fanout, seed=seed, max_size=max_size).run(200)
    identical = det_a == det_b

    # one-cascade API demo: 20 single avalanche() draws at criticality, report the largest
    sampler = BranchingNetwork(n=n, sigma=1.0, fanout=fanout, seed=seed, max_size=max_size)
    biggest = max((sampler.avalanche() for _ in range(20)), key=lambda sd: sd[0])

    print("=" * 60)
    print("NEURONAL AVALANCHES -- critical branching process (Beggs-Plenz / Galton-Watson)")
    print("=" * 60)
    print(
        f"network N={n}, fanout={fanout}, offspring ~ Binomial(fanout, sigma/fanout) [mean=sigma], "
        f"seed={seed}"
    )
    print(
        f"runaway size cutoff={max_size}; test-1 avalanches/sigma={n_test1}; "
        f"critical/subcritical run={n_scaling}"
    )
    print("")
    print(" sigma  regime          measured-sigma   mean size    max size")
    regime = {0.8: "subcritical", 1.0: "critical", 1.2: "supercritical"}
    for sg, meas, mean_s, max_s in rows:
        print(f" {sg:4.2f}  {regime[sg]:<13}      {meas:6.3f}       {mean_s:8.2f}    {max_s:8d}")
    print("")
    print("critical size distribution: approx power law P(s)~s^-1.5")
    print(
        f"  log-log slope over s in [{fit_min}, {fit_max}] = {slope:.3f} "
        f"({n_bins} bins, mean-field exponent -1.5)"
    )
    print(
        f"critical max avalanche {crit_max} vs subcritical max {sub_max} -> "
        f"{tail_ratio:.1f}x larger tail"
    )
    print(f"one-cascade API: largest of 20 avalanche() draws (size, duration) = {biggest}")
    print("=" * 60)

    # ---- self-check: deterministic asserts, ASCII-only ----
    for sg, meas, _mean_s, _max_s in rows:
        assert abs(meas - sg) < 0.05, f"measured sigma must match set sigma ({meas:.3f} vs {sg})"
    assert sub_mean < crit_mean < super_mean, (
        f"mean size must grow with sigma ({sub_mean:.2f} -> {crit_mean:.2f} -> {super_mean:.2f})"
    )
    assert crit_mean > 5.0 * sub_mean, (
        f"critical mean size must dwarf subcritical ({crit_mean:.2f} vs {sub_mean:.2f})"
    )
    assert super_mean > 3.0 * crit_mean, (
        f"supercritical mean size must dwarf critical ({super_mean:.2f} vs {crit_mean:.2f})"
    )
    assert -2.1 < slope < -1.1, (
        f"critical size distribution must be an approx power law near -1.5 (slope {slope:.3f})"
    )
    assert n_bins >= 6, f"power-law fit must span a real scaling range ({n_bins} bins)"
    assert crit_max > 20 * sub_max, (
        f"critical tail must be orders of magnitude above subcritical ({crit_max} vs {sub_max})"
    )
    assert identical, "same n/sigma/seed must give identical records"
    print(
        f"self-check OK: measured-sigma matches set sigma (err<0.05); mean size "
        f"{sub_mean:.1f}<<{crit_mean:.1f}<<{super_mean:.1f}; critical P(s)~s^{slope:.2f} over "
        f"[{fit_min},{fit_max}]; critical tail {tail_ratio:.0f}x subcritical; deterministic"
    )


if __name__ == "__main__":
    main()
