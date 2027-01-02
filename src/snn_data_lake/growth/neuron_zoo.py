"""
Neuron Zoo -- ONE heterogeneous point-neuron population behind a single uniform contract.

Every neuron model in this repo lived in its own module with its own constructor and its own
step signature; a pool was always HOMOGENEOUS (all LIF) because there was no common way to mix
them. This module is that common way. It does NOT re-implement any dynamics -- it IMPORTS the
existing (largely dead) neuron modules and puts a thin adapter in front of each so they all obey
one contract:

    neuron.step(current) -> 0 or 1          # one timestep, one input current, one spike bit
    neuron.reset_state()                     # back to the model's rest state

    make_neuron(kind, seed) -> neuron        # build one cell of a named kind

The zoo REUSES (import + adapt, never rewrite) the repo's own neuron models:
  * growth.lif_neuron.LIFNeuron        -- leaky integrate-and-fire      (native step/reset_state)
  * growth.alif_neuron.ALIFNeuron      -- adaptive-threshold LIF (LSNN) (native step/reset_state)
  * growth.autapse_neuron.AutapseNeuron-- one neuron, delayed self-loops(native step/reset_state)
  * growth.dendritic_neuron.DendriticNeuron -- two-compartment BAC cell (2-arg step -> adapter)
  * growth.adex_neuron.AdEx            -- adaptive exponential I&F      (units + reset() -> adapter)
  * growth.resonate_and_fire.ResonateFire -- frequency-selective        (units + reset() -> adapter)
  * growth.srm_neuron.SRMNeuron        -- kernel/soft-reset spike model (event API -> adapter)

DEFAULT-SAFE population = the six always-finite point/reduced models above (SRM is a
kernel model included in the safe set). One model integrates a forward-Euler ODE that can diverge, so
it is OPT-IN ONLY and NaN-GUARDED (a non-finite drive or a blown-up state is clamped / skipped, never
propagated, never raised) and EXCLUDED from the default population:
  * growth.izhikevich_neuron           -- 2-var reduced (batch-only module -> stepping wrapper + guard)
(The zoo's Hodgkin-Huxley cell is RETIRED 2026-12-05, D4 section 3 "hh DROP"; its equation owner
growth/hodgkin_huxley.py stays.)

The DEFAULT population kind set is ("lif",) only, so a pool built with the defaults is homogeneous LIF
and BYTE-IDENTICAL to today's direct LIFNeuron pools -- adopting the zoo changes nothing until a caller
explicitly asks for a heterogeneous `kinds=...`. Heterogeneity is opt-in.

SAFETY / SCOPE: this module is intent-recognition/substrate only -- it builds neurons and returns spike
bits. It adds NO actuator route. A heterogeneous READOUT can, however, change which intent wins an
argmax, so wiring it into the interaction-learning intent readout is ARM-ADJACENT and must be E-STOP
re-verified by the main agent (see the integration-hook spec returned with this build).

Deterministic: per-instance random.Random(seed); no module-level seeding, no
wall-clock. ASCII-only output.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.growth.neuron_zoo
"""

import functools
import math
import random
from dataclasses import dataclass

from snn_data_lake.growth.adex_neuron import AdEx
from snn_data_lake.growth.alif_neuron import ALIFNeuron
from snn_data_lake.growth.autapse_neuron import AutapseNeuron
from snn_data_lake.growth.dendritic_neuron import DendriticNeuron
from snn_data_lake.growth.izhikevich_neuron import REGIMES as _IZHI_REGIMES
from snn_data_lake.growth.lif_neuron import LIFNeuron
from snn_data_lake.growth.resonate_and_fire import ResonateFire
from snn_data_lake.growth.srm_neuron import SRMNeuron

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "_train": (
        "NOT_A_RULE",
        "drives ONE neuron with a current stream from rest and returns its 0/1 spike train. A "
        "simulation of membrane dynamics; no weight exists to update. Caught purely on the name",
    ),
}

# --- input-scale constants: the zoo presents ONE "current" in LIF units (thresholds ~1.0). Models that
#     work in other native units (pA for AdEx, arbitrary drive for the resonator, the
#     Izhikevich current scale) get that common current mapped into their operating range by a fixed
#     per-kind scale INSIDE the adapter. Pure re-scaling; it re-uses the model's own dynamics untouched.
_ADEX_SCALE = 1500.0  # LIF-unit current -> pA (AdEx rheobase ~ a few hundred pA)
_RES_SCALE = 130.0  # LIF-unit current -> resonator drive (fixed-point above threshold)
_IZHI_SCALE = 55.0  # LIF-unit current -> Izhikevich current scale (~10 in the source module)


