"""Dose read reader (section 4). Stage 1: python read.py margin <out dir> -> prints and writes
<out dir>/MARGIN.json from born-*.json ONLY. Commit it as docs/handoff/join-dose/pilot/MARGIN.json.
Stage 2: python read.py full <out dir> <margin sha> -> refuses unless the committed MARGIN.json at
that sha equals the born files' margin, then opens arms-*.json and prints the reading (+ sizing)."""

import json
import pathlib
import subprocess
import sys

from snn_data_lake.growth import feed_readout as fr

COMMITTED = "docs/handoff/join-dose/pilot/MARGIN.json"


def _load(out, kind):
    cells = []
    for f in sorted(pathlib.Path(out).glob(f"{kind}-*.json")):
        cells += json.loads(f.read_text())["cells"]
    return cells


def main(stage, out, sha=None):
    born = _load(out, "born")
    margin = {"margins": fr.dose_margin(born), "seeds": sorted({c["seed"] for c in born})}
    if stage == "margin":
        pathlib.Path(out, "MARGIN.json").write_text(json.dumps(margin, indent=1))
        print(json.dumps(margin, indent=1))
        return
    shown = subprocess.run(
        ["git", "show", f"{sha}:{COMMITTED}"], capture_output=True, text=True, check=True
    ).stdout
    if json.loads(shown) != margin:
        raise SystemExit("REFUSED: the committed margin is not the born files' margin")
    cells = _load(out, "arms")
    reading = fr.dose_reading(born, cells, margin["margins"], plant="PLANT-FLIP")
    reading["sizing"] = fr.dose_sizing(cells, margin["margins"], reading["voids"])
    reading["margin_sha"] = sha
    print(json.dumps(reading, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
