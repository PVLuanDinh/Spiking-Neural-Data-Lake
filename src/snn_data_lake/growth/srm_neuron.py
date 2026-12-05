"""
v0.44 — Spike Response Model (SRM) neuron: kernels + soft reset, vs hard-reset IF.

The repo's stdlib neurons are simple Integrate-and-Fire: hard reset to 0 on firing. SRM is a
richer abstraction — the membrane is a sum of KERNELS, not a state with a hard reset:

    u(t) = rest + Σ_inputs  w · eps(t - t_in)        # eps = PSP kernel (rise then decay)
                + Σ_own      eta(t - t_fire)          # eta = reset/refractory kernel (negative)

`eps` gives each input spike a temporal post-synaptic potential; `eta` suppresses the neuron
after its OWN spike (soft reset + refractoriness) instead of zeroing the state. This retains
recent temporal context, prevents runaway spike cascades, and yields more diverse, time-coded
firing — the temporal richness hard-reset IF lacks. stdlib + self-checked.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.growth.srm_neuron


P7 NOTE (2026-08-04, on promotion into cortex/; corrected 2026-08-05): the "stdlib" in the line
"stdlib + self-checked" above -- this note was copied from adex_neuron / resonate_and_fire and
quoted their wording, "pure standard library", which does not appear in THIS file. Either way it
described obedience to the zero-dependency rule, abolished 2026-07-20. The stdlib implementation
is KEPT because it is correct on its merits here, not because a rule requires it: this is a
SCALAR single-neuron model with a few floats of state, stepped per-neuron, exactly like its now
sibling `growth/lif_neuron.py`. numpy pays off on populations, not on one neuron -- vectorizing a
scalar step would be slower and would duplicate dynamics P2 says must have one definition. What
was removed is the BOAST, not the design.
"""

import math


class SRMNeuron:
    """D4 A1.B4 / A23: the potential is the SoA plug-in's exact recursion (one definition), carried on
    one float64 unit: psp_m, psp_s and eta_r are the sums eps and eta define, so no input history is
    kept. Time advances by whole steps (t strictly increasing); a gap of g steps runs g - 1 input-free
    plug-in steps first, at which no fire is evaluated, as the event API never stepped there."""

    def __init__(self, tau_m=8.0, tau_s=2.0, tau_r=6.0, eta0=2.0, thresh=1.0, rest=0.0):
        self.tau_m, self.tau_s, self.tau_r = tau_m, tau_s, tau_r
        self.eta0, self.thresh, self.rest = eta0, thresh, rest
        self.reset()

    def reset(self):
        """Back to rest: no input or fire in the traces, the clock at 0."""
        self.fires = []  # t_fire
        self._traces = (0.0, 0.0, 0.0)  # psp_m, psp_s, eta_r
        self._t = 0

    def eps(self, s):
        """PSP kernel: 0 at s<=0, rises to a peak, decays back to 0 (double-exponential)."""
        if s <= 0:
            return 0.0
        return math.exp(-s / self.tau_m) - math.exp(-s / self.tau_s)

    def eta(self, s):
        """Reset/refractory kernel: strong negative right after a spike, decaying to 0."""
        if s < 0:
            return 0.0
        return -self.eta0 * math.exp(-s / self.tau_r)

    def step(self, t, in_weights=()):
        """Advance to time t with incoming weighted spikes; fire if potential >= threshold."""
        import numpy as np

        if t <= self._t:
            raise ValueError(f"SRMNeuron time advances by whole steps: t={t} after {self._t}")
        model = srm_model(self.tau_m, self.tau_s, self.tau_r, self.eta0, self.thresh, self.rest)
        m, s, r = self._traces
        arr = {
            "v": np.zeros(1),
            "psp_m": np.array([m]),
            "psp_s": np.array([s]),
            "eta_r": np.array([r]),
        }
        for _ in range(t - self._t - 1):  # input-free steps of a gap
            model.integrate(arr, _ONE, np.zeros(1), 0.0, model.params)
        model.integrate(arr, _ONE, np.array([float(sum(in_weights))]), 0.0, model.params)
        fired = bool(model.fire(arr, _ONE, model.params)[0])
        if fired:
            model.reset(arr, _ONE, 0.0, model.params)
            self.fires.append(t)
        self._traces = (float(arr["psp_m"][0]), float(arr["psp_s"][0]), float(arr["eta_r"][0]))
        self._t = t
        return fired


class IFNeuron:
    """Plain integrate-and-fire with a HARD reset to 0 (the repo's current style)."""

    def __init__(self, thresh=1.0):
        self.thresh, self.u, self.fires = thresh, 0.0, []

    def step(self, t, in_weights=()):
        self.u += sum(in_weights)
        if self.u >= self.thresh:
            self.fires.append(t)
            self.u = 0.0  # hard reset
            return True
        return False


def run(neuron, T, drive):
    """drive(t) -> tuple of incoming weights at step t. Returns list of fire times."""
    for t in range(1, T + 1):
        neuron.step(t, drive(t))
    return list(neuron.fires)


