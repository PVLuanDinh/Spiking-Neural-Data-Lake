"""RIW r1 measuring harness (PREREG-RIW.r1-DRAFT.md secs 2, 3, 5, 7, 10).  2 x 2 of reservoir cells (N_IN 64|700) x (N 256|2048).

Reuses CI-IN-RAW-FRAME-INPUT/pilot: conf_rs5 (data load, normaliser apply, proj_matrix, probe) and agn (learner/validation
split with the test-split refusal, norm_agn.npz).  Pool code: worktree lanes/res-widen-1203 at the pinned sha, run with
PYTHONPATH=<worktree>/src.  Arms POOL, POOL-FF (recurrence lesioned), INPUT-ONLY, LIN-EXP.

  riw.py run --seed S --arm A --cell NIN_N [--limit K] [--out DIR] [--scale X] [--dev] [--sha FULLSHA]
  riw.py selfcheck [--seed S] [--cells 64_256,...] [--limit K] [--amp A] [--out DIR] [--dev]

Seed 9599 is the development seed (--probe-sub runs on it write `probe_calibration_rs`, the probe-variance calibration): it requires --dev and then writes seconds and the stub gains only, never an RS.
Disclosed choices the prereg leaves open: c is solved on a seeded subset of C_RECS learner recordings (not all of them);
the leak stub adds `amp` to coordinate y of phi; LIN-EXP's R is N(0, 1/N_IN) so its drive matches the pool's.
"""

import argparse
import json
import os
import subprocess
import sys
import time
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CI = os.path.join(os.path.dirname(os.path.dirname(HERE)), "CI-IN-RAW-FRAME-INPUT", "pilot")
sys.path.insert(0, CI)
import agn  # noqa: E402  (split with the test-split refusal, norm_agn.npz; imports conf_rs5 and conf_enc)
import conf_rs5 as rs  # noqa: E402  (data, sub-seeds, normaliser apply, projection, probe)

WORKTREE = r"D:\AI-project\lanes\res-widen-1203"
DEFAULT_SHA = "9df8384d760fa557b3c3de6f3f647246c17a64ba"
DEV_SEED = 9599
ARMS = ("POOL", "POOL-FF", "INPUT-ONLY", "LIN-EXP", "WIDTH-COPY")
CELLS = ((64, 256), (64, 2048), (700, 256), (700, 2048))
K_IN = 64
TARGET_MS = 1.73**2 / 64.0  # mean ||u||^2 / N_IN, the same for every width
C_RECS = 800  # learner recordings used to solve c (seeded subset)
VOID_RATE = 0.9


def parse_cell(s):
    a, b = s.split("_")
    cell = (int(a), int(b))
    if cell not in CELLS:
        sys.exit(f"REFUSED: cell {s} is not one of {CELLS}")
    return cell


def crc(a):
    return zlib.crc32(np.ascontiguousarray(a).tobytes())


# ---- guards ----------------------------------------------------------------------------------------------------------


def guard_tree(sha):
    git = ["git", "-C", WORKTREE]
    head = subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != sha:
        sys.exit(f"REFUSED: worktree HEAD {head} is not the pinned sha {sha}")
    dirty = subprocess.run(git + ["status", "--porcelain", "--", "src"], capture_output=True, text=True).stdout.strip()
    if dirty:
        sys.exit("REFUSED: the pool worktree has uncommitted changes under src/")
    import snn_data_lake

    got = os.path.normcase(os.path.abspath(snn_data_lake.__file__))
    if not got.startswith(os.path.normcase(os.path.join(WORKTREE, "src"))):
        sys.exit(f"REFUSED: snn_data_lake imported from {got}, not the pinned worktree (set PYTHONPATH)")
    return head


def pool_seed_of(seed):
    return rs.sub("s_pool", seed) % 1_000_000


def build_pool(seed, form, n, n_in):
    from snn_data_lake.engine.brain import reservoir_recording_seed
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir.recurrent_pool import make_pool

    return make_pool("lsm", PD_POOL_CONFIG, reservoir_recording_seed(pool_seed_of(seed)), form, window=0, n=n, n_in=n_in, k_in=K_IN)


