"""D12 -- SHD robustness axes for the brain's ear (PREREG D12\\PREREG.md e8ad5adc5393). Harness, NOT SNDL source.

Perturbs the dev split's cochlear EVENTS before binning (deletion p; timing jitter sigma in bins of the recording's own span,
reflected into [t0, t1]; sigma = inf = uniform redraw), re-bins on the CLEAN recording's anchors (byte-equal to
shd_frames.stretch_frame at p = 0 / sigma = 0), and scores every frame through the brain's own afferent functions:
afferent_boundary.transduce_audition_events + EpropAudioEncoder.classify (batched). Dev split only: speakers 10, 11 inside
the TRAIN gz. Labels live ONLY in the module global DEV_LABELS and are read only after a level's predictions exist (A5).

  python shd_robustness.py grid        -> out/grid.json + out/grid_preds.npz (J1-J3 + J9 report-only, CPU)
  python shd_robustness.py replay TAG  -> one replay pass (J5), prints frames/preds sha
  python shd_robustness.py crosscheck  -> J4: event deletion vs e2g_run_aug.augment thinning on A8-BASE_s6
"""

import functools
import hashlib
import importlib.util
import inspect
import json
import math
import os
import sys
import time
import types

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = r"D:\AI-project\lanes\tickets\SHOWCASE-EXP\shared"
E2 = r"D:\AI-project\lanes\tickets\SHOWCASE-EXP\e2"
E2OUT = os.path.join(E2, "out")
MEMMAP = r"D:\AI-project\data\shd\memmap"
INCUMBENT = r"D:\AI-project\spiking-neural-data-lake\models\eprop_shd.pt"
INCUMBENT_PIN = "6b32f9eb38beeca3"  # instruments/rpe_charge.py:215
GO_SHD_FRAMES = "fa48d79d2dd0"
AUG_SHA = "2fd594709420659698857745d0d41fa8e7e698e362505eae84ca7c35f6341343"  # e2g_run_aug.py (A8-XALL head)
sys.path.insert(0, SHARED)
import shd_frames as F  # noqa: E402

from snn_data_lake.sensorimotor.afferent_boundary import transduce_audition_events  # noqa: E402
from snn_data_lake.sensorimotor.eprop_shd import EpropAudioEncoder, EpropAudioNet  # noqa: E402

