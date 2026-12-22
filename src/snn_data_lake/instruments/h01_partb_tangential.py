"""G4 Part B (g4-wiring-prior.md 3.1 and the DATED PRE-DATA AMENDMENT 2026-10-07): the TANGENTIAL kernel
with pathway structure, fitted on H01 and read by held-out scoring -- the record `growth/wiring_prior.py` reads.

Frame: r = |(x, y) - the white-matter circle's centre|, theta = atan2; per pair d_tan = sqrt((r_mean dtheta)^2
+ dz^2). A pathway = (pre layer x sign, post layer x sign), 14 classes -> 196 cells. Arms, all scored by
held-out binomial log-likelihood on neuron folds (decide), polar-angle region blocks (agree) and the z-interior:
  F  distance-free twin: one flat amplitude per cell
  G  one global kernel (the mixture, `kind` selects gauss / exp for the form disclosure) x a per-cell amplitude
  P  G with a per-cell log-width OFFSET delta_p, partially pooled: penalised NLL + 0.5 pen sum(delta^2), pen
     chosen on the TRAINING folds only by nested folds (A12-style).
Contrasts: G-F (does the kernel beat its distance-free twin) and P-G (does pooling beat the global width).

ORDER IS ENFORCED (amendment 4, A8): `run_planted` reads positions and layer / sign only; `score_h01` refuses
unless a planted record is handed in whose bands recompute and whose every row recomputes to its expectation.
SIMPLIFICATIONS, DISCLOSED in the amendment's dated addendum: P fits delta_p given the global shape (no joint
refit); the penalty search refits the shape on every inner training split; a cell amplitude carries a pseudo-count of
0.5 so a cell with no training edge keeps a positive probability; the planted draw is edge-level, like T3's.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.h01_partb_tangential        (self-check)
"""

import hashlib
import json
import math
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

import numpy as np

from snn_data_lake.infra.paired_statistic import contrast
from snn_data_lake.instruments import h01_distance_kernel as t3
from snn_data_lake.reservoir.cortical_microcircuit import CONN_PROB

N_CLASS = 14  # 7 bands x 2 signs
N_CELL = N_CLASS * N_CLASS
K = t3.K_FOLDS
NB_REG = t3.N_BLOCKS
BIN = t3.BIN_UM
PSEUDO = 0.5
FRAME_VIOLATION_MAX = 0.05  # amendment 1: a session choice
PATHWAY_RECOVERY_TOL = 0.15  # amendment 4 (iii): a session choice
PENALTIES = (1.0, 4.0, 16.0, 64.0)  # nats per unit delta^2: a session choice
DELTAS = np.linspace(-1.5, 1.5, 31)
SEEDS = tuple(range(10350, 10358))  # the confirmatory H01 partitions (amendment 5)
CONTRASTS = ("G-F", "P-G")
KINDS = ("gauss", "exp", "mix")
SCORED_KIND = (
    "mix"  # the form of the G / P arms (frozen text 2: T3's K, the mixture, refit tangentially)
)

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
#:
GRADIENT_CLAIM = {
    "fit_global": (
        "NOT_A_RULE",
        "Part B's arm G -- the ONE GLOBAL tangential kernel shape, not a learning rule. The call "
        "takes the per-cell exposure / connected counts (n, k) and returns a 3-vector of PARAMETERS "
        "(log s, log lam, log rho) for shape(). It is fitted by a 192-point grid over "
        "t3.WIDTH_GRID[::5] squared with three rho values, then t3.nelder_mead on a binomial "
        "negative log-likelihood whose per-cell amplitude is PROFILED analytically inside _profile. "
        "It does NOT differentiate through anything, transport no gradient, and touches no weight: "
        "measured, zero AugAssign in the body and the gate's own _mutates_weightlike False. The "
        "parameters are read by shaped_p and export_params and land in an evidence record; no "
        "synapse is ever set from them",
    ),
    "fit_delta": (
        "NOT_A_RULE",
        "Part B's per-cell log-width OFFSETS for arm P, not a learning rule. The call takes the "
        "global shape `th` AS GIVEN and returns one offset per cell -- 196 of them -- by a 1-D "
        "grid argmin over DELTAS of the penalised cell negative log-likelihood (0.5 * pen * "
        "delta^2), so it profiles a pooled parameter rather than refitting anything. It does NOT "
        "jointly refit the shape (amendment's disclosed simplification), computes no gradient, and "
        "mutates nothing: measured, the body is a single return of pick_delta(delta_table(...)) "
        "with zero assignments and zero AugAssign. It is a pooled estimator over counts, so naming "
        "it LOCAL would claim a locality no synaptic update here has, and naming it DIRECT_SOLVE "
        "would claim a closed form a 31-point grid search is not",
    ),
    # Declared 2026-12-05 23:45Z by the PR 23 owner (G4 thread closed; file arrived with PR 36 1c1a0ef5)
    "fit_depth": (
        "NOT_A_RULE",
        "Part B's F2 anatomical depth ESTIMATOR, not a learning rule: a cumulative-logit model of "
        "each soma's layer band on degree-2 features of its (x, y, z) position, fitted once by "
        "scipy L-BFGS-B (finite-difference gradients inside scipy, over 9 + bands-1 model "
        "parameters) on recorded soma positions. It touches no synapse, no learner and no weight; "
        "the returned {beta, cuts, mu, sd} only map positions to a depth coordinate for the F2 "
        "frame-validity read and pair angles in an evidence record",
    ),
    "cross_fitted_depth": (
        "NOT_A_RULE",
        "Held-out form of fit_depth (each theta block's depth from the fit on the other blocks): "
        "calls fit_depth and depth only, returns one depth per soma, mutates nothing; an "
        "anatomical coordinate for the F2 read, not a learning rule",
    ),
    "_poly2_grad": (
        "NOT_A_RULE",
        "The SPATIAL gradient d(depth)/d(x, y, z) of the fitted depth field, in closed form from "
        "beta: geometry for the F2 frame check (|grad depth| near somata) and pair angles. No loss "
        "is differentiated, no gradient is transported to any weight, nothing is mutated",
    ),
    # Declared 2026-12-22 at landing batch 5 (PR 123 brought the five functions undeclared)
    "f4_fit": (
        "NOT_A_RULE",
        "Part B-L's lateral kernel ESTIMATOR (as fit_global): a grid start, then derivative-free "
        "Nelder-Mead on the profiled binomial NLL of connection counts. Returns three kernel "
        "parameters (log sigma, log lambda, log rho) for an evidence record; no weight is set",
    ),
    "f4_fit_plan": (
        "NOT_A_RULE",
        "Section 31's two planted-world plan rows (truth, seeds, expected reading), or a refusal "
        "when the seeds are not claimed. Fits nothing and mutates nothing",
    ),
    "f4_fit_errors": (
        "NOT_A_RULE",
        "Relative errors of one planted world's finished fit against its planted truth (three "
        "parameters and the exported curve). Arithmetic on a record; no fit, no weight",
    ),
    "read_f4_fit_worlds": (
        "NOT_A_RULE",
        "Section 31's reading of finished units: t intervals of f4_fit_errors and held-out gaps "
        "against fixed bars. A verdict reader; no fit, no weight",
    ),
    "f4_fit_record": (
        "NOT_A_RULE",
        "Assembles section 31's evidence record and refuses units off the plan or from a dirty or "
        "mixed commit. Fits nothing and mutates nothing",
    ),
}


class ExposureRefused(RuntimeError):
    """An edge read was attempted before the planted record holds (amendment 4)."""


class PlanRow(NamedTuple):
    name: str
    truth: dict
    seeds: tuple
    expect: object  # None (band source) | "red_flat" | "pass" | "red_pool"


def _row(name, truth, first, expect):
    return PlanRow(name, truth, tuple(range(first, first + 8)), expect)


# amendment 4's seed map: calibration 10300-07, validation 10308-15, (i) 10316-31, (iii) 10332-47
PLAN = (
    _row("flat_calibration", {"form": "flat"}, 10300, None),
    _row("flat_validation", {"form": "flat"}, 10308, "red_flat"),
    _row("gauss100", {"form": "gauss", "width": 100.0}, 10316, "red_pool"),
    _row("exp100", {"form": "exp", "width": 100.0}, 10324, "red_pool"),
    _row(
        "pathway_widths",
        {"form": "gauss", "width": 100.0, "pathway": (60.0, 160.0)},
        10332,
        "pooling_gate",
    ),
    _row("pathway_flat", {"form": "gauss", "width": 100.0}, 10340, "red_pool"),
)
FRAMES = ("tangential", "euclid")
#: F3's planted rows: the same truths and order on 10900-10947 (frame redesign 7 item 7, 7.1 item 3), F3's identity
PLAN_F3 = tuple(PlanRow(r.name, r.truth, tuple(x + 600 for x in r.seeds), r.expect) for r in PLAN)


def plan_for(kind):
    return PLAN_F3 if kind == "euclid" else PLAN


# ---- the frame ---------------------------------------------------------------------------------
def frame(xyz):
    cx, cy = t3.region_centre()
    dx, dy = xyz[:, 0] - cx, xyz[:, 1] - cy
    return np.hypot(dx, dy), np.arctan2(dy, dx), xyz[:, 2]


def d_tan(fr, i, j):
    if len(fr) == 1:  # F3 (frame redesign 4 item 4, 7 item 7): 3-D Euclidean, NOT tangential
        (xyz,) = fr
        return np.linalg.norm(xyz[i] - xyz[j], axis=-1)
    r, th, z = fr
    dth = (th[i] - th[j] + math.pi) % (
        2.0 * math.pi
    ) - math.pi  # wrapped (check (a): the theta-wrap mutant)
    return np.sqrt((0.5 * (r[i] + r[j]) * dth) ** 2 + (z[i] - z[j]) ** 2)


FRAME_WINDOW = 5  # neighbours each side in the r-order: a session choice (amendment 1 names the statistic, not W)


def frame_violation(layer, r):
    """Soma-level, amendment 1: somata ordered by r (pia outward of the white matter), the band index must be
    non-decreasing along it. A soma violates when one of its FRAME_WINDOW r-order neighbours on either side
    disagrees with the order (an earlier neighbour in a deeper band, or a later one in a shallower band).
    Returns (fraction of somata, count): 0 = r is monotone in the band; the bar is on the fraction."""
    b = np.asarray(layer)[np.argsort(-np.asarray(r), kind="stable")]
    bad = np.zeros(len(b), dtype=bool)
    for w in range(1, FRAME_WINDOW + 1):
        bad[w:] |= b[:-w] > b[w:]  # an earlier (further-out) neighbour carries a deeper band
        bad[:-w] |= b[w:] < b[:-w]  # a later neighbour carries a shallower band
    return float(bad.mean()), int(bad.sum())


def frame_order_refused(layer, r):
    """Whole-band order (amendment (f) F3): the median r of each band must not rise with the band index (band 0
    outermost). The soma statistic above sees only somata within W of a boundary, so a wholly inverted frame with
    few boundaries slips under its 5 percent bar; a rising median is a reversed frame, refused outright."""
    layer, r = np.asarray(layer), np.asarray(r)
    med = [float(np.median(r[layer == b])) for b in np.unique(layer)]
    return any(a < b for a, b in zip(med, med[1:], strict=False))


# ---- F2, the local laminar-depth frame (docs/handoff/g4-partb-frame-redesign-DRAFT-1205.md sections 3-7.1) --------
# Positions and bands only; never an edge. The validity check runs before any planted row (7.1 item 3).
F2_BLOCKS = 5  # 7 item 3: equal-count polar-angle blocks for the cross-fitted check
F2_GRAD_MIN = (
    0.05  # 7 item 4: |grad depth| below this x its median near a soma -> REFUSED_FRAME (F2)
)
F2_GRID_UM, F2_NEAR_UM = 20.0, 50.0  # 7.1 item 1
F2_ANGLE_DEG = 30.0  # 7 item 5: pairs whose endpoint normals differ by more are excluded
F2_EXCL_MAX = (
    0.10  # 7.1 item 2: D_MAX = lower edge of the first distance bin excluding >= 10 % of pairs
)
F2_REPORT_BIN_UM = (
    25.0  # bins of the excluded-share report (pinned; the kernel's own bins stay BIN)
)
F2_NOISE_DRAWS = 20  # 7 item 6
F2_SHUFFLE_GAP = 0.10  # 7 item 6 (b)


def _poly2(xyz, mu, sd):
    """Degree-2 features of standardised positions, no constant (the cut-points carry it): 9 columns."""
    u = (np.asarray(xyz, float) - mu) / sd
    x, y, z = u[:, 0], u[:, 1], u[:, 2]
    return np.stack([x, y, z, x * x, y * y, z * z, x * y, x * z, y * z], axis=1)


def _poly2_grad(xyz, beta, mu, sd):
    """d(eta)/d(xyz) in um^-1 for eta = poly2(xyz) . beta."""
    u = (np.asarray(xyz, float) - mu) / sd
    x, y, z = u[:, 0], u[:, 1], u[:, 2]
    b = beta
    gx = b[0] + 2 * b[3] * x + b[6] * y + b[7] * z
    gy = b[1] + 2 * b[4] * y + b[6] * x + b[8] * z
    gz = b[2] + 2 * b[5] * z + b[7] * x + b[8] * y
    return np.stack([gx / sd[0], gy / sd[1], gz / sd[2]], axis=1)


def fit_depth(xyz, band):
    """The pinned F2 estimator: a cumulative-logit model of band on degree-2 position features. Returns
    {beta, cuts, mu, sd, bands}; depth = poly2 . beta rises with band index (band 0 outermost)."""
    from scipy.optimize import minimize
    from scipy.special import expit

    xyz, band = np.asarray(xyz, float), np.asarray(band)
    bands = np.unique(band)
    k = np.searchsorted(bands, band)
    mu, sd = xyz.mean(0), xyz.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    f = _poly2(xyz, mu, sd)
    nc = len(bands) - 1

    def unpack(p):
        return p[:9], np.cumsum(np.concatenate([[p[9]], np.exp(p[10 : 9 + nc])]))

    def nll(p):
        beta, cuts = unpack(p)
        eta = f @ beta
        c = np.concatenate([[-np.inf], cuts, [np.inf]])
        hi, lo = expit(c[k + 1] - eta), expit(c[k] - eta)
        return -np.log(np.clip(hi - lo, 1e-300, None)).sum()

    p0 = np.concatenate([np.zeros(9), [-(nc - 1) / 2.0], np.zeros(nc - 1)])
    res = minimize(nll, p0, method="L-BFGS-B", options={"maxiter": 5000})
    beta, cuts = unpack(res.x)
    return {
        "beta": beta,
        "cuts": cuts,
        "mu": mu,
        "sd": sd,
        "bands": bands,
        "converged": bool(res.success),
    }


def depth(model, xyz):
    return _poly2(xyz, model["mu"], model["sd"]) @ model["beta"]


def theta_blocks(xyz, n=F2_BLOCKS):
    """Equal-count blocks of the polar angle about the white-matter centre (7 item 3)."""
    th = frame(np.asarray(xyz, float))[1]
    edges = np.quantile(th, np.linspace(0, 1, n + 1))
    return np.clip(np.searchsorted(edges, th, side="right") - 1, 0, n - 1)


def cross_fitted_depth(xyz, band, n=F2_BLOCKS):
    """Each soma's depth from the fit on the other n-1 theta blocks."""
    blk = theta_blocks(xyz, n)
    out = np.empty(len(band))
    for b in range(n):
        m = fit_depth(np.asarray(xyz)[blk != b], np.asarray(band)[blk != b])
        out[blk == b] = depth(m, np.asarray(xyz)[blk == b])
    return out


def _grid_near(xyz, spacing=F2_GRID_UM, near=F2_NEAR_UM):
    from scipy.spatial import cKDTree

    lo, hi = xyz.min(0) - near, xyz.max(0) + near
    axes = [np.arange(a, b + spacing, spacing) for a, b in zip(lo, hi, strict=True)]
    g = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
    d, _ = cKDTree(xyz).query(g, k=1, distance_upper_bound=near)
    return g[np.isfinite(d)], g


