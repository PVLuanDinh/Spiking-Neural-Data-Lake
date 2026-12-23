"""xor RSTDP_D CAPACITY_IN_CONE: owed lines before it is quoted (A+B 08:03Z), report-only, seed 0.
(A) sensitivity: re-decide the exact cone question with EVERY psp entry nudged one ulp up, one ulp
down, and with 4 seeded random +/-1 ulp sign patterns; report the exact m_cone sign each time.
(B) the Farkas support: each nonzero multiplier's row named as (item, taught label, competitor
label), with the item's text, so a reader sees whether they are the paired opposite-label items.
Tool tests/branch_k_exact_lp.py at 19075922 (warm start), unchanged.

Usage: PYTHONPATH=src:tests python tests/branch_k_xor_sensitivity.py OUT.json
"""

import json
import random
import sys


def main(out):
    import branch_k_exact_lp as tool
    import numpy as np
    from test_g9_posed_actor import _bind

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout.posed_problem import canonical_out_w_max
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    pid, arm = "ii.xor", "RSTDP_D"
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        try:
            _bind(b, problem_id=pid, origin="constructed", arm=arm)
            a = b._g9_actors[pid]
            learner = a.reader.learner
            eps = list(next(iter(PROBLEMS[pid].teach_epochs(0, 1))))
            keys = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])["keys"]
            codes = [list(c) for c in keys]
            ys = [learner.responses.index(ep[-1].label) for ep in eps]
            n_lab = len(learner.neurons)
            psp = np.array([[learner._psp(learner.t_post - t) for t in c] for c in codes])
            e_rows = [cc._eligibility_rows(learner, k, codes) for k in range(n_lab)]
            w0 = np.array([list(n.w) for n in learner.neurons])
            kw = dict(
                w0=w0,
                e_rows=e_rows,
                ys=ys,
                signs=cc.cone_signs(arm, ys, n_lab),
                lr=max(float(n.lr) for n in learner.neurons),
                w_max=canonical_out_w_max(n_lab, learner.seed),
                warm=True,
            )

            def decide(p):
                r = tool.exact_cone_read(psp=p, **kw)
                m = r.get("m_cone")
                return r, {
                    "kind": r["kind"],
                    "m_cone": None if m is None else float(m),
                    "m_cone_sign": None if m is None else (m > 0) - (m < 0),
                    "start1": r.get("start1"),
                }

            base_r, base = decide(psp)
            rows = {"base": base}
            rows["all_up"] = decide(np.nextafter(psp, np.inf))[1]
            rows["all_down"] = decide(np.nextafter(psp, -np.inf))[1]
            for s in range(4):
                rng = random.Random(s)
                sign = np.array([[rng.choice((-1, 1)) for _ in r] for r in psp])
                rows[f"random_{s}"] = decide(np.nextafter(psp, sign * np.inf))[1]
            support = []
            if "farkas" in base_r:
                comp = [[k for k in range(n_lab) if k != y] for y in ys]
                for idx, v in enumerate(base_r["farkas"][:-1]):
                    if v:
                        x, j = divmod(idx, n_lab - 1)
                        support.append(
                            {
                                "row": idx,
                                "item": x,
                                "text": " | ".join(t.text for t in eps[x]),
                                "taught": learner.responses[ys[x]],
                                "competitor": learner.responses[comp[x][j]],
                                "multiplier": str(v),
                            }
                        )
            doc = {
                "items": [
                    {"item": x, "taught": learner.responses[y], "code": codes[x]}
                    for x, y in enumerate(ys)
                ],
                "decisions": rows,
                "support": support,
            }
        finally:
            b.close()
    with open(out, "w") as f:
        json.dump(doc, f, indent=1, sort_keys=True, default=str)
    print(json.dumps(doc["decisions"]), json.dumps(support, default=str)[:3000])


if __name__ == "__main__":
    main(sys.argv[1])
