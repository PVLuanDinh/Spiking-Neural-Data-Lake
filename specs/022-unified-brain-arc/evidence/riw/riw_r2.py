"""RIW r2 harness (PREREG-RIW.r2-DRAFT.md s1-s4, s7): riw.py's pieces plus a closed-form ridge readout, a per-(seed, arm, cell)
feature cache, an IDENTITY run arm and a byte-equal determinism rerun.  riw.py is frozen and untouched; every r1 guard is
inherited by calling riw's own functions (sha pin to 9df8384d, test-split refusal, dev seed 9599 rules, provenance shas).

  riw_r2.py run --seed S --arm A --cell NIN_N [--readout ridge|online] [--limit K] [--out DIR] [--scale X] [--dev] [--sha FULL]
  riw_r2.py rerun --seed S --arm A --cell C [--readout ridge] [--mutant] [--reuse-features] [...]   exit 0 equal, 1 mismatch
                  --mutant swaps in the ONLINE probe: exit 1 = the red fires (good), exit 2 = the mutant went undetected
  riw_r2.py agree --seed 9599 --dev --arm A --cell C   primal vs dual ridge weights, exit 1 if max rel diff > 1e-9
  riw_r2.py selfcheck [--readout ridge|online] [--seed S] [--cells ...] [--amp A] [--limit K] [--dev]   stub gains only

Arms: POOL, POOL-FF, INPUT-ONLY, LIN-EXP, WIDTH-COPY, IDENTITY (the last two need N >= N_IN).  Seed 9599 needs --dev and then
no RS, CV accuracy or RS digest is written (the readout weights' crc32 and lambda are, for the determinism red).
Ridge details the prereg leaves open: targets are one-hot centred on the training mean (intercept = that mean); when n_features
> n_train the identical solution is computed in dual form (K = Z Z^T, Cholesky, W = Z^T alpha), else primal (Z^T Z); CV folds are
one speaker per fold (the 6 learner speakers go to folds speaker_index % 5) and fall back to row_index % 5 when fewer than 5
speakers are present (tiny --limit); CV accuracy = mean over non-empty folds of per-recording accuracy.
"""

import argparse
import hashlib
import json
import os
import sys
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import riw  # noqa: E402  (frozen r1 harness: guards, input law, Ctx streams, calibrate, features)

# r2 runs from the 3.15t head (main c25b0747a + the pool parameters): the frozen guard reads this module global
# at call time, so RIW_WORKTREE points it at that worktree; the r1 default stays when the variable is unset.
riw.WORKTREE = os.environ.get("RIW_WORKTREE", riw.WORKTREE)
rs = riw.rs
LAMBDAS = (1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3, 1e4, 1e5, 1e6)  # x (n_features / 1024); extended upward 2026-12-13
N_CLASS = 20
K_FOLDS = 5
ARMS2 = riw.ARMS + ("IDENTITY",)
NEEDS_CALIB = ("WIDTH-COPY", "IDENTITY")
PREREG2 = os.path.join(os.path.dirname(HERE), "PREREG-RIW.r2-DRAFT.md")
DEV_STRIP = ("rs", "rs_by_arm", "n_score_recordings", "rs_digest", "cv_acc", "cv_best_acc", "probe_calibration_rs")


# ---- ridge readout ---------------------------------------------------------------------------------------------------


def _folds(spk_tr, k=K_FOLDS):
    u = np.unique(spk_tr)
    if len(u) >= k:
        return np.searchsorted(u, spk_tr) % k
    return np.arange(len(spk_tr)) % k  # tiny subsets: not enough speakers


def _zfit(X):
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0.0] = 1.0  # a constant column z-scores to 0
    return mu, sd


def _solve_grid(Z, Yc, lams, form=None):
    """W for every lambda: (Z^T Z + lam I)^-1 Z^T Yc via Cholesky, float64 (dual form, identical solution, when d > n)."""
    from scipy.linalg import cho_factor, cho_solve

    n, d = Z.shape
    dual = (d > n) if form is None else (form == "dual")  # run path: primal if n_features <= n_train, else dual
    G = Z @ Z.T if dual else Z.T @ Z
    ws = []
    for lam in lams:
        A = G.copy()
        A[np.diag_indices_from(A)] += lam
        cf = cho_factor(A, lower=True)
        ws.append(Z.T @ cho_solve(cf, Yc) if dual else cho_solve(cf, Z.T @ Yc))
    return ws


