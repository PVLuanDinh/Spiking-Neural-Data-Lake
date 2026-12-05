"""A24.3 dev check and A24.4 mixed red (docs/handoff/phase-b/A24-RHEOBASE-READING.md), bars written first.

Pure pool per kind on TUNED (lambda 0.9), make_pool("lsm", TUNED, SEED), 160 cycled fixture percepts
(T_in 1, so one tick each), no added drive. Then mixed_r over the SAFE kernel ports on the same pool.
Writes a24_dev_<seed>.json beside this file. Usage: python a24_dev_check.py [seed]  (default 46390).
"""

import json
import pathlib
import sys

import numpy as np

from snn_data_lake.growth import neuron_zoo as nz
from snn_data_lake.reservoir import recurrent_pool as rp

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
PERCEPTS = 160
KINDS = ("lif", "resonate", "alif", "adex", "srm", "izhikevich")  # resonate first (A24.3 order)
SAFE = ("lif", "alif", "adex", "resonate", "srm")  # kernel ports in SAFE_KINDS; izhikevich is opt-in


def run(spec, seed):
    pool = rp.make_pool("lsm", TUNED, seed, neuron_models=spec)
    s = np.stack([pool.percept(x) for x in rp.cycled_fixture(PERCEPTS)])  # ticks x units, 0/1
    return pool, s


def measures(s):
    per_unit = s.mean(axis=0)
    return {
        "rate": float(per_unit.mean()),
        "never": float((per_unit == 0).mean()),
        "over_half": float((per_unit > 0.5).mean()),
        "units": int(s.shape[1]),
    }


def bars(m, lif):
    lo, hi = 0.5 * lif["rate"], 2.0 * lif["rate"]
    return {
        "i_band": bool(lo <= m["rate"] <= hi),
        "ii_abs": bool(m["rate"] <= 0.5),
        "iii_never": bool(m["never"] <= lif["never"] + 0.10),
    }


def impulse_scale(name, lam):
    """Least single-tick native current firing within the horizon, / LIF's (thr 1.0). Diagnostic."""
    model = nz.kernel_models(lam)[name]
    native = model  # the plug-in at its derived scale: undo the scale to get native current
    k = nz.derived_scales(lam).get(name, 1.0)

    def fires(c):
        n = len(c)
        a = {"v": np.zeros(n, np.float32), "thr": np.ones(n, np.float32)}
        for f, dt in native.fields:
            a[f] = np.zeros(n, dt)
        idx, hit = np.arange(n), np.zeros(n, bool)
        dec = nz.kernel_decay(lam)
        for t in range(nz.RHEOBASE_HORIZON):
            cur = c if t == 0 else np.zeros(n)
            native.integrate(a, idx, cur, dec, native.params)
            f = np.asarray(native.fire(a, idx, native.params), bool)
            hit |= f
            native.reset(a, idx[f], 0.0, native.params)
        return hit

    lo, hi = 0.0, 1.0
    while not fires(np.array([hi]))[0]:
        lo, hi = hi, hi * 2.0
        if hi > 1e9:
            return None
    for _ in range(6):
        g = np.linspace(lo, hi, 65)
        j = int(np.argmax(fires(g)))
        lo, hi = g[j - 1], g[j]
    return float(hi) * k  # kernel current at scale k -> native current = current * k


def main(seed):
    lam = TUNED["lambda"]
    out = {"seed": seed, "percepts": PERCEPTS, "config": TUNED, "pure": {}, "scales": {}}
    for name in KINDS:
        _, s = run(nz.NeuronSpec((name,), "pure"), seed)
        out["pure"][name] = measures(s)
    lif = out["pure"]["lif"]
    for name in KINDS[1:]:
        out["pure"][name]["bars"] = bars(out["pure"][name], lif)
    out["pure"]["izhikevich"]["label"] = "opt-in; not parity-certified in free run at f32 (A23)"
    ds = nz.derived_scales(lam)
    for name in ("adex", "resonate", "izhikevich"):
        out["scales"][name] = {
            "derived": ds[name],
            "zoo": nz.ZOO_SCALES[name],
            "literal": nz.LITERAL_SCALES[name],
            "impulse_matched": impulse_scale(name, lam),
        }
    out["lif_rheobase"] = nz.lif_rheobase(lam)
    # A24.4: mixed_r over the SAFE ports, same pool/seed/encoder/drive
    spec = nz.NeuronSpec(SAFE, "mixed_r")
    pool, s = run(spec, seed)
    ids, _ = nz.assign_models(spec, pool.w_in, seed)
    names = spec.registry_names
    mixed = {names[i]: measures(s[:, ids == i]) for i in range(len(names))}
    lif_m = mixed["lif"]
    for name in names[1:]:
        m = mixed[name]
        m["in_band"] = bool(0.5 * lif_m["rate"] <= m["rate"] <= 2.0 * lif_m["rate"] and m["rate"] < 0.5)
    out["mixed_r_safe"] = mixed
    path = pathlib.Path(__file__).with_name(f"a24_dev_{seed}.json")
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 46390)
