"""k* for the pick (intents r1 sec 9.5, pre-data, before the seed claim), report-only, dev seed 0,
no seeds. Planted read on i.S1C0 at the check-3 bind (RSTDP_D, silent seed unit, brain seed 0,
problem seed 0):

1. The licensing read on the base actor (seed unit only): kind and the support S = the items whose
   margin rows carry a nonzero exact band multiplier (row r <-> item r // (labels - 1)).
2. One one-item indicator per distinct support text: the P0-1 selective LP row (fires on its text,
   silent on every other own text and on the solved actors' held texts), sign -1 (Q3), out 0. Items
   that share a text share its indicator (the unit reads a text's rank code, not its context).
3. Each indicator's column from THE producer (growth_loop.witness_column) against the licensing read
   on the base actor (each column computed alone against that read; builder's choice, disclosed).
4. Subsets by size 1, 2, ... in combinations order: a fresh bind with the seed unit plus the subset,
   their columns installed, posed keys rebuilt through the pool feed, diagnose_posed, judged_lift.
   k* = the first size with a lifting subset (the run stops there); "none" if no subset lifts.

Rows are crash-safe: one JSON line each in OUT.jsonl; a re-run skips done rows. The summary goes to
OUT.json. Usage: PYTHONPATH=src:tests python tests/unit_source_kstar.py OUT [PID]
"""

import itertools
import json
import os
import sys
import time

from unit_source_step0 import (
    CHECK3_ARM,
    THETA,
    WINDOW,
    _seed_unit,
    check3_arm,
    negative_texts,
    real_check,
    selective_lp,
)

SIGN = -1
#: argv DALE=1: columns obey the unit's Dale sign (proposed 2026-12-07); default off = the
#: de611554 read
DALE = None


def _bound(pid, units):
    from test_g9_posed_actor import _bind

    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, persist=True)
    _bind(b, problem_id=pid, origin="constructed", arm=check3_arm(CHECK3_ARM), population=units)
    return b, b._g9_actors[pid]


def _read(a, episodes, labels):
    from snn_data_lake.growth import capacity_certificate as cc

    r = a.posed_keys(episodes)
    d = cc.diagnose_posed(
        a.reader.learner,
        r["keys"],
        r["turns"],
        tuple(labels),
        units=tuple(a.units),
        digests=r["digests"],
        arm=a.reader.arm,
        teach_mask=[True] * len(a.reader.learner.neurons),
    )
    return d, r


