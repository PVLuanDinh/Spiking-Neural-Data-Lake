"""G4 Part B2: does measured wiring show shared partners beyond distance, depth, type, degree and partner location?

Design: docs/handoff/g4-partb2-shared-partners-DESIGN-1228.md (spec: evidence/g4-wiring-prior.md 3.1b + 2.14 A12).
Domain = Part B-L's kept pairs (frame F4: d_rad <= 200 um, frame-ambiguous pairs out) with d_lat < 400 um. Per
ordered pair i -> j, a Poisson rate

    model 1    out_i * in_j * A[pathway] * R[d_rad] * K[d_lat]                * (1 + beta * m_ij)
    model 2    out_i * in_j * A[pathway] * R[d_rad] * K[d_lat, stratum(s_ij)] * (1 + beta * m_ij)

m_ij = shared partners (the undirected neighbours i and j have in common). s_ij = the shared partners i and j would
be expected to have if each partner were swapped for a random cell body within NEAR_UM of it, so model 2's beta asks
whether the SAME neuron is shared rather than two neighbours. Both come from the training graph only (A12), and the
pair's own connection never enters either.

It builds no Brain, ticks nothing and never opens the lake. H01's edges are read once, by `read_h01`, which refuses
until the planted record holds and names the reviewed design.

# distinct-from: h01_partb_tangential.py -- that fits the lateral kernel's FORM with no degree or partner term; this
# conditions on a free step kernel and tests the partner term. It reuses that module's frame, pairs and amplitudes.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.special import digamma
from scipy.stats import nct, norm

from . import h01_distance_kernel as t3
from . import h01_partb_tangential as pb

D_MAX_UM = 400.0
LAT_EDGES = np.r_[np.arange(0, 100, 5.0), np.arange(100, 200, 10.0), np.arange(200, 401, 20.0)]
N_LAT = len(LAT_EDGES) - 1
NEAR_UM = 75.0  # "nearly shared": a cell body within this distance of the partner
CUTS = (0.5, 0.75, 0.9, 0.95, 0.98, 0.99, 0.995, 0.998)  # quantiles of s inside a lateral bin
N_STRATA = len(CUTS) + 1
FOLDS = 5  # A12
SWEEPS = 60  # hitting it reads REFUSED
TOL = 3e-4  # largest change per sweep at convergence: beta, log gamma shapes, log R, link-weighted log A
CHUNK = 2_000_000  # pairs per block of a positions pass
HUB_SHARE = 0.01  # the most connected units, whose part of each gain is reported
P_CAP = 0.9  # a planted pair's largest probability
KERNEL = (21.219, 54.104, 2.832)  # RECORD-f4-h01.json: sigma, lambda, rho (planted worlds only)

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "fit_rate": (
        "NOT_A_RULE",
        "Part B2's estimator, not a learning rule: iterative proportional fitting of a log-linear Poisson table "
        "(degree, pathway, depth and distance factors matched to their margins) plus a 1-D Newton step for beta. "
        "It reads counts, returns parameters for an evidence record, and sets no synapse",
    ),
}


class NotConverged(RuntimeError):
    """A fit hit SWEEPS: the unit is REFUSED, never scored."""


@dataclass(frozen=True)
class Domain:
    n: int
    xyz: np.ndarray
    normal: np.ndarray
    i: np.ndarray  # sorted by (i, j)
    j: np.ndarray
    key: np.ndarray  # i * n + j, ascending
    base: np.ndarray  # pathway cell * F4_NR + radial bin
    lat_um: np.ndarray
    lb: np.ndarray  # lateral bin
    block: np.ndarray  # region block per unit (ruling 22)
    near: sp.csr_matrix  # W[k, l] = 1 when l != k lies within NEAR_UM of k


def make_domain(pop):
    """Positions only. `pop` is an F4 population made with d_max = D_MAX_UM."""
    if pop.kind != "f4" or pop.d_max != D_MAX_UM:
        raise ValueError(f"Part B2 reads an F4 population with d_max {D_MAX_UM}")
    n = len(pop.xyz)
    i, j, flat = pb.f4_shell_pairs(pop)
    key = i.astype(np.int64) * n + j
    o = np.argsort(key, kind="stable")
    i, j = i[o], j[o]
    lat = np.concatenate(  # exact: Part B-L's 2 um bins do not nest in the 5 um ones here
        [
            pb.f4_lat_rad(pop.fr, i[a : a + CHUNK], j[a : a + CHUNK])[0]
            for a in range(0, len(i), CHUNK)
        ]
    )
    tree = cKDTree(pop.xyz)
    w = tree.sparse_distance_matrix(tree, NEAR_UM, output_type="coo_matrix").tocsr()
    w.data[:] = 1.0
    w = w.astype(np.float32).tolil()
    w.setdiag(0)
    w = w.tocsr()
    w.eliminate_zeros()
    return Domain(
        n=n,
        xyz=pop.xyz,
        normal=pop.fr[2],
        i=i,
        j=j,
        key=key[o],
        base=(flat // pop.nl)[o].astype(np.int32),
        lat_um=lat.astype(np.float32),
        lb=(np.searchsorted(LAT_EDGES, lat, side="right") - 1).astype(np.int32),
        block=t3.region_blocks(pop.xyz),
        near=w,
    )


def edge_rows(dom, pre, post):
    """Rows of `dom` that the edges i -> j fall on; edges outside the domain are dropped (their share is reported)."""
    k = np.unique(np.asarray(pre, dtype=np.int64) * dom.n + np.asarray(post, dtype=np.int64))
    p = np.minimum(np.searchsorted(dom.key, k), len(dom.key) - 1)
    return p[dom.key[p] == k]


# ---- the two partner covariates ------------------------------------------------------------------


def neighbours(dom, rows):
    """Symmetric 0/1 matrix of the graph whose edges are `rows`."""
    a = sp.csr_matrix((np.ones(len(rows), np.float32), (dom.i[rows], dom.j[rows])), (dom.n,) * 2)
    a = (a + a.T).tocsr()
    a.data[:] = 1.0
    return a


def shared(dom, s):
    """m for every pair. The pair's own link adds nothing: a unit is never its own neighbour."""
    p, val = _entries(dom, s @ s)
    m = np.zeros(len(dom.key), np.float32)
    m[p] = val
    return m


