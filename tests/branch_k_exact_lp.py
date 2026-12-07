"""DEV TOOL (branch K, A+B 2026-12-07 05:47Z): an exact rational LP for small cone systems, used for
the ii.xor fixture read only. Kept under tests/, not as a src module (AGENTS.md "Adding a module").
NOT wired into the growth loop or into `diagnose_posed`; it does not
scale (dense Fraction tableau) and exists to decide one near-degenerate case exactly.

`exact_lp_max(A, b, g, kinds)` maximises g.z subject to A z <= b with per-coordinate sign kinds
(pos z >= 0, neg z <= 0, free, zero z = 0). It solves the dual (rows = coordinates, so small) by a
two-phase tableau simplex with Bland's rule in Fractions and returns the primal z read from the
final
reduced costs and the dual y, both checked exactly by the caller-facing helpers.
"""

from fractions import Fraction


def _canonical(kinds):
    """Canonical columns: (original index, sign) per variable x >= 0, z_j = sum sign x."""
    cols = []
    for j, kind in enumerate(kinds):
        if kind == "pos":
            cols.append((j, 1))
        elif kind == "neg":
            cols.append((j, -1))
        elif kind == "free":
            cols += [(j, 1), (j, -1)]
        elif kind != "zero":
            raise ValueError(f"unknown sign kind {kind!r}")
    return cols


def _pivot(t, obj, p, q):
    row = t[p]
    piv = row[q]
    if piv != 1:
        t[p] = row = [v / piv for v in row]
    for r in range(len(t)):
        if r != p:
            f = t[r][q]
            if f:
                t[r] = [a - f * b if b else a for a, b in zip(t[r], row, strict=False)]
    f = obj[q]
    if f:
        obj[:] = [a - f * b if b else a for a, b in zip(obj, row, strict=False)]


def _simplex(t, obj, basis, allowed):
    """Minimise: obj holds reduced costs (last entry = -objective). Bland's rule. Returns 'optimal'
    or
    'unbounded'. Columns outside `allowed` never enter."""
    while True:
        q = next((j for j in allowed if obj[j] < 0), None)
        if q is None:
            return "optimal"
        best, p = None, None
        for r, row in enumerate(t):
            if row[q] > 0:
                ratio = row[-1] / row[q]
                if best is None or ratio < best or (ratio == best and basis[r] < basis[p]):
                    best, p = ratio, r
        if p is None:
            return "unbounded"
        _pivot(t, obj, p, q)
        basis[p] = q