DEV_SPK = (10, 11)
SEED = 1206
T_BINS, CHANNELS = F.T_BINS, F.CHANNELS
DEL_P = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99, 1.0)
JIT_S = (0.0, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, math.inf)
AX_DEL, AX_JIT, AX_INF = 0, 1, 2
# draws per stochastic level. PREREG e set K = 6 (ceil((0.59/0.25)^2)) with a written rule: if any full-dev level's draw
# SD > 0.61 pp, K = ceil((SD/0.25)^2), cap 16, for every checkpoint. The first K = 6 grid (20:06-20:22, superseded,
# out/grid_K6_superseded.json) measured max SD 1.14 pp (A8-BASE_s6: 1.04 pp at p = 0.7) -> ceil(20.8) -> cap 16.
K = 16
CHUNK = 256
THREADS = 2
Z_REACH = 3.29  # two-sided 99.9 %
DELTA = 0.05  # A3 B1, fixed
T95 = {2: 2.920, 3: 2.353}  # t_{0.95, df}
DEV_LABELS = None  # set by load_dev; read only by scoring
CALLS = {"n": 0}


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def state_sha(sd):  # = e2_run.state_sha (re-stated: e2_run asserts the int3 package path at import)
    h = hashlib.sha256()
    for k, v in sorted(sd.items()):
        h.update(k.encode())
        h.update(v.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------ data
def dev_ids():
    spk = np.load(os.path.join(MEMMAP, "speakers.npy"))
    return np.flatnonzero(np.isin(spk, DEV_SPK))


def load_dev(limit=None):
    """(ids, recs) for the dev split (or `limit` evenly spaced dev ids); sets DEV_LABELS. TRAIN gz only."""
    global DEV_LABELS
    assert sha_file(F.__file__)[:12] == GO_SHD_FRAMES, "shd_frames drifted from the GO sha"
    ids = dev_ids()
    if limit:
        ids = ids[np.linspace(0, len(ids) - 1, limit).astype(int)]
    recs = F.read_recordings(F.TRAIN_GZ, ids)
    lab = np.load(os.path.join(MEMMAP, "labels.npy"))
    assert all(r["label"] == int(lab[i]) for r, i in zip(recs, ids)), "gz labels != memmap labels"
    DEV_LABELS = lab[ids].astype(np.int64)
    return ids, recs


def anchors(t):
    if len(t) == 0:
        return 0.0, 1.0
    t0, t1 = float(t.min()), float(t.max())
    return t0, (t1 - t0) or 1.0


def bins(t, t0, span):
    return np.clip(np.floor(T_BINS * (np.asarray(t, np.float64) - t0) / span), 0, T_BINS - 1).astype(np.int64)


def bin_frame(b, u):
    flat = np.bincount(b * CHANNELS + np.asarray(u, np.int64), minlength=T_BINS * CHANNELS)
    return flat.reshape(T_BINS, CHANNELS).astype(np.float32)


def reflect(x, t0, span):
    """Fold x into [t0, t0 + span] (triangle wave, period 2 span): count-preserving."""
    u = np.mod(np.asarray(x, np.float64) - t0, 2.0 * span)
    return t0 + np.where(u > span, 2.0 * span - u, u)


def move_prob(t, t0, span, sigma):
    """Exact per-event P(reflected jittered time leaves its clean bin) (A2 note a): sum over the reflected images of the
    Gaussian mass on the bin interval; images until the remaining tail < 1e-12."""
    x0 = torch.as_tensor(np.asarray(t, np.float64) - t0)
    if math.isinf(sigma):
        return np.full(len(t), 1.0 - 1.0 / T_BINS)
    s = sigma * span / T_BINS
    b = torch.as_tensor(bins(t, t0, span), dtype=torch.float64)
    a, c = b * span / T_BINS, (b + 1) * span / T_BINS
    kmax = int(math.ceil(7.5 * s / (2 * span))) + 2
    stay = torch.zeros_like(x0)
    nd = torch.special.ndtr
    for k in range(-kmax, kmax + 1):
        o = 2 * k * span
        stay += nd((o + c - x0) / s) - nd((o + a - x0) / s) + nd((o - a - x0) / s) - nd((o - c - x0) / s)
    return (1.0 - stay).clamp(0.0, 1.0).numpy()


_PM = {}


def move_stats(rid, t, t0, span, sigma):
    """Cached per (recording, sigma): expected moved count and its Poisson-binomial variance."""
    key = (int(rid), float(sigma))
    if key not in _PM:
        p = move_prob(t, t0, span, sigma)
        _PM[key] = {"p_sum": float(p.sum()), "p_var": float((p * (1 - p)).sum())}
    return _PM[key]


def perturb(rec, rid, axis, li, level, draw):
    """-> (frame float32 [100, 700], stats). Seeded per recording: default_rng([SEED, axis, li, draw, rid])."""
    t, u = rec["times"], np.asarray(rec["units"], np.int64)
    t0, span = anchors(t)
    clean_b = bins(t, t0, span)
    rng = np.random.default_rng([SEED, axis, li, draw, int(rid)])
    st = {"n": len(t), "removed": 0, "moved": 0, "oos": 0}
    if axis == AX_DEL:
        if level <= 0.0:
            return bin_frame(clean_b, u), st
        keep = rng.random(len(t)) >= level
        st["removed"] = int((~keep).sum())
        return bin_frame(clean_b[keep], u[keep]), st
    if level == 0.0:
        return bin_frame(clean_b, u), st
    if axis == AX_INF:
        t2 = t0 + rng.random(len(t)) * span
    else:
        raw = t + rng.normal(0.0, level * span / T_BINS, len(t))
        st["oos"] = int(((raw < t0) | (raw > t0 + span)).sum())
        t2 = reflect(raw, t0, span)
        st.update(move_stats(rid, t, t0, span, level))
    b2 = bins(t2, t0, span)
    st["moved"] = int((b2 != clean_b).sum())
    if axis == AX_INF:
        st.update(move_stats(rid, t, t0, span, math.inf))
    return bin_frame(b2, u), st


def level_frames(recs, ids, axis, li, level, draw, perturb_fn=perturb):
    fr = np.empty((len(recs), T_BINS, CHANNELS), np.float32)
    stats = []
    for k, (r, i) in enumerate(zip(recs, ids)):
        fr[k], s = perturb_fn(r, i, axis, li, level, draw)
        stats.append(s)
    return fr, stats


# ------------------------------------------------------------------------------------------------ controls
def negative_control(frames, ids):
    xm = np.load(os.path.join(MEMMAP, "framesA_f32.npy"), mmap_mode="r")
    return all(np.array_equal(frames[k], np.array(xm[i], copy=True)) for k, i in enumerate(ids))


def reach_deletion(stats, p):
    ok = []
    for s in stats:
        n = s["n"]
        ok.append(abs(s["removed"] - n * p) <= Z_REACH * math.sqrt(n * p * (1 - p)) + 1)
    frac = float(np.mean(ok))
    return {"ok": frac >= 0.99, "frac_ok": frac}


def reach_jitter(stats):
    ok = []
    for s in stats:
        if s["n"] == 0:
            ok.append(True)
            continue
        ok.append(abs(s["moved"] - s["p_sum"]) <= Z_REACH * math.sqrt(s["p_var"]) + 1)
    frac = float(np.mean(ok))
    return {"ok": frac >= 0.99, "frac_ok": frac}


def b_out_argmax(enc):
    return int(torch.argmax(enc.net.b_out.detach().cpu()))  # torch: first maximal index on ties


def class_share(cls):
    return 100.0 * float((DEV_LABELS == cls).mean())


def accuracy(preds):
    return 100.0 * float((np.asarray(preds) == DEV_LABELS[: len(preds)]).mean())


def p1_control(preds, cls):
    """Exact p = 1 rule: every prediction is argmax(b_out) AND accuracy == that class's dev share."""
    acc = accuracy(preds)
    share = 100.0 * float((DEV_LABELS[: len(preds)] == cls).mean())
    return {"ok": bool((preds == cls).all()) and acc == share, "acc": acc, "share": share, "cls": cls}


def replay_equal(recs, ids, axis, li, level, perturb_fn=perturb):
    a, _ = level_frames(recs, ids, axis, li, level, 0, perturb_fn)
    b, _ = level_frames(recs, ids, axis, li, level, 0, perturb_fn)
    return sha(a) == sha(b)


# ------------------------------------------------------------------------------------------------ prediction (A5)
def _record_call(frames):
    CALLS["n"] += 1
    lab = DEV_LABELS
    assert frames is not lab, "dev labels passed to predict"
    if lab is not None:
        f = np.asarray(frames)
        assert not (f.shape == lab.shape and f.tobytes() == lab.tobytes()), "dev labels passed to predict"


def guard(fn):
    @functools.wraps(fn)
    def predict(frames):
        _record_call(frames)
        return fn(frames)

    predict.__signature__ = inspect.Signature([inspect.Parameter("frames", inspect.Parameter.POSITIONAL_OR_KEYWORD)])
    assert list(inspect.signature(predict).parameters) == ["frames"]
    return predict


def make_predict(enc):
    """predict(frames) -> int64 (N,): the brain's afferent rule on every frame, then batched classify. No labels."""

    def raw(frames):
        out = np.empty(len(frames), np.int64)
        for a in range(0, len(frames), CHUNK):
            blk = frames[a:a + CHUNK]
            for f in blk:
                _, ok = transduce_audition_events(f)
                assert ok, "A4 C1: transduce_audition_events skipped a frame (must be 0)"
            out[a:a + CHUNK] = enc.classify(blk)
        return out

    return guard(raw)


def blindness_check(predict, frames):
    """A5 (b): predictions with DEV_LABELS permuted (default_rng(1206)) and unpermuted must be byte-identical."""
    global DEV_LABELS
    true = DEV_LABELS
    perm = true[np.random.default_rng(SEED).permutation(len(true))]
    try:
        DEV_LABELS = perm
        a = np.asarray(predict(frames), np.int64)
    finally:
        DEV_LABELS = true
    b = np.asarray(predict(frames), np.int64)
    return {"ok": sha(a) == sha(b), "sha_perm": sha(a), "sha_true": sha(b)}


def perm_null(preds, key, n_perm=100_000, alpha=0.05 / 84):
    """A5 (d) REPORT-ONLY: accuracy of fixed preds vs label permutations."""
    rng = np.random.default_rng(key)
    y = DEV_LABELS
    obs = accuracy(preds)
    acc = np.empty(n_perm)
    for a in range(0, n_perm, 2000):
        p = rng.permuted(np.broadcast_to(y, (min(2000, n_perm - a), len(y))), axis=1)
        acc[a:a + len(p)] = 100.0 * (p == preds).mean(1)
    lo, hi = np.quantile(acc, [alpha / 2, 1 - alpha / 2])
    pval = min(1.0, 2 * min((acc >= obs).mean(), (acc <= obs).mean()) + 1.0 / n_perm)
    return {"obs": obs, "q_lo": float(lo), "q_hi": float(hi), "p_two_sided": float(pval), "n_perm": n_perm}


# ------------------------------------------------------------------------------------------------ checkpoints
def _write_ckpt(sd, cfg, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    torch.save({"model": sd, "config": cfg}, path)
    return path


def load_e2_encoder(tag, out_dir=None):
    """Bare E2 best.pt + its log head -> {"model","config"} -> EpropAudioEncoder.load. Asserts the run's logged best_sha."""
    d = os.path.join(E2OUT, tag)
    lines = [json.loads(x) for x in open(os.path.join(d, "log.jsonl"), encoding="utf-8")]
    head = lines[0]
    best = [r["best_sha"] for r in lines if "best_sha" in r][-1]
    assert head.get("dmech") is None and head.get("xmech") is None, "delay/xmech nets go through E2-PORT (A1 Q1)"
    prim = str(head.get("primary", "dev_sum"))  # E2-G heads write "S_sum (kappa 0.9 < 0.99)", later ones "dev_sum"
    assert (prim == "dev_sum" or prim.startswith("S_sum")) and head.get("frames", "A") == "A", (tag, prim)
    sd = torch.load(os.path.join(d, "best.pt"), map_location="cpu", weights_only=True)
    assert state_sha(sd) == best, f"{tag}: best.pt state sha != logged best_sha"
    hidden = int(sd["W_rec"].shape[0])
    assert head.get("hidden", hidden) == hidden
    cfg = EpropAudioNet(hidden=hidden, kappa=float(head.get("kappa", 0.9))).config()
    path = _write_ckpt(sd, cfg, os.path.join(out_dir or os.path.join(HERE, "out", "ckpt"), f"{tag}.pt"))
    enc = EpropAudioEncoder.load(path)
    enc.meta = {"tag": tag, "best_sha": best, "ckpt_sha": sha_file(path), "logged_best_dev_sum": _best_dev(lines),
                "hidden": hidden, "kappa": cfg["kappa"], "logged_device": head.get("device", "cpu")}
    return enc


def _best_dev(lines):
    done = [r for r in lines if r.get("done")]
    return done[-1].get("best_dev_sum") if done else None


def load_twin(s, out_dir=None):
    net = EpropAudioNet(channels=700, num_classes=20, hidden=64, kappa=0.9, seed=9500 + s)
    path = _write_ckpt(net.state_dict(), net.config(), os.path.join(out_dir or os.path.join(HERE, "out", "ckpt"),
                                                                    f"TWIN_s{s}.pt"))
    enc = EpropAudioEncoder.load(path)
    enc.meta = {"tag": f"TWIN_s{s}", "init_seed": 9500 + s, "ckpt_sha": sha_file(path), "hidden": 64, "kappa": 0.9}
    return enc


def load_incumbent():
    full = sha_file(INCUMBENT)
    enc = EpropAudioEncoder.load(INCUMBENT)
    enc.meta = {"tag": "INCUMBENT", "sha256": full, "pin": INCUMBENT_PIN, "pin_match": full.startswith(INCUMBENT_PIN),
                "report_only": True, "contaminated": "trained on tonic SHD train=True incl. dev speakers 10, 11",
                "config": enc.net.config()}
    return enc


# ------------------------------------------------------------------------------------------------ statistics
def _cross(xs, ms):
    for k in range(1, len(xs)):
        if ms[k - 1] > 0.5 >= ms[k]:
            f = (ms[k - 1] - 0.5) / (ms[k - 1] - ms[k])
            return xs[k - 1] + f * (xs[k] - xs[k - 1])
    return None


def r_scores(acc, a0, c):
    """acc: {("del", p) | ("jit", sigma): mean accuracy %}. PREREG 3.4."""
    m = lambda v: (v - c) / (a0 - c)  # noqa: E731
    md = [1.0] + [m(acc[("del", p)]) for p in DEL_P[1:-1]] + [0.0]
    r_del = float(np.trapezoid(md, DEL_P))
    js = [s for s in JIT_S if 0 < s < math.inf]
    lx = [math.log2(s) for s in js]
    mj = [m(acc[("jit", s)]) for s in js]
    r_jit = float(np.trapezoid(mj, lx) / (lx[-1] - lx[0]))
    s50 = _cross(lx, mj)
    f_rate = float(m(acc[("jit", math.inf)]))
    return {"R_del": r_del, "p50": _cross(list(DEL_P), md), "R_jit": r_jit,
            "sigma50": None if s50 is None else 2 ** s50, "f_rate": f_rate, "timing_reliance": 1.0 - f_rate}


def decision(r_ref, r_cand):
    """A3 rule on one score: d_s = R(ref, s) - R(cand, s)."""
    d = np.asarray(r_ref, float) - np.asarray(r_cand, float)
    n = len(d)
    out = {"n": n, "d": d.tolist()}
    if n < 3:
        return {**out, "verdict": "INCONCLUSIVE", "why": "n < 3"}
    t = T95[n - 1]
    sd = float(d.std(ddof=1))
    half = t * sd / math.sqrt(n)
    u, lo = float(d.mean()) + half, float(d.mean()) - half
    verdict = "REJECT" if lo > DELTA else ("ACCEPT" if u <= DELTA else "INCONCLUSIVE")
    return {**out, "mean_d": float(d.mean()), "SD_d": sd, "U": u, "L": lo, "t": t, "delta": DELTA, "verdict": verdict,
            "accept_reachable_at_mean0": bool(t * sd / math.sqrt(n) <= DELTA),
            "accept_needs": f"mean(d) + {t / math.sqrt(n):.4f} x SD_d <= {DELTA}"}


def combine(r_ref, r_cand):
    """Both scores: ACCEPT iff both ACCEPT; REJECT iff either REJECT; else INCONCLUSIVE."""
    per = {k: decision([x[k] for x in r_ref], [x[k] for x in r_cand]) for k in ("R_del", "R_jit")}
    v = [p["verdict"] for p in per.values()]
    final = "REJECT" if "REJECT" in v else ("ACCEPT" if all(x == "ACCEPT" for x in v) else "INCONCLUSIVE")
    return {"per_score": per, "verdict": final}


# ------------------------------------------------------------------------------------------------ packs (A4 C1)
def assert_pack(frames, labels):
    assert isinstance(frames, np.ndarray) and frames.dtype == np.float32, "pack frames dtype"
    assert frames.ndim == 3 and frames.shape[1:] == (T_BINS, CHANNELS), "pack frames shape"
    assert np.isfinite(frames).all() and (frames >= 0).all(), "pack frames finite / non-negative"
    assert isinstance(labels, np.ndarray) and labels.dtype == np.int64 and labels.shape == (len(frames),), "pack labels"


# ------------------------------------------------------------------------------------------------ the grid
def grid_levels():
    lv = [(AX_DEL, i, p) for i, p in enumerate(DEL_P)]
    lv += [(AX_INF if math.isinf(s) else AX_JIT, j, s) for j, s in enumerate(JIT_S) if s > 0]
    return lv  # 22 distinct levels (sigma = 0 is the p = 0 pass)


def _key(axis, level):
    return ("del", level) if axis == AX_DEL else ("jit", level)


def _deterministic(axis, level):
    return axis == AX_DEL and level in (0.0, 1.0)


def run_grid(out_path):
    torch.set_num_threads(THREADS)
    t_start = time.perf_counter()
    ids, recs = load_dev()
    log = {"prereg_sha12": sha_file(os.path.join(HERE, "PREREG.md"))[:12], "harness_sha": sha_file(__file__),
           "shd_frames_sha12": GO_SHD_FRAMES, "n_dev": len(ids), "dev_ids_sha": sha(ids.astype(np.int64)),
           "threads": torch.get_num_threads(), "K": K, "seed": SEED, "pkg": sys.modules["snn_data_lake"].__file__,
           "torch": torch.__version__, "events_read_s": time.perf_counter() - t_start}
    trained = {f"{a}_s{s}": load_e2_encoder(f"{a}_s{s}") for a in ("A8-BASE", "A6C-CHAN") for s in (6, 7, 8, 9)}
    twins = {f"TWIN_s{s}": load_twin(s) for s in (6, 7, 8, 9)}
    encs = {**trained, **twins, "INCUMBENT": load_incumbent()}
    preds_fn = {k: make_predict(e) for k, e in encs.items()}
    log["models"] = {k: e.meta for k, e in encs.items()}
    # ---- negative control (hard STOP)
    f0, _ = level_frames(recs, ids, AX_DEL, 0, 0.0, 0)
    assert negative_control(f0, ids), "STOP: p = 0 frames != memmap framesA"
    xm = np.load(os.path.join(MEMMAP, "framesA_f32.npy"), mmap_mode="r")
    neg = {}
    for k, fn in preds_fn.items():
        if k == "INCUMBENT":
            continue
        a = fn(f0)
        b = fn(np.array(xm[ids], copy=True))
        assert sha(a) == sha(b), f"STOP: {k} CPU preds on rebuilt != memmap frames"
        logged = encs[k].meta.get("logged_best_dev_sum")
        neg[k] = {"cpu_acc": accuracy(a), "logged_best_dev_sum": logged,
                  "cpu_minus_logged_recordings": None if logged is None else
                  int(round((accuracy(a) - logged) * len(ids) / 100))}
    log["negative_control"] = {"frames_byte_equal": True, "per_model": neg}
    del xm
    # ---- A5 (c) planted leak must FAIL, then (b) label blindness on 4 twins x 22 levels, BEFORE any counted level
    leak = guard(lambda frames: np.asarray(DEV_LABELS[: len(frames)], np.int64).copy())
    leak_res = blindness_check(leak, f0)
    assert not leak_res["ok"], "VOID: planted leak passed the blindness check"
    blind = []
    for axis, li, level in grid_levels():
        fr, _ = level_frames(recs, ids, axis, li, level, 0)
        for k in twins:
            r = blindness_check(preds_fn[k], fr)
            assert r["ok"], f"STOP: label leak {k} at {axis}/{level}"
            blind.append({"twin": k, "axis": axis, "level": level, "sha": r["sha_true"]})
    log["blindness"] = {"planted_leak_failed": True, "checks": len(blind), "all_ok": True}
    # ---- counted grid
    res = {k: {} for k in encs}
    preds_store, frames_sha, reach, oos = {}, {}, {}, {}
    for axis, li, level in grid_levels():
        draws = 1 if _deterministic(axis, level) else K
        for d in range(draws):
            fr, st = level_frames(recs, ids, axis, li, level, d)
            frames_sha[f"{axis}/{level}/{d}"] = sha(fr)
            if axis == AX_DEL:
                reach[f"{axis}/{level}/{d}"] = reach_deletion(st, level)
            else:
                reach[f"{axis}/{level}/{d}"] = reach_jitter(st)
                tot = sum(s["n"] for s in st)
                oos.setdefault(str(level), []).append(sum(s["oos"] for s in st) / max(tot, 1))
            for k, fn in preds_fn.items():
                p = fn(fr)
                preds_store[f"{k}|{axis}|{level}|{d}"] = p.astype(np.int8)
                res[k].setdefault(f"{axis}/{level}", []).append(accuracy(p))
                if axis == AX_DEL and level == 1.0:
                    pc = p1_control(p, b_out_argmax(encs[k]))
                    res[k]["p1_control"] = pc
                    if k != "INCUMBENT":
                        assert pc["ok"], f"STOP: p = 1 exact rule failed for {k}: {pc}"
        print(json.dumps({"level": [axis, level], "t": round(time.perf_counter() - t_start, 1)}), flush=True)
    bad_reach = [k for k, v in reach.items() if not v["ok"] and not k.startswith("0/0.0")]
    log.update({"frames_sha": frames_sha, "reach": reach, "reach_all_ok": not bad_reach, "reach_failed": bad_reach,
                "out_of_span_frac": {s: float(np.mean(v)) for s, v in oos.items()}})
    log["results"] = summarize(res, encs, preds_store)
    log["wall_s"] = time.perf_counter() - t_start
    np.savez_compressed(out_path.replace(".json", "_preds.npz"), **preds_store)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(log, fh, indent=1)
    return log


def summarize(res, encs, preds_store):
    out = {}
    for k, r in res.items():
        acc = {}
        per = {}
        for lk, v in r.items():
            if lk == "p1_control":
                continue
            axis, level = lk.split("/")
            acc[_key(int(axis), float(level))] = float(np.mean(v))
            per[lk] = {"accs": v, "mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else 0.0}
        row = {"per_level": per, "p1_control": r.get("p1_control"), "a0": acc[("del", 0.0)], "c": acc[("del", 1.0)]}
        if k.startswith("TWIN"):
            row["perm_null_report_only"] = {
                lk: perm_null(preds_store[f"{k}|{lk.replace('/', '|')}|0"].astype(np.int64),
                              [SEED, 5, int(k[-1]), j]) for j, lk in enumerate(per) if lk != f"{AX_DEL}/1.0"}
        else:
            row.update(r_scores(acc, row["a0"], row["c"]))
        out[k] = row
    ref = [out[f"A8-BASE_s{s}"] for s in (6, 7, 8, 9)]
    cand = [out[f"A6C-CHAN_s{s}"] for s in (6, 7, 8, 9)]
    out["DECISION_A6C-CHAN_vs_A8-BASE"] = combine(ref, cand)
    for name in ("timing_reliance",):
        out[f"descriptive_{name}"] = {a: {"mean": float(np.mean([out[f'{a}_s{s}'][name] for s in (6, 7, 8, 9)])),
                                          "sd": float(np.std([out[f'{a}_s{s}'][name] for s in (6, 7, 8, 9)], ddof=1))}
                                      for a in ("A8-BASE", "A6C-CHAN")}
    return out


# ------------------------------------------------------------------------------------------------ J5 replay, J4 crosscheck
def run_replay(tag):
    torch.set_num_threads(THREADS)
    ids, recs = load_dev()
    fn = make_predict(load_e2_encoder("A8-BASE_s6"))
    out = {"tag": tag, "pid": os.getpid()}
    for axis, li, level in ((AX_DEL, DEL_P.index(0.5), 0.5), (AX_JIT, JIT_S.index(8.0), 8.0)):
        fr, _ = level_frames(recs, ids, axis, li, level, 0)
        out[f"{axis}/{level}"] = {"frames_sha": sha(fr), "preds_sha": sha(fn(fr))}
    with open(os.path.join(HERE, "out", f"replay_{tag}.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out))


def _load_augment():
    """e2g_run_aug.py imported UNCHANGED (sha asserted); its two harness imports are stubbed (it uses only
    G.BATCH_G at import time; augment() itself touches torch / numpy / its module globals)."""
    path = os.path.join(E2, "e2g_run_aug.py")
    assert sha_file(path) == AUG_SHA, "e2g_run_aug.py drifted"
    saved = {m: sys.modules.get(m) for m in ("e2_run", "e2g_run")}
    sys.modules["e2_run"] = types.ModuleType("e2_run")
    g = types.ModuleType("e2g_run")
    g.BATCH_G = 128
    sys.modules["e2g_run"] = g
    try:
        spec = importlib.util.spec_from_file_location("e2g_run_aug_d12", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        for m, v in saved.items():
            if v is None:
                sys.modules.pop(m, None)
            else:
                sys.modules[m] = v
    return mod


def run_crosscheck():
    torch.set_num_threads(THREADS)
    ids, recs = load_dev()
    A = _load_augment()
    fn = make_predict(load_e2_encoder("A8-BASE_s6"))
    f0, _ = level_frames(recs, ids, AX_DEL, 0, 0.0, 0)
    x0 = torch.from_numpy(f0)
    orig = (A.P_DROP, A.P_INSERT)
    out = {"aug_sha": AUG_SHA, "patch": "P_DROP = p per call, P_INSERT = 0 (insertion off), restored after", "rows": []}
    try:
        for p in (0.3, 0.6, 0.9):
            li = DEL_P.index(p)
            ev = [accuracy(fn(level_frames(recs, ids, AX_DEL, li, p, d)[0])) for d in range(K)]
            A.P_DROP, A.P_INSERT = p, 0.0
            th = []
            for d in range(K):
                xb = torch.cat([A.augment(x0[a:a + CHUNK], [SEED, 3, li, d, a], False, False, True)
                                for a in range(0, len(x0), CHUNK)])
                th.append(accuracy(fn(xb.numpy().astype(np.float32))))
            se = 3 * math.sqrt(np.var(ev, ddof=1) / K + np.var(th, ddof=1) / K)
            out["rows"].append({"p": p, "event": ev, "thin": th, "diff": float(np.mean(ev) - np.mean(th)), "bound": se,
                                "agree": bool(abs(np.mean(ev) - np.mean(th)) <= se)})
    finally:
        A.P_DROP, A.P_INSERT = orig
    out["all_agree"] = all(r["agree"] for r in out["rows"])
    with open(os.path.join(HERE, "out", "crosscheck.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({"all_agree": out["all_agree"], "rows": [(r["p"], r["diff"], r["bound"]) for r in out["rows"]]}))


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    cmd = sys.argv[1]
    if cmd == "grid":
        lg = run_grid(os.path.join(HERE, "out", "grid.json"))
        print(json.dumps({"wall_s": lg["wall_s"], "reach_all_ok": lg["reach_all_ok"]}))
    elif cmd == "replay":
        run_replay(sys.argv[2])
    elif cmd == "crosscheck":
        run_crosscheck()
    else:
        raise SystemExit(f"unknown command {cmd}")