def ridge_fit_predict(Ftr, ytr, spk_tr, Fsc):
    """Returns (pred class per scoring row, info). lambda by nested 5-fold CV on the training rows only."""
    X = np.asarray(Ftr, dtype=np.float64)
    n, d = X.shape
    Y = np.zeros((n, N_CLASS))
    Y[np.arange(n), np.asarray(ytr, dtype=np.int64)] = 1.0
    lams = [g * d / 1024.0 for g in LAMBDAS]
    fold = _folds(np.asarray(spk_tr))
    accs = [[] for _ in lams]
    for f in range(K_FOLDS):
        va, tr = np.where(fold == f)[0], np.where(fold != f)[0]
        if len(va) == 0 or len(tr) == 0:
            continue
        mu, sd = _zfit(X[tr])
        Z = (X[tr] - mu) / sd
        ym = Y[tr].mean(axis=0)
        Zv = (X[va] - mu) / sd
        for i, W in enumerate(_solve_grid(Z, Y[tr] - ym, lams)):
            pred = np.argmax(Zv @ W + ym, axis=1)
            accs[i].append(float(np.mean(pred == np.asarray(ytr)[va])))
    if not accs[0]:
        raise SystemExit("REFUSED: no usable CV fold (too few training rows)")
    cv = [float(np.mean(a)) for a in accs]
    best = 0
    for i, v in enumerate(cv):  # ascending lambda; >= so ties go to the larger lambda
        if v >= cv[best] - 1e-12:
            best = i
    mu, sd = _zfit(X)
    Z = (X - mu) / sd
    ym = Y.mean(axis=0)
    W = _solve_grid(Z, Y - ym, [lams[best]])[0]
    S = (np.asarray(Fsc, dtype=np.float64) - mu) / sd
    pred = np.argmax(S @ W + ym, axis=1)  # ties -> lowest class
    info = {"readout": "ridge", "lambda": lams[best], "lambda_grid_index": best, "lambda_at_top_edge": bool(best == len(lams) - 1), "lambda_at_bottom_edge": bool(best == 0), "lambda_grid": lams, "cv_acc": cv, "cv_best_acc": cv[best],
            "cv_folds": len(accs[0]), "readout_w_crc32": zlib.crc32(np.ascontiguousarray(W).tobytes()),
            "readout_w_shape": list(W.shape)}
    return pred, info


def readout_score(kind, Ftr, ytr, spk_tr, Fsc, rid_sc, y, seed):
    if kind == "online":  # r1's probe, byte for byte
        acc, nrec = rs.probe_score(Ftr, ytr, Fsc, rid_sc, y, seed)
        return acc, nrec, {"readout": "online", "readout_w_crc32": None}
    pred, info = ridge_fit_predict(Ftr, ytr, spk_tr, Fsc)
    correct = (pred == y[rid_sc]).astype(int)
    return float(np.mean(correct)), int(len(correct)), info


# ---- feature cache ---------------------------------------------------------------------------------------------------


def _tag(a, cell):
    return f"{a.seed}_{a.arm}_{cell[0]}_{cell[1]}" + (f"_x{a.scale}" if a.scale != 1.0 else "") + (f"_lim{a.limit}" if a.limit else "")


def _file_shas():
    return {"riw_sha256": rs.sha_file(os.path.abspath(riw.__file__)), "conf_rs5_sha256": rs.sha_file(rs.__file__.replace(".pyc", ".py")),
            "agn_sha256": rs.sha_file(riw.agn.__file__)}