# ---- D4 Phase B: the vectorized SoA form of this equation, as a kernel plug-in -----------------------
# This module stays the equation OWNER (A1.B4). eps and eta are exponentials, so the sums in potential()
# are exact recursions: psp_m and psp_s hold sum w e^{-(t-ti)/tau}, eta_r holds sum e^{-(t-tf)/tau_r}.
# Each tick: decay the three traces one step, v = rest + psp_m - psp_s - eta0 eta_r (the potential from
# inputs and fires BEFORE this tick, as potential(t) reads ti < t), then add this tick's input to both
# psp traces. A fire adds 1 to eta_r (the soft eta reset); v is recomputed each tick, never reset. The
# input is the kernel current as one weighted input per tick, the zoo adapter's contract.
#: the one-unit index the scalar delegate passes to the plug-in functions
_ONE = slice(0, 1)


def _srm_integrate(arrays, idx, cur, decay, params):
    import numpy as np

    p = dict(params)
    m = arrays["psp_m"][idx].astype(np.float64) * p["dm"]
    s = arrays["psp_s"][idx].astype(np.float64) * p["ds"]
    r = arrays["eta_r"][idx].astype(np.float64) * p["dr"]
    arrays["v"][idx] = (p["rest"] + m - s - p["eta0"] * r).astype(arrays["v"].dtype)
    arrays["psp_m"][idx] = (m + cur).astype(arrays["psp_m"].dtype)
    arrays["psp_s"][idx] = (s + cur).astype(arrays["psp_s"].dtype)
    arrays["eta_r"][idx] = r.astype(arrays["eta_r"].dtype)


def _srm_fire(arrays, idx, params):
    return arrays["v"][idx] >= dict(params)["thresh"]


def _srm_reset(arrays, fired, v_reset, params):
    arrays["eta_r"][fired] += 1.0


def srm_model(tau_m=8.0, tau_s=2.0, tau_r=6.0, eta0=2.0, thresh=1.0, rest=0.0):
    """The SRM kernel plug-in at SRMNeuron's defaults."""
    from snn_data_lake.reservoir.kernel_tick import NeuronModel

    params = (
        ("dm", math.exp(-1.0 / tau_m)),
        ("dr", math.exp(-1.0 / tau_r)),
        ("ds", math.exp(-1.0 / tau_s)),
        ("eta0", float(eta0)),
        ("rest", float(rest)),
        ("thresh", float(thresh)),
    )
    fields = (("psp_m", "<f4"), ("psp_s", "<f4"), ("eta_r", "<f4"))
    return NeuronModel(
        "srm",
        fields,
        params,
        _srm_integrate,
        _srm_fire,
        _srm_reset,
        probe_gain=SRM_PROBE_GAIN,
        probe_start=(("psp_m", SRM_PROBE_PSP),),
    )


#: the behaviour probe's gains for SRM (kernel_tick.NeuronModel): v is recomputed from the traces, so
#: the probe's start v is never read and tick 0 fires none; psp_m starting at 0.5 PROBE_V with current
#: gain 3 fires 4, 5, 4 of 8 units on the three probe ticks (30 and up fire all 8 after tick 0)
SRM_PROBE_GAIN = 3.0
SRM_PROBE_PSP = 0.5


def main():
    srm = SRMNeuron()

    # 1. eps PSP kernel: zero at 0, rises to a peak, decays away
    e = [srm.eps(s) for s in range(0, 30)]
    peak = max(range(len(e)), key=lambda i: e[i])
    assert e[0] == 0.0 and 0 < peak < 20 and e[peak] > e[29], "eps is not a rise-then-decay PSP"

    # 2. eta refractory kernel: most negative right after a spike, decays to 0
    assert srm.eta(0) < srm.eta(5) < srm.eta(50) <= 0.0, "eta is not a decaying reset kernel"

    # 3. strong constant drive: SRM's refractory regulates firing; IF (hard reset) fires more
    def strong(t):
        return (0.6,)  # steady input every step

    srm2, iff = SRMNeuron(), IFNeuron()
    srm_fires = run(srm2, 40, strong)
    if_fires = run(iff, 40, strong)
    # no two consecutive SRM spikes (eta refractoriness), and fewer total than hard-reset IF
    min_gap = min((b - a for a, b in zip(srm_fires, srm_fires[1:])), default=99)
    assert min_gap >= 2, f"SRM fired with no refractory gap (gap={min_gap})"
    assert len(srm_fires) < len(if_fires), "SRM refractory should regulate vs hard-reset IF"

    print("=" * 60)
    print("SRM NEURON (kernels + soft reset) vs hard-reset IF")
    print("=" * 60)
    print(f"eps PSP kernel : peak at s={peak}, decays to {e[29]:+.3f} (temporal PSP)")
    print(f"eta refractory : eta(0)={srm.eta(0):+.2f} -> eta(50)={srm.eta(50):+.2f}")
    print(
        f"strong drive   : SRM {len(srm_fires)} spikes (min gap {min_gap}) vs "
        f"IF {len(if_fires)} spikes (no refractory)"
    )
    print("=" * 60)
    print(
        "self-check OK: eps PSP rises+decays, eta enforces refractoriness (soft reset), "
        "SRM regulates firing where hard-reset IF runs away"
    )


if __name__ == "__main__":
    main()