def pair_angles(xyz, model, d_bins=F2_REPORT_BIN_UM, chunk=1500):
    """7 item 5 + 7.1 item 2 on ALL soma pairs (never edges): per tangential-distance bin, pairs and pairs whose
    endpoint normals differ by more than F2_ANGLE_DEG; d_tan uses the normal at the pair's midpoint."""
    xyz = np.asarray(xyz, float)
    g = _poly2_grad(xyz, model["beta"], model["mu"], model["sd"])
    nrm = g / np.linalg.norm(g, axis=1, keepdims=True)
    cos_max = math.cos(math.radians(F2_ANGLE_DEG))
    n = len(xyz)
    tot, exc = {}, {}
    for a in range(0, n, chunk):
        i = np.arange(a, min(a + chunk, n))
        for bstart in range(a, n, chunk):
            j = np.arange(bstart, min(bstart + chunk, n))
            ii, jj = np.meshgrid(i, j, indexing="ij")
            keep = ii < jj
            ii, jj = ii[keep], jj[keep]
            if not len(ii):
                continue
            dv = xyz[ii] - xyz[jj]
            mid = 0.5 * (xyz[ii] + xyz[jj])
            gm = _poly2_grad(mid, model["beta"], model["mu"], model["sd"])
            gm /= np.linalg.norm(gm, axis=1, keepdims=True)
            rad = (dv * gm).sum(1)
            dt = np.linalg.norm(dv - rad[:, None] * gm, axis=1)
            bad = (nrm[ii] * nrm[jj]).sum(1) < cos_max
            bins = (dt // d_bins).astype(np.int64)
            for arr, store in ((np.ones_like(bad), tot), (bad, exc)):
                cnt = np.bincount(bins, weights=arr.astype(float))
                for b, c in enumerate(cnt):
                    if c:
                        store[b] = store.get(b, 0.0) + c
    rows = [(b * d_bins, int(tot[b]), int(exc.get(b, 0))) for b in sorted(tot)]
    d_max = None
    for lo_um, t, e in rows:
        if t and e / t >= F2_EXCL_MAX:
            d_max = lo_um
            break
    return {"bins": rows, "d_max_um": d_max if d_max is not None else rows[-1][0] + d_bins}


def f2_validity(xyz, band, seed=0, pairs=True):
    """The F2 validity check, positions and bands only (7, 7.1): cross-fitted soma statistic (the bar), in-sample
    beside it, whole-band order on depth, vanishing normal near somata (the full-hull minimum as a note), the
    30-degree pair report with D_MAX, and both noise references (never a bar)."""
    import random

    from scipy.special import expit

    xyz, band = np.asarray(xyz, float), np.asarray(band)
    full = fit_depth(xyz, band)
    d_in, d_cf = depth(full, xyz), cross_fitted_depth(xyz, band)
    cf_frac, cf_count = frame_violation(band, -d_cf)
    in_frac, _ = frame_violation(band, -d_in)
    order_bad = frame_order_refused(band, -d_cf)
    near, hull = _grid_near(xyz)
    gn = np.linalg.norm(_poly2_grad(near, full["beta"], full["mu"], full["sd"]), axis=1)
    gh = np.linalg.norm(_poly2_grad(hull, full["beta"], full["mu"], full["sd"]), axis=1)
    vanishing = bool((gn < F2_GRAD_MIN * np.median(gn)).any())
    rng = random.Random(f"f2-noise:{seed}")
    nprng = np.random.default_rng(rng.randrange(2**32))
    cuts, bands = full["cuts"], full["bands"]
    c = np.concatenate([[-np.inf], cuts, [np.inf]])
    cdf = expit(c[None, :] - d_cf[:, None])
    probs = np.diff(cdf, axis=1)
    floor = []
    for _ in range(F2_NOISE_DRAWS):
        u = nprng.random(len(band))[:, None]
        drawn = bands[(probs.cumsum(1) < u).sum(1).clip(0, len(bands) - 1)]
        floor.append(frame_violation(drawn, -d_cf)[0])
    k = np.searchsorted(bands, band)
    gap = np.diff(cuts).mean() if len(cuts) > 1 else 1.0
    near_cut = np.min(np.abs(d_cf[:, None] - cuts[None, :]), axis=1) < F2_SHUFFLE_GAP * gap
    shuf = []
    for _ in range(F2_NOISE_DRAWS):
        kk = k.copy()
        step = nprng.choice([-1, 1], size=int(near_cut.sum()))
        kk[near_cut] = np.clip(kk[near_cut] + step, 0, len(bands) - 1)
        shuf.append(frame_violation(bands[kk], -d_cf)[0])
    out = {
        "cross_fitted_fraction": cf_frac,
        "cross_fitted_count": cf_count,
        "in_sample_fraction": in_frac,
        "order_refused": bool(order_bad),
        "vanishing_normal": vanishing,
        "grad_min_near_over_median": float(gn.min() / np.median(gn)),
        "grad_min_hull_over_median_note": float(gh.min() / np.median(gn)),
        "noise_floor_median": float(np.median(floor)),
        "boundary_shuffle_median": float(np.median(shuf)),
        "fit_converged": full["converged"],
    }
    if pairs:
        out["pairs"] = pair_angles(xyz, full)
    ok = cf_frac <= FRAME_VIOLATION_MAX and not order_bad and not vanishing
    out["reading"] = "VALID" if ok else "REFUSED_FRAME (F2)"
    return out


# ---- F4: boundary-interpolated laminar frame (Part B-L, docs/handoff/g4-partb-f4-lateral-DESIGN-DRAFT-1217.md 3) --
#: H01's band labels ARE layer_of over these circles (14,215 / 14,215), so F4 is built from the same circles: its
#: agreement with the labels is by construction and its agreement with true lamination is untested (r1 item 1).
F4_CLAIM = "a lateral kernel in the circle-fit laminar frame"
F4_EDGE_UM = 300.0  # u's scale outside the outermost bands (white matter, Layer 1)
F4_GRAD_H_UM = 1.0  # central-difference step for the normal (pinned)
F4_CURV_DEG = 10.0  # V2: a pair whose endpoint normals differ by more than this is excluded
F4_CURV_FRAC = (
    0.10  # V2: D_CURV = the largest d_lat bin edge below which < 10 % of pairs are excluded
)


def _f4_circles():
    from snn_data_lake.growth.cortical_prior import LAYER_CIRCLES

    v = LAYER_CIRCLES["value"]
    return np.array([c for c, _ in v], dtype=np.float64), np.array(
        [r for _, r in v], dtype=np.float64
    )


def f4_signed(xy):
    """s_k = |p - c_k| - r_k for the six boundary circles, shape (n, 6); negative inside."""
    c, r = _f4_circles()
    return np.linalg.norm(xy[:, None, :] - c[None], axis=2) - r[None]


def f4_depth(xy):
    """(u, band): band = first k with s_k <= 0 (6 = Layer 1), layer_of's rule, deep -> superficial; u = (b - 1) +
    s_{b-1} / (s_{b-1} - s_b) inside bands 1..5, scaled outside."""
    s = f4_signed(np.asarray(xy, dtype=np.float64))
    inside = s <= 0
    b = np.where(inside.any(1), inside.argmax(1), 6)
    u = np.empty(len(s))
    m = b == 0
    u[m] = s[m, 0] / F4_EDGE_UM
    m = b == 6
    u[m] = 6.0 + s[m, 5] / F4_EDGE_UM
    for k in range(1, 6):
        m = b == k
        a, c = s[m, k - 1], s[m, k]
        u[m] = (k - 1) + a / (a - c)
    return u, b


def f4_nested(xy):
    """V1: the count of somata inside boundary k but outside boundary k + 1 (any k); 0 = u is defined."""
    s = f4_signed(np.asarray(xy, dtype=np.float64))
    return int(sum(((s[:, k] <= 0) & (s[:, k + 1] > 0)).sum() for k in range(5)))


def f4_normals(xy):
    """Unit normal = grad u / |grad u| in x-y by central difference (h pinned)."""
    xy = np.asarray(xy, dtype=np.float64)
    h = F4_GRAD_H_UM
    gx = (f4_depth(xy + [h, 0.0])[0] - f4_depth(xy - [h, 0.0])[0]) / (2 * h)
    gy = (f4_depth(xy + [0.0, h])[0] - f4_depth(xy - [0.0, h])[0]) / (2 * h)
    g = np.stack([gx, gy], 1)
    return g / np.linalg.norm(g, axis=1, keepdims=True)


def f4_frame(xyz):
    """F4's frame tuple: ("f4", xyz, normals)."""
    xyz = np.asarray(xyz, dtype=np.float64)
    return ("f4", xyz, f4_normals(xyz[:, :2]))


def f4_lat_rad(fr, i, j):
    """(d_lat, d_rad) per pair: n = normalised mean of the endpoint normals, d_rad = |dxy . n|, d_lat =
    sqrt(|d|^2 - d_rad^2) (z included in |d|)."""
    _, xyz, nrm = fr
    d = xyz[j] - xyz[i]
    n = nrm[i] + nrm[j]
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    dr = np.abs((d[..., :2] * n).sum(-1))
    return np.sqrt(np.maximum((d**2).sum(-1) - dr**2, 0.0)), dr


def f4_curved(fr, i, j):
    """V2: True where the endpoint normals differ by more than F4_CURV_DEG."""
    _, _, nrm = fr
    cos = np.clip((nrm[i] * nrm[j]).sum(-1), -1.0, 1.0)
    return np.degrees(np.arccos(cos)) > F4_CURV_DEG


def unit_class(layer, sign):
    return np.asarray(layer, dtype=np.int64) * 2 + (np.asarray(sign) > 0)


# ---- the population (positions, band, sign, degree marginals -- never an edge) -----------------
@dataclass(frozen=True)
class Pop:
    xyz: np.ndarray
    layer: np.ndarray
    sign: np.ndarray
    cls: np.ndarray
    fr: tuple
    nb: int
    kind: str = "tangential"  # "euclid" = F3, the labelled fallback (frame redesign 7 item 7)


def make_pop(xyz, layer, sign, kind="tangential"):
    xyz = np.asarray(xyz, dtype=np.float64)
    diag = float(np.sqrt(((xyz.max(0) - xyz.min(0)) ** 2).sum()))
    if diag > t3.MAX_EXTENT_UM:  # the unit trap (check (a)): nm fed as um
        raise t3.ArtifactRefused(
            f"units: extent diagonal {diag:.4g} um > {t3.MAX_EXTENT_UM} um (nm?)"
        )
    if kind not in FRAMES:
        raise ValueError(f"unknown frame {kind!r}")
    if kind == "euclid":
        nb = int(math.ceil(diag / BIN)) + 2
        return Pop(
            xyz, np.asarray(layer), np.asarray(sign), unit_class(layer, sign), (xyz,), nb, kind
        )
    fr = frame(xyz)
    r, th, z = fr
    arc = float(r.max() * (th.max() - th.min()))
    nb = int(math.ceil(math.hypot(arc, float(z.max() - z.min())) / BIN)) + 2
    return Pop(xyz, np.asarray(layer), np.asarray(sign), unit_class(layer, sign), fr, nb)


def load_pop(path, pin=None, kind="tangential"):
    z, _ = t3._verified(path, pin)
    return make_pop(t3.xyz_um(z["xyz_nm"]), z["layer"], z["sign"], kind)


def fingerprint(pop):
    h = hashlib.sha256()
    for a in (pop.xyz, pop.layer, pop.sign):
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


# ---- histograms: n (all eligible pairs) and k (edges) by [group, group, cell, bin] -------------
@dataclass
class Hists:
    n_fold: np.ndarray
    k_fold: np.ndarray
    n_block: np.ndarray
    k_block: np.ndarray
    n_int: np.ndarray
    k_int: np.ndarray


def _zeros(g, nb):
    return np.zeros((g, g, N_CELL, nb), dtype=np.int64)


def _add(pop, parts, i, j, which):
    folds, blocks, interior = parts
    b = np.minimum((d_tan(pop.fr, i, j) / BIN).astype(np.int64), pop.nb - 1)
    cell = pop.cls[i] * N_CLASS + pop.cls[j]
    for arr, ga, gb, g, sel in (
        (which[0], folds[i], folds[j], K, None),
        (which[1], blocks[i], blocks[j], NB_REG, None),
        (which[2], folds[i], folds[j], K, interior[i] & interior[j]),
    ):
        key = ((ga * g + gb) * N_CELL + cell) * pop.nb + b
        if sel is not None:
            key = key[sel]
        arr += np.bincount(key, minlength=arr.size).reshape(arr.shape)


def _parts(pop, seed):
    s = t3.seed_streams(seed)
    folds = t3.unit_folds(s[0], len(pop.xyz))
    return (folds, t3.region_blocks(pop.xyz), t3.interior_mask(pop.xyz)), s


def _all_pairs_n(pop):
    """Positions only: ordered pairs per [cell, bin], seed-independent (the planted scale needs it)."""
    n = np.zeros((N_CELL, pop.nb), dtype=np.int64)
    for s, e in t3._chunks(len(pop.xyz)):
        i = np.repeat(np.arange(s, e), len(pop.xyz))
        j = np.tile(np.arange(len(pop.xyz)), e - s)
        keep = i != j
        i, j = i[keep], j[keep]
        b = np.minimum((d_tan(pop.fr, i, j) / BIN).astype(np.int64), pop.nb - 1)
        n += np.bincount(
            (pop.cls[i] * N_CLASS + pop.cls[j]) * pop.nb + b, minlength=n.size
        ).reshape(n.shape)
    return n


def cell_amplitude():
    """Planted pathway amplitudes: CONN_PROB's (target, source) for the modelled layers L2-L6, a small
    constant for L1 / white matter; per cell = (pre class) * 14 + (post class)."""
    amp = np.full(N_CELL, 0.02)
    for a in range(N_CLASS):
        for b in range(N_CLASS):
            la, lb = a // 2, b // 2
            if 1 <= la <= 5 and 1 <= lb <= 5:
                pa = {1: 0, 2: 0, 3: 2, 4: 4, 5: 6}[la] + (0 if a % 2 else 1)
                pb = {1: 0, 2: 0, 3: 2, 4: 4, 5: 6}[lb] + (0 if b % 2 else 1)
                amp[a * N_CLASS + b] = max(CONN_PROB[pb][pa], 1e-3)
    return amp


def planted_prob(truth, d, cell, scale):
    form = truth["form"]
    if form == "flat":
        return np.ones_like(d)
    w = truth["width"] * scale[cell]
    return np.exp(-(d**2) / (2.0 * w**2)) if form == "gauss" else np.exp(-d / w)


def pathway_scales(truth, pop):
    """Per-cell width multiplier: the two most populous cells carry the planted pathway widths."""
    scale = np.ones(N_CELL)
    if truth.get("pathway"):
        n = np.bincount(pop.cls, minlength=N_CLASS)
        pair = np.outer(n, n).astype(float)
        np.fill_diagonal(pair, 0.0)
        pair = pair.ravel()
        for cell, w in zip(np.argsort(-pair)[:2], truth["pathway"]):
            scale[cell] = w / truth["width"]
    return scale


def planted_scale(truth, pop, n_all, n_edges, scale):
    """c with sum n_all * c * amp * shape = n_edges, exact (linear); refuses a clipped world."""
    d = (np.arange(pop.nb) + 0.5) * BIN
    amp = cell_amplitude()
    cells = np.repeat(np.arange(N_CELL), pop.nb)
    shp = planted_prob(truth, np.tile(d, N_CELL), cells, scale).reshape(N_CELL, pop.nb)
    c = n_edges / float((n_all * amp[:, None] * shp).sum())
    if (c * amp[:, None] * shp).max() >= 1.0:
        raise ValueError("planted world clips at 1: the expected-count scale is not linear")
    return c


def build_hists(pop, seed, n_all=None, truth=None, n_edges=None, edges=None):
    """One recording seed: n (positions) and k (planted edges, or H01's `edges` = (pre, post)) hists."""
    parts, streams = _parts(pop, seed)
    n_h = [_zeros(K, pop.nb), _zeros(NB_REG, pop.nb), _zeros(K, pop.nb)]
    k_h = [np.zeros_like(a) for a in n_h]
    if edges is not None:
        _add(pop, parts, edges[0].astype(np.int64), edges[1].astype(np.int64), k_h)
    scale = c = None
    if truth is not None:
        scale = pathway_scales(truth, pop)
        c = planted_scale(truth, pop, n_all, n_edges, scale)
    amp, rng, n = cell_amplitude(), streams[1], len(pop.xyz)
    for s, e in t3._chunks(n):
        i = np.repeat(np.arange(s, e), n)
        j = np.tile(np.arange(n), e - s)
        keep = i != j
        i, j = i[keep], j[keep]
        _add(pop, parts, i, j, n_h)
        if truth is not None:
            cell = pop.cls[i] * N_CLASS + pop.cls[j]
            p = c * amp[cell] * planted_prob(truth, d_tan(pop.fr, i, j), cell, scale)
            hit = rng.random(len(p)) < p
            _add(pop, parts, i[hit], j[hit], k_h)
    return Hists(*(a for pair in zip(n_h, k_h) for a in pair)), parts


# ---- the fits ----------------------------------------------------------------------------------
def shape(d, th, kind="mix"):
    s, lam, rho = (
        math.exp(min(max(float(x), -30.0), 30.0)) for x in th
    )  # a runaway width stays finite
    g = np.exp(-(d**2) / (2.0 * s**2))
    e = np.exp(-d / lam)
    return g if kind == "gauss" else e if kind == "exp" else g + rho * e


def _profile(n, k, g):
    """Per-cell amplitude profiled on (n, k) for the shape g. A cell with NO exposure in these counts has no
    amplitude of its own: it takes the pooled amplitude (all cells), as the flat twin does (N3)."""
    denom = (n * g).sum(1)
    a = (k.sum(1) + PSEUDO) / np.maximum(denom, 1e-300)
    empty = n.sum(1) == 0
    if empty.any():
        a = np.where(empty, k.sum() / max(float((n * g).sum()), 1e-300), a)
    p = np.clip(a[:, None] * g, t3.P_LO, t3.P_HI)
    return a, (k * np.log(p) + (n - k) * np.log1p(-p)).sum(1)


def fit_global(d, n, k, kind="mix"):
    keep = n.sum(1) > 0
    # float64 counts are exact (integers far below 2**53), so the profile is bit-identical and skips the
    # int64 -> float64 cast of three (cells x bins) temporaries on each of the ~460 evaluations of a fit
    n, k = n[keep].astype(np.float64), k[keep].astype(np.float64)

    def nll(th):
        with np.errstate(over="ignore", under="ignore", invalid="ignore", divide="ignore"):
            v = -_profile(n, k, shape(d[None, :], th, kind))[1].sum()
        return v if math.isfinite(v) else math.inf

    grid = t3.WIDTH_GRID[::5]
    best = min(
        (
            (nll(np.array([math.log(s), math.log(lam), math.log(r)])), s, lam, r)
            for s in grid
            for lam in grid
            for r in (0.03, 0.3, 3.0)
        ),
        key=lambda t: t[0],
    )
    x0 = np.array([math.log(best[1]), math.log(best[2]), math.log(best[3])])
    return t3.nelder_mead(nll, x0)[0]


def flat_ll(ntr, ktr, nte, kte):
    a = (ktr.sum(1) + PSEUDO) / np.maximum(ntr.sum(1), 1.0)
    a = np.where(
        ntr.sum(1) == 0, ktr.sum() / max(float(ntr.sum()), 1.0), a
    )  # N3: pooled rate, no exposure
    return _ll(np.broadcast_to(a[:, None], nte.shape), nte, kte)


def _ll(p, n, k):
    p = np.clip(p, t3.P_LO, t3.P_HI)
    return float((k * np.log(p) + (n - k) * np.log1p(-p)).sum())


def shaped_p(d, ntr, ktr, th, kind, delta=None):
    """p[cell, bin] for the amplitude profiled on the training counts (delta = per-cell log-width offset)."""
    dd = d[None, :] if delta is None else d[None, :] * np.exp(-delta)[:, None]
    g = shape(dd, th, kind)
    a, _ = _profile(ntr, ktr, g)
    return a[:, None] * g


def delta_table(d, n, k, th, kind):
    """The unpenalised per-cell NLL at every offset in DELTAS: independent of the penalty, so a split computes it
    ONCE and every penalty picks from it (s1)."""
    n, k = n.astype(np.float64), k.astype(np.float64)  # exact; see fit_global
    return np.stack(
        [-_profile(n, k, shape(d[None, :] * math.exp(-x), th, kind))[1] for x in DELTAS]
    )


def pick_delta(table, pen):
    return DELTAS[np.argmin(table + 0.5 * pen * DELTAS[:, None] ** 2, axis=0)]


def fit_delta(d, n, k, th, kind, pen):
    """Per-cell offset by a 1-D grid on the penalised cell NLL, the shape fixed."""
    return pick_delta(delta_table(d, n, k, th, kind), pen)


def leak_free(train_folds, test_folds, f, g):
    """The nested split's disjointness (check (b)): no inner-train unit group is the outer-held-out f or the
    inner-held-out g, and the inner test folds contain g and avoid f."""
    return f not in train_folds and g not in train_folds and g in test_folds and f not in test_folds


def inner_split(hist_n, hist_k, f, g):
    """Outer fold f held out; inner fold g held out of the rest. Returns ntr, ktr, nte, kte."""
    groups = range(hist_n.shape[0])  # K unit folds or the four region blocks
    tr = [h for h in groups if h != f]
    ok = [h for h in tr if h != g]
    assert leak_free(ok, tr, f, g), f"inner split leaks held-out folds {f}, {g}"
    ntr, ktr = (a[np.ix_(ok, ok)].sum((0, 1)) for a in (hist_n, hist_k))
    nin, kin = (a[np.ix_(tr, tr)].sum((0, 1)) for a in (hist_n, hist_k))
    return ntr, ktr, nin - ntr, kin - ktr


def choose_penalty(d, hist_n, hist_k, f, kind, memo=None):
    """Nested folds on the TRAINING folds only: the penalty with the best summed inner held-out LL. Each inner
    fit starts from its OWN training counts (no initialiser from the outer fit, which saw the inner-held-out
    edges: on a flat objective the initialiser is the answer; amendment (f) F5).

    The inner training counts exclude {f, g} and so are the same set for the split (f, g) and (g, f): `memo`
    (one dict per histogram set, owned by score_labels) holds that split's fit and table so the pair is
    fitted once. Both are pure functions of the counts, so a hit is the value a refit would return."""
    memo = {} if memo is None else memo
    score = dict.fromkeys(PENALTIES, 0.0)
    for g in (h for h in range(hist_n.shape[0]) if h != f):
        ntr, ktr, nte, kte = inner_split(hist_n, hist_k, f, g)
        if frozenset((f, g)) not in memo:
            th_in = fit_global(
                d, ntr, ktr, kind
            )  # N2: the shape never sees the inner-held-out edges
            # once per inner split, not once per penalty
            memo[frozenset((f, g))] = (th_in, delta_table(d, ntr, ktr, th_in, kind))
        th_in, table = memo[frozenset((f, g))]
        for pen in PENALTIES:
            delta = pick_delta(table, pen)
            score[pen] += _ll(shaped_p(d, ntr, ktr, th_in, kind, delta), nte, kte)
    return max(PENALTIES, key=lambda p: score[p])


def score_labels(d, n, k, labels_n, kind="mix", forms=False):
    """Held-out per label: LL of F, G, P (and the three forms if `forms`), fit on train, scored on test."""
    out, memo = [], {}
    for f in range(labels_n):
        ntr, ktr, nte, kte = t3.split(n, k, np.arange(n.shape[0]), f)
        th = fit_global(d, ntr, ktr, kind)
        pen = choose_penalty(d, n, k, f, kind, memo)
        delta = fit_delta(d, ntr, ktr, th, kind, pen)
        rec = {
            "F": flat_ll(ntr, ktr, nte, kte),
            "G": _ll(shaped_p(d, ntr, ktr, th, kind), nte, kte),
            "P": _ll(shaped_p(d, ntr, ktr, th, kind, delta), nte, kte),
            "pen": pen,
            "th": [float(x) for x in th],
            "edges": int(kte.sum()),
        }
        if forms:
            for fm in KINDS:
                thf = th if fm == kind else fit_global(d, ntr, ktr, fm)
                rec[f"form_{fm}"] = _ll(shaped_p(d, ntr, ktr, thf, fm), nte, kte)
                rec[f"th_{fm}"] = [float(x) for x in thf]
        out.append(rec)
    return out


def _diffs(rows):
    s = {m: math.fsum(r[m] for r in rows) for m in ("F", "G", "P")}
    return {"G-F": s["G"] - s["F"], "P-G": s["P"] - s["G"]}


def score_unit(pop, h, kind=SCORED_KIND):
    d = (np.arange(pop.nb) + 0.5) * BIN
    neuron = score_labels(d, h.n_fold, h.k_fold, K, kind, forms=True)
    interior = score_labels(d, h.n_int, h.k_int, K, kind)
    region = score_labels(d, h.n_block, h.k_block, NB_REG, kind)
    return {
        "neuron": _diffs(neuron),
        "interior": _diffs(interior),
        "region": [_diffs([r]) for r in region],
        "forms": {fm: math.fsum(r[f"form_{fm}"] for r in neuron) for fm in KINDS},
        "pen": [r["pen"] for r in neuron],
        "edge_instances": sum(r["edges"] for r in neuron),
        "th_forms": {fm: [r[f"th_{fm}"] for r in neuron] for fm in KINDS},
    }


# ---- bands and the reading (the T3 tri-state machinery, reused) --------------------------------
def form_gap(u, single):
    """The mixture's held-out advantage over one single form, one seed (neuron folds)."""
    return u["forms"]["mix"] - u["forms"][single]


def calibrate_bands(units, contrasts=CONTRASTS):
    return {
        # one band per comparison selection makes (mixture over the chosen single form; amendment (f) F4)
        "form_gap_gauss": max(abs(form_gap(u, "gauss")) for u in units),
        "form_gap_exp": max(abs(form_gap(u, "exp")) for u in units),
        "neuron": {c: max(abs(u["neuron"][c]) for u in units) for c in contrasts},
        "interior": {c: max(abs(u["interior"][c]) for u in units) for c in contrasts},
        "region": [
            {c: max(abs(u["region"][r][c]) for u in units) for c in contrasts}
            for r in range(NB_REG)
        ],
    }


def _state(vals, band):
    mean = math.fsum(vals) / len(vals)
    up = contrast("up", vals)
    if not up.degenerate and up.met and mean > band:
        return 1
    dn = contrast("down", [-x for x in vals])
    return -1 if (not dn.degenerate and dn.met and -mean > band) else 0


def states(units, bands, contrasts=CONTRASTS):
    out = {"neuron": {}, "interior": {}, "region_blocks": [], "region_aggregate": {}}
    for sc in ("neuron", "interior"):
        for c in contrasts:
            out[sc][c] = _state([u[sc][c] for u in units], bands[sc][c])
    for r in range(NB_REG):
        out["region_blocks"].append(
            {
                c: t3.value_state(
                    math.fsum(u["region"][r][c] for u in units) / len(units), bands["region"][r][c]
                )
                for c in contrasts
            }
        )
    for c in contrasts:
        tot = math.fsum(
            math.fsum(u["region"][r][c] for u in units) / len(units) for r in range(NB_REG)
        )
        out["region_aggregate"][c] = t3.value_state(
            tot, math.fsum(bands["region"][r][c] for r in range(NB_REG))
        )
    return out


def read_partb(st, frame_ok=True, planted_ok=True, pooling_sighted=True):
    """A pure function of the states, rows top to bottom. Returns (verdict, kernel kept). `pooling_sighted`: the
    planted pathway-width row fired P-G on H01 positions; without it a P-G reading is uninterpretable."""
    if not frame_ok:
        return "REFUSED_FRAME", None
    if not planted_ok:
        return "REFUSED", None
    sn, sz, sr = st["neuron"], st["interior"], st["region_aggregate"]
    if sn["G-F"] != 1:
        return "RED_PATHWAY_FLAT", None  # the kernel factor leaves the rule (the owner told)
    for c in CONTRASTS:
        if t3._opposite(sn[c], sz[c]):
            return "NOT_READ_BOUNDARY", None
        if t3._opposite(sn[c], sr[c]):
            return "NOT_READ_DISAGREE", None
    if any(blk["G-F"] != 1 for blk in st["region_blocks"]):
        return (
            "RED_PATHWAY_FLAT_REGION",
            None,
        )  # the kernel fails a held-out region (A3 row 6): the factor leaves
    if not pooling_sighted:
        return "NOT_READ_POOLING_UNSIGHTED", None
    if sn["P-G"] != 1:
        return "RED_POOL", "global"  # the global width alone is kept
    return "PASS", "pooled"


# ---- F4 model, fit and planted rows (Part B-L design sections 4, 5, 12-14) ----------------------
F4_SHELL_UM = 200.0  # r4 item 1: only pairs with d_rad <= this enter
F4_RAD_BIN_UM = 25.0  # r4 item 4: 8 radial bins over the shell
F4_NR = int(F4_SHELL_UM / F4_RAD_BIN_UM)
F4_LAT_BIN_UM = 2.0  # r2 item 3
F4_DMAX_CAP_UM = 1000.0  # r4 item 3: the memory cap
F4_AMB_ABS_UM, F4_AMB_REL = 5.0, 0.10  # r4 item 2: frame ambiguity
F4_LL_TOL = 1e-9  # r3 item 2: relative change in total log-likelihood
F4_SWEEPS = 50  # r3 item 2: the sweep cap; hitting it reads REFUSED
F4_RSTAR_UM = 200.0  # section 5: every planted world's radial factor
F4_MIX_RHO = 0.352  # T3's record: c / a = exp(-4.181) / exp(-3.138)
F4_CELL_MIN_PAIRS = (
    10_000  # r5 item 1: below it a cell's amplitude is NOT MEASURED ("assumed: CONN_PROB")
)


class F4NotConverged(RuntimeError):
    """The alternating A / R profile hit F4_SWEEPS before converging: the read is REFUSED, never scored."""


def f4_ambiguous(fr, i, j):
    """r4 item 2: True where d_lat under endpoint normal i and under endpoint normal j differ by more than
    max(5 um, 10 % of the pair's d_lat)."""
    _, xyz, nrm = fr
    d = xyz[j] - xyz[i]
    sq = (d**2).sum(-1)

    def lat(n):
        return np.sqrt(np.maximum(sq - (d[..., :2] * n).sum(-1) ** 2, 0.0))

    a, b = lat(nrm[i]), lat(nrm[j])
    return np.abs(a - b) > np.maximum(F4_AMB_ABS_UM, F4_AMB_REL * 0.5 * (a + b))


def f4_bins(fr, i, j, d_max):
    """(keep, radial bin, lateral bin) for pairs i -> j: kept = inside the shell, below d_max, not ambiguous."""
    lat, rad = f4_lat_rad(fr, i, j)
    keep = (rad <= F4_SHELL_UM) & (lat < d_max) & ~f4_ambiguous(fr, i, j)
    rb = np.minimum((rad / F4_RAD_BIN_UM).astype(np.int64), F4_NR - 1)
    lb = (lat / F4_LAT_BIN_UM).astype(np.int64)
    return keep, rb, lb


def f4_check_shell(d_rad):
    """r4 item 6: a fit fed any pair beyond the shell refuses."""
    if np.any(np.asarray(d_rad) > F4_SHELL_UM):
        raise ValueError(f"a pair beyond the {F4_SHELL_UM} um laminar shell reached the fit")


def f4_profile(n, k, g, r0=None, sweeps=F4_SWEEPS):
    """Shared radial factor (r2 item 1): p[c, r, l] = A[c] R[r] g[l]. Alternating closed-form profiles until the
    relative change in total binomial log-likelihood is < F4_LL_TOL; F4NotConverged at the cap. Returns (A, R, ll).
    A cell with no exposure takes the pooled amplitude (N3), as the tangential frame does."""
    ng = n @ g  # (C, NR)
    kc, kr = k.sum((1, 2)), k.sum((0, 2))
    empty = n.sum((1, 2)) == 0
    r = np.ones(n.shape[1]) if r0 is None else np.array(r0, dtype=np.float64)
    prev = None
    for _ in range(sweeps):
        a = (kc + PSEUDO) / np.maximum(ng @ r, 1e-300)
        if empty.any():
            a = np.where(empty, kc.sum() / max(float((ng @ r).sum()), 1e-300), a)
        r = (kr + PSEUDO) / np.maximum(a @ ng, 1e-300)
        p = np.clip(a[:, None, None] * r[None, :, None] * g[None, None, :], t3.P_LO, t3.P_HI)
        ll = float((k * np.log(p) + (n - k) * np.log1p(-p)).sum())
        s = r.max()
        r, a = r / s, a * s
        if prev is not None and abs(ll - prev) <= F4_LL_TOL * abs(prev):
            return a, r, ll
        prev = ll
    raise F4NotConverged(f"the A / R profile did not converge in {sweeps} sweeps")


def f4_p(a, r, g):
    return a[:, None, None] * r[None, :, None] * g[None, None, :]


def f4_fit(d, n, k, kind="mix"):
    """K's parameters by Nelder-Mead on the profiled NLL (the same grid start and optimiser as `fit_global`);
    R is warm-started from the previous evaluation (deterministic: one serial path per fit)."""
    n, k = n.astype(np.float64), k.astype(np.float64)
    state = {"r": None}

    def nll(th):
        with np.errstate(over="ignore", under="ignore", invalid="ignore", divide="ignore"):
            _, r, ll = f4_profile(n, k, shape(d, th, kind), state["r"])
        state["r"] = r
        return -ll if math.isfinite(ll) else math.inf

    grid = t3.WIDTH_GRID[::5]
    best = min(
        (
            (nll(np.array([math.log(s), math.log(lam), math.log(rh)])), s, lam, rh)
            for s in grid
            for lam in grid
            for rh in (0.03, 0.3, 3.0)
        ),
        key=lambda t: t[0],
    )
    x0 = np.array([math.log(best[1]), math.log(best[2]), math.log(best[3])])
    return t3.nelder_mead(nll, x0)[0]


def f4_split(n, k, labels_n, f):
    """train = pairs with both units outside group f; test = every pair touching f (t3.split, one more axis)."""
    tr = [h for h in range(labels_n) if h != f]
    ntr, ktr = (x[np.ix_(tr, tr)].sum((0, 1)) for x in (n, k))
    return ntr, ktr, n.sum((0, 1)) - ntr, k.sum((0, 1)) - ktr


def f4_score_labels(d, n, k, labels_n, kind="mix", forms=False):
    """Held-out LL per label of G (lateral kernel x R x A) and F (K = 1, same A and R profile)."""
    out = []
    for f in range(labels_n):
        ntr, ktr, nte, kte = f4_split(n, k, labels_n, f)
        ntr_f, ktr_f = ntr.astype(np.float64), ktr.astype(np.float64)
        th = f4_fit(d, ntr, ktr, kind)
        g = shape(d, th, kind)
        a, r, _ = f4_profile(ntr_f, ktr_f, g)
        af, rf, _ = f4_profile(ntr_f, ktr_f, np.ones_like(d))
        rec = {
            "F": _ll(f4_p(af, rf, np.ones_like(d)), nte, kte),
            "G": _ll(f4_p(a, r, g), nte, kte),
            "th": [float(x) for x in th],
            "edges": int(kte.sum()),
        }
        if forms:
            for fm in KINDS:
                thf = th if fm == kind else f4_fit(d, ntr, ktr, fm)
                gf = shape(d, thf, fm)
                af_, rf_, _ = f4_profile(ntr_f, ktr_f, gf)
                pf = f4_p(af_, rf_, gf)
                rec[f"form_{fm}"] = _ll(pf, nte, kte)
                # section 31: a cell with no training edge can predict p near 1; its share is kept apart
                unlit = ktr.sum((1, 2)) == 0
                rec[f"unlit_{fm}"] = _ll(pf[unlit], nte[unlit], kte[unlit])
                rec[f"th_{fm}"] = [float(x) for x in thf]
        out.append(rec)
    return out


F4_CONTRASTS = ("G-F",)


def f4_score_unit(h, d):
    neuron = f4_score_labels(d, h.n_fold, h.k_fold, K, SCORED_KIND, forms=True)
    interior = f4_score_labels(d, h.n_int, h.k_int, K, SCORED_KIND)
    region = f4_score_labels(d, h.n_block, h.k_block, NB_REG, SCORED_KIND)

    def diffs(rows):
        return {"G-F": math.fsum(r["G"] for r in rows) - math.fsum(r["F"] for r in rows)}

    return {
        "neuron": diffs(neuron),
        "interior": diffs(interior),
        "region": [diffs([r]) for r in region],
        "forms": {fm: math.fsum(r[f"form_{fm}"] for r in neuron) for fm in KINDS},
        "forms_unlit": {fm: math.fsum(r[f"unlit_{fm}"] for r in neuron) for fm in KINDS},
        "edge_instances": sum(r["edges"] for r in neuron),
        "th_forms": {fm: [r[f"th_{fm}"] for r in neuron] for fm in KINDS},
    }


def read_partb_f4(st, frame_ok=True, planted_ok=True, converged=True):
    """Part B-L's reading (design 4, r3 item 2): first row that applies."""
    if not frame_ok:
        return "REFUSED_FRAME"
    if not converged:
        return "REFUSED_NO_CONVERGENCE"
    if not planted_ok:
        return "REFUSED"
    sn, sz, sr = st["neuron"], st["interior"], st["region_aggregate"]
    if sn["G-F"] != 1:
        return "RED_LATERAL_FLAT"
    if t3._opposite(sn["G-F"], sz["G-F"]):
        return "NOT_READ_BOUNDARY"
    if t3._opposite(sn["G-F"], sr["G-F"]):
        return "NOT_READ_DISAGREE"
    if any(blk["G-F"] != 1 for blk in st["region_blocks"]):
        return "RED_LATERAL_FLAT_REGION"
    return "PASS"


# planted truths: lateral kernel x radial factor x CONN_PROB amplitude
def f4_truth_lat(truth, lat):
    form = truth["form"]
    if form == "flat":
        return np.ones_like(lat)
    if form == "gauss":
        return np.exp(-(lat**2) / (2.0 * truth["width"] ** 2))
    if form == "mix":
        return np.exp(-(lat**2) / (2.0 * truth["width"] ** 2)) + truth.get(
            "rho", F4_MIX_RHO
        ) * np.exp(-lat / truth["lambda"])
    if form == "exp":
        return np.exp(-lat / truth["lambda"])
    raise ValueError(f"unknown planted form {form!r}")


def f4_split_cells(pop):
    """R6 (r3 item 1): cells sorted by (pre band, post band), split at the pair-count median -> bool per cell
    (True = the 300 um half)."""
    n = np.bincount(pop.cls, minlength=N_CLASS).astype(float)
    pairs = np.outer(n, n).ravel()
    order = sorted(range(N_CELL), key=lambda c: ((c // N_CLASS) // 2, (c % N_CLASS) // 2, c))
    cum = np.cumsum(pairs[order])
    long_ = np.zeros(N_CELL, dtype=bool)
    long_[[c for c, s in zip(order, cum, strict=True) if s > cum[-1] / 2.0]] = True
    return long_


def f4_truth_rad(truth, rad, cell, long_cells):
    rs = truth.get("rad", ("one", F4_RSTAR_UM))
    if rs[0] == "one":
        return np.exp(-rad / rs[1])
    if rs[0] == "split":
        return np.exp(-rad / np.where(long_cells[cell], rs[2], rs[1]))
    raise ValueError(f"unknown planted radial factor {rs!r}")


def f4_truth_geometry(pop, truth, i, j):
    """(lat, rad) of the planted world: F4 itself, or the one-centre frame for R5 (lat = d_tan, rad = |dr|)."""
    if truth.get("frame") == "onecentre":
        oc = pop.oc
        return d_tan(oc, i, j), np.abs(oc[0][i] - oc[0][j])
    return f4_lat_rad(pop.fr, i, j)


@dataclass(frozen=True)
class PopF4:
    xyz: np.ndarray
    layer: np.ndarray
    sign: np.ndarray
    cls: np.ndarray
    fr: tuple
    oc: tuple  # the one-centre tangential frame, for R5's planted world only
    d_max: float
    nl: int
    kind: str = "f4"


def make_pop_f4(xyz, layer, sign, d_max=F4_DMAX_CAP_UM):
    xyz = np.asarray(xyz, dtype=np.float64)
    diag = float(np.sqrt(((xyz.max(0) - xyz.min(0)) ** 2).sum()))
    if diag > t3.MAX_EXTENT_UM:  # the unit trap (red (a))
        raise t3.ArtifactRefused(
            f"units: extent diagonal {diag:.4g} um > {t3.MAX_EXTENT_UM} um (nm?)"
        )
    if f4_nested(xyz[:, :2]):
        raise ValueError("REFUSED_FRAME: V1, a boundary circle is not nested inside the next")
    d_max = float(min(d_max, F4_DMAX_CAP_UM))
    nl = int(math.ceil(d_max / F4_LAT_BIN_UM))
    return PopF4(
        xyz,
        np.asarray(layer),
        np.asarray(sign),
        unit_class(layer, sign),
        f4_frame(xyz),
        frame(xyz),
        d_max,
        nl,
    )


def _f4_pairs(n):
    for s, e in t3._chunks(n):
        i = np.repeat(np.arange(s, e), n)
        j = np.tile(np.arange(n), e - s)
        keep = i != j
        yield i[keep], j[keep]


def f4_planted_scale(pop, truth, n_edges, long_cells):
    """c with sum over ALL ordered pairs of c * amp * R* * K = n_edges (exact, one positions pass); refuses a
    world that clips at 1."""
    amp, tot, top = cell_amplitude(), 0.0, 0.0
    for i, j in _f4_pairs(len(pop.xyz)):
        cell = pop.cls[i] * N_CLASS + pop.cls[j]
        lat, rad = f4_truth_geometry(pop, truth, i, j)
        p = amp[cell] * f4_truth_rad(truth, rad, cell, long_cells) * f4_truth_lat(truth, lat)
        tot += float(p.sum())
        top = max(top, float(p.max()))
    c = n_edges / tot
    if c * top >= 1.0:
        raise ValueError("planted world clips at 1: the expected-count scale is not linear")
    return c


_F4_SHELL = {}
_F4_SHELL_LOCK = threading.Lock()


def f4_shell_pairs(pop):
    """Positions only, once per population: (i, j, base) of every kept shell pair, base = the
    [cell, rad, lat] flat index. Seed-independent, so every unit reuses it."""
    key = fingerprint(pop)
    with _F4_SHELL_LOCK:
        if key not in _F4_SHELL:
            parts = []
            for i, j in _f4_pairs(len(pop.xyz)):
                keep, rb, lb = f4_bins(pop.fr, i, j, pop.d_max)
                i, j = i[keep], j[keep]
                cell = pop.cls[i] * N_CLASS + pop.cls[j]
                parts.append(
                    (
                        i.astype(np.int32),
                        j.astype(np.int32),
                        (cell * F4_NR + rb[keep]) * pop.nl + lb[keep],
                    )
                )
            _F4_SHELL[key] = tuple(np.concatenate(x) for x in zip(*parts, strict=True))
        return _F4_SHELL[key]


def f4_build_hists(pop, seed, truth=None, c=None, long_cells=None, edges=None):
    """n (shell pairs, positions) and k (planted edges, or H01's `edges`) by [group, group, cell, rad, lat].
    Keys are gathered and counted once per array (one bincount each), never per chunk."""
    parts, streams = _parts(pop, seed)
    folds, blocks, interior = parts
    shp = (N_CELL, F4_NR, pop.nl)
    size = N_CELL * F4_NR * pop.nl

    def count(i, j, base):
        out = []
        for ga, gb, g, sel in (
            (folds[i], folds[j], K, None),
            (blocks[i], blocks[j], NB_REG, None),
            (folds[i], folds[j], K, interior[i] & interior[j]),
        ):
            key = (ga.astype(np.int64) * g + gb) * size + base
            if sel is not None:
                key = key[sel]
            out.append(np.bincount(key, minlength=g * g * size).reshape((g, g) + shp))
        return out

    si, sj, sbase = f4_shell_pairs(pop)
    n_h = count(si, sj, sbase)
    hits = []
    if edges is not None:
        hits.append((edges[0].astype(np.int64), edges[1].astype(np.int64)))
    if truth is not None:
        amp, rng = cell_amplitude(), streams[1]
        for i, j in _f4_pairs(len(pop.xyz)):
            cell = pop.cls[i] * N_CLASS + pop.cls[j]
            lat, rad = f4_truth_geometry(pop, truth, i, j)
            p = (
                c
                * amp[cell]
                * f4_truth_rad(truth, rad, cell, long_cells)
                * f4_truth_lat(truth, lat)
            )
            hit = rng.random(len(p)) < p
            hits.append((i[hit], j[hit]))
    if hits:
        i = np.concatenate([h[0] for h in hits])
        j = np.concatenate([h[1] for h in hits])
        keep, rb, lb = f4_bins(pop.fr, i, j, pop.d_max)
        i, j = i[keep], j[keep]
        cell = pop.cls[i] * N_CLASS + pop.cls[j]
        k_h = count(i, j, (cell * F4_NR + rb[keep]) * pop.nl + lb[keep])
    else:
        k_h = [np.zeros_like(a) for a in n_h]
    return Hists(*(a for pair in zip(n_h, k_h, strict=True) for a in pair))


def f4_lat_centres(pop):
    return (np.arange(pop.nl) + 0.5) * F4_LAT_BIN_UM


def f4_unit(pop, seed, truth, c, long_cells):
    with _BUILD:
        h = f4_build_hists(pop, seed, truth, c, long_cells)
    d = f4_lat_centres(pop)
    try:
        u = f4_score_unit(h, d)
        u["converged"] = True
    except F4NotConverged as e:
        u = {"converged": False, "why": str(e)}
    if u["converged"] and truth.get("form") in ("gauss", "mix"):
        n, k = h.n_fold.sum((0, 1)), h.k_fold.sum((0, 1))
        u["th_all"] = [
            float(x) for x in f4_fit(d, n, k, truth["form"] if truth["form"] == "gauss" else "mix")
        ]
    u["seed"] = int(seed)
    u["edges_drawn"] = int(h.k_fold.sum())
    return u


# the planted plan (design 5, r3 item 1; seeds = board line 183, layout 11.9)
F4_SEED0 = 56000


def _f4_row(name, truth, first, n, expect):
    return PlanRow(name, truth, tuple(range(F4_SEED0 + first, F4_SEED0 + first + n)), expect)


PLAN_F4 = (
    _f4_row("C_calibration", {"form": "flat"}, 0, 16, None),
    _f4_row("R1_radial_only", {"form": "flat"}, 16, 8, "red_lateral_flat"),
    _f4_row("R2a_gauss30", {"form": "gauss", "width": 30.0}, 24, 8, "recover10"),
    _f4_row("R2b_gauss60", {"form": "gauss", "width": 60.0}, 32, 8, "recover10"),
    _f4_row("R2c_gauss100", {"form": "gauss", "width": 100.0}, 40, 8, "recover10"),
    _f4_row(
        "R3_mixture", {"form": "mix", "width": 42.757, "lambda": 104.266}, 48, 8, "recover10_mix"
    ),
    _f4_row("R4_gauss60", {"form": "gauss", "width": 60.0}, 56, 8, "resolution_a"),
    _f4_row("R4_gauss80", {"form": "gauss", "width": 80.0}, 56, 8, "resolution_b"),
    _f4_row(
        "R5_onecentre60", {"form": "gauss", "width": 60.0, "frame": "onecentre"}, 64, 8, "recover15"
    ),
    _f4_row(
        "R6_split_radial60",
        {"form": "gauss", "width": 60.0, "rad": ("split", 100.0, 300.0)},
        72,
        8,
        "recover10",
    ),
)
F4_T4 = 2.776  # t(0.975, 4): R4's interval over the five neuron-fold training fits (pinned r5)


def f4_sigma_folds(u, form="gauss"):
    return [math.exp(th[0]) for th in u["th_forms"][form]]


def f4_interval(u):
    s = f4_sigma_folds(u)
    m = math.fsum(s) / len(s)
    sd = math.sqrt(math.fsum((x - m) ** 2 for x in s) / (len(s) - 1))
    half = F4_T4 * sd / math.sqrt(len(s))
    return m - half, m + half


def f4_degenerate(u, d_max):
    th = u.get("th_all")
    return th is not None and (math.exp(th[0]) > d_max / 3.0 or math.exp(th[1]) > d_max / 3.0)


def f4_row_holds(row, units, bands, pop, partner=None):
    """Design 5 + r3: every row's bar. R4 rows are judged together (partner = the other R4 row's units)."""
    if not all(u["converged"] for u in units):
        return False
    st = states(units, bands, contrasts=F4_CONTRASTS)
    verdict = read_partb_f4(st)
    if row.expect == "red_lateral_flat":
        return verdict == "RED_LATERAL_FLAT" and no_positive_kernel(st)
    if verdict != "PASS" or any(f4_degenerate(u, pop.d_max) for u in units):
        return False
    w = row.truth["width"]
    if row.expect in ("recover10", "recover15"):
        tol = 0.10 if row.expect == "recover10" else 0.15
        ok = sum(abs(math.exp(u["th_all"][0]) - w) <= tol * w for u in units)
        return ok >= 7
    if row.expect == "recover10_mix":
        lam = row.truth["lambda"]
        ok = sum(
            abs(math.exp(u["th_all"][0]) - w) <= 0.10 * w
            and abs(math.exp(u["th_all"][1]) - lam) <= 0.10 * lam
            and u["forms"]["mix"] > max(u["forms"]["gauss"], u["forms"]["exp"])
            for u in units
        )
        return ok >= 7
    if row.expect in ("resolution_a", "resolution_b"):
        if partner is None:
            return False
        lo = units if row.expect == "resolution_a" else partner
        hi = partner if row.expect == "resolution_a" else units
        ok = sum(f4_interval(a)[1] < f4_interval(b)[0] for a, b in zip(lo, hi, strict=True))
        return ok >= 7
    raise ValueError(f"unknown expectation {row.expect!r}")


def f4_shell_census(pop):
    """Positions only (r5 items 1 and 3): kept shell pairs per cell, and shell / excluded pairs per d_lat bin."""
    cnt = np.zeros(N_CELL, dtype=np.int64)
    tot = np.zeros(pop.nl, dtype=np.int64)
    exc = np.zeros(pop.nl, dtype=np.int64)
    for i, j in _f4_pairs(len(pop.xyz)):
        lat, rad = f4_lat_rad(pop.fr, i, j)
        sh = (rad <= F4_SHELL_UM) & (lat < pop.d_max)
        amb = f4_ambiguous(pop.fr, i, j)
        lb = (lat / F4_LAT_BIN_UM).astype(np.int64)
        tot += np.bincount(lb[sh], minlength=pop.nl)[: pop.nl]
        exc += np.bincount(lb[sh & amb], minlength=pop.nl)[: pop.nl]
        k = sh & ~amb
        cnt += np.bincount(pop.cls[i[k]] * N_CLASS + pop.cls[j[k]], minlength=N_CELL)
    return {
        "cell_shell_pairs": cnt.tolist(),
        "amplitude_measured": (cnt >= F4_CELL_MIN_PAIRS).tolist(),
        "shell_pairs_kept": int(cnt.sum()),
        "shell_by_bin": tot.tolist(),
        "excluded_by_bin": exc.tolist(),
    }


def run_planted_f4(pop, plan=PLAN_F4, n_edges=t3.N_EDGES, workers=1, log=None, census=None):
    """Positions + layer/sign only (no edge is read). Calibration -> bands -> every other row."""
    census = f4_shell_census(pop) if census is None else census
    long_cells = f4_split_cells(pop)
    rows, bands = {}, None
    for row in plan:
        c = f4_planted_scale(pop, row.truth, n_edges, long_cells)
        units = _fan(
            lambda s, t=row.truth, c=c: f4_unit(pop, s, t, c, long_cells), row.seeds, workers
        )
        rows[row.name] = {"units": units, "scale": c}
        if row.expect is None:
            if not all(u["converged"] for u in units):
                raise F4NotConverged(
                    "a calibration unit did not converge: no bands, the stage is REFUSED"
                )
            bands = calibrate_bands(units, contrasts=F4_CONTRASTS)
        if log:
            log(row.name)
    for row in plan[1:]:
        partner = None
        if row.expect in ("resolution_a", "resolution_b"):
            other = [
                r for r in plan if r.expect in ("resolution_a", "resolution_b") and r is not row
            ]
            partner = rows[other[0].name]["units"]
        conv = all(u["converged"] for u in rows[row.name]["units"])
        rows[row.name]["reading"] = (
            read_partb_f4(states(rows[row.name]["units"], bands, contrasts=F4_CONTRASTS))
            if conv
            else "REFUSED_NO_CONVERGENCE"
        )
        rows[row.name]["holds"] = f4_row_holds(row, rows[row.name]["units"], bands, pop, partner)
    return {
        "claim": F4_CLAIM + f", within a {F4_SHELL_UM:g} um laminar shell",
        "plan": plan_dicts(plan),
        "population_sha256": fingerprint(pop),
        "n_edges_target": n_edges,
        "d_max_um": pop.d_max,
        "bin_edges": {
            "radial_um": [F4_RAD_BIN_UM * b for b in range(F4_NR + 1)],
            "lateral_um": {"step": F4_LAT_BIN_UM, "to": pop.d_max},
        },
        "shell_census": census,
        "depth_scope": f"measured within {F4_SHELL_UM:g} um of depth only; beyond it T2 states an extrapolation",
        "bands": bands,
        "rows": rows,
        "all_rows_hold": all(r.get("holds", True) for r in rows.values()),
    }


# ---- F4's H01 read (design 4, 7, 11-15): the gate, the score and the record --------------------
#: Open items that keep an F4 record out of T2 until each is closed by a reviewed change (r1 item 4, design 6).
#: A+B signed 2026-12-21 (design 1217 section 18; amendment in grown_cascade): a cited ASSUMED value, never measured
F4_UM_PER_STEP = 600.0
F4_UM_PER_STEP_SOURCE = (
    "assumed: median of direct body-temperature axonal measurements, one value per cell class per study "
    "(Olah pyramidal recomputed 0.65-0.76 (recomputed from the published group means, unpublished; the "
    "published 0.851 gives the same median), Li PV 0.46 / SST 0.38, Casale FS 0.6 / SOM 0.9); Micheva "
    "(room temperature) and Girard (orthodromic, includes synaptic delay) excluded; constant speed assumed; "
    "median 0.60 m/s, one step = 1 ms, so 0.6 m/s = 600 um/step"
)

F4_OPEN = (
    "density: measured in the record (full-depth strip rule); the assumed constant moves only on A+B",
    "consumers: wiring_prior._check / grown_cascade.check_wiring do not yet read a part_b_lateral record "
    "(a reviewed change, with its reds)",
)


def _f4_partner(plan, row):
    """The other R4 row of the plan (R4 rows are judged together), else None."""
    if row.expect not in ("resolution_a", "resolution_b"):
        return None
    return next(r for r in plan if r.expect in ("resolution_a", "resolution_b") and r is not row)


def validate_planted_f4(record, pop):
    """Recomputed from the record, never a stored verdict (T3's 2.15 rule): population, density, plan (PLAN_F4,
    in full and in order), D_MAX, every row's seeds, the bands (from the calibration units) and every row's
    `holds` by f4_row_holds (R4 rows with their partner). Returns the recomputed bands."""
    if not record:
        raise ExposureRefused("no planted record: H01's edges are not read")
    if record.get("population_sha256") != fingerprint(pop):
        raise ExposureRefused("the planted record was drawn on a different population")
    if record.get("n_edges_target") != t3.N_EDGES:
        raise ExposureRefused("the planted record was drawn at a different edge count (density)")
    rows = record.get("rows") or {}
    if _plan_json(record.get("plan")) != _plan_json(plan_dicts(PLAN_F4)) or set(rows) != {
        r.name for r in PLAN_F4
    }:
        raise ExposureRefused("the planted record's plan differs from PLAN_F4")
    if record.get("d_max_um") != pop.d_max:
        raise ExposureRefused("the planted record's D_MAX differs from this population's")
    for r in PLAN_F4:
        if [u.get("seed") for u in rows[r.name].get("units", ())] != list(r.seeds):
            raise ExposureRefused(f"row {r.name}: its units are not the plan's seeds")
    calib = rows[PLAN_F4[0].name]["units"]
    if not all(u.get("converged") for u in calib):
        raise ExposureRefused("a calibration unit did not converge: no bands")
    bands = calibrate_bands(calib, contrasts=F4_CONTRASTS)
    if _plan_json(bands) != _plan_json(record.get("bands")):
        raise ExposureRefused("the planted bands do not recompute from the calibration units")
    for r in PLAN_F4[1:]:
        p = _f4_partner(PLAN_F4, r)
        partner = None if p is None else rows[p.name]["units"]
        if not f4_row_holds(r, rows[r.name]["units"], bands, pop, partner):
            raise ExposureRefused(f"planted row {r.name} does not hold on recomputation")
    return bands


def f4_excluded_share(census):
    """Excluded (frame-ambiguous) share of shell pairs per d_lat bin; None where a bin holds no shell pair."""
    return [
        (e / t if t else None)
        for e, t in zip(census["excluded_by_bin"], census["shell_by_bin"], strict=True)
    ]


def f4_cell_table(census, amp_fit):
    """r5 item 1: a cell with >= F4_CELL_MIN_PAIRS kept shell pairs carries its MEASURED (profiled) amplitude; any
    other cell carries its planted CONN_PROB value, tagged. The pooled value the fit gives it is never exported."""
    planted = cell_amplitude()
    out = {}
    for c in range(N_CELL):
        pairs = int(census["cell_shell_pairs"][c])
        if census["amplitude_measured"][c]:
            out[c] = {"value": float(amp_fit[c]), "source": "measured", "shell_pairs": pairs}
        else:
            out[c] = {
                "value": float(planted[c]),
                "source": "assumed: CONN_PROB",
                "shell_pairs": pairs,
            }
    return out


def f4_dbar_by_z(pop, pre, post):
    """D22 dbar (the existing `dbar`) plus r7's truncation breakdown: the mean symmetrised degree of L2-L6 somata in
    the central z third against the outer thirds, and by distance to the nearest z face (three equal bins). If the
    central value is higher, the record labels dbar a LOWER BOUND (the 167.6 um slab cuts partners off)."""
    out = dict(dbar(pop.layer, pre, post))
    lay = pop.layer
    ok = (lay[pre] >= 1) & (lay[pre] <= 5) & (lay[post] >= 1) & (lay[post] <= 5) & (pre != post)
    e = np.unique(np.sort(np.stack([pre[ok], post[ok]], 1), axis=1), axis=0)
    deg = np.bincount(e.ravel(), minlength=len(lay)).astype(np.float64)
    nodes = (lay >= 1) & (lay <= 5)
    z = pop.xyz[:, 2]
    lo, hi = float(z.min()), float(z.max())
    t = (z - lo) / (hi - lo)
    central = nodes & (t >= 1 / 3) & (t <= 2 / 3)
    outer = nodes & ~central
    face = np.minimum(z - lo, hi - z)
    edges_um = np.linspace(0.0, (hi - lo) / 2.0, 4)
    fb = np.minimum(np.searchsorted(edges_um, face, side="right") - 1, 2)
    out["degree_central_third"] = float(deg[central].mean())
    out["degree_outer_thirds"] = float(deg[outer].mean())
    out["degree_by_face_distance"] = [
        {
            "from_um": float(edges_um[b]),
            "to_um": float(edges_um[b + 1]),
            "n": int((nodes & (fb == b)).sum()),
            "mean_degree": float(deg[nodes & (fb == b)].mean()),
        }
        for b in range(3)
    ]
    out["n_central_third"] = int(central.sum())
    out["n_outer_thirds"] = int(outer.sum())
    # r8 (A): unconditional. Every soma loses partners beyond about +/-84 um in z and the directed density
    # (reconstruction completeness) pushes the same way; the z breakdown is the SIZE of the gradient, not the test.
    out["lower_bound"] = True
    out["label"] = (
        "LOWER BOUND: the 167.6 um slab cuts partners off every soma and reconstruction is incomplete; "
        f"central-third degree {out['degree_central_third']:.3f} (n {out['n_central_third']}) vs outer thirds "
        f"{out['degree_outer_thirds']:.3f} (n {out['n_outer_thirds']})"
    )
    out["somata"] = (
        "neurons only (H01 c3 types: pyramidal, interneuron, spiny stellate, atypical spiny)"
    )
    return out


#: r8 (A): the c3 graph's node types that are neurons (pyramidal 7, interneuron 4, spiny stellate 8, atypical
#: spiny 3); any other code (glia, vessel, unknown) fails closed, so density and dbar are neuron quantities by check
F4_NEURON_TYPES = frozenset({3, 4, 7, 8})


def f4_check_types(types):
    bad = sorted(set(np.unique(np.asarray(types)).tolist()) - F4_NEURON_TYPES)
    if bad:
        raise t3.ArtifactRefused(
            f"non-neuron or unknown type codes {bad}: density and dbar would not be neuronal"
        )


def f4_load_pop(path, pin=None):
    """The pinned artifact as an F4 population: sha verified, neuron types checked. Positions, layer, sign and
    type only; this never touches pre_idx / post_idx."""
    z, _ = t3._verified(path, pin)
    f4_check_types(z["type"])
    return make_pop_f4(t3.xyz_um(z["xyz_nm"]), z["layer"], z["sign"])


#: where the ONE F4 H01 record is committed; read_h01_f4 refuses while it exists (single use, D r11)
F4_H01_RECORD = t3.REPO / "specs/022-unified-brain-arc/evidence/g4-partb-f4/RECORD-f4-h01.json"


def read_h01_f4(path, planted_record, pin=None):
    """THE F4 H01 read driver (design 8; A's low on r10+1): ONE verified load gives the population, the edges and
    the sha together, so the sha the read writes is the sha of the file whose pre / post it scored. Run only on
    the coordinator's go after A+B read the planted record (seeds 10350-10357, single use)."""
    if F4_H01_RECORD.exists():
        raise ExposureRefused(
            f"10350-10357 are single use: an F4 H01 record already exists at {F4_H01_RECORD}"
        )
    z, sha = t3._verified(path, pin)
    f4_check_types(z["type"])
    pop = make_pop_f4(t3.xyz_um(z["xyz_nm"]), z["layer"], z["sign"])
    edges = (np.asarray(z["pre_idx"], dtype=np.int64), np.asarray(z["post_idx"], dtype=np.int64))
    out = _score_f4(pop, edges, planted_record, edges_source="h01", artifact_sha256=sha)
    # D (r12 low): the read is spent the moment it returns, so the driver writes its own record (exclusive create)
    # before handing the result back; committing that file is the next step and nothing comes between
    # C (r13): serialize fully first, write a temp file, then link it into place (atomic, refuses an existing
    # record); a failed or killed write leaves no record, so the read is not spent and nothing half-written stands
    text = json.dumps(out, indent=1, sort_keys=True, default=float)
    F4_H01_RECORD.parent.mkdir(parents=True, exist_ok=True)
    tmp = F4_H01_RECORD.with_name(F4_H01_RECORD.name + f".tmp{os.getpid()}")
    try:
        with open(tmp, "x", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, F4_H01_RECORD)
    finally:
        tmp.unlink(missing_ok=True)
    return out


F4_DELAY_UM_PER_STEP = (300.0, 600.0, 900.0)  # r7/r8: T2's sensitivity values


F4_PART_MIN_SHARE = (
    0.01  # r14 (A, pre-data): a kernel part is judged only if it carries >= 1 % of the kernel
)


def f4_part_shares(pop, census, sigma_um, lambda_um, rho):
    """r14 (A, pre-data): each kernel part's share of the kernel's expected links over the scored domain (kept
    shell pairs per lateral bin x the part), the same weights as f4_delay_histogram."""
    d = f4_lat_centres(pop)
    pairs = np.asarray(census["shell_by_bin"], dtype=np.float64) - np.asarray(
        census["excluded_by_bin"], dtype=np.float64
    )
    g = float((pairs * np.exp(-(d**2) / (2.0 * sigma_um**2))).sum())
    e = float((pairs * rho * np.exp(-d / lambda_um)).sum())
    return {"gauss": g / (g + e), "exp": e / (g + e)}


def f4_degenerate_parts(pop, census, sigma_um, lambda_um, rho):
    """r14 (A, pre-data): DEGENERATE iff a JUDGED part's width exceeds D_MAX / 3 or (r16, B) is under one lateral
    bin; a part carrying < 1 % of the kernel is "not identified" and never judged (the empty exponential of a
    Gaussian-only world)."""
    shares = f4_part_shares(pop, census, sigma_um, lambda_um, rho)
    width = {"gauss": sigma_um, "exp": lambda_um}
    judged = [k for k, v in shares.items() if v >= F4_PART_MIN_SHARE]
    return {
        # r16 (B, pre-data): a judged part narrower than one lateral bin is not measured apart from its weight
        "degenerate": any(width[k] > pop.d_max / 3.0 or width[k] < F4_LAT_BIN_UM for k in judged),
        "part_shares": shares,
        "parts_judged": judged,
        "parts_not_identified": [k for k in shares if k not in judged],
        "part_min_share": F4_PART_MIN_SHARE,
    }


def f4_export_weights(parts, rho):
    """r15 (B, pre-data): the exported kernel drops a part that is not identified (weight 0); the fitted rho stays
    a report-only field. a = 0 (Gaussian part not identified) is for the consumer to refuse (T4's N gate)."""
    return (
        1.0 if "gauss" in parts["parts_judged"] else 0.0,
        float(rho) if "exp" in parts["parts_judged"] else 0.0,
    )


# ---- section 31 (POST-DATA): two planted worlds at the H01 fit. Never part of the H01 verdict. ----------------
F4_FIT_TWO = {
    "form": "mix",
    "width": 21.219,
    "lambda": 54.104,
    "rho": 2.832,
}  # the H01 record's fit
F4_FIT_EXP = {
    "form": "exp",
    "lambda": 50.2,
}  # H01's lone-exponential fit (mean of its 40 fold fits)
F4_FIT_SEEDS = (tuple(range(261118, 261130)), tuple(range(261130, 261138)))  # worlds 1 and 2
F4_FIT_N = (12, 8)
F4_FIT_TOL = 0.10
F4_FIT_T90 = 1.796  # t(0.95, 11): the 90 % interval of a mean over 12 worlds
F4_FIT_AT_UM = (20.0, 50.0, 100.0, 200.0)
F4_FIT_GAP_MAX = 32.0  # nats: a tenth of H01's smallest mixture gain (322.07)


def f4_fit_plan():
    if F4_FIT_SEEDS is None:
        raise ExposureRefused("section 31's seeds are not claimed: no world is drawn")
    if tuple(len(s) for s in F4_FIT_SEEDS) != F4_FIT_N:
        raise ExposureRefused(f"section 31 needs {F4_FIT_N} seeds")
    return (
        PlanRow("W1_two_parts", F4_FIT_TWO, tuple(F4_FIT_SEEDS[0]), "recover_mean10"),
        PlanRow("W2_exp_only", F4_FIT_EXP, tuple(F4_FIT_SEEDS[1]), "no_mixture_gain"),
    )


def f4_fit_errors(pop, census, unit, truth=F4_FIT_TWO):
    """Relative errors of one world's full-data fit: sigma, lambda, rho and the EXPORTED curve (1 at d = 0)."""
    s, lam, rho = (math.exp(x) for x in unit["th_all"])
    a, c = f4_export_weights(f4_degenerate_parts(pop, census, s, lam, rho), rho)
    d = np.array((0.0, *F4_FIT_AT_UM))
    got = a * np.exp(-(d**2) / (2.0 * s**2)) + c * np.exp(-d / lam)
    want = f4_truth_lat(truth, d)
    curve = (got / got[0]) / (want / want[0]) - 1.0
    out = {
        "sigma": s / truth["width"] - 1.0,
        "lambda": lam / truth["lambda"] - 1.0,
        "rho": rho / truth["rho"] - 1.0,
    }
    return out | {f"curve_{x:g}um": float(e) for x, e in zip(d[1:], curve[1:], strict=True)}


def f4_lit_gap(u, single):
    """`form_gap` without the cells that had no training edge (section 31)."""
    return form_gap(u, single) - (u["forms_unlit"]["mix"] - u["forms_unlit"][single])


def read_f4_fit_worlds(two, exp, bands, pop, census):
    """Section 31's two readings, recomputed from the units."""
    out = {"two_part": "INCONCLUSIVE", "exp_only": "INCONCLUSIVE"}
    if len(two) == F4_FIT_N[0] and all(u["converged"] for u in two):
        errs = [f4_fit_errors(pop, census, u) for u in two]
        ci = {}
        for k in errs[0]:
            v = np.array([e[k] for e in errs])
            half = F4_FIT_T90 * v.std(ddof=1) / math.sqrt(len(v))
            ci[k] = [float(v.mean() - half), float(v.mean() + half)]
        ahead = all(
            g(u, fm) > 0 for u in two for g in (form_gap, f4_lit_gap) for fm in ("gauss", "exp")
        )
        sd = {k: float(np.std([e[k] for e in errs], ddof=1)) for k in errs[0]}
        passed = read_partb_f4(states(two, bands, contrasts=F4_CONTRASTS)) == "PASS"
        out |= {"errors": errs, "single_fit_sd": sd, "interval90": ci}
        out |= {"mixture_ahead": ahead, "kernel_pass": passed}
        outside = any(lo > F4_FIT_TOL or hi < -F4_FIT_TOL for lo, hi in ci.values())
        if outside or not (ahead and passed):
            out["two_part"] = "NOT_RECOVERED"
        elif all(-F4_FIT_TOL <= lo and hi <= F4_FIT_TOL for lo, hi in ci.values()):
            out["two_part"] = "RECOVERED"
    if len(exp) == F4_FIT_N[1] and all(u["converged"] for u in exp):
        gap = [form_gap(u, "exp") for u in exp]
        lit = [f4_lit_gap(u, "exp") for u in exp]
        out |= {"exp_only_gap": gap, "exp_only_gap_lit": lit}
        if any(g >= F4_FIT_GAP_MAX for g in lit):  # first: the other cells can hide a gain
            out["exp_only"] = "MIXTURE_GAINS"
        elif all(g < F4_FIT_GAP_MAX for g in gap):
            out["exp_only"] = "NO_MIXTURE_GAIN"
    return out


def f4_fit_record(units, planted_record, pop):
    """Section 31's record from {row name: units}: the plan's seeds in order, one clean commit, nothing else."""
    plan = f4_fit_plan()
    if set(units) != {r.name for r in plan}:
        raise ExposureRefused("the units are not section 31's two worlds")
    for r in plan:
        if [u.get("seed") for u in units[r.name]] != list(r.seeds):
            raise ExposureRefused(f"{r.name}: its units are not the plan's seeds")
    every = [u for r in plan for u in units[r.name]]
    heads = {u.get("git_head") for u in every}
    if len(heads) != 1 or not all(heads):
        raise ExposureRefused(f"the units come from different commits: {heads}")
    if any(u.get("git_dirty") is not False for u in every):
        raise ExposureRefused("a unit was drawn on a dirty tree")
    bands = validate_planted_f4(planted_record, pop)
    return {
        "scope": "POST-DATA (design 1217 section 31): never part of the H01 verdict",
        "plan": plan_dicts(plan),
        "git_head": heads.pop(),
        "population_sha256": fingerprint(pop),
        "n_edges_target": t3.N_EDGES,
        "bands": bands,
        "units": units,
        "reading": read_f4_fit_worlds(
            *(units[r.name] for r in plan), bands, pop, planted_record["shell_census"]
        ),
    }


def f4_delay_histogram(pop, census, sigma_um, lambda_um, rho, max_steps=4, a=1.0):
    """r8 (A): share of expected links at each delay, floor (THE rule, grown_cascade.delay_of) at 300 / 600 / 900
    um/step and the ceiling variant at 600. Links weighted by kept shell pairs per lateral bin times the measured
    kernel (link distance = lateral, the declared tangential law). Positions + the kernel only."""
    d = f4_lat_centres(pop)
    pairs = np.asarray(census["shell_by_bin"], dtype=np.float64) - np.asarray(
        census["excluded_by_bin"], dtype=np.float64
    )
    w = pairs * (a * np.exp(-(d**2) / (2.0 * sigma_um**2)) + rho * np.exp(-d / lambda_um))
    w = w / w.sum()
    out = {}
    for ups, rule in [(u, "floor") for u in F4_DELAY_UM_PER_STEP] + [(600.0, "ceil")]:
        steps = np.floor(d / ups) if rule == "floor" else np.ceil(d / ups)
        steps = np.minimum(steps, max_steps).astype(np.int64)
        h = np.bincount(steps, weights=w, minlength=max_steps + 1)
        out[f"{int(ups)}_{rule}"] = {"share_by_delay": h.tolist(), "delay0_share": float(h[0])}
    return out


def _f4_density_or_refusal(pop):
    """The density is its own claim: a population with no full-depth strip records the refusal, never a number,
    and the lateral kernel record stands without it."""
    try:
        return f4_density_full_depth(pop)
    except ValueError as e:
        return {"pooled_per_mm2": None, "refused": str(e)}


def score_h01_f4(pop, edges, planted_record, seeds=SEEDS, *, edges_source):
    """Public F4 scorer for PLANTED edges only (fixtures). The H01 read goes through read_h01_f4 alone, so H01
    edges are always tied to the file they came from (D, r11)."""
    if edges_source == "h01":
        raise ExposureRefused("an H01 read goes through read_h01_f4 only (one verified load)")
    return _score_f4(pop, edges, planted_record, seeds, edges_source=edges_source)


def _score_f4(pop, edges, planted_record, seeds=SEEDS, *, edges_source, artifact_sha256=None):
    """F4's ONE edge read (design 8). Refuses (ExposureRefused) unless the planted record validates and the seeds are
    the registered 10350-10357. Returns {"reading", "states", "units", "record"}; "record" is built on PASS only and
    is NOT usable by T2 (usable_by_t2 False) until every F4_OPEN item is closed."""
    if getattr(pop, "kind", None) != "f4":
        raise ExposureRefused("score_h01_f4 reads an F4 population only")
    if tuple(seeds) != SEEDS:
        raise ExposureRefused("H01's edges are read on the registered confirmatory seeds only")
    # r10 (B): the record names the edges it read, so a planted-edges record never reads as the H01 read
    if edges_source != "h01" and not (
        isinstance(edges_source, str)
        and edges_source.startswith("planted: ")
        and edges_source[9:].strip()
    ):
        raise ExposureRefused("edges_source must be 'h01' or 'planted: <what>'")
    bands = validate_planted_f4(planted_record, pop)
    # r10 (B): "h01" is never a bare word: the read names the artifact it loaded (the sha t3._verified returned),
    # and it must be the pinned one
    if edges_source == "h01" and artifact_sha256 != t3.pinned_artifact()[0]:
        raise ExposureRefused(
            f"an H01 read needs the pinned artifact_sha256 of the file it loaded, got {artifact_sha256!r}"
        )
    edges = (np.asarray(edges[0]), np.asarray(edges[1]))
    eh = hashlib.sha256()
    for a in edges:
        eh.update(np.ascontiguousarray(a, dtype=np.int64).tobytes())
    d = f4_lat_centres(pop)
    units, agg = [], None
    # D22 dbar is taken once the planted record validates, WHATEVER the lateral verdict (r7 item 1: Part E needs
    # it either way and it does not depend on the kernel), with its truncation breakdown by soma z
    dbar_rec = f4_dbar_by_z(pop, edges[0].astype(np.int64), edges[1].astype(np.int64))
    for s in seeds:
        h = f4_build_hists(pop, s, truth=None, edges=edges)
        if (
            agg is None
        ):  # the all-pairs aggregate: fold partitions of one seed sum to every kept pair
            agg = (h.n_fold.sum((0, 1)), h.k_fold.sum((0, 1)))
        try:
            u = f4_score_unit(h, d)
            u["converged"] = True
        except F4NotConverged as e:
            u = {"converged": False, "why": str(e)}
        u["seed"] = int(s)
        u["edges_kept"] = int(h.k_fold.sum())
        del h
        units.append(u)
    out = {"units": units, "states": None, "record": None, "dbar": dbar_rec}
    if not all(u["converged"] for u in units):
        out["reading"] = "REFUSED_NO_CONVERGENCE"
        out["seeds_unconverged"] = [u["seed"] for u in units if not u["converged"]]
        return out
    st = states(units, bands, contrasts=F4_CONTRASTS)
    verdict = read_partb_f4(st)
    out["states"], out["reading"] = st, verdict
    if verdict != "PASS":
        return out
    n, k = agg
    try:
        th = f4_fit(d, n, k, SCORED_KIND)
        amp, rad, _ = f4_profile(
            n.astype(np.float64), k.astype(np.float64), shape(d, th, SCORED_KIND)
        )
    except F4NotConverged as e:
        out["reading"], out["why"] = "REFUSED_NO_CONVERGENCE", f"all-pairs fit: {e}"
        return out
    sigma, lam, rho = (math.exp(float(x)) for x in th)
    census = f4_shell_census(pop)
    parts = f4_degenerate_parts(pop, census, sigma, lam, rho)
    out["record"] = {
        "source": "part_b_lateral",
        "frame": "f4_laminar_lateral",  # Part E (PR 128) accepts part_b_lateral only with this frame
        "claim": F4_CLAIM + f", within a {F4_SHELL_UM:g} um laminar shell",
        "frame_note": (
            "F4 is built from the same circles as the band labels: its agreement with the labels is by "
            "construction, and its agreement with true lamination is untested"
        ),
        "exposure_note": (
            "a re-analysis of an exposed dataset (T3 fit H01's edges in 3-D) under a new frame; "
            "not independent confirmation"
        )
        if edges_source == "h01"
        else "PLANTED FIXTURE: edges are not H01's; never a reading of H01",
        "planted": edges_source != "h01",
        "edges_source": edges_source,
        "artifact_sha256": artifact_sha256 if edges_source == "h01" else None,
        # D (r11): commit + harness hashes on an H01 read, as T3's record carries (A8 ledger)
        "provenance": provenance() if edges_source == "h01" else None,
        "edges_sha256": eh.hexdigest(),
        "reading": verdict,
        "form": SCORED_KIND,
        "form_selected": select_form(units, bands),
        # r15 (B, pre-data): a part that is not identified is exported with weight 0; rho_fitted is report-only
        "a": f4_export_weights(parts, rho)[0],
        "c": f4_export_weights(parts, rho)[1],
        "rho_fitted": rho,
        "sigma_um": sigma,
        "lambda_um": lam,
        "theta": [float(x) for x in th],
        # r14 (A, pre-data): judged per part, only parts carrying >= 1 % of the kernel
        **parts,
        "form_note": (
            "on 3 of the 7 Gaussian-only planted worlds form selection picked the two-part form, so a two-part "
            "form here is not evidence for a second part, nor for agreement with T3; and on 26 of 280 "
            "Gaussian-world fits the exponential part carried 1-3.5 % of the kernel and so was judged, so a "
            "judged exponential part is no evidence of one either"
        ),
        "degenerate_bar_um": pop.d_max / 3.0,
        "radial_factor": {"values_rmax1": [float(x) for x in rad], "bin_um": F4_RAD_BIN_UM},
        "cell_amplitudes": f4_cell_table(census, amp),
        "cell_min_pairs": F4_CELL_MIN_PAIRS,
        "shell_pairs_kept": census["shell_pairs_kept"],
        "excluded_share_by_lat_bin": f4_excluded_share(census),
        "depth_scope": (
            f"the kernel is measured within {F4_SHELL_UM:g} um of depth only; if T2 wires units farther "
            "apart in depth, T2's record says the kernel is extrapolated there, or T2 restricts its claim "
            "to the shell"
        ),
        "d_max_um": pop.d_max,
        "bin_edges": {
            "radial_um": [F4_RAD_BIN_UM * b for b in range(F4_NR + 1)],
            "lateral_um": {"step": F4_LAT_BIN_UM, "to": pop.d_max},
        },
        "um_per_step": F4_UM_PER_STEP,
        "um_per_step_source": F4_UM_PER_STEP_SOURCE,
        # r8 (A): the measured full-depth density goes in the record WITH its plateau SD; the assumed
        # constant (placement.DENSITY_ASSUMED_PER_MM2) is not changed by this read
        "density": _f4_density_or_refusal(pop),
        "density_source": "measured: F4 full-depth strip rule (design 16/17); record only, constant unchanged",
        "density_scope": "neurons in the c3 graph only (types 3, 4, 7, 8); a LOWER BOUND for detection, as dbar",
        # r8 (A): pre-written delay histogram; T2's verdict sentence states the delay-0 share at its chosen value
        # r16 (A): fed the EXPORTED weights (a, c), the kernel T2 is served
        "delay_histogram": f4_delay_histogram(
            pop,
            census,
            sigma,
            lam,
            f4_export_weights(parts, rho)[1],
            a=f4_export_weights(parts, rho)[0],
        ),
        "population_sha256": fingerprint(pop),
        "confirmatory_seeds": list(seeds),
        # D22 (amendment 2026-10-04): dbar = 2E/N of the symmetrised simple graph on L2-L6, with N, E and the
        # reciprocal pairs; an aggregate H01 edge read, so taken here, after the planted stage validates (r6)
        "dbar": dbar_rec,
        "dbar_disclosure": "observed directed density about 3.46e-4, far below biological short-range connection "
        "probability; dbar inherits it (reconstruction completeness not separated)",
        "usable_by_t2": False,
        "why": list(F4_OPEN),
    }
    return out


# ---- the planted stage and the gate ------------------------------------------------------------
_BUILD = threading.Lock()


def _build(*a, **k):
    """One histogram build at a time: its chunk working set is the transient peak, and a unit holds its
    finished set (~0.83 GB at nb 4000) for the whole scoring that follows (amendment 2026-10-08)."""
    with _BUILD:
        return build_hists(*a, **k)


def _fan(fn, items, workers):
    """Units are independent (own seed streams, read-only population): `workers` threads, results in input
    order, so a threaded run equals the serial one byte for byte. Peak RAM ~ workers x one set + one build."""
    if workers < 1:
        raise ValueError("workers must be at least 1")
    if workers == 1:
        return [fn(x) for x in items]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(fn, items))


def _unit(pop, seed, n_all, truth, n_edges):
    h, _ = _build(pop, seed, n_all=n_all, truth=truth, n_edges=n_edges)
    u = score_unit(pop, h)
    if truth.get("pathway"):
        u["pathway_check"] = pathway_check(pop, h, truth, u)
    u["seed"] = int(seed)
    u["edges_drawn"] = int(h.k_fold.sum())
    return u


def pathway_check(pop, h, truth, unit):
    """B1: P's fitted per-pathway widths against the planted ones, by the estimator that decides and is exported
    (the mixture, SCORED_KIND; amendment (f) F2): the global shape and the per-cell offsets are fitted on ALL
    pairs with the penalty this seed's nested folds chose most often. A width is sigma x exp(delta)."""
    d = (np.arange(pop.nb) + 0.5) * BIN
    n, k = h.n_fold.sum((0, 1)), h.k_fold.sum((0, 1))
    th = fit_global(d, n, k, SCORED_KIND)
    pens = unit["pen"]
    delta = fit_delta(d, n, k, th, SCORED_KIND, max(set(pens), key=pens.count))
    cells, planted = pathway_expected(truth, pop)
    return {
        "cells": cells,
        "planted": planted,
        "fitted": [float(math.exp(th[0]) * math.exp(delta[c])) for c in cells],
    }


def pathway_expected(truth, pop):
    """The authorised truth on this population: the planted pathway cells and their widths, derived from the
    registered truth and the positions, never read back from a serialised record."""
    scale = pathway_scales(truth, pop)
    cells = [int(c) for c in np.flatnonzero(scale != 1.0)]
    return cells, [float(truth["width"] * scale[c]) for c in cells]


def pathway_recovered(truth, units, pop):
    """Every planted pathway's fitted width within PATHWAY_RECOVERY_TOL of the planted one, on EVERY seed. The
    expected cells and widths are DERIVED from the authorised truth and population (amendment (f) F6): a record
    must carry exactly those two cells with two finite fits; its own `planted` values are never consulted."""
    cells, planted = pathway_expected(truth, pop)
    if len(cells) != 2:
        return False
    for u in units:
        chk = u.get("pathway_check")
        if not chk or chk.get("cells") != cells or len(chk.get("fitted", ())) != 2:
            return False
        if not all(isinstance(f, (int, float)) and math.isfinite(f) for f in chk["fitted"]):
            return False
        if any(
            abs(f - p) > PATHWAY_RECOVERY_TOL * p
            for f, p in zip(chk["fitted"], planted, strict=True)
        ):
            return False
    return True


def recovered(truth, units, pop):
    """Amendment 4 (i): on a single-width kernel row the width is recovered within 10% on every seed (the
    fold-mean of the fitted width) and the matching form beats the other single form on held-out LL."""
    form = truth["form"]
    if truth.get("pathway"):
        return pathway_recovered(truth, units, pop)
    if form not in ("gauss", "exp"):
        return True
    col = 0 if form == "gauss" else 1
    other = "exp" if form == "gauss" else "gauss"
    for u in units:
        ths = u["th_forms"][form]
        w = math.fsum(math.exp(th[col]) for th in ths) / len(ths)
        if abs(w - truth["width"]) > 0.10 * truth["width"] or u["forms"][form] <= u["forms"][other]:
            return False
    return True


def no_positive_kernel(st):
    """A5's validation bar: no kernel-over-flat state is +1 under ANY scoring (neuron, interior, every region
    block, the region aggregate)."""
    states_ = [st["neuron"]["G-F"], st["interior"]["G-F"], st["region_aggregate"]["G-F"]]
    return all(x != 1 for x in states_ + [blk["G-F"] for blk in st["region_blocks"]])


def _holds(row, units, bands, pop):
    st = states(units, bands)
    verdict, _ = read_partb(st)
    want = {"red_flat": "RED_PATHWAY_FLAT", "red_pool": "RED_POOL"}[row.expect]
    if row.expect == "red_flat" and not no_positive_kernel(st):
        return False
    return verdict == want and recovered(row.truth, units, pop)


def pooling_sighted(plan, rows, bands, pop):
    """The explicit gate: the planted pathway-width row's neuron-fold P-G state is +1 (P sees pathway widths on
    these positions). Not part of `all_rows_hold`: its failure turns every P-G reading into NOT_READ."""
    gate = [r for r in plan if r.expect == "pooling_gate"]
    return bool(gate) and all(
        states(rows[r.name]["units"], bands)["neuron"]["P-G"] == 1
        and recovered(r.truth, rows[r.name]["units"], pop)
        for r in gate
    )


IMPLEMENTATION = (
    "src/snn_data_lake/instruments/h01_partb_tangential.py",
    "src/snn_data_lake/instruments/h01_distance_kernel.py",
    "src/snn_data_lake/instruments/paired_contrast.py",
    "src/snn_data_lake/infra/paired_statistic.py",
)


def _file_sha(rel):
    return hashlib.sha256(
        (t3.REPO / rel).read_bytes().replace(bytes([13, 10]), bytes([10]))
    ).hexdigest()


def identity(kind="tangential"):
    """What a planted record is valid FOR (safety S3): the frozen configuration, the frame's centre, the planted
    amplitudes' fingerprint and the hashes of the instrument's source. A record drawn by other code or settings
    cannot authorise this instrument's H01 read."""
    return {
        "config": {
            "penalties": list(PENALTIES),
            "deltas": [float(x) for x in DELTAS],
            "pseudo": PSEUDO,
            "bin_um": BIN,
            "folds": K,
            "blocks": NB_REG,
            "frame_window": FRAME_WINDOW,
            "frame_violation_max": FRAME_VIOLATION_MAX,
            "pathway_recovery_tol": PATHWAY_RECOVERY_TOL,
            "t_bar": t3.T_BAR,
            "centre_um": list(t3.region_centre()),
            "amplitude_sha256": hashlib.sha256(cell_amplitude().tobytes()).hexdigest(),
        },
        "impl_sha256": {f: _file_sha(f) for f in IMPLEMENTATION},
    } | ({} if kind == "tangential" else {"frame": kind})  # the tangential identity is unchanged


def _refuse_drift(start, kind="tangential"):
    """The identity captured BEFORE the draws must still be the identity AFTER them: results drawn under one
    source or configuration are never stamped with, or accepted under, another (amendment (f) F8)."""
    if identity(kind) != start:
        raise ExposureRefused(
            "the instrument's source or configuration changed during the campaign"
        )


def plan_dicts(plan):
    return [r._asdict() | {"truth": dict(r.truth)} for r in plan]


def _plan_json(plan_like):
    """Names, truths, seeds, expectations and ORDER, normalised through JSON (tuples read back as lists)."""
    return json.loads(json.dumps(plan_like))


def run_planted(pop, plan=None, n_edges=t3.N_EDGES, log=None, workers=1):
    """Positions + layer/sign only. Calibration -> bands (locked by hash) -> every other row. The plan and
    identity follow the population's frame (F3's rows on 10900-10947 carry F3's identity)."""
    plan = plan_for(pop.kind) if plan is None else plan
    start = identity(pop.kind)  # before any draw
    n_all = _all_pairs_n(pop)
    rows, bands = {}, None
    for row in plan:
        units = _fan(lambda s, t=row.truth: _unit(pop, s, n_all, t, n_edges), row.seeds, workers)
        rows[row.name] = {"units": units}
        if row.expect is None:
            bands = calibrate_bands(units)
        elif row.expect == "pooling_gate":
            rows[row.name]["sighted"] = pooling_sighted((row,), rows, bands, pop)
        else:
            rows[row.name]["reading"] = read_partb(states(units, bands))[0]
            rows[row.name]["holds"] = _holds(row, units, bands, pop)
        if log:
            log(row.name, rows[row.name].get("reading"))
    _refuse_drift(start, pop.kind)
    return {
        "plan": plan_dicts(plan),
        "population_sha256": fingerprint(pop),
        "n_edges_target": n_edges,
        "identity": start,
        "bands": bands,
        "bands_sha256": hashlib.sha256(json.dumps(bands, sort_keys=True).encode()).hexdigest(),
        "rows": rows,
        "all_rows_hold": all(r.get("holds", True) for r in rows.values()),
        "pooling_sighted": pooling_sighted(plan, rows, bands, pop),
    }


def validate_planted(record, pop, plan=None, n_edges=t3.N_EDGES):
    """Recomputed from the record, never a stored verdict (T3's 2.15 rule): plan, population, seeds, bands and
    every row's reading. An honest-record gate, not an anti-forgery one."""
    plan = plan_for(pop.kind) if plan is None else plan
    if not record:
        raise ExposureRefused("no planted record: H01's edges are not read")
    if (
        record.get("population_sha256") != fingerprint(pop)
        or record.get("n_edges_target") != n_edges
    ):
        raise ExposureRefused("the planted record was drawn on a different population or density")
    if _plan_json(record.get("identity")) != _plan_json(identity(pop.kind)):
        raise ExposureRefused(
            "the planted record was drawn by other code or settings (identity differs)"
        )
    if _plan_json(record["plan"]) != _plan_json(plan_dicts(plan)) or set(record["rows"]) != {
        r.name for r in plan
    }:
        raise ExposureRefused("the planted record's plan differs from the authorized plan")
    for r in plan:
        if [int(u["seed"]) for u in record["rows"][r.name]["units"]] != list(r.seeds):
            raise ExposureRefused(f"row {r.name}: its units are not the plan's seeds")
    bands = calibrate_bands(record["rows"][plan[0].name]["units"])
    if bands != record["bands"]:
        raise ExposureRefused("the planted bands do not recompute from the calibration units")
    for r in plan[1:]:
        if r.expect != "pooling_gate" and not _holds(
            r, record["rows"][r.name]["units"], bands, pop
        ):
            raise ExposureRefused(f"planted row {r.name} does not hold on recomputation")
    return bands


def _score_seed(pop, edges, s, keep_first):
    h, _ = _build(pop, s, edges=edges)
    first = (h.n_fold.sum((0, 1)), h.k_fold.sum((0, 1))) if keep_first else None  # aggregates only
    u = score_unit(pop, h)
    u["seed"] = int(s)
    del h, _  # free this seed's histogram set when its scoring ends (amendment (f) F10)
    return u, first


def _score_seeds(pop, edges, seeds, workers=1):
    """Each registered seed's units and the first seed's pooled aggregates (n, k) only."""
    pairs = _fan(lambda i: _score_seed(pop, edges, seeds[i], i == 0), range(len(seeds)), workers)
    return [u for u, _ in pairs], pairs[0][1]


def score_h01(
    path, planted_record, seeds=SEEDS, pin=None, t3_ref=None, workers=1, kind="tangential"
):
    """The only edge read. Refuses unless the planted record validates (and the seeds are the registered 8).
    kind="euclid" is F3 (no frame, so no frame check; its planted record must carry F3's identity)."""
    verify_t3_ref(t3_ref)
    z, sha = t3._verified(path, pin)
    pop = make_pop(t3.xyz_um(z["xyz_nm"]), z["layer"], z["sign"], kind)
    if tuple(seeds) != SEEDS:
        raise ExposureRefused("H01's edges are read on the registered confirmatory seeds only")
    bands = validate_planted(planted_record, pop)
    if kind == "tangential" and (
        frame_violation(pop.layer, pop.fr[0])[0] > FRAME_VIOLATION_MAX
        or frame_order_refused(pop.layer, pop.fr[0])
    ):
        return {"reading": "REFUSED_FRAME", "artifact_sha256": sha}
    start = identity(kind)
    edges = (np.asarray(z["pre_idx"]), np.asarray(z["post_idx"]))
    units, first = _score_seeds(pop, edges, seeds, workers)
    _refuse_drift(start, kind)
    st = states(units, bands)
    sighted = pooling_sighted(plan_for(kind), planted_record["rows"], bands, pop)
    verdict, keep = read_partb(st, pooling_sighted=sighted)
    out = {
        "reading": verdict,
        "keep": keep,
        "pooling_sighted": sighted,
        "states": st,
        "units": units,
        "artifact_sha256": sha,
    }
    if verdict in ("PASS", "RED_POOL"):
        out["record"] = build_record(pop, first, units, verdict, keep, edges, sha, t3_ref, bands)
    return out


def select_form(units, bands):
    """The form the tangential held-out scores prefer, DISCLOSED in the record (`form_selected`; the record exports
    SCORED_KIND, the form its verdict was earned by -- amendment (f) F1). T3's A2 shape on the Part B forms: the better
    single kernel by summed held-out LL (tie order: Gaussian), upgraded to the mixture iff the mixture's advantage
    over that single form is a MET paired contrast over the 8 seeds above the band calibrated on that same contrast (`form_gap_gauss` / `form_gap_exp`)."""
    ll = {f: math.fsum(u["forms"][f] for u in units) for f in KINDS}
    single = "gauss" if ll["gauss"] >= ll["exp"] else "exp"
    gaps = [form_gap(u, single) for u in units]
    return "mix" if _state(gaps, bands[f"form_gap_{single}"]) == 1 else single


def export_params(kind, th):
    """(a, c, sigma_um, lambda_um) of the exported kernel: an unused component carries weight 0 (a Gaussian-only
    kernel c = 0 with lambda_um a placeholder = sigma; an exponential-only kernel a = 0 with sigma_um = 1)."""
    sigma, lam, rho = (math.exp(float(x)) for x in th)
    if kind == "gauss":
        return 1.0, 0.0, sigma, sigma
    if kind == "exp":
        return 0.0, 1.0, 1.0, lam
    return 1.0, rho, sigma, lam


def build_record(pop, h, units, verdict, keep, edges, sha, t3_ref=None, bands=None):
    """The record growth/wiring_prior.py reads (schema agreed with G7). The exported kernel is the SCORED form
    (SCORED_KIND: the G / P arms that decided the verdict) fitted on ALL pairs and edges; the tangentially selected
    form (select_form) and its disagreement with T3's K are recorded, not delivered. Per-cell amplitudes, per-cell widths if pooled, beta = 0 until B2."""
    d = (np.arange(pop.nb) + 0.5) * BIN
    n, k = h if isinstance(h, tuple) else (h.n_fold.sum((0, 1)), h.k_fold.sum((0, 1)))
    kind, selected = (
        SCORED_KIND,
        select_form(units, bands),
    )  # the verdict was earned by the scored form
    th = fit_global(d, n, k, kind)
    a_w, c_w, sigma, lam = export_params(kind, th)
    live = np.flatnonzero(n.sum(1) > 0)
    t3_k = (t3_ref or {}).get("K")
    pens = [p for u in units for p in u["pen"]]
    pen = max(set(pens), key=pens.count)
    delta = fit_delta(d, n, k, th, kind, pen) if keep == "pooled" else np.zeros(N_CELL)
    # N1: amplitudes are profiled AFTER the final offsets, so they belong to the widths the record delivers
    amp, _ = _profile(n, k, shape(d[None, :] * np.exp(-delta)[:, None], th, kind))
    rec = {
        "source": "part_b",
        "frame": "tangential" if pop.kind == "tangential" else "euclidean, not tangential",
        "reading": verdict,
        "keep": keep,
        "form": kind,
        "form_selected": selected,
        "form_t3": t3_k,
        "form_disagrees_t3": t3_k is not None and t3_k != selected,
        "a": a_w,
        "c": c_w,
        "sigma_um": sigma,
        "lambda_um": lam,
        "pathway_amplitudes": {int(c): float(amp[c]) for c in live},
        "beta": 0.0,
        "beta_fallback": True,
        "dbar": dbar(pop.layer, edges[0], edges[1]),
        "artifact_sha256": sha,
        "t3_record": t3_ref,
    }
    if pop.kind == "tangential":
        rec["density_per_mm2"] = tangential_density(pop)
        rec["frame_violation"] = dict(
            zip(("fraction", "count"), frame_violation(pop.layer, pop.fr[0]))
        )
    else:  # F3 (frame redesign 7 item 7): no sheet area, so no density_per_mm2 a sheet reader could take
        rec["density_per_mm3_lower_bound"] = volume_density(pop)
        rec["chord_margin"] = chord_margin(pop)
        rec["claim_lines"] = list(F3_BIAS)
    if keep == "pooled":
        rec["penalty"] = pen
        rec["pathway_widths"] = {
            int(c): [
                sigma * math.exp(float(delta[c])),
                lam * math.exp(float(delta[c])),
            ]  # (sigma_um, lambda_um)
            for c in live
            if delta[c] != 0
        }
    return rec


def dbar(layer, pre, post):
    """Mean degree 2E/N of the symmetrised simple graph induced on layers L2-L6 (codes 1..5): amendment 2026-10-04."""
    ok = (
        (layer[pre] >= 1)
        & (layer[pre] <= 5)
        & (layer[post] >= 1)
        & (layer[post] <= 5)
        & (pre != post)
    )
    e = {(min(a, b), max(a, b)) for a, b in zip(pre[ok].tolist(), post[ok].tolist())}
    nodes = np.flatnonzero((layer >= 1) & (layer <= 5))
    recip = len({(a, b) for a, b in zip(pre[ok].tolist(), post[ok].tolist())}) - len(e)
    return {
        "N": int(len(nodes)),
        "E": len(e),
        "dbar": 2.0 * len(e) / len(nodes),
        "reciprocal_pairs": recip,
    }


def tangential_density(pop):
    """Somata per mm^2 of sheet, pooled and per band: N / ((r_mean x theta range) x z range), um^2 -> mm^2."""
    r, th, z = pop.fr
    out = {}
    for b in [None, *np.unique(pop.layer).tolist()]:
        m = np.ones(len(r), bool) if b is None else pop.layer == b
        area = float(r[m].mean() * (th[m].max() - th[m].min()) * (z[m].max() - z[m].min())) / 1e6
        out["pooled" if b is None else int(b)] = float(m.sum()) / area
    return out


#: F3's claim lines (frame redesign 7 item 7 + A+B's fold of 2026-12-05 20:26Z), written into every F3 record
F3_BIAS = (
    "Euclidean, not tangential: radial offsets enter the distance, so the short-range kernel is flattened up to "
    "roughly the radial gap between the two bands.",
    "Pathway (cell-to-cell) contrasts are attenuated by band-label noise at about the 9 % level (the fitted depth "
    "model's own noise floor, 0.094), so they are LOWER BOUNDS on the true contrast.",
    "Euclidean distance is not smaller than tangential except by the chord-vs-arc shortfall 1 - sin(t/2)/(t/2), "
    "t = arc / radius, which grows with distance and with smaller radius; the record lists it per distance bin at "
    "the smallest band median radius (`chord_margin`), so the kernel length is an UPPER BOUND only up to that "
    "margin. The radius borrows the REFUSED single-centre geometry, as a rough scale only.",
    "Density is per VOLUME and a LOWER BOUND: the convex hull of a curved slab includes non-tissue on the inner "
    "side, so the volume is too large (pooled and per band alike); not per sheet area.",
    "F3 cites no frame validity of any kind.",
    "The 5 % soma bar was unreachable for the whole smooth-frame family on these labels: a finding about the bar, "
    "not a pass for any frame.",
)


def chord_margin(pop):
    """F3's upper-bound margin (A's fold, 21:01Z): the chord-vs-arc shortfall 1 - sin(t/2)/(t/2), t = d / r, per
    distance-bin centre d, at the smallest band median radius r about the refused single centre (rough scale only)."""
    r = frame(pop.xyz)[0]
    r_min = min(float(np.median(r[pop.layer == b])) for b in np.unique(pop.layer))
    half = (np.arange(pop.nb) + 0.5) * BIN / r_min / 2.0
    short = 1.0 - np.sinc(half / np.pi)
    return {
        "r_min_um": r_min,
        "by_bin": [float(x) for x in short],
        "at_largest_bin": float(short[-1]),
    }


def volume_density(pop):
    """Somata per mm^3, pooled and per band: N / the convex-hull volume of those somata, um^3 -> mm^3 (F3). A LOWER
    BOUND: a curved slab's hull includes non-tissue, so the volume is too large."""
    from scipy.spatial import ConvexHull

    out = {}
    for b in [None, *np.unique(pop.layer).tolist()]:
        m = np.ones(len(pop.xyz), bool) if b is None else pop.layer == b
        if m.sum() < 4:
            continue  # no hull
        out["pooled" if b is None else int(b)] = float(m.sum()) / (
            ConvexHull(pop.xyz[m]).volume / 1e9
        )
    return out


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


CRLF, LF = bytes([13, 10]), bytes([10])


T3_RECORD_COMMIT = (
    "cbd8ce14"  # the frozen text's T3 record: g4-wiring-prior.md, Part B amendment item 6
)
T3_RECORD_PATH = "tools/g4_t3_campaign.json"
T3_READ = ("RED_EXP", "PASS_FAVOURS_GAUSSIAN", "PASS_GAUSSIAN_NOT_REFUSED", "PASS_MIXTURE")


def _committed_t3_blob_sha():
    """The LF-normalised sha256 of the T3 record as committed at T3_RECORD_COMMIT (amendment (f) F7)."""
    import subprocess

    try:
        raw = subprocess.check_output(
            ["git", "show", f"{T3_RECORD_COMMIT}:{T3_RECORD_PATH}"],
            cwd=t3.REPO,
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, OSError) as e:
        raise ExposureRefused(
            f"the committed T3 record {T3_RECORD_COMMIT} cannot be read: {e}"
        ) from e
    return hashlib.sha256(raw.replace(CRLF, LF)).hexdigest()


def verify_t3_ref(ref):
    """The reference the H01 read is gated on: the committed blob's hash, a READ verdict and a kernel. Not any
    truthy value (amendment (f) F7)."""
    ok = (
        isinstance(ref, dict)
        and ref.get("blob_sha256") == _committed_t3_blob_sha()
        and ref.get("verdict") in T3_READ
        and ref.get("K") in KINDS
    )
    if not ok:
        raise ExposureRefused(
            "Part B reads only after a READ T3 record with a kernel (A13), named by its committed blob"
        )
    return ref


def check_t3_record(path, pin=None):
    """A13's gate on the T3 record Part B cites: its artifact is the pinned one, its reading is a READ with a
    kernel (not REFUSED, NOT READ, RED-flat), and it carries its git head and harness hashes. Returns the ref the
    record serialises: the committed (LF) blob hash, the verdict, K, the head."""
    raw = Path(path).read_bytes()
    rec = json.loads(raw)
    sha = (pin or t3.pinned_artifact())[0]
    reading = (rec.get("h01") or {}).get("reading") or {}
    if rec.get("artifact_sha256") != sha:
        raise ExposureRefused("the T3 record names a different artifact than the pin")
    if reading.get("verdict") not in T3_READ or reading.get("K") not in ("gauss", "exp", "mix"):
        raise ExposureRefused(
            f"T3 is not a READ with a kernel: {reading.get('verdict')!r} K={reading.get('K')!r}"
        )
    if not rec.get("git_head") or not rec.get("harness_sha256"):
        raise ExposureRefused("the T3 record carries no git head or harness hashes")
    blob = hashlib.sha256(raw.replace(CRLF, LF)).hexdigest()
    if blob != _committed_t3_blob_sha():
        raise ExposureRefused(
            f"the T3 record is not the blob committed at {T3_RECORD_COMMIT} (untracked, edited or another file)"
        )
    return {
        "path": str(path),
        "blob_sha256": blob,
        "commit": T3_RECORD_COMMIT,
        "verdict": reading["verdict"],
        "K": reading["K"],
        "git_head": rec["git_head"],
    }


HARNESS = (
    "src/snn_data_lake/instruments/h01_partb_tangential.py",
    "src/snn_data_lake/instruments/h01_distance_kernel.py",
    "src/snn_data_lake/instruments/paired_contrast.py",
    "src/snn_data_lake/infra/paired_statistic.py",
    "src/snn_data_lake/growth/wiring_prior.py",
    "tests/test_h01_partb_tangential.py",
    "tests/test_wiring_prior.py",
)


def provenance():
    """The commit and the harness files' hashes (LF-normalised) a campaign record must carry (A8's ledger)."""
    import subprocess

    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=t3.REPO, text=True).strip()
    sha = {
        f: hashlib.sha256((t3.REPO / f).read_bytes().replace(CRLF, LF)).hexdigest() for f in HARNESS
    }
    return {"git_head": head, "harness_sha256": sha}


def _synthetic_pop(n=240, seed=0):
    """A few hundred units near the white-matter circle, bands monotone in r: no H01 file."""
    rng = np.random.default_rng(seed)
    cx, cy = t3.region_centre()
    r, th = rng.uniform(1500.0, 1800.0, n), rng.uniform(-1.0, -0.85, n)
    xyz = np.c_[cx + r * np.cos(th), cy + r * np.sin(th), rng.uniform(0.0, 60.0, n)]
    band = np.minimum(((1800.0 - r) / 300.0 * 7).astype(int), 6)
    return make_pop(xyz, band, rng.choice([-1, 1], n))


def _selfcheck():
    """No-argument self-check (run_selfchecks): synthetic, no H01 file, no Brain, no lake, development seeds."""
    pop = _synthetic_pop()
    assert frame_violation(pop.layer, pop.fr[0]) == (0.0, 0), "frame statistic"
    try:
        make_pop(pop.xyz * 1000.0, pop.layer, pop.sign)
        raise AssertionError("the unit trap did not fire")
    except t3.ArtifactRefused:
        pass
    n_all = _all_pairs_n(pop)
    assert int(n_all.sum()) == len(pop.xyz) * (len(pop.xyz) - 1), "pair count"
    truth = {"form": "gauss", "width": 60.0}
    h, _ = build_hists(pop, 10004, n_all=n_all, truth=truth, n_edges=1200)
    h2, _ = build_hists(pop, 10004, n_all=n_all, truth=truth, n_edges=1200)
    assert np.array_equal(h.k_fold, h2.k_fold) and int(h.n_fold.sum()) == int(h.n_block.sum())
    kernel = _unit(pop, 10005, n_all, truth, 1200)["neuron"]["G-F"]
    assert kernel > 100.0, (
        f"a planted Gaussian world must beat its distance-free twin, got {kernel:.1f}"
    )
    ok = {
        "neuron": {"G-F": 1, "P-G": 1},
        "interior": {"G-F": 1, "P-G": 1},
        "region_aggregate": {"G-F": 1, "P-G": 1},
        "region_blocks": [{"G-F": 1, "P-G": 1}] * NB_REG,
    }
    assert read_partb(ok) == ("PASS", "pooled")
    assert read_partb(ok, pooling_sighted=False)[0] == "NOT_READ_POOLING_UNSIGHTED"
    assert read_partb(ok, frame_ok=False)[0] == "REFUSED_FRAME"
    try:
        validate_planted(None, pop)
        raise AssertionError("the exposure gate did not refuse")
    except ExposureRefused:
        pass
    assert leak_free([0, 2, 4], [0, 2, 3, 4], 1, 3) and not leak_free([0, 1], [0, 3], 1, 3)
    print(
        f"self-check OK: frame, trap, histograms, planted kernel +{kernel:.0f} nats over flat, reading, gate"
    )


def main(argv=None):
    import argparse
    import time

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("planted", help="the planted stage (positions, layer, sign only)")
    h = sub.add_parser("h01", help="the H01 edge read; refuses without a valid planted record")
    for q in (p, h):
        q.add_argument("--artifact", required=True)
        q.add_argument(
            "--frame",
            choices=FRAMES,
            default="tangential",
            help="euclid = F3, the labelled fallback",
        )
        q.add_argument("--out", required=True)
        q.add_argument(
            "--workers", type=int, default=1, help="unit threads (peak RAM ~ workers x 0.83 GB)"
        )
    h.add_argument("--planted", required=True)
    h.add_argument("--t3", required=True, help="tools/g4_t3_campaign.json, cited in the record")
    a = ap.parse_args(argv)
    if a.cmd is None:
        _selfcheck()
        return 0
    ins = [a.artifact, *(getattr(a, x) for x in ("planted", "t3") if hasattr(a, x))]
    out_path = t3.safe_output(a.out, ins)  # before ANY computation (safety S1)
    t0 = time.time()
    if a.cmd == "planted":
        out = run_planted(
            load_pop(a.artifact, kind=a.frame),
            log=lambda n, r: print(n, r, flush=True),
            workers=a.workers,
        )
    else:
        out = score_h01(
            a.artifact,
            json.loads(Path(a.planted).read_text(encoding="utf-8")),
            t3_ref=check_t3_record(a.t3),
            workers=a.workers,
            kind=a.frame,
        )
        print("Part B reads:", out["reading"], out.get("keep"))
    out.update(provenance())
    if "record" in out:
        out["record"]["provenance"] = provenance()
    out["wall_s"] = time.time() - t0
    t3.write_exclusive(out_path, json.dumps(_jsonable(out), indent=1, sort_keys=True))
    return 0


# -- F4 density (design draft 1217 section 6 + r1 item 7): the strip estimator along the u = 3 iso-line ----------
F4_DENSITY_U = 3.0  # the mid-depth iso-line the arc coordinate is measured along (section 6)
F4_DENSITY_STEP_UM = (
    1.0  # the pinned x sampling step (and the densified polyline spacing) of the u = 3 line
)
F4_DENSITY_SCAN_UM = (
    5.0  # coarse y scan step that brackets the first u = 3 crossing before bisection
)
F4_DENSITY_DEC5 = (
    2.7e4  # Dec 5's projection, per mm^2 (disclosed beside the measured value, section 6)
)


def _f4_iso_line(xy, u0=F4_DENSITY_U, step=F4_DENSITY_STEP_UM, scan=F4_DENSITY_SCAN_UM):
    """The u = u0 iso-line as a polyline ordered by x: x sampled every `step` um over the slab's x range widened by
    its x-y diagonal (so every nearest-point projection lands on the line), y = the FIRST crossing of u = u0
    scanning up from below the slab (the branch the slab lies on), bracketed on a `scan` grid and bisected to
    1e-4 um; then densified so no segment exceeds `step`. Refused if the branch jumps (a segment > 100 um)."""
    lo, hi = xy.min(0), xy.max(0)
    diag = float(np.linalg.norm(hi - lo))
    xs = np.arange(lo[0] - diag, hi[0] + diag + step / 2, step)
    ys = np.arange(lo[1] - diag, hi[1] + diag + scan / 2, scan)
    pts = []
    for c0 in range(0, len(xs), 256):
        x = xs[c0 : c0 + 256]
        g = np.stack(np.broadcast_arrays(x[:, None], ys[None, :]), -1).reshape(-1, 2)
        below = (f4_depth(g)[0] < u0).reshape(len(x), len(ys))
        has = below.any(1)
        if not has.any():
            continue
        k = below.argmax(1)
        ok = has & (k > 0)
        x, k = x[ok], k[ok]
        a, b = ys[k - 1], ys[k]
        while float((b - a).max()) > 1e-4:
            m = (a + b) / 2
            inside = f4_depth(np.c_[x, m])[0] < u0
            b = np.where(inside, m, b)
            a = np.where(inside, a, m)
        pts.append(np.c_[x, (a + b) / 2])
    if not pts:
        raise ValueError(f"REFUSED_FRAME: no u = {u0} iso-line crosses the slab")
    p = np.concatenate(pts)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    if float(seg.max()) > 100.0:
        raise ValueError(
            f"REFUSED_FRAME: the u = {u0} line jumps {seg.max():.4g} um (branch switch)"
        )
    n = np.maximum(np.ceil(seg / step).astype(int), 1)
    t = np.concatenate([np.arange(m) / m for m in n])
    i = np.repeat(np.arange(len(seg)), n)
    dense = np.vstack([p[i] + t[:, None] * (p[i + 1] - p[i]), p[-1:]])
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))])
    return dense, s, float(seg.max())