def _finite(x):
    """True iff x is a real, finite number (the NaN/inf gate for the biophysical adapters)."""
    return isinstance(x, (int, float)) and math.isfinite(float(x))


# --------------------------------------------------------------------------------------------------
# Thin adapters: each wraps ONE existing model and exposes step(current)->0/1 + reset_state().
# The dynamics live in the imported module; the adapter only translates the interface (and, for the
# two biophysical models, guards against non-finite states). Every adapter stores the wrapped model
# on `.raw` so a caller can still reach the underlying object.
# --------------------------------------------------------------------------------------------------
class _DendriticCell:
    """DendriticNeuron behind the uniform contract: the common current drives the BASAL compartment
    (apical held at 0 -> the basal-drive regime), the somatic 0/1 spike is returned unchanged."""

    kind = "dendritic"

    def __init__(self, seed=0):
        self.raw = DendriticNeuron()  # deterministic; no internal randomness
        self.reset_state()

    def reset_state(self):
        self.raw.reset_state()

    def step(self, current):
        return self.raw.step(current, 0.0)  # basal = common current, apical = 0


class _AdExCell:
    """AdEx (physical-unit adaptive exponential I&F) behind the uniform contract: rescale the common
    current into pA and rename reset() -> reset_state(). Native step(I)->0/1 kept as-is."""

    kind = "adex"

    def __init__(self, seed=0, scale=_ADEX_SCALE):
        self.raw = AdEx()  # deterministic fixed-step forward Euler
        self.scale = scale
        self.reset_state()

    def reset_state(self):
        self.raw.reset()

    def step(self, current):
        if not _finite(current):
            return 0
        return self.raw.step(current * self.scale)


class _ResonateCell:
    """ResonateFire (frequency-selective resonator) behind the uniform contract: rescale the common
    current into the resonator's drive range and rename reset() -> reset_state()."""

    kind = "resonate"

    def __init__(self, seed=0, scale=_RES_SCALE):
        self.raw = ResonateFire(10.0)  # 10 Hz-tuned; deterministic
        self.scale = scale
        self.reset_state()

    def reset_state(self):
        self.raw.reset()

    def step(self, current):
        if not _finite(current):
            return 0
        return self.raw.step(current * self.scale)


class _SRMCell:
    """SRMNeuron (kernel + soft-reset spike-response model) behind the uniform contract. The source
    exposes an event-time API (step(t, in_weights)); this adapter advances an internal integer clock
    by one tick per step() and injects the common current as a single weighted input, returning the
    0/1 fire bit. Reuses the module's eps/eta kernels untouched."""

    kind = "srm"

    def __init__(self, seed=0):
        self.raw = SRMNeuron()
        self.reset_state()

    def reset_state(self):
        self.raw.reset()
        self._t = 0

    def step(self, current):
        self._t += 1
        fired = self.raw.step(self._t, (float(current),) if _finite(current) else ())
        return 1 if fired else 0


class _IzhikevichCell:
    """Izhikevich 2-variable reduced model behind the uniform contract. izhikevich_neuron exposes only
    a batch simulate() (no single-step primitive), so this adapter is a THIN STEPPING WRAPPER around
    that module's canonical REGIMES parameter sets and its identical update equations -- not a new
    model. OPT-IN + NaN-GUARDED: a non-finite drive is skipped and a diverged state is clamped to rest,
    so the quadratic v-update can never leak a non-finite value or raise."""

    kind = "izhikevich"

    def __init__(self, seed=0, scale=_IZHI_SCALE, regime="regular-spiking", dt=0.5):
        self.a, self.b, self.c, self.d = _IZHI_REGIMES[
            regime
        ]  # reuse the module's canonical params
        self.scale = scale
        self.dt = dt
        self.reset_state()

    def reset_state(self):
        self.v = -65.0
        self.u = self.b * -65.0

    def step(self, current):
        if not _finite(current):
            return 0
        if not (_finite(self.v) and _finite(self.u)):  # a prior diverged state -> clamp
            self.reset_state()
            return 0
        spike = 0
        if self.v >= 30.0:  # spike recorded from the previous overshoot, then reset
            spike = 1
            self.v = self.c
            self.u += self.d
        i = current * self.scale
        try:
            self.v += self.dt * (0.04 * self.v * self.v + 5.0 * self.v + 140.0 - self.u + i)
            self.u += self.dt * (self.a * (self.b * self.v - self.u))
        except (OverflowError, ValueError):  # quadratic v-update can overflow -> clamp to rest
            self.reset_state()
            return spike
        if not _finite(self.v) or abs(self.v) > 1.0e6:  # divergence guard on the quadratic update
            self.reset_state()
        return spike


