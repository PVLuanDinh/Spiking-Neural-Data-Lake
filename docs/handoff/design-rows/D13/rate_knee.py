"""D13 rate_knee: the accuracy-vs-spike-rate comparator (row-folder harness; PREREG f37ea24706da).

NOT SNDL source (A1.6): a ticket harness beside D3, like SHOWCASE-EXP's e2_run.py. It never builds
a Brain, never touches the lake and never reads the SHD test file. It imports `paired_t` from src
(A1.6) and D3's seq_design.py by path, with its sha asserted (A5).

What decides (A2.2, A3, A4): ONLY the matched-rate comparator.
  matched()   one arm's matched value v = a_arm - a_A(r_arm) against the constant-level incumbent
              A, with LB = v - h^2 c_concave / 8 and UB = v + h^2 c_convex / 8 from a LOCAL
              quadratic on the 3 + 3 levels around r_arm (one-sided 95 % curvature bounds from
              KNOWN per-point SEs). Refusals: fewer than 3 levels per side; a gap > 0.0274 in the
              window; lack of fit (chi2_3 > 11.345); a bound > 1.0 pp.
  two_arm()   per-seed LB(M) - UB(T) and its SE; refused if either arm is refused (A4.1).
  cell()      a cell is refused only when fewer than 4 seeds survive (A4.3).
  control_reading()  the global-shift control is VOID below 80 % computed (A4.5).
The knee (branch / curve_exists / knee / knee_ci) is DESCRIPTIVE ONLY (A2.2): it decides nothing.
"""

import hashlib
import importlib.util
import math
import os

import numpy as np
from scipy import stats
from snn_data_lake.instruments.paired_contrast import paired_t

Z95 = 1.645
CHI2_3_99 = 11.345
MAX_CORR = 1.0  # pp
PER_SIDE = 3
GAP = 0.0274  # spikes / unit / tick
N_MIN = 4
CONTROL_MIN_COMPUTED = 0.80
SEQ_DESIGN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "D3", "seq_design.py")
SEQ_DESIGN_SHA12 = "0fbdedf730f6"  # D3 seq_design.py, pinned by A5 / D-381
KNEE_LABEL = "DESCRIPTIVE: not separable from smooth concavity"


class Refused(ValueError):
    pass


# --- the decision: the matched-rate comparator ---
def _local_quad(pts, r0, sigma):
    x = np.array([p[0] for p in pts]) - r0
    y = np.array([p[1] for p in pts])
    X = np.stack([np.ones_like(x), x, x * x], axis=1)
    V = np.linalg.inv(X.T @ X)
    beta = V @ X.T @ y
    chi2 = float(np.sum(((y - X @ beta) / sigma) ** 2))
    return 2.0 * beta[2], 2.0 * sigma * math.sqrt(V[2, 2]), chi2


def matched(levels, r, a, *, se=None, neuter=False):
    """One arm's matched value against A's constant-THR levels [(rate, acc[, se])] for ONE seed
    (A3.1, A4.1)."""
    pts = sorted((float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else se) for p in levels)
    below = [p for p in pts if p[0] <= r]
    above = [p for p in pts if p[0] > r]
    if len(below) < PER_SIDE or len(above) < PER_SIDE:
        return {"refused": "fewer than 3 levels per side"}
    win = below[-PER_SIDE:] + above[:PER_SIDE]
    if any(win[i][0] - win[i - 1][0] > GAP + 1e-9 for i in range(1, len(win))):
        return {"refused": "gap > 0.0274"}
    if any(p[2] is None for p in win):
        raise Refused("per-point SE missing")
    sigma = float(np.mean([p[2] for p in win]))
    lo, hi = below[-1], above[0]
    h = hi[0] - lo[0]
    w = (r - lo[0]) / h
    c, c_se, chi2 = _local_quad(win, r, sigma)
    if chi2 > CHI2_3_99:
        return {"refused": "lack of fit"}
    c_cc = max(0.0, -(c - Z95 * c_se))
    c_cx = max(0.0, c + Z95 * c_se)
    corr_lb = 0.0 if neuter else h * h * c_cc / 8.0
    corr_ub = 0.0 if neuter else h * h * c_cx / 8.0
    if corr_lb > MAX_CORR or corr_ub > MAX_CORR:
        return {"refused": "bias bound > 1.0 pp"}
    v = a - (lo[1] + (hi[1] - lo[1]) * w)
    return {
        "v": v,
        "lb": v - corr_lb,
        "ub": v + corr_ub,
        "se": sigma * math.sqrt(1 + (1 - w) ** 2 + w**2),
        "c": c,
        "c_se": c_se,
        "h": h,
    }


