"""Branch K exact-LP READ (report-only, dev, brain seed 0, no seeds; A+B GO 2026-12-07 05:51Z on tool
88e9e546). Same fixture as tests/branch_k_r2_reread.py. Each system runs in its own child process with a
pre-written wall-clock cap of 3600 s; a capped system reads UNRESOLVED "exact LP did not finish" with its
pivot count, and nothing is reported as decided. Pivots are counted by wrapping the tool's _pivot here
(the tool is not edited). Order: ii.twin RSTDP_D control first; if it is not SEPARABLE_IN_CONE with an
exact witness, margin consistent with 0.5079 and the real read right, xor is NOT read.

Warm start (A+B 07:49Z): each LP starts from HiGHS's float basis, built and checked exactly in
Fractions (verified / primal phase 2 / dual simplex from it, cold two-phase only as a fallback);
the row records which start was taken. Cap unchanged (3600 s per system, wall clock).

Usage: PYTHONPATH=src:tests python tests/branch_k_exact_read.py OUTDIR
"""

import json
import multiprocessing as mp
import os
import sys
import time

CAP_S = 3600
ORDER = [
    ("ii.twin", "RSTDP_D"),
    ("ii.xor", "RSTDP_D"),
    ("ii.xor", "RSTDP_BRAIN"),
    ("ii.twin", "RSTDP_BRAIN"),
]


def child(pid, arm, outdir):
    import numpy as np
    from test_g9_posed_actor import _bind

    import branch_k_exact_lp as tool
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout.posed_problem import canonical_out_w_max
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    prog = os.path.join(outdir, f"{pid}-{arm}.progress")
    count = [0]
    orig = cc._pivot  # exact r1 sec 7.3: the core moved to src; patch it there

    def counted(*a):
        count[0] += 1
        if count[0] % 20 == 0:
            with open(prog, "w") as f:
                f.write(str(count[0]))
        return orig(*a)

    cc._pivot = counted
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
            w_max = canonical_out_w_max(n_lab, learner.seed)
            lr = max(float(n.lr) for n in learner.neurons)
            t0 = time.time()
            r = tool.exact_cone_read(
                w0=w0,
                e_rows=e_rows,
                psp=psp,
                ys=ys,
                signs=cc.cone_signs(arm, ys, n_lab),
                lr=lr,
                w_max=w_max,
                warm=True,  # A+B 07:49Z: start from HiGHS's basis, verified exactly
            )
            row = {
                "pid": pid,
                "arm": arm,
                "kind": r["kind"],
                "seconds": round(time.time() - t0, 1),
                "pivots": count[0],
                "T": r["T"],
                "w_max": w_max,
                "why": r.get("why"),
                "step1": r.get("step1"),
                "start1": r.get("start1"),
                "start_band": r.get("start_band"),
                "band": r.get("band"),
                "m_cone": None if "m_cone" not in r else float(r["m_cone"]),
                "m_cone_exact": None if "m_cone" not in r else str(r["m_cone"]),
                "m_band": None if "m_band" not in r else float(r["m_band"]),
                "m_band_exact": None if "m_band" not in r else str(r["m_band"]),
                "max_abs_w": None if "max_abs_w" not in r else float(r["max_abs_w"]),
                "support": r.get("support"),
            }
            if "farkas" in r or "farkas_band" in r:
                y = r.get("farkas", r.get("farkas_band"))
                row["certificate_nonzero"] = {i: str(v) for i, v in enumerate(y) if v}
            if r["kind"] == "WITNESS_IN_BAND":
                probe = cc._detached_copy(learner)
                for k, n in enumerate(probe.neurons):
                    n.w = [float(v) for v in r["weights"][k]]
                reads = [probe._argmax_label(c) for c in codes]
                row["real_read_right"] = reads == ys
                row["kind_after_real_read"] = (
                    "SEPARABLE_IN_CONE" if reads == ys else "UNRESOLVED (real read failed)"
                )
            with open(os.path.join(outdir, f"{pid}-{arm}.json"), "w") as f:
                json.dump(row, f, indent=1)
        finally:
            b.close()


def run(pid, arm, outdir):
    p = mp.get_context("fork").Process(target=child, args=(pid, arm, outdir))
    t0 = time.time()
    p.start()
    p.join(CAP_S)
    out = os.path.join(outdir, f"{pid}-{arm}.json")
    if p.is_alive():
        p.terminate()
        p.join()
        prog = os.path.join(outdir, f"{pid}-{arm}.progress")
        piv = open(prog).read() if os.path.exists(prog) else "0"
        row = {
            "pid": pid,
            "arm": arm,
            "kind": "UNRESOLVED",
            "why": "exact LP did not finish",
            "pivots_at_cap": piv,
            "seconds": CAP_S,
        }
        with open(out, "w") as f:
            json.dump(row, f, indent=1)
        return row
    if not os.path.exists(out):
        return {
            "pid": pid,
            "arm": arm,
            "kind": "CRASH",
            "exitcode": p.exitcode,
            "seconds": round(time.time() - t0, 1),
        }
    return json.load(open(out))


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    rows = []
    for pid, arm in ORDER:
        row = run(pid, arm, outdir)
        rows.append(row)
        print(json.dumps({k: v for k, v in row.items() if k != "certificate_nonzero"}), flush=True)
        if (pid, arm) == ("ii.twin", "RSTDP_D"):
            ok = (
                row.get("kind_after_real_read") == "SEPARABLE_IN_CONE"
                and row.get("m_band") is not None
                and abs(row["m_band"] - 0.5079315743755459) <= 1e-6
            )
            if not ok:
                print("CONTROL DISAGREES: xor not read", flush=True)
                break
    with open(os.path.join(outdir, "rows.json"), "w") as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
