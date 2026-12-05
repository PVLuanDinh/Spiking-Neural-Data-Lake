"""D12 PHASE-1 basis probe (read-only, CPU, < 2 min). NOT the instrument. Writes only probe_basis.json beside itself.
Reads the TRAIN gz only (dev speakers 10, 11 live in it); the official test file is never named here.
Measures: (1) event->anchored-stretch rebuild == memmap framesA rows (byte-equal) for N dev recordings;
(2) BASE-G h64 (E2-G_s0 best.pt) accuracy at p=0 (rebuilt) vs memmap frames; (3) p=1; (4) per-draw SD at
deletion p=0.3 and jitter sigma=2 bins over K draws; (5) wall time per (level, draw) pass."""

import json
import os
import sys
import time

import numpy as np
import torch

SHARED = r"D:\AI-project\lanes\tickets\SHOWCASE-EXP\shared"
sys.path.insert(0, SHARED)
import shd_frames as F  # noqa: E402
from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet  # noqa: E402

MEMMAP = r"D:\AI-project\data\shd\memmap"
CKPT = r"D:\AI-project\lanes\tickets\SHOWCASE-EXP\e2\out\E2-G_s0\best.pt"
N, K = int(os.environ.get("D12_N", "300")), 8
HERE = os.path.dirname(os.path.abspath(__file__))


def anchored(times, units, t0, t1):
    span = (t1 - t0) or 1.0
    fr = np.zeros((F.T_BINS, F.CHANNELS), np.float32)
    b = np.clip(np.floor(F.T_BINS * (times - t0) / span).astype(np.int64), 0, F.T_BINS - 1)
    np.add.at(fr, (b, units.astype(np.int64)), 1.0)
    return fr


def perturb(rec, rid, p=0.0, sigma=0.0, draw=0, axis=0):
    t, u = rec["times"], rec["units"]
    t0, t1 = (float(t.min()), float(t.max())) if len(t) else (0.0, 1.0)
    rng = np.random.default_rng([12, axis, draw, int(rid)])
    if p > 0:
        keep = rng.random(len(t)) >= p
        t, u = t[keep], u[keep]
    if sigma > 0:
        t = t + rng.normal(0.0, sigma * ((t1 - t0) or 1.0) / F.T_BINS, len(t))
    return anchored(t, u, t0, t1)


def acc(net, frames, y):
    s, _ = F.readouts(net, torch.from_numpy(frames))
    return F.accuracy(s, torch.from_numpy(y))


def main():
    torch.set_num_threads(4)
    t_start = time.perf_counter()
    spk = np.load(os.path.join(MEMMAP, "speakers.npy"))
    lab = np.load(os.path.join(MEMMAP, "labels.npy"))
    dv = np.flatnonzero(np.isin(spk, (10, 11)))
    ids = dv[np.linspace(0, len(dv) - 1, N).astype(int)]
    xm = np.load(os.path.join(MEMMAP, "framesA_f32.npy"), mmap_mode="r")
    t0 = time.perf_counter()
    recs = F.read_recordings(F.TRAIN_GZ, ids)
    t_read = time.perf_counter() - t0
    y = lab[ids].astype(np.int64)
    assert all(r["label"] == int(lab[i]) for r, i in zip(recs, ids)), "label mismatch"
    base = np.stack([perturb(r, i) for r, i in zip(recs, ids)])
    mm = np.array(xm[ids], copy=True)
    eq = [bool(np.array_equal(base[k], mm[k])) for k in range(N)]
    sd = torch.load(CKPT, map_location="cpu", weights_only=True)
    net = EpropAudioNet(hidden=sd["W_rec"].shape[0], kappa=0.9)
    net.load_state_dict(sd)
    out = {"N": N, "K": K, "ids_first_last": [int(ids[0]), int(ids[-1])], "t_read_s": t_read,
           "rebuild_equal_count": int(sum(eq)), "acc_memmap": acc(net, mm, y), "acc_rebuilt_p0": acc(net, base, y),
           "acc_p1": acc(net, np.stack([perturb(r, i, p=1.0) for r, i in zip(recs, ids)]), y),
           "b_out_argmax": int(net.b_out.argmax()), "class_share_in_probe": np.bincount(y, minlength=20).tolist()}
    for name, kw in (("del_p0.3", {"p": 0.3, "axis": 0}), ("jit_s2", {"sigma": 2.0, "axis": 1}),
                     ("jit_s0.5", {"sigma": 0.5, "axis": 1}), ("del_p0.8", {"p": 0.8, "axis": 0})):
        t0 = time.perf_counter()
        a = [acc(net, np.stack([perturb(r, i, draw=d, **kw) for r, i in zip(recs, ids)]), y) for d in range(K)]
        out[name] = {"accs": a, "mean": float(np.mean(a)), "sd": float(np.std(a, ddof=1)),
                     "s_per_pass": (time.perf_counter() - t0) / K}
    out["n_events_mean"] = float(np.mean([len(r["times"]) for r in recs]))
    out["wall_s"] = time.perf_counter() - t_start
    with open(os.path.join(HERE, "probe_basis.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("class_share_in_probe",)}))


if __name__ == "__main__":
    main()