def two_arm(levels, m_point, t_point, *, se=None, neuter=False):
    """Per-seed LB(M) - UB(T) (A4.1). m_point / t_point = (rate, acc). Refused if either arm is
    refused."""
    m = matched(levels, *m_point, se=se, neuter=neuter)
    if "refused" in m:
        return {"refused": "M: " + m["refused"]}
    t = matched(levels, *t_point, se=se, neuter=neuter)
    if "refused" in t:
        return {"refused": "T: " + t["refused"]}
    return {"value": m["lb"] - t["ub"], "se": math.hypot(m["se"], t["se"])}


def cell(values):
    """A4.3: a cell is refused only when fewer than N_MIN seeds survive (None = a refused seed)."""
    kept = [v for v in values if v is not None]
    return {
        "refused": len(kept) < N_MIN,
        "n": len(kept),
        "values": kept,
        "refused_frac": 1 - len(kept) / len(values) if values else 1.0,
    }


def control_reading(*, computed, readings, accepted_any):
    """A4.5: the global-shift control is VOID below 80 % computed; RED if any held-out level is
    accepted."""
    frac = computed / readings if readings else 0.0
    state = "VOID" if frac < CONTROL_MIN_COMPUTED else ("RED" if accepted_any else "PASS")
    return {"state": state, "computed_frac": frac}


# --- D3's stopping rule (A4.4, A5), never copied ---
def load_seq_design(path=SEQ_DESIGN, sha12=SEQ_DESIGN_SHA12):
    with open(path, "rb") as f:
        got = hashlib.sha256(f.read()).hexdigest()[:12]
    if got != sha12:
        raise Refused(f"seq_design sha {got} != pinned {sha12}")
    spec = importlib.util.spec_from_file_location("d3_seq_design", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def seq_accepts(sd, values, n_cap, *, delta, sigma_plan, alpha=0.025):
    """Apply seq_design's looks, boundaries, t->z map and non-binding futility to per-seed values
    (None = refused).

    The t->z line z = Phi^-1(F_t(t; n-1)) is seq_design.simulate's mapping restated for ONE campaign
    (seq_design
    exposes no single-campaign function). A look whose cell is refused (< 4 survivors) is skipped
    and the cell is read
    at the next look; t uses the survivors, the boundary uses the look's planned n_k (disclosed
    approximation).
    Returns (efficacy, crossed_ignoring_futility).
    """
    ns = sd.looks(n_cap)
    cs = sd.boundaries(ns, alpha)
    crossed, futile = None, None
    for k, n in enumerate(ns):
        c = cell(values[:n])
        if c["refused"]:
            continue
        t = paired_t(c["values"])
        z = stats.norm.ppf(stats.t.cdf(t, c["n"] - 1))
        if crossed is None and z >= cs[k]:
            crossed = k
        if (
            futile is None
            and crossed is None
            and k < len(ns) - 1
            and sd.mde(n, sigma_plan, alpha) <= delta
            and np.mean(c["values"]) < 0
        ):
            futile = k
    eff = crossed is not None and (futile is None or crossed < futile)
    return eff, crossed is not None


# --- DESCRIPTIVE knee (A2.2): never a decision ---
def branch(params, rates, accs, *, chance):
    """Section 3.1 refusals; returns the indices of the rate-limited branch (rate <= rate at max
    accuracy)."""
    rho = stats.spearmanr(params, rates)[0]
    if not np.isfinite(rho) or abs(rho) < 0.9:
        raise Refused("the operating parameter does not move the rate (|Spearman| < 0.9)")
    if max(accs) < chance + 10:
        raise Refused("max accuracy below chance + 10 pp")
    peak = max(range(len(accs)), key=lambda i: (accs[i], -rates[i]))
    return sorted((i for i in range(len(rates)) if rates[i] <= rates[peak]), key=lambda i: rates[i])


def _pava(y):
    blocks = [[v, 1] for v in y]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] > blocks[i + 1][0]:
            w = blocks[i][1] + blocks[i + 1][1]
            blocks[i : i + 2] = [
                [(blocks[i][0] * blocks[i][1] + blocks[i + 1][0] * blocks[i + 1][1]) / w, w]
            ]
            i = max(0, i - 1)
        else:
            i += 1
    return np.array([v for v, w in blocks for _ in range(w)])