def platform_info():
    import platform

    try:
        cfg = np.show_config(mode="dicts")
        blas = cfg.get("Build Dependencies", {}).get("blas", cfg)
    except Exception as e:  # older numpy: no dict mode
        blas = f"unavailable: {e}"
    env = {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS")}
    return {"os": platform.platform(), "cpu": os.environ.get("PROCESSOR_IDENTIFIER") or platform.processor(), "cpu_count": os.cpu_count(),
            "numpy": np.__version__, "blas": blas, "threads_env": env, "python": platform.python_version()}


def _provenance():
    import scipy

    return {"platform": platform_info(), "riw_r2_sha256": rs.sha_file(os.path.abspath(__file__)), "prereg_r2_sha256": rs.sha_file(PREREG2), "scipy": scipy.__version__}


def _dev_rule(seed, dev):
    if (seed == riw.DEV_SEED) != bool(dev):
        sys.exit("REFUSED: seed 9599 is the development seed and requires --dev (and --dev requires seed 9599)")


def build_features(a, cell, use_cache, save):
    """-> dict with Ftr, ytr, spk_tr, rid_tr, Fsc, rid_sc, y, meta, extra.  The pool is only run on a cache miss."""
    arm = a.arm
    path = os.path.join(a.out, "feat", _tag(a, cell) + ".npz")
    riw.setup.dev = a.dev
    if use_cache and os.path.exists(path):
        riw.guard_tree(a.sha)  # every r1 guard still runs on a hit
        _dev_rule(a.seed, a.dev)
        z = np.load(path, allow_pickle=False)
        meta, extra = json.loads(str(z["meta"])), json.loads(str(z["extra"]))
        X, y, spk = rs.load()
        learn, score, order = riw.subsets(y, spk, a.seed, a.limit)  # test-split refusal
        pins = json.load(open(os.path.join(riw.CI, "pins_agn.json")))
        if rs.sha_file(riw.agn.NORM) != pins["norm_agn_sha256"]:
            raise SystemExit("REFUSED: norm_agn.npz differs from its pin")
        cur = _file_shas()
        if any(meta.get(k) != v for k, v in cur.items()) or meta.get("sha") != a.sha:
            print("cache stale (code sha changed): recomputing", file=sys.stderr)
        elif not (np.array_equal(z["rid_tr"], order) and np.array_equal(z["rid_sc"], score)):
            print("cache stale (recording sets changed): recomputing", file=sys.stderr)
        else:
            extra["cache_hit"] = True
            return dict(Ftr=z["Ftr"], ytr=y[z["rid_tr"]], spk_tr=spk[0][z["rid_tr"]], rid_tr=z["rid_tr"], Fsc=z["Fsc"], rid_sc=z["rid_sc"], y=y,
                        meta=meta, extra=extra)
    forms = {"POOL": ["carried"], "POOL-FF": ["front_end"]}.get(arm, [])
    ctx, X, y, order, score, meta = riw.setup(a.seed, cell, a.limit, a.scale, a.sha, forms, calib=(arm in NEEDS_CALIB))
    Ftr, rid_tr = riw.assemble(ctx, order, [arm])
    ctx.record_rates = True
    Fsc, rid_sc = riw.assemble(ctx, score, [arm])
    form = forms[0] if forms else None
    rate = riw.rate_of(ctx, form) if form else None
    extra = {"w_in_crc32": riw.crc(ctx.pools[form].w_in) if form else None, "mean_spike_rate": rate,
             "void": rate is not None and (rate == 0.0 or rate > riw.VOID_RATE), "feature_width": int(Ftr[arm].shape[1]),
             "n_fit_recordings": int(len(order)), "cache_hit": False}
    spk = rs.load()[2]
    if save:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez(path, Ftr=Ftr[arm], Fsc=Fsc[arm], rid_tr=rid_tr, rid_sc=rid_sc, ytr=y[rid_tr], ysc=y[rid_sc], spk_tr=spk[0][rid_tr],
                 spk_sc=spk[0][rid_sc], meta=json.dumps(meta, default=float), extra=json.dumps(extra, default=float))
    return dict(Ftr=Ftr[arm], ytr=y[rid_tr], spk_tr=spk[0][rid_tr], rid_tr=rid_tr, Fsc=Fsc[arm], rid_sc=rid_sc, y=y, meta=meta, extra=extra)


# ---- commands --------------------------------------------------------------------------------------------------------


def check_arm(a):
    cell, arm = riw.parse_cell(a.cell), a.arm
    if arm not in ARMS2:
        sys.exit(f"REFUSED: arm {arm}")
    if arm in NEEDS_CALIB and cell[1] < cell[0]:
        sys.exit(f"REFUSED: {arm} needs N >= N_IN (no lossless width-matched copy at 700_256)")
    return cell


def compute(a, readout, use_cache, save):
    cell = check_arm(a)
    t0 = time.time()
    f = build_features(a, cell, use_cache, save)
    acc, nrec, info = readout_score(readout, f["Ftr"], f["ytr"], f["spk_tr"], f["Fsc"], f["rid_sc"], f["y"], a.seed)
    meta = dict(f["meta"], **_provenance())
    res = dict(meta, arm=a.arm, readout=readout, rs=acc, rs_digest=hashlib.sha256(repr(acc).encode()).hexdigest()[:16], n_score_recordings=nrec,
               **{k: v for k, v in f["extra"].items()}, **{k: v for k, v in info.items() if k != "readout"}, seconds=round(time.time() - t0, 1))
    return res, _tag(a, cell)


def write2(outdir, name, res, dev):
    os.makedirs(outdir, exist_ok=True)
    if dev:  # development seed: no RS, RS digest or CV accuracy
        res = {k: v for k, v in res.items() if k not in DEV_STRIP}
    json.dump(res, open(os.path.join(outdir, name), "w"), default=float)
    print(json.dumps(res, default=float))


def cmd_run(a):
    res, tag = compute(a, a.readout, use_cache=True, save=True)
    write2(a.out, f"{tag}_{a.readout}.json", res, a.dev)


def cmd_agree(a):
    """Dev seed 9599, one cell: the same ridge solved in primal and in dual form on the full (z-scored) training set, every lambda of
    the grid; reports the max relative weight difference (max|Wp - Wd| / max|Wp|); exit 1 above 1e-9."""
    if not (a.dev and a.seed == riw.DEV_SEED):
        sys.exit("REFUSED: agree runs on the development seed only (--dev, seed 9599)")
    cell = check_arm(a)
    f = build_features(a, cell, True, True)
    X = np.asarray(f["Ftr"], dtype=np.float64)
    n, d = X.shape
    Y = np.zeros((n, N_CLASS))
    Y[np.arange(n), np.asarray(f["ytr"], dtype=np.int64)] = 1.0
    mu, sd = _zfit(X)
    Z, Yc = (X - mu) / sd, Y - Y.mean(axis=0)
    lams = [g * d / 1024.0 for g in LAMBDAS]
    wp, wd = _solve_grid(Z, Yc, lams, "primal"), _solve_grid(Z, Yc, lams, "dual")
    rel = [float(np.max(np.abs(p - q)) / max(np.max(np.abs(p)), 1e-300)) for p, q in zip(wp, wd)]
    out = {"cmd": "agree", "arm": a.arm, "cell": a.cell, "n_train": n, "n_features": d, "run_path_form": "primal" if d <= n else "dual",
           "rel_diff_per_lambda": rel, "max_rel_diff": max(rel), "threshold": 1e-9, "ok": bool(max(rel) <= 1e-9), **_provenance()}
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, f"agree_{_tag(a, cell)}.json"), "w"), default=float)
    print(json.dumps(out, default=float))
    sys.exit(0 if out["ok"] else 1)