def main(out, pid="i.S1C0", seed=0):
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    done = {}
    if os.path.exists(out + ".jsonl"):
        with open(out + ".jsonl") as f:
            for line in f:
                row = json.loads(line)
                done[row["step"]] = row

    def emit(row):
        done[row["step"]] = row
        with open(out + ".jsonl", "a") as f:
            f.write(json.dumps(row, default=str) + "\n")
            f.flush()
            os.fsync(f.fileno())

    n_out = len(ip._probe().responses)
    seed_unit = _seed_unit(n_out)
    (epoch,) = PROBLEMS[pid].teach_epochs(seed, 1)
    eps = list(epoch)
    episodes = [[(t.text, t.role, None) for t in ep] for ep in eps]
    labels = [ep[-1].label for ep in eps]
    own = list(dict.fromkeys(t.text for ep in eps for t in ep))
    neg = negative_texts("forced", seed, exclude=(pid,))
    with home.throwaway_home():
        home.require_isolated_home()
        if "base" not in done:
            t0 = time.monotonic()
            _, a = _bound(pid, (seed_unit,))
            d, _ = _read(a, episodes, labels)
            lg = d.log or {}
            n_lab = len(a.reader.learner.neurons)
            n_rows = len(eps) * (n_lab - 1)
            nz = sorted(int(i) for i in lg.get("farkas_band_nonzero", {}))
            support = sorted({i // (n_lab - 1) for i in nz if i < n_rows})
            texts = list(dict.fromkeys(eps[x][-1].text for x in support))
            units, cols, fires = [], [], []
            for j, text in enumerate(texts):
                silent = [t for t in own if t != text] + [t for t in neg if t not in own]
                lp = selective_lp(text, silent)
                if lp["kind"] != "EXISTS":
                    units.append(None)
                    cols.append(None)
                    fires.append(lp["kind"])
                    continue
                w = tuple(float(v) for v in lp["w"])
                fires.append(real_check(w, text, silent, SIGN))
                u = GrownUnit(101 + j, w, THETA, WINDOW, SIGN, (0.0,) * n_out)
                col, dl, secs = gl.witness_column(
                    a, u, d.kind, episodes, labels, dale=DALE, signed_probe=SIGN < 0
                )  # -1: report-only signed probe (A 15:27Z)
                units.append([list(w), u.unit_id])
                cols.append(
                    {"column": col, "seconds": secs, "nonzero_d": sum(1 for v in dl.values() if v)}
                )
            emit(
                {
                    "step": "base",
                    "kind": d.kind,
                    "margin": lg.get("margin"),
                    "T": lg.get("threshold"),
                    "farkas_band_rows": nz,
                    "n_margin_rows": n_rows,
                    "support_items": support,
                    "support_texts": texts,
                    "support_labels": [labels[x] for x in support],
                    "indicators": units,
                    "columns": cols,
                    "fires_check": fires,
                    "seconds": time.monotonic() - t0,
                }
            )
        base = done["base"]
        ok = [j for j, u in enumerate(base["indicators"]) if u is not None]
        kstar, lifted = None, None
        for size in range(1, len(ok) + 1):
            for sub in itertools.combinations(ok, size):
                step = "subset:" + ",".join(map(str, sub))
                if step not in done:
                    t0 = time.monotonic()
                    planted = [
                        GrownUnit(
                            base["indicators"][j][1],
                            tuple(base["indicators"][j][0]),
                            THETA,
                            WINDOW,
                            SIGN,
                            (0.0,) * n_out,
                        )
                        for j in sub
                    ]
                    with home.throwaway_home():  # a fresh lake per read (a bind is once per lake)
                        home.require_isolated_home()
                        _, a = _bound(pid, (seed_unit, *planted))
                        for k, j in enumerate(sub, start=1):  # column k = planted unit k (seed 0)
                            col = base["columns"][j]["column"]
                            for line, row in enumerate(a.population.feed):
                                row[k] = float(col[line])
                        gl.bind_checked(a.population.units, a.population.feed)  # B 14:03Z
                        d, r = _read(a, episodes, labels)
                    lg = d.log or {}
                    recert = {"kind": d.kind, "margin": lg.get("margin"), "T": lg.get("threshold")}
                    emit(
                        {
                            "step": step,
                            "size": size,
                            "texts": [base["support_texts"][j] for j in sub],
                            "kind": d.kind,
                            "why": lg.get("why"),
                            "margin": lg.get("margin"),
                            "T": lg.get("threshold"),
                            "sensitivity_split": lg.get("sensitivity_split"),
                            "keys_distinct": len({tuple(k) for k in r["keys"]}),
                            "judged": gl.judged_lift(recert),
                            "seconds": time.monotonic() - t0,
                        }
                    )
                if done[step]["judged"]["lift"]:
                    kstar, lifted = size, step
                    break
            if kstar is not None:
                break
    summary = {
        "problem": pid,
        "arm": check3_arm(CHECK3_ARM),
        "licence": {k: base[k] for k in ("kind", "margin", "T", "support_items", "support_texts")},
        "k_star": kstar if kstar is not None else "none",
        "lifting_subset": lifted,
        "reads": [v for k, v in done.items() if k != "base"],
    }
    with open(out + ".json", "w") as f:
        json.dump(summary, f, indent=1, default=str)
    print(json.dumps({"k_star": summary["k_star"], "subset": lifted, "S": base["support_items"]}))


if __name__ == "__main__":
    args = sys.argv[1:]
    if "SIGN=+1" in args:  # sensitivity: excitatory indicators (Q3 kept -1; step 0 reads both)
        args.remove("SIGN=+1")
        SIGN = 1
    if "DALE=1" in args:
        args.remove("DALE=1")
        DALE = SIGN
    main(*args)
