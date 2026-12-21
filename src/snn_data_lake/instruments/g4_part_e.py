"""G4 Part E -- T4's wiring half as G4 runs it (g4-wiring-prior.md 3.4; G7's 2.7 in g7-unit-label-gate.md).

G7 owns the scorer and the decision (`instruments/unit_organization.py`: the exact-M sampler, the arms,
Louvain Q, IR1-IR3, the verdicts). G4 supplies the inputs from its Part B record and runs the half. This
module is only that glue: the Part B record -> (kernel, N, M, beta) -> the 2.7 substrate -> IR1/IR2 ->
`t4_wiring_half`. It decides nothing itself and chooses no number the record does not carry.

Gates (2.14 A13; G7 2.7; amendment 2026-10-04 D22). Every one REFUSES, none is repaired:
  - the record must be a Part B tangential record (`wiring_prior._check`), not planted, with a READ verdict
    (not REFUSED*), a global kernel (`keep` != "pooled": G7 amendment (k) 3(b)), a measured pooled
    `density_per_mm2` and `dbar` -- "if that number is absent, T4 waits";
  - N = the smallest of N_CHOICES whose sheet side is at least SIDE_SIGMAS x the record's tangential sigma;
    none -> REFUSED (no larger N is improvised);
  - M = round(N x dbar / 2), the same in every arm; beta = the record's Part B2 beta, or 0.0 with the
    shared-partner clause reported untested (`beta_fallback`).
Substrate: `place_labeled` cortex units in ONE map cell at the record's pooled density; units in layers
CONN_PROB has no population for (L1, white matter) are dropped (D22: dbar's population is L2-L6), so
the kept units sit at the L2-L6 share of the density. IMPOSED's fixed columns of 8 tile the sheet by x
strips, then y, in groups of 8. Choices G7 2.7 leaves open are named in DESIGN choices below and in the
DRAFT amendment specs/022-unified-brain-arc/evidence/g4-part-e/PART-E-AMENDMENT-DRAFT-1221.md.

No Brain, no lake, no H01 file. Bare invocation is the self-check (synthetic record, no arm is run).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g4_part_e        (self-check)
"""

import math
import sys

import numpy as np

from snn_data_lake.gates.unit_label_gate import require_admissible
from snn_data_lake.growth.placement import place_labeled
from snn_data_lake.growth.wiring_prior import (
    LayerNotModelled,
    RecordRefused,
    _check,
    kernel_shape,
    population,
    xy,
)
from snn_data_lake.instruments import unit_organization as U
from snn_data_lake.instruments.g4_part_d import SITE  # the cortex cell G3's self-check uses

#: G7 2.7: N is the smallest of these whose sheet side is >= SIDE_SIGMAS x the tangential sigma.
N_CHOICES = (1000, 2000, 4000)
SIDE_SIGMAS = 6.0
#: G7 2.7: IMPOSED's fixed spatial columns hold k = 8 units (the engine's column size, T1's COL(8)).
COLUMN_K = 8
#: IMPOSED secondary (2026-12-21, C+D): k* = the smallest divisor of N >= COLUMN_K with k* - 1 >=
#: K_STAR_FACTOR x dbar. The factor 2 is CHOSEN (at most about half of a column's pairs wired, so the
#: rule still chooses inside a column), disclosed, not derived. k* never decides the primary red.
K_STAR_FACTOR = 2.0
#: DESIGN choice (draft amendment item 3): IR1's planted block model, the 2.12 measured shape.
IR_BLOCKS, IR_BETWEEN = 20, 0.2
#: G7 2.10 seed blocks: dev, confirmatory; Louvain restarts stay unit_organization.LOUVAIN_SEEDS.
DEV_SEEDS = tuple(range(13200, 13208))
CONFIRMATORY_SEEDS = tuple(range(13210, 13218))
#: G4's own block for the generator's development and reds (g4-wiring-prior.md 3.4); the substrate seed.
SUBSTRATE_SEED = 10598
#: The substrate's problem id (a fixture substrate, never a percept unit).
PROBLEM = "g4_t4"


#: Printed beside every result when the record's dbar is a lower bound (H01's 168 um z slab truncates
#: partners): M = round(N x dbar / 2) is then a lower bound too, every arm is sparser than H01.
DBAR_LOWER_LABEL = (
    "dbar is a LOWER BOUND (z-slab truncation): M and every IMPOSED share are lower bounds; "
    "every arm is sparser than H01"
)


