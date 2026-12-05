"""CI-IN AGN 10x RE-TEST at 640 encoder units (PREREG-CI-IN-AGN-RETEST640-DRAFT.md r3; P8 amendment item 2).

agn.py's r1 harness, unchanged except what s1 of the re-test lists: EpropAudioNet hidden = 640 for every arm, and the
brain's pool at N = 256 with a DENSE 256 x 640 W_in from recurrent_pool.make_pool(..., n=256, n_in=640) (PYTHONPATH must
point at a tree whose make_pool takes n_in, e.g. res-widen-1203 at 9df8384d; the pin asserts n_in = 64 equals
make_reservoir). Fresh seed block >= 9420. Contrast (b) only: arms AGN and UNT.

  python agn640.py range                 -> range640.json   s3 precondition (i): pool firing-rate band + SCALE x10/x0.1 reds
  python agn640.py ceiling               -> ceiling640.json own-target next-frame accuracy, epochs 1 vs 30, seeds 9420-9424
  python agn640.py sim                   -> sim640.json     s3 familywise alpha / mde with r1's SD of (b) = 0.034
  python agn640.py run --seed S --arm A  -> out_agn640/S_A.json (refused until FREEZE-AGN-RETEST640.md pins the prereg)

Every run prints the mean |W_in u| (the drive, s1) and the pool's mean firing rate.
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import agn  # noqa: E402  (r1 harness: splits, targets, train, weights_sha, the probe path)
import conf_rs5 as rs  # noqa: E402

NIN, HIDDEN, SEED0, CHECK_N = 640, 640, 9420, 200
PREREG = os.path.join(os.path.dirname(HERE), "PREREG-CI-IN-AGN-RETEST640-DRAFT.md")
FREEZE = os.path.join(os.path.dirname(HERE), "FREEZE-AGN-RETEST640.md")  # written at freeze: "sha256 <hex>"
BAND = (0.5, 2.0)  # s3 (i): per-arm pool rate at 640 within [0.5x, 2x] of UNT at 64, seed 9400
MARGIN, SD_B, CAP, LOOKS = 0.05, 0.034, 30, (10, 15, 20, 25, 30)
_tap = {"drive": [], "rate": [], "scale": 1.0, "nin": NIN}


def _wide(seed):
    from snn_data_lake.engine import brain as b
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir.recurrent_pool import make_pool

    pool = make_pool(
        "lsm", PD_POOL_CONFIG, b.reservoir_recording_seed(seed), "carried", window=0, n=256, n_in=_tap["nin"]
    )
    if _tap["scale"] != 1.0:  # planted red only (range command)
        pool.w_in = pool.w_in * _tap["scale"]
    percept = pool.percept

    def tapped(u):
        _tap["drive"].append(float(np.abs(pool.w_in @ np.asarray(u, np.float64)).mean()))
        phi = percept(u)
        _tap["rate"].append(float(np.mean(phi)))
        return phi

    pool.percept = tapped
    return pool


def install():
    """agn.py at 640: hidden 640 (agn.train reads the module global at call time) and the dense wide pool."""
    from snn_data_lake.engine import brain as b
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir.recurrent_pool import make_pool

    p64 = make_pool("lsm", PD_POOL_CONFIG, b.reservoir_recording_seed(1), "carried", window=0, n=256, n_in=64)
    if not np.array_equal(p64.w_in, b.make_reservoir(1).w_in):
        sys.exit("REFUSED: the widened constructor differs from make_reservoir at n_in 64 (the widening's pin)")
    agn.HIDDEN = HIDDEN
    b.make_reservoir = _wide


def _reset_tap():
    _tap["drive"].clear()
    _tap["rate"].clear()


def _pool_rate(arm, seed, X, y, learn, mean, sd, recs):
    """Mean pool firing rate over `recs` for one arm's encoder (the s3 (i) quantity) and the mean drive."""
    import conf_enc as ce

    net = agn.train(seed, arm, X, y, learn, mean, sd)[0]
    Zc = ce.zbar_all(net, X, np.asarray(learn), mean, sd)
    c, _r = ce.solve_c_enc(Zc, learn)
    _reset_tap()
    ce.features_enc(Zc, recs, c, rs.sub("s_pool", seed) % 1_000_000)
    return float(np.mean(_tap["rate"])), float(np.mean(_tap["drive"]))


