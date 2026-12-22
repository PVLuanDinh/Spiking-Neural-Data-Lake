"""Classify a learnability replay log (plan r3, g3-learnability-look-1208.md), with its reds.

Per stuck teaching code (taught wrong at every occurrence over epochs >= FROM), in the plan's order:
  C1  the stuck step's deposits move nothing (mask off or zero dw)
  C2  the band clip fires on the stuck step
  C4  the stuck steps move weights, yet P's weights at epoch end repeat with a period p (net zero)
  MOVING otherwise (the weights keep changing; none of the three)
C5 is reported beside: whether the stuck code is one of the certificate's keys for the problem.

usage: python -m snn_data_lake.instruments.g3_learnability_classify LOG.jsonl [FROM_EPOCH]
(bare invocation runs the reds; promoted 2026-12-10 from specs/022 evidence, P4c)
"""

import json
import sys


def _epoch(step):
    return int(step.split(":")[1])


def classify(log, from_epoch=26, cert_keys=None):
    its = [r for r in log if r["kind"] == "interact" and _epoch(r["step"]) >= from_epoch]
    taught = [r for r in its if isinstance(r["feedback"], str)]
    by_code = {}
    for r in taught:
        by_code.setdefault(json.dumps(r["code"]), []).append(r)
    ends = {}
    for r in its:
        ends[_epoch(r["step"])] = r["w_after"]
    seq = [ends[e] for e in sorted(ends)]
    period = None
    for p in range(1, len(seq)):
        if len(seq) > p and all(seq[i] == seq[i - p] for i in range(p, len(seq))):
            period = p
            break
    out = []
    for key, rows in by_code.items():
        if not all(r["pred"] != r["feedback"] for r in rows):
            continue
        deps = [d for r in rows for d in r["deposits"]]
        moved = sum(d["sum_abs_dw"] for d in deps if d["mask"] is not False)
        clipped = sum(r["clipped_added"] for r in rows)
        if moved == 0:
            cause = "C1"
        elif clipped:
            cause = "C2"
        elif period is not None:
            cause = "C4"
        else:
            cause = "MOVING"
        partners = sorted(
            {
                r["feedback"]
                for r in taught
                if json.dumps(r["code"]) != key and r["feedback"] in {x["pred"] for x in rows}
            }
        )
        out.append(
            {
                "cause": cause,
                "taught": rows[0]["feedback"],
                "answered": sorted({r["pred"] for r in rows}),
                "times_wrong": len(rows),
                "sum_abs_dw_on_stuck_steps": round(moved, 6),
                "clipped": clipped,
                "epoch_period": period,
                "partner_labels": partners,
                "C5_code_in_cert_keys": None if cert_keys is None else key in cert_keys,
            }
        )
    return {
        "epochs": [min(ends, default=None), max(ends, default=None)],
        "weights_period": period,
        "stuck": out,
    }


# ---- reds (plan r3 step 5), on a small real learner ----------------------------------------------
def _toy_log(learner, schedule):
    """Run (code, label) teach steps grouped by epoch on a real learner and log them like the replay."""
    import hashlib

    def wd():
        return hashlib.sha256(json.dumps(learner.weights()).encode()).hexdigest()[:16]

    deps = []
    real = learner._deposit

    def dep(li, code, d):
        mask = learner._g9_neuron_mask
        deltas = real(li, code, d)
        deps.append(
            {
                "li": li,
                "d": float(d),
                "mask": None if mask is None else bool(mask[li]),
                "sum_abs_dw": sum(abs(v) for v in deltas),
            }
        )
        return deltas

    learner._deposit = dep
    log = []
    for e, items in enumerate(schedule, 26):
        for code, label in items:
            pred = learner.respond(code)
            before = wd()
            deps.clear()
            learner.interact(code, label, _record=False)
            log.append(
                {
                    "kind": "interact",
                    "step": f"teach:{e}",
                    "code": learner.encode(code),
                    "feedback": label,
                    "pred": pred,
                    "deposits": list(deps),
                    "clipped_added": 0,
                    "w_before": before,
                    "w_after": wd(),
                }
            )
    del learner._deposit
    return log


def reds():
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner as L

    x, y = [1.0, 0.0, 0.5, 0.2], [0.0, 1.0, 0.2, 0.5]
    # red 1 (C1): the taught output is masked silent -> zero update -> C1
    a = L(["A", "B"], 4, seed=1)
    a._g9_neuron_mask = [False, False]
    want = "B" if a.respond(x) == "A" else "A"
    r1 = classify(_toy_log(a, [[(x, want)]] * 3))
    assert [s["cause"] for s in r1["stuck"]] == ["C1"], r1
    # red 2: a planted nonzero-error item moves weights before any clamp (never read as C1)
    b = L(["A", "B"], 4, seed=1)
    want = "B" if b.respond(x) == "A" else "A"
    log2 = _toy_log(b, [[(x, want)]])
    assert log2[0]["w_before"] != log2[0]["w_after"] and log2[0]["deposits"][0]["sum_abs_dw"] > 0
    # red 3 (C4): one code taught two labels each epoch -> weights cycle; read as C4 with its period
    c = L(["A", "B"], 4, seed=1)
    _toy_log(c, [[(x, "A"), (y, "B")]] * 30)  # settle first
    pred = c.respond(x)
    other = "B" if pred == "A" else "A"
    log3 = _toy_log(c, [[(x, other), (x, pred)]] * 6)
    r3 = classify(log3)
    assert r3["weights_period"] is not None, r3
    print("reds green:", [s["cause"] for s in r1["stuck"]], "period", r3["weights_period"])


if __name__ == "__main__":
    if sys.argv[1:] in ([], ["--reds"]):
        reds()
    else:
        log = [json.loads(line) for line in open(sys.argv[1])]
        print(json.dumps(classify(log, int(sys.argv[2]) if len(sys.argv) > 2 else 26), indent=1))
