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
  ... -m snn_data_lake.instruments.g4_part_e counted DIR RECORD FIT_WORLDS [WORKERS]   (only on the go)
"""

import datetime
import hashlib
import json
import math
import multiprocessing
import os
import pickle
import subprocess
import sys
from pathlib import Path

import numpy as np

from snn_data_lake.gates.unit_label_gate import require_admissible
from snn_data_lake.growth.placement import place_labeled
from snn_data_lake.growth.wiring_prior import (
    LayerNotModelled,
    RecordRefused,
    _check,
    mixture_shape,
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
#: Reviewer A (2026-12-21): 10598 is EXPOSED (fixtures, tests, the choices made with its geometry in
#: view); the counted read takes a FRESH, keeper-claimed substrate seed. Confirmatory seeds with an
#: exposed substrate seed are refused.
EXPOSED_SUBSTRATE_SEEDS = frozenset({SUBSTRATE_SEED})
#: The counted read's fresh substrate seed (keeper, SEEDS.md line 197, single use, 2026-12-21). Nothing
#: runs on it before the counted read: no test, fixture or dev look.
COUNTED_SUBSTRATE_SEED = 10090
#: Bands Part B's record carries per-band densities for that T4 keeps (L2-L6 = band codes 1..5, D22).
L26_BANDS = (1, 2, 3, 4, 5)
#: PR 123's F4 record source (`score_h01_f4`).
LATERAL_SOURCE = "part_b_lateral"
#: Its frame key (agreed with PR 123's thread, 2026-12-21): F4 is lateral in a laminar frame, not tangential.
LATERAL_FRAME = "f4_laminar_lateral"
#: Settled choice 2 (A+B, 2026-12-21), report-only: the radial kernel mass beyond the half-side for a
#: unit at the sheet centre. The bar is what 3 sigma leaves a pure 2-D Gaussian, e^-4.5 = 1.111 %; it
#: holds only for this radial measure. Above it a kernel-dependent NOT MET is labelled, never a gate.
TAIL_MEASURE = "radial kernel mass beyond the half-side for a unit at the sheet centre"
TAIL_BAR = math.exp(-4.5)
TAIL_LABEL = "sheet small against the kernel's tail: under-powered, not evidence against the rule"
#: The verdicts that depend on the kernel's reach: they take TAIL_LABEL when NOT MET (a MET stands).
KERNEL_VERDICTS = ("RULE>RANDOM", "RULE>RANDOM-SEQ", "distance")
#: The two verdicts RULE's credit reads (G7 t4_rule_credited).
CREDIT_VERDICTS = ("RULE>RANDOM", "RULE>RANDOM-SEQ")
#: Stated pre-data (A+B), printed only when the record's own tail is above TAIL_BAR: then T4 at
#: N <= 4000 can credit RULE but cannot count against it. With T3's widths at 5.12e4 per mm^2 that is
#: every mixture with c / a above about 0.0018 at N 4000 (reviewer B).
SCOPE_LINE = (
    "this record's radial tail exceeds the bar at this run's N: T4 can credit RULE "
    "but cannot count against it; a labelled NOT MET goes to a costed larger-N row sized by the same "
    "radial tail "
    "measure, and if that cost is refused, the row can only credit RULE"
)
#: The larger-N row (A + B, 2026-12-22, LARGER-N-ROW-DRAFT-1222.md): chosen after H01's kernel was read
#: and before any T4 graph was drawn. N = n_for_tail at lambda x LARGER_N_LAMBDA, rounded up to a
#: multiple of LARGER_N_STEP (8-unit columns and IR1's 20 blocks divide it). The bound is twice the
#: largest fold-interval half-width of lambda (1.4 %, PR 123 design section 30).
LARGER_N_LAMBDA = 1.028
LARGER_N_STEP = 1000
#: The counted read's IR seeds (A + B, 2026-12-22): 8 for IR1, those 8 plus 8 twins for IR2. One attempt:
#: a red goes back to A and B, and no new seeds unless both agree. Claimed 2026-12-22 (keeper, SEEDS.md
#: line 210, single use): nothing but the counted read draws them.
COUNTED_IR_SEEDS = tuple(range(13300, 13308))
COUNTED_IR_TWIN_SEEDS = tuple(range(13310, 13318))
#: The networkx the counted read needs (G7 2.7): another version's Louvain file differs.
NETWORKX = "3.6.1"
#: The planted check at the record's own fit (PR 123 design section 31): world 1's count.
FIT_WORLDS = 12
SEARCH_LABEL = "depends on the search: the verdict differs with and without the finishing step"
LAYER_LABEL = (
    "layer term NOT CLAIMED: it needs MET with and without the finishing step; inconclusive, "
    "deletes nothing"
)
#: How each F4_OPEN item Part E knows bears on T4 (reviewer B). The report is built from the record's
#: own `why` list (key = text before the colon); an item Part E does not know refuses T4.
F4_OPEN_FOR_T4 = {
    "um_per_step": "does not bear on T4 (no delays in the wiring half)",
    "density": "bears on T4: N and the drawn side read the record's measured L2-L6 density",
    "consumers": "closed for T4 by g4_part_e's own reader; T2's consumers stay closed",
}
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


def kernel_sd_um(a, sigma_um, c, lambda_um):
    """Per-axis SD of partner offsets under the 2-D mixture kernel a exp(-d^2 / 2 s^2) + c exp(-d / l)
    (reviewer A): sqrt((a s^4 + 3 c l^4) / (a s^2 + c l^2)); sigma for a pure Gaussian (c = 0). Reported
    beside sigma_um as a sizing input; NOT the N gate (settled choice 2)."""
    num = a * sigma_um**4 + 3.0 * c * lambda_um**4
    return math.sqrt(num / (a * sigma_um**2 + c * lambda_um**2))


def l26_density(record):
    """Somata per mm^2 of sheet over L2-L6: the sum of the record's per-band densities for bands 1..5
    (the units the substrate keeps; reviewer A). A Part B record carries them in `density_per_mm2`; an F4
    (`part_b_lateral`) record in `density.per_band_per_mm2` (band 1..5 = Layers 6..2), and a refused F4
    density (`density.refused`) refuses T4. JSON round trips turn int keys into strings."""
    if record.get("source") == LATERAL_SOURCE:
        d = record.get("density") or {}
        if d.get("refused") or d.get("pooled_per_mm2") is None:
            raise T4Refused(f"the F4 record's density is refused: {d.get('refused')!r}")
        dens = d.get("per_band_per_mm2") or {}
    else:
        dens = record.get("density_per_mm2") or {}
    vals = [dens.get(b, dens.get(str(b))) for b in L26_BANDS]
    if not all(isinstance(v, float) and math.isfinite(v) and v > 0 for v in vals):
        raise T4Refused(f"no measured L2-L6 per-band density (bands {L26_BANDS}): {vals!r}")
    return float(sum(vals))


def _lateral_check(rec):
    """An F4 record as `h01_partb_tangential.score_h01_f4` builds it (PR 123), read for T4 only. T2's
    consumers (`wiring_prior._check`, `grown_cascade.check_wiring`) stay closed to it: its F4_OPEN
    "consumers" item keeps them closed. Refused: any frame but LATERAL_FRAME, a degenerate fit (a width
    beyond D_MAX / 3), a `why` item Part E does not know (F4_OPEN_FOR_T4)."""
    _f4_open(rec)
    if rec.get("frame") != LATERAL_FRAME:
        raise T4Refused(f"an F4 record must carry frame {LATERAL_FRAME!r}: {rec.get('frame')!r}")
    if rec.get("degenerate") is not False:
        raise T4Refused(f"the F4 fit is degenerate or unflagged: {rec.get('degenerate')!r}")
    return rec


def _f4_open(rec):
    """{item: how it bears on T4} for each item in the F4 record's `why` list, or T4Refused."""
    why = rec.get("why")
    if not isinstance(why, list) or not all(isinstance(w, str) for w in why):
        raise T4Refused(f"an F4 record must list its open items in `why`: {why!r}")
    keys = [w.split(":", 1)[0].strip() for w in why]
    unknown = [k for k in keys if k not in F4_OPEN_FOR_T4]
    if unknown:
        raise T4Refused(f"F4_OPEN item(s) Part E does not know how to weigh for T4: {unknown}")
    return {k: F4_OPEN_FOR_T4[k] for k in keys}