# native models already satisfy step(current)->0/1 + reset_state(); no adapter needed
def _make_lif(seed=0):
    return LIFNeuron()  # default params -> the byte-identical anchor


def _make_alif(seed=0):
    return ALIFNeuron()


def _make_autapse(seed=0):
    return AutapseNeuron(delays=(1, 2, 3), seed=seed)  # seed -> its random self-feedback weights


# --------------------------------------------------------------------------------------------------
# kind sets
# --------------------------------------------------------------------------------------------------
SAFE_KINDS = (
    "lif",
    "alif",
    "autapse",
    "dendritic",
    "adex",
    "resonate",
    "srm",
)  # always-finite, default-safe
OPTIN_KINDS = ("izhikevich",)  # biophysical ODEs: opt-in only, NaN-guarded, excluded by default
ALL_KINDS = SAFE_KINDS + OPTIN_KINDS

#: G3 memory units (docs/handoff/g3-memory-units-1228/DESIGN-1228.md, A+B 2026-12-28): the cells a grown unit
#: may name (`GrownUnit.cell`), each class at its own defaults. A kind's partner is the same cell with its
#: memory cut: beta 0 for alif (which is lif exactly), self-weight 0, the apical input disconnected.
#: P3 DISPOSITION: no live caller. Kept to 2027-04-30 (A+B, 2027-01-01): the counted run of 2026-12-29 passed and the next one,
#: in the engine with a shuffled twin, needs them; by then in a signed run, or in a signed plan with a start date
#: in it, or deleted.
MEMORY_KINDS = {
    "alif": ALIFNeuron,
    "lif": LIFNeuron,
    "autapse": functools.partial(AutapseNeuron, (1,), (1.0,)),
    "autapse.cut": functools.partial(AutapseNeuron, (1,), (0.0,)),
    "dendritic": DendriticNeuron,
    "dendritic.cut": DendriticNeuron,
}


class MemoryCells:
    """The state of the grown units that name a memory cell, over ONE episode: the only writer of it. New
    cells at the episode's start, one step per turn, no clock and no random draw (g3-growth-loop.md,
    amendment 2026-12-28)."""

    def __init__(self, units):
        self.units = tuple(u for u in units if u.cell)
        self.cells = {u.unit_id: MEMORY_KINDS[u.cell]() for u in self.units}

    def step(self, text, role):
        """One turn: {unit_id: did it spike}. The current is the sum of a unit's input weights over the words
        the turn holds. The dendritic kinds take a context turn on the apical input ("dendritic.cut" not at
        all) and the probe turn on the basal one. A silenced unit keeps its state but never spikes."""
        from snn_data_lake.readout.interaction_learning import text_features

        if not self.units:
            return {}
        on = [i for i, v in enumerate(text_features(text, len(self.units[0].w_in))) if v]
        fired = {}
        for u in self.units:
            cell, current = self.cells[u.unit_id], sum(u.w_in[i] for i in on)
            if not u.cell.startswith("dendritic"):
                spike = cell.step(current)
            elif role == "context":
                spike = cell.step(0.0, current if u.cell == "dendritic" else 0.0)
            else:
                spike = cell.step(current, 0.0)
            fired[u.unit_id] = bool(spike) and u.active
        return fired

    def state(self):
        """{unit_id: every variable of its cell}, as plain values."""

        def plain(x):
            return {k: plain(v) for k, v in vars(x).items()} if hasattr(x, "__dict__") else repr(x)

        return {uid: plain(cell) for uid, cell in self.cells.items()}


class NeuronZoo:
    """A registry of heterogeneous point/reduced neuron models behind one uniform step()/reset_state()
    contract. make(kind, seed) builds one. (sample() and sample_population, whose only consumer was the
    retired readout_zoo, were deleted 2026-12-05: G8-ARM-II-RETIREMENT-1205.md.)"""

    def __init__(self):
        self._builders = {
            "lif": _make_lif,
            "alif": _make_alif,
            "autapse": _make_autapse,
            "dendritic": _DendriticCell,
            "adex": _AdExCell,
            "resonate": _ResonateCell,
            "srm": _SRMCell,
            "izhikevich": _IzhikevichCell,
        }

    def kinds(self):
        """The registered kind names (safe + opt-in)."""
        return tuple(self._builders)

    def make(self, kind, seed=0):
        """Build one neuron of the named kind. Every returned object exposes step(current)->0/1 and
        reset_state()."""
        try:
            builder = self._builders[kind]
        except KeyError:
            raise ValueError(
                f"unknown neuron kind {kind!r}; known: {sorted(self._builders)}"
            ) from None
        return builder(seed=seed)


