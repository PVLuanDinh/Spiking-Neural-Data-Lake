"""One-grower T4 A/B (record specs/022-unified-brain-arc/evidence/one-grower-t4-sign-1205.md sections 2
and 3): per seed, SIGNED vs its unconstrained TWIN on the same stream, both with the online readout on;
score = mean held-out accuracy of the last 10 trajectory rows. NOT RUN until the owner's margin line.
Usage: python tools/t4_sign_ab.py OUT.jsonl SEED_LO SEED_HI   |   python tools/t4_sign_ab.py summary OUT.jsonl"""

import json
import subprocess
import sys

import torch

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove, SyntheticPerceptStream
from snn_data_lake.readout.online_readout import OnlineReadout

TICKS, LAST = 1200, 10


def _score(seed, signed):
    torch.set_num_threads(1)
    eng = NeurogenesisSelfImprove(seed=seed, device="cpu", online_readout=OnlineReadout("delta"))
    eng._signed = signed
    stream = SyntheticPerceptStream(seed=seed)
    for _ in range(TICKS):
        eng.observe(*stream.next())
        eng.tick()
    accs = [a for _t, _u, a in eng.trajectory][-LAST:]
    zero = sum(r.get("zero_rows", 0) for r in eng.refit_records)
    return (sum(accs) / len(accs) if accs else 0.0), len(eng.trajectory), zero


def main(out, lo, hi):
    done = set()
    try:
        with open(out, encoding="utf-8") as f:
            done = {json.loads(line)["seed"] for line in f}
    except FileNotFoundError:
        pass
    sha = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    for seed in range(lo, hi):
        if seed in done:
            continue
        try:
            s, ns, zero = _score(seed, True)
            t, nt, _ = _score(seed, False)
            row = {"seed": seed, "signed": s, "twin": t, "d": s - t, "rows": [ns, nt], "zero": zero}
        except Exception as exc:  # an erroring seed is a miss for SIGNED, never dropped
            row = {"seed": seed, "error": f"{type(exc).__name__}: {exc}", "d": -1.0}
        row.update(sha=sha, torch=torch.__version__, python=sys.version, threads=1)
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")


def summary(out, lo=4000, hi=4040, margin=-0.02):
    import math
    import statistics

    from scipy.stats import t as student_t

    rows = {}
    with open(out, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            rows[r["seed"]] = r
    d = [rows[s]["d"] if s in rows else -1.0 for s in range(lo, hi)]
    n = len(d)
    mean, sd = statistics.mean(d), statistics.stdev(d)
    half = student_t.ppf(0.95, n - 1) * sd / math.sqrt(n)
    lower, upper = mean - half, mean + half
    mde = (1.6449 + 0.8416) * sd / math.sqrt(n)
    if lower > margin:
        outcome = "NO REGRESSION"
    elif upper < 0 and mde <= abs(margin):
        outcome = "REGRESSION"
    else:
        outcome = "INCONCLUSIVE"
    return {
        "n": n,
        "mean_d": mean,
        "sd": sd,
        "L": lower,
        "U": upper,
        "mde": mde,
        "margin": margin,
        "outcome": outcome,
    }


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        print(json.dumps(summary(sys.argv[2]), indent=1))
    else:
        main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
