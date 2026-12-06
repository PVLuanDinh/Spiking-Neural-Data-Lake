"""Owed line 3 pool read (WG-LINE3-PREDATA-DRAFT-1206.md s3): the recorded live stream
(wg_line3_record.py's percepts.npy, already after the brain's own input map) into TUNED and W1 at
N 256 and N 2,048, under live drive and heavy drive (min(3u, 1)); owed read 4's blocks, probes and
lines. Runs on Luan's machine only: the stream is private, and so are the rows' inputs; only the
reader's output and hashes leave the machine.

  python wg_line3.py <WORK_DIR> <OUT_DIR> <seed> [...]   # OUT_DIR/<seed>.jsonl (.part until done)
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "src"  # the src PINNED hashes; first on the path, so -I cannot pick another
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(HERE))
import snn_data_lake  # noqa: E402
from snn_data_lake import _native  # noqa: E402

if Path(snn_data_lake.__file__).resolve().parent != SRC / "snn_data_lake":
    raise RuntimeError(f"RED: snn_data_lake imported from {snn_data_lake.__file__}, not {SRC}")
NATIVE = {"native": str(Path(_native.__file__).resolve().relative_to(SRC)),
          "native_sha256": hashlib.sha256(Path(_native.__file__).read_bytes()).hexdigest()}
import wg_longwake as lw  # noqa: E402

TICKS, PER, HEAVY = 22_400, lw.BLOCK_REC * lw.FRAMES, 3.0


def stream(work):
    """The recording, checked against its own record (sha, length, recorder reds)."""
    rec = json.loads((Path(work) / "record.json").read_text())
    us = np.load(Path(work) / "percepts.npy")
    sha = hashlib.sha256(np.ascontiguousarray(us, dtype=np.float64).tobytes()).hexdigest()
    lw._check(sha == rec["percepts_sha256"], "percepts.npy != record.json's sha")
    lw._check(rec["reds"] == "1-5 held" and not rec["short"], "recording short or a red not held")
    lw._check(us.shape == (TICKS, 64), f"stream shape {us.shape}")
    return us, rec


def repeat_period(us, win=PER):
    """C+D r1: the first tick at which a 1,600-tick window recurs exactly, and its period."""
    _, ids = np.unique(us, axis=0, return_inverse=True)
    ids = ids.astype(np.int64).ravel()
    seen = {}
    for t in range(len(ids) - win + 1):
        h = hashlib.blake2b(ids[t : t + win].tobytes(), digest_size=16).digest()
        if h in seen:
            return {"first_recur_tick": t, "period": t - seen[h]}
        seen[h] = t
    return {"first_recur_tick": None, "period": None}


def run_seed(seed, out, us, rec, files):
    builders, ww = lw.pools(seed)
    ww.parity(seed)  # row (b)'s reds A-E
    heavy = np.minimum(HEAVY * us, 1.0)
    stats = lw.input_stats(us)
    lw._check(stats["distinct_after_front_end"] >= stats["ticks"] // 10, "VOID: distinct inputs")
    two = us[: 2 * PER]  # D: the probe copy leaves the stream untouched
    a, _ = lw.run_arm(builders[("w1", 256)](), two, probes=(1,), blocks=2)
    b, _ = lw.run_arm(builders[("w1", 256)](), two, probes=(), blocks=2)
    lw._check(json.dumps(a[1]) == json.dumps(b[1]), "probe disturbed the stream")
    busy = int(np.argmax(stats["block_norm"]))  # C: report-only busiest natural block
    hs = {k: hashlib.sha256(v.read_bytes()).hexdigest()[:12] for k, v in files.items()}
    hs["percepts"] = rec["percepts_sha256"][:12]
    row = {"seed": seed, "kind": "input", **stats, "heavy_nonzero_one": float((heavy >= 1).mean()),
           "busiest_block": busy, **repeat_period(us), "record": rec, "pool_code": NATIVE,
           "hashes": hs}
    out.write(json.dumps(row) + "\n")
    for drive, xs in (("live", us), ("heavy", heavy)):
        for (arm, n), build in builders.items():
            blocks, probe = lw.run_arm(build(), xs)
            out.write(json.dumps({"seed": seed, "kind": "arm", "drive": drive, "arm": arm, "n": n,
                                  "blocks": blocks, "probes": {str(k): v for k, v in probe.items()},
                                  "hashes": hs}) + "\n")
    for (arm, n), build in builders.items():
        xs = us[busy * PER : (busy + 1) * PER]
        blocks, probe = lw.run_arm(build(), xs, probes=(1,), blocks=1)
        out.write(json.dumps({"seed": seed, "kind": "busiest", "arm": arm, "n": n, "block": busy,
                              "blocks": blocks, "probes": {"1": probe[1]}, "hashes": hs}) + "\n")


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    import wg_measure as wm
    import wg_wide as ww

    us, rec = stream(argv[0])
    files = {**ww.FILES, "wg_longwake": HERE / "wg_longwake.py",
             "wg_line3": Path(__file__).resolve(), "wg_line3_record": HERE / "wg_line3_record.py"}
    out = Path(argv[1]).resolve()
    lw._check(not any((p / ".git").exists() for p in out.parents), "OUT_DIR lies in a git worktree")
    out = str(out)
    wm._per_seed(out, [int(s) for s in argv[2:]], lambda s, f: run_seed(s, f, us, rec, files))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