# --------------------------------------------------------------------------------------------------
# D4 PHASE B: THE KERNEL MODEL REGISTRY AND THE ONE ASSIGNMENT FUNCTION (A2 N-3: one registry home)
#
# The kernel plug-ins live in their equation owners (A1.B4: lif in reservoir/kernel_tick.py, which owns
# the vectorized LIF; alif in growth/alif_neuron.py); this module only names them. A pool's choice is a
# NeuronSpec: the registry subset (names, in id order) and the rule that writes each born unit's id.
# Joined units take the model their join row names (A22.5), never this rule.
# --------------------------------------------------------------------------------------------------
RULES = ("pure", "mixed_r", "shuf")
#: 2026-12-05 (D4 A25.8, C+D ruled): SRM leaves mixed specs (missed bar (iii) on 46392 by 0.005; no
#: scale, so no fallback). A way back needs its own dated pre-data text read on more than one fresh seed.
MIXED_REFUSED = frozenset({"srm"})


#: D4 s3 as amended by A24 (P1: derived, not hardcoded): a scaled port's input scale = its rheobase /
#: LIF's rheobase, both measured the same way: the least constant current that fires within
#: RHEOBASE_HORIZON ticks from rest (R4's 1000-tick horizon), found by 6 rounds of 64-way sectioning (a
#: vectorized bisection). LIF's is measured on the kernel's own leaky LIF step at the pool's decay as the
#: kernel sees it (the configured value in 32-bit), so the registry is built per decay. The literal
#: reading (LIF term = thr = 1.0, built at 6b36e3e7) is kept as LITERAL_SCALES, a finding (A24.1).
RHEOBASE_HORIZON = 1000
LITERAL_SCALES = {
    "adex": 234.833481060341,
    "resonate": 9.439692919841036,
    "izhikevich": 3.4519220772199333,
}
#: every name kernel_models() returns, in registry order (what a spec may name, whatever its decay)
KERNEL_NAMES = ("lif", "alif", "adex", "resonate", "srm", "izhikevich")
#: D4 Phase B debate item 2 (C+D signed, 2026-12-05): "autapse" is a spec kind, not a registry model.
#: Its units run LIF (recorded as LIF in the `model` field) and carry one self-edge at delay 1 from the
#: pool's per-unit self-weight vector; the weight is uniform(-0.9, 0.9) (AutapseNeuron's w_scale) from
#: the string key ("autapse", recording seed, unit, delay), signed by the unit's Dale sign. Delays 2-3
#: (AUTAPSE-DELAYS-23-DESIGN-DRAFT.md, C+D decided 2026-12-05) are opt-in per spec: autapse_delays (1, 2, 3)
#: gives each autapse unit one self-edge per delay, each from its own key.
AUTAPSE = "autapse"
AUTAPSE_DELAY = 1
AUTAPSE_DELAYS = ((1,), (1, 2, 3))  # the delay sets a spec may name
AUTAPSE_W_SCALE = 0.9


def autapse_weight(recording_seed, unit, sign=0, delay=AUTAPSE_DELAY):
    """The self-weight of autapse unit `unit` at `delay` of the pool built from `recording_seed`."""
    w = random.Random(f"{AUTAPSE}|{int(recording_seed)}|{int(unit)}|{int(delay)}").uniform(
        -AUTAPSE_W_SCALE, AUTAPSE_W_SCALE
    )
    return w if sign == 0 else int(sign) * abs(w)


def autapse_row(recording_seed, unit, sign, delays):
    """Unit `unit`'s self-weights: the delay-1 scalar for delays (1,), one per delay for (1, 2, 3)."""
    if delays == (AUTAPSE_DELAY,):
        return autapse_weight(recording_seed, unit, sign)
    return [autapse_weight(recording_seed, unit, sign, d) for d in delays]


def _fires_within(model, currents, horizon, decay=0.0):
    import numpy as np

    n = len(currents)
    arrays = {"v": np.zeros(n, np.float32), "thr": np.ones(n, np.float32)}
    for field, dt in model.fields:
        arrays[field] = np.zeros(n, dt)
    idx, hit = np.arange(n), np.zeros(n, dtype=bool)
    for _ in range(horizon):
        model.integrate(arrays, idx, currents, decay, model.params)
        fired = np.asarray(model.fire(arrays, idx, model.params), dtype=bool)
        hit |= fired
        model.reset(arrays, idx[fired], 0.0, model.params)
    return hit


