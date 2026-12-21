"""Owed read 1b reader (WG-LONGWAKE-TRAIN-PREDATA-DRAFT-1221.md): read 4's frozen lines, read by read
4's own `read`, on wg_longwake_train.py's rows. Only the source label of the verdict line changes.

usage: python wg_longwake_train_read.py <OUT_DIR>
       python wg_longwake_train_read.py --selfcheck
"""

import contextlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_longwake_read as lr  # noqa: E402

ORDER = ()  # filled in its own commit when the board passes the line
PINNED = {}  # runner hashes at that commit; train_frames and code are checked for one value across rows
OLD = "(long wake, 22,400 ticks; source 1a, SHD test-split pack)"


def read(rows, seeds):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = lr.read(rows, seeds)
    ticks = next(r["ticks"] for r in rows if r["kind"] == "input")
    print(buf.getvalue().replace(OLD, f"(long wake, {ticks:,} ticks; source 1b, SHD train split)"), end="")
    return out


def load(d):
    if list(d.glob("*.part")):
        raise SystemExit("REFUSED: crashed attempts present")
    rows = [json.loads(x) for f in sorted(d.glob("*.jsonl")) for x in f.read_text().splitlines()]
    if not ORDER or any(r["seed"] not in ORDER for r in rows):
        raise SystemExit("REFUSED: a seed outside the board's block (or ORDER unset)")
    if any({k: v for k, v in r["hashes"].items() if k != "train_frames"} != PINNED for r in rows):
        raise SystemExit(f"REFUSED: a row's hashes differ from the pinned runner {PINNED}")
    inputs = [r for r in rows if r["kind"] == "input"]
    if len({r["hashes"]["train_frames"] for r in rows}) != 1 or len(
            {json.dumps(r["source"], sort_keys=True) for r in inputs}) != 1:
        raise SystemExit("REFUSED: rows from more than one frames file or code identity")
    keys = [(r["seed"], r["kind"], r.get("arm"), r.get("n")) for r in rows]
    if len(keys) != len(set(keys)) or sorted({r["seed"] for r in rows}) != list(ORDER):
        raise SystemExit("REFUSED: duplicate rows or seeds missing")
    print(f"source: {json.dumps(inputs[0]['source'])}  train_frames {inputs[0]['hashes']['train_frames']}")
    return rows


def selfcheck():
    """Read 4's own selfcheck, then the label swap on flat synthetic rows: USABLE, labelled 1b."""
    lr.selfcheck()
    cool = {p: {"rate_last": 0.0, "first_below_1pct": 2} for p in lr.PROBES}
    rows = []
    for s in range(62):
        rows.append({"seed": s, "kind": "input", "distinct_after_front_end": 800000, "ticks": 812000,
                     "max_step_change": 0.1})
        rows += [{"seed": s, "kind": "arm", "arm": a, "n": n, "probes": cool,
                  "blocks": [{"rate": 0.14, "saturated": 0.0}] * 14}
                 for a in ("tuned", "w1") for n in (256, 2048)]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = read(rows, list(range(62)))
    text = buf.getvalue()
    if out != {256: False, 2048: False} or OLD in text or "812,000 ticks; source 1b" not in text:
        raise RuntimeError("SELFCHECK FAIL (wrapper)")
    print("SELFCHECK PASS (wrapper)")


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
