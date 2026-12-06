"""First-differing-decision trace for a growth fixture across platforms (A+B 2026-12-06 09:32Z).

Records, in call order, every growth DECISION the percept grower makes with the float terms behind
it and its margin:
- `stop`: NGSNN._stop_reached (train RMSE vs eps bar): outcome, rmse, bar, margin = rmse - bar;
- `pool`: candidate_lifecycle.draw_and_score per scale batch: the passing set, and the closest
  consistency comparison (min over candidates of |min_q C_pq - thresh|);
- `block`: candidate_lifecycle.select_block: kept indices, and the top-k boundary gap (rank of the
  k-th vs (k+1)-th candidate);
- `prune`: candidate_lifecycle.select_unearned: drop/survivor, base, tol, and the closest
  |cost - (base + tol)|;
- `fit`: each NGSNN.fit's end: units shipped (the held-out earn-your-place stop and roll-back are
  read from the block count vs the shipped width; their `ve` terms are inline in fit and not
  hooked -- disclosed).
Relative margin = |margin| / max(|terms|). Run on each machine, compare with `first_diff`.

CLI: PYTHONPATH=src:tests python tests/decision_trace.py record OUT.json [seed name]
     PYTHONPATH=src:tests python tests/decision_trace.py compare A.json B.json
"""

import json
import sys


def _rel(margin, *terms):
    scale = max((abs(float(t)) for t in terms), default=0.0)
    return abs(float(margin)) / scale if scale else float("inf")


def record(seed=1, name="delta_open"):
    import torch

    from snn_data_lake.growth import candidate_lifecycle as lc
    from snn_data_lake.growth import ng_snn
    from snn_data_lake.readout.online_readout import ClosingGate, OnlineReadout, _run

    log, last_c = [], {}
    real = (
        ng_snn.NGSNN._stop_reached,
        lc.draw_and_score,
        lc.select_block,
        lc.select_unearned,
        lc.eq6,
        ng_snn.NGSNN.fit,
    )

    def stop(self, E, yc_norm):
        out = real[0](self, E, yc_norm)
        rmse = E.pow(2).mean().sqrt().item()
        bar = self.eps_tol  # "absolute" rule (the engine's); a3 adds a second term
        log.append(
            {
                "kind": "stop",
                "out": bool(out),
                "rmse": rmse,
                "bar": bar,
                "margin": rmse - bar,
                "rel": _rel(rmse - bar, rmse, bar),
            }
        )
        return out

    def eq6(Sp, E, enorm, reg_eps):
        res = real[4](Sp, E, enorm, reg_eps)
        last_c.setdefault("C", []).append(res[0])
        return res

    def draw(model, d, Xsel, Esel, enorm, thresh, n_units):
        last_c["C"] = []
        pool = real[1](model, d, Xsel, Esel, enorm, thresh, n_units)
        cmin = torch.cat([c.min(dim=1).values for c in last_c["C"]])
        gap = (cmin - thresh).abs()
        j = int(gap.argmin())
        log.append(
            {
                "kind": "pool",
                "passes": [int(i) for i in pool.passes.nonzero().flatten()],
                "thresh": float(thresh),
                "closest_c": float(cmin[j]),
                "margin": float(cmin[j] - thresh),
                "rel": _rel(float(cmin[j] - thresh), float(cmin[j]), thresh),
            }
        )
        return pool

    def block(pool, delta, room, n_units, reverse=False):
        keep = real[2](pool, delta, room, n_units, reverse)
        rank = pool.score + pool.passes.float() * 1e12
        k = min(delta, room)
        vals = torch.sort(rank.double(), descending=True).values
        kth, nxt = float(vals[k - 1]), float(vals[k]) if k < len(vals) else float("nan")
        log.append(
            {
                "kind": "block",
                "keep": keep,
                "kth": kth,
                "next": nxt,
                "margin": kth - nxt,
                "rel": _rel(kth - nxt, kth, nxt),
            }
        )
        return keep

    def unearned(base, costs, tol=0.0):
        drop, survivor = real[3](base, costs, tol)
        bar = base + tol
        finite = [c for c in costs if c != float("inf")]
        c = min(finite, key=lambda x: abs(x - bar)) if finite else float("nan")
        log.append(
            {
                "kind": "prune",
                "drop": drop,
                "survivor": survivor,
                "base": base,
                "tol": tol,
                "closest_cost": c,
                "margin": c - bar,
                "rel": _rel(c - bar, c, bar),
            }
        )
        return drop, survivor

    def fit(self, *a, **kw):
        n0 = len(log)
        out = real[5](self, *a, **kw)
        blocks = sum(1 for e in log[n0:] if e["kind"] == "block")
        log.append({"kind": "fit", "units": int(self.W.shape[0]), "blocks": blocks})
        return out

    ng_snn.NGSNN._stop_reached, lc.draw_and_score, lc.select_block = stop, draw, block
    lc.select_unearned, lc.eq6, ng_snn.NGSNN.fit = unearned, eq6, fit
    try:
        torch.set_num_threads(1)
        readout = None if name == "batch" else OnlineReadout("delta")
        gate = None if name == "delta_open" else ClosingGate(3)
        eng = _run(seed, readout, gate)
    finally:
        (
            ng_snn.NGSNN._stop_reached,
            lc.draw_and_score,
            lc.select_block,
            lc.select_unearned,
            lc.eq6,
            ng_snn.NGSNN.fit,
        ) = real
    from trace_compare import platform_key

    return {
        "platform": platform_key(),
        "case": [seed, name],
        "grown_units": int(eng.grown_units),
        "decisions": log,
    }


_OUTCOME = {
    "stop": ("out",),
    "pool": ("passes",),
    "block": ("keep",),
    "prune": ("drop", "survivor"),
    "fit": ("units", "blocks"),
}


def first_diff(a, b):
    """The first decision whose discrete outcome (or kind) differs, with both sides' records and the
    largest relative float-term difference among the decisions before it."""
    da, db = a["decisions"], b["decisions"]
    drift = 0.0
    for i, (x, y) in enumerate(zip(da, db, strict=False)):
        if x["kind"] != y["kind"] or any(x[k] != y[k] for k in _OUTCOME[x["kind"]]):
            return {"index": i, "a": x, "b": y, "max_rel_drift_before": drift}
        for k, v in x.items():
            if type(v) is float and v == v and y[k] == y[k]:
                drift = max(drift, _rel(v - y[k], v, y[k]))
    if len(da) != len(db):
        return {"index": min(len(da), len(db)), "a": None, "b": None, "lengths": [len(da), len(db)]}
    return None


if __name__ == "__main__":
    if sys.argv[1] == "record":
        args = sys.argv[3:]
        rec = record(int(args[0]), args[1]) if args else record()
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            json.dump(rec, fh)
        print(
            rec["platform"],
            rec["case"],
            "units",
            rec["grown_units"],
            "decisions",
            len(rec["decisions"]),
        )
    else:
        a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[2:4])
        print(json.dumps(first_diff(a, b), indent=1))