def exact_lp_max(a, b, g, kinds):
    """Exact max g.z s.t. a z <= b, z by `kinds`. a: rows of numbers (converted exactly to
    Fractions), b, g: numbers or Fractions. Returns {"status", "value", "z", "y"}; status 'optimal',
    'infeasible'
    (primal; dual unbounded) or 'unbounded_or_infeasible' (dual infeasible)."""
    a = [[Fraction(v) for v in row] for row in a]
    b = [Fraction(v) for v in b]
    g = [Fraction(v) for v in g]
    cols = _canonical(kinds)
    m_rows, n = len(a), len(cols)
    # dual in standard form: rows i (one per canonical x_i): sum_r a'[r][i] y_r - u_i = g'_i
    t, sign = [], []
    for i, (j, s) in enumerate(cols):
        coeff = [s * a[r][j] for r in range(m_rows)]
        rhs = s * g[j]
        sg = -1 if rhs < 0 else 1
        u = [Fraction(0)] * n
        u[i] = Fraction(-sg)
        art = [Fraction(0)] * n
        art[i] = Fraction(1)
        t.append([sg * v for v in coeff] + u + art + [sg * rhs])
        sign.append(sg)
    width = m_rows + 2 * n
    basis = [m_rows + n + i for i in range(n)]
    # phase 1: minimise the artificials
    obj = [Fraction(0)] * (width + 1)
    for i in range(n):
        obj[m_rows + n + i] = Fraction(1)
    for row in t:
        obj = [o - v for o, v in zip(obj, row, strict=False)]
    for i in range(n):
        obj[m_rows + n + i] = Fraction(0)
    _simplex(t, obj, basis, range(m_rows + n))
    if -obj[-1] != 0:
        return {"status": "unbounded_or_infeasible"}
    # drive any artificial left in the basis (at value 0) out, or drop its redundant row
    for p in range(len(t) - 1, -1, -1):
        if basis[p] >= m_rows + n:
            q = next((j for j in range(m_rows + n) if t[p][j] != 0), None)
            if q is None:
                del t[p], basis[p]
                continue
            _pivot(t, obj, p, q)
            basis[p] = q
    # phase 2: minimise b.y
    obj = [Fraction(0)] * (width + 1)
    for r in range(m_rows):
        obj[r] = b[r]
    for p, q in enumerate(basis):
        f = obj[q]
        if f:
            obj = [o - f * v for o, v in zip(obj, t[p], strict=False)]
    if _simplex(t, obj, basis, range(m_rows + n)) == "unbounded":
        return {"status": "infeasible"}
    y = [Fraction(0)] * m_rows
    for p, q in enumerate(basis):
        if q < m_rows:
            y[q] = t[p][-1]
    # primal x_i = reduced cost of u_i (see module text); z_j = sum of signed canonical parts
    x = [obj[m_rows + i] for i in range(n)]
    z = [Fraction(0)] * len(kinds)
    for (j, s), xi in zip(cols, x, strict=False):
        z[j] += s * xi
    value = sum((bb * yy for bb, yy in zip(b, y, strict=False) if yy), Fraction(0))
    return {"status": "optimal", "value": value, "z": z, "y": y}


def check_primal(a, b, kinds, z):
    """Exact: z respects its sign kinds and a z <= b on every row."""
    for v, kind in zip(z, kinds, strict=False):
        if (kind == "pos" and v < 0) or (kind == "neg" and v > 0) or (kind == "zero" and v != 0):
            return False
    for row, bb in zip(a, b, strict=False):
        if sum(
            (Fraction(c) * v for c, v in zip(row, z, strict=False) if v), Fraction(0)
        ) > Fraction(bb):
            return False
    return True


def _full_band_rows(e_rows, w0, w_max, signs, nc):
    """Every (k, i) band row, constant rows included (no reduction): the reduction's control."""
    import numpy as np

    n_lab = len(signs)
    a, b = [], []
    for k in range(n_lab):
        e = np.asarray(e_rows[k], float)
        moving = any(s != "zero" for s in signs[k])
        for i in range(e.shape[1]):
            row = np.zeros(n_lab * nc)
            if moving:
                row[k * nc : (k + 1) * nc] = e[:, i]
            w = Fraction(float(w0[k][i]))
            a += [list(row), list(-row)]
            b += [Fraction(float(w_max)) - w, Fraction(float(w_max)) + w]
    return a, b


