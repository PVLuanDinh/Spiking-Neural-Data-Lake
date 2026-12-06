"""Owed line 3 reader (WG-LINE3-PREDATA-DRAFT-1206.md s3-4): owed read 4's frozen lines per width
and per drive condition on wg_line3.py's rows, plus the NOT HEAVY red (TUNED's seed-median block
saturated share under heavy drive must be at least 0.05) and the report-only input facts (distinct
vectors, repeat period, busiest block). Runs on Luan's machine; its printed output may leave it.

usage: python wg_line3_read.py <OUT_DIR>
       python wg_line3_read.py --selfcheck
"""

import contextlib
import io
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_longwake_read as lr  # noqa: E402

ORDER = ()  # the board's 62-seed block, written at the freeze commit; empty refuses
PINNED = {}  # runner hashes at the freeze commit (percepts sha is checked against record.json)
NOT_HEAVY = 0.05


def read(rows, seeds):
    inputs = {r["seed"]: r for r in rows if r["kind"] == "input"}
    r0 = inputs[seeds[0]]
    print(f"stream: {r0['ticks']} ticks, distinct {r0['distinct_after_front_end']}, repeat "
          f"first at tick {r0['first_recur_tick']} (period {r0['period']}), input map "
          f"{r0['record'].get('input_map_sha256')}, heavy share at 1: "
          f"{r0['heavy_nonzero_one']:.3f}")
    print(f"code that recorded: {json.dumps(r0['record'].get('code'))}")
    out = {}
    for drive in ("live", "heavy"):
        sub = [dict(r, kind="arm") for r in rows if r["kind"] == "arm" and r["drive"] == drive]
        if drive == "heavy":
            sat = [np.median([b["saturated"] for b in r["blocks"]]) for r in sub
                   if r["arm"] == "tuned" and r["n"] == 256]
            if float(np.median(sat)) < NOT_HEAVY:
                print(f"HEAVY: NOT HEAVY (TUNED median block saturated {np.median(sat):.3f} < "
                      f"{NOT_HEAVY}); heavy drive is not covered")
                out[drive] = "NOT HEAVY"
                continue
        print(f"== drive {drive}")
        buf = io.StringIO()  # owed read 4's reader, its source label replaced by this stream's
        with contextlib.redirect_stdout(buf):
            out[drive] = lr.read(list(inputs.values()) + sub, seeds)
        label = "source 1a, SHD test-split pack"  # D r2: the upstream label must be found
        if label not in buf.getvalue():
            raise SystemExit("REFUSED: owed read 4's reader no longer prints its source label")
        print(buf.getvalue().replace(label, f"recorded live mix, {drive} drive"), end="")
    for r in rows:
        if r["kind"] == "busiest" and r["seed"] == seeds[0]:
            print(f"busiest block {r['block']} (report only, seed {r['seed']}): {r['arm']} N "
                  f"{r['n']} rate {r['blocks'][0]['rate']:.4f} probe {r['probes']['1']}")
    return out


def load(d):
    if list(d.glob("*.part")):
        raise SystemExit("REFUSED: crashed attempts present")
    rows = [json.loads(x) for f in sorted(d.glob("*.jsonl")) for x in f.read_text().splitlines()]
    if not ORDER or any(r["seed"] not in ORDER for r in rows):
        raise SystemExit("REFUSED: a seed outside the board's block (or ORDER unset)")
    if any({k: v for k, v in r["hashes"].items() if k != "percepts"} != PINNED for r in rows):
        raise SystemExit(f"REFUSED: a row's hashes differ from the pinned runner {PINNED}")
    if len({r["hashes"]["percepts"] for r in rows}) != 1:
        raise SystemExit("REFUSED: rows from more than one recording")
    keys = [(r["seed"], r["kind"], r.get("drive"), r.get("arm"), r.get("n")) for r in rows]
    if len(keys) != len(set(keys)) or sorted({r["seed"] for r in rows}) != list(ORDER):
        raise SystemExit("REFUSED: duplicate rows or seeds missing")
    return rows


def selfcheck():
    """Synthetic rows: flat -> USABLE on both drives; heavy TUNED unsaturated -> NOT HEAVY;
    W1 drifting under heavy only -> heavy UNUSABLE, live USABLE."""
    seeds = list(range(62))

    def rows(sat=0.2, heavy_drift=0.0):
        out = []
        for s in seeds:
            out.append({"seed": s, "kind": "input", "distinct_after_front_end": 21000,
                        "ticks": 22400, "max_step_change": 0.1, "first_recur_tick": None,
                        "period": None, "record": {"code": {"git_commit": "x"}},
                        "heavy_nonzero_one": 0.1})
            for drive in ("live", "heavy"):
                for a in ("tuned", "w1"):
                    for n in (256, 2048):
                        d = heavy_drift if (drive == "heavy" and a == "w1") else 0.0
                        cool = {"rate_last": 0.0, "first_below_1pct": 2}
                        out.append({"seed": s, "kind": "arm", "drive": drive, "arm": a, "n": n,
                                    "probes": {p: dict(cool) for p in lr.PROBES},
                                    "blocks": [{"rate": 0.14 + d * i / 13, "saturated": sat}
                                               for i in range(14)]})
        return out

    ok = read(rows(), seeds) == {"live": {256: False, 2048: False},
                                 "heavy": {256: False, 2048: False}}
    ok = ok and read(rows(sat=0.01), seeds)["heavy"] == "NOT HEAVY"
    ok = ok and read(rows(heavy_drift=0.05), seeds) == {"live": {256: False, 2048: False},
                                                        "heavy": {256: True, 2048: True}}
    if not ok:
        raise RuntimeError("SELFCHECK FAIL")
    print("SELFCHECK PASS")


def main(argv):
    if argv[:1] == ["--selfcheck"]:
        selfcheck()
        return 0
    if not argv:
        raise SystemExit(__doc__)
    read(load(Path(argv[0])), list(ORDER))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
