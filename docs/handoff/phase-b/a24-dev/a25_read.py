"""A25 read (docs/handoff/phase-b/A25-ALIF-BARS-AND-MATCHED-SCALES.md), ONE read on the fresh dev seed.

Runs ONLY after both reviewers ack A25's folds and the coordinator passes the go. Covers, at the A25.3 literals:
- scaled kinds + SRM: A24.3 bars (i)-(iii), pure pools, 160 percepts (A24.3 as frozen; no re-match);
- ALIF: A1, A2, A3, A3' on pure pools of 1,400 percepts (LIF beside, same length);
- A24.4 mixed red over lif, alif, adex, resonate, srm (160 ticks), ALIF exempt and reported;
- A25.5 relay gate for adex, resonate (izhikevich diagnostic), LIF beside, ALIF reported;
- A25.3b report-only lines.
Usage: python a25_read.py 46392. Writes a25_read_<seed>.json.
"""

import dataclasses
import json
import pathlib
import sys

import numpy as np

from snn_data_lake.growth import neuron_zoo as nz
from snn_data_lake.growth.adex_neuron import adex_model
from snn_data_lake.growth.izhikevich_neuron import izhikevich_model
from snn_data_lake.growth.resonate_and_fire import resonate_model
from snn_data_lake.reservoir import recurrent_pool as rp

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}  # carried_state_campaign.py line 110
LITERALS = {  # A25.3, geometric means of 46390/46391, fixed before the read
    "adex": 87522.70507609844,
    "resonate": 22422.31069673062,
    "izhikevich": 125.81484173776056,
}
MAKERS = {"adex": adex_model, "resonate": resonate_model, "izhikevich": izhikevich_model}
SAFE = ("lif", "alif", "adex", "resonate", "srm")
_real = nz.kernel_models


def install(record=None):
    """kernel_models at the literals; `record` (dict) collects each tick's integrate current per unit."""

    def km(lam):
        out = dict(_real(lam))
        for name, k in LITERALS.items():
            out[name] = MAKERS[name](scale=k)
        if record is not None:
            for name, m in list(out.items()):
                out[name] = dataclasses.replace(m, integrate=_recording(m.integrate, record))
        return out

    nz.kernel_models = km


def _recording(fn, record):
    def integrate(arrays, idx, cur, decay, params):
        record["cur"][idx] = cur
        return fn(arrays, idx, cur, decay, params)

    return integrate


def run(spec, seed, ticks, record=None):
    install(record)
    try:
        pool = rp.make_pool("lsm", TUNED, seed, neuron_models=spec)
        rows, curs = [], []
        for x in rp.cycled_fixture(ticks):
            if record is not None:
                record["cur"] = np.full(pool.n, np.nan)
            rows.append(pool.percept(x))
            if record is not None:
                curs.append(record["cur"].copy())
        return pool, np.stack(rows), (np.stack(curs) if record is not None else None)
    finally:
        nz.kernel_models = _real


def measures(s):
    per_unit = s.mean(axis=0)
    return {
        "rate": float(per_unit.mean()),
        "never": float((per_unit == 0).mean()),
        "over_half": float((per_unit > 0.5).mean()),
        "units": int(s.shape[1]),
    }


def bars(m, lif):
    return {
        "i_band": bool(0.5 * lif["rate"] <= m["rate"] <= 2.0 * lif["rate"]),
        "ii_abs": bool(m["rate"] <= 0.5),
        "iii_never": bool(m["never"] <= lif["never"] + 0.10),
    }


def relay(name, seed):
    """A25.5: record each unit's integrate current in the real run, replay into the same kind reset to
    rest (fresh kernel state, all fields incl. slow variables and refrac) before every tick."""
    rec = {}
    spec = nz.NeuronSpec((name,), "pure")
    install()
    try:
        fresh = rp.make_pool("lsm", TUNED, seed, neuron_models=spec)
        fresh.reset_carriers()
        rest = {f: a.copy() for f, a in fresh._kt.state.arrays.items()}
        model = fresh._kt._models[0]
    finally:
        nz.kernel_models = _real
    _, real, curs = run(spec, seed, 160, rec)
    assert not np.isnan(curs).any()
    idx = np.arange(real.shape[1])
    replay = np.zeros_like(real, dtype=bool)
    decay = float(fresh._kt.decay)
    for t in range(len(curs)):
        a = {f: v.copy() for f, v in rest.items()}
        model.integrate(a, idx, curs[t], decay, model.params)
        replay[t] = np.asarray(model.fire(a, idx, model.params), bool)
    r = real.astype(bool)
    both, either = int((r & replay).sum()), int((r | replay).sum())
    per_unit = [
        (int((r[:, u] & replay[:, u]).sum()) / int((r[:, u] | replay[:, u]).sum()))
        for u in idx
        if (r[:, u] | replay[:, u]).any()
    ]
    return {
        "agreement": None if either == 0 else both / either,
        "status": "NOT READ" if either == 0 else ("RELAY" if both / either >= 0.9 else "not relay"),
        "real_reproduced": None if not r.any() else both / int(r.sum()),
        "replay_in_real": None if not replay.any() else both / int(replay.sum()),
        "per_unit": None
        if not per_unit
        else {
            "min": min(per_unit),
            "median": float(np.median(per_unit)),
            "max": max(per_unit),
            "units": len(per_unit),
        },
    }


