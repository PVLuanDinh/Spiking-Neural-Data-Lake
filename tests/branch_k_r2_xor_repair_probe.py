"""Branch K r2 re-read companion (report-only, dev): the xor S_B auxiliary LP and an exact
band-row repair attempt of its y (not in the build)."""

import sys

sys.path[:0] = ["src", "tests"]
from fractions import Fraction  # noqa: E402

import numpy as np  # noqa: E402
from scipy.optimize import linprog  # noqa: E402
from test_g9_posed_actor import _bind  # noqa: E402

from snn_data_lake.engine.brain import make_brain  # noqa: E402
from snn_data_lake.growth import capacity_certificate as cc  # noqa: E402
from snn_data_lake.readout.posed_problem import canonical_out_w_max  # noqa: E402
from snn_data_lake.readout.taught_problems import PROBLEMS  # noqa: E402
from snn_data_lake.substrate import home  # noqa: E402

with home.throwaway_home():
    home.require_isolated_home()
    b = make_brain(seed=0, persist=True)
    _bind(b, problem_id="ii.xor", origin="constructed", arm="RSTDP_D")
    a = b._g9_actors["ii.xor"]
    L = a.reader.learner
    eps = list(next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1))))
    codes = [
        list(c) for c in a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])["keys"]
    ]
    ys = [L.responses.index(ep[-1].label) for ep in eps]
    n_lab = len(L.neurons)
    psp = np.array([[L._psp(L.t_post - t) for t in c] for c in codes])
    e_rows = [cc._eligibility_rows(L, k, codes) for k in range(n_lab)]
    w0 = np.array([list(n.w) for n in L.neurons])
    w_max = canonical_out_w_max(n_lab, L.seed)
    signs = cc.cone_signs("RSTDP_D", ys, n_lab)
    print("ys", ys, "signs", signs, "n_lab", n_lab, "w_max", w_max, "max|w0|", np.abs(w0).max())
    g_rows = [e @ psp.T for e in e_rows]
    base = psp @ w0.T
    rows, deltas = cc._cone_rows(base, g_rows, ys, signs)
    print("rows\n", rows, "\ndeltas", deltas)
    flat = [s for k in range(n_lab) for s in signs[k]]
    T = float(L.neurons[0].lr) * max(np.abs(g).max() for g in g_rows)
    sb = cc._bounded_system(rows, deltas, T, e_rows, w0, w_max, signs)
    A = sb["A"]
    print("S_B rows", A.shape)
    opts = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9}
    y, src = cc._bounded_check(sb, flat, opts)
    print("cert", src)
    # exact-arithmetic feasibility of the margin rows alone: solve for d analytically
    np.save("/tmp/bk2/rows.npy", rows)
    np.save("/tmp/bk2/deltas.npy", deltas)
    np.save("/tmp/bk2/E0.npy", e_rows[0])
    np.save("/tmp/bk2/w0.npy", w0)
    print("T", T)
    pass


# DEV PROBE (report only): exact repair of the S_B candidate with band rows
def repair(sb, flat, e_rows, nc, n_lab, yf):
    A = sb["A"]
    nr_items = rows.shape[0]
    y = [Fraction(v) for v in yf]
    # band row index map: rows after items come in (+row, -row) pairs per (k, i) with moving E
    # column
    band = []
    for k in range(n_lab):
        e = np.asarray(e_rows[k], float)
        if all(s == "zero" for s in signs[k]):
            continue
        for i in range(e.shape[1]):
            if e[:, i].any():
                band.append((k, i))
    assert nr_items + 2 * len(band) == A.shape[0]
    Af = [[Fraction(float(v)) for v in r] for r in A]
    resid = [
        sum((Af[r][j] * y[r] for r in range(len(y)) if y[r]), Fraction(0))
        for j in range(A.shape[1])
    ]
    for k in range(n_lab):
        idx = [n for n, (kk, i) in enumerate(band) if kk == k]
        if not idx:
            continue
        cols = list(range(k * nc, (k + 1) * nc))
        u = []
        for j in cols:
            kind, r = flat[j], resid[j]
            tgt = (
                Fraction(0)
                if (kind == "free" or (kind == "pos" and r < 0) or (kind == "neg" and r > 0))
                else r
            )
            u.append(tgt - r)
        if not any(u):
            continue
        # pick nc lines whose E columns are independent (greedy by float rank)
        E = np.asarray(e_rows[k], float)
        chosen = []
        for n in idx:
            i = band[n][1]
            trial = chosen + [n]
            if np.linalg.matrix_rank(E[:, [band[m][1] for m in trial]]) == len(trial):
                chosen = trial
            if len(chosen) == nc:
                break
        M = [[Fraction(float(E[x, band[m][1]])) for m in chosen] for x in range(nc)]
        # exact Gauss solve M z = u
        aug = [M[x] + [u[x]] for x in range(nc)]
        for c in range(nc):
            p = next(r for r in range(c, nc) if aug[r][c] != 0)
            aug[c], aug[p] = aug[p], aug[c]
            for r in range(nc):
                if r != c and aug[r][c] != 0:
                    f = aug[r][c] / aug[c][c]
                    aug[r] = [a - f * b for a, b in zip(aug[r], aug[c], strict=False)]
        z = [aug[c][nc] / aug[c][c] for c in range(nc)]
        for m, zz in zip(chosen, z, strict=False):
            if zz > 0:
                y[nr_items + 2 * m] += zz
            elif zz < 0:
                y[nr_items + 2 * m + 1] += -zz
    return y


a_ub, b_ub, a_eq, b_eq = [], [], [np.ones(A.shape[0])], [1.0]
for j, kind in enumerate(flat):
    col = A[:, j]
    if kind == "pos":
        a_ub.append(-col)
        b_ub.append(0.0)
    elif kind == "neg":
        a_ub.append(col)
        b_ub.append(0.0)
    elif kind == "free":
        a_eq.append(col)
        b_eq.append(0.0)
r = linprog(
    np.array([float(v) for v in sb["b"]]),
    A_ub=np.array(a_ub),
    b_ub=b_ub,
    A_eq=np.array(a_eq),
    b_eq=b_eq,
    bounds=(0, None),
    method="highs",
    options=opts,
)
print("aux LP status", r.status, "b.y", r.fun)
nc = len(ys)
yr = repair(sb, flat, e_rows, nc, n_lab, [max(0.0, v) for v in r.x])
ok = cc.check_bounded_farkas(A, sb["b"], flat, yr)
print(
    "repaired certificate exact:",
    ok,
    "support",
    sum(1 for v in yr if v),
    "b.y",
    float(sum(Fraction(bb) * v for bb, v in zip(sb["b"], yr, strict=False) if v)),
)