def f4_density(pop, strip_um=200.0):
    """Tangential soma density per mm^2 of sheet, pooled and per F4 band (0 = WM .. 6 = L1), by the strip
    estimator (design 1217 section 6, r1 item 7): s = the arc length along the u = 3 iso-line of the F4 depth field
    at each soma's nearest point on that line (the F4 normal projection, to the 1 um line spacing); somata (all
    depths, all z) are counted in consecutive `strip_um` strips of s from the smallest s; area per strip =
    strip_um x z extent. Pooled and per-band values are means over INTERIOR strips only (the first and last strip,
    cut by the slab ends, are reported apart). The assumed constant is NOT changed here (section 6)."""
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2 as assumed

    xyz = np.asarray(pop.xyz, dtype=np.float64)
    line, arc, seg_max = _f4_iso_line(xyz[:, :2])
    nn = np.empty(len(xyz), dtype=np.int64)
    dist = np.empty(len(xyz))
    for c0 in range(
        0, len(xyz), 512
    ):  # nearest line point, brute force in chunks (no scipy dependency)
        d2 = ((xyz[c0 : c0 + 512, None, :2] - line[None]) ** 2).sum(-1)
        nn[c0 : c0 + 512] = d2.argmin(1)
        dist[c0 : c0 + 512] = np.sqrt(d2.min(1))
    s = arc[nn]
    _, band = f4_depth(xyz[:, :2])
    z_ext = float(xyz[:, 2].max() - xyz[:, 2].min())
    area_mm2 = strip_um * z_ext / 1e6
    s0 = float(s.min())
    n_strip = int(math.floor((float(s.max()) - s0) / strip_um)) + 1
    k = np.minimum(((s - s0) // strip_um).astype(int), n_strip - 1)
    if n_strip < 3:
        raise ValueError(f"REFUSED: {n_strip} strips of {strip_um} um leave no interior strip")
    inner = slice(1, n_strip - 1)

    def _stats(m):
        per = np.bincount(k[m], minlength=n_strip) / area_mm2
        v = per[inner]
        return {
            "mean": float(v.mean()),
            "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "per_strip": [float(x) for x in v],
            "edge_strips": {"first": float(per[0]), "last": float(per[-1])},
        }

    pooled = _stats(np.ones(len(s), bool))
    bands = {int(b): _stats(band == b) for b in range(7)}
    p = pooled["mean"]
    return {
        "pooled_per_mm2": p,
        "sd_across_strips_per_mm2": pooled["sd"],
        "per_strip_per_mm2": pooled["per_strip"],
        "edge_strips_per_mm2": pooled["edge_strips"],
        "per_band_per_mm2": {b: v["mean"] for b, v in bands.items()},
        "per_band": bands,
        "band_index": "f4_depth band: 0 = white matter, 1..5 = Layers 6..2, 6 = Layer 1",
        "n_somata": len(s),
        "n_strips_total": n_strip,
        "n_strips_interior": n_strip - 2,
        "strip_um": float(strip_um),
        "z_extent_um": z_ext,
        "strip_area_mm2": area_mm2,
        "arc_range_um": [s0, float(s.max())],
        "line_u": F4_DENSITY_U,
        "line_step_um": F4_DENSITY_STEP_UM,
        "line_max_sample_gap_um": seg_max,
        "projection_distance_um": {"median": float(np.median(dist)), "max": float(dist.max())},
        "method": (
            f"strip estimator: s = arc length along the u = {F4_DENSITY_U:g} iso-line of f4_depth (x sampled "
            f"every {F4_DENSITY_STEP_UM:g} um, y by bisection, densified to <= {F4_DENSITY_STEP_UM:g} um), each "
            f"soma at its nearest point on that line; count = somata (all depths, all z) per {strip_um:g} um "
            f"strip of s; area = {strip_um:g} um x z extent ({z_ext:.4g} um); mean and sd over the "
            f"{n_strip - 2} interior strips (first and last strip excluded, reported apart); per band = the same "
            "count restricted to that f4_depth band. Arc length is measured at mid-depth (u = 3): deeper and "
            "shallower somata are referred to the mid-depth sheet."
        ),
        "edge_effects": (
            f"The z slab is only {z_ext:.4g} um thick: z is counted whole in every strip and no z interior exists "
            f"at a {strip_um:g} um scale, so cut somata at both z faces enter the count as they are (no z edge "
            "correction); the two arc-end strips, cut by the slab's x ends, are reported apart and not pooled."
        ),
        "assumed_per_mm2": float(assumed),
        "dec5_projection_per_mm2": F4_DENSITY_DEC5,
        "scale_factor_vs_assumed": math.sqrt(float(assumed) / p),
        "scale_factor_vs_dec5": math.sqrt(F4_DENSITY_DEC5 / p),
        "scale_factor_note": (
            "distance scale factor sqrt(rho_ref / measured); the adopted assumed constant is not changed by this "
            "row (a separate reviewed change)"
        ),
    }


# -- F4 full-depth density (design draft 1217 section 16 item 2, r6): pool only strips holding the whole column -----
F4_FULLDEPTH_COVER = (
    0.80  # a band counts as present when its somata span >= this share of its own thickness
)
F4_FULLDEPTH_BANDS = (1, 2, 3, 4, 5)  # f4_depth bands L6 .. L2, each one unit of u thick


def _f4_strip_coords(pop, strip_um):
    """f4_density's arc coordinate and strips, per soma: (u, band, k, n_strip, area_mm2, z_ext, s0, s_max,
    seg_max). Same construction (nearest point on the u = 3 iso-line, strips of s from the smallest s)."""
    xyz = np.asarray(pop.xyz, dtype=np.float64)
    line, arc, seg_max = _f4_iso_line(xyz[:, :2])
    nn = np.empty(len(xyz), dtype=np.int64)
    for c0 in range(0, len(xyz), 512):
        d2 = ((xyz[c0 : c0 + 512, None, :2] - line[None]) ** 2).sum(-1)
        nn[c0 : c0 + 512] = d2.argmin(1)
    s = arc[nn]
    u, band = f4_depth(xyz[:, :2])
    z_ext = float(xyz[:, 2].max() - xyz[:, 2].min())
    area_mm2 = strip_um * z_ext / 1e6
    s0 = float(s.min())
    n_strip = int(math.floor((float(s.max()) - s0) / strip_um)) + 1
    k = np.minimum(((s - s0) // strip_um).astype(int), n_strip - 1)
    return u, band, k, n_strip, area_mm2, z_ext, s0, float(s.max()), seg_max


def f4_density_full_depth(pop, strip_um=200.0, cover=F4_FULLDEPTH_COVER):
    """Tangential soma density per mm^2 pooled over FULL-DEPTH interior strips only (design 1217 section 16
    item 2). Strips are f4_density's (arc length along the u = 3 iso-line, `strip_um` wide, first and last strip
    excluded). A strip is full-depth when, for every band b in 1..5 (L6..L2), the u values of that band's somata
    inside the strip span max(u) - min(u) >= `cover` (u runs b - 1 .. b inside band b, so one unit is the band's
    own thickness). Pooled = mean over full-depth strips; per band = the same mean restricted to each band.
    Tapered interior strips (not full-depth) are reported apart and never pooled. No full-depth strip ->
    ValueError (fail closed)."""
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2 as assumed

    if not 0.0 < cover <= 1.0:
        raise ValueError(f"REFUSED: cover {cover} outside (0, 1]")
    u, band, k, n_strip, area_mm2, z_ext, s0, s1, seg_max = _f4_strip_coords(pop, strip_um)
    if n_strip < 3:
        raise ValueError(f"REFUSED: {n_strip} strips of {strip_um} um leave no interior strip")
    counts = np.bincount(k, minlength=n_strip) / area_mm2
    span = np.zeros((n_strip, len(F4_FULLDEPTH_BANDS)))
    for j, b in enumerate(F4_FULLDEPTH_BANDS):
        m = band == b
        if m.any():
            hi = np.full(n_strip, -np.inf)
            lo = np.full(n_strip, np.inf)
            np.maximum.at(hi, k[m], u[m])
            np.minimum.at(lo, k[m], u[m])
            span[:, j] = np.where(np.isfinite(hi), hi - lo, 0.0)
    full = (span >= cover).all(1)
    interior = np.arange(1, n_strip - 1)
    fd = interior[full[interior]]
    tap = interior[~full[interior]]
    if len(fd) == 0:
        raise ValueError(
            f"REFUSED: no interior strip of {strip_um} um holds every band 1..5 across >= {cover:g} of its "
            "thickness (no full-depth strip; nothing pooled)"
        )
    per_band = {}
    for b in range(7):
        pb_ = np.bincount(k[band == b], minlength=n_strip) / area_mm2
        v = pb_[fd]
        per_band[b] = {
            "mean": float(v.mean()),
            "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "per_strip": [float(x) for x in v],
        }
    v = counts[fd]
    p = float(v.mean())
    all_p = float(counts[interior].mean())

    def _row(i):
        return {
            "strip": int(i),
            "per_mm2": float(counts[i]),
            "band_span_u": {int(b): float(span[i, j]) for j, b in enumerate(F4_FULLDEPTH_BANDS)},
        }

    return {
        "pooled_per_mm2": p,
        "sd_across_full_depth_strips_per_mm2": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
        "n_full_depth_strips": int(len(fd)),
        "full_depth_strips": [_row(i) for i in fd],
        "full_depth_strip_indices": [int(i) for i in fd],
        "full_depth_per_strip_per_mm2": [float(x) for x in v],
        "tapered_strips": [_row(i) for i in tap],
        "tapered_note": "interior strips that miss some band's depth; reported, never pooled",
        "edge_strips": [_row(0), _row(n_strip - 1)],
        "all_strips_pooled_per_mm2": all_p,
        "all_strips_note": "f4_density's rule (mean over every interior strip), for contrast only",
        "per_band_per_mm2": {b: d["mean"] for b, d in per_band.items()},
        "per_band": per_band,
        "band_index": "f4_depth band: 0 = white matter, 1..5 = Layers 6..2, 6 = Layer 1",
        "full_depth_rule": (
            f"every band 1..5 has somata in the strip whose u span (max - min) >= {cover:g} of the band's one "
            "unit of u"
        ),
        "cover": float(cover),
        "n_somata": int(len(u)),
        "n_strips_total": int(n_strip),
        "n_strips_interior": int(n_strip - 2),
        "strip_um": float(strip_um),
        "z_extent_um": z_ext,
        "strip_area_mm2": area_mm2,
        "arc_range_um": [s0, s1],
        "line_u": F4_DENSITY_U,
        "line_step_um": F4_DENSITY_STEP_UM,
        "line_max_sample_gap_um": seg_max,
        "assumed_per_mm2": float(assumed),
        "dec5_projection_per_mm2": F4_DENSITY_DEC5,
        "scale_factor_vs_assumed": math.sqrt(float(assumed) / p),
        "scale_factor_vs_dec5": math.sqrt(F4_DENSITY_DEC5 / p),
        "scale_factor_note": (
            "distance scale factor sqrt(rho_ref / measured); the adopted assumed constant is not changed by this "
            "row (a separate reviewed change)"
        ),
    }


if __name__ == "__main__":
    sys.exit(main())
