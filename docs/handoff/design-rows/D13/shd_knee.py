"""D13 SHD DEV adapter (exploratory, A2.6): descriptive knee, the W128/W512 dense known positive,
A2.1's check.

Reads the D-296 memmap (DEV speakers 10/11 only; the SHD test file is never opened) and e2/out
checkpoints.
Constructs no Brain and never touches the lake. Writes shd_knee.json beside this file.
  1. Descriptive knee (A2.2) on probe_shd_curve.json (A6C-BASE s6-s9), per-point SE by a
  2000-resample
     bootstrap over the stored per-utterance correctness bits.
  2. A3.2 known positive: W128 levels re-swept at rates r_B + (-0.03, -0.02, -0.01, +0.005, +0.015,
  +0.025)
     around each W512 trained point (scale 1.0); delete trigger A4.7 (d): LB <= 0 on either seed.
  3. A2.1: the standalone SHD design (looks 7/14/21/27) re-checked at 200,000 simulations.
"""

import json
import math
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from snn_data_lake.sensorimotor.eprop_shd import NUM_CLASSES, EpropAudioNet  # noqa: E402

import rate_knee as rk  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MEMMAP = r"D:\AI-project\data\shd\memmap"
E2OUT = r"D:\AI-project\lanes\tickets\SHOWCASE-EXP\e2\out"
DEV_SPK = (10, 11)
OFFSETS = (-0.03, -0.02, -0.01, 0.005, 0.015, 0.025)
RATE_TOL = 0.0015
BOOT = 2000


def boot_se(bits, rng):
    n = len(bits)
    idx = rng.integers(0, n, (BOOT, n))
    return float(bits[idx].mean(1).std(ddof=1) * 100)


def unpack(hexbits, n):
    return np.unpackbits(np.frombuffer(bytes.fromhex(hexbits), dtype=np.uint8))[:n].astype(float)


def descriptive_knee(rng):
    d = json.load(open(os.path.join(HERE, "probe_shd_curve.json"), encoding="utf-8"))
    n = d["n_dev"]
    out, pooled = {}, []
    for run, v in d["runs"].items():
        rows = v["rows"]
        p, r, a = ([x[k] for x in rows] for k in ("scale", "rate", "acc"))
        se = [boot_se(unpack(x["correct_bits"], n), rng) for x in rows]
        br = rk.branch(p, r, a, chance=5.0)
        rb, ab, sb = (np.array([z[i] for i in br]) for z in (r, a, se))
        out[run] = {
            "branch_n": len(br),
            "curve": rk.curve_exists(rb, ab, rng),
            "knee": rk.knee(rb, ab, se=sb, rng=rng),
            "se_pp_median": float(np.median(se)),
        }
        keep = [i for i, x in enumerate(rows) if x["scale"] >= 1.0]  # common rate-limited range
        pooled.append(([r[i] for i in keep], [a[i] for i in keep]))
    out["pooled_scales_ge_1"] = rk.knee_ci(pooled, rng)
    return out


class Evaluator:
    def __init__(self):
        x = np.load(os.path.join(MEMMAP, "framesA_f32.npy"), mmap_mode="r")
        y = np.load(os.path.join(MEMMAP, "labels.npy"))
        spk = np.load(os.path.join(MEMMAP, "speakers.npy"))
        dv = np.flatnonzero(np.isin(spk, DEV_SPK))
        self.x = torch.from_numpy(np.array(x[dv], dtype=np.float32, copy=True))
        self.y = torch.from_numpy(y[dv].astype(np.int64))
        self.n = len(dv)

    def net(self, run):
        sd = torch.load(os.path.join(E2OUT, run, "best.pt"), map_location="cpu", weights_only=True)
        h, c = sd["W_in"].shape
        net = EpropAudioNet(channels=c, num_classes=NUM_CLASSES, hidden=h, kappa=0.9, seed=0)
        net.load_state_dict(sd)
        net.eval()
        return net

    @torch.no_grad()
    def point(self, net, scale, v0):
        net.v_th = v0 * scale
        bits, spikes = [], 0.0
        for a in range(0, self.n, 128):
            ls, lat = net.forward(self.x[a : a + 128])
            bits.append((ls.argmax(1) == self.y[a : a + 128]).numpy())
            spikes += float(lat.sum())
        net.v_th = v0
        bits = np.concatenate(bits).astype(float)
        return spikes / (self.n * self.x.shape[1] * net.hidden), float(bits.mean() * 100), bits


def find_scale(ev, net, v0, target, lo=0.5, hi=4.0):
    """Bisection on log(scale): rate falls monotonically as the threshold scale rises (probe)."""
    for _ in range(14):
        mid = math.sqrt(lo * hi)
        r, a, bits = ev.point(net, mid, v0)
        if abs(r - target) <= RATE_TOL:
            return mid, r, a, bits
        lo, hi = (mid, hi) if r > target else (lo, mid)
    return mid, r, a, bits


def known_positive(rng):
    ev = Evaluator()
    out = {}
    for s in (0, 1):
        b = ev.net(f"W512_s{s}")
        rB, aB, bitsB = ev.point(b, 1.0, b.v_th)
        a_net = ev.net(f"W128_s{s}")
        v0 = a_net.v_th
        levels = []
        for o in OFFSETS:
            sc, r, a, bits = find_scale(ev, a_net, v0, rB + o)
            levels.append({"offset": o, "scale": sc, "rate": r, "acc": a, "se": boot_se(bits, rng)})
        m = rk.matched([(x["rate"], x["acc"], x["se"]) for x in levels], rB, aB)
        out[f"s{s}"] = {
            "B_rate": rB,
            "B_acc": aB,
            "B_se": boot_se(bitsB, rng),
            "levels": levels,
            "matched": m,
            "pass": "lb" in m and m["lb"] > 0,
        }
        print(f"s{s}", json.dumps(out[f"s{s}"]["matched"]), flush=True)
    out["delete_trigger_d_fires"] = not all(out[k]["pass"] for k in ("s0", "s1"))
    return out


def main():
    torch.set_num_threads(4)
    rng = np.random.default_rng(20261106)
    t0 = time.time()
    res = {"descriptive_knee": descriptive_knee(rng)}
    res["known_positive"] = known_positive(rng)
    res["a21_design_200k"] = rk.obf_t_design(
        [7, 14, 21, 27], 4.5, 2.5, [9.144, 2.892, 2.111, 1.826], 200_000, np.random.default_rng(1)
    )
    res["wall_s"] = time.time() - t0
    with open(os.path.join(HERE, "shd_knee.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, default=float)
    print(json.dumps(res["a21_design_200k"]), "wall", round(res["wall_s"]))


if __name__ == "__main__":
    main()
