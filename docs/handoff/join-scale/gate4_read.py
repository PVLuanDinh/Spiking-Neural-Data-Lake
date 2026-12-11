"""Forcing gate 4, bar-sized plant (FORCING-GATE4-PLANT-PREDATA-1211.md r1); plant = frozen delta*.
Detached checkout; PYTHONPATH=src,
OMP_NUM_THREADS=1. Order (2e):
  python gate4_read.py --null <out> <seed> ...      phase 1 per gated seed (no candidate raster)
  python gate4_read.py --null <out> --plant <seed>  phase 1 for the plant seed (marks 1,024)
  python gate4_read.py --summary <out>              M_m, c(M_m) + null shas, before any phase 2
  python gate4_read.py --run <out> <seed> ...       phase 2 (refuses without the summary)
  python gate4_read.py --run <out> --plant <seed>
  python gate4_read.py --anchor <out>               48487 BASE vs the signed drift file
                                                    (+ its shadow-reference gaps, report-only)
  python gate4_read.py --read <out>"""

import hashlib
import json
import pathlib
import sys
import time

from snn_data_lake.growth import feed_readout as fr

PLANT_MARKS = (1024,)
SIGNED = pathlib.Path(__file__).resolve().parent / "drift-read" / "drift-48487.json"
FROZEN = pathlib.Path(__file__).resolve().parent / "forcing-gate4" / "sizing" / "sizing-pick.json"
PICK = json.loads(FROZEN.read_text()) if FROZEN.exists() else {"delta": None, "basis": None}


def _delta():
    if PICK["delta"] is None:
        raise SystemExit("REFUSED: no frozen delta* (section 2): gate 4 is not run")
    return float(PICK["delta"])


def _null(out, seeds, plant):
    for seed in seeds:
        name = out / f"{'plant-' if plant else ''}null-{seed}.json"
        if name.exists():
            continue
        t = time.time()
        if plant:
            row = fr.gate3_null_seed(
                seed, marks=PLANT_MARKS, arms=fr.STAGE2_CANDIDATES, plant=_delta()
            )
        else:
            row = fr.gate3_null_seed(seed)
        name.write_text(json.dumps({**fr.pool_host(), **row}))
        print(f"null {seed} done in {time.time() - t:.0f}s", flush=True)


def _summary(out):
    result = {}
    for kind, marks in (("", fr.DRIFT_MARKS), ("plant-", PLANT_MARKS)):
        files = [
            f for f in sorted(out.glob(f"{kind}null-*.json")) if f.stem.split("-")[-1].isdigit()
        ]
        if not files:
            continue
        nulls = [json.loads(f.read_text()) for f in files]
        result[kind or "gated"] = {
            **fr.gate2_summary(nulls, marks),
            "null_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
        }
    (out / "null-summary.json").write_text(json.dumps(result, indent=1))
    print(json.dumps({k: {"M": v["M"], "c": v["c"]} for k, v in result.items()}, indent=1))


def _run(out, seeds, plant):
    if not (out / "null-summary.json").exists():
        raise SystemExit("REFUSED: phase 2 needs null-summary.json (2e)")
    for seed in seeds:
        name = out / f"{'plant-' if plant else ''}run-{seed}.json"
        if name.exists():
            continue
        nrow = json.loads((out / f"{'plant-' if plant else ''}null-{seed}.json").read_text())
        t = time.time()
        if plant:
            row = fr.gate3_seed(
                seed, nrow, marks=PLANT_MARKS, arms=fr.STAGE2_CANDIDATES, plant=_delta()
            )
        else:
            row = fr.gate3_seed(seed, nrow)
        name.write_text(json.dumps({**fr.pool_host(), **row}))
        print(f"run {seed} done in {time.time() - t:.0f}s", flush=True)


def _anchor(out):
    rows = fr.force_seed(48487, arms=("BASE",))
    signed = json.loads(SIGNED.read_text())["cells"]
    worst = 0.0
    for r in rows:
        for c in r["arms"]["BASE"]["cells"]:
            if c["gain"] != 1.0:
                continue
            s = next(
                x
                for x in signed
                if x["n"] == r["n"] and x["stream"] == c["stream"] and x["gain"] == 1.0
            )
            worst = max(worst, abs(c["gap"] - (s["joiners"][3] - s["born"][3])))
            for b, v in c["bands"].items():
                worst = max(worst, abs(v["gap"] - (s["bands"][b]["q"][3] - s["born"][3])))
    result = {"anchor_seed": 48487, "max_abs_diff": worst, "ok": worst <= 1e-9}
    nrow = json.loads(json.dumps(fr.gate3_null_seed(48487, arms=("BASE",))))
    srow = fr.gate3_seed(48487, fr.int_keys(nrow), arms=("BASE",))
    result["shadow_ref_overall_report_only"] = {
        m: e["overall"] for m, e in srow["arms"]["BASE"].items()
    }
    result["shadow_reds"] = nrow["reds"]
    (out / "anchor.json").write_text(json.dumps(result))
    print(json.dumps(result))


def _read(out):
    def load(pattern):
        return [json.loads(f.read_text()) for f in sorted(out.glob(pattern))]

    summary = json.loads((out / "null-summary.json").read_text())
    nulls = [n for n in load("null-*.json") if "seed" in n]  # skips null-summary.json
    rows = load("run-*.json")
    reading = fr.gate3_reading(
        rows,
        nulls,
        summary["gated"],
        load("plant-run-*.json"),
        load("plant-null-*.json"),
        summary["plant-"],
        pres_signed=True,  # G3's owner signed B before the read (06:49Z)
        plant_streams=("rank1", "multi") if PICK["basis"] == "both" else ("rank1",),
    )
    anchor = json.loads((out / "anchor.json").read_text())
    reading["anchor"] = anchor
    if not anchor["ok"]:
        reading.update(void=True, choice=None)
    reading["seeds"] = sorted(r["seed"] for r in rows)
    reading["plant"] = {**PICK, "frozen_sha256": hashlib.sha256(FROZEN.read_bytes()).hexdigest()}
    plant_seed = load("plant-null-*.json")[0]["seed"]
    reading["plant_realised"] = fr.gate4_realised(plant_seed, _delta())
    if PICK["basis"] == "rank1":
        reading["multi_note"] = "gate without shown teeth on this stream (multi insensitive)"
    print(json.dumps(reading, indent=1, default=str))


if __name__ == "__main__":
    mode, out = sys.argv[1], pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    rest = sys.argv[3:]
    plant = "--plant" in rest
    seeds = [int(s) for s in rest if s != "--plant"]
    {
        "--null": lambda: _null(out, seeds, plant),
        "--summary": lambda: _summary(out),
        "--run": lambda: _run(out, seeds, plant),
        "--anchor": lambda: _anchor(out),
        "--read": lambda: _read(out),
    }[mode]()