#: Reviewer D: IMPOSED's Q is set by the construction (every edge inside a fixed column, so Louvain
#: recovers the columns whatever the rule does). Printed beside every IMPOSED Q.
IMPOSED_Q_NOTE = (
    "report-only: set by the construction; never cite as 'imposed is more modular' or set against "
    "RULE's Q; the comparison that matters is G9's task half"
)


class T4Refused(ValueError):
    """T4's wiring half cannot run on this record: reported, nothing deleted."""


def t4_inputs(record):
    """(kernel, sigma_um, density, dbar, beta, beta_fallback) from a Part B record, or T4Refused."""
    try:
        rec = _check(record)
    except RecordRefused as e:
        raise T4Refused(str(e)) from e
    if rec.get("planted"):
        raise T4Refused("a planted record is a fixture, never T4's input")
    reading = rec.get("reading")
    if not isinstance(reading, str) or reading.startswith(("REFUSED", "NOT")):
        raise T4Refused(f"Part B has no READ record (reading {rec.get('reading')!r})")
    if rec.get("keep") == "pooled":
        raise T4Refused(
            "a pooled Part B record: t4_wiring_half takes one global kernel (G7 (k) 3(b))"
        )
    dens = (rec.get("density_per_mm2") or {}).get("pooled")
    if not (isinstance(dens, float) and math.isfinite(dens) and dens > 0):
        raise T4Refused(f"no measured pooled density_per_mm2: {dens!r}")
    db = (rec.get("dbar") or {}).get("dbar")
    if not (isinstance(db, float) and math.isfinite(db) and db > 0):
        raise T4Refused(f"no dbar in the record: T4 waits (D22), got {db!r}")
    sigma = rec.get("sigma_um")
    if not (isinstance(sigma, float) and math.isfinite(sigma) and sigma > 0):
        raise T4Refused(f"no finite tangential sigma_um: {sigma!r}")
    if rec["dbar"].get("lower_bound") not in (None, True, False):  # PR 123 f4_dbar_by_z
        raise T4Refused(f"dbar lower_bound must be a bool: {rec['dbar'].get('lower_bound')!r}")
    fallback = rec.get("beta_fallback", True) is not False
    beta = 0.0 if fallback else float(rec["beta"])
    return kernel_shape(rec), sigma, dens, db, beta, fallback


def sheet_side_um(n, density_per_mm2):
    """Side of the square sheet holding n units at the density (um): sqrt(area). The disc place_labeled
    draws has diameter 1.128 x this, so the square side is the stricter reading (draft amendment item 1)."""
    return math.sqrt(n / density_per_mm2) * 1000.0


def choose_n(sigma_um, density_per_mm2):
    """The smallest N in N_CHOICES whose sheet side >= SIDE_SIGMAS x sigma; none -> T4Refused."""
    for n in N_CHOICES:
        if sheet_side_um(n, density_per_mm2) >= SIDE_SIGMAS * sigma_um:
            return n
    raise T4Refused(
        f"no N in {N_CHOICES} gives a sheet side >= {SIDE_SIGMAS} x {sigma_um:.1f} um at "
        f"{density_per_mm2:.3g} per mm^2 (largest side {sheet_side_um(N_CHOICES[-1], density_per_mm2):.0f} um)"
    )


def edge_count(n, dbar):
    """M = round(N x dbar / 2) (D22), the same in every arm."""
    return round(n * dbar / 2.0)


def substrate(n, density_per_mm2, seed=SUBSTRATE_SEED):
    """(units, pops): the first n L2-L6 units of the smallest place_labeled cortex batch that holds n of
    them, at the record's density, one cortex map cell (g4_part_d.SITE), centre (0, 0). L1 / white matter units are dropped."""
    total = n
    while True:
        units = place_labeled(
            total,
            unit_ids=range(total),
            region="cortex",
            site=SITE,
            problem_id=PROBLEM,
            batch_id=0,
            seed=seed,
            centre_um=(0.0, 0.0),
            density_per_mm2=density_per_mm2,
        )
        kept = []
        for u in units:
            try:
                kept.append((u, population(u["layer"], u["sign"])))
            except LayerNotModelled:
                continue
        if len(kept) >= n:
            kept = kept[:n]
            labels = [u for u, _ in kept]
            require_admissible(  # G7 admission, as g4_part_d / g4_t2_cascade gate their draws
                labels, resolve_problem=PROBLEM.__eq__, known_unit=lambda uid: False
            )
            return labels, np.array([p for _, p in kept])
        total += n - len(kept)