def t4_inputs(record):
    """(kernel, sigma_um, density, dbar, beta, beta_fallback) from a Part B tangential record or an F4
    lateral record, or T4Refused. sigma_um is the record's Gaussian width, the N rule's "tangential
    sigma" (settled choice 2, A+B 2026-12-21); density is L2-L6's."""
    if record.get("source") == LATERAL_SOURCE:
        rec = _lateral_check(record)
    else:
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
    dens = l26_density(rec)
    db = (rec.get("dbar") or {}).get("dbar")
    if not (isinstance(db, float) and math.isfinite(db) and db > 0):
        raise T4Refused(f"no dbar in the record: T4 waits (D22), got {db!r}")
    widths = [rec.get(f) for f in ("a", "sigma_um", "c", "lambda_um")]
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and v >= 0 for v in widths) or not (
        widths[1] > 0 and widths[3] > 0 and widths[0] + widths[2] > 0
    ):
        raise T4Refused(f"no finite kernel (a, sigma_um, c, lambda_um): {widths!r}")
    a, sg, c, lam = (float(v) for v in widths)
    if (
        a == 0.0
    ):  # reviewer B (2026-12-22): no Gaussian part, so sigma_um sizes nothing (PR 123 exports 0)
        raise T4Refused(
            "the kernel has no Gaussian part (a = 0): the N gate's sigma_um is not identified"
        )
    if rec["dbar"].get("lower_bound") not in (None, True, False):  # PR 123 f4_dbar_by_z
        raise T4Refused(f"dbar lower_bound must be a bool: {rec['dbar'].get('lower_bound')!r}")
    fallback = rec.get("beta_fallback", True) is not False
    beta = 0.0 if fallback else float(rec["beta"])
    return mixture_shape(a, c, sg, lam), sg, dens, db, beta, fallback


