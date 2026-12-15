"""RIW-T harness (PREREG-RIW-T.r3-DRAFT.md, r3.2): lagged-input memory capacity, POOL vs POOL-FF, input kept on.

  riw_t.py devcheck --dev --seed 9599 --cell 64_2048 [--sha FULL] [--limit K] [--out DIR]
  riw_t.py memcap   --seed S --cell C --doses A_LO,A_HI [--sha FULL] [--out DIR] [--limit K] [--snap-mutant]
  riw_t.py rerun    --seed S --cell C --doses A_LO,A_HI [...]   exit 0 equal digest, 1 mismatch
  riw_t.py selfcheck                                             synthetic numpy only, seconds

riw.py and riw_r2.py are frozen and imported untouched (guards, input law, pools, splits, sub-seeds, platform info).
Disclosed choices the prereg leaves open:
- in-speech = any(u_t != 0); onset = first in-speech frame; decided rows need t-8 >= onset; future rows (a subset of the
  decided rows) also need t+8 in speech and t-16 >= onset; frames before 0 read as zero input (silence).
- at N_IN = 700 the 17-frame past window for the FUTURE-LAG residualisation is reduced to each frame's projection on the
  top 64 principal components of u (fit on training rows); at N_IN = 64 it is the raw window.
- lambda is picked per lag (block of target columns) by nested 5-fold CV on mean column R2, ties to the larger lambda;
  R2 on validation rows uses the validation column mean; columns with SST = 0 are skipped.
- determinism mutant (--snap-mutant): the snapshot sub-seed is drawn from os.urandom, so the rerun digest must differ.
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import riw_r2  # noqa: E402  (sets riw.WORKTREE from RIW_WORKTREE; ridge lambda grid; platform info)

riw = riw_r2.riw
rs = riw.rs
K_MAX, K_FUT, W_PAST, PER_CLIP, PLANT_LAG, PLANT_LAG12 = 8, 8, 16, 8, 3, 12
DOSE_GRID = (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)
MIX_GRID = (0.1, 0.2, 0.3, 0.5)  # graded future-lag mutant weights reported on the dev seed
PREREG = os.path.join(os.path.dirname(HERE), "PREREG-RIW-T.r3-DRAFT.md")
OUT = "C:/Users/vinhl/riw-t/out"
FREE_MARGIN = 20 * 2**30


# ---- ridge regression, per-block lambda by nested CV -------------------------------------------------------------


def _z(X, mu=None, sd=None):
    if mu is None:
        mu, sd = X.mean(axis=0), X.std(axis=0)
        sd = np.where(sd == 0.0, 1.0, sd)
    return (X - mu) / sd, mu, sd


def _r2_cols(Y, P):
    sst = ((Y - Y.mean(axis=0)) ** 2).sum(axis=0)
    sse = ((Y - P) ** 2).sum(axis=0)
    ok = sst > 0
    return 1.0 - sse[ok] / sst[ok]


def _gram_solves(Z, Y, lams):
    from scipy.linalg import cho_factor, cho_solve

    n, d = Z.shape
    dual = d > n
    G = Z @ Z.T if dual else Z.T @ Z
    rhs = Y if dual else Z.T @ Y
    for lam in lams:
        A = G.copy()
        A[np.diag_indices_from(A)] += lam
        sol = cho_solve(cho_factor(A, lower=True), rhs)
        yield Z.T @ sol if dual else sol


def ridge_blocks(Ftr, Ytr, blocks, spk_tr, Fva, Yva=None):
    """Multi-output ridge. blocks = list of column slices (one per lag). Returns (val predictions or None, info per block).
    Features and targets are z-scored on the training rows of each fit. lambda per block by 5-fold CV (speaker folds)."""
    X = np.asarray(Ftr, np.float64)
    Y = np.asarray(Ytr, np.float64)
    lams = [g * X.shape[1] / 1024.0 for g in riw_r2.LAMBDAS]
    fold = riw_r2._folds(np.asarray(spk_tr))
    cv = np.zeros((len(blocks), len(lams)))
    nf = 0
    for f in range(riw_r2.K_FOLDS):
        va, tr = np.where(fold == f)[0], np.where(fold != f)[0]
        if len(va) == 0 or len(tr) == 0:
            continue
        nf += 1
        Z, mu, sd = _z(X[tr])
        Yz, ym, ys = _z(Y[tr])
        Zv = (X[va] - mu) / sd
        Yv = (Y[va] - ym) / ys
        for i, W in enumerate(_gram_solves(Z, Yz, lams)):
            P = Zv @ W
            for b, sl in enumerate(blocks):
                r = _r2_cols(Yv[:, sl], P[:, sl])
                cv[b, i] += float(r.mean()) if r.size else 0.0
    if nf == 0:
        raise SystemExit("REFUSED: no usable CV fold")
    cv /= nf
    best = [max(i for i in range(len(lams)) if cv[b, i] >= cv[b].max() - 1e-12) for b in range(len(blocks))]
    Z, mu, sd = _z(X)
    Yz, ym, ys = _z(Y)
    Zv = (np.asarray(Fva, np.float64) - mu) / sd
    P = np.zeros((Zv.shape[0], Y.shape[1]))
    for i, W in enumerate(_gram_solves(Z, Yz, [lams[j] for j in sorted(set(best))])):
        lam_i = sorted(set(best))[i]
        for b, sl in enumerate(blocks):
            if best[b] == lam_i:
                P[:, sl] = (Zv @ W[:, sl]) * ys[sl] + ym[sl]
    info = [{"lambda_index": best[b], "edge_top": best[b] == len(lams) - 1, "edge_bottom": best[b] == 0} for b in range(len(blocks))]
    if Yva is None:
        return P, info
    return P, info, [float(_r2_cols(np.asarray(Yva, np.float64)[:, sl], P[:, sl]).mean()) for sl in blocks]


def residualise(Ptr, Ttr, Pva, Tva, spk_tr, n_blocks):
    """Targets minus their ridge prediction from predictors P (fit on training rows only), per block."""
    d = Ttr.shape[1] // n_blocks
    blocks = [slice(b * d, (b + 1) * d) for b in range(n_blocks)]
    ptr, _ = ridge_blocks(Ptr, Ttr, blocks, spk_tr, Ptr)
    pva, _ = ridge_blocks(Ptr, Ttr, blocks, spk_tr, Pva)
    return Ttr - ptr, Tva - pva


def mc(r2s, clip=True):
    return float(sum(max(r, 0.0) if clip else r for r in r2s))


# ---- snapshots ---------------------------------------------------------------------------------------------------


def snap_rows(u, rng):
    nz = np.any(u != 0.0, axis=1)
    if not nz.any():
        return [], []
    on = int(np.argmax(nz))
    T = len(u)
    elig = [t for t in range(T) if nz[t] and t - K_MAX >= on]
    pick = sorted(rng.choice(elig, min(PER_CLIP, len(elig)), replace=False).tolist()) if elig else []
    fut = [t for t in pick if t + K_FUT < T and nz[t + K_FUT] and t - W_PAST >= on]
    return pick, fut


def frame(u, t):
    return u[t] if 0 <= t < len(u) else np.zeros(u.shape[1], u.dtype)


def collect(ctx, rids, spk, seed, snap_seed):
    """Per snapshot row: POOL phi_t, POOL phi_{t+1}, POOL-FF phi_t (bool), clip id, t, future flag, speaker."""
    P, P1, F, meta, rates = [], [], [], [], {"carried": [], "front_end": []}
    for r in rids:
        u = ctx.u_of(r)
        rng = np.random.default_rng(rs.sub("s_snap", snap_seed) ^ int(r))
        pick, fut = snap_rows(u, rng)
        if not pick:
            continue
        ph = ctx._run("carried", u)
        pf = ctx._run("front_end", u)
        rates["carried"].append(float(ph.mean()))
        rates["front_end"].append(float(pf.mean()))
        for t in pick:
            P.append(ph[t] > 0)
            P1.append((ph[t + 1] if t + 1 < len(ph) else np.zeros_like(ph[t])) > 0)
            F.append(pf[t] > 0)
            meta.append((int(r), t, t in fut, int(spk[r])))
    m = np.array(meta, dtype=np.int64).reshape(-1, 4)
    return np.array(P), np.array(P1), np.array(F), m, {k: float(np.mean(v)) for k, v in rates.items()}


def lag_targets(ctx, m, lags):
    """Stack u_{t+lag} for each lag (negative = past) per row; recomputes u from the frozen input law."""
    out, cache = [], {}
    for r, t, _, _ in m:
        if r not in cache:
            cache = {r: ctx.u_of(r)}
        u = cache[r]
        out.append(np.concatenate([frame(u, t + g) for g in lags]))
    return np.array(out, np.float64)


# ---- the measurement ---------------------------------------------------------------------------------------------


def measure(ctx, seed, cell, spk, order, score, doses, snap_seed, dose_grid=None):
    t0 = time.time()
    Ptr, P1tr, Ftr, mtr, rates = collect(ctx, order, spk, seed, snap_seed)
    Pva, P1va, Fva, mva, _ = collect(ctx, score, spk, seed, snap_seed)
    st = {"collect_s": round(time.time() - t0, 1)}
    n_in = ctx.n_in
    s_tr, s_va = mtr[:, 3], mva[:, 3]
    res = {"rows_train": int(len(mtr)), "rows_val": int(len(mva)), "rate_pool": rates["carried"], "rate_ff": rates["front_end"],
           "rate_ratio": rates["carried"] / rates["front_end"] if rates["front_end"] > 0 else None}
    for name, A in (("POOL", Ptr), ("POOL-FF", Ftr)):
        res[f"active_frac_{name}"] = float(np.mean(A.any(axis=1)))
        res[f"nonconst_frac_{name}"] = float(np.mean(A.std(axis=0) > 0))
    # decided targets: raw lags 0..8, conditional lags 1..8 (residualised on u_t)
    lags = list(range(0, K_MAX + 1))
    Rtr, Rva = lag_targets(ctx, mtr, [-k for k in lags]), lag_targets(ctx, mva, [-k for k in lags])
    raw_blocks = [slice(k * n_in, (k + 1) * n_in) for k in lags]
    Ctr, Cva = residualise(Rtr[:, :n_in], Rtr[:, n_in:], Rva[:, :n_in], Rva[:, n_in:], s_tr, K_MAX)
    con_blocks = [slice(k * n_in, (k + 1) * n_in) for k in range(K_MAX)]
    t1 = time.time()

    def scores(Ftr_, Fva_, tag):
        _, info_r, r2_raw = ridge_blocks(Ftr_, Rtr, raw_blocks, s_tr, Fva_, Rva)
        _, info_c, r2_con = ridge_blocks(Ftr_, Ctr, con_blocks, s_tr, Fva_, Cva)
        return {f"{tag}_r2_raw": r2_raw, f"{tag}_r2_cond": r2_con, f"{tag}_mc": mc(r2_con), f"{tag}_mc_unclipped": mc(r2_con, False),
                f"{tag}_mc_raw": mc(r2_raw[1:]), f"{tag}_edges": [i for i, x in enumerate(info_r + info_c) if x["edge_top"] or x["edge_bottom"]]}

    res.update(scores(Ptr, Pva, "POOL"))
    res.update(scores(Ftr, Fva, "FF"))
    res["A_MC"] = res["POOL_mc"] - res["FF_mc"]
    st["decided_s"] = round(time.time() - t1, 1)
    # plants on POOL-FF (norm rule on training rows)
    ff_norm = float(np.linalg.norm(Ftr.astype(np.float64), axis=1).mean())

    def plant(lag, tag_seed, a, rows_tr, rows_va, derange=False, base=Ftr):
        # only into columns non-constant on the base's training rows AND in every CV training fold: a plant in a
        # train-constant column gives it a tiny training sd, and any validation spike there z-scores to ~1/sd
        # (dev round 2: gains -0.22 at a = 0.001, 64 cell; reviewers A+B round 5)
        fo = riw_r2._folds(rows_tr[:, 3])
        keep = base.std(axis=0) > 0
        for f in range(riw_r2.K_FOLDS):
            if np.any(fo != f):
                keep &= base[fo != f].std(axis=0) > 0
        Rp = np.random.default_rng(rs.sub(tag_seed, seed)).normal(0.0, 1.0, (ctx.n, n_in)) * keep[:, None]
        Utr, Uva = lag_targets(ctx, rows_tr, [-lag]), lag_targets(ctx, rows_va, [-lag])
        if derange:
            g = np.random.default_rng(rs.sub("s_derange", seed))
            Utr, Uva = Utr[np.roll(g.permutation(len(Utr)), 1)], Uva[np.roll(g.permutation(len(Uva)), 1)]
        Qtr, Qva = Utr @ Rp.T, Uva @ Rp.T
        k = a * ff_norm / max(float(np.linalg.norm(Qtr, axis=1).mean()), 1e-12)
        return k * Qtr, k * Qva

    a_lo, a_hi = doses
    t2 = time.time()
    for tag, (lag, sd_tag, a, der) in {"PLANT_lo": (PLANT_LAG, "s_plant", a_lo, False), "PLANT_hi": (PLANT_LAG, "s_plant", a_hi, False),
                                        "PLANTX_hi": (PLANT_LAG, "s_plant", a_hi, True)}.items():
        qtr, qva = plant(lag, sd_tag, a, mtr, mva, der)
        res.update(scores(Ftr + qtr, Fva + qva, tag))
        res[f"{tag}_gain"] = res[f"{tag}_mc"] - res["FF_mc"]
    if dose_grid:
        for a in dose_grid:
            qtr, qva = plant(PLANT_LAG, "s_plant", a, mtr, mva)
            res[f"dose_{a}_gain"] = scores(Ftr + qtr, Fva + qva, "d")["d_mc"] - res["FF_mc"]
    st["plants_s"] = round(time.time() - t2, 1)
    # FUTURE-LAG: rows with the future flag; targets u_{t+1..t+8} residualised on the past window u_{t-16..t}
    t3 = time.time()
    ftr, fva = mtr[:, 2] == 1, mva[:, 2] == 1
    mtr_f, mva_f = mtr[ftr], mva[fva]
    Ttr, Tva = lag_targets(ctx, mtr_f, list(range(1, K_FUT + 1))), lag_targets(ctx, mva_f, list(range(1, K_FUT + 1)))
    Wtr, Wva = lag_targets(ctx, mtr_f, list(range(-W_PAST, 1))), lag_targets(ctx, mva_f, list(range(-W_PAST, 1)))
    if n_in > 64:  # per-frame projection on the top-64 PCs of u (training rows)
        U1 = Wtr.reshape(-1, n_in)
        mu = U1.mean(axis=0)
        V = np.linalg.svd(U1[:: max(1, len(U1) // 20000)] - mu, full_matrices=False)[2][:64].T
        Wtr = ((Wtr.reshape(-1, n_in) - mu) @ V).reshape(len(Wtr), -1)
        Wva = ((Wva.reshape(-1, n_in) - mu) @ V).reshape(len(Wva), -1)
    Gtr, Gva = residualise(Wtr, Ttr, Wva, Tva, mtr_f[:, 3], K_FUT)
    fb = [slice(k * n_in, (k + 1) * n_in) for k in range(K_FUT)]

    def fut(Ftr_, Fva_):
        _, info, r2 = ridge_blocks(Ftr_, Gtr, fb, mtr_f[:, 3], Fva_, Gva)
        return mc(r2), [i for i, x in enumerate(info) if x["edge_top"] or x["edge_bottom"]]

    fut_ff, _ = fut(Ftr[ftr], Fva[fva])
    for tag, (A, B) in {"POOL": (Ptr[ftr], Pva[fva]), "MUT_t1": (P1tr[ftr], P1va[fva]),
                        "MUT_mix": (0.7 * Ptr[ftr] + 0.3 * P1tr[ftr], 0.7 * Pva[fva] + 0.3 * P1va[fva])}.items():
        v, e = fut(A, B)
        res[f"future_{tag}_minus_FF"], res[f"future_{tag}_edges"] = v - fut_ff, e
    for w in (MIX_GRID if dose_grid else ()):  # dev seed only: calibrates the graded mutant's weight before freeze
        res[f"future_mix_{w}_minus_FF"] = fut((1 - w) * Ptr[ftr] + w * P1tr[ftr], (1 - w) * Pva[fva] + w * P1va[fva])[0] - fut_ff
    for tag, (lag, sd_tag) in {"PLANT": (PLANT_LAG, "s_plant"), "PLANT12": (PLANT_LAG12, "s_plant12")}.items():
        qtr, qva = plant(lag, sd_tag, a_hi, mtr_f, mva_f, base=Ftr[ftr])
        res[f"future_{tag}_minus_FF"] = fut(Ftr[ftr] + qtr, Fva[fva] + qva)[0] - fut_ff
    res["future_rows_train"], res["future_rows_val"] = int(ftr.sum()), int(fva.sum())
    st["future_s"] = round(time.time() - t3, 1)
    # permutation check (reported): training targets permuted, same permutation for both arms, unclipped
    perm = np.random.default_rng(rs.sub("s_perm", seed)).permutation(len(Ctr))
    pr = {}
    for tag, (A, B) in {"POOL": (Ptr, Pva), "FF": (Ftr, Fva)}.items():
        pr[tag] = mc(ridge_blocks(A, Ctr[perm], con_blocks, s_tr, B, Cva)[2], False)
    res["perm_A_unclipped"] = pr["POOL"] - pr["FF"]
    res["stage_seconds"] = st
    return res


# ---- commands ----------------------------------------------------------------------------------------------------


def _shas():
    return {k: rs.sha_file(p) for k, p in (("riw_t_sha256", os.path.abspath(__file__)), ("riw_r2_sha256", riw_r2.__file__),
                                            ("riw_sha256", riw.__file__), ("prereg_t_sha256", PREREG))}


def _space_check(out):
    os.makedirs(out, exist_ok=True)
    need = 4 * 50_000 * 2048 // 8  # ponytail: one seed-cell's bit-packed rows, generous; campaign total lives in the launcher
    if shutil.disk_usage(out).free - FREE_MARGIN < need:
        sys.exit("REFUSED: not enough free space on the output drive (20 GB margin)")


def _run(a, dev, snap_seed=None, dose_grid=None):
    cell = riw.parse_cell(a.cell)
    if cell not in ((64, 2048), (700, 2048)):
        sys.exit("REFUSED: RIW-T cells are 64_2048 and 700_2048")
    _space_check(a.out)
    riw.setup.dev = dev
    ctx, X, y, order, score, meta = riw.setup(a.seed, cell, a.limit, 1.0, a.sha, ["carried", "front_end"])
    _, _, spk = rs.load()
    ss = a.seed if snap_seed is None else snap_seed
    doses = tuple(float(x) for x in a.doses.split(",")) if a.doses else (0.05, 0.15)
    t0 = time.time()
    res = measure(ctx, a.seed, cell, spk[0], order, score, doses, ss, dose_grid)
    res.update(meta, **_shas(), platform=riw_r2.platform_info(), doses=list(doses), seconds=round(time.time() - t0, 1), dev=dev)
    body = json.dumps({k: v for k, v in res.items() if k not in ("seconds", "stage_seconds", "platform")}, sort_keys=True, default=float)
    res["digest"] = hashlib.sha256(body.encode()).hexdigest()
    return res, f"{a.seed}_{cell[0]}_{cell[1]}"


def cmd_devcheck(a):
    if not (a.dev and a.seed == riw.DEV_SEED):
        sys.exit("REFUSED: devcheck runs on the development seed only (--dev, seed 9599)")
    res, tag = _run(a, True, dose_grid=DOSE_GRID)
    json.dump(res, open(os.path.join(a.out, f"devcheck_{tag}.json"), "w"), default=float, indent=1)
    keys = ("rows_train", "rows_val", "rate_ratio", "active_frac_POOL", "active_frac_POOL-FF", "nonconst_frac_POOL", "nonconst_frac_POOL-FF",
            "POOL_mc", "FF_mc", "POOL_edges", "FF_edges", "stage_seconds", "seconds")
    print(json.dumps({k: res.get(k) for k in keys}, default=float))
    print("R2_0 POOL", res["POOL_r2_raw"][0], "FF", res["FF_r2_raw"][0])
    print("dose gains", {k: v for k, v in res.items() if k.startswith("dose_")})
    print("mix future-lag", {k: v for k, v in res.items() if k.startswith("future_mix_")})


def cmd_memcap(a):
    riw_r2._dev_rule(a.seed, a.dev)
    snap = int.from_bytes(os.urandom(4), "little") if a.snap_mutant else None
    res, tag = _run(a, a.dev, snap)
    path = os.path.join(a.out, f"{tag}{'_snapmut' if a.snap_mutant else ''}.json")
    json.dump(res, open(path, "w"), default=float, indent=1)
    print(path, res["digest"], "A_MC", res["A_MC"])
    return res


def cmd_rerun(a):
    prev = json.load(open(os.path.join(a.out, f"{a.seed}_{a.cell}.json")))
    a.out = os.path.join(a.out, "rerun")
    res = cmd_memcap(a)
    same = res["digest"] == prev["digest"]
    print("RERUN", "EQUAL" if same else "MISMATCH")
    sys.exit(0 if same else 1)


def cmd_selfcheck(_a):
    """Synthetic: a feature set that linearly holds u_{t-3} must beat a memoryless one on conditional MC; the future-lag
    residualisation must remove that memory's future score; a feature holding u_{t+1} must redden future-lag."""
    g = np.random.default_rng(7)
    T, n_in, d = 4000, 8, 64
    u = np.zeros((T + 40, n_in))
    for t in range(1, T + 40):  # AR(1) input, autocorrelated like speech
        u[t] = 0.8 * u[t - 1] + g.normal(size=n_in)
    ts = np.arange(20, T + 20)
    spk = (ts * 6 // len(ts)).astype(np.int64)
    tr, va = spk < 5, spk >= 5
    R = g.normal(size=(d, n_in))
    mem = np.tanh(u[ts] @ R.T) + 0.7 * (u[ts - 3] @ g.normal(size=(d, n_in)).T)
    nomem = np.tanh(u[ts] @ R.T) + 0.3 * g.normal(size=(len(ts), d))
    fut1 = np.tanh(u[ts] @ R.T) + 0.7 * (u[ts + 1] @ g.normal(size=(d, n_in)).T)
    lagsT = np.concatenate([u[ts - k] for k in range(1, 9)], axis=1)
    Ctr, Cva = residualise(u[ts][tr], lagsT[tr], u[ts][va], lagsT[va], spk[tr], 8)
    blocks = [slice(k * n_in, (k + 1) * n_in) for k in range(8)]
    mc_mem = mc(ridge_blocks(mem[tr], Ctr, blocks, spk[tr], mem[va], Cva)[2])
    mc_no = mc(ridge_blocks(nomem[tr], Ctr, blocks, spk[tr], nomem[va], Cva)[2])
    futT = np.concatenate([u[ts + k] for k in range(1, 9)], axis=1)
    past = np.concatenate([u[ts - k] for k in range(0, 17)], axis=1)
    Gtr, Gva = residualise(past[tr], futT[tr], past[va], futT[va], spk[tr], 8)
    f = {n: mc(ridge_blocks(F[tr], Gtr, blocks, spk[tr], F[va], Gva)[2]) for n, F in (("mem", mem), ("nomem", nomem), ("fut1", fut1))}
    checks = {"memory scores": mc_mem - mc_no > 0.10, "future-lag removes memory": f["mem"] - f["nomem"] <= 0.02,
              "t+1 reddens future-lag": f["fut1"] - f["nomem"] > 0.02}
    print("selfcheck MC mem", round(mc_mem, 4), "nomem", round(mc_no, 4), "| future mem", round(f["mem"], 4), "nomem", round(f["nomem"], 4),
          "fut1", round(f["fut1"], 4))
    for k, v in checks.items():
        print(("OK   " if v else "FAIL ") + k)
    sys.exit(0 if all(checks.values()) else 1)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("devcheck", "memcap", "rerun", "selfcheck"))
    p.add_argument("--seed", type=int, default=riw.DEV_SEED)
    p.add_argument("--cell", default="64_2048")
    p.add_argument("--sha", default=os.environ.get("SHA", "043413709eb4e20dce277622a33909a48dc3f101"))
    p.add_argument("--out", default=OUT)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--doses", default="")
    p.add_argument("--dev", action="store_true")
    p.add_argument("--snap-mutant", action="store_true")
    a = p.parse_args()
    {"devcheck": cmd_devcheck, "memcap": cmd_memcap, "rerun": cmd_rerun, "selfcheck": cmd_selfcheck}[a.cmd](a)


if __name__ == "__main__":
    main()
