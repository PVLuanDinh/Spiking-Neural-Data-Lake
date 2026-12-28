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

import math
from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.special import digamma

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
TOL = 1e-3  # largest change of beta, log gamma shapes and log A, R per sweep at convergence
CHUNK = 2_000_000  # pairs per block of a positions pass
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
    c = (s @ s).tocoo()
    k = c.row.astype(np.int64) * dom.n + c.col
    p = np.minimum(np.searchsorted(dom.key, k), len(dom.key) - 1)
    ok = dom.key[p] == k
    m = np.zeros(len(dom.key), np.float32)
    m[p[ok]] = c.data[ok]
    return m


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
    linked = np.flatnonzero(np.asarray(s[dom.i, dom.j]).ravel() > 0)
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


def fit_rate(i, j, base, k_bin, n_k, edges, n, m=None):
    """Fit the rate on the pairs given. `edges` = rows of those pairs that are connected. Returns a dict of the
    factors; `beta` is 0 unless m is given."""
    nb = pb.N_CELL * pb.F4_NR
    flat = base.astype(np.int64) * n_k + k_bin
    out = np.bincount(i[edges], minlength=n).astype(float)
    inn = np.bincount(j[edges], minlength=n).astype(float)
    kb = np.bincount(base[edges], minlength=nb).reshape(pb.N_CELL, pb.F4_NR).astype(float)
    kk = np.bincount(k_bin[edges], minlength=n_k).astype(float)
    ka, kr = kb.sum(1), kb.sum(0)
    th, ph = np.ones(n, np.float32), np.ones(n, np.float32)
    a = np.full(pb.N_CELL, max(len(edges), 1) / max(len(i), 1))
    r, k = np.ones(pb.F4_NR), np.ones(n_k)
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
        e = np.bincount(i, weights=g * ph[j], minlength=n)
        sh_out = gamma_shape(out, e)
        th = ((out + sh_out) / (e + sh_out)).astype(np.float32)
        e = np.bincount(j, weights=g * th[i], minlength=n)
        sh_in = gamma_shape(inn, e)
        ph = ((inn + sh_in) / (e + sh_in)).astype(np.float32)
        if m is not None:
            lam = th[i[nz]] * ph[j[nz]] * h[nz]
            beta = _newton_beta(float(np.dot(lam.astype(float), m[nz])), m_e, m_max, beta)
        cur = np.r_[beta, math.log(sh_out), math.log(sh_in), np.log(np.maximum(np.r_[a, r], 1e-12))]
        if prev is not None and np.abs(cur - prev).max() < TOL:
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


def rate(f, i, j, base, k_bin, m):
    h = f["a"][base // pb.F4_NR] * f["r"][base % pb.F4_NR] * f["k"][k_bin]
    return f["out"][i].astype(float) * f["in"][j] * h * (1.0 + f["beta"] * m)


# ---- one unit: a graph and one pair partition ----------------------------------------------------


def pair_folds(n_pairs, seed):
    """A9 stream 2."""
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[2])
    return rng.integers(0, FOLDS, n_pairs, dtype=np.uint8)


def _fold(dom, y, train):
    """Both models on the training pairs. train = None reads the whole graph (betas only)."""
    seen = y if train is None else y & train
    s_mat = neighbours(dom, np.flatnonzero(seen))
    m = shared(dom, s_mat)
    q = strata(dom, near_shared(dom, s_mat), train)
    tr = np.arange(len(y)) if train is None else np.flatnonzero(train)
    te = None if train is None else np.flatnonzero(~train)
    edges = np.flatnonzero(y[tr])
    i, j, base, mt = dom.i[tr], dom.j[tr], dom.base[tr], m[tr]
    out, ll = {}, {}
    for name, kb, nk in (("1", dom.lb, N_LAT), ("2", dom.lb * N_STRATA + q, N_LAT * N_STRATA)):
        for arm in ("0", "b"):
            f = fit_rate(i, j, base, kb[tr], nk, edges, dom.n, m=mt if arm == "b" else None)
            if arm == "b":
                out["beta" + name] = f["beta"]
            if te is not None:
                mu = rate(f, dom.i[te], dom.j[te], dom.base[te], kb[te], m[te])
                gain = np.where(y[te], np.log(np.maximum(mu, 1e-12)), 0.0) - mu
                ll[name + arm] = np.bincount(
                    dom.block[dom.i[te]], weights=gain, minlength=t3.N_BLOCKS
                )
    if te is not None:
        out["gain1"] = ll["1b"] - ll["10"]
        out["gain2"] = ll["2b"] - ll["20"]
        out["gain_s"] = ll["20"] - ll["10"]
    return out


def score_unit(dom, rows, seed):
    """{beta1, beta2 (fold means), gain1, gain2, gain_s (nats, summed over folds), *_blocks, beta*_full}."""
    y = np.zeros(len(dom.key), bool)
    y[rows] = True
    fold = pair_folds(len(y), seed)
    parts = [_fold(dom, y, fold != f) for f in range(FOLDS)]
    full = _fold(dom, y, None)
    u = {"seed": int(seed), "edges": int(y.sum())}
    for b in ("beta1", "beta2"):
        u[b] = math.fsum(p[b] for p in parts) / FOLDS
        u[b + "_full"] = full[b]
    for g in ("gain1", "gain2", "gain_s"):
        blocks = sum(p[g] for p in parts)
        u[g] = float(blocks.sum())
        u[g + "_blocks"] = [float(x) for x in blocks]
    return u


# ---- planted worlds: H01 positions and degree marginals, never its edges --------------------------


def kernel_of(lat):
    sigma, lam, rho = KERNEL
    return (np.exp(-(lat**2) / (2 * sigma**2)) + rho * np.exp(-lat / lam)) / (1 + rho)


def _offset_kernel(dom, strength, rng):
    """The look-alike: each neuron's axon field sits off its cell body and has its own width, so neighbours in space
    pick the same targets with NO partner rule. strength 1 = 30 um SD per tangential axis, 0.3 log-width SD."""
    off = rng.normal(0.0, 30.0 * strength, (dom.n, 2))
    sd = 0.3 * strength
    width = np.exp(rng.normal(0.0, sd, dom.n) - sd**2 / 2)
    out = np.empty(len(dom.key), np.float32)
    for a in range(0, len(out), CHUNK):
        i, j = dom.i[a : a + CHUNK], dom.j[a : a + CHUNK]
        d = dom.xyz[j] - dom.xyz[i]
        nrm = dom.normal[i]
        u = d[:, 1] * nrm[:, 0] - d[:, 0] * nrm[:, 1] - off[i, 0]
        out[a : a + CHUNK] = kernel_of(np.hypot(u, d[:, 2] - off[i, 1]) / width[i])
    return out


def base_probability(dom, out_deg, in_deg, strength, rng):
    """No partner rule: kernel x pathway amplitude x depth, with unit factors matched to the degree marginals."""
    k = kernel_of(dom.lat_um) if strength == 0 else _offset_kernel(dom, strength, rng)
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


def draw_world(dom, out_deg, in_deg, seed, beta=0.0, strength=0.0, sweeps=8, blocks=10):
    """Rows of a planted graph (A9 stream 1). beta > 0: block Gibbs on p * (1 + beta m), the unit factors re-tuned
    each sweep so the expected degrees stay those of beta = 0 (else hubs run away)."""
    rng = np.random.default_rng(np.random.SeedSequence(seed).spawn(3)[1])
    p = base_probability(dom, out_deg, in_deg, strength, rng)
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