def _chord(r, a):
    o = np.argsort(r)
    x, f = np.asarray(r)[o], _pava(np.asarray(a)[o])
    if f[-1] <= f[0]:
        return 0.0, None
    d = (f - f[0]) / (f[-1] - f[0]) - (x - x[0]) / (x[-1] - x[0])
    i = int(np.argmax(d))
    return float(d[i]), float(x[i]), i, len(x)


def curve_exists(r, a, rng, perms=10000):
    rho = stats.spearmanr(r, a)[0]
    null = np.array([stats.spearmanr(r, rng.permutation(a))[0] for _ in range(perms)])
    p = float((np.sum(null >= rho) + 1) / (perms + 1))
    return {"rho": float(rho), "p": p, "exists": p < 0.05}


def knee(r, a, *, se, rng, null_reps=2000):
    """Chord-distance knee on the isotonic fit, its linear-null test (section 3.3), labelled
    DESCRIPTIVE."""
    r, a, se = (np.asarray(v, dtype=float) for v in (r, a, se))
    out = _chord(r, a)
    if out[1] is None:
        return {
            "label": KNEE_LABEL,
            "D": 0.0,
            "r_star": None,
            "state": "NO CURVE (flat isotonic fit)",
        }
    D, r_star, i, n = out
    lin = np.polyval(np.polyfit(r, a, 1), r)
    null = np.array(
        [_chord(r, lin + rng.standard_normal(len(r)) * se)[0] for _ in range(null_reps)]
    )
    state = (
        "CENSORED (edge)"
        if i in (0, n - 1)
        else ("beyond linear null" if D > np.quantile(null, 0.95) else "within linear null")
    )
    return {
        "label": KNEE_LABEL,
        "D": D,
        "r_star": r_star,
        "null_q95": float(np.quantile(null, 0.95)),
        "state": state,
    }


def knee_ci(curves, rng, reps=2000):
    """Pooled curve (mean rate, mean acc per level across seeds) and a seed-bootstrap 95 % CI of r*
    (A2.2)."""
    R = np.array([c[0] for c in curves])
    A = np.array([c[1] for c in curves])
    pooled = _chord(R.mean(0), A.mean(0))
    boots = []
    for _ in range(reps):
        idx = rng.integers(0, len(curves), len(curves))
        k = _chord(R[idx].mean(0), A[idx].mean(0))
        if k[1] is not None:
            boots.append(k[1])
    return {
        "label": KNEE_LABEL,
        "r_star_pooled": pooled[1],
        "ci95": [float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))],
    }


# --- A2.1's standalone SHD design check ---
def obf_t_design(looks, sd, eff, crit, nsim, rng):
    """FPR and power of a t-statistic sequential design with given critical t's (A2.1: re-run at
    200,000)."""
    res = {}
    for name, mu in (("fpr", 0.0), ("power", eff)):
        x = mu + sd * rng.standard_normal((nsim, looks[-1]))
        hit = np.zeros(nsim, dtype=bool)
        for n, c in zip(looks, crit, strict=True):
            xs = x[:, :n]
            t = xs.mean(1) / (xs.std(1, ddof=1) / math.sqrt(n))
            hit |= t >= c
        res[name] = float(hit.mean())
    return res


