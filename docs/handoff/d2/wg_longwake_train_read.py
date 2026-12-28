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

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_longwake_read as lr  # noqa: E402

ORDER = tuple(range(50500, 50562))  # board SEEDS.md L189, 62 fresh, disjoint from CI1 741000-743999
# amendment 1 (B 1, C fold 1): full sha256 of the PC's framesA_f32.npy, sent apart from the file
FRAMES_SHA = "184259b6652141e5e3be6937d6e751a3eee62bc56813d7277f06f35488976218"
PINNED = {  # runner hashes at the freeze commit; train_frames is checked for one value across rows
    "recurrent_pool": "4e7089a0065c", "d2_sweep": "76fbcb355ece", "e1_run": "5ef8c05c1b73",
    "wg_measure": "71c6e8000749", "wg_curve": "fbedea125684", "wg_wide": "d7f4109b9305",
    "wg_longwake": "72c3c728aa1f", "wg_longwake_train": "8d76197e1dec", "ci1_stream_vendored": "1fb26a6d1ea8",
    "shd_pack": "295eef1755e2",
}
# C fold 1: `git rev-parse <freeze>:src`, and the cloud's one _native.cpython-314t .so (s10 amendment;
# the PC build it replaces, 1f304aabf4cc, never ran a seed)
SRC_TREE = "39ace358010bd43610be73d21693a201b88b39a6"
NATIVE_SHA = "79ecb06ffe480c83d0c1341696055e074909723faac1e367608f4b28462b31cd"
OLD = "(long wake, 22,400 ticks; source 1a, SHD test-split pack)"


def read(rows, seeds):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        out = lr.read(rows, seeds)
    inputs = [r for r in rows if r["kind"] == "input" and r["seed"] in seeds]
    ticks = inputs[0]["ticks"]
    print(buf.getvalue().replace(OLD, f"(long wake, {ticks:,} ticks; source 1b, SHD train split)"), end="")
    if any(out.values()):  # C fold 3: input order is report-only; shown beside any failed line
        for k in ("block_mean", "block_norm"):
            med = np.median([r[k] for r in inputs], axis=0)
            print(f"input {k} per block (median over seeds): " + " ".join(f"{v:.4f}" for v in med))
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
    if FRAMES_SHA is None or inputs[0]["hashes"]["train_frames"] != FRAMES_SHA[:12]:
        raise SystemExit(f"REFUSED: the rows' frames are not the PC's file {FRAMES_SHA}")
    code = inputs[0]["source"]["code"]
    if SRC_TREE is None or code["src_tree"] != SRC_TREE or code["native_sha256"] != NATIVE_SHA:
        raise SystemExit(f"REFUSED: code {code} is not the pinned src tree {SRC_TREE} / native {NATIVE_SHA}")
    keys = [(r["seed"], r["kind"], r.get("arm"), r.get("n")) for r in rows]
    if len(keys) != len(set(keys)) or sorted({r["seed"] for r in rows}) != list(ORDER):
        raise SystemExit("REFUSED: duplicate rows or seeds missing")
    print(f"source: {json.dumps(inputs[0]['source'])}  train_frames {inputs[0]['hashes']['train_frames']}")
    return rows


def selfcheck():
    """Read 4's own selfcheck, then the wrapper: flat rows USABLE with the 1b label; a drifting W1
    UNUSABLE with the per-block input lines printed beside it."""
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
    for r in rows:
        if r["kind"] == "arm" and r["arm"] == "w1":
            r["blocks"] = [{"rate": 0.14 + 0.05 * i / 13, "saturated": 0.0} for i in range(14)]
        elif r["kind"] == "input":
            r["block_mean"], r["block_norm"] = [0.12] * 14, [1.5] * 14
    with contextlib.redirect_stdout(buf):
        bad = read(rows, list(range(62)))
    text = buf.getvalue()
    if out != {256: False, 2048: False} or bad != {256: True, 2048: True} or OLD in text:
        raise RuntimeError("SELFCHECK FAIL (wrapper)")
    if "812,000 ticks; source 1b" not in text or "input block_norm per block" not in text:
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
