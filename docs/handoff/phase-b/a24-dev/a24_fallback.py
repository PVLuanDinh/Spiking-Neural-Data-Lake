"""A24.3 fallback (the single named one): rate-match a failing kind's input scale so its pure-pool mean
rate equals LIF's on the same pool and drive, by 6 rounds of 64-way sectioning on the scale (first grid
point whose rate reaches LIF's). Run on 46390 and 46391; the two scales must agree within 10%.
Then A24.4's mixed red at the matched scales. ALIF has no input scale: the fallback cannot reach it.
Writes a24_fallback.json beside this file.
"""

import json
import pathlib

import numpy as np

from snn_data_lake.growth import neuron_zoo as nz
from snn_data_lake.growth.adex_neuron import adex_model
from snn_data_lake.growth.izhikevich_neuron import izhikevich_model
from snn_data_lake.growth.resonate_and_fire import resonate_model

import a24_dev_check as dev

MAKERS = {"adex": adex_model, "resonate": resonate_model, "izhikevich": izhikevich_model}
_real = nz.kernel_models


def with_scales(over):
    def km(lam):
        out = dict(_real(lam))
        for name, k in over.items():
            out[name] = MAKERS[name](scale=k)
        return out

    nz.kernel_models = km


def rate(name, k, seed):
    with_scales({name: k})
    try:
        return dev.measures(dev.run(nz.NeuronSpec((name,), "pure"), seed)[1])["rate"]
    finally:
        nz.kernel_models = _real


def match(name, seed, target):
    lo, hi = 0.0, nz.derived_scales(0.9)[name]
    while rate(name, hi, seed) < target:
        lo, hi = hi, hi * 2.0
    for _ in range(6):
        grid = np.linspace(lo, hi, 65)
        r = np.array([rate(name, k, seed) if k > 0 else 0.0 for k in grid])
        j = int(np.argmax(r >= target))
        lo, hi = grid[j - 1], grid[j]
    return float(hi)


def pure_at(name, k, seed):
    with_scales({name: k})
    try:
        return dev.measures(dev.run(nz.NeuronSpec((name,), "pure"), seed)[1])
    finally:
        nz.kernel_models = _real


def main():
    out = {"rule": "rate-matched to LIF's pure-pool mean rate; first grid point reaching it"}
    for seed in (46390, 46391):
        lif = dev.measures(dev.run(nz.NeuronSpec(("lif",), "pure"), seed)[1])
        row = {"lif": lif}
        for name in ("resonate", "adex", "izhikevich"):
            k = match(name, seed, lif["rate"])
            m = pure_at(name, k, seed)
            m["scale"] = k
            m["bars"] = dev.bars(m, lif)
            row[name] = m
        row["alif"] = dev.measures(dev.run(nz.NeuronSpec(("alif",), "pure"), seed)[1])
        row["alif"]["bars"] = dev.bars(row["alif"], lif)
        out[str(seed)] = row
    out["agreement"] = {
        n: {
            "46390": out["46390"][n]["scale"],
            "46391": out["46391"][n]["scale"],
            "rel_diff": abs(out["46390"][n]["scale"] - out["46391"][n]["scale"])
            / min(out["46390"][n]["scale"], out["46391"][n]["scale"]),
        }
        for n in ("resonate", "adex", "izhikevich")
    }
    for n, a in out["agreement"].items():
        a["within_10pct"] = bool(a["rel_diff"] <= 0.10)
    # A24.4 at the matched scales (46390's), SAFE ports only
    with_scales({n: out["46390"][n]["scale"] for n in ("resonate", "adex")})
    try:
        spec = nz.NeuronSpec(dev.SAFE, "mixed_r")
        pool, s = dev.run(spec, 46390)
        ids, _ = nz.assign_models(spec, pool.w_in, 46390)
    finally:
        nz.kernel_models = _real
    names = spec.registry_names
    mixed = {names[i]: dev.measures(s[:, ids == i]) for i in range(len(names))}
    for n in names[1:]:
        m, L = mixed[n], mixed["lif"]["rate"]
        m["in_band"] = bool(0.5 * L <= m["rate"] <= 2.0 * L and m["rate"] < 0.5)
    out["mixed_r_safe_at_matched"] = mixed
    pathlib.Path(__file__).with_name("a24_fallback.json").write_text(
        json.dumps(out, indent=1, sort_keys=True) + "\n"
    )
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