def _entries(dom, a):
    """(rows of `dom`, values) of a sparse matrix's stored entries that are domain pairs."""
    c = a.tocoo()
    k = c.row.astype(np.int64) * dom.n + c.col
    p = np.minimum(np.searchsorted(dom.key, k), len(dom.key) - 1)
    ok = dom.key[p] == k
    return p[ok], c.data[ok]


def near_shared(dom, s):
    """s for every pair: sum over i's partners k of (expected links from j to a random body near k), where a body's
    chance of being linked follows its degree; symmetrised, and with the pair's own link taken out."""
    w = dom.near
    d = np.asarray(s.sum(1)).ravel()
    around = w @ d
    v = np.where(around > 0, d / np.maximum(around, 1e-9), 0.0).astype(np.float32)
    sv = (s @ sp.diags(v)).tocsr()
    ws = (w @ s).tocsr()
    x = np.asarray((sv @ ws).todense(), dtype=np.float32)
    out = 0.5 * (x[dom.i, dom.j] + x[dom.j, dom.i])
    del x
    linked = _entries(dom, s)[0]
    i, j = dom.i[linked], dom.j[linked]
    wij = np.asarray(w[i, j]).ravel()
    through_j = v * ws.diagonal()  # k = j, for the direction i -> j
    onto_i = np.asarray(sv.multiply(w.T).sum(1)).ravel()  # l = i
    out[linked] -= 0.5 * (through_j[j] + onto_i[i] - v[j] * wij)
    out[linked] -= 0.5 * (through_j[i] + onto_i[j] - v[i] * wij)
    return np.maximum(out, 0.0)


def strata(dom, s, train):
    """Stratum of s inside each lateral bin; the cuts come from the training pairs."""
    q = np.zeros(len(s), np.int32)
    for b in range(N_LAT):
        rows = np.flatnonzero(dom.lb == b)
        ref = rows if train is None else rows[train[rows]]
        if len(ref):
            q[rows] = np.searchsorted(np.quantile(s[ref], CUTS), s[rows], side="left")
    return q


# ---- the fit -------------------------------------------------------------------------------------


def gamma_shape(k, e):
    """ML shape a of a mean-one gamma over units with counts k and exposures e (negative binomial marginal)."""
    use = e > 1e-9
    k, e = k[use], e[use]

    def slope(a):
        return float(
            np.sum(digamma(k + a) - digamma(a) + np.log(a / (a + e)) + 1 - (k + a) / (e + a))
        )

    lo, hi = math.log(1e-2), math.log(1e3)
    if slope(math.exp(hi)) > 0:
        return math.exp(hi)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if slope(math.exp(mid)) > 0 else (lo, mid)
    return math.exp(lo)


def _newton_beta(rate_m, m_edges, m_max, beta):
    """argmax of sum log(1 + beta m_e) - beta * rate_m, with 1 + beta m > 0 everywhere."""
    floor = -0.999 / m_max if m_max > 0 else 0.0
    for _ in range(100):
        u = m_edges / (1.0 + beta * m_edges)
        h = float((u**2).sum())
        if h == 0.0:
            return 0.0
        new = max(beta + (float(u.sum()) - rate_m) / h, 0.5 * (beta + floor))
        if abs(new - beta) < 1e-9:
            return new
        beta = new
    return beta