def columns(positions, k=COLUMN_K):
    """IMPOSED's fixed columns of exactly k units: sort by x into strips of k x ceil(C / s) units
    (C = n // k columns, s = ceil(sqrt(C)) strips), sort each strip by y, cut into groups of k."""
    pos = np.asarray(positions, dtype=float)
    n = len(pos)
    if n % k:
        raise ValueError(f"N = {n} is not a multiple of the column size {k}")
    c = n // k
    strip = k * math.ceil(c / math.ceil(math.sqrt(c)))
    out = np.empty(n, dtype=int)
    by_x = np.argsort(pos[:, 0], kind="stable")
    col = 0
    for s in range(0, n, strip):
        idx = by_x[s : s + strip]
        idx = idx[np.argsort(pos[idx, 1], kind="stable")]
        for g in range(0, len(idx), k):
            out[idx[g : g + k]] = col
            col += 1
    return out


def k_star(n, dbar):
    """The secondary column size k*, or None when no divisor of n qualifies (then the secondary is
    refused, reported)."""
    for k in range(COLUMN_K, n + 1):
        if n % k == 0 and k - 1 >= K_STAR_FACTOR * dbar:
            return k
    return None


def imposed_reading(n, m, k, q):
    """IMPOSED's report at column size k from {arm: Q list}: the wired share s = M / (N (k - 1) / 2),
    its label, and the refusal cause by name (count limit vs too few positive-weight column mates)."""
    pairs = n * (k - 1) // 2
    out = {"k": k, "share": m / pairs}
    if "IMPOSED" not in q:
        out["state"] = "REFUSED"
        out["cause"] = (
            f"count limit: M = {m} > N(k - 1)/2 = {pairs}"
            if m > pairs
            else "too few positive-weight column mates"
        )
        return out
    out["state"] = "SCORED"
    out["q"] = {a: q[a] for a in ("IMPOSED", "IMPOSED-RANDOM") if a in q}
    out["q_note"] = IMPOSED_Q_NOTE
    if out["share"] > 0.5:
        out["label"] = (
            "near-complete columns: more than half of each column's pairs are wired; at s = 1 "
            "every pair is, and IMPOSED is the same graph as IMPOSED-RANDOM"
        )
    return out


