"""RIW r2 sample-size simulation (r1 s6 rule, r2 REF = IDENTITY): pilot SDs only, 20,000 draws, numpy seed 52100.

n0 = smallest n in {6, 8, ..., 30} at which, with per-contrast SD = the max over the PAIRED cells (64_2048, 700_2048),
both P (effect DELTA_POOL + 0.02 against the bar DELTA_POOL) and A (effect DELTA_ATTR against 0) reach power 0.8 at
alpha 0.05 / 3 / 5 per look (looks n0, 1.5 n0, ..., 3 n0), and a planted null (effect exactly at the bar) keeps the
false-positive rate <= 0.05. No n qualifies -> n0 = None (s6 UNREACHABLE branch: no confirmatory campaign; owner decides).
Reads out_pilot/*.json (RS per seed, arm, cell); means are used only as differences' SDs, never as a decision.
"""

import glob
import json
import statistics as st

import numpy as np
from scipy import stats

DELTA_POOL, DELTA_ATTR, DRAWS, SEED = 0.02, 0.02, 20_000, 52100
PAIRED = ("64_2048", "700_2048")
REF = {"64_2048": "IDENTITY", "700_2048": "IDENTITY", "64_256": "IDENTITY", "700_256": "INPUT-ONLY"}


def load():
    r = {}
    for f in glob.glob("out_r2p/*.json"):
        d = json.load(open(f))
        cell = d["cell"] if isinstance(d["cell"], str) else f"{d['cell'][0]}_{d['cell'][1]}"
        r.setdefault((d["arm"], cell), {})[d["seed"]] = d["rs"]
    return r


def sd_of(r, a, b, cell):
    ref_cell = cell if b != "INPUT-ONLY" else cell.split("_")[0] + "_256"
    x, y = r[(a, cell)], r[(b, ref_cell)]
    return st.stdev([x[s] - y[s] for s in sorted(set(x) & set(y))])


def power(n0, sd, effect, bar, rng):
    looks = [int(round(n0 * k)) for k in (1, 1.5, 2, 2.5, 3)]
    alpha = 0.05 / 3 / len(looks)
    x = rng.normal(effect, sd, size=(DRAWS, looks[-1]))
    hit = np.zeros(DRAWS, bool)
    for n in looks:
        xs = x[:, :n]
        lb = xs.mean(1) - stats.t.ppf(1 - alpha, n - 1) * xs.std(1, ddof=1) / np.sqrt(n)
        hit |= lb > bar
    return float(hit.mean()), looks


def main():
    r = load()
    sds = {c: {"P": sd_of(r, "POOL", REF[c], c), "A": sd_of(r, "POOL", "POOL-FF", c)} for c in REF}
    sp = max(sds[c]["P"] for c in PAIRED)
    sa = max(sds[c]["A"] for c in PAIRED)
    rng = np.random.default_rng(SEED)
    out = {"sd_per_cell": sds, "sd_P": sp, "sd_A": sa, "grid": {}, "n0": None}
    for n0 in range(6, 31, 2):
        pp, looks = power(n0, sp, DELTA_POOL + 0.02, DELTA_POOL, rng)
        pa, _ = power(n0, sa, DELTA_ATTR, 0.0, rng)
        fp, _ = power(n0, sp, DELTA_POOL, DELTA_POOL, rng)  # planted null at the bar
        out["grid"][n0] = {"power_P": pp, "power_A": pa, "null_fp": fp, "looks": looks}
        if pp >= 0.8 and pa >= 0.8 and fp <= 0.05:
            out["n0"] = n0
            break
    json.dump(out, open("sim_riw.json", "w"), indent=1)
    print(json.dumps({"n0": out["n0"], "sd_P": sp, "sd_A": sa}))


if __name__ == "__main__":
    main()
