"""
Izhikevich neuron — an additive richer spiking-neuron option for the arm/reflex path.

PROMOTED from research/ into the product (v0.90, additive). Every neuron in the product is LIF:
integrate, fire, reset — one regime, no bursting or spike-frequency adaptation. Izhikevich's model
(2003) reproduces the full zoo of cortical firing patterns — regular-spiking, intrinsically-bursting,
chattering, fast-spiking — from two variables (membrane v, recovery u) and four parameters (a,b,c,d)
at ~13 flops/step. It is available here as an ALTERNATIVE neuron the arm loop can use where bursting or
adaptation helps; the safety-critical reflex keeps its LIF as the DEFAULT (reflex.py is untouched).
Refs: Izhikevich, "Simple model of spiking neurons", IEEE Trans. Neural Networks 14 (2003); "Which
model to use for cortical spiking neurons?" (2004).

  python -m snn_data_lake.growth.izhikevich_neuron        # (also run by run_selfchecks.py)
"""


def simulate(a, b, c, d, current=10.0, T=300.0, dt=0.1):
    """Integrate the Izhikevich model; return the list of spike times (ms).

    D4 A1.B4 / A23: the arithmetic is the SoA plug-in's (one definition), on one float64 unit in its
    rest-shifted coordinates. The plug-in resets in the step that crosses 30 mV; this function keeps
    its own convention of reporting that spike at the top of the NEXT step, k * dt."""
    import numpy as np

    params = (("a", a), ("b", b), ("c", c), ("d", d), ("dt", dt), ("scale", 1.0))
    arr = {"v": np.zeros(1), "u": np.zeros(1)}  # rest: v = -65, u = b * -65
    n, cur, spikes = int(T / dt), np.array([float(current)]), []
    for k in range(n):
        _izh_integrate(arr, _ONE, cur, 0.0, params)
        if bool(_izh_fire(arr, _ONE, params)[0]):
            _izh_reset(arr, _ONE, 0.0, params)
            if k + 1 < n:  # reported at the top of step k + 1, as before
                spikes.append((k + 1) * dt)
    return spikes


def _isi_cv(spikes):
    """Coefficient of variation of inter-spike intervals; high = bursty, low = regular."""
    if len(spikes) < 3:
        return 0.0
    isi = [b - a for a, b in zip(spikes, spikes[1:])]
    m = sum(isi) / len(isi)
    var = sum((x - m) ** 2 for x in isi) / len(isi)
    return (var**0.5) / m if m else 0.0


# canonical Izhikevich parameter sets (a, b, c, d)
REGIMES = {
    "regular-spiking": (0.02, 0.2, -65.0, 8.0),
    "intrinsically-bursting": (0.02, 0.2, -55.0, 4.0),
    "chattering": (0.02, 0.2, -50.0, 2.0),
    "fast-spiking": (0.10, 0.2, -65.0, 2.0),
}


# ---- D4 Phase B: the vectorized SoA form of this equation, as a kernel plug-in -----------------------
# This module stays the equation OWNER (A1.B4). Kernel coordinates are SHIFTED to the adapter's rest:
# v = V + 65 and u = U + 65 b, so a KernelState's zeroed fields are reset_state(). One Euler step of dt
# per tick (the zoo adapter's dt 0.5). Kernel order: integrate, fire on V >= 30, reset in the SAME tick;
# simulate() and the adapter report that spike one tick later, at the top of the next step, with the
# identical state trajectory (R4 compares with that one-tick shift). GUARDED (opt-in kind): a state
# that leaves the finite range or |V| > 1e6 after the step returns to rest, as the adapter does.
#: the one-unit index the scalar delegate passes to the plug-in functions
_ONE = slice(0, 1)