# --- synthetic world + self-check (delete triggers) ---
GRID = np.array([0.10 + i * 0.0137 for i in range(11)])
SHAPES = {"concave": np.sqrt, "convex": np.square, "linear": lambda u: u}


def curve_at(shape, r, r0=0.04, r1=0.30):
    f = SHAPES[shape]
    u = np.clip((np.asarray(r) - r0) / (r1 - r0), 0, None)
    return 14 + 28.6 * (f(u) - f(0.0)) / (f(1.0) - f(0.0))


def synth_two_arm(shape, delta, rng, se=1.16, seed_sd=3.2, neuter=False):
    """One synthetic seed: A on GRID, M at GRID[4]+0.004 (+delta), T at GRID[6]-0.005; shared seed
    shift."""
    sh = rng.standard_normal() * seed_sd
    lv = [(g, curve_at(shape, g) + sh + rng.standard_normal() * se) for g in GRID]
    rm, rt = GRID[4] + 0.004, GRID[6] - 0.005
    m = (rm, curve_at(shape, rm) + sh + delta + rng.standard_normal() * se)
    t = (rt, curve_at(shape, rt) + sh + rng.standard_normal() * se)
    out = two_arm(lv, m, t, se=se, neuter=neuter)
    return None if "refused" in out else out["value"]


def control_campaign(shape, rng, n=16, se=1.16, seed_sd=3.2, neuter=False, j=5):
    """A2.4 / A4.5: held-out interior level j presented as B against A without it; fixed one-sided t
    at .05."""
    vals, computed = [], 0
    for _ in range(n):
        sh = rng.standard_normal() * seed_sd
        y = curve_at(shape, GRID) + sh + rng.standard_normal(len(GRID)) * se
        lv = [(g, v) for i, (g, v) in enumerate(zip(GRID, y, strict=True)) if i != j]
        m = matched(lv, GRID[j], y[j], se=se, neuter=neuter)
        if "refused" not in m:
            computed += 1
            vals.append(m["lb"])
    c = cell(vals + [None] * (n - len(vals)))
    acc = (not c["refused"]) and paired_t(c["values"]) > stats.t.ppf(0.95, c["n"] - 1)
    return acc, computed, n


def self_check(quick=False, seed=20261106):
    """The delete triggers that can be computed without D3's data (A4.7 (b), (c)) plus the C4
    attribution."""
    rng = np.random.default_rng(seed)
    reps = 200 if quick else 2000
    rep = {}
    c = matched([(0.091, 21.7), (0.290, 42.6)], 0.165, 33.6, se=1.16)
    rep["constructed_case"] = "REFUSED" if "refused" in c else "ACCEPTED-OR-COMPUTED"
    tcrit = stats.t.ppf(0.95, 15)
    for name, delta in (("m_eq_t", 0.0), ("m_plus_3", 3.0)):
        acc = []
        for shape in SHAPES:
            hits = 0
            for _ in range(reps):
                c = cell([synth_two_arm(shape, delta, rng) for _ in range(16)])
                hits += (not c["refused"]) and paired_t(c["values"]) > tcrit
            acc.append(hits / reps)
            rep[f"{name}_{shape}"] = hits / reps
        rep[f"{name}_accept_rate"] = max(acc) if delta == 0 else min(acc)
    for tag, neuter in (("control", False), ("control_neutered", True)):
        accs, comp, tot = [], 0, 0
        for shape in SHAPES:
            a = 0
            for _ in range(reps // 2):
                hit, k, n = control_campaign(shape, rng, neuter=neuter)
                a, comp, tot = a + hit, comp + k, tot + n
            accs.append(a / (reps // 2))
            rep[f"{tag}_{shape}"] = a / (reps // 2)
        rep[f"{tag}_accept_rate"] = max(accs)
        rep[f"{tag}_computed_frac"] = comp / tot
    return rep


if __name__ == "__main__":
    import json

    print(json.dumps(self_check(), indent=1))