def fit_rate(i, j, base, k_bin, n_k, edges, n, m=None, start=None):
    """Fit the rate on the pairs given. `edges` = rows of those pairs that are connected. Returns a dict of the
    factors; `beta` is 0 unless m is given. `start` = an earlier fit's factors (speed only)."""
    nb = pb.N_CELL * pb.F4_NR
    flat = base.astype(np.int64) * n_k + k_bin
    row_ptr = np.searchsorted(i, np.arange(n + 1))  # pairs come sorted by i
    out = np.bincount(i[edges], minlength=n).astype(float)
    inn = np.bincount(j[edges], minlength=n).astype(float)
    kb = np.bincount(base[edges], minlength=nb).reshape(pb.N_CELL, pb.F4_NR).astype(float)
    kk = np.bincount(k_bin[edges], minlength=n_k).astype(float)
    ka, kr = kb.sum(1), kb.sum(0)
    th, ph = np.ones(n, np.float32), np.ones(n, np.float32)
    a = np.full(pb.N_CELL, max(len(edges), 1) / max(len(i), 1))
    r, k = np.ones(pb.F4_NR), np.ones(n_k)
    if start is not None:
        th, ph, a, r = (start[x] for x in ("out", "in", "a", "r"))
        k = np.repeat(start["k"], n_k // len(start["k"]))
    beta, prev = 0.0, None
    if m is not None:
        nz = np.flatnonzero(m)
        m_e, m_max = m[edges].astype(float), float(m.max(initial=0.0))
    for sweep in range(SWEEPS):
        w = th[i] * ph[j]
        if m is not None:
            w[nz] *= 1.0 + beta * m[nz]
        x = np.bincount(flat, weights=w, minlength=nb * n_k).reshape(pb.N_CELL, pb.F4_NR, n_k)
        for _ in range(10):  # the outer sweeps finish the job
            a0 = a
            xk = x @ k
            a = ka / np.maximum(xk @ r, 1e-300)
            r = kr / np.maximum(a @ xk, 1e-300)
            k = kk / np.maximum(r @ np.tensordot(a, x, 1), 1e-300)
            # the factors' free scale sits in `a`
            sr, sk = r.max() or 1.0, k.max() or 1.0
            r, k, a = r / sr, k / sk, a * sr * sk
            if np.allclose(a, a0, rtol=1e-7, atol=0):
                break
        h = (a[:, None, None] * r[None, :, None] * k[None, None]).ravel().astype(np.float32)[flat]
        g = h if m is None else h.copy()
        if m is not None:
            g[nz] *= 1.0 + beta * m[nz]
        pair = sp.csr_matrix((g, j, row_ptr), shape=(n, n))
        e = (pair @ ph).astype(float)
        sh_out = gamma_shape(out, e)
        th = ((out + sh_out) / (e + sh_out)).astype(np.float32)
        e = (pair.T @ th).astype(float)
        sh_in = gamma_shape(inn, e)
        ph = ((inn + sh_in) / (e + sh_in)).astype(np.float32)
        if m is not None:
            lam = th[i[nz]] * ph[j[nz]] * h[nz]
            beta = _newton_beta(float(np.dot(lam.astype(float), m[nz])), m_e, m_max, beta)
        cur = beta, sh_out, sh_in, a, r
        if prev is not None and _moved(cur, prev, ka) < TOL:
            return {
                "out": th,
                "in": ph,
                "a": a,
                "r": r,
                "k": k,
                "beta": float(beta),
                "shape_out": sh_out,
                "shape_in": sh_in,
                "sweeps": sweep + 1,
            }
        prev = cur
    raise NotConverged(f"no convergence in {SWEEPS} sweeps")


def _moved(cur, prev, links):
    (b, *s, a, r), (b0, *s0, a0, r0) = cur, prev
    log = lambda x, y: np.abs(np.log(np.maximum(x, 1e-12) / np.maximum(y, 1e-12)))  # noqa: E731
    a_move = float((log(a, a0) * links).sum() / max(links.sum(), 1))
    return max(abs(b - b0), log(np.array(s), np.array(s0)).max(), log(r, r0).max(), a_move)


def rate(f, i, j, base, k_bin, m):
    h = f["a"][base // pb.F4_NR] * f["r"][base % pb.F4_NR] * f["k"][k_bin]
    # a negative beta and an m no training pair had would give a rate below 0
    return f["out"][i].astype(float) * f["in"][j] * h * np.maximum(1.0 + f["beta"] * m, 0.0)


# ---- one unit: a graph and one pair partition ----------------------------------------------------


def pair_folds(n_pairs, seed):
    """A9 stream 2."""
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[2])
    return rng.integers(0, FOLDS, n_pairs, dtype=np.uint8)


def _hubs(dom, y):
    """Pairs that touch one of the HUB_SHARE of units with the most links (reported, never a veto)."""
    deg = np.bincount(dom.i[y], minlength=dom.n) + np.bincount(dom.j[y], minlength=dom.n)
    hub = np.zeros(dom.n, bool)
    hub[np.argsort(-deg, kind="stable")[: math.ceil(HUB_SHARE * dom.n)]] = True
    return hub[dom.i] | hub[dom.j]


def _fold(dom, y, train, hubs=None):
    """Both models on the training pairs. train = None reads the whole graph (betas only)."""
    seen = y if train is None else y & train
    s_mat = neighbours(dom, np.flatnonzero(seen))
    m = shared(dom, s_mat)
    q = strata(dom, near_shared(dom, s_mat), train)
    tr = np.arange(len(y)) if train is None else np.flatnonzero(train)
    te = None if train is None else np.flatnonzero(~train)
    edges = np.flatnonzero(y[tr])
    i, j, base, mt = dom.i[tr], dom.j[tr], dom.base[tr], m[tr]
    out, ll, plain = {}, {}, None
    for name, kb, nk in (("1", dom.lb, N_LAT), ("2", dom.lb * N_STRATA + q, N_LAT * N_STRATA)):
        for arm in ("0", "b"):
            f = plain
            f = fit_rate(i, j, base, kb[tr], nk, edges, dom.n, mt if arm == "b" else None, f)
            plain = f if arm == "0" else plain
            if arm == "b":
                out["beta" + name] = f["beta"]
            if te is not None:
                mu = rate(f, dom.i[te], dom.j[te], dom.base[te], kb[te], m[te])
                gain = np.where(y[te], np.log(np.maximum(mu, 1e-12)), 0.0) - mu
                ll[name + arm] = gain
                if name + arm == "20":
                    empty = y[te] & (mu == 0)  # no training link in that distance-by-stratum cell
    if te is not None:
        block = dom.block[dom.i[te]]
        for name, hi, lo in (("gain1", "1b", "10"), ("gain2", "2b", "20"), ("gain_s", "20", "10")):
            diff = ll[hi] - ll[lo]
            out[name] = np.bincount(block, weights=diff, minlength=t3.N_BLOCKS)
            if hubs is not None:
                out[name + "_hubs"] = float(diff[hubs[te]].sum())
        out["gain_s_empty"] = float((ll["20"] - ll["10"])[empty].sum())
    return out


def score_unit(dom, rows, seed):
    """{beta1, beta2 (fold means), gain1, gain2, gain_s (nats, summed over folds), *_blocks, beta*_full}."""
    y = np.zeros(len(dom.key), bool)
    y[rows] = True
    fold = pair_folds(len(y), seed)
    hubs = _hubs(dom, y)
    parts = [_fold(dom, y, fold != f, hubs) for f in range(FOLDS)]
    full = _fold(dom, y, None)
    u = {"seed": int(seed), "edges": int(y.sum())}
    for b in ("beta1", "beta2"):
        u[b] = math.fsum(p[b] for p in parts) / FOLDS
        u[b + "_full"] = full[b]
    for g in ("gain1", "gain2", "gain_s"):
        blocks = sum(p[g] for p in parts)
        u[g] = float(blocks.sum())
        u[g + "_blocks"] = [float(x) for x in blocks]
        u[g + "_hubs"] = math.fsum(p[g + "_hubs"] for p in parts)
    u["gain_s_empty"] = math.fsum(p["gain_s_empty"] for p in parts)
    return u


# ---- planted worlds: H01 positions and degree marginals, never its edges --------------------------


def kernel_of(lat):
    sigma, lam, rho = KERNEL
    return (np.exp(-(lat**2) / (2 * sigma**2)) + rho * np.exp(-lat / lam)) / (1 + rho)


def _offset_kernel(dom, strength, family, rng):
    """The look-alikes, with NO partner rule. "axon": each neuron's axon field sits off its cell body and has its own
    width, so neighbours in space pick the same targets. "both": the field its inputs land on is off centre too.
    strength 1 = 30 um SD per tangential axis and field, 0.3 log-width SD."""
    off = rng.normal(0.0, 30.0 * strength, (dom.n, 2))
    sd = 0.3 * strength
    width = np.exp(rng.normal(0.0, sd, dom.n) - sd**2 / 2)
    into = (
        rng.normal(0.0, 30.0 * strength, (dom.n, 2)) if family == "both" else np.zeros((dom.n, 2))
    )
    out = np.empty(len(dom.key), np.float32)
    for a in range(0, len(out), CHUNK):
        i, j = dom.i[a : a + CHUNK], dom.j[a : a + CHUNK]
        d = dom.xyz[j] - dom.xyz[i]
        nrm = dom.normal[i]
        u = d[:, 1] * nrm[:, 0] - d[:, 0] * nrm[:, 1] + into[j, 0] - off[i, 0]
        v = d[:, 2] + into[j, 1] - off[i, 1]
        out[a : a + CHUNK] = kernel_of(np.hypot(u, v) / width[i])
    return out


def base_probability(dom, out_deg, in_deg, strength, rng, family="axon"):
    """No partner rule: kernel x pathway amplitude x depth, with unit factors matched to the degree marginals."""
    k = kernel_of(dom.lat_um) if strength == 0 else _offset_kernel(dom, strength, family, rng)
    rad = (dom.base % pb.F4_NR + 0.5) * pb.F4_RAD_BIN_UM
    h = (k * pb.cell_amplitude()[dom.base // pb.F4_NR] * np.exp(-rad / pb.F4_RSTAR_UM)).astype(
        np.float32
    )
    a, b = np.ones(dom.n, np.float32), np.ones(dom.n, np.float32)
    for _ in range(25):
        a = _ratio(out_deg, np.bincount(dom.i, weights=h * b[dom.j], minlength=dom.n))
        b = _ratio(in_deg, np.bincount(dom.j, weights=h * a[dom.i], minlength=dom.n))
    return np.minimum(h * a[dom.i] * b[dom.j], P_CAP)


def _ratio(want, got):
    return np.where(got > 0, want / np.maximum(got, 1e-30), 0.0).astype(np.float32)


def draw_world(
    dom, out_deg, in_deg, seed, beta=0.0, strength=0.0, family="axon", sweeps=8, blocks=10
):
    """Rows of a planted graph (A9 stream 1). beta > 0: block Gibbs on p * (1 + beta m), the unit factors re-tuned
    each sweep so the expected degrees stay those of beta = 0 (else hubs run away)."""
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[1])
    p = base_probability(dom, out_deg, in_deg, strength, rng, family)
    y = rng.random(len(p), dtype=np.float32) < p
    if beta == 0:
        return np.flatnonzero(y)
    out = np.bincount(dom.i, weights=p, minlength=dom.n)
    inn = np.bincount(dom.j, weights=p, minlength=dom.n)
    for _ in range(sweeps):
        part = rng.integers(0, blocks, len(p), dtype=np.uint8)
        eo, ei = np.zeros(dom.n), np.zeros(dom.n)
        for b in range(blocks):
            m = shared(dom, neighbours(dom, np.flatnonzero(y)))
            at = np.flatnonzero(part == b)
            q = np.minimum(p[at] * (1.0 + beta * m[at]), P_CAP)
            eo += np.bincount(dom.i[at], weights=q, minlength=dom.n)
            ei += np.bincount(dom.j[at], weights=q, minlength=dom.n)
            y[at] = rng.random(len(at), dtype=np.float32) < q
        fo, fi = np.sqrt(_ratio(out, eo)), np.sqrt(_ratio(inn, ei))
        p *= (
            np.where(eo > 0, fo, 1).astype(np.float32)[dom.i]
            * np.where(ei > 0, fi, 1).astype(np.float32)[dom.j]
        )
    return np.flatnonzero(y)


# ---- the planted plan, the bars and the reading --------------------------------------------------


class PlanRow(NamedTuple):
    name: str
    beta: float
    strength: float  # of the look-alike
    n: int
    role: str  # "null_bar" | "null_check" | "offset_bar" | "offset_check" | "bonus" | "report"
    family: str = "axon"  # which look-alike


FAMILIES = ("axon", "both")
STRENGTHS = (0.5, 1.0, 2.0, 3.0)
PLAN = (
    PlanRow("N0_bar", 0.0, 0.0, 12, "null_bar"),
    PlanRow("N0_check", 0.0, 0.0, 8, "null_check"),
    *(PlanRow(f"L{v:g}_bar", 0.0, v, 12, "offset_bar") for v in STRENGTHS),
    *(PlanRow(f"L{v:g}_check", 0.0, v, 4, "offset_check") for v in STRENGTHS),
    *(PlanRow(f"M{v:g}_bar", 0.0, v, 12, "offset_bar", "both") for v in STRENGTHS),
    *(PlanRow(f"M{v:g}_check", 0.0, v, 4, "offset_check", "both") for v in STRENGTHS),
    PlanRow("S0.1", 0.1, 0.0, 4, "report"),  # below the mde: these pass rates are only reported
    PlanRow("S0.15", 0.15, 0.0, 4, "report"),
    PlanRow("S0.2", 0.2, 0.0, 8, "bonus"),
    PlanRow("S0.2_L1", 0.2, 1.0, 4, "bonus"),
)
# claimed 2026-12-28, seed board line 286. One use each; None would mean "not claimed" and refuses.
PLANTED_SEEDS = (*range(10366, 10400), *range(261612, 261746))  # one per world, in PLAN order
H01_SEEDS = tuple(range(10358, 10366))  # the eight pair partitions of the one H01 read
BLOCKED_SEEDS = frozenset(range(10350, 10358))  # spent by Part B-L
RECOVER_TOL = 0.25  # relative: mean beta1 and beta2 of a bonus row with no look-alike, against the planted beta
EDGE_SHARE = 55156 / 70001  # RECORD-f4-h01.json: H01's share of links inside the shell


def upper_bound(x, cover=0.95, conf=0.95):
    """One-sided normal tolerance bound: with confidence `conf`, `cover` of such worlds fall below it."""
    n = len(x)
    if n < 3:
        raise ValueError("a bar needs at least three worlds")
    k = nct.ppf(conf, n - 1, norm.ppf(cover) * math.sqrt(n)) / math.sqrt(n)
    return float(np.mean(x) + k * np.std(x, ddof=1))


def bars(units):
    """The gain each question must clear, never below 0: {"null1", "null2", "offset": {family: [{"strength",
    "gain_s" (its weakest world), "gain2"}, ...]}}."""

    def bar(rows, key):
        return max(0.0, upper_bound([u[key] for u in rows]))

    null = [u for u in units if u["role"] == "null_bar"]
    out = {"null1": bar(null, "gain1"), "null2": bar(null, "gain2"), "offset": {}}
    for fam in FAMILIES:
        rungs = out["offset"][fam] = []
        mine = [u for u in units if u["role"] == "offset_bar" and u["family"] == fam]
        for v in sorted({u["strength"] for u in mine}):
            rung = [u for u in mine if u["strength"] == v]
            weakest = min(u["gain_s"] for u in rung)
            rungs.append({"strength": v, "gain_s": weakest, "gain2": bar(rung, "gain2")})
    return out


def _above(units, key, bar):
    """One world: value > bar. Several partitions of one graph: the mean clears it and the paired t rule holds."""
    x = [u[key] - bar for u in units]
    return x[0] > 0 if len(x) == 1 else pb._state(x, 0.0) == 1


def reading(units, b):
    """First that applies. `units` = one graph under one or more pair partitions."""
    if any(not u.get("converged", True) for u in units):
        return "REFUSED_NO_CONVERGENCE"
    if not _above(units, "gain1", b["null1"]):
        return "RED_NO_BONUS"
    # a look-alike's strength is read from gain_s; its bar is the highest up to the first rung that is stronger
    # than this graph in every one of its worlds. Both families must be cleared.
    g, need = math.fsum(u["gain_s"] for u in units) / len(units), [b["null2"]]
    for rungs in b["offset"].values():
        for rung in rungs:
            need.append(rung["gain2"])
            if rung["gain_s"] >= g:
                break
        else:
            return "NOT_SEPARATED_LOCATION_TOO_STRONG"
    if not _above(units, "gain2", max(need)):
        return "NOT_SEPARATED"
    return "PASS"


def planted_verdict(units):
    """(holds, {row: [readings]}, reasons), recomputed from the units."""
    b, seen, why = bars(units), {}, []
    for row in PLAN:
        mine = [u for u in units if u["name"] == row.name]
        if len(mine) != row.n:
            why.append(f"{row.name}: {len(mine)} worlds, not {row.n}")
            continue
        got = seen[row.name] = [reading([u], b) for u in mine]
        if any(r == "REFUSED_NO_CONVERGENCE" for r in got):
            why.append(f"{row.name}: a fit did not converge")
        if row.role.endswith("_check") and "PASS" in got:
            why.append(f"{row.name}: a world with no bonus passed")
        if row.role == "bonus":
            if sum(r == "PASS" for r in got) < 0.75 * row.n:
                why.append(f"{row.name}: planted bonus missed in more than a quarter of its worlds")
            for k in ("beta1", "beta2") if row.strength == 0 else ():
                mean = math.fsum(u[k] for u in mine) / row.n
                if abs(mean / row.beta - 1) > RECOVER_TOL:
                    why.append(f"{row.name}: {k} {row.beta} read as {mean:.3f}")
    return not why, seen, why


# ---- the planted stage and the one H01 read ------------------------------------------------------

EVIDENCE = t3.REPO / "specs/022-unified-brain-arc/evidence/g4-partb2"
H01_RECORD = EVIDENCE / "RECORD-b2-h01.json"
H01_OPENED = EVIDENCE / "OPENED-b2-h01.json"  # written before the links are used: no second try
DESIGN = t3.REPO / "docs/handoff/g4-partb2-shared-partners-DESIGN-1228.md"
IMPLEMENTATION = (
    "src/snn_data_lake/instruments/h01_partb2_shared.py",
    "src/snn_data_lake/instruments/h01_partb_tangential.py",
    "src/snn_data_lake/instruments/h01_distance_kernel.py",
    "src/snn_data_lake/infra/paired_statistic.py",
    "src/snn_data_lake/reservoir/cortical_microcircuit.py",  # CONN_PROB: planted pathway amplitudes
)


def identity():
    """What a planted record is valid for: this source and this plan."""
    return {
        "impl_sha256": {f: pb._file_sha(f) for f in IMPLEMENTATION},
        "plan": [list(r) for r in PLAN],
        "artifact_sha256": t3.pinned_artifact()[0],
        "planted_seeds": list(PLANTED_SEEDS or ()),
        "h01_seeds": list(H01_SEEDS or ()),
    }


def planted_jobs():
    n = sum(r.n for r in PLAN)
    if PLANTED_SEEDS is None:
        raise pb.ExposureRefused("the planted seeds are not claimed: no world is drawn")
    taken = BLOCKED_SEEDS | set(H01_SEEDS or ())
    if len(PLANTED_SEEDS) != n or len(set(PLANTED_SEEDS)) != n or taken & set(PLANTED_SEEDS):
        raise pb.ExposureRefused(f"the plan needs {n} distinct seeds, none spent or kept for H01")
    seeds = iter(PLANTED_SEEDS)
    return [(r, next(seeds)) for r in PLAN for _ in range(r.n)]


def load_domain(path, pin=None):
    """(domain, planted out-degrees, planted in-degrees, sha). Reads positions, layer, sign, type and the two degree
    marginals (A8's whitelist); it never pairs pre_idx with post_idx."""
    z, sha = t3._verified(path, pin)
    pb.f4_check_types(z["type"])
    pop = pb.make_pop_f4(t3.xyz_um(z["xyz_nm"]), z["layer"], z["sign"], d_max=D_MAX_UM)
    dom, n = make_domain(pop), len(pop.xyz)
    pb._F4_SHELL.clear()  # 17 M pairs, not needed again
    deg = [np.bincount(z[k], minlength=n) * EDGE_SHARE for k in ("pre_idx", "post_idx")]
    return dom, deg[0], deg[1], sha


def run_world(dom, out_deg, in_deg, row, seed):
    rows = draw_world(dom, out_deg, in_deg, seed, row.beta, row.strength, row.family)
    return _unit(dom, rows, seed) | {
        "name": row.name,
        "beta": row.beta,
        "strength": row.strength,
        "role": row.role,
        "family": row.family,
    }


def _unit(dom, rows, seed):
    try:
        return score_unit(dom, rows, seed) | {"converged": True}
    except NotConverged as e:
        zero = dict.fromkeys(("gain1", "gain2", "gain_s", "beta1", "beta2"), 0.0)
        return zero | {"seed": int(seed), "converged": False, "why": str(e)}


def _write_once(path, obj):
    """Exclusive and atomic: a killed write leaves nothing, an existing file is never replaced."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.tmp{os.getpid()}")
    try:
        with open(tmp, "x", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(obj, indent=1, sort_keys=True))
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def run_planted(path, unit_dir, part=0, parts=1):
    """Resumable: one file per world, so `parts` processes can share the plan. Returns the record once every world
    is on disk, else None."""
    start, jobs = identity(), planted_jobs()
    todo = [(r, s) for r, s in jobs[part::parts] if not (unit_dir / f"{s}.json").exists()]
    if todo:
        dom, out_deg, in_deg, _ = load_domain(path)
        for row, seed in todo:
            u = run_world(dom, out_deg, in_deg, row, seed)
            if identity() != start:
                raise pb.ExposureRefused("the source changed during the planted stage")
            _write_once(unit_dir / f"{seed}.json", {"identity": start, "unit": u})
    files = [unit_dir / f"{s}.json" for _, s in jobs]
    if not all(f.exists() for f in files):
        return None
    got = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    if any(g["identity"] != start for g in got):
        raise pb.ExposureRefused("a world was drawn by other source or another plan")
    units = [g["unit"] for g in got]
    holds, seen, why = planted_verdict(units)
    return {"identity": start, "units": units, "bars": bars(units), "holds": holds} | {
        "readings": seen,
        "reasons": why,
    }


def validate_planted(record):
    """The bars, recomputed from the record's units; refuses a record this source and plan did not make."""
    if record is None or record.get("identity") != identity():
        raise pb.ExposureRefused("no planted record made by this source and plan")
    if [(u["name"], u["seed"]) for u in record["units"]] != [
        (r.name, s) for r, s in planted_jobs()
    ]:
        raise pb.ExposureRefused("the planted record's worlds are not the plan's")
    holds, _, why = planted_verdict(record["units"])
    if not holds:
        raise pb.ExposureRefused(f"the planted stage does not hold: {why}")
    return bars(record["units"])


def record_sha(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


def read_h01(path, planted, signed):
    """THE one H01 read. `signed` = {"A": who and when, "B": who and when, "design_sha256", "planted_sha256"}: the
    reviewers sign the design and the planted record, and the read refuses for any other pair of files."""
    for f in (H01_OPENED, H01_RECORD):
        if f.exists():
            raise pb.ExposureRefused(f"single use: {f} already exists")
    if H01_SEEDS is None or len(set(H01_SEEDS)) != 8 or BLOCKED_SEEDS & set(H01_SEEDS):
        raise pb.ExposureRefused("the read needs eight claimed, unspent partition seeds")
    b = validate_planted(planted)
    want = {
        "design_sha256": pb._file_sha(DESIGN.relative_to(t3.REPO)),
        "planted_sha256": record_sha(planted),
    }
    if not (signed.get("A") and signed.get("B")) or any(
        signed.get(k) != v for k, v in want.items()
    ):
        raise pb.ExposureRefused("reviewers A and B have not signed this design and planted record")
    z, sha = t3._verified(path, None)
    dom, _, _, _ = load_domain(path)
    _write_once(H01_OPENED, {"signed": signed, "artifact_sha256": sha, "identity": identity()})
    rows = edge_rows(dom, z["pre_idx"], z["post_idx"])
    units = [_unit(dom, rows, s) for s in H01_SEEDS]
    out = {
        "reading": reading(units, b),
        "bars": b,
        "units": units,
        "signed": signed,
        "artifact_sha256": sha,
        "hub_share": {g: _hub_share(units, g) for g in ("gain1", "gain2")},
        "links_in_domain": len(rows),
        "links_total": len(z["pre_idx"]),
        "identity": identity(),
    }
    _write_once(H01_RECORD, out)
    return out


def _hub_share(units, key):
    """Part of the gain that comes from pairs touching the most connected 1 %. Over half on a PASS: the claim must
    say so (design section 6)."""
    total = math.fsum(u[key] for u in units)
    return math.fsum(u.get(key + "_hubs", 0.0) for u in units) / total if total else None


def _selfcheck():
    """No-argument self-check: synthetic positions, development seeds, no H01 file."""
    src = pb._synthetic_pop(n=400, seed=1)
    dom = make_domain(pb.make_pop_f4(src.xyz, src.layer, src.sign, d_max=D_MAX_UM))
    deg = np.random.default_rng(1).gamma(2.0, 3.0, (2, dom.n))
    beta = []
    for planted in (0.0, 0.5):
        rows = draw_world(dom, *deg, seed=10008, beta=planted)
        m = shared(dom, neighbours(dom, rows))
        beta.append(fit_rate(dom.i, dom.j, dom.base, dom.lb, N_LAT, rows, dom.n, m=m)["beta"])
    assert beta[1] > beta[0] + 0.1, f"planted bonus not seen: {beta}"
    try:
        read_h01("no such file", None, {})
        raise AssertionError("the H01 read did not refuse")
    except pb.ExposureRefused:
        pass
    print(
        f"self-check OK: beta {beta[0]:.3f} with no bonus, {beta[1]:.3f} with 0.5 planted; read refused"
    )


def main(argv=None):
    import argparse
    from pathlib import Path

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--planted", metavar="H01_NPZ", help="run or resume the planted stage")
    ap.add_argument("--units", type=Path, help="folder for one file per world")
    ap.add_argument("--part", type=int, default=0)
    ap.add_argument("--parts", type=int, default=1)
    a = ap.parse_args(argv)
    if a.planted is None:
        _selfcheck()
        return
    record = run_planted(a.planted, a.units, a.part, a.parts)
    if record is None:
        print("this part is done; other worlds are still missing")
    elif not (EVIDENCE / "RECORD-b2-planted.json").exists():
        _write_once(EVIDENCE / "RECORD-b2-planted.json", record)
        print(
            "planted stage", "HOLDS" if record["holds"] else f"DOES NOT HOLD: {record['reasons']}"
        )


if __name__ == "__main__":
    main()
