# ruff: noqa: E501
"""CLOSED 2026-12-05 (plan section 18): T13 closed UNSIZED at width 64 and the code this script calls
was removed (P3, history kept). It runs only at the commit that produced its evidence: the r3 dev block at
717a9f58, the r4 dev block at 6ea78d98, the smoke at f2ae8da3. Kept as the record of what ran.

One-grower T13, the DEV BLOCK (r4: growth_campaign.T13_DEV_SEEDS, fresh seeds from the board; r3's
9752-9759 are spent): sizing and fixed values only, never a reading.
Plan: one-grower-t13-error-placed-PLAN-DRAFT-1205.md, r4. Runs in the cloud.

    PYTHONPATH=src python t13_dev_block_1205.py OUT_DIR

Writes OUT_DIR/dev-log.jsonl (EVERY run of every fixture value tried, in order) and prints one JSON
object: the values line's numbers. Steps, each fixed before the next looks at anything further:
 1. fixture + bar, from arms R and O ONLY: the candidates of growth_campaign.T13_CANDIDATES in order;
    bar = the highest of T13_BARS that R reaches on at least 7 of the 8 seeds; the candidate qualifies
    iff such a bar exists and O beats R (the plan's paired test) at the candidate's `a` = the value of
    T13_A_VALUES chosen by growth_campaign.t13_choose_a (fewest censored O seeds, then the mean over
    O's solved seeds, then the smaller a; none if O is censored everywhere). The first qualifying
    candidate is the fixture and its `a` is THE `a`. None qualifying: stop; T13 closes at width 64.
 2. sizing: E, S, G and S-cell run at THE `a`; the SD used is the largest paired SD of (R - E),
    (S - E), (G - E); smallest effect = 10% of R's mean score; N by t13_size.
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
    if not SEEDS:
        raise SystemExit("T13 r4: no dev block entered (growth_campaign.T13_DEV_SEEDS is empty)")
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
            entry = {"k": k, "fine": fine, "bar": bar, "o_beats_r": {}, "a": None}
            if bar is not None:
                o_rows = {v: block(log, "O", k, fine, v) for v in gc.T13_A_VALUES}
                for v, rows in o_rows.items():
                    entry["o_beats_r"][str(v)] = gc.t13_beats(scores(rows, bar), scores(r, bar))
                entry["a"] = gc.t13_choose_a(o_rows, bar)
            entry["qualifies"] = (
                entry["a"] is not None and entry["o_beats_r"][str(entry["a"])]["beats"]
            )
            out["tried"].append(entry)
            if entry["qualifies"]:
                chosen = (k, fine, bar, r, entry["a"])
                break
        if chosen is None:
            out["result"] = "no candidate qualifies: T13 closes at width 64 (plan section 15)"
            print(json.dumps(out, sort_keys=True))
            return
        k, fine, bar, r, a = chosen
        marker = {"marker": "fixture-fixed", "k": k, "fine": fine, "bar": bar, "a": a}
        log.write(json.dumps(marker) + "\n")
        log.flush()
        e = block(log, "E", k, fine, a)
        others = {arm: block(log, arm, k, fine, a) for arm in ("S", "G", "S-cell")}
        es = scores(e, bar)
        pairs = {
            "R-E": gc.t13_beats(es, scores(r, bar)),
            "S-E": gc.t13_beats(es, scores(others["S"], bar)),
            "G-E": gc.t13_beats(es, scores(others["G"], bar)),
        }
        r_mean = sum(scores(r, bar).values()) / len(SEEDS)
        sd = max(t["sd"] for t in pairs.values())
        acc = [x["accuracy"] - y["accuracy"] for x, y in zip(e, r, strict=True)]
        out.update(
            k=k,
            fine=fine,
            bar=bar,
            a=a,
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