def cmd_range():
    """s3 (i): the 64 regime's UNT rate (seed 9400) is the reference; every arm at 640 must sit in [0.5x, 2x];
    SCALE x10 and x0.1 on W_in must each LEAVE the band (else the check is blind = halt, never a null)."""
    X, y, spk = rs.load()
    learn, _score = agn.splits(y, spk)
    mean, sd = agn.load_norm()
    recs = [int(r) for r in learn[:CHECK_N]]
    _tap["nin"], agn.HIDDEN = 64, 64
    ref, ref_drive = _pool_rate("UNT", 9400, X, y, learn, mean, sd, recs)
    _tap["nin"], agn.HIDDEN = NIN, HIDDEN
    out = {"ref_unt64": ref, "ref_drive": ref_drive, "band": [BAND[0] * ref, BAND[1] * ref], "arms": {}, "plants": {}}
    for arm in ("UNT", "AGN"):
        r, d = _pool_rate(arm, SEED0, X, y, learn, mean, sd, recs)
        out["arms"][arm] = {"rate": r, "drive": d, "in_band": BAND[0] * ref <= r <= BAND[1] * ref}
    for s in (10.0, 0.1):
        _tap["scale"] = s
        r, d = _pool_rate("UNT", SEED0, X, y, learn, mean, sd, recs)
        out["plants"][f"x{s}"] = {"rate": r, "drive": d, "left_band": not (BAND[0] * ref <= r <= BAND[1] * ref)}
    _tap["scale"] = 1.0
    out["verdict"] = (
        "OK"
        if all(a["in_band"] for a in out["arms"].values()) and all(p["left_band"] for p in out["plants"].values())
        else "HALT"
    )
    json.dump(out, open(os.path.join(HERE, "range640.json"), "w"), indent=1)
    print(json.dumps(out))


def _next_frame_acc(net, X, held, mean, sd):
    import torch

    hits = tot = 0
    with torch.no_grad():
        for i in range(0, len(held), 50):
            raw = [np.asarray(X[r], np.float64) for r in held[i : i + 50]]
            x = net.flatten_frames(torch.as_tensor(np.stack([rs.norm_apply(f, mean, sd) for f in raw])).float())
            tg = np.stack([agn.next_targets(f) for f in raw])
            b, h = x.shape[0], net.hidden
            w_rec = net.W_rec * net.offdiag_mask(x.device)
            v = z = torch.zeros(b, h)
            yint = torch.zeros(b, net.num_classes)
            for t in range(x.shape[1] - 1):
                v = net.alpha * v - net.v_th * z + x[:, t] @ net.W_in.t() + z @ w_rec.t()
                z = (v >= net.v_th).float()
                yint = net.kappa * yint + z @ net.W_out.t()
                hits += int(((yint + net.b_out).argmax(1).numpy() == tg[:, t]).sum())
                tot += b
    return hits / tot


def cmd_ceiling_run():
    X, y, spk = rs.load()
    learn, _score = agn.splits(y, spk)
    mean, sd = agn.load_norm()
    out = {}
    for seed in range(SEED0, SEED0 + 5):
        task1, _recs = agn.task1_recs(seed, y, learn)
        held = [int(r) for r in learn if y[r] not in task1][:CHECK_N]
        row = {}
        for ep in (1, 30):
            row[f"epoch_{ep}"] = _next_frame_acc(
                agn.train(seed, "AGN", X, y, learn, mean, sd, epochs=ep)[0], X, held, mean, sd
            )
        out[seed] = row
        print(seed, row, flush=True)
    e30 = float(np.mean([r["epoch_30"] for r in out.values()]))
    out["mean_epoch_30"] = e30
    out["target_limited"] = abs(e30 - 0.17) <= 0.02  # s3: a null then is TARGET-limited (structural argument)
    json.dump(out, open(os.path.join(HERE, "ceiling640.json"), "w"), indent=1)
    print(json.dumps(out))