def rheobase(make, horizon=RHEOBASE_HORIZON, decay=0.0):
    """Least constant current (`make(1.0)`: the plug-in at input scale 1) that fires within `horizon`
    ticks from rest, to 64**-6 of the first bracket. `decay` is the kernel's call-site decay (read by
    LIF and ALIF only). Deterministic: no RNG, fixed grids."""
    import numpy as np

    model, lo, hi = make(1.0), 0.0, 1.0
    while not _fires_within(model, np.array([hi]), horizon, decay)[0]:
        lo, hi = hi, hi * 2.0
    for _ in range(6):
        grid = np.linspace(lo, hi, 65)
        k = int(np.argmax(_fires_within(model, grid, horizon, decay)))
        lo, hi = grid[k - 1], grid[k]
    return float(hi)


def kernel_decay(lam):
    """The decay as the kernel's f32 membrane sees it: the configured value in 32-bit (A24.2)."""
    import numpy as np

    return float(np.float32(lam))


def lif_rheobase(lam):
    """LIF's rheobase at decay `lam`, on the kernel's leaky LIF step (v = v * decay + cur, A24.2)."""
    from snn_data_lake.reservoir.kernel_tick import LIF

    return rheobase(lambda _k: LIF, decay=kernel_decay(lam))


#: the zoo adapters' hardcoded scales, reported beside the derived ones (D4 s3), never used by the kernel
ZOO_SCALES = {"adex": _ADEX_SCALE, "resonate": _RES_SCALE, "izhikevich": _IZHI_SCALE}


@functools.cache
def derived_scales(lam):
    """name -> input scale (rheobase / LIF rheobase at decay `lam`) for each scaled port, once per
    decay per process."""
    from snn_data_lake.growth.adex_neuron import adex_model
    from snn_data_lake.growth.izhikevich_neuron import izhikevich_model
    from snn_data_lake.growth.resonate_and_fire import resonate_model

    makers = {
        "adex": lambda k: adex_model(scale=k),
        "resonate": lambda k: resonate_model(scale=k),
        "izhikevich": lambda k: izhikevich_model(scale=k),
    }
    lif = lif_rheobase(lam)
    return {name: rheobase(make) / lif for name, make in makers.items()}


#: D4 A25.3/A25.4 (2026-12-05): fitted input scales, rate-matched to LIF's pure-pool mean rate (6 x 64-way
#: sectioning) on dev seeds 46390 and 46391, geometric mean, fixed before the 46392 read, where both passed
#: A24.3 bars (i)-(iii) and the A25.5 relay gate (A25.8). Valid ONLY for MATCHED_CONFIG at MATCHED_UNITS
#: born units under the cycled fixture drive; any other pool refuses them (fail closed). Opt-in
#: (NeuronSpec scales="matched") until the D4 section 3 line lands on the design-rows branch. izhikevich
#: keeps its derived scale (opt-in, diagnostic: no claim rests on it).
MATCHED_SCALES = {"adex": 87522.70507609844, "resonate": 22422.31069673062}
MATCHED_CONFIG = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}  # TUNED
MATCHED_UNITS = 256
#: "derived-unchecked": the ONE explicit token for mechanics tests and gate fixtures that need a mixed spec
#: with a scaled kind at the derived scales (C+D, 2026-12-05 16:51Z). The brain's reservoir factory refuses
#: it, and a static red shows no instrument or registered read passes it.
UNCHECKED = "derived-unchecked"
SCALE_READINGS = ("derived", "matched", UNCHECKED)


def refuse_unchecked(models, where):
    """REFUSED when `models` (a NeuronSpec, or a pool's `models` record dict) carries the unchecked
    token: the brain's reservoir and every result reader call this, so no measured row rests on it."""
    scales = getattr(models, "scales", None)
    if scales is None and isinstance(models, dict):
        scales = models.get("scales")
    if scales == UNCHECKED:
        raise ValueError(f"REFUSED: {where} takes no unchecked scales (D4 A25.4)")