def assert_default_identity(seed):
    """make_pool with defaults (and with the explicit 256 x 64, k_in 64 call) is the brain's own pool, byte for byte."""
    from snn_data_lake.engine.brain import make_reservoir, reservoir_recording_seed
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir.recurrent_pool import make_pool

    brain = make_reservoir(pool_seed_of(seed))
    dflt = make_pool("lsm", PD_POOL_CONFIG, reservoir_recording_seed(pool_seed_of(seed)), "carried", window=0)
    wide = build_pool(seed, "carried", 256, 64)
    for other in (dflt, wide):
        if brain.w_in.tobytes() != other.w_in.tobytes():
            raise SystemExit("REFUSED: make_pool W_in differs from make_reservoir's")
        if brain.pre.tobytes() != other.pre.tobytes() or brain.w.tobytes() != other.w.tobytes():
            raise SystemExit("REFUSED: pool structure differs")


# ---- the input law ---------------------------------------------------------------------------------------------------


def make_M(seed, n_in):
    return rs.proj_matrix("s_P:1", seed) if n_in == 64 else None  # None = identity (700)


def lift(xn, M):
    return xn @ M.T if M is not None else xn


def solve_c_ms(R, n_in):
    """c with mean_over_frames(||clip(c R, 0, 1)||^2) / n_in == TARGET_MS (r5's bisection, mean-square form)."""
    f = lambda c: float((np.clip(c * R, 0.0, 1.0).astype(np.float64) ** 2).sum(axis=1).mean() / n_in)
    lo, hi = 0.0, 1.0
    while f(hi) < TARGET_MS:
        hi *= 2.0
        if hi > 1e9:
            raise ValueError("REFUSED: target mean square unreachable")
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) < TARGET_MS else (lo, mid)
    return 0.5 * (lo + hi), f(0.5 * (lo + hi))


def fit_c(seed, X, learn, mean, sd, M, n_in, tag="s_cfit"):
    sel = np.random.default_rng(rs.sub(tag, seed)).permutation(learn)[:C_RECS]  # learner speakers only
    R = np.concatenate([np.maximum(lift(rs.norm_apply(np.asarray(X[r], np.float64), mean, sd), M), 0.0).astype(np.float32) for r in sel])
    c, reached = solve_c_ms(R, n_in)
    return c, reached, int(len(sel))


def probe_score(Ftr, ytr, Fsc, rid_sc, y_of, seed, probe_sub=0):
    """conf_rs5.probe_score, with the probe sub-seed rs.sub(f"s_rs{K}", seed) when probe_sub K > 0 (dev-seed calibration only)."""
    from snn_data_lake.readout.laminar_local_readout import LaminarLocalReadout

    if probe_sub <= 0:
        return rs.probe_score(Ftr, ytr, Fsc, rid_sc, y_of, seed)
    r = rs.sub(f"s_rs{probe_sub}", seed)
    probe = LaminarLocalReadout(Ftr.shape[1], n_classes=20, n4=rs.N4, seed=r)
    rng = np.random.default_rng(r)
    for _ in range(rs.EPOCHS):
        for i in rng.permutation(len(Ftr)):
            probe.observe(Ftr[i], int(ytr[i]))
    pred = np.argmax(probe.predict(Fsc), axis=1)
    return float(np.mean((pred == y_of[rid_sc]).astype(int))), int(len(pred))


# ---- features --------------------------------------------------------------------------------------------------------