def cmd_sim(draws=100_000, rng_seed=20261205):
    """s3: familywise alpha of the 5-look plan (alpha 0.05/5 per look, futility as r1) and the mde at n = 10, with
    r1's look-1 SD of (b) = 0.034 (measured at 64 units, disclosed). Must read familywise <= .05 before seed 1."""
    from scipy import stats

    rng = np.random.default_rng(rng_seed)
    alpha = 0.05 / len(LOOKS)

    def run(effect):
        x = rng.normal(effect, SD_B, size=(draws, CAP))
        eff = np.zeros(draws, bool)
        done = np.zeros(draws, bool)
        for n in LOOKS:
            xs = x[:, :n]
            mu, se = xs.mean(1), xs.std(1, ddof=1) / np.sqrt(n)
            t = stats.t.ppf(1 - alpha, n - 1)
            lb, ub = mu - t * se, mu + t * se
            e = ~done & (lb > 0)
            fut = ~done & ~e & (ub < MARGIN) & (lb <= 0)
            eff |= e
            done |= e | fut
        return float(eff.mean())

    n = LOOKS[0]
    mde = (stats.t.ppf(1 - alpha, n - 1) + stats.t.ppf(0.8, n - 1)) * SD_B / np.sqrt(n)
    out = {
        "sd_b": SD_B,
        "looks": list(LOOKS),
        "alpha_per_look": alpha,
        "familywise_alpha": run(0.0),
        "power_at_margin": run(MARGIN),
        "mde_n10": float(mde),
    }
    out["ok"] = out["familywise_alpha"] <= 0.05 and out["mde_n10"] <= MARGIN
    json.dump(out, open(os.path.join(HERE, "sim640.json"), "w"), indent=1)
    print(json.dumps(out))


def cmd_run(seed, arm, outdir=None):
    if arm not in ("AGN", "UNT"):
        sys.exit("REFUSED: the re-test is contrast (b) only (arms AGN, UNT)")
    if seed < SEED0:
        sys.exit(f"REFUSED: seed {seed} is in r1's spent block (fresh block starts at {SEED0})")
    if not os.path.exists(FREEZE):
        sys.exit("REFUSED: no FREEZE-AGN-RETEST640.md; the pre-registration is not frozen (both reviewers' acks owed)")
    want = open(FREEZE).read().split("sha256", 1)[1].split()[0]
    agn.PREREG, agn.PREREG_SHA = PREREG, want  # agn.cmd_run asserts sha_file(PREREG) == PREREG_SHA
    _reset_tap()
    outdir = outdir or os.path.join(HERE, "out_agn640")
    agn.cmd_run(seed, arm, 1, outdir)
    path = os.path.join(outdir, f"{seed}_{arm}_d1.json")
    res = json.load(open(path))
    res.update(
        n_in=NIN, hidden=HIDDEN, drive_mean=float(np.mean(_tap["drive"])), pool_rate_mean=float(np.mean(_tap["rate"]))
    )
    json.dump(res, open(path, "w"))
    print(json.dumps({k: res[k] for k in ("seed", "arm", "rs", "drive_mean", "pool_rate_mean")}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("range", "ceiling", "sim", "run"))
    ap.add_argument("--seed", type=int)
    ap.add_argument("--arm")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.cmd == "sim":
        cmd_sim()
    else:
        install()
        {"range": cmd_range, "ceiling": cmd_ceiling_run}.get(a.cmd, lambda: cmd_run(a.seed, a.arm, a.out))()
