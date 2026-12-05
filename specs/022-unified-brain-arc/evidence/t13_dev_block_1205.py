# ruff: noqa: E501
"""One-grower T13, the DEV BLOCK (seeds 9752-9759): sizing and fixed values only, never a reading.
Plan: one-grower-t13-error-placed-PLAN-DRAFT-1205.md, r3. Runs in the cloud.

    PYTHONPATH=src python t13_dev_block_1205.py OUT_DIR

Writes OUT_DIR/dev-log.jsonl (EVERY run of every fixture value tried, in order) and prints one JSON
object: the values line's numbers. Steps, each fixed before the next looks at anything further:
 1. fixture + bar, from arms R and O ONLY: the candidates of growth_campaign.T13_CANDIDATES in order;
    bar = the highest of T13_BARS that R reaches on at least 7 of the 8 seeds; the candidate qualifies
    iff such a bar exists and O beats R (the plan's paired test) at EVERY one of the three `a` values.
    The first qualifying candidate is the fixture. None qualifying: stop, back to the reviewers.
 2. `a`: E's from E only, G's from G only, each the value with the lowest mean score on the fixture (a
    tie goes to the smaller). S, S-cell and O keep E's `a`.
 3. sizing: S and S-cell run at E's `a`; the SD used is the largest paired SD of (R - E), (S - E),
    (G - E) with G at its own `a`; smallest effect = 10% of R's mean score; N by t13_size.
The log carries a {"marker": "fixture-fixed"} row: only R and O rows may stand before it (reviewer B).
It never runs a confirmatory or reserve seed (growth_campaign.preflight_t13 refuses them)."""

import json
import sys
from pathlib import Path

from snn_data_lake.instruments import growth_campaign as gc

SEEDS = gc.T13_DEV_SEEDS


def block(log, arm, k, fine, a=None):
    rows = []
    for seed in SEEDS:
        row = gc.t13_run(seed, arm, k=k, fine=fine, a=a)
        log.write(json.dumps(row, sort_keys=True) + "\n")
        log.flush()
        rows.append(row)
    return rows


def scores(rows, bar):
    return {r["seed"]: gc.t13_score(r, bar)["score"] for r in rows}


def main(argv):
    out_dir = Path(argv[0])
    out_dir.mkdir(parents=True, exist_ok=True)
    out = {"seeds": list(SEEDS), "width": gc.t13_width(), "tried": []}
    with open(out_dir / "dev-log.jsonl", "a", encoding="utf-8") as log:
        chosen = None
        for k, fine in gc.T13_CANDIDATES:
            r = block(log, "R", k, fine)
            bar = next(
                (b for b in gc.T13_BARS if sum(x["reach"][str(b)] is not None for x in r) >= 7),
                None,
            )
            entry = {"k": k, "fine": fine, "bar": bar, "o_beats_r": {}}
            oracle = {}
            if bar is not None:
                for a in gc.T13_A_VALUES:
                    oracle[a] = block(log, "O", k, fine, a)
                    entry["o_beats_r"][str(a)] = gc.t13_beats(
                        scores(oracle[a], bar), scores(r, bar)
                    )
            entry["qualifies"] = bar is not None and all(
                t["beats"] for t in entry["o_beats_r"].values()
            )
            out["tried"].append(entry)
            if entry["qualifies"]:
                chosen = (k, fine, bar, r)
                break
        if chosen is None:
            out["result"] = "no candidate qualifies: back to the reviewers, nothing further run"
            print(json.dumps(out, sort_keys=True))
            return
        k, fine, bar, r = chosen
        log.write(json.dumps({"marker": "fixture-fixed", "k": k, "fine": fine, "bar": bar}) + "\n")
        log.flush()
        e = {a: block(log, "E", k, fine, a) for a in gc.T13_A_VALUES}
        mean = {a: sum(scores(e[a], bar).values()) / len(SEEDS) for a in gc.T13_A_VALUES}
        a = min(gc.T13_A_VALUES, key=lambda v: (mean[v], v))
        g = {v: block(log, "G", k, fine, v) for v in gc.T13_A_VALUES}
        g_mean = {v: sum(scores(g[v], bar).values()) / len(SEEDS) for v in gc.T13_A_VALUES}
        a_g = min(gc.T13_A_VALUES, key=lambda v: (g_mean[v], v))
        others = {arm: block(log, arm, k, fine, a) for arm in ("S", "S-cell")}
        others["G"] = g[a_g]
        es = scores(e[a], bar)
        pairs = {
            "R-E": gc.t13_beats(es, scores(r, bar)),
            "S-E": gc.t13_beats(es, scores(others["S"], bar)),
            "G-E": gc.t13_beats(es, scores(others["G"], bar)),
        }
        r_mean = sum(scores(r, bar).values()) / len(SEEDS)
        sd = max(t["sd"] for t in pairs.values())
        acc = [x["accuracy"] - y["accuracy"] for x, y in zip(e[a], r, strict=True)]
        out.update(
            k=k,
            fine=fine,
            bar=bar,
            a=a,
            a_g=a_g,
            e_mean_by_a={str(v): mean[v] for v in gc.T13_A_VALUES},
            g_mean_by_a={str(v): g_mean[v] for v in gc.T13_A_VALUES},
            r_mean=r_mean,
            smallest_effect=0.1 * r_mean,
            block_size=1,
            paired=pairs,
            sd_used=sd,
            sd_upper=sd * 1.353,
            n=gc.t13_size(sd, 0.1 * r_mean),
            accuracy_e_minus_r=acc,
            censored_r=sum(x["reach"][str(bar)] is None for x in r),
        )
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1:])