@functools.cache
def kernel_models(lam, scales="derived"):
    """name -> NeuronModel plug-in, for every model ported onto the kernel (Phase B), for a pool whose
    decay is `lam`: the scaled ports run at their derived input scales (A24), or at MATCHED_SCALES
    (`scales="matched"`, A25.4: lambda 0.9 only)."""
    from snn_data_lake.growth.adex_neuron import adex_model
    from snn_data_lake.growth.alif_neuron import ALIF
    from snn_data_lake.growth.izhikevich_neuron import izhikevich_model
    from snn_data_lake.growth.resonate_and_fire import resonate_model
    from snn_data_lake.growth.srm_neuron import srm_model
    from snn_data_lake.reservoir.kernel_tick import LIF

    if scales not in SCALE_READINGS:
        raise ValueError(f"scales must be one of {SCALE_READINGS}, got {scales!r}")
    k = dict(derived_scales(float(lam)))
    if scales == "matched":
        if float(lam) != MATCHED_CONFIG["lambda"]:
            raise ValueError("REFUSED: the matched scales were fitted at lambda 0.9 only (A25.4)")
        k.update(MATCHED_SCALES)
    out = {
        "lif": LIF,
        "alif": ALIF,
        "adex": adex_model(scale=k["adex"]),
        "resonate": resonate_model(scale=k["resonate"]),
        "srm": srm_model(),
        "izhikevich": izhikevich_model(scale=k["izhikevich"]),
    }
    assert tuple(out) == KERNEL_NAMES
    return out


@dataclass(frozen=True)
class NeuronSpec:
    """A pool's neuron-model choice (A22.6). `pure`: one model, every unit. `mixed_r`: born units
    ranked by their encoder row's L2 norm (ascending, ties by index), split into len(names)
    equal-count bands, band j -> names[j] (SAFE ports only; an opt-in kind runs pure). `shuf`: mixed_r's per-model counts, assigned by a
    permutation seeded with `rule_seed` (A22.2: recording seed + 7_000_000), the non-method control."""

    names: tuple = ("lif",)
    rule: str = "pure"
    rule_seed: int | None = None
    #: the autapse units' self-edge delays: (1,) (debate item 2) or (1, 2, 3) (delays 2-3 row)
    autapse_delays: tuple = (AUTAPSE_DELAY,)
    #: the scaled ports' input scales: "derived" (A24), "matched" (A25.4, MATCHED_CONFIG pools only) or
    #: UNCHECKED (derived, for mechanics tests and gate fixtures only)
    scales: str = "derived"

    def __post_init__(self):
        names = tuple(self.names)
        object.__setattr__(self, "names", names)
        delays = tuple(int(d) for d in self.autapse_delays)
        object.__setattr__(self, "autapse_delays", delays)
        if delays not in AUTAPSE_DELAYS:
            raise ValueError(f"autapse_delays must be one of {AUTAPSE_DELAYS}, got {delays}")
        if self.scales not in SCALE_READINGS:
            raise ValueError(f"scales must be one of {SCALE_READINGS}, got {self.scales!r}")
        if delays != (AUTAPSE_DELAY,) and AUTAPSE not in names:
            raise ValueError("autapse_delays names the delays of autapse units; this spec has none")
        known = KERNEL_NAMES + (AUTAPSE,)
        if not names or len(set(names)) != len(names) or any(n not in known for n in names):
            raise ValueError(f"names must be distinct registered models {sorted(known)}: {names}")
        if self.rule not in RULES:
            raise ValueError(f"rule must be one of {RULES}, got {self.rule!r}")
        if (self.rule == "pure") != (len(names) == 1):
            raise ValueError("a pure spec has exactly one model, a mixed one two or more")
        if (self.rule == "shuf") != (self.rule_seed is not None):
            raise ValueError("rule_seed is shuf's permutation seed, and only shuf's")
        if self.rule != "pure" and any(n in MIXED_REFUSED for n in names):
            raise ValueError(
                f"mixed bands refuse {sorted(MIXED_REFUSED)}: SRM missed A24.3 bar (iii) on seed 46392 "
                "(never-share 0.488 > LIF 0.383 + 0.10; D4 A25.8, 2026-12-05); a pure SRM pool is allowed"
            )
        if (
            self.rule != "pure"
            and self.scales == "derived"
            and any(n in MATCHED_SCALES for n in names)
        ):
            raise ValueError(
                "REFUSED: a mixed spec naming a scaled kind needs scales='matched' (D4 A25.4): the "
                "derived scales failed A24.3's band at ordinary drive (A24.7)"
            )
        if self.rule != "pure" and any(n in OPTIN_KINDS for n in names):
            raise ValueError(
                f"mixed bands take SAFE ports only (A22.6); opt-in {OPTIN_KINDS} is pure-only"
            )

    @property
    def registry_names(self):
        """The registry's model names, in id order: the spec's names with autapse read as lif, once."""
        return tuple(dict.fromkeys("lif" if n == AUTAPSE else n for n in self.names))

    def registry(self, lam):
        """The plug-ins, in id order, for a pool of decay `lam` (A24: scales derive from it)."""
        known = kernel_models(float(lam), self.scales)
        return tuple(known[n] for n in self.registry_names)

    def record(self, lam):
        """The `models` member of the reservoir record (A22.4, v3); its fingerprints carry the
        derived scales of a pool of decay `lam`."""
        from snn_data_lake.reservoir.kernel_tick import behaviour_fingerprint

        return (
            {
                "names": list(self.names),
                "fps": [behaviour_fingerprint(m) for m in self.registry(lam)],
                "rule": self.rule,
                "rule_seed": self.rule_seed,
            }
            | (
                {}
                if self.autapse_delays == (AUTAPSE_DELAY,)
                else {"autapse_delays": list(self.autapse_delays)}
            )
            | ({} if self.scales == "derived" else {"scales": self.scales})
        )