def tail_mass(record, radius_um):
    """TAIL_MEASURE at half-side `radius_um`: the share of the 2-D kernel's partner mass beyond it, each
    part weighted by its 2-D mass (a s^2, c l^2):
    (a s^2 exp(-R^2 / 2 s^2) + c l^2 (1 + R / l) exp(-R / l)) / (a s^2 + c l^2)."""
    a, sg, c, lam = (float(record[f]) for f in ("a", "sigma_um", "c", "lambda_um"))
    r = radius_um
    num = a * sg**2 * math.exp(-(r**2) / (2.0 * sg**2)) + c * lam**2 * (1.0 + r / lam) * math.exp(
        -r / lam
    )
    return num / (a * sg**2 + c * lam**2)


def mean_partner_um(record):
    """The kernel's untruncated mean partner distance, parts weighted by 2-D mass: Gaussian mean
    s sqrt(pi / 2) at weight a s^2, exponential mean 2 l at weight c l^2 (c/a = 1 at the fixture
    widths: 186.2 um)."""
    a, sg, c, lam = (float(record[f]) for f in ("a", "sigma_um", "c", "lambda_um"))
    wg, we = a * sg**2, c * lam**2
    return (wg * sg * math.sqrt(math.pi / 2.0) + we * 2.0 * lam) / (wg + we)


def n_for_tail(record, density_per_mm2):
    """The smallest N whose sheet puts TAIL_MEASURE at or below TAIL_BAR (the costed larger-N row's
    size; report-only, 2.7 still caps the read at N_CHOICES)."""
    lo, hi = 1, 1
    while tail_mass(record, sheet_side_um(hi, density_per_mm2) / 2.0) > TAIL_BAR:
        lo, hi = hi, hi * 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if tail_mass(record, sheet_side_um(mid, density_per_mm2) / 2.0) > TAIL_BAR:
            lo = mid
        else:
            hi = mid
    return hi


def sheet_side_um(n, density_per_mm2):
    """Side of the square sheet holding n units at the density (um): sqrt(area). The disc place_labeled
    draws has diameter 1.128 x this, so the square side is the stricter reading (draft amendment item 1)."""
    return math.sqrt(n / density_per_mm2) * 1000.0


def choose_n(sigma_um, density_per_mm2):
    """The smallest N in N_CHOICES whose sheet side >= SIDE_SIGMAS x the record's sigma_um; none ->
    T4Refused (2.7 forbids a larger N; a larger N is its own costed row)."""
    for n in N_CHOICES:
        if sheet_side_um(n, density_per_mm2) >= SIDE_SIGMAS * sigma_um:
            return n
    raise T4Refused(
        f"no N in {N_CHOICES} gives a sheet side >= {SIDE_SIGMAS} x {sigma_um:.1f} um at "
        f"{density_per_mm2:.3g} per mm^2 (largest side {sheet_side_um(N_CHOICES[-1], density_per_mm2):.0f} um)"
    )


def choose_larger_n(record, sigma_um, density_per_mm2):
    """The larger-N row's N. Refused when the settled sigma rule's own N already meets TAIL_BAR: the
    row is only for a kernel the settled sizes cannot hold."""
    try:
        settled = choose_n(sigma_um, density_per_mm2)
    except T4Refused:
        settled = None
    if (
        settled is not None
        and tail_mass(record, sheet_side_um(settled, density_per_mm2) / 2.0) <= TAIL_BAR
    ):
        raise T4Refused(
            f"the larger-N row does not apply: N = {settled} already meets the tail bar"
        )
    bound = dict(record, lambda_um=float(record["lambda_um"]) * LARGER_N_LAMBDA)
    return LARGER_N_STEP * math.ceil(n_for_tail(bound, density_per_mm2) / LARGER_N_STEP)


