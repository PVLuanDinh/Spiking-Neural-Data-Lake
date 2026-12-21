"""Owed read 2 reader (WG-STAB256-PREDATA-1206.md): row (b)'s frozen stability lines
(wg_wide_dev.stability, arms passed in) on wg_stab256/<seed>.jsonl. The verdict is W1's; 1.5 and 2.0
are report only.

usage: python wg_stab256_read.py [wg_stab256/]
"""

import contextlib
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_wide_dev as dev  # noqa: E402

ORDER = tuple(range(49081, 49143))  # board L102 (part M's claim block, SPENT), re-used (C+D R)
ARMS = ("tuned", "w1", "w15", "w20")
REPORT_ONLY = ("w15", "w20")
PINNED = {  # runner hashes (wg_stab256 at 370723eb)
    "recurrent_pool": "7442cd7fec39", "d2_sweep": "245dab3010e8", "e1_run": "5ef8c05c1b73",
    "wg_measure": "71c6e8000749", "wg_curve": "fbedea125684", "wg_wide": "d7f4109b9305",
    "wg_stab256": "8acf9d21a174",
}


def main(path):
    d = Path(path)
    if list(d.glob("*.part")):
        raise SystemExit(f"REFUSED: crashed attempts: {sorted(p.name for p in d.glob('*.part'))}")
    rows = [json.loads(x) for f in sorted(d.glob("*.jsonl")) for x in f.read_text().splitlines()]
    if any(r["seed"] not in ORDER for r in rows):
        raise SystemExit("REFUSED: a seed outside the board's block")
    if any(r["hashes"] != PINNED for r in rows):
        raise SystemExit(f"REFUSED: a row's hashes differ from the pinned runner {PINNED}")
    keys = [(r["seed"], r["arm"]) for r in rows]
    if len(keys) != len(set(keys)) or sorted({r["seed"] for r in rows}) != list(ORDER):
        raise SystemExit("REFUSED: duplicate rows or seeds missing from the block")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        unusable = dev.stability(rows, ORDER, ARMS)
    for line in buf.getvalue().splitlines():
        tag = line.split()[1].rstrip(":")
        print(line + ("  [report only]" if tag in REPORT_ONLY else ""))
    verdict = "W1 USABLE AT 256 ON THESE STREAMS"
    if unusable["w1"]:
        verdict = "W1 UNUSABLE AT 256 (line above)"
    print(f"VERDICT: {verdict} (N 256, k 8, fixture multi + wake streams, constant threshold)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else HERE / "wg_stab256"))
