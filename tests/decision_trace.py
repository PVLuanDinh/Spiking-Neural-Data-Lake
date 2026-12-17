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
Relative margin = |margin| / max(|terms|); every record carries the dtype its margin was computed
in (A+B 10:13Z (b)). Each `pool` record carries crc32s of the float32 rates and residual fed to
Eq. 6, so `compare` MEASURES whether the inputs are byte-equal across machines ((c)). Cases: the
online-readout engines (`delta_open`, `batch`, ...) and the percept stream fixtures
(`stream:TICKS`, seed 9000-9003).

CLI: PYTHONPATH=src:tests python tests/decision_trace.py record OUT.json [seed name]
     (name stream:200 or stream:600 runs SyntheticPerceptStream on a bare NeurogenesisSelfImprove;
     t0:ARM runs one G3 T0 brain arm, e.g. t0:live_a, t0:neuter_place)
     PYTHONPATH=src:tests python tests/decision_trace.py compare A.json B.json
"""

import json
import sys
import zlib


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
        lc.heldout_prune,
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
                "dtype": str(E.dtype),
            }
        )
        return out

    def crc(t):
        return zlib.crc32(t.detach().cpu().contiguous().numpy().tobytes())

    def eq6(Sp, E, enorm, reg_eps):
        res = real[4](Sp, E, enorm, reg_eps)
        if Sp.dtype == torch.float32:  # the consistency call (the float64 ranking call is skipped)
            last_c.setdefault("C", []).append(res[0])
            last_c.setdefault("crc", []).append((crc(Sp), crc(E)))
        return res

    def draw(model, d, Xsel, Esel, enorm, thresh, n_units):
        last_c["C"], last_c["crc"] = [], []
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
                "dtype": str(last_c["C"][0].dtype),
                "rates_crc": [r for r, _ in last_c["crc"]],
                "resid_crc": last_c["crc"][0][1],
            }
        )
        return pool

    def block(pool, delta, room, n_units, reverse=False):
        keep = real[2](pool, delta, room, n_units, reverse)
        # k-boundary of the lexicographic rank (passes, score, position): a pass/no-pass boundary
        # has no float margin (margin None); otherwise the score gap in the score's own dtype
        k, n = min(delta, room), int(pool.score.shape[0])
        p, sc = pool.passes.tolist(), pool.score.double().tolist()
        order = sorted(range(n), key=lambda i: (-p[i], -sc[i], i))
        rec = {"kind": "block", "keep": keep, "dtype": str(pool.score.dtype)}
        if k < n and p[order[k - 1]] == p[order[k]]:
            kth, nxt = sc[order[k - 1]], sc[order[k]]
            rec.update(kth=kth, next=nxt, margin=kth - nxt, rel=_rel(kth - nxt, kth, nxt))
        else:
            rec.update(kth=None, next=None, margin=None, rel=None)
        log.append(rec)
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
                "dtype": last_c.get("prune_dtype"),  # the rate matrix's; RMSE read via .item()
            }
        )
        return drop, survivor

    def prune(S, *a, **kw):
        last_c["prune_dtype"] = str(S.dtype)
        return real[6](S, *a, **kw)

    def fit(self, *a, **kw):
        n0 = len(log)
        out = real[5](self, *a, **kw)
        blocks = sum(1 for e in log[n0:] if e["kind"] == "block")
        log.append({"kind": "fit", "units": int(self.W.shape[0]), "blocks": blocks})
        return out

    ng_snn.NGSNN._stop_reached, lc.draw_and_score, lc.select_block = stop, draw, block
    lc.select_unearned, lc.eq6, ng_snn.NGSNN.fit = unearned, eq6, fit
    lc.heldout_prune = prune
    try:
        torch.set_num_threads(1)
        if name.startswith("t0:"):  # one G3 T0 brain arm (tests/test_g3_t0_baseline._run_arm)
            from test_g3_t0_baseline import _run_arm

            rec = _run_arm(name[3:], seed)
            eng = type("T0Arm", (), {"grown_units": rec["grown_units"]})()
        elif name.startswith("stream:"):
            from snn_data_lake.growth.neurogenesis_engine import (
                NeurogenesisSelfImprove,
                SyntheticPerceptStream,
            )

            eng = NeurogenesisSelfImprove(seed=seed, device="cpu")
            SyntheticPerceptStream(seed=seed).drive(eng, int(name.split(":")[1]))
        else:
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
            lc.heldout_prune,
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
            w = y.get(k)
            if k != "rel" and type(v) is float and type(w) is float:
                d = _rel(v - w, v, w)
                if d == d and d != float("inf"):
                    drift = max(drift, d)
    if len(da) != len(db):
        return {"index": min(len(da), len(db)), "a": None, "b": None, "lengths": [len(da), len(db)]}
    return None


def min_margins(rec):
    """(b): per decision kind, the smallest NON-ZERO relative margin and its dtype,
    plus the count of exact ties (margin 0: identical terms, broken by position, deterministic)."""
    out = {}
    for i, e in enumerate(rec["decisions"]):
        r = e.get("rel")
        if r is None or r != r:
            continue
        blank = {"rel": float("inf"), "dtype": None, "index": None, "ties": 0}
        m = out.setdefault(e["kind"], blank)
        if r == 0.0:
            m["ties"] += 1
        elif r < m["rel"]:
            m.update(rel=r, dtype=e.get("dtype"), index=i)
    return out


def rates_equal(a, b):
    """(c): pool decisions (in order) whose Eq. 6 input crcs differ across the two records."""
    pa = [e for e in a["decisions"] if e["kind"] == "pool"]
    pb = [e for e in b["decisions"] if e["kind"] == "pool"]
    diff = [
        i
        for i, (x, y) in enumerate(zip(pa, pb, strict=False))
        if x.get("rates_crc") != y.get("rates_crc") or x.get("resid_crc") != y.get("resid_crc")
    ]
    return {"pools": [len(pa), len(pb)], "differing": len(diff), "first": diff[:5]}


def compare(a, b):
    return {
        "platforms": [a["platform"], b["platform"]],
        "case": [a["case"], b["case"]],
        "grown_units": [a["grown_units"], b["grown_units"]],
        "decisions": [len(a["decisions"]), len(b["decisions"])],
        "first_diff": first_diff(a, b),
        "rates": rates_equal(a, b),
        "min_margins": [min_margins(a), min_margins(b)],
    }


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
        print(json.dumps(compare(a, b), indent=1))
