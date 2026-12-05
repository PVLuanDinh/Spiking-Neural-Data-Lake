"""L1c Amendment 5 (specs/022-unified-brain-arc/evidence/l1c-online-readout.md section 7): the powered
re-measure of the drifting-chain control. Per seed, margin = live_acc(DELTA) - live_acc(BATCH) under
ClosingGate(3) on the 600-row chain flipping every 100 (the in-tree test's harness, unchanged).
Usage: python tools/l1c_margin_campaign.py OUT.jsonl SEED_LO SEED_HI  (half-open; resumes)."""

import json
import subprocess
import sys

import torch

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.readout.online_readout import ClosingGate, OnlineReadout, _chain, _feed


def _live(seed, readout):
    torch.set_num_threads(1)
    eng = NeurogenesisSelfImprove(
        seed=seed, device="cpu", refit_every=1, online_readout=readout, growth_gate=ClosingGate(3)
    )
    _feed(eng, _chain(seed, 600, flip_every=100))
    return eng.state()["live_accuracy"]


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
            b, d = _live(seed, None), _live(seed, OnlineReadout("delta"))
            row = {"seed": seed, "batch": b, "delta": d, "margin": d - b}
        except Exception as exc:  # Amendment 5: an erroring seed is a miss, never dropped
            row = {"seed": seed, "error": f"{type(exc).__name__}: {exc}", "margin": -1}
        row.update(sha=sha, torch=torch.__version__)
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
