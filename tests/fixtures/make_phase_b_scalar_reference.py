"""D4 A23.2: record the UNTOUCHED scalar owners' outputs on A23.3's registered drives, before
any delegation.

  PYTHONPATH=src python tests/fixtures/make_phase_b_scalar_reference.py
  # writes phase_b_scalar_reference.json

Never re-run after delegation (A23.2: a regeneration is a new dated amendment). The test side reads
the JSON and checks this script's sha256-12 against the one recorded in it.
"""

import hashlib
import json
import math
import pathlib
import subprocess

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "phase_b_scalar_reference.json"
STEPS = 2000
ONE_STEP_N = 50  # A23.4 (a): the first 50 steps of the 1.2x drive

#: A23.3, chosen 2026-12-05 before any data: native rheobase (least constant current firing within
#: 1000 steps from rest) and the constant drives 0.9 / 1.02 / 1.2 / 2 / 4 x rheobase, 4 sig. figures
RHEOBASE = {
    "alif": 0.09516,
    "adex": 234.8,
    "resonate": 9.440,
    "srm": 0.1675,
    "izhikevich": 3.452,
}
CONSTANT = {
    "alif": (0.08565, 0.09707, 0.1142, 0.1903, 0.3807),
    "adex": (211.4, 239.5, 281.8, 469.7, 939.3),
    "resonate": (8.496, 9.628, 11.33, 18.88, 37.76),
    "srm": (0.1508, 0.1709, 0.201, 0.3351, 0.6701),
    "izhikevich": (3.107, 3.521, 4.142, 6.904, 13.81),
}
LABELS = ("x0.9", "x1.02", "x1.2", "x2", "x4")
VARYING_SEED = 20261205
SINE_HZ = (5, 10, 15)


def drives():
    """owner -> {label: list of STEPS floats}; one generator, owners in RHEOBASE's order (A23.3)."""
    rng = np.random.default_rng(VARYING_SEED)
    out = {}
    for name, rh in RHEOBASE.items():
        d = {lab: [c] * STEPS for lab, c in zip(LABELS, CONSTANT[name], strict=True)}
        d["varying"] = (rng.random(STEPS) * 3.0 * rh).tolist()
        if name == "resonate":
            for f in SINE_HZ:
                d[f"sine{f}"] = [
                    2.0 * rh * math.sin(2.0 * math.pi * f * t * 0.001) for t in range(STEPS)
                ]
        out[name] = d
    return out


class _Srm:
    """SRMNeuron stepped as the zoo adapter does (t = 1, 2, ...; one weighted input per step). Its
    state for A23.4 (a) is the three sums the SoA port carries, from the scalar's own history."""

    def __init__(self):
        from snn_data_lake.growth.srm_neuron import SRMNeuron

        self.raw, self.t = SRMNeuron(), 0

    def step(self, c):
        self.t += 1
        return 1 if self.raw.step(self.t, (float(c),)) else 0

    def state(self):
        r, t = self.raw, self.t
        m = sum(w * math.exp(-(t - ti) / r.tau_m) for ti, w in r.inputs if ti <= t)
        s = sum(w * math.exp(-(t - ti) / r.tau_s) for ti, w in r.inputs if ti <= t)
        e = sum(math.exp(-(t - tf) / r.tau_r) for tf in r.fires if tf <= t)
        return (m, s, e)


def owners():
    """owner -> (factory of a fresh stepper with .step(c) -> 0/1, state(obj) -> tuple of floats)."""
    from snn_data_lake.growth.adex_neuron import AdEx
    from snn_data_lake.growth.alif_neuron import ALIFNeuron
    from snn_data_lake.growth.neuron_zoo import _IzhikevichCell
    from snn_data_lake.growth.resonate_and_fire import ResonateFire

    def alif():
        return ALIFNeuron(
            tau_m=10.0,
            tau_a=200.0,
            v_threshold=1.0,
            beta=1.5,
            v_reset=0.0,
            v_rest=0.0,
            refractory=0,
        )

    return {
        "alif": (alif, lambda o: (o.v, o.a)),
        "adex": (AdEx, lambda o: (o.V, o.w)),
        "resonate": (lambda: ResonateFire(10.0), lambda o: (o.x, o.y)),
        "srm": (_Srm, lambda o: o.state()),
        "izhikevich": (lambda: _IzhikevichCell(scale=1.0), lambda o: (o.v, o.u)),
    }


def _izh_simulate_agrees(c):
    """A23.2: Izhikevich's constant drives are simulate()'s; the stepper gives the same steps."""
    from snn_data_lake.growth.izhikevich_neuron import REGIMES, simulate

    times = simulate(*REGIMES["regular-spiking"], current=c, T=STEPS * 0.5, dt=0.5)
    return [int(round(t / 0.5)) for t in times]


def record():
    ds, own = drives(), owners()
    out = {}
    for name, (make, state) in own.items():
        entry = {"rheobase": RHEOBASE[name], "drives": {}, "one_step": []}
        for lab, drive in ds[name].items():
            o = make()
            spikes = [t for t, c in enumerate(drive) if o.step(c)]
            if name == "izhikevich" and lab != "varying":
                assert spikes == _izh_simulate_agrees(drive[0]), lab
            entry["drives"][lab] = {"spikes": spikes, "final": [float(x).hex() for x in state(o)]}
        o, drive = make(), ds[name]["x1.2"]
        for t in range(ONE_STEP_N):
            before = [float(x).hex() for x in state(o)]
            o.step(drive[t])
            entry["one_step"].append([before, [float(x).hex() for x in state(o)], drive[t]])
        out[name] = entry
    return out


def main():
    sha = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()[:12]
    base = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=HERE, check=True
    ).stdout.strip()
    doc = {
        "schema": "d4.a23.scalar_reference.v1",
        "generator_sha12": sha,
        "recorded_on_commit": base,
        "steps": STEPS,
        "owners": record(),
    }
    OUT.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"wrote {OUT.name}: generator {sha}, base {base[:8]}")


if __name__ == "__main__":
    main()