def n_after_planted_check(record, density_per_mm2, worlds, n):
    """N after the planted check at the record's fit (A + B, 2026-12-22): never below `n`. For each planted
    world the record's sigma, lambda and rho are scaled by true / recovered (A), and lambda alone is too
    (B, in case the other two errors offset it); the largest N any of them needs, by the same tail bar and
    step. `worlds` is PR 123's planted-f4-h01fit.json; T4 does not run unless world 1 reads
    RECOVERED and world 2 NO_MIXTURE_GAIN; any other reading goes to A and B."""
    reading = (worlds or {}).get("reading", {})
    if reading.get("two_part") != "RECOVERED":
        raise T4Refused(f"the planted check at this fit reads {reading.get('two_part')!r}")
    if reading.get("exp_only") != "NO_MIXTURE_GAIN":
        raise T4Refused(f"the planted check's world 2 reads {reading.get('exp_only')!r}")
    truth, errors = worlds["plan"][0]["truth"], reading["errors"]
    fit = {
        "width": float(record["sigma_um"]),
        "lambda": float(record["lambda_um"]),
        "rho": float(record["c"]) / float(record["a"]),
    }
    if any(not math.isclose(truth[k], v, rel_tol=1e-3) for k, v in fit.items()):
        raise T4Refused(f"the planted check was drawn at {truth}, not at this record's fit {fit}")
    if len(errors) != FIT_WORLDS:
        raise T4Refused(f"the planted check has {len(errors)} worlds, needs {FIT_WORLDS}")
    for e in errors:
        lam = fit["lambda"] / (1.0 + e["lambda"])
        every = {
            "sigma_um": fit["width"] / (1.0 + e["sigma"]),
            "c": float(record["c"]) / (1.0 + e["rho"]),
        }
        for scaled in (every, {}):
            need = n_for_tail({**record, **scaled, "lambda_um": lam}, density_per_mm2)
            n = max(n, LARGER_N_STEP * math.ceil(need / LARGER_N_STEP))
    return n


def edge_count(n, dbar):
    """M = round(N x dbar / 2) (D22), the same in every arm."""
    return round(n * dbar / 2.0)


def substrate(n, density_per_mm2, seed=SUBSTRATE_SEED):
    """(units, pops, area_mm2): the first n L2-L6 units of the smallest place_labeled cortex batch that
    holds n of them, one cortex map cell (g4_part_d.SITE), centre (0, 0); L1 / white matter dropped.
    The batch is drawn at density x total / n, so its disc area is EXACTLY n / density: the kept units
    sit at the L2-L6 density and the realized sheet side equals the rule's (reviewer A)."""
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
            density_per_mm2=density_per_mm2 * total / n,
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
            return labels, np.array([p for _, p in kept]), total / (density_per_mm2 * total / n)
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