def exact_cone_read(*, w0, e_rows, psp, ys, signs, lr, w_max, reduce=True):
    """Decide the branch K questions exactly on one small system (r2 sec 13 definitions):
    step 1 (no band, margin cap 1): max m over the cone; m* <= 0 -> CAPACITY_IN_CONE with the exact
    dual passed through check_cone_farkas; else a strict witness. Band: max m over S_B's band rows;
    m* >= T -> an exact witness (|w| <= w_max and margin m* verified in Fractions; the caller's real
    read decides SEPARABLE_IN_CONE); m* < T -> CAPACITY_IN_BAND with the exact dual passed through
    check_bounded_farkas on S_B at T."""
    import numpy as np

    from snn_data_lake.growth import capacity_certificate as cc

    n_lab, nc = len(signs), len(ys)
    psp = np.asarray(psp, float)
    w0 = np.asarray(w0, float)
    g_rows = [np.asarray(e_rows[k], float) @ psp.T for k in range(n_lab)]
    base = psp @ w0.T
    rows, deltas = cc._cone_rows(base, g_rows, ys, signs)
    flat = [s for k in range(n_lab) for s in signs[k]]
    d1 = float(lr) * max(float(np.abs(g).max()) for g in g_rows)
    threshold = max(d1, cc.READER["margin_floor"] * float(max(np.abs(psp).max(), 1e-300)))
    kinds = flat + ["free"]
    out = {"T": threshold, "flat": flat}
    # step 1
    a1 = [list(-r) + [1.0] for r in rows] + [[0.0] * len(flat) + [1.0]]
    b1 = [Fraction(float(d)) for d in deltas] + [Fraction(1)]
    g = [0] * len(flat) + [1]
    r1 = exact_lp_max(a1, b1, g, kinds)
    out["step1"] = r1["status"]
    if r1["status"] != "optimal":
        return {**out, "kind": "UNRESOLVED", "why": f"exact step 1 {r1['status']}"}
    out["m_cone"] = r1["value"]
    assert check_primal(a1, b1, kinds, r1["z"])
    if r1["value"] <= 0:
        lam = r1["y"][: len(rows)]
        matrix = np.vstack(
            [np.hstack([rows, deltas[:, None]]), np.eye(1, len(flat) + 1, len(flat))]
        )
        y = lam + [Fraction(0)]
        if cc.check_cone_farkas(matrix, flat + ["pos"], y):
            return {
                **out,
                "kind": "CAPACITY_IN_CONE",
                "farkas": y,
                "support": sum(1 for v in y if v),
            }
        return {**out, "kind": "UNRESOLVED", "why": "exact dual failed check_cone_farkas"}
    out["cone_witness_c"] = r1["z"][:-1]
    # band
    if reduce:
        sb0 = cc._bounded_system(rows, deltas, 0.0, e_rows, w0, w_max, signs)
        if sb0 is None:
            return {**out, "kind": "UNRESOLVED", "why": cc.OVER_BAND_START}
        band_a = [list(r) for r in sb0["A"][len(rows) :]]
        band_b = sb0["b"][len(rows) :]
    else:
        band_a, band_b = _full_band_rows(e_rows, w0, w_max, signs, nc)
    a2 = [list(-r) + [1.0] for r in rows] + [list(r) + [0.0] for r in band_a]
    b2 = [Fraction(float(d)) for d in deltas] + list(band_b)
    r2 = exact_lp_max(a2, b2, g, kinds)
    out["band"] = r2["status"]
    if r2["status"] != "optimal":
        return {**out, "kind": "UNRESOLVED", "why": f"exact band LP {r2['status']}"}
    assert check_primal(a2, b2, kinds, r2["z"])
    out["m_band"] = r2["value"]
    c = r2["z"][:-1]
    w = [
        [
            Fraction(float(w0[k][i]))
            + sum(
                (
                    c[k * nc + x] * Fraction(float(e_rows[k][x][i]))
                    for x in range(nc)
                    if c[k * nc + x]
                ),
                Fraction(0),
            )
            for i in range(len(w0[k]))
        ]
        for k in range(n_lab)
    ]
    out["max_abs_w"] = max(abs(v) for row in w for v in row)
    if r2["value"] >= Fraction(threshold):
        assert out["max_abs_w"] <= Fraction(float(w_max))
        return {**out, "kind": "WITNESS_IN_BAND", "weights": w, "margin": r2["value"]}
    lam = r2["y"]
    if reduce:
        sb = cc._bounded_system(rows, deltas, threshold, e_rows, w0, w_max, signs)
        ok = cc.check_bounded_farkas(sb["A"], sb["b"], flat, lam)
    else:
        t = Fraction(float(threshold))
        bt = [Fraction(float(d)) - t for d in deltas] + list(band_b)
        at = [list(-r) for r in rows] + band_a
        ok = cc.check_bounded_farkas(at, bt, flat, lam)
    if ok:
        return {
            **out,
            "kind": "CAPACITY_IN_BAND",
            "farkas_band": lam,
            "support": sum(1 for v in lam if v),
        }
    return {**out, "kind": "UNRESOLVED", "why": "exact dual failed check_bounded_farkas"}