PURE_LIF = NeuronSpec()


def assign_models(spec, w_in, recording_seed=None):
    """THE ONE assignment function (A1.N1, A22.6, A1.N4): (each born unit's registry model id,
    uint8; the self-weights, float64: a vector for delays (1,), an (n, 3) array, column j = delay j + 1,
    for (1, 2, 3); or None when the spec names no autapse). Kinds are
    assigned over spec.names by the spec's rule; an autapse unit's id is lif's and its self-weight
    comes from autapse_weight (born units are unsigned)."""
    import numpy as np

    w_in = np.asarray(w_in, dtype=np.float64)
    kinds = np.zeros(len(w_in), dtype=np.int64)
    if spec.rule != "pure":
        order = np.argsort(np.sqrt((w_in * w_in).sum(axis=1)), kind="stable")
        for j, band in enumerate(np.array_split(order, len(spec.names))):
            kinds[band] = j
        if spec.rule == "shuf":
            kinds = np.random.default_rng(int(spec.rule_seed)).permutation(kinds)
    reg = spec.registry_names
    lut = np.array([reg.index("lif" if n == AUTAPSE else n) for n in spec.names], dtype=np.uint8)
    ids = lut[kinds]
    if AUTAPSE not in spec.names:
        return ids, None
    if recording_seed is None:
        raise ValueError(
            "REFUSED: an autapse spec keys its self-weights by the recording seed; none"
        )
    a, delays = spec.names.index(AUTAPSE), spec.autapse_delays
    zero = 0.0 if delays == (AUTAPSE_DELAY,) else [0.0] * len(delays)
    self_w = np.array(
        [autapse_row(recording_seed, u, 0, delays) if k == a else zero for u, k in enumerate(kinds)]
    )
    return ids, self_w


# module-level default zoo + convenience API (what the integration hook imports)
_ZOO = NeuronZoo()


def make_neuron(kind, seed=0):
    """Build one neuron of the named kind (step(current)->0/1 + reset_state()). See NeuronZoo.make."""
    return _ZOO.make(kind, seed=seed)


# --------------------------------------------------------------------------------------------------
# THE POPULATION UPDATE (Population, its serial-vs-threads race, _worker_ladder) is RETIRED
# (2026-12-05, D4 section 3 "DROP": superseded by KernelTick partitions + threads). Its measured
# crossover table is kept in docs/handoff/phase-b/evidence/ZOO-RETIREMENT-RECORDS-1205.md.
# --------------------------------------------------------------------------------------------------


# --------------------------------------------------------------------------------------------------
# self-check (deterministic asserts, ASCII-only)
# --------------------------------------------------------------------------------------------------
def _pool(n, seed, kinds):
    """The self-check's round-robin pool (what the retired sample_population built)."""
    return [make_neuron(kinds[i % len(kinds)], seed=seed * 1000 + i) for i in range(n)]


def _train(neuron, currents):
    """Drive one neuron with a current stream from rest; return its 0/1 spike train."""
    neuron.reset_state()
    return [neuron.step(c) for c in currents]