def cmd_rerun(a):
    readout = "online" if a.mutant else a.readout
    stored_path = os.path.join(a.out, f"{_tag(a, check_arm(a))}_{a.readout}.json")
    if not os.path.exists(stored_path):
        sys.exit(f"REFUSED: no stored output {stored_path}")
    stored = json.load(open(stored_path))
    res, _ = compute(a, readout, use_cache=a.reuse_features, save=False)
    keys = ["readout_w_crc32", "lambda", "readout"] + ([] if a.dev else ["rs", "rs_digest"])
    bad = [k for k in keys if stored.get(k) != res.get(k)]
    print(json.dumps({"stored": {k: stored.get(k) for k in keys}, "rerun": {k: res.get(k) for k in keys if not (a.dev and k in DEV_STRIP)},
                      "mismatch": bad, "mutant": bool(a.mutant)}, default=float))
    if a.mutant:
        print("MUTANT DETECTED (determinism red fires)" if bad else "MUTANT UNDETECTED (determinism red is blind)")
        sys.exit(1 if bad else 2)
    sys.exit(1 if bad else 0)


def cmd_selfcheck(a):
    """Stub gains only under the chosen readout (never an arm RS): identity_gain = IDENTITY - REF, graded_leak_gain = LEAK - REF."""
    riw.setup.dev = a.dev
    spkall = None
    for cell in [riw.parse_cell(s) for s in a.cells.split(",")]:
        t0 = time.time()
        ref = "WIDTH-COPY" if cell[1] >= cell[0] else "INPUT-ONLY"
        q = a.leak_q
        names = [ref, "IDENTITY"] + ([] if q is not None else ["LEAK"])
        amp = 0.1 if q is not None else a.amp
        ctx, X, y, order, score, meta = riw.setup(a.seed, cell, a.limit, 1.0, a.sha, [], amp=amp, calib=(ref == "WIDTH-COPY"))
        Ftr, rid_tr = riw.assemble(ctx, order, names)
        Fsc, rid_sc = riw.assemble(ctx, score, names)
        spkall = rs.load()[2][0] if spkall is None else spkall
        leak_extra = {}
        if q is not None:  # --leak-q: amp 0.1 at ONE column per recording; with probability q the true class, else uniform over 20
            rng = np.random.default_rng(rs.sub("s_leakq", a.seed))
            cols = {}
            for r in np.concatenate([rid_tr, rid_sc]):  # fit rows then scoring rows, recording order; both draws every time
                hit, alt = rng.random(), int(rng.integers(N_CLASS))
                cols[int(r)] = int(y[r]) if hit < q else alt
            width = Ftr[ref].shape[1] // rs.K_SEG
            for F, rids in ((Ftr, rid_tr), (Fsc, rid_sc)):
                L = F[ref].copy()
                for i, r in enumerate(rids):
                    for sg in range(rs.K_SEG):  # the amp is constant over frames, so each segment mean carries it
                        L[i, sg * width + cols[int(r)]] += 0.1
                F["LEAK"] = L
            names = names + ["LEAK"]
            allr = np.concatenate([rid_tr, rid_sc])
            leak_extra = {"leak_q": q, "leak_true_fraction": float(np.mean([cols[int(r)] == int(y[r]) for r in allr])), "leak_subseed": "s_leakq"}
        outs = {n: readout_score(a.readout, Ftr[n], y[rid_tr], spkall[rid_tr], Fsc[n], rid_sc, y, a.seed) for n in names}
        acc = {n: o[0] for n, o in outs.items()}
        edges = {n: {"top": o[2].get("lambda_at_top_edge"), "bottom": o[2].get("lambda_at_bottom_edge")} for n, o in outs.items()}
        lossy = cell[1] < cell[0]
        gid, gleak = (None if lossy else acc["IDENTITY"] - acc[ref]), acc["LEAK"] - acc[ref]
        res = dict(meta, **_provenance(), stub="selfcheck", readout=a.readout, amp=amp, ref=ref, identity_gain=gid, graded_leak_gain=gleak,
                   identity_upper_bound_ok=(None if lossy else bool(gid <= 0.02)), leak_at_or_above_delta=bool(gleak >= 0.02),
                   identity_note=("lossy at N < N_IN" if lossy else None), seconds=round(time.time() - t0, 1), lambda_edges=edges, **leak_extra,
                   note="stub gains only; r2 s3: IDENTITY red is a one-sided upper bound over pilot seeds (<= 0.02), aggregation is the caller's")
        write2(a.out, f"selfcheck_{a.seed}_{meta['cell']}_{a.readout}" + (f"_q{a.leak_q}" if a.leak_q is not None else "") + (f"_lim{a.limit}" if a.limit else "") + ".json", res, a.dev)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "rerun", "selfcheck", "agree"))
    ap.add_argument("--seed", type=int, default=riw.DEV_SEED)
    ap.add_argument("--arm")
    ap.add_argument("--cell")
    ap.add_argument("--cells", default="64_256,64_2048,700_256,700_2048")
    ap.add_argument("--readout", default="ridge", choices=("ridge", "online"))
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default=os.path.join(HERE, "out_r2"))
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--amp", type=float, default=0.05)
    ap.add_argument("--leak-q", type=float, default=None)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--mutant", action="store_true")
    ap.add_argument("--reuse-features", action="store_true")
    ap.add_argument("--sha", default=riw.DEFAULT_SHA)
    a = ap.parse_args()
    {"run": cmd_run, "rerun": cmd_rerun, "selfcheck": cmd_selfcheck, "agree": cmd_agree}[a.cmd](a)
