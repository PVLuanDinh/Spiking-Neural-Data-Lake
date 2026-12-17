"""Forcing gate 4 sizing (FORCING-GATE4-PLANT-PREDATA-1211.md r1, section 2). Detached checkout;
PYTHONPATH=src, OMP_NUM_THREADS=1. Dev seeds only, never a gate seed:
  python gate4_size.py <out> <seed> ...    one sizing-<seed>.json per dev seed (mark 1,024)
  python gate4_size.py --pick <out>        delta*, basis, file sha256s -> sizing-pick.json"""

import hashlib
import json
import pathlib
import sys

from snn_data_lake.growth import feed_readout as fr

if __name__ == "__main__":
    if sys.argv[1] == "--pick":
        out = pathlib.Path(sys.argv[2])
        files = sorted(out.glob("sizing-[0-9]*.json"))
        rows = [fr.int_keys(json.loads(f.read_text())) for f in files]
        rows = [{**r, "delta": {float(k): v for k, v in r["delta"].items()}} for r in rows]
        pick = {
            **fr.gate4_delta(rows),
            "reds": {r["seed"]: r["reds"] for r in rows},
            "sizing_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
        }
        (out / "sizing-pick.json").write_text(json.dumps(pick, indent=1))
        print(json.dumps(pick, indent=1))
    else:
        out = pathlib.Path(sys.argv[1])
        out.mkdir(parents=True, exist_ok=True)
        for s in map(int, sys.argv[2:]):
            f = out / f"sizing-{s}.json"
            if not f.exists():
                f.write_text(json.dumps({**fr.pool_host(), **fr.gate4_sizing_seed(s)}))
                print(f"sizing {s} done", flush=True)
