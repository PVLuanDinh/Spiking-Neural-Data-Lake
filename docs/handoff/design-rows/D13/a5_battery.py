"""A5 (D-381): the M = T no-difference battery fed through D3's seq_design.py (sha asserted at run
time).

Per-seed two-arm values LB(M) - UB(T) come from rate_knee's synthetic world (A4.1 geometry: 11
constant-THR
levels at 0.0137, M and T in different brackets, seed SD 3.2 pp shared, 1.16 pp per point). Seeds
are iid in
that world, so each shape's values are drawn once into a pool and campaigns read consecutive blocks
of it.
The rule is seq_design's: looks(n_cap), boundaries(ns, alpha_f = 0.025), t -> z, non-binding
futility.
Reported: false-acceptance (efficacy) and crossing-ignoring-futility rates vs 0.05 (and vs alpha_f).
Writes a5_battery.json beside this file.
"""

import json
import math
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rate_knee as rk  # noqa: E402

N_CAPS = (4, 8, 16, 32, 64)
DELTA = 5.0  # pp: D3 A9's fixed E2 engine floor (0.05 accuracy)
UCF = 1.73  # D3 B1(b)1: 80 % upper-confidence factor on a 4-seed pilot SD
POOL = 130_000
MAX_CAMPAIGNS = 4000


def main():
    t0 = time.time()
    sd = rk.load_seq_design()
    rng = np.random.default_rng(20261106)
    out = {
        "seq_design_sha12": rk.SEQ_DESIGN_SHA12,
        "delta_pp": DELTA,
        "alpha_f": 0.025,
        "shapes": {},
    }
    for shape in rk.SHAPES:
        pool = [rk.synth_two_arm(shape, 0.0, rng) for _ in range(POOL)]
        vals = np.array([v for v in pool if v is not None])
        sigma_plan = float(np.std(vals, ddof=1) * UCF)
        res = {
            "refused_seed_frac": 1 - len(vals) / POOL,
            "mean_value": float(vals.mean()),
            "sd_value": float(np.std(vals, ddof=1)),
            "sigma_plan": sigma_plan,
            "caps": {},
        }
        for n_cap in N_CAPS:
            k = min(MAX_CAMPAIGNS, POOL // n_cap)
            eff = cross = 0
            for c in range(k):
                e, x = rk.seq_accepts(
                    sd, pool[c * n_cap : (c + 1) * n_cap], n_cap, delta=DELTA, sigma_plan=sigma_plan
                )
                eff, cross = eff + e, cross + x
            mcse = math.sqrt(0.05 * 0.95 / k)
            res["caps"][n_cap] = {
                "campaigns": k,
                "looks": sd.looks(n_cap),
                "false_accept": eff / k,
                "crossed_ignoring_futility": cross / k,
                "mcse_at_05": mcse,
                "above_05": eff / k > 0.05,
            }
            print(shape, n_cap, res["caps"][n_cap], flush=True)
        out["shapes"][shape] = res
    worst = max(c["false_accept"] for s in out["shapes"].values() for c in s["caps"].values())
    out["worst_false_accept"] = worst
    out["verdict"] = "HAND-OFF OK (<= 0.05)" if worst <= 0.05 else "HAND-OFF WITHHELD (> 0.05)"
    out["wall_s"] = time.time() - t0
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "a5_battery.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1)
    print(out["verdict"], "worst", worst, "wall", round(out["wall_s"]), "s")


if __name__ == "__main__":
    main()