def main():
    drive_c, T = 0.2, 80
    currents = [drive_c] * T

    # 1. HETEROGENEITY: one common drive into a MIXED, default-safe pool -> DIFFERENT firing patterns.
    het = _pool(len(SAFE_KINDS) * 2, 3, SAFE_KINDS)
    trains = [_train(nu, currents) for nu in het]
    counts = [sum(tr) for tr in trains]
    all_bits_binary = all(s in (0, 1) for tr in trains for s in tr)
    distinct_counts = sorted(set(counts))
    # per-kind representative spike counts (first cell of each kind, in SAFE_KINDS order)
    per_kind = {}
    for k in SAFE_KINDS:
        nu = make_neuron(k, seed=3)
        per_kind[k] = sum(_train(nu, currents))

    # 2. BYTE-IDENTICAL HOMOGENEOUS LIF: default pool must equal a direct LIFNeuron pool, bit for bit.
    homo = _pool(6, 3, ("lif",))
    homo_trains = [_train(nu, currents) for nu in homo]
    direct_trains = [_train(LIFNeuron(), currents) for _ in range(6)]
    byte_identical = homo_trains == direct_trains
    homo_uniform = len(set(sum(tr) for tr in homo_trains)) == 1  # homogeneous -> all identical

    # 3. NaN GUARD (opt-in biophysical): pathological drives must never raise, never return non-0/1,
    #    never leave the state non-finite; the cell recovers and fires again on a normal drive.
    pathological = [float("nan"), float("inf"), -float("inf"), 1e30, -1e30]
    guard_ok = True
    izhi_finite = True
    for kind in OPTIN_KINDS:
        cell = make_neuron(kind, seed=1)
        cell.reset_state()
        for _ in range(20):  # warm it up on a normal drive first
            cell.step(0.3)
        for bad in pathological:
            s = cell.step(bad)
            if s not in (0, 1):
                guard_ok = False
        # state stayed finite through the abuse
        izhi_finite = _finite(cell.v) and _finite(cell.u)
        # recovers: still steps to valid 0/1 bits on a normal drive afterwards
        post = [cell.step(0.3) for _ in range(30)]
        if any(s not in (0, 1) for s in post):
            guard_ok = False
    # opt-in cells CAN spike under a benign drive (so they are live, not merely silent-guarded)
    izhi_spikes = sum(_train(make_neuron("izhikevich", seed=1), [0.5] * 400))

    # 4. DETERMINISM: same seed + same drive -> byte-identical pool trains.
    het_again = [_train(nu, currents) for nu in _pool(len(SAFE_KINDS) * 2, 3, SAFE_KINDS)]
    deterministic = het_again == trains

    print("=" * 74)
    print("NEURON ZOO -- one heterogeneous point-neuron population, one uniform step() contract")
    print("=" * 74)
    print(f"registered kinds : {list(_ZOO.kinds())}")
    print(f"safe (default)   : {list(SAFE_KINDS)}")
    print(f"opt-in (guarded) : {list(OPTIN_KINDS)}  (excluded from the default population)")
    print(
        "per-kind spikes  : "
        + ", ".join(f"{k}={per_kind[k]}" for k in SAFE_KINDS)
        + f"  (I={drive_c}, T={T})"
    )
    print(
        f"heterogeneity    : {len(distinct_counts)} distinct spike-counts across the mixed pool {distinct_counts}"
    )
    print(f"homogeneous LIF  : zoo pool == direct LIFNeuron pool : {byte_identical}")
    print(
        f"NaN guard        : opt-in cells survived {pathological} -> still 0/1, state finite : {guard_ok}"
    )
    print(f"opt-in live      : izhikevich {izhi_spikes} spikes under a benign drive")
    print(f"deterministic    : same seed -> identical pool trains : {deterministic}")
    print("=" * 74)

    # ---- asserts ----
    assert all_bits_binary, "every neuron.step must return a 0/1 spike bit"
    assert len(distinct_counts) >= 3, (
        f"a mixed pool must show heterogeneous firing ({distinct_counts})"
    )
    assert per_kind["lif"] != per_kind["alif"], (
        "adaptation (ALIF) must differ from plain LIF firing"
    )
    assert not all(tr == trains[0] for tr in trains), (
        "a heterogeneous pool must not fire one identical train"
    )
    assert byte_identical, (
        "homogeneous-LIF zoo pool must be BYTE-IDENTICAL to a direct LIFNeuron pool"
    )
    assert homo_uniform, "a homogeneous LIF pool must fire one identical count across cells"
    assert guard_ok, (
        "opt-in biophysical cells must be NaN-guarded (never non-0/1, never raise, recover)"
    )
    assert izhi_finite, "opt-in cell state must stay finite through non-finite drives"
    assert izhi_spikes > 0, "opt-in cells must be able to spike under a benign drive"
    assert deterministic, "same seed + drive -> identical pool trains (deterministic)"

    print(
        f"self-check OK: {len(SAFE_KINDS)} safe + {len(OPTIN_KINDS)} opt-in kinds; heterogeneous pool "
        f"{distinct_counts} distinct counts; homogeneous LIF byte-identical; Izhikevich NaN-guarded "
        f"({izhi_spikes} spikes); deterministic"
    )


if __name__ == "__main__":
    main()
