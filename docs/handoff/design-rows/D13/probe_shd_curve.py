"""D13 PHASE-1 basis probe (read-only, CPU): eval-time v_th sweep on EXISTING SHD DEV checkpoints.

Reads: the D-296 memmap (DEV ids only, speakers 10/11), e2/out/<arm>_s<k>/best.pt. Writes: probe_shd_curve.json beside
this file. Never opens the SHD test file; constructs no Brain; never touches the lake.
Accuracy = argmax of EpropAudioNet.forward's logits_sum (== shd_frames S_sum, pinned bit-identical); rate = forward's
latent_sum / (B*T*hidden): spikes per hidden unit per step, from the SAME pass.
"""

import json
import os
import sys
import time

import numpy as np
import torch

MEMMAP = r"D:\AI-project\data\shd\memmap"
E2OUT = r"D:\AI-project\lanes\tickets\SHOWCASE-EXP\e2\out"
DEV_SPK = (10, 11)
SCALES = (0.25, 0.35, 0.5, 0.7, 0.85, 1.0, 1.2, 1.5, 2.0, 2.8, 4.0, 5.6, 8.0)
RUNS = sys.argv[1:] or ["A6C-BASE_s6", "A6C-BASE_s7", "A6C-BASE_s8", "A6C-BASE_s9"]

from snn_data_lake.sensorimotor.eprop_shd import NUM_CLASSES, EpropAudioNet  # noqa: E402


def main():
    torch.set_num_threads(4)
    x = np.load(os.path.join(MEMMAP, "framesA_f32.npy"), mmap_mode="r")
    y = np.load(os.path.join(MEMMAP, "labels.npy"))
    spk = np.load(os.path.join(MEMMAP, "speakers.npy"))
    dv = np.flatnonzero(np.isin(spk, DEV_SPK))
    xd = torch.from_numpy(np.array(x[dv], dtype=np.float32, copy=True))
    yd = torch.from_numpy(y[dv].astype(np.int64))
    out = {"n_dev": int(len(dv)), "scales": SCALES, "runs": {}}
    for run in RUNS:
        sd = torch.load(os.path.join(E2OUT, run, "best.pt"), map_location="cpu", weights_only=True)
        h, c = sd["W_in"].shape
        net = EpropAudioNet(channels=c, num_classes=NUM_CLASSES, hidden=h, kappa=0.9, seed=0)
        net.load_state_dict(sd)
        net.eval()
        v0 = net.v_th
        rows = []
        for s in SCALES:
            net.v_th = v0 * s
            t0 = time.perf_counter()
            correct, spikes = [], 0.0
            with torch.no_grad():
                for a in range(0, len(dv), 128):
                    ls, lat = net.forward(xd[a:a + 128])
                    correct.append((ls.argmax(1) == yd[a:a + 128]).numpy())
                    spikes += float(lat.sum())
            corr = np.concatenate(correct)
            rate = spikes / (len(dv) * xd.shape[1] * h)
            rows.append({"scale": s, "acc": float(corr.mean() * 100), "rate": rate,
                         "correct_bits": np.packbits(corr).tobytes().hex(), "s": time.perf_counter() - t0})
        net.v_th = v0
        out["runs"][run] = {"hidden": int(h), "channels": int(c), "v_th0": v0, "rows": rows}
        print(run, h, [(r["scale"], round(r["acc"], 1), round(r["rate"], 4)) for r in rows], flush=True)
    here = os.path.dirname(os.path.abspath(__file__))
    name = os.environ.get("D13_OUT", "probe_shd_curve.json")  # A2/B5: a dedicated output never overwrites the base
    with open(os.path.join(here, os.path.basename(name)), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
