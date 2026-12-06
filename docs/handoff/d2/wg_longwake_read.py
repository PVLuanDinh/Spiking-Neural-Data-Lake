"""Owed read 4 reader (WG-LONGWAKE-PREDATA-1206.md s4, r1): the frozen long-wake lines per width on
wg_longwake/<seed>.jsonl. Paired statistics (D, 03:00Z):
  drift = median over seeds of (|rate14 - rate1| W1 - |rate14 - rate1| TUNED) vs 0.02
  trend = median of (|slope W1| x 13 - |slope TUNED| x 13) vs 0.02 (least squares over 14 blocks)
  late saturation = median of (sat14 W1 - sat14 TUNED) vs 0.05
  runaway = at any probe (after blocks 1, 7, 14), > 5% of seeds: W1 >= 1% at tick 200, TUNED < 1%;
            the probe after block 14 is reported apart from the others (C).

usage: python wg_longwake_read.py [wg_longwake/]
       python wg_longwake_read.py --selfcheck
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ORDER = tuple(range(49506, 49568))  # board SEEDS.md L108 (sha c3e55ea1a375), fresh
PINNED = {  # runner hashes at the ORDER commit
    "recurrent_pool": "7442cd7fec39", "d2_sweep": "245dab3010e8", "e1_run": "5ef8c05c1b73",
    "wg_measure": "71c6e8000749", "wg_curve": "fbedea125684", "wg_wide": "d7f4109b9305",
    "wg_longwake": "72c3c728aa1f", "ci1_stream_vendored": "1fb26a6d1ea8",
    "shd_pack": "295eef1755e2",
}
DRIFT, TREND, SAT, SHARE, LINE = 0.02, 0.02, 0.05, 0.05, 0.01
PROBES = ("1", "7", "14")


def slope13(rates):
    x = np.arange(len(rates), dtype=float)
    return abs(float(np.polyfit(x, rates, 1)[0])) * (len(rates) - 1)


def read(rows, seeds):
    inputs = {r["seed"]: r for r in rows if r["kind"] == "input"}
    void = [s for s in seeds if inputs[s]["distinct_after_front_end"] < inputs[s]["ticks"] // 10]
    d = [inputs[s]["distinct_after_front_end"] for s in seeds]
    print(f"distinct inputs after the front end: min {min(d)} of {inputs[seeds[0]]['ticks']} ticks")
    steps = [inputs[s]["max_step_change"] for s in seeds]
    print(f"input non-stationarity: max block-to-block mean change median {np.median(steps):.4f}")
    if void:
        print(f"VOID (distinct inputs below a tenth of the ticks) on seeds {void}")
        return {}
    arm = {(r["arm"], r["n"], r["seed"]): r for r in rows if r["kind"] == "arm"}
    out = {}
    for n in (256, 2048):
        def stat(a, s, _n=n):
            r = arm[(a, _n, s)]
            rates = [b["rate"] for b in r["blocks"]]
            return {"drift": abs(rates[-1] - rates[0]), "trend": slope13(rates),
                    "sat14": r["blocks"][-1]["saturated"], "probes": r["probes"], "rates": rates}
        t = {s: stat("tuned", s) for s in seeds}
        w = {s: stat("w1", s) for s in seeds}
        why = []
        for k, cut in (("drift", DRIFT), ("trend", TREND), ("sat14", SAT)):
            m = float(np.median([w[s][k] - t[s][k] for s in seeds]))
            print(f"N {n} {k}: TUNED median {np.median([t[s][k] for s in seeds]):.4f}  "
                  f"W1-TUNED median {m:+.4f} (line {cut})")
            why += [f"{k} {m:+.4f} > {cut}"] if m > cut else []
        for p in PROBES:
            hot = [s for s in seeds if w[s]["probes"][p]["rate_last"] >= LINE
                   and t[s]["probes"][p]["rate_last"] < LINE]
            t_hot = [s for s in seeds if t[s]["probes"][p]["rate_last"] >= LINE]
            tag = " (reported apart)" if p == "14" else ""
            print(f"N {n} probe after block {p}{tag}: W1 runaway on {len(hot)} seeds, "
                  f"TUNED itself on {len(t_hot)}")
            why += [f"runaway at probe {p}"] if len(hot) > SHARE * len(seeds) else []
        t_drift = [s for s in seeds if t[s]["drift"] > DRIFT]
        print(f"N {n} TUNED's own drift above {DRIFT} on seeds {t_drift}")
        verdict = f"W1 UNUSABLE AT {n} ({'; '.join(why)})" if why else (
            f"W1 USABLE AT {n} ON THIS RECORDED STREAM")
        print(f"VERDICT N {n}: {verdict} (long wake, 22,400 ticks; source 1a, SHD test-split pack)")
        out[n] = bool(why)
    return out


def load(d):
    if list(d.glob("*.part")):
        raise SystemExit("REFUSED: crashed attempts present")
    rows = [json.loads(x) for f in sorted(d.glob("*.jsonl")) for x in f.read_text().splitlines()]
    if not ORDER or any(r["seed"] not in ORDER for r in rows):
        raise SystemExit("REFUSED: a seed outside the board's block (or ORDER unset)")
    if any(r["hashes"] != PINNED for r in rows):
        raise SystemExit(f"REFUSED: a row's hashes differ from the pinned runner {PINNED}")
    keys = [(r["seed"], r["kind"], r.get("arm"), r.get("n")) for r in rows]
    if len(keys) != len(set(keys)) or sorted({r["seed"] for r in rows}) != list(ORDER):
        raise SystemExit("REFUSED: duplicate rows or seeds missing")
    return rows


def selfcheck():
    """Synthetic rows: a flat W1 -> USABLE; W1 drifting +0.05 -> drift line; W1 hot at probe 14 on
    all seeds -> runaway."""
    seeds = list(range(62))

    def rows(drift=0.0, hot=False):
        out = []
        for s in seeds:
            out.append({"seed": s, "kind": "input", "distinct_after_front_end": 21000,
                        "ticks": 22400, "max_step_change": 0.1})
            for a in ("tuned", "w1"):
                for n in (256, 2048):
                    rates = [0.14 + (drift * i / 13 if a == "w1" else 0) for i in range(14)]
                    cool = {"rate_last": 0.0, "first_below_1pct": 2}
                    pr = {p: dict(cool) for p in PROBES}
                    if hot and a == "w1":
                        pr["14"] = {"rate_last": 0.1, "first_below_1pct": None}
                    out.append({"seed": s, "kind": "arm", "arm": a, "n": n, "probes": pr,
                                "blocks": [{"rate": r, "saturated": 0.0} for r in rates]})
        return out

    ok = read(rows(), seeds) == {256: False, 2048: False}
    ok = ok and read(rows(drift=0.05), seeds) == {256: True, 2048: True}
    ok = ok and read(rows(hot=True), seeds) == {256: True, 2048: True}
    if not ok:
        raise RuntimeError("SELFCHECK FAIL")
    print("SELFCHECK PASS")


def main(argv):
    if argv[:1] == ["--selfcheck"]:
        selfcheck()
        return 0
    rows = load(Path(argv[0]) if argv else HERE / "wg_longwake")
    read(rows, list(ORDER))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