def _izh_integrate(arrays, idx, cur, decay, params):
    import numpy as np

    p = dict(params)
    v = arrays["v"][idx].astype(np.float64) - 65.0
    u = arrays["u"][idx].astype(np.float64) - 65.0 * p["b"]
    with np.errstate(over="ignore", invalid="ignore"):
        v = v + p["dt"] * (0.04 * v * v + 5.0 * v + 140.0 - u + cur * p["scale"])
        u = u + p["dt"] * (p["a"] * (p["b"] * v - u))
        bad = ~(np.isfinite(v) & np.isfinite(u)) | (np.abs(v) > 1.0e6)
    v[bad], u[bad] = -65.0, -65.0 * p["b"]
    arrays["v"][idx] = (v + 65.0).astype(arrays["v"].dtype)
    arrays["u"][idx] = (u + 65.0 * p["b"]).astype(arrays["u"].dtype)


def _izh_fire(arrays, idx, params):
    return arrays["v"][idx] >= 95.0  # V >= 30 mV


def _izh_reset(arrays, fired, v_reset, params):
    p = dict(params)
    arrays["v"][fired] = p["c"] + 65.0
    arrays["u"][fired] += p["d"]


def izhikevich_model(regime="regular-spiking", dt=0.5, scale=55.0):
    """The Izhikevich kernel plug-in at one of REGIMES (the zoo adapter's defaults)."""
    from snn_data_lake.reservoir.kernel_tick import NeuronModel

    a, b, c, d = REGIMES[regime]
    params = tuple(
        (k, float(x))
        for k, x in (("a", a), ("b", b), ("c", c), ("d", d), ("dt", dt), ("scale", scale))
    )
    return NeuronModel(
        "izhikevich",
        (("u", "<f4"),),
        params,
        _izh_integrate,
        _izh_fire,
        _izh_reset,
        probe_gain=IZH_PROBE_DRIVE / float(scale),
    )


#: the behaviour probe's current gain for Izhikevich (kernel_tick.NeuronModel): 3 fires 3, 6, 4 of 8 units
#: on the three probe ticks (1 leaves tick 0 blind; 30 and up fire all 8 every tick)
IZH_PROBE_DRIVE = 165.0  # gain 3 at the zoo's scale 55, held in native units (scale-free probe)


def main():
    out = {name: simulate(*p) for name, p in REGIMES.items()}
    counts = {name: len(s) for name, s in out.items()}
    cvs = {name: _isi_cv(s) for name, s in out.items()}

    print("=" * 62)
    print("IZHIKEVICH NEURON — additive richer neuron option (arm/reflex path)")
    print("=" * 62)
    print(f"{'regime':<24}{'spikes/300ms':>13}{'ISI CV':>10}")
    for name in REGIMES:
        print(f"{name:<24}{counts[name]:>13}{cvs[name]:>10.2f}")
    print("=" * 62)

    # ---- self-check: deterministic asserts ----
    assert all(n >= 3 for n in counts.values()), f"every regime must fire under drive ({counts})"
    assert counts["fast-spiking"] > counts["regular-spiking"], (
        f"fast-spiking must fire faster than regular-spiking ({counts['fast-spiking']} vs {counts['regular-spiking']})"
    )
    assert cvs["chattering"] > cvs["regular-spiking"], (
        f"chattering must burst (higher ISI variability) than regular-spiking ({cvs['chattering']:.2f} vs {cvs['regular-spiking']:.2f})"
    )
    assert cvs["intrinsically-bursting"] > cvs["regular-spiking"], (
        "intrinsically-bursting must show burst structure vs regular-spiking"
    )
    assert simulate(*REGIMES["chattering"]) == simulate(*REGIMES["chattering"]), "deterministic"
    print(
        f"self-check OK: 4 distinct regimes; FS {counts['fast-spiking']} > RS {counts['regular-spiking']} spikes; "
        f"bursting CV CH {cvs['chattering']:.2f} > RS {cvs['regular-spiking']:.2f}; additive; deterministic"
    )


if __name__ == "__main__":
    main()