class Ctx:
    def __init__(self, seed, cell, X, y, mean, sd, c, M, forms, amp=0.0):
        self.seed, (self.n_in, self.n) = seed, cell
        self.X, self.y, self.mean, self.sd, self.c, self.M, self.amp = X, y, mean, sd, c, M, amp
        self.pools = {f: build_pool(seed, f, self.n, self.n_in) for f in forms}
        rng = np.random.default_rng(rs.sub("s_stub", seed))
        k = max(self.n, self.n_in)
        Q, _ = np.linalg.qr(rng.standard_normal((k, min(k, self.n_in) if self.n >= self.n_in else self.n_in)))
        self.Qm = Q[: self.n, : self.n_in] if self.n < self.n_in else Q  # [N, N_IN], orthonormal columns (N >= N_IN) or rows of a rotation
        self.R = np.random.default_rng(rs.sub("s_R", seed)).normal(0.0, 1.0 / np.sqrt(self.n_in), size=(self.n, self.n_in))
        self.rates = {}
        self.s = 1.0  # WIDTH-COPY norm match (a5), set by calibrate
        self.id_scale = 1.0
        self.record_rates = False  # only the scoring pass counts toward the operating-range rate

    def u_of(self, r):
        xn = rs.norm_apply(np.asarray(self.X[r], np.float64), self.mean, self.sd)
        return np.clip(self.c * np.maximum(lift(xn, self.M), 0.0), 0.0, 1.0)

    def streams(self, r, names):
        u = self.u_of(r)
        out = {}
        phi = None
        if "POOL" in names:
            phi = self._run("carried", u)
        if "POOL" in names:
            out["POOL"] = phi
        if "POOL-FF" in names:
            out["POOL-FF"] = self._run("front_end", u)
        if "INPUT-ONLY" in names:
            out["INPUT-ONLY"] = u
        if "LIN-EXP" in names:
            out["LIN-EXP"] = np.maximum(u @ self.R.T, 0.0)
        if "WIDTH-COPY" in names:
            out["WIDTH-COPY"] = self._copy(u)
        if "IDENTITY" in names:  # u through the orthonormal Qm, rescaled by id_scale to WIDTH-COPY's mean feature-row norm (calibrate)
            out["IDENTITY"] = self.id_scale * (u @ self.Qm.T)
        if "LEAK" in names:  # REF features (norm-matched WIDTH-COPY, or INPUT-ONLY at N < N_IN) plus amp at coordinate y
            leak = (self._copy(u) if self.n >= self.n_in else u).copy()
            leak[:, int(self.y[r])] += self.amp
            out["LEAK"] = leak
        return out

    def _tile(self, u):
        return np.tile(u, (1, -(-self.n // self.n_in)))[:, : self.n]

    def _copy(self, u):
        """s * u tiled to width N (each input repeated, cut at N); s from calibrate (a5)."""
        return self.s * self._tile(u)

    def calibrate(self, order):
        """s = mean POOL feature-row norm / mean tiled-u feature-row norm (feature row = seg_mean, the probe's input; per-frame ratio also recorded) over 100 seeded learner recordings (sub-seed s_norm); also the
        scale that gives IDENTITY the same mean row norm as WIDTH-COPY. Runs a throwaway carried pool, carriers reset per recording."""
        sel = np.random.default_rng(rs.sub("s_norm", self.seed)).permutation(order)[:100]
        pool = build_pool(self.seed, "carried", self.n, self.n_in)
        pn, tn, idn, pf, tf = [], [], [], [], []  # feature-row norms (seg_mean, what the probe sees) and per-frame norms
        for r in sel:
            u = self.u_of(r)
            pool.reset_carriers()
            phi = np.stack([np.asarray(pool.percept(ut), dtype=np.float64) for ut in u])
            tu = self._tile(u)
            pn.append(np.linalg.norm(seg_mean(phi)))
            tn.append(np.linalg.norm(seg_mean(tu)))
            idn.append(np.linalg.norm(seg_mean(u @ self.Qm.T)))
            pf.append(np.linalg.norm(phi, axis=1).mean())
            tf.append(np.linalg.norm(tu, axis=1).mean())
        self.s = float(np.mean(pn) / np.mean(tn))
        self.id_scale = float(self.s * np.mean(tn) / np.mean(idn))
        return {"wc_s": self.s, "wc_pool_phi_norm": float(np.mean(pn)), "wc_tiled_u_norm": float(np.mean(tn)),
                "wc_id_scale": self.id_scale, "wc_s_per_frame": float(np.mean(pf) / np.mean(tf)), "wc_calib_recs": int(len(sel)), "wc_calib_subseed": "s_norm"}

    def _run(self, form, u):
        pool = self.pools[form]
        pool.reset_carriers()  # r3.1 sec. 1 recording rule
        phi = np.stack([np.asarray(pool.percept(ut), dtype=np.float64) for ut in u])
        if self.record_rates:
            self.rates.setdefault(form, []).append(float(phi.mean()))
        return phi


def seg_mean(f):
    return f.reshape(rs.K_SEG, f.shape[0] // rs.K_SEG, f.shape[1]).mean(axis=1).reshape(-1).astype(np.float32)


def assemble(ctx, idx, names):
    rows = {n: [] for n in names}
    for r in idx:
        for n, f in ctx.streams(r, names).items():
            rows[n].append(seg_mean(f))
    return {n: np.stack(v) for n, v in rows.items()}, np.asarray(idx)


def subsets(y, spk, seed, limit):
    learn, score = agn.splits(y, spk)  # refuses a test-split row
    if np.any(spk[1][np.concatenate([learn, score])]):  # explicit twin of agn's assert (python -O proof)
        raise SystemExit("REFUSED: a test-split row was selected")
    if limit:
        rng = np.random.default_rng(0)
        learn = np.sort(rng.choice(learn, limit, replace=False))
        score = np.sort(rng.choice(score, limit, replace=False))
    order = np.random.default_rng(rs.sub("s_order", seed)).permutation(learn)
    return learn, score, order


def setup(seed, cell, limit, scale, sha, forms, amp=0.0, calib=False):
    if (seed == DEV_SEED) != bool(getattr(setup, "dev", False)):
        sys.exit("REFUSED: seed 9599 is the development seed and requires --dev (and --dev requires seed 9599)")
    head = guard_tree(sha)
    assert_default_identity(seed)
    X, y, spk = rs.load()
    learn, score, order = subsets(y, spk, seed, limit)
    pins = json.load(open(os.path.join(CI, "pins_agn.json")))
    if rs.sha_file(agn.NORM) != pins["norm_agn_sha256"]:
        raise SystemExit("REFUSED: norm_agn.npz differs from its pin")
    mean, sd = agn.load_norm()
    n_in, n = cell
    M = make_M(seed, n_in)
    c, reached, n_c = fit_c(seed, X, order if limit else learn, mean, sd, M, n_in)
    c *= scale
    ctx = Ctx(seed, cell, X, y, mean, sd, c, M, forms, amp)
    prereg = os.path.join(os.path.dirname(HERE), "PREREG-RIW.r1-DRAFT.md")
    prov = {"riw_sha256": rs.sha_file(os.path.abspath(__file__)), "conf_rs5_sha256": rs.sha_file(rs.__file__.replace(".pyc", ".py")),
            "agn_sha256": rs.sha_file(agn.__file__), "prereg_sha256": rs.sha_file(prereg), "r_crc32": crc(ctx.R)}
    meta = {"sha": head, "numpy": np.__version__, "device": "cpu", "seed": seed, "cell": f"{n_in}_{n}", "c": c, "scale": scale,
            "c_target_ms": TARGET_MS, "c_reached_ms": reached, "c_recs": n_c, "limit": limit, "m_crc32": crc(M) if M is not None else None, **prov}
    if getattr(setup, "dev", False):  # sampling error of c: a second independent 800-recording draw (sub-seed s_cfit2)
        c2, reached2, _ = fit_c(seed, X, order if limit else learn, mean, sd, M, n_in, tag="s_cfit2")
        meta.update(c_second_draw=c2 * scale, c_second_reached_ms=reached2, c_second_subseed="s_cfit2")
    if calib:
        meta.update(ctx.calibrate(order))
    return ctx, X, y, order, score, meta


def rate_of(ctx, form):
    v = ctx.rates.get(form)
    return float(np.mean(v)) if v else None


def write(outdir, name, res, dev):
    os.makedirs(outdir, exist_ok=True)
    if dev:  # development seed: seconds and stub gains only, no RS
        res = {k: v for k, v in res.items() if k not in ("rs", "rs_by_arm", "n_score_recordings")}
    json.dump(res, open(os.path.join(outdir, name), "w"), default=float)
    print(json.dumps(res, default=float))


# ---- commands --------------------------------------------------------------------------------------------------------


def cmd_run(a):
    cell, arm = parse_cell(a.cell), a.arm
    if arm not in ARMS:
        sys.exit(f"REFUSED: arm {arm}")
    if arm == "WIDTH-COPY" and cell[1] < cell[0]:
        sys.exit("REFUSED: WIDTH-COPY needs N >= N_IN (no lossless width-matched copy at 700_256)")
    forms = {"POOL": ["carried"], "POOL-FF": ["front_end"]}.get(arm, [])
    setup.dev = a.dev
    t0 = time.time()
    if a.probe_sub and not (a.dev and a.seed == DEV_SEED):
        sys.exit("REFUSED: --probe-sub is dev-only (--dev, seed 9599)")
    ctx, X, y, order, score, meta = setup(a.seed, cell, a.limit, a.scale, a.sha, forms, calib=(arm == "WIDTH-COPY"))
    names = [arm]
    Ftr, rid_tr = assemble(ctx, order, names)
    ctx.record_rates = True
    Fsc, rid_sc = assemble(ctx, score, names)
    acc, nrec = probe_score(Ftr[arm], y[rid_tr], Fsc[arm], rid_sc, y, a.seed, a.probe_sub)
    form = forms[0] if forms else None
    rate = rate_of(ctx, form) if form else None
    void = rate is not None and (rate == 0.0 or rate > VOID_RATE)
    w_crc = crc(ctx.pools[form].w_in) if form else None
    res = dict(meta, arm=arm, rs=acc, n_score_recordings=nrec, n_fit_recordings=int(len(order)), w_in_crc32=w_crc,
               mean_spike_rate=rate, void=void, probe_sub=a.probe_sub, **({"probe_calibration_rs": acc} if a.probe_sub else {}), feature_width=int(Ftr[arm].shape[1]), seconds=round(time.time() - t0, 1))
    write(a.out, f"{a.seed}_{arm}_{meta['cell']}" + (f"_x{a.scale}" if a.scale != 1.0 else "") + (f"_lim{a.limit}" if a.limit else "") + ".json", res, a.dev)


def cmd_selfcheck(a):
    setup.dev = a.dev
    cells = [parse_cell(s) for s in a.cells.split(",")]
    for cell in cells:
        t0 = time.time()
        ref = "WIDTH-COPY" if cell[1] >= cell[0] else "INPUT-ONLY"
        names = [ref, "IDENTITY", "LEAK"]
        ctx, X, y, order, score, meta = setup(a.seed, cell, a.limit, 1.0, a.sha, [], amp=a.amp, calib=(ref == "WIDTH-COPY"))
        Ftr, rid_tr = assemble(ctx, order, names)
        Fsc, rid_sc = assemble(ctx, score, names)
        acc = {n: rs.probe_score(Ftr[n], y[rid_tr], Fsc[n], rid_sc, y, a.seed)[0] for n in names}
        lossy = cell[1] < cell[0]  # N < N_IN: a rotation cut to N coordinates is lossy, so no IDENTITY red
        gain_id, gain_leak = (None if lossy else acc["IDENTITY"] - acc[ref]), acc["LEAK"] - acc[ref]
        res = dict(meta, stub="selfcheck", amp=a.amp, ref=ref, identity_gain=gain_id, graded_leak_gain=gain_leak,
                   identity_below_half_delta=(None if lossy else bool(gain_id < 0.01)), leak_at_or_above_delta=bool(gain_leak >= 0.02),
                   seconds=round(time.time() - t0, 1), identity_note=("lossy at N < N_IN" if lossy else None),
                   note="stub gains only (the leak is built on REF (norm-matched WIDTH-COPY, or INPUT-ONLY at N < N_IN) + amp at y; gains are RS(IDENTITY) - RS(REF) and RS(LEAK) - RS(REF)); no arm RS is written; the fire rule reads the pilot MEAN")
        write(a.out, f"selfcheck_{a.seed}_{meta['cell']}" + (f"_lim{a.limit}" if a.limit else "") + ".json", res, a.dev)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "selfcheck"))
    ap.add_argument("--seed", type=int, default=DEV_SEED)
    ap.add_argument("--arm")
    ap.add_argument("--cell")
    ap.add_argument("--cells", default="64_256,64_2048,700_256,700_2048")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--out", default=os.path.join(HERE, "out_riw"))
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--amp", type=float, default=0.05)
    ap.add_argument("--probe-sub", type=int, default=0)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--sha", default=DEFAULT_SHA)
    a = ap.parse_args()
    cmd_run(a) if a.cmd == "run" else cmd_selfcheck(a)