def mixed(seed, ticks):
    spec = nz.NeuronSpec(SAFE, "mixed_r")
    pool, s, _ = run(spec, seed, ticks)
    ids, _ = nz.assign_models(spec, pool.w_in, seed)
    return spec.registry_names, ids, s


def main(seed, path=None):
    out = {"seed": seed, "literals": LITERALS, "config": TUNED}
    # scaled kinds + SRM, A24.3 bars, 160 percepts
    lif160 = measures(run(nz.NeuronSpec(("lif",), "pure"), seed, 160)[1])
    out["pure_160"] = {"lif": lif160}
    for name in ("resonate", "adex", "srm", "izhikevich"):
        m = measures(run(nz.NeuronSpec((name,), "pure"), seed, 160)[1])
        m["bars"] = bars(m, lif160)
        out["pure_160"][name] = m
    out["pure_160"]["izhikevich"]["label"] = "opt-in; diagnostic; not parity-certified at f32 (A23)"
    # ALIF A1-A3', 1,400 percepts, LIF beside
    lif1400 = run(nz.NeuronSpec(("lif",), "pure"), seed, 1400)[1]
    alif1400 = run(nz.NeuronSpec(("alif",), "pure"), seed, 1400)[1]
    first, last = alif1400[600:800].mean(), alif1400[1200:1400].mean()
    lm, am = measures(lif1400), measures(alif1400)
    out["alif_1400"] = {
        "A1_fires": bool(alif1400.sum() > 0),
        "A2_silent": bool(am["never"] <= lm["never"] + 0.10),
        "A3_hold": bool(last >= 0.5 * first),
        "A3p_fires_late": bool(alif1400[1200:1400].sum() > 0),
        "alif": am,
        "lif": lm,
        "rate_600_799": float(first),
        "rate_1200_1399": float(last),
        "silent_share_steady_600_1399": float((alif1400[600:].sum(axis=0) == 0).mean()),
    }
    a = out["alif_1400"]
    a["pass"] = a["A1_fires"] and a["A2_silent"] and a["A3_hold"] and a["A3p_fires_late"]
    # A24.4 mixed red, 160 ticks, + report-only blocks
    names, ids, s = mixed(seed, 160)
    red = {n: measures(s[:, ids == i]) for i, n in enumerate(names)}
    L = red["lif"]["rate"]
    for i, n in enumerate(names):
        if n == "lif":
            continue
        if n == "alif":
            red[n]["exempt"] = "A25.2: reported, not banded"
        else:
            red[n]["in_band"] = bool(0.5 * L <= red[n]["rate"] <= 2.0 * L and red[n]["rate"] < 0.5)
        red[n]["blocks_40"] = [float(s[b : b + 40, ids == i].mean()) for b in range(0, 160, 40)]
    red["lif"]["blocks_40"] = [float(s[b : b + 40, ids == 0].mean()) for b in range(0, 160, 40)]
    out["mixed_160"] = red
    names, ids, s = mixed(seed, 1400)
    out["mixed_1400_last200_report"] = {
        n: float(s[1200:1400, ids == i].mean()) for i, n in enumerate(names)
    }
    # A25.5 relay gate
    out["relay"] = {n: relay(n, seed) for n in ("adex", "resonate", "izhikevich", "lif", "alif")}
    for n in ("lif", "alif", "izhikevich"):
        out["relay"][n]["role"] = {"lif": "beside", "alif": "reported", "izhikevich": "diagnostic"}[n]
    path = path or pathlib.Path(__file__).with_name(f"a25_read_{seed}.json")
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(int(sys.argv[1]))
