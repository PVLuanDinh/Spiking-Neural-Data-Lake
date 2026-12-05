"""L1c Amendment 5 (specs/022-unified-brain-arc/evidence/l1c-online-readout.md section 7): the powered
re-measure of the drifting-chain control. Per seed, margin = live_acc(DELTA) - live_acc(BATCH) under
ClosingGate(3) on the 600-row chain flipping every 100 (the in-tree test's harness, unchanged).
Usage: python tools/l1c_margin_campaign.py OUT.jsonl SEED_LO SEED_HI  (half-open; resumes)."""

import json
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
    for seed in range(lo, hi):
        if seed in done:
            continue
        b, d = _live(seed, None), _live(seed, OnlineReadout("delta"))
        with open(out, "a", encoding="utf-8") as f:
            f.write(json.dumps({"seed": seed, "batch": b, "delta": d, "margin": d - b}) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