def run(record, *, seeds=DEV_SEEDS, louvain_seeds=U.LOUVAIN_SEEDS, n=None):
    """T4's wiring half on a Part B record. Returns a dict: inputs, the IR results, and G7's
    t4_wiring_half output; `state` is REFUSED (with `why`) or SCORED. `n` overrides N for fixture
    tests only; a run with an override is marked `fixture` and never a reading."""
    out = {"seeds": list(seeds), "fixture": n is not None}
    try:
        kernel, sigma, dens, db, beta, fallback = t4_inputs(record)
        n_run = n if n is not None else choose_n(sigma, dens)
    except T4Refused as e:
        return dict(out, state="REFUSED", why=str(e))
    m = edge_count(n_run, db)
    units, pops = substrate(n_run, dens)
    pos = xy(units)
    out.update(
        n=n_run,
        m=m,
        dbar=db,
        dbar_bound="lower" if record["dbar"].get("lower_bound") is True else None,
        dbar_record_label=record["dbar"].get("label"),  # PR 123's own truncation sentence, carried
        sigma_um=sigma,
        density_per_mm2=dens,
        side_um=sheet_side_um(n_run, dens),
        beta=beta,
        beta_fallback=fallback,
        shared_partner="untested (beta = 0 fallback)" if fallback else "tested",
    )
    ir1 = U.ir1(n_run, m, blocks=IR_BLOCKS, between=IR_BETWEEN, louvain_seeds=louvain_seeds)
    ir2 = U.ir2(n_run, m, louvain_seeds=louvain_seeds)
    out["ir"] = {"ir1_ok": ir1["ok"], "ir1_nmi": ir1["nmi"], "ir2_ok": ir2["ok"]}
    if U.t4_instruments_refuse(ir1, ir2):
        return dict(out, state="REFUSED", why="instrument red IR1 or IR2 failed")
    half = U.t4_wiring_half(
        n_run,
        m,
        xy=pos,
        pops=pops,
        kernel=kernel,
        beta=beta,
        columns=columns(pos),
        seeds=seeds,
        louvain_seeds=louvain_seeds,
    )
    out["half"] = {
        "refused": half["refused"],
        "q": half["q"],
        "rule_credited": half["rule_credited"],
        "verdicts": {k: {"t": v.t, "met": v.met} for k, v in half["verdicts"].items()},
    }
    primary = imposed_reading(n_run, m, COLUMN_K, half["q"])
    if primary["state"] == "REFUSED":
        primary["label"] = (
            f"NOT RUN at the engine's column size 8 ({primary['cause']}): G-R9 (vii) untested at "
            "k = 8, to be reported to the owner by name"
        )
    if out["dbar_bound"] == "lower":  # z-slab truncation (PR 123 section 16, reviewer B)
        out["dbar_label"] = DBAR_LOWER_LABEL
        primary["dbar_lower"] = (
            "refusal holds at the true dbar"
            if primary["state"] == "REFUSED"
            else "share is a lower bound; the true dbar may exceed 7 and refuse k = 8"
        )
    out["imposed_primary"] = primary
    ks = k_star(n_run, db)
    if ks is None:
        out["imposed_secondary"] = {"state": "REFUSED", "cause": "no divisor of N qualifies"}
    elif ks == COLUMN_K:
        out["imposed_secondary"] = {"state": "SAME AS PRIMARY", "k": COLUMN_K}
    else:
        cols = columns(pos, ks)
        kw = {
            "IMPOSED": dict(kernel=kernel, pops=pops, beta=beta, columns=cols),
            "IMPOSED-RANDOM": dict(kernel=lambda d: 1.0, pops=None, beta=0.0, columns=cols),
        }
        q2 = {}
        for name, a in kw.items():
            try:
                q2[name] = [
                    U.modularity(
                        U.sample_exact_m(n_run, m, xy=pos, seed=s, **a), n_run, louvain_seeds
                    )
                    for s in seeds
                ]
            except U.Infeasible:
                pass
        sec = imposed_reading(n_run, m, ks, q2)
        sec["label"] = f"imposed columns of k* = {ks}, not the engine's column size; never decides"
        if out["dbar_bound"] == "lower":
            sec["dbar_lower"] = "k* is sized on a lower bound: the 2 x dbar cap may not hold"
        out["imposed_secondary"] = sec
    if half["rule_credited"] is None:
        return dict(out, state="REFUSED", why=f"arm(s) refused: {half['refused']}")
    return dict(out, state="SCORED")


def synthetic_record(**over):
    """A Part B-shaped READ record for the self-check and tests: NOT planted-marked so the gates can be
    exercised, but every number is made up (T3's 3-D widths, Dec 5's 2.7e4 projection); never a reading."""
    rec = {
        "source": "part_b",
        "frame": "tangential",
        "reading": "PASS",
        "keep": "global",
        "a": 1.0,
        "sigma_um": 42.76,
        "c": 1.0,
        "lambda_um": 104.27,
        "density_per_mm2": {"pooled": 2.7e4},
        "dbar": {"dbar": 8.0},
        "beta": 0.0,
        "beta_fallback": True,
    }
    rec.update(over)
    return rec


def main(argv=None):
    """Self-check: the refusals, N / M / column derivation on a synthetic record (no arm is scored)."""
    rec = synthetic_record()
    _, sigma, dens, db, beta, fallback = t4_inputs(rec)
    assert (beta, fallback) == (0.0, True)
    assert choose_n(sigma, dens) == 2000  # side 192 um at 1000 < 6 x 42.76 = 257 <= 272 um at 2000
    assert edge_count(2000, db) == 8000
    for bad in (
        {"source": "t3"},
        {"planted": True},
        {"reading": "REFUSED_FRAME"},
        {"keep": "pooled"},
        {"density_per_mm2": {}},
        {"dbar": None},
    ):
        try:
            t4_inputs(synthetic_record(**bad))
        except T4Refused:
            continue
        raise AssertionError(f"{bad} was accepted")
    try:
        choose_n(sigma, 1.1e5)
    except T4Refused:
        pass
    else:
        raise AssertionError("N refusal did not fire at 1.1e5 per mm^2")
    units, pops = substrate(64, dens)
    assert len(units) == 64 and len(pops) == 64
    cols = columns(xy(units))
    assert np.all(np.bincount(cols) == COLUMN_K)
    print("g4_part_e self-check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