def imposed_reading(n, m, k, q, why):
    """IMPOSED's report at column size k from {arm: Q list}: the wired share s = M / (N (k - 1) / 2),
    its label, and on refusal the SAMPLER'S OWN message as the cause (reviewer A) with its kind:
    "count limit" or "kernel underflow" (too few positive-weight column mates)."""
    pairs = n * (k - 1) // 2
    out = {"k": k, "share": m / pairs}
    if "IMPOSED" not in q:
        out["state"] = "REFUSED"
        out["cause"] = why.get("IMPOSED", "")
        out["cause_kind"] = (
            "count limit" if out["cause"].startswith("count limit") else "kernel underflow"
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


def run(
    record,
    *,
    seeds=DEV_SEEDS,
    louvain_seeds=U.LOUVAIN_SEEDS,
    n=None,
    substrate_seed=SUBSTRATE_SEED,
    larger_n=False,
    fit_worlds=None,
):
    """T4's wiring half on a Part B record. Returns a dict: inputs, the IR results, and G7's
    t4_wiring_half output; `state` is REFUSED (with `why`) or SCORED. `n` overrides N for fixture
    tests only; a run with an override is marked `fixture` and never a reading. Seeds (reviewers D, A):
    COUNTED_SUBSTRATE_SEED runs only with exactly CONFIRMATORY_SEEDS and G7's Louvain seeds on a
    non-fixture record; any confirmatory seed needs it. IR1 and IR2 run before the substrate is drawn,
    so an instrument red never spends the counted seed. The counted seed is spent from the first call
    that reaches the draw, whatever the final state (keeper, SEEDS.md line 197). `larger_n` sizes N by
    the larger-N row (`choose_larger_n`) and not the settled sigma rule; the counted seed is kept for it. It
    also turns the scorer's finishing step on, for IR1, IR2, every arm and the k* secondary alike.
    `fit_worlds` is the path of the planted check's record (`n_after_planted_check`), whose sha256 goes in
    the output; the counted seed needs it, networkx NETWORKX and COUNTED_IR_SEEDS."""
    seeds, louvain_seeds = tuple(seeds), tuple(louvain_seeds)
    fixture = n is not None or bool(
        record.get("synthetic")
    )  # reviewer B: a synthetic record is one too
    out = {"seeds": list(seeds), "fixture": fixture, "substrate_seed": substrate_seed}
    ir_seeds, twin_seeds = U.IR_SEEDS, U.IR_TWIN_SEEDS
    if substrate_seed == COUNTED_SUBSTRATE_SEED:
        if fixture:
            return dict(
                out, state="REFUSED", why="the counted substrate seed on a fixture or synthetic run"
            )
        if seeds != CONFIRMATORY_SEEDS or louvain_seeds != tuple(U.LOUVAIN_SEEDS):
            return dict(
                out,
                state="REFUSED",
                why=f"substrate seed {COUNTED_SUBSTRATE_SEED} is single-use for the counted read: it "
                "needs exactly the confirmatory arm seeds and G7's Louvain seeds",
            )
        if not larger_n:
            return dict(
                out,
                state="REFUSED",
                why=f"substrate seed {COUNTED_SUBSTRATE_SEED} is kept for the larger-N row",
            )
        if _networkx() != NETWORKX:
            return dict(
                out,
                state="REFUSED",
                why=f"the counted read needs networkx {NETWORKX}, this is {_networkx()}",
            )
        if fit_worlds is None:
            return dict(
                out, state="REFUSED", why="the counted read needs the planted check's record"
            )
        ir_seeds, twin_seeds = COUNTED_IR_SEEDS, COUNTED_IR_TWIN_SEEDS
    elif set(seeds) & set(CONFIRMATORY_SEEDS):
        return dict(
            out,
            state="REFUSED",
            why=f"confirmatory seeds need the counted substrate seed {COUNTED_SUBSTRATE_SEED}, "
            f"got {substrate_seed}"
            + (" (exposed)" if substrate_seed in EXPOSED_SUBSTRATE_SEEDS else ""),
        )
    try:
        kernel, sigma, dens, db, beta, fallback = t4_inputs(record)
        if n is not None:
            n_run = n
        elif larger_n:
            n_run = choose_larger_n(record, sigma, dens)
            out["n_row"] = {"row": "larger-N row, 2026-12-22", "lambda_bound": LARGER_N_LAMBDA}
            if fit_worlds is not None:
                out["n_row"]["n_before_planted_check"] = n_run
                raw = Path(fit_worlds).read_bytes()
                out["n_row"]["planted_check_sha256"] = hashlib.sha256(raw).hexdigest()
                n_run = n_after_planted_check(record, dens, json.loads(raw), n_run)
        else:
            n_run = choose_n(sigma, dens)
    except T4Refused as e:
        return dict(out, state="REFUSED", why=str(e))
    m = edge_count(n_run, db)
    out.update(n=n_run, m=m)
    # reviewer A: the instruments first; they never touch the substrate, so a red spends no seed
    ir1 = U.ir1(
        n_run,
        m,
        blocks=IR_BLOCKS,
        between=IR_BETWEEN,
        seeds=ir_seeds,
        louvain_seeds=louvain_seeds,
        finish=larger_n,
    )
    ir2 = U.ir2(
        n_run,
        m,
        seeds=ir_seeds,
        twin_seeds=twin_seeds,
        louvain_seeds=louvain_seeds,
        finish=larger_n,
    )
    out["ir"] = {"ir1_ok": ir1["ok"], "ir1_nmi": ir1["nmi"], "ir2_ok": ir2["ok"]}
    if larger_n:
        out["search"] = {"finishing_step": True, "networkx": _networkx()}
        out["ir"].update(
            seeds=list(ir_seeds),
            twin_seeds=list(twin_seeds),
            ir1_plain=ir1.get("plain"),
            ir2_plain=ir2.get("plain"),
        )
    if U.t4_instruments_refuse(ir1, ir2):
        return dict(out, state="REFUSED", why="instrument red IR1 or IR2 failed")
    units, pops, area = substrate(n_run, dens, substrate_seed)
    pos = xy(units)
    out.update(
        dbar=db,
        # an H01-read record (it names the artifact) is ALWAYS a lower bound: the 167.6 um slab can only
        # bias dbar down (reviewer A), whatever PR 123's flag says until its unconditional label lands
        dbar_bound=(
            "lower"
            if record["dbar"].get("lower_bound") is True
            or record.get("artifact_sha256")
            or record.get("source") == LATERAL_SOURCE
            else None
        ),
        dbar_record_label=record["dbar"].get("label"),  # PR 123's own truncation sentence, carried
        sigma_um=sigma,  # the N gate (settled choice 2)
        kernel_sd_um=kernel_sd_um(*(float(record[f]) for f in ("a", "sigma_um", "c", "lambda_um"))),
        density_l26_per_mm2=dens,
        side_um=sheet_side_um(n_run, dens),
        # arithmetic, not a measurement: the batch is drawn so its disc area is n / density (reviewer D)
        drawn_side_um=math.sqrt(area) * 1000.0,
        # settled choice 2 (A+B): report-only, never a gate
        tail={
            "measure": TAIL_MEASURE,
            "value": tail_mass(record, sheet_side_um(n_run, dens) / 2.0),
            "bar": TAIL_BAR,
            "inputs": {
                **{f: float(record[f]) for f in ("a", "sigma_um", "c", "lambda_um")},
                "half_side_um": sheet_side_um(n_run, dens) / 2.0,
            },
            "n_for_bar": n_for_tail(record, dens),
        },
        substrate_claim="on one substrate draw",
        beta=beta,
        beta_fallback=fallback,
        shared_partner="untested (beta = 0 fallback)" if fallback else "tested",
    )
    if record.get("source") == LATERAL_SOURCE:
        out["depth_scope"] = record.get("depth_scope")
        out["depth_line"] = (
            "T4 applies the in-shell kernel to every L2-L6 pair: extrapolated in depth beyond the shell"
        )
        out["f4_open_for_t4"] = _f4_open(record)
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
        finish=larger_n,
    )
    out["half"] = {
        "refused": half["refused"],
        "q": half["q"],
        "rule_credited": half["rule_credited"],
        "verdicts": _t_met(half["verdicts"]),
    }
    if larger_n:
        plain = half["plain"]
        out["half"]["plain"] = dict(plain, verdicts=_t_met(plain["verdicts"]))
        out["search_labels"] = dict.fromkeys(half.get("search_dependent", ()), SEARCH_LABEL)
        out["layer_claimed"] = half.get("layer_claimed", False)
        if not out["layer_claimed"]:
            out["layer_label"] = LAYER_LABEL
    if "RULE" not in half["refused"]:  # report-only (A+B): how much of the kernel's reach RULE uses
        rule = U.sample_exact_m(
            n_run, m, xy=pos, kernel=kernel, pops=pops, beta=beta, seed=seeds[0]
        )
        out["edge_length"] = {
            "rule_mean_um": _mean_edge_um(rule, pos),
            "kernel_mean_partner_um": mean_partner_um(record),
            "seed": seeds[0],
        }
    primary = imposed_reading(n_run, m, COLUMN_K, half["q"], half["why"])
    if primary["state"] == "REFUSED":
        primary["label"] = (
            f"NOT RUN at the engine's column size 8 ({primary['cause']}): G-R9 (vii) untested at "
            "k = 8, to be reported to the owner by name"
        )
    if out["dbar_bound"] == "lower":  # z-slab truncation (PR 123 section 16, reviewers A and B)
        out["dbar_label"] = DBAR_LOWER_LABEL
        if primary["state"] == "SCORED":
            primary["dbar_lower"] = (
                "share is a lower bound; the true dbar may exceed 7 and refuse k = 8"
            )
        elif primary["cause_kind"] == "count limit":
            primary["dbar_lower"] = "count-limit refusal holds at the true dbar"
        else:
            primary["dbar_lower"] = (
                "kernel-underflow refusal: a lower-bound dbar says nothing about it"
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
        plain2, q2, why2 = {}, {}, {}
        for name, a in kw.items():
            try:
                pairs = [
                    U.modularities(
                        U.sample_exact_m(n_run, m, xy=pos, seed=s, **a),
                        n_run,
                        louvain_seeds,
                        larger_n,
                    )
                    for s in seeds
                ]
                plain2[name], q2[name] = map(list, zip(*pairs, strict=True))
            except U.Infeasible as e:
                why2[name] = str(e)
        sec = imposed_reading(n_run, m, ks, q2, why2)
        if larger_n:
            sec["q_plain"] = plain2
        sec["label"] = f"imposed columns of k* = {ks}, not the engine's column size; never decides"
        if out["dbar_bound"] == "lower":
            sec["dbar_lower"] = "k* is sized on a lower bound: the 2 x dbar cap may not hold"
        out["imposed_secondary"] = sec
    if half["rule_credited"] is None:
        return dict(out, state="REFUSED", why=f"arm(s) refused: {half['refused']}")
    if out["tail"]["value"] > TAIL_BAR:  # a MET stands; a NOT MET here is under-powered (A+B)
        out["tail"]["scope"] = SCOPE_LINE  # only where the record's own tail says so (reviewer D)
        out["not_met_labels"] = {
            k: TAIL_LABEL
            for k in KERNEL_VERDICTS
            if k in half["verdicts"] and not half["verdicts"][k].met
        }
        if not half["rule_credited"] and set(out["not_met_labels"]) & set(CREDIT_VERDICTS):
            out["rule_credited_label"] = TAIL_LABEL  # never a plain False (reviewer A)
    return dict(out, state="SCORED")


def _t_met(verdicts):
    return {k: {"t": v.t, "met": v.met} for k, v in verdicts.items()}


def _networkx():
    import networkx

    return networkx.__version__


GRAPHS = ("sample_exact_m", "random_graph", "planted_blocks")
PROBE_UM = np.array([0.0, 10.0, 50.0, 200.0])  # tells the row's kernels apart in a graph's key
_JOBS = {}  # inherited by the forked workers: a kernel is a closure and does not pickle


class _NotYet(Exception):
    """run() reached the substrate draw while a graph was still a placeholder."""


class _Graph(list):
    key = None


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _key(name, n, m, kw):
    kw = dict(kw)
    if name == "sample_exact_m":
        if kw.pop("pathway", None) is not None:
            raise ValueError("Part E passes no pathway")
        shape = np.broadcast_to(np.asarray(kw["kernel"](PROBE_UM), dtype=float), PROBE_UM.shape)
        kw["kernel"] = shape.tolist()
        for k in ("xy", "pops", "columns"):
            kw[k] = None if kw.get(k) is None else _sha(np.asarray(kw[k]).tobytes())
        kw.setdefault("beta", 0.0)
    return _sha(json.dumps([name, n, m, kw], sort_keys=True).encode())


def _score(key):
    draw, n, m, kw, score, path = _JOBS[key]
    try:
        g = draw(n, m, **kw)
        found = (g, score(g, n, U.LOUVAIN_SEEDS, True), None)
    except U.Infeasible as e:
        found = (None, None, str(e))
    tmp = path / f"{key}.tmp"
    tmp.write_bytes(pickle.dumps(found))
    os.replace(tmp, path / f"{key}.pkl")


def _git(*a):
    """One git command's output in this module's checkout."""
    repo = str(Path(__file__).resolve().parents[3])
    return subprocess.run(
        ["git", "-C", repo, *a], capture_output=True, text=True, check=True
    ).stdout.strip()


def pooled(call, path, *, tag, workers=4):
    """(call()'s own result, number of graphs scored now) for `call`, a run(..., larger_n=True).

    run() is called repeatedly, so every refusal in it applies. A pass lists the graphs it needs that are
    not scored yet; placeholders stand in and that pass's result is thrown away. The pool draws and scores
    them with G7's own functions, and the next pass reads them back by the call's content. The substrate is
    never drawn while a graph is a placeholder, so IR1 and IR2 are decided on real graphs first and a red
    never reaches the draw. Every scored graph is saved in `path` as it finishes and every draw is dated in
    draws.txt. A stopped run is resumed by the same call; another commit, networkx or `tag`
    is refused."""
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    code = _sha(Path(__file__).read_bytes() + Path(U.__file__).read_bytes())
    head = {"tag": tag, "networkx": _networkx(), "commit": _git("rev-parse", "HEAD"), "code": code}
    meta = path / "run.json"
    if meta.exists() and json.loads(meta.read_text()) != head:
        raise SystemExit(f"{path} belongs to another run: {meta.read_text()}")
    meta.write_text(json.dumps(head))
    real = {k: getattr(U, k) for k in (*GRAPHS, "best_partitions")}
    draw, done, scored = substrate, {}, 0

    def ask(name):
        def graph(n, m, **kw):
            key = _key(name, n, m, kw)
            saved = path / f"{key}.pkl"
            if key not in done and saved.exists():
                done[key] = pickle.loads(saved.read_bytes())
            if key not in done:
                _JOBS[key] = (real[name], n, m, kw, real["best_partitions"], path)
                g = _Graph([(0, 1)])
            elif done[key][2] is not None:
                raise U.Infeasible(done[key][2])
            else:
                g = _Graph(done[key][0])
            g.key = key
            return g

        return graph

    def partitions(g, n, seeds=U.LOUVAIN_SEEDS, finish=False):
        if not finish or tuple(seeds) != tuple(U.LOUVAIN_SEEDS):
            raise ValueError("the pool scores the larger-N row only")
        if g.key in done:
            return done[g.key][1]
        return ((int(g.key[:8], 16) / 2**32, [0] * n),) * 2

    def dated_draw(*a, **kw):
        if _JOBS:
            raise _NotYet
        with open(path / "draws.txt", "a") as f:
            f.write(f"{datetime.datetime.now(datetime.UTC).isoformat()} substrate{a}{kw or ''}\n")
        return draw(*a, **kw)

    try:
        for k in GRAPHS:
            setattr(U, k, ask(k))
        U.best_partitions, globals()["substrate"] = partitions, dated_draw
        while True:
            _JOBS.clear()
            try:
                out = call()
            except _NotYet:
                pass
            if not _JOBS:
                return out, scored
            # the workers score with the real functions; the sampler's helpers call each other by name
            for k, f in real.items():
                setattr(U, k, f)
            with multiprocessing.get_context("fork").Pool(workers) as pool:
                for i, _ in enumerate(pool.imap_unordered(_score, list(_JOBS)), 1):
                    print(f"{i} of {len(_JOBS)} graphs", flush=True)
            scored += len(_JOBS)
            for k in GRAPHS:
                setattr(U, k, ask(k))
            U.best_partitions = partitions
    finally:
        _JOBS.clear()
        globals()["substrate"] = draw
        for k, f in real.items():
            setattr(U, k, f)


def counted(argv):
    """The larger-N row's counted run, ONLY on the coordinator's go: past the IR checks it draws seed 10090.
    argv = DIR, H01's F4 record file, the planted check's file, optional worker count."""
    if len(argv) not in (3, 4):
        raise SystemExit("counted DIR RECORD FIT_WORLDS [WORKERS]")
    path, record, worlds = map(Path, argv[:3])
    if _git("status", "--porcelain"):
        raise SystemExit("the tree is dirty")
    shas = {"record_sha256": _sha(record.read_bytes()), "git_head": _git("rev-parse", "HEAD")}
    rec = json.loads(record.read_bytes())["record"]  # as score_h01_f4 writes it
    out, _ = pooled(
        lambda: run(
            rec,
            seeds=CONFIRMATORY_SEEDS,
            substrate_seed=COUNTED_SUBSTRATE_SEED,
            larger_n=True,
            fit_worlds=worlds,
        ),
        path,
        tag=f"counted {shas['record_sha256']} {_sha(worlds.read_bytes())}",
        workers=int(argv[3]) if len(argv) == 4 else 4,
    )
    (path / "RESULT.json").write_text(json.dumps(out | shas, indent=1))
    print(out["state"], out.get("why", ""))
    return 0


def _mean_edge_um(edges, pos):
    """Mean Euclidean length (um) of a graph's edges on the substrate's positions."""
    d = [math.dist(pos[i], pos[j]) for i, j in edges]
    return sum(d) / len(d)


def synthetic_record(**over):
    """A Part B-shaped READ record for the self-check and tests: NOT planted-marked so the gates can be
    exercised, but every number is made up (T3's 3-D Gaussian width with c = 0, so the per-axis SD is
    sigma; Dec 5's 2.7e4 projection split evenly over L2-L6); no artifact sha; never a reading."""
    rec = {
        "source": "part_b",
        "frame": "tangential",
        "reading": "PASS",
        "keep": "global",
        "a": 1.0,
        "sigma_um": 42.76,
        "c": 0.0,
        "lambda_um": 104.27,
        "density_per_mm2": {"pooled": 3.0e4, **{b: 5.4e3 for b in L26_BANDS}},
        "dbar": {"dbar": 8.0},
        "beta": 0.0,
        "beta_fallback": True,
        "synthetic": True,
    }
    rec.update(over)
    return rec


def main(argv=None):
    """Self-check: the refusals, N / M / column derivation on a synthetic record (no arm is scored).
    `counted ...` is the larger-N row's counted run instead."""
    if argv and argv[0] == "counted":
        return counted(argv[1:])
    rec = synthetic_record()
    _, sigma, dens, db, beta, fallback = t4_inputs(rec)
    assert (beta, fallback) == (0.0, True) and sigma == 42.76 and dens == 2.7e4
    assert t4_inputs(synthetic_record(c=1.0))[1] == 42.76  # the gate is sigma_um, never the SD
    assert choose_n(sigma, dens) == 2000  # side 192 um at 1000 < 6 x 42.76 = 257 <= 272 um at 2000
    assert (
        round(kernel_sd_um(1.0, 42.76, 1.0, 104.27)) == 168
    )  # reported only (reviewer A's figure)
    assert round(mean_partner_um(synthetic_record(c=1.0)), 1) == 186.2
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
    units, pops, area = substrate(64, dens)
    assert len(units) == 64 and len(pops) == 64
    assert math.isclose(math.sqrt(area) * 1000.0, sheet_side_um(64, dens))
    cols = columns(xy(units))
    assert np.all(np.bincount(cols) == COLUMN_K)
    print("g4_part_e self-check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
