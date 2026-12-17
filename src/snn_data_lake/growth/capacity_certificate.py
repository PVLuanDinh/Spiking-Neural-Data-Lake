"""specs/022 T111 (G3) P1: the capacity certificate -- the growth trigger's three-way diagnosis.

Pre-registration: specs/022-unified-brain-arc/evidence/g3-growth-loop.md 2.4. Over a problem's taught items,
on the taught learner's CURRENT code:

- k = the number of items whose full code equals another item's code under a different label;
- k > 0 and k = 0 on the history-augmented code -> STATE (memory kinds); with the certificate also firing on
  the history code in the same pass -> STATE+CAPACITY;
- k > 0 with history too -> DATA (contradictory: no growth, the problem stays OPEN);
- k = 0 and an EXACT Farkas witness on the (synapse, rank) one-hot lift -> CAPACITY (growth licensed);
- k = 0 and a separating weight setting that reads every item right through the REAL `route_text` -> SEPARABLE
  (not a capacity deficit);
- k = 0, no lift witness and no verified separator -> UNRESOLVED (no growth licensed; Codex b1 G3 #8).
- With a grown segment (DRAFT, evidence/g3-separability-reader-DRAFT-1205.md, A+B decided): branch 3 reads the
  segment through the learner's own `_g9_context` with `grown_separator` -- a joint LP over the frozen weights'
  reachable cone (w_k = w0_k + E^T c_k, c sign-bounded by the teaching path) and the grown outputs (Dale's sign,
  eligibility holds, inactive/silent units fixed), margin maximised, accepted only on the REAL `route_text` of a
  deep copy. SEPARABLE then means "expressible under the rule's constraints" (stack OFF only).

Soundness: the learner's drive is v = sum_i w_i * PSP(t_post - rank_i), a linear map of the one-hot lift over
EVERY (synapse, rank) pair, so a lift witness proves inseparability for ANY PSP kernel and any t_post. The lift
is therefore never truncated at t_post. When the lift admits no witness the certificate does not fire
(conservative). The LP only FINDS the witness; it is accepted only after an independent check in exact
`Fraction` arithmetic. Pure functions: no RNG, no lake, no Brain.
"""

import copy
import hashlib
import json
import random
import time
import zlib
from dataclasses import dataclass, field
from fractions import Fraction

import numpy as np

from snn_data_lake.readout.interaction_learning import text_features

GRADIENT_CLAIM = {
    "_bounded_system": (
        "NOT_A_RULE",
        "Builds the exact (Fraction) inequality rows of the bounded system S_B for the Farkas check; reads fixed weights, returns rows, moves no weight.",
    ),
    "_full_band_rows": (
        "NOT_A_RULE",
        "Builds every band row (the reduction's control) for the exact LP; returns rows, moves no weight.",
    ),
    "_constraints": (
        "NOT_A_RULE",
        "lists the multiclass constraint index pairs (item, competitor label) in a fixed order for the "
        "Farkas check; it reads labels and returns a list, changes no weight and computes no update",
    ),
}

_TOL = 1e-9  # LP support threshold: a multiplier below it is treated as zero before the exact check


def _rank_reader(learner):
    """The certificate's algebra reads a rank code (one PSP per line); the T131 event reader (silent lines,
    readout.event_code) is refused by name until its own derivation exists."""
    if getattr(learner, "CODE_RULE", None) is not None:
        raise ValueError(
            f"REFUSED: the capacity certificate is derived for the rank code only, not {learner.CODE_RULE}"
        )
    return learner


def item_ranks(learner, texts):
    """The learner's frozen rank code (one integer latency per input synapse) for each text."""
    _rank_reader(learner)
    return [tuple(learner.encode(text_features(t, learner.n_in))) for t in texts]


def lift_keys(ranks, grown_latencies=()):
    """The one-hot lift of one item: every (synapse, rank) pair of the frozen code, then one
    (grown unit, latency) pair per grown unit in unit_id order (latency None = no spike)."""
    keys = [("f", i, int(r)) for i, r in enumerate(ranks)]
    keys += [("g", j, lat) for j, lat in enumerate(grown_latencies)]
    return tuple(keys)


def contradiction_count(keys_list, labels):
    """k: the number of items whose code equals another item's code under a different label."""
    by_code = {}
    for keys, y in zip(keys_list, labels):
        by_code.setdefault(keys, set()).add(y)
    return sum(1 for keys in keys_list if len(by_code[keys]) > 1)


def _constraints(labels, n_labels):
    """The multiclass constraints (item i, competitor c != y_i), in a fixed order."""
    return [(i, c) for i, y in enumerate(labels) for c in range(n_labels) if c != y]


def check_farkas(keys_list, labels, lam):
    """Exact check: lam >= 0, sum > 0, and sum lam_ic (e_{y_i} - e_c) (x) lift_i == 0 coordinate-wise."""
    if not lam or any(v < 0 for v in lam.values()) or sum(lam.values()) <= 0:
        return False
    acc = {}
    for (i, c), v in lam.items():
        if v == 0:
            continue
        y = labels[i]
        if c == y:
            return False
        for key in keys_list[i]:
            acc[(y, key)] = acc.get((y, key), Fraction(0)) + v
            acc[(c, key)] = acc.get((c, key), Fraction(0)) - v
    return all(v == 0 for v in acc.values())


@dataclass
class FarkasWitness:
    lam: dict
    path: str  # "rational" (rounded LP solution verified) or "support" (exact solve on the LP's support)


def _farkas_system(keys_list, labels, n_labels):
    cons = _constraints(labels, n_labels)
    row_of = {}
    entries = []  # (row, col, value)
    for col, (i, c) in enumerate(cons):
        y = labels[i]
        for key in keys_list[i]:
            for lab, sgn in ((y, 1.0), (c, -1.0)):
                r = row_of.setdefault((lab, key), len(row_of))
                entries.append((r, col, sgn))
    return cons, row_of, entries


def _exact_support_solve(cons, entries, n_rows, support):
    """Solve A_s lam_s = 0, sum lam_s = 1 exactly on the support columns (Gaussian elimination in Fractions).
    Returns the unique solution, or None when it is not unique or not consistent."""
    cols = {c: k for k, c in enumerate(support)}
    rows = {}
    for r, c, v in entries:
        if c in cols:
            rows.setdefault(r, [Fraction(0)] * (len(support) + 1))[cols[c]] += Fraction(int(v))
    mat = [row for row in rows.values() if any(row[:-1])]
    mat.append([Fraction(1)] * len(support) + [Fraction(1)])
    n = len(support)
    piv_row = 0
    pivots = []
    for col in range(n):
        p = next((r for r in range(piv_row, len(mat)) if mat[r][col] != 0), None)
        if p is None:
            continue
        mat[piv_row], mat[p] = mat[p], mat[piv_row]
        inv = 1 / mat[piv_row][col]
        mat[piv_row] = [x * inv for x in mat[piv_row]]
        for r in range(len(mat)):
            if r != piv_row and mat[r][col] != 0:
                f = mat[r][col]
                mat[r] = [a - f * b for a, b in zip(mat[r], mat[piv_row])]
        pivots.append(col)
        piv_row += 1
    if any(all(x == 0 for x in row[:-1]) and row[-1] != 0 for row in mat):
        return None  # inconsistent
    if len(pivots) < n:
        return None  # not unique: the LP point was not a vertex of the support
    sol = [Fraction(0)] * n
    for r, col in enumerate(pivots):
        sol[col] = mat[r][-1]
    return {cons[c]: sol[k] for c, k in cols.items()}


def farkas_witness(keys_list, labels, n_labels):
    """Find multipliers proving the multiclass constraints infeasible on the lift; None if the LP finds none
    or no candidate passes the exact check (the certificate then does not fire)."""
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix

    cons, row_of, entries = _farkas_system(keys_list, labels, n_labels)
    if not cons:
        return None
    n_rows = len(row_of)
    r_idx = [e[0] for e in entries] + [n_rows] * len(cons)
    c_idx = [e[1] for e in entries] + list(range(len(cons)))
    vals = [e[2] for e in entries] + [1.0] * len(cons)
    a_eq = coo_matrix((vals, (r_idx, c_idx)), shape=(n_rows + 1, len(cons))).tocsr()
    b_eq = np.zeros(n_rows + 1)
    b_eq[n_rows] = 1.0
    res = linprog(np.zeros(len(cons)), A_eq=a_eq, b_eq=b_eq, bounds=(0, None), method="highs")
    if res.status != 0:
        return None
    x = res.x
    lam = {
        cons[k]: Fraction(float(v)).limit_denominator(10**6) for k, v in enumerate(x) if v > _TOL
    }
    if check_farkas(keys_list, labels, lam):
        return FarkasWitness(lam, "rational")
    support = [k for k, v in enumerate(x) if v > _TOL]
    exact = _exact_support_solve(cons, entries, n_rows, support)
    if exact is not None and check_farkas(keys_list, labels, exact):
        return FarkasWitness(exact, "support")
    return None


@dataclass
class Separator:
    weights: list  # one row per label neuron, n_in floats
    reads: list  # route_text of each item through a learner carrying `weights`


def _psp_rows(learner, texts):
    return [
        [learner._psp(learner.t_post - r) for r in ranks] for ranks in item_ranks(learner, texts)
    ]


#: merge of PR 23 f14fb5e2+ into PR 44 (2026-12-06): the stack-ON basis (PR 23) and protected lines (PR 44,
#: G10 testbed only) were each reviewed alone; their combination is not derived, so it is refused closed
#: (before the merge every stack-ON read with units, and every protected read on a stacked learner, went
#: through paths that did not use the stack)
STACK_HELD_WHY = "protected lines with the stack-ON basis: not derived (refused closed)"


def effective_held(learner):
    """THE one read of protection (G10 protected-certificate criteria r1, A+B 2026-12-05): None when
    neither field is set, else per label neuron the frozenset of input lines held at their current weight --
    every line of a neuron `_g9_neuron_mask` holds (False), together with every line `_g9_line_mask` holds
    (False) on every neuron. `_g9_line_mask` is harness-set only; dated P2 row: fold the neuron mask into the
    line field later, leaving one field."""
    neuron_mask = learner._g9_neuron_mask
    line_mask = getattr(learner, "_g9_line_mask", None)
    if neuron_mask is None and line_mask is None:
        return None
    n_lab, n_in = len(learner.neurons), learner.n_in
    if line_mask is not None and (
        type(line_mask) is not list
        or len(line_mask) != n_in
        or any(type(b) is not bool for b in line_mask)
    ):
        raise ValueError(f"_g9_line_mask must be a list of {n_in} bools")
    lines = (
        frozenset(i for i, free in enumerate(line_mask) if not free) if line_mask else frozenset()
    )
    every = frozenset(range(n_in))
    return [
        every if neuron_mask is not None and not neuron_mask[k] else lines for k in range(n_lab)
    ]


def _protected_rows(learner, texts, labels, held):
    """The Kesler rows over the FREE weights, with the held lines' drive (current weights) as the bias:
    row . w_free + margin <= b  for every item and competing label."""
    phis = np.array(_psp_rows(learner, texts))
    n_lab, d = len(learner.responses), phis.shape[1]
    ys = [learner.responses.index(lab) for lab in labels]
    w0 = np.array([list(n.w) for n in learner.neurons])
    fixed = np.zeros((n_lab, d), dtype=bool)
    for k in range(n_lab):
        fixed[k, sorted(held[k])] = True
    free_idx = [(k, i) for k in range(n_lab) for i in range(d) if not fixed[k, i]]
    col = {ki: j for j, ki in enumerate(free_idx)}
    offset = phis @ np.where(fixed, w0, 0.0).T  # held lines' drive per item and label
    rows, b = [], []
    for x, (phi, y) in enumerate(zip(phis, ys, strict=True)):
        for c in range(n_lab):
            if c == y:
                continue
            row = np.zeros(len(free_idx))
            for i in range(d):
                if (c, i) in col:
                    row[col[c, i]] += phi[i]
                if (y, i) in col:
                    row[col[y, i]] -= phi[i]
            rows.append(row)
            b.append(offset[x, y] - offset[x, c])  # (v_c - v_y) < 0 on the free part plus the bias
    return np.array(rows), np.array(b), free_idx, w0, offset


def _protected_witness(learner, texts, labels, held):
    """A setting with held lines at current weights that reads every item right through the real reader,
    or None: margin maximised in [0, READER margin_cap], accepted only above READER margin_floor x scale."""
    from scipy.optimize import linprog

    a, b, free_idx, w0, offset = _protected_rows(learner, texts, labels, held)
    nv = len(free_idx)
    a_ub = np.hstack([a, np.ones((len(a), 1))]) if len(a) else np.zeros((0, nv + 1))
    cost = np.zeros(nv + 1)
    cost[-1] = -1.0
    res = linprog(
        cost,
        A_ub=a_ub,
        b_ub=b,
        bounds=[(None, None)] * nv + [(0.0, READER["margin_cap"])],
        method=READER["method"],
    )
    if res.status != 0:
        return None
    scale = float(max(np.abs(offset).max() if offset.size else 0.0, 1e-300))
    if res.x[-1] < READER["margin_floor"] * scale:
        return None
    w = w0.copy()
    for j, (k, i) in enumerate(free_idx):
        w[k, i] = res.x[j]
    probe = _detached_copy(learner)
    for li, neuron in enumerate(probe.neurons):
        neuron.w = [float(v) for v in w[li]]
    reads = [probe.route_text(t) for t in texts]
    if reads != list(labels):
        return None
    return Separator([list(map(float, r)) for r in w], reads)


BOUNDARY_BAND = (
    100  # lam.b within BOUNDARY_BAND x tol x scale of zero counts only on a structural boundary
)


def judge_proof(a, b, lam, tol, structural):
    """Proof rule form Z (reviewers A+B, Dec 5): the vector is re-checked apart from the LP (lam >= 0 within
    tol, sums to 1, residual max|A^T lam| <= tol x scale); lam.b must be <= 0; a lam.b within BOUNDARY_BAND x
    tol x scale of zero counts only when `structural` (two differently labelled items that are identical).
    Anything else is not a proof (reads NO SEPARATOR FOUND)."""
    a, b, lam = np.asarray(a, float), np.asarray(b, float), np.asarray(lam, float)
    scale = float(
        max(np.abs(a).max() if a.size else 0.0, np.abs(b).max() if b.size else 0.0, 1e-300)
    )
    residual = float(np.abs(a.T @ lam).max()) if a.size else 0.0
    lam_b = float(lam @ b)
    clean = lam.min() >= -tol and abs(lam.sum() - 1.0) <= tol * len(lam) and residual <= tol * scale
    near = lam_b > -BOUNDARY_BAND * tol * scale
    proof = bool(clean and lam_b <= 0.0 and (not near or structural))
    return {"proof": proof, "lam_b": lam_b, "residual": residual}


def identical_pair(phis, labels, held, offset, atol):
    """True when two items with different labels are identical under protection: equal inputs on every
    label's free lines AND equal held-line drive (offset) on every label. Equal free lines alone is not
    enough: the held drive can still separate them (reviewer A)."""
    phis, offset = np.asarray(phis, float), np.asarray(offset, float)
    n_lab, d = offset.shape[1], phis.shape[1]
    free = [np.array([i not in held[k] for i in range(d)], dtype=bool) for k in range(n_lab)]
    for x in range(len(phis)):
        for z in range(x + 1, len(phis)):
            if labels[x] == labels[z]:
                continue
            if all(np.allclose(phis[x][free[k]], phis[z][free[k]], rtol=0, atol=atol) for k in range(n_lab)) \
                    and np.allclose(offset[x], offset[z], rtol=0, atol=atol):  # fmt: skip
                return True
    return False


def protected_proof(learner, texts, labels, held, tol=1e-9):
    """Farkas certificate that NO setting with held lines at current weights reads every item right:
    lambda >= 0, sum 1, A^T lambda = 0 on the free weights, lambda . b <= 0 (Motzkin's alternative to
    A w < b). Found by an LP, then judged by `judge_proof` in floats against `tol` x the system's scale
    (not exact rationals; disclosed). Returns {proof, lam_b, residual, structural}."""
    from scipy.optimize import linprog

    a, b, _, _, offset = _protected_rows(learner, texts, labels, held)
    m = len(b)
    out = {"proof": False, "lam_b": None, "residual": None, "structural": False}
    if m == 0:
        return out
    a_eq = np.vstack([a.T, np.ones((1, m))]) if a.shape[1] else np.ones((1, m))
    b_eq = np.concatenate([np.zeros(a.shape[1]), [1.0]])
    res = linprog(b, A_eq=a_eq, b_eq=b_eq, bounds=(0, None), method=READER["method"])
    if res.status != 0:
        return out
    scale = float(max(np.abs(a).max() if a.size else 0.0, np.abs(b).max(), 1e-300))
    ys = [learner.responses.index(lab) for lab in labels]
    structural = identical_pair(_psp_rows(learner, texts), ys, held, offset, tol * scale)
    return dict(judge_proof(a, b, res.x, tol, structural), structural=structural)


def separating_witness(learner, texts, labels, margin=1.0):
    """A weight setting that reads every item right through the REAL float `route_text` (G2's witness
    pattern), or None. Found by the Kesler LP on the PSP code; accepted only on the real reader's reads.
    The caller's learner is never modified (a deep copy carries the weights). The copy leaves the
    learner's `event_sink` OUT (dated 2026-12-05): on a real Brain it is a bound Brain method holding a
    lock, which cannot be copied, and a probe must never journal through the brain's sink.
    With protection set (`effective_held`), held lines stay at the learner's current weights."""
    from scipy.optimize import linprog

    held = effective_held(learner)
    if held is not None:
        return _protected_witness(learner, texts, labels, held)
    phis = np.array(_psp_rows(learner, texts))
    n_lab, d = len(learner.responses), phis.shape[1]
    ys = [learner.responses.index(lab) for lab in labels]
    rows = []
    for phi, y in zip(phis, ys):
        for c in range(n_lab):
            if c != y:
                row = np.zeros(n_lab * d)
                row[y * d : (y + 1) * d] -= phi
                row[c * d : (c + 1) * d] += phi
                rows.append(row)
    res = linprog(
        np.zeros(n_lab * d),
        A_ub=np.array(rows),
        b_ub=np.full(len(rows), -margin),
        bounds=(None, None),
        method="highs",
    )
    if res.status != 0:
        return None
    w = res.x.reshape(n_lab, d)
    probe = _detached_copy(learner)  # every sink out, plain-function sinks included
    for li, neuron in enumerate(probe.neurons):
        neuron.w = [float(v) for v in w[li]]
    reads = [probe.route_text(t) for t in texts]
    if reads != list(labels):
        return None
    return Separator([list(map(float, r)) for r in w], reads)


#: The grown-segment reader's pinned program (point 3-4 of the A+B joint text). The margin is an LP variable,
#: maximised under MARGIN_CAP and accepted only above MARGIN_FLOOR x the feature scale; free variables sit in
#: [-BOX, BOX] (box contact is recorded; it reads UNRESOLVED only below the floor).
READER = {
    "method": "highs-ds",
    "threads": 1,
    "tol": 1e-9,
    "box": 1e4,
    "margin_cap": 1.0,
    "margin_floor": 1e-6,
}


def _solver_version():
    import scipy

    return f"scipy {scipy.__version__} {READER['method']}"


def _eligibility_rows(learner, k, codes):
    """E for label neuron k: one row per taught item, through the rule's own eligibility code (a deep copy
    of the neuron receives the item exactly as `_deposit` delivers it: inputs at their ranks, then the post
    spike at t_post), never a re-derived formula."""
    rows = []
    for code in codes:
        n = copy.deepcopy(learner.neurons[k])
        n.e = [0.0] * learner.n_in
        n.t_pre = [None] * learner.n_in
        n.t_post = None
        for i, t in enumerate(code):
            n.pre_spike(i, float(t))
        n.post_spike(learner.t_post)
        rows.append(list(n.e))
    return np.array(rows)


_SINKS = ("event_sink", "teach_sink", "delta_sink")
#: the memo's stand-in for a left-out sink: CPython 3.15's deepcopy reads a None memo value as a miss
#: (3.14 used a private sentinel), so None would copy the bound method and its lock again
_LEFT_OUT = object()


def _detached_copy(learner):
    """A deep copy of the learner with every sink left out and set to None on the copy (a Brain-bound
    learner's event sink is a bound Brain method holding a lock; a plain function sink is atomic to
    `deepcopy` and would be SHARED by the copy, so the memo alone is not enough)."""
    memo = {id(s): _LEFT_OUT for s in (getattr(learner, n, None) for n in _SINKS) if s is not None}
    probe = copy.deepcopy(learner, memo)
    for name in _SINKS:
        if hasattr(probe, name):
            setattr(probe, name, None)
    return probe


#: Stack-ON carried certificate (DESIGN stack-on-carried-certificate-DESIGN-1206.md r1, A+B confirmed for
#: build 2026-12-06 03:06Z): the stacks whose operations section 2 derived; any other class is refused.
KNOWN_STACKS = ("HomeostaticPlasticityStack", "PlasticityRuleStack")
#: carried by every stack-ON reading that is not SEPARABLE (A+B 03:19Z)
STACK_LIMIT = "no separator reachable by clip-free teaching from this state"
#: the wording of a stack-ON SEPARABLE (A+B 03:19Z, c1d finding)
STACK_LABEL = "a separator exists in the stack-ON reachable superset, not reached"
STACK_ACCEPTED = "passed real-route acceptance on a detached copy (route_text on every item)"


def cascade_matrix(syn):
    """The diffusion step of one Benna-Fusi synapse as a matrix A (u <- A u), rebuilt from its constants."""
    n, c, g, dt = syn.n, syn.c, syn.g, syn.dt
    a = [[0.0] * n for _ in range(n)]
    for k in range(n):
        a[k][k] = 1.0
        for j, gk in ((k - 1, g[k - 1] if k > 0 else 0.0), (k + 1, g[k] if k < n - 1 else 0.0)):
            if 0 <= j < n:
                a[k][j] += dt * gk / c[k]
                a[k][k] -= dt * gk / c[k]
    return a


def stack_fingerprint(stack):
    """The stack build's identity for every reading: class and every constant the derivation uses."""
    parts = {"class": type(stack).__qualname__}
    short, homeo = getattr(stack, "_short", None), getattr(stack, "_homeo", None)
    meta, ei, cons = (getattr(stack, n, None) for n in ("_meta", "_ei", "_cons"))
    parts["short_floor"] = None if short is None else short.floor
    parts["homeo"] = None if homeo is None else [homeo.ceiling_factor, homeo._cell[0].scale_rate]
    parts["meta_floor"] = None if meta is None else meta._floor
    parts["ei"] = None if ei is None else [ei._max_trim, ei._k]
    parts["cons"] = None if cons is None else [cons._w_max, cons._n_levels]
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


def cascade_digest(learner):
    """The staleness key of the stack's cascade state (A+B change 3): every beaker and delta reference."""
    cons = getattr(learner.stack, "_cons", None)
    state = None
    if cons is not None:
        state = [
            None if cas is None else [list(s.u) for s in cas] + [list(cons._prev[i])]
            for i, cas in enumerate(cons._cas)
        ]
    return hashlib.sha256(json.dumps(state).encode()).hexdigest()


def stack_stale(diagnosis, learner):
    """True when a stack-ON reading's cascade digest no longer matches the learner (a re-anchor or
    any cascade write after the diagnosis voids it: re-read, never fold in)."""
    recorded = (diagnosis.log or {}).get("cascade_digest")
    return recorded is not None and recorded != cascade_digest(learner)


def _basis_bounds(rows, held):
    """Bounds of one label neuron's basis coefficients b_kj. A neuron held by `_g9_neuron_mask` is held
    AT ITS CURRENT WEIGHT (G10 protected criteria r1; row (ii), A+B 2026-12-06 19:52Z): b_k0 = 1 on the
    row that IS the current weight (stack_basis checks basis[k][0] == neuron.w, the fast beakers) and
    every other b_kj = 0, so with its c held at 0 the LP cannot move it through the cascade either."""
    if held:
        return [(1.0, 1.0)] + [(0.0, 0.0)] * (len(rows) - 1)
    return [(0.0, 1.0)] * len(rows)


def stack_basis(learner):
    """The stack-ON reachable set's basis (section 3): per label neuron, the list of beaker-level row
    vectors U_kj at the diagnosis ([w0] when the neuron has no cascade or consolidation is off).
    Returns (basis or None, log); a non-None log["why"] means refuse (UNRESOLVED)."""
    stack = learner.stack
    log = {"stack": "ON", "stack_class": type(stack).__qualname__}
    if type(stack).__qualname__ not in KNOWN_STACKS:
        log["why"] = "stack ON: unknown stack class (section 2 not derived for it)"
        return None, log
    log["stack_fingerprint"] = stack_fingerprint(stack)
    short, meta, ei = (getattr(stack, n, None) for n in ("_short", "_meta", "_ei"))
    homeo, cons = getattr(stack, "_homeo", None), getattr(stack, "_cons", None)
    # sign premises (A, change 2): positive gains, scaling factor positive, trim factor <= 1
    if (short is not None and not short.floor > 0) or (meta is not None and not meta._floor > 0):
        log["why"] = "stack ON: a pre-gain floor is not positive (sign premise fails)"
        return None, log
    if homeo is not None and not all(c.scale_rate > 0 for c in homeo._cell):
        log["why"] = "stack ON: homeostatic scale rate is not positive (sign premise fails)"
        return None, log
    if ei is not None and not (
        ei._max_trim >= 0 and ei._k >= 0 and all(c.mean_w() >= 0 for c in ei._ctrl)
    ):
        log["why"] = "stack ON: E/I inhibition below zero (trim factor above 1)"
        return None, log
    basis = []
    log["consolidation"] = cons is not None
    if cons is not None:
        # A+B DECIDED P (03:19Z): U is read now, so past clips are inside U; diffusion is a
        # non-negative row-stochastic mix, so only a deposit clips, and a later clip only loosens
        # SEPARABLE. Refused only while a level sits AT the clip now (it refuses until diffusion
        # pulls it in: a scale caveat, disclosed)
        if any(abs(lv) >= cons._w_max for cas in cons._cas if cas for s in cas for lv in s.u):
            log["why"] = "stack ON: a beaker level sits at w_max now (clip)"
            return None, log
        log["cascade_digest"] = cascade_digest(learner)
    for k, neuron in enumerate(learner.neurons):
        cas = None if cons is None else cons._cas[k]
        if cas is None:
            basis.append(np.array([list(neuron.w)]))
            continue
        a = np.array(cascade_matrix(cas[0]))
        if any(cascade_matrix(syn) != cascade_matrix(cas[0]) for syn in cas) or not (
            np.all(a >= 0) and np.allclose(a.sum(axis=1), 1.0, rtol=0, atol=1e-12)
        ):
            log["why"] = "stack ON: the cascade matrix is not shared, non-negative, row-stochastic"
            return None, log
        if [s.u[0] for s in cas] != list(neuron.w):
            log["why"] = "stack ON: the neuron's row and its cascade's fast beakers differ"
            return None, log
        basis.append(np.array([[s.u[j] for s in cas] for j in range(len(cas[0].u))]))
    log["levels"] = max(len(b) for b in basis)
    log["w_max"] = None if cons is None else cons._w_max
    return basis, log


BAND_MARGIN_NOTE = (
    "negative sizes compare across runs only as `normalised`, and only at equal `scale`"
)
BAND_OVER_LEARNER = "band read on an over-band learner"


def grown_separator(learner, texts, labels, units, afferents=None, *, taught, band_margin=False):
    """The grown-segment reader (branch 3). Returns (Separator or None, log). Reads the segment from the
    learner's OWN `_g9_context` (refused if `units` differ: no shadow segment). Stack OFF only.

    `band_margin` (grown output band DESIGN grown-output-band-DESIGN-1206.md row (b); default off,
    report only): a SEPARATE LP beside the certificate's, the same stack-ON program with grown outputs
    in [0, w_max] by sign and a free margin, logged under log["band_margin"]; the certificate's own LP
    and result are untouched."""
    from scipy.optimize import linprog

    from snn_data_lake.growth.grown_code import label_band, segment_psp
    from snn_data_lake.readout.posed_problem import _chat_context, unit_rows

    taught_texts, taught_labels = (
        taught  # the span's items: the arm's TAUGHT set, owned by the caller (B)
    )
    if not taught_texts or len(taught_texts) != len(taught_labels):
        raise ValueError(
            "the reader needs the taught items and their labels (the span is built on them)"
        )
    log = {"solver": _solver_version(), "reader_config": {"stack": "OFF"}}
    log["taught_digest"] = hashlib.sha256(
        json.dumps([list(taught_texts), list(taught_labels)]).encode()
    ).hexdigest()
    basis = None
    if getattr(learner, "stack", None) is not None:
        # stack ON (DESIGN stack-on-carried-certificate-DESIGN-1206.md r1): w0 is replaced by the
        # reachable basis span(U)+cone, b >= 0, sum b <= 1, |w| <= w_max; refused when a premise fails
        basis, slog = stack_basis(learner)
        log["reader_config"] = {
            "stack": "ON",
            "bounds": "span(U)+cone",
            **{k: v for k, v in slog.items() if k != "why"},
        }
        if basis is None:
            log["why"] = slog["why"]
            if band_margin:
                log["band_margin"] = {"why": slog["why"]}
            return None, log
    if learner._g9_context is None:
        raise ValueError(
            "grown units given but the learner carries no grown segment (no shadow segment)"
        )
    ctx, ctx_units, aff = _chat_context(learner)
    if unit_rows(units) != unit_rows(ctx_units):
        raise ValueError(
            "the diagnosed units are not the learner's own segment (no shadow segment)"
        )
    if afferents is not None and afferents != aff:
        raise ValueError(
            "the diagnosed afferents are not the learner's own return queue (no shadow segment)"
        )
    log["return_rows_digest"] = hashlib.sha256(
        json.dumps(ctx["afferents"], sort_keys=True).encode()
    ).hexdigest()
    n_lab, n_in, n_items = len(learner.responses), learner.n_in, len(texts)
    ys = [learner.responses.index(lab) for lab in labels]
    _rank_reader(learner)
    codes = [learner.encode(text_features(t, n_in)) for t in texts]
    tcodes = [learner.encode(text_features(t, n_in)) for t in taught_texts]
    tys = [learner.responses.index(lab) for lab in taught_labels]
    psp = np.array([[learner._psp(learner.t_post - r) for r in code] for code in codes])
    ranks = item_ranks(learner, texts)
    phi = np.array(
        [segment_psp(ctx_units, r, learner.tau, ctx["t_post_g"], afferents=aff) for r in ranks]
    ).reshape(n_items, len(ctx_units))
    units_sorted = sorted(ctx_units, key=lambda u: u.unit_id)
    w0 = np.array([list(nr.w) for nr in learner.neurons])
    held_lines = effective_held(learner)
    full = frozenset(range(n_in))
    held_neuron = None if held_lines is None else [h != full for h in held_lines]
    # STACK_HELD_WHY on any LINE-mask hold. Neuron-mask holds are carried by row (ii) (PR 23 4c23eca5:
    # b_k0 = 1, other b = 0, c = 0 for a held neuron, band LP included), so fold (i)'s neuron refusal is
    # dropped in the merge of PR 23 750a04c1 (A+B 20:07Z, conditions met in PR 44's own suite)
    if basis is not None and getattr(learner, "_g9_line_mask", None) is not None:
        log["why"] = STACK_HELD_WHY
        return None, log

    def elig(k):  # a held line's eligibility entries are zeroed: its weight cannot move
        e = _eligibility_rows(learner, k, tcodes)
        if held_lines is not None and held_lines[k] and held_lines[k] != full:
            e[:, sorted(held_lines[k])] = 0.0
        return e

    # features of the c-variables: K_k[x, n] = E_k[n] . psp[x]
    kern = [psp @ elig(k).T for k in range(n_lab)]
    nc, no = len(tcodes), len(units_sorted)
    # stack ON: b_kj per basis row (none with the stack OFF, so its program is unchanged)
    boff = [0] * n_lab
    if basis is not None:
        for k in range(1, n_lab):
            boff[k] = boff[k - 1] + len(basis[k - 1])
    nb = 0 if basis is None else boff[-1] + len(basis[-1])
    nvar = n_lab * nc + nb + n_lab * no + 1  # c_k (per item), [b_kj], out_u,k, margin

    def ci(k, x):
        return k * nc + x

    def bi(k, j):
        return n_lab * nc + boff[k] + j

    def oi(u, k):
        return n_lab * nc + nb + u * n_lab + k

    box, bounds, fixed_out = READER["box"], [], np.zeros((no, n_lab))
    w_band = label_band(learner) if band_margin else None
    band_out, over_fixed = [], 0  # band_margin: (variable index, sign, current) / fixed over band
    # the teaching cone holds only without NACA: its correction -f * delta flips the net deposit's sign when
    # f > 1 (B, A+B round 3). G3's learner has none (`canonical_incumbent` builds naca=None); with one, the
    # sign bounds are dropped and only the span stays.
    cone = getattr(learner, "naca", None) is None
    log["bounds"] = "span+cone" if cone else "span only (NACA present)"
    for k in range(n_lab):
        held = held_neuron is not None and not held_neuron[k]
        for x in range(nc):
            if held:
                bounds.append((0.0, 0.0))
            elif not cone:
                bounds.append((-box, box))
            else:
                bounds.append((0.0, box) if tys[x] == k else (-box, 0.0))  # the teaching cone
    if basis is not None:
        for k in range(n_lab):
            bounds += _basis_bounds(basis[k], held_neuron is not None and not held_neuron[k])
    for u, unit in enumerate(units_sorted):
        silent = not unit.active or not np.any(phi[:, u] > 0.0)
        for k in range(n_lab):
            cur = float(unit.out[k])
            if silent or not ctx["out_eligible"][u][k]:
                bounds.append((cur, cur))
                fixed_out[u, k] = cur
                over_fixed += not silent and w_band is not None and abs(cur) > w_band
            else:
                band_out.append((len(bounds), unit.sign, cur))
                bounds.append((0.0, box) if unit.sign > 0 else (-box, 0.0))  # Dale's sign
    bounds.append((0.0, READER["margin_cap"]))
    a_ub, b_ub = [], []
    base = psp @ w0.T  # current frozen drive per item and label
    for x, y in enumerate(ys):
        for k in range(n_lab):
            if k == y:
                continue
            row = np.zeros(nvar)  # (v_k - v_y) + m <= 0  ->  v_y - v_k >= m
            row[[ci(k, n) for n in range(nc)]] += kern[k][x]
            row[[ci(y, n) for n in range(nc)]] -= kern[y][x]
            for u in range(no):
                row[oi(u, k)] += phi[x, u]
                row[oi(u, y)] -= phi[x, u]
            row[-1] = 1.0
            if basis is None:
                b_ub.append(base[x, y] - base[x, k])
            else:  # the U drive moves into the program: v_k gains sum_j b_kj psp.U_kj
                for j, uk in enumerate(basis[k]):
                    row[bi(k, j)] += float(psp[x] @ uk)
                for j, uy in enumerate(basis[y]):
                    row[bi(y, j)] -= float(psp[x] @ uy)
                b_ub.append(0.0)
            a_ub.append(row)
    elig_b = (
        None  # PR 23's basis rows (named apart from PR 44's held-aware elig(k); held is None here)
    )
    if basis is not None:
        elig_b = [_eligibility_rows(learner, k, tcodes) for k in range(n_lab)]
        w_max = slog["w_max"]
        for k in range(n_lab):
            row = np.zeros(nvar)  # sum_j b_kj <= 1
            row[[bi(k, j) for j in range(len(basis[k]))]] = 1.0
            a_ub.append(row)
            b_ub.append(1.0)
            if w_max is None:
                continue
            for i in range(n_in):  # |w_ki| <= w_max: inside the band no beaker clips
                row = np.zeros(nvar)
                row[[ci(k, n) for n in range(nc)]] = elig_b[k][:, i]
                row[[bi(k, j) for j in range(len(basis[k]))]] = basis[k][:, i]
                a_ub += [row, -row]
                b_ub += [w_max, w_max]
    cost = np.zeros(nvar)
    cost[-1] = -1.0
    options = {
        "primal_feasibility_tolerance": READER["tol"],
        "dual_feasibility_tolerance": READER["tol"],
    }
    scale = float(max(np.abs(psp).max(), np.abs(phi).max() if phi.size else 0.0, 1e-300))

    def accepted(x):
        """The LP's weights and outputs on a detached copy, read through the REAL route_text."""
        c = x[: n_lab * nc].reshape(n_lab, nc)
        if basis is None:
            w = np.array(
                [w0[k] + c[k] @ elig(k) for k in range(n_lab)]  # PR 44's held-aware rows (merge)
            )
        else:
            w = np.array(
                [
                    np.array([x[bi(k, j)] for j in range(len(basis[k]))]) @ basis[k]
                    + c[k] @ elig_b[k]
                    for k in range(n_lab)
                ]
            )
        out = np.array([[x[oi(u, k)] for k in range(n_lab)] for u in range(no)]).reshape(no, n_lab)
        probe = _detached_copy(learner)
        for li, neuron in enumerate(probe.neurons):
            neuron.w = [float(v) for v in w[li]]
        rows = probe._g9_context["units"]
        for u, row in enumerate(sorted(rows, key=lambda r: r["unit_id"])):
            row["out"] = [float(v) for v in out[u]]
        return w, [probe.route_text(t) for t in texts]

    if band_margin:
        if basis is None or slog["w_max"] is None or w_band is None:
            log["band_margin"] = {"why": "NO BAND"}
        else:
            bb = list(bounds)
            for i, sign, _ in band_out:  # the three changes (DESIGN 3.1): outputs in the band
                bb[i] = (0.0, w_band) if sign > 0 else (-w_band, 0.0)
            bb[-1] = (None, None)  # the margin is free

            def band_lp(c_scale):
                """The band LP with the label cone's box scaled by `c_scale`."""
                bc = [(lo * c_scale, hi * c_scale) for lo, hi in bb[: n_lab * nc]]
                return linprog(
                    cost,
                    A_ub=np.array(a_ub),
                    b_ub=np.array(b_ub),
                    bounds=bc + bb[n_lab * nc :],
                    method=READER["method"],
                    options=options,
                )

            rb = band_lp(1.0)
            outs_now = [abs(w) for u in units_sorted for w in u.out]
            bm = {
                "w_max": w_band,
                "stack_w_max_equal": w_band == slog["w_max"],
                "lp_status": int(rb.status),
                "scale": scale,
                "over_band_current": sum(abs(cur) > w_band for _, _, cur in band_out),
                "max_out_current": max(outs_now, default=0.0),
                "over_band_fixed": int(over_fixed),
                "note": BAND_MARGIN_NOTE,
            }
            if rb.status != 0:
                bm["why"] = f"band LP status {int(rb.status)}"
            else:
                m = float(rb.x[-1]) + 0.0  # + 0.0: a -0.0 margin reads 0.0 (A)
                bm["margin"], bm["normalised"] = m, m / (w_band * scale)
                bm["box_contact_c"] = bool(np.any(np.isclose(np.abs(rb.x[: n_lab * nc]), box)))
                bm["separable"] = bool(
                    m >= READER["margin_floor"] * scale and accepted(rb.x)[1] == list(labels)
                )
                if bm["box_contact_c"]:
                    # A+B fold (09:01Z): is the contact binding? Re-solve once at 10 x the box; the
                    # same margin within LP tolerance = a non-binding vertex (B's tolerance)
                    r10 = band_lp(10.0)
                    m10 = float(r10.x[-1]) + 0.0 if r10.status == 0 else None
                    bm["margin_box10"] = m10
                    bm["box10_move"] = None if m10 is None else m10 - m
                    bm["box_contact_c_binding"] = m10 is None or abs(m10 - m) > READER["tol"]
                    # margin_labels_held DELETED 2026-12-06 (A+B 20:07Z): c = 0 with the cascade b
                    # free was never "labels held" (row (ii), 4c23eca5); back only under an accurate name
            why = (
                bm.get("why")
                or (not bm["stack_w_max_equal"] and "the accessor and stack_basis w_max differ")
                or (bm["over_band_fixed"] and "fixed outputs above w_max fire on an item")
                or (bm.get("box_contact_c_binding") and "box binding")
            )
            bm["usable"] = not why
            if why:
                bm["label"] = f"band_margin not usable: {why}"
            elif bm["over_band_current"]:
                bm["label"] = BAND_OVER_LEARNER
            log["band_margin"] = bm
    res = linprog(
        cost,
        A_ub=np.array(a_ub),
        b_ub=np.array(b_ub),
        bounds=bounds,
        method=READER["method"],
        options=options,
    )
    log["lp_status"] = int(res.status)
    if "margin" in log.get("band_margin", {}):  # B: largest |grown out| in the box solution
        log["band_margin"]["max_out_reached"] = (
            None
            if res.status != 0
            else float(
                max((abs(res.x[oi(u, k)]) for u in range(no) for k in range(n_lab)), default=0.0)
            )
        )
    if res.status != 0:
        log["why"] = "nothing found under the bounds"
        return None, log
    margin = float(res.x[-1])
    log["margin"], log["box_contact"] = (
        margin,
        bool(np.any(np.isclose(np.abs(res.x[:-1]), box)) and margin > 0),
    )
    if margin < READER["margin_floor"] * scale:
        log["why"] = "margin below the pinned floor"
        return None, log
    w, reads = accepted(res.x)
    if reads != list(labels):
        log["why"] = "the LP's weights did not read every item right on the real reader"
        return None, log
    return Separator([list(map(float, r)) for r in w], reads), log


def stack_separating_witness(learner, texts, labels):
    """Branch 4 with a stack attached (A+B 2026-12-06 03:06Z, question 1): the separator is searched in
    the stack-ON reachable set R_k = span(U)+cone over the items' own eligibility (no grown outputs),
    margin maximised under the pinned READER program, and accepted only on the REAL `route_text` of a
    detached copy. Returns (Separator or None, log). Stack OFF never reaches here."""
    from scipy.optimize import linprog

    basis, slog = stack_basis(learner)
    log = {
        "solver": _solver_version(),
        "reader_config": {"stack": "ON", "bounds": "span(U)+cone", "branch": 4},
    }
    log["reader_config"].update({k: v for k, v in slog.items() if k != "why"})
    if basis is None:
        log["why"] = slog["why"]
        return None, log
    n_lab, n_in, n = len(learner.responses), learner.n_in, len(texts)
    ys = [learner.responses.index(lab) for lab in labels]
    _rank_reader(learner)
    codes = [learner.encode(text_features(t, n_in)) for t in texts]
    psp = np.array([[learner._psp(learner.t_post - r) for r in code] for code in codes])
    elig = [_eligibility_rows(learner, k, codes) for k in range(n_lab)]
    kern = [psp @ elig[k].T for k in range(n_lab)]
    boff = np.cumsum([0] + [len(b) for b in basis])
    nvar = n_lab * n + int(boff[-1]) + 1
    box, cone = READER["box"], getattr(learner, "naca", None) is None
    held = learner._g9_neuron_mask
    bounds = []
    for k in range(n_lab):
        for x in range(n):
            if held is not None and not held[k]:
                bounds.append((0.0, 0.0))
            elif not cone:
                bounds.append((-box, box))
            else:
                bounds.append((0.0, box) if ys[x] == k else (-box, 0.0))
    for k in range(n_lab):
        bounds += _basis_bounds(basis[k], held is not None and not held[k])
    bounds += [(0.0, READER["margin_cap"])]

    def bi(k, j):
        return n_lab * n + int(boff[k]) + j

    a_ub, b_ub = [], []
    for x, y in enumerate(ys):
        for k in range(n_lab):
            if k == y:
                continue
            row = np.zeros(nvar)
            row[k * n : (k + 1) * n] += kern[k][x]
            row[y * n : (y + 1) * n] -= kern[y][x]
            for j, uk in enumerate(basis[k]):
                row[bi(k, j)] += float(psp[x] @ uk)
            for j, uy in enumerate(basis[y]):
                row[bi(y, j)] -= float(psp[x] @ uy)
            row[-1] = 1.0
            a_ub.append(row)
            b_ub.append(0.0)
    for k in range(n_lab):
        row = np.zeros(nvar)
        row[[bi(k, j) for j in range(len(basis[k]))]] = 1.0
        a_ub.append(row)
        b_ub.append(1.0)
        if slog["w_max"] is None:
            continue
        for i in range(n_in):
            row = np.zeros(nvar)
            row[k * n : (k + 1) * n] = elig[k][:, i]
            row[[bi(k, j) for j in range(len(basis[k]))]] = basis[k][:, i]
            a_ub += [row, -row]
            b_ub += [slog["w_max"], slog["w_max"]]
    cost = np.zeros(nvar)
    cost[-1] = -1.0
    res = linprog(
        cost,
        A_ub=np.array(a_ub),
        b_ub=np.array(b_ub),
        bounds=bounds,
        method=READER["method"],
        options={
            "primal_feasibility_tolerance": READER["tol"],
            "dual_feasibility_tolerance": READER["tol"],
        },
    )
    log["lp_status"] = int(res.status)
    if res.status != 0:
        log["why"] = "nothing found under the bounds"
        return None, log
    margin = float(res.x[-1])
    log["margin"] = margin
    if margin < READER["margin_floor"] * float(max(np.abs(psp).max(), 1e-300)):
        log["why"] = "margin below the pinned floor"
        return None, log
    w = [
        np.array([res.x[bi(k, j)] for j in range(len(basis[k]))]) @ basis[k]
        + res.x[k * n : (k + 1) * n] @ elig[k]
        for k in range(n_lab)
    ]
    probe = _detached_copy(learner)
    for li, neuron in enumerate(probe.neurons):
        neuron.w = [float(v) for v in w[li]]
    reads = [probe.route_text(t) for t in texts]
    if reads != list(labels):
        log["why"] = "the LP's weights did not read every item right on the real reader"
        return None, log
    return Separator([list(map(float, r)) for r in w], reads), log


@dataclass
class Diagnosis:
    kind: str  # CAPACITY | SEPARABLE | UNRESOLVED | STATE | STATE+CAPACITY | DATA
    k: int
    k_history: int = None
    witness: FarkasWitness = None
    separator: Separator = None
    log: dict = field(default_factory=dict)


def _stack_labelled(learner, sep, log):
    """SEPARABLE / UNRESOLVED; a stack-ON reading carries its label wording or its stated limit."""
    if getattr(learner, "stack", None) is not None:
        if sep is not None:
            log["label"], log["accepted"] = STACK_LABEL, STACK_ACCEPTED
            log["margin_at_cap"] = log.get("margin") == READER["margin_cap"]
        else:
            log["limit"] = STACK_LIMIT
    if sep is not None:
        return Diagnosis("SEPARABLE", 0, separator=sep, log=log)
    return Diagnosis("UNRESOLVED", 0, log=log)


def current_keys(learner, texts, units=(), afferents=None):
    """THE one accessor for the learner's FULL current code (cp1 #3): the frozen rank lift plus the
    grown segment's latency per unit (unit_id order). Contradiction counting, certification and the
    history pass all read it; nothing reads the frozen code alone. `afferents` ({unit_id: [(arrival,
    weight)]}, the return port's queue) reaches `latencies` exactly as the real reader passes it to
    `segment_psp` (dated 2026-12-05: without it the keys were a code the reader does not use once a
    return port holds afferents)."""
    from snn_data_lake.growth.grown_code import latencies

    return [
        lift_keys(r, latencies(units, r, learner.tau, afferents=afferents))
        for r in item_ranks(learner, texts)
    ]


def diagnose(
    learner,
    texts,
    labels,
    history_texts=None,
    units=(),
    afferents=None,
    taught=None,
    *,
    band_margin=False,
):
    """The three-way diagnosis on the learner's FULL current code (2.4): frozen code + grown segment.
    Labels are response names. With grown units present and no lift witness, `grown_separator` reads the
    learner's OWN segment (DRAFT g3-separability-reader-1205; units it does not carry are refused) and a
    separator counts only when a detached copy reads every item right through the REAL `route_text`;
    otherwise UNRESOLVED (no growth licensed) with the reader's log -- never a shadow standing in for the
    reader. Branch 4 (no units) is unchanged: the frozen-only witness, labelled interim by the G3
    disposition until its own follow-on amendment (A+B round 3)."""
    if units and afferents is None:
        # units without their queue would silently restore the defect (reviewer A, 2026-12-05)
        context = getattr(learner, "_g9_context", None)
        if context is not None and any(queue for _, queue in context["afferents"]):
            raise ValueError(
                "REFUSED: the learner's return port holds afferents; diagnose needs afferents= with units"
            )
    ys = [learner.responses.index(lab) for lab in labels]
    n_lab = len(learner.responses)
    keys = current_keys(learner, texts, units, afferents)
    k = contradiction_count(keys, ys)
    if k > 0:
        if history_texts is None:
            return Diagnosis("DATA", k, log={"history": "absent"})
        hkeys = current_keys(learner, history_texts, units, afferents)
        kh = contradiction_count(hkeys, ys)
        if kh > 0:
            return Diagnosis("DATA", k, kh)
        w = farkas_witness(hkeys, ys, n_lab)  # same pass: state AND capacity (D-G2-5)
        return Diagnosis("STATE+CAPACITY" if w else "STATE", k, kh, witness=w)
    w = farkas_witness(keys, ys, n_lab)
    if w is not None:
        return Diagnosis("CAPACITY", 0, witness=w, log={"path": w.path})
    if units:
        if taught is None:
            raise ValueError(
                "REFUSED: a grown-segment diagnosis needs taught=(texts, labels), the span's items"
            )
        sep, log = grown_separator(
            learner, texts, labels, units, afferents, taught=taught, band_margin=band_margin
        )
        return _stack_labelled(learner, sep, log)
    if getattr(learner, "stack", None) is not None:  # branch 4 stacked: R_k (A+B 03:06Z)
        # the same closed refusal as grown_separator's: line-mask holds (neuron holds: row (ii))
        if getattr(learner, "_g9_line_mask", None) is not None:
            return Diagnosis("UNRESOLVED", 0, log={"protected": True, "why": STACK_HELD_WHY})
        sep, log = stack_separating_witness(learner, texts, labels)
        return _stack_labelled(learner, sep, log)
    sep = separating_witness(learner, texts, labels)
    held = effective_held(learner)
    if held is None:
        if sep is not None:
            return Diagnosis("SEPARABLE", 0, separator=sep)
        return Diagnosis("UNRESOLVED", 0)
    if sep is not None:
        return Diagnosis("SEPARABLE", 0, separator=sep, log={"protected": True})
    p = protected_proof(learner, texts, labels, held)
    return Diagnosis(
        "UNRESOLVED",
        0,
        log={
            "protected": True,
            "proof": p["proof"],
            "lam_b": p["lam_b"],
            "residual": p["residual"],
        },
    )


PART_D_STATE = (
    "Part D STATE licenses no growth until a pool-growth route exists (gate 10 r1 point 5)"
)
PART_D_CONE = "Part D separator not searched: the per-arm cone is unreviewed (gate 10 r1 point 6)"


#: Branch K (DESIGN gate10-posed-cone-branch-K-DESIGN-1207.md r1, A+B confirmed for build 2026-12-07
#: 05:20Z): per-arm sign sets of the deposit factor d, derived from posed_problem._effect_read_teach and
#: interaction_learning.interact (sec 3 / 11.1 K3). STRUCT: +1 on the item's label, -1 on a wrong answer
#: (RSTDP_D label teaching; RSTDP_BYPASS d = PD_OUTCOME on the answer). FREE: the BrainProducer factor's
#: sign is not yet bounded (Q3). NONE: no deposit. Any other arm is refused (not derived).
CONE_STRUCT_ARMS = ("RSTDP_D", "RSTDP_BYPASS")
CONE_FREE_ARMS = ("RSTDP_BRAIN", "RSTDP_BRAIN_SHUF", "RSTDP_BRAIN_PRODNEUTER")
CONE_NONE_ARMS = ("RSTDP_NOTUNE",)
#: POSED-READER RULE row (A+B 09:07Z, Q6): a reader bound with this marker deposits label-signed steps
#: whatever its arm (+1 on the item's label, -1 on a wrong answer; the producer is never invoked), so
#: it is read with the STRUCT cone; the marker enters the rule digest. Unmarked arms are unchanged.
CONE_STRUCT_TEACH = ("label_margin_v1",)
CONE_SEPARABLE_LABEL = "in cone at band margin; reachability not shown"
CONE_CAPACITY_LABEL = "not reachable under this rule and kernel (rank.v0)"
#: B (A+B 2026-12-07 05:26Z): a teaching mask that holds neurons, not threaded into the LP (or not
#: known), makes C too large on the SEPARABLE side: SEPARABLE_IN_CONE is withheld; CAPACITY stays allowed
MASK_NOT_THREADED = (
    "MASK_NOT_THREADED: the teaching mask holds neurons (or is unknown) and no neuron_mask was passed; "
    "SEPARABLE_IN_CONE withheld"
)
CONE_SUPERSET = (
    "SEPARABLE_IN_CONE means a solution exists in the superset C at that margin; it does not show the "
    "rule reaches it"
)
_CONE_BOUNDS = {"pos": (0.0, None), "neg": (None, 0.0), "free": (None, None), "zero": (0.0, 0.0)}
#: r2 (dated amendment sec 13, A+B confirmed for build 2026-12-07 05:37Z)
CONE_BAND_LABEL = "not reachable within the band at a one-deposit margin"
CONE_BAND_DISCLOSURE = "band borrowed (canonical_out_w_max); Part D itself unclipped (K2)"
CONE_RESOLUTION_LABEL = "indistinguishable at float resolution; exact feasibility not ruled out"
OVER_BAND_START = "over-band start: a fixed weight already has |w0| > w_max"
#: sec 13.5: pinned code resolution, in ulps of float64 at the label's max |G|
CONE_RESOLUTION_ULPS = 4


def cone_signs(arm, ys, n_lab, neuron_mask=None, reader_teach=None):
    """signs[k][x] for the deposit coefficient c_k(x), or None when the arm is not derived."""
    if arm in CONE_STRUCT_ARMS or (reader_teach in CONE_STRUCT_TEACH and arm == "RSTDP_BRAIN"):
        signs = [["pos" if y == k else "neg" for y in ys] for k in range(n_lab)]
    elif arm in CONE_FREE_ARMS:
        signs = [["free"] * len(ys) for _ in range(n_lab)]
    elif arm in CONE_NONE_ARMS:
        signs = [["zero"] * len(ys) for _ in range(n_lab)]
    else:
        return None
    for k in range(n_lab):  # K4: a masked-out neuron takes no deposit
        if neuron_mask is not None and not neuron_mask[k]:
            signs[k] = ["zero"] * len(ys)
    return signs


def cone_coverage(learner, arm, reader_teach=None):
    """None when C contains every weight the rule reaches from w0 (r1 11.1), else the failed condition."""
    from snn_data_lake.plasticity.r_stdp import RSTDPNeuron
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    if type(learner) is not SpikingInteractionLearner or any(
        type(n) is not RSTDPNeuron for n in learner.neurons
    ):
        return "K1: eligibility rows are fixed per item only for RSTDPNeuron on the rank.v0 learner"
    if getattr(learner, "stack", None) is not None:
        return "K2: a stack bounds the weights after the deposit (clip); C does not hold"
    if getattr(learner, "naca", None) is not None:
        return "K3: NACA corrects the deposit sign; the arm's sign set does not hold"
    if getattr(learner, "_g9_context", None) is not None:
        return "K1: a grown chat context adds drive outside w"
    if cone_signs(arm, [0], len(learner.neurons), reader_teach=reader_teach) is None:
        return f"K3: arm {arm!r} has no derived sign set"
    return None


def cone_rule_digest(learner, arm, reader_teach=None):
    """Q4: everything the cone reading depends on besides the keys; a changed value is stale."""
    n = learner.neurons[0]
    consts = [
        [float(getattr(m, a)) for a in ("lr", "a_plus", "a_minus", "tau_plus", "tau_minus")]
        for m in learner.neurons
    ]
    blob = json.dumps(
        [
            "rank.v0",
            type(learner).__qualname__,
            type(n).__qualname__,
            float(learner.t_post),
            float(learner.tau),
            consts,
            arm,
            cone_signs(arm, [0, 1], 2, reader_teach=reader_teach),
        ]
        # the marker enters the digest only when present: every unmarked digest is unchanged
        + ([] if reader_teach is None else [reader_teach]),
        sort_keys=True,
    )
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def _cone_rows(base, g_rows, ys, signs):
    """Strict system rows: for item x and k != y, (v_y - v_k)(x) = delta + coeffs . c > 0."""
    n_lab, nc = len(signs), len(ys)
    rows, deltas = [], []
    for x, y in enumerate(ys):
        for k in range(n_lab):
            if k == y:
                continue
            row = np.zeros(n_lab * nc)
            row[y * nc : (y + 1) * nc] += g_rows[y][:, x]
            row[k * nc : (k + 1) * nc] -= g_rows[k][:, x]
            rows.append(row)
            deltas.append(float(base[x, y] - base[x, k]))
    return np.array(rows), np.array(deltas)


def check_cone_farkas(matrix, signs_flat, y):
    """Exact (Fraction) check that y >= 0, y != 0 certifies NO z = (c, t) in K with M z > 0, where K =
    {c by its signs, t >= 0} and the last row of M is t > 0: (M^T y) . z <= 0 for every z in K."""
    if any(v < 0 for v in y) or not any(v > 0 for v in y):
        return False
    m = [[Fraction(float(a)) for a in row] for row in matrix]
    cols = len(m[0])
    for j in range(cols):
        s = sum((m[r][j] * y[r] for r in range(len(m)) if y[r] != 0), Fraction(0))
        kind = signs_flat[j]
        if (kind == "pos" and s > 0) or (kind == "neg" and s < 0) or (kind == "free" and s != 0):
            return False
    return True


def check_bounded_farkas(a, b, signs_flat, y):
    """r2 sec 13.3: exact (Fraction) check that y certifies {c by its signs : A c <= b} empty: y >= 0,
    (A^T y)_j >= 0 on pos, <= 0 on neg, = 0 on free coordinates (zero coordinates are fixed), and
    b . y < 0. Then for any c in the cone y.A c >= 0 > y.b >= y.A c, a contradiction."""
    if any(v < 0 for v in y) or not any(v > 0 for v in y):
        return False
    rows = [r for r, v in enumerate(y) if v != 0]
    for j, kind in enumerate(signs_flat):
        s = sum((Fraction(float(a[r][j])) * y[r] for r in rows), Fraction(0))
        if (kind == "pos" and s < 0) or (kind == "neg" and s > 0) or (kind == "free" and s != 0):
            return False
    return sum((Fraction(b[r]) * y[r] for r in rows), Fraction(0)) < 0


def _resolution_merge(g_rows, base, ys):
    """r2 sec 13.5: pairs of taught items identical at code resolution (every label's G column and
    base drive within CONE_RESOLUTION_ULPS ulps of that label's max |G|) with different labels."""
    res = [
        CONE_RESOLUTION_ULPS * float(np.spacing(max(float(np.abs(g).max()), 1e-300)))
        for g in g_rows
    ]
    pairs = []
    for x in range(len(ys)):
        for x2 in range(x + 1, len(ys)):
            if ys[x] == ys[x2]:
                continue
            if all(
                float(np.abs(g[:, x] - g[:, x2]).max()) <= res[k]
                and abs(float(base[x, k] - base[x2, k])) <= res[k]
                for k, g in enumerate(g_rows)
            ):
                pairs.append((x, x2))
    return pairs


def _bounded_system(rows, deltas, threshold, e_rows, w0, w_max, signs):
    """r2 sec 13.3: S_B as A c <= b with b exact (Fractions of the float data), NO box on c. Returns
    None when a fixed weight (all-zero signs, or an all-zero E column) is already over the band."""
    n_lab, nc = len(signs), rows.shape[1] // len(signs)
    t = Fraction(float(threshold))
    a = [list(-r) for r in rows]
    b = [Fraction(float(d)) - t for d in deltas]
    wm = Fraction(float(w_max))
    for k in range(n_lab):
        e = np.asarray(e_rows[k], float)
        moving = any(s != "zero" for s in signs[k])
        for i in range(e.shape[1]):
            w = Fraction(float(w0[k, i]))
            if not moving or not e[:, i].any():
                if abs(w) > wm:
                    return None
                continue
            row = np.zeros(n_lab * nc)
            row[k * nc : (k + 1) * nc] = e[:, i]
            a += [list(row), list(-row)]
            b += [wm - w, wm + w]
    return {"A": np.array(a, float), "b": b, "c_box": None}


def _bounded_check(sb, flat, opts):
    """An auxiliary LP proposes y (y >= 0, sum y = 1, cone conditions on A^T y, minimise b.y); only an
    exact check of y or its limit_denominator snaps gives a certificate."""
    from scipy.optimize import linprog

    a, nr = sb["A"], sb["A"].shape[0]
    a_ub, b_ub, a_eq, b_eq = [], [], [np.ones(nr)], [1.0]
    for j, kind in enumerate(flat):
        col = a[:, j]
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
        A_ub=np.array(a_ub) if a_ub else None,
        b_ub=b_ub or None,
        A_eq=np.array(a_eq),
        b_eq=b_eq,
        bounds=(0, None),
        method="highs",
        options=opts,
    )
    if r.status != 0:
        return None, None
    yf = [max(0.0, float(v)) for v in r.x]
    for source, cand in (
        ("raw", [Fraction(v) for v in yf]),
        *((f"snap 1e{d}", [Fraction(v).limit_denominator(10**d) for v in yf]) for d in (6, 9, 12)),
    ):
        if check_bounded_farkas(a, sb["b"], flat, cand):
            return cand, source
    return None, None


def _needed_w(rows, deltas, threshold, e_rows, w0, signs, bounds, opts):
    """r2 sec 13.4 (report only): min t with every margin >= T and |w_ki| <= t, cone signs, no c box."""
    from scipy.optimize import linprog

    n_lab, nv = len(signs), rows.shape[1]
    nc = nv // n_lab
    a_ub = [np.append(-r, 0.0) for r in rows]
    b_ub = [float(d) - float(threshold) for d in deltas]
    fixed = 0.0
    for k in range(n_lab):
        e = np.asarray(e_rows[k], float)
        moving = any(s != "zero" for s in signs[k])
        for i in range(e.shape[1]):
            if not moving or not e[:, i].any():
                fixed = max(fixed, abs(float(w0[k, i])))
                continue
            row = np.zeros(nv + 1)
            row[k * nc : (k + 1) * nc] = e[:, i]
            row[-1] = -1.0
            a_ub.append(row)
            b_ub.append(-float(w0[k, i]))
            row = -row
            row[-1] = -1.0
            a_ub.append(row)
            b_ub.append(float(w0[k, i]))
    cost = np.zeros(nv + 1)
    cost[-1] = 1.0
    r = linprog(
        cost,
        A_ub=np.array(a_ub),
        b_ub=b_ub,
        bounds=list(bounds) + [(fixed, None)],
        method="highs",
        options=opts,
    )
    return (float(r.x[-1]) if r.status == 0 else None), int(r.status)


# ---- exact rational LP (design g3-exact-posed-certificate r1, 2026-12-07): the one decision path ----
# Moved from the dev tool tests/branch_k_exact_lp.py (A+B 05:47Z, warm start 07:49Z); that file is now
# a thin import of these names (r1 sec 7.3). Dense Fraction tableau, Bland's rule; HiGHS only proposes a
# starting basis, which is built and checked in Fractions (cold two-phase is the fallback).

#: r1 sec 7.2: one budget per decision (base read and any perturbed reads), fixed before any run
EXACT_BUDGET = {"seconds": 600.0, "pivots": 200_000}
EXACT_OVER_BUDGET = "exact certificate over budget"
#: r1 sec 7.4: 7 directions x 2 magnitudes, joint signs from Random(crc32(prefix + system digest))
SENS_DIRECTIONS = ("psp+", "psp-", "T+", "T-", "w_max+", "w_max-", "joint")
SENS_MAGNITUDES = ("ulp", "rel1e-9")
SENS_SEED_PREFIX = "exact-sens:"
UNRESOLVED_SENSITIVE = "UNRESOLVED-SENSITIVE"
#: r1 sec 7.5: unmarked FREE arms are outside this row (disclosed behaviour change)
CONE_FREE_OUT = "CONE_FREE: unmarked FREE arm outside the exact row (no claim leans on it)"

#: pivots done so far by this process
_STATS = {"pivots": 0}
#: the running decision's caps (pivot count and wall-clock deadline); None outside a budgeted call
_LIMIT = {"pivots": None, "deadline": None}


class ExactOverBudget(Exception):
    """The running decision passed EXACT_BUDGET (pivots or wall clock)."""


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
    if _LIMIT["pivots"] is not None and _STATS["pivots"] >= _LIMIT["pivots"]:
        raise ExactOverBudget("pivots")
    if _LIMIT["deadline"] is not None and time.monotonic() > _LIMIT["deadline"]:
        raise ExactOverBudget("seconds")
    _STATS["pivots"] += 1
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
    or 'unbounded'. Columns outside `allowed` never enter."""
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


def _dual_simplex(t, obj, basis, allowed):
    """Dual simplex from a dual-feasible basis (every allowed reduced cost >= 0), Bland-style:
    leaving row = smallest basic index among negative right-hand sides; entering = the allowed
    column with t[p][j] < 0 minimising obj[j] / -t[p][j], ties to the smallest index. Returns
    'optimal' or 'infeasible' (no entering column: the minimised LP has no feasible point)."""
    while True:
        rows = [r for r, row in enumerate(t) if row[-1] < 0]
        if not rows:
            return "optimal"
        p = min(rows, key=lambda r: basis[r])
        best, q = None, None
        for j in allowed:
            v = t[p][j]
            if v < 0:
                ratio = obj[j] / -v
                if best is None or ratio < best:
                    best, q = ratio, j
        if q is None:
            return "infeasible"
        _pivot(t, obj, p, q)
        basis[p] = q


def _highs_hint(a, b, g, kinds, cols):
    """Columns of the dual tableau that HiGHS's float optimum says are basic: dual multipliers
    y_r > 0 (largest first), then slack u_i for canonical x_i at 0. Floats only CHOOSE columns; the
    basis is then built and checked in Fractions."""
    from scipy.optimize import linprog

    res = linprog(
        -np.asarray([float(v) for v in g]),
        A_ub=np.asarray([[float(v) for v in row] for row in a]),
        b_ub=np.asarray([float(v) for v in b]),
        bounds=[_CONE_BOUNDS[k] for k in kinds],
        method="highs",
    )
    if res.status != 0:
        return []
    y = -np.asarray(res.ineqlin.marginals, float)
    tol = 1e-12 * max(1.0, float(np.abs(y).max()) if y.size else 1.0)
    hint = [int(r) for r in sorted(np.flatnonzero(y > tol), key=lambda r: -y[r])]
    x = [max(s * float(res.x[j]), 0.0) for j, s in cols]
    m_rows = len(a)
    hint += [m_rows + i for i in sorted(range(len(cols)), key=lambda i: x[i]) if x[i] <= 1e-9]
    # rows tight at the float optimum with a zero multiplier: basic at 0 in a degenerate dual
    slack = np.asarray(res.ineqlin.residual, float)
    stol = 1e-9 * max(1.0, float(np.abs(np.asarray([float(v) for v in b])).max()))
    hint += [int(r) for r in np.flatnonzero((slack <= stol) & (y <= tol))]
    return hint


def _warm_start(t, basis, hint, m_rows, n, b):
    """Place `hint` columns into the basis in place of the artificials (exact pivots), fill any
    artificial row left with another real column (or drop it as redundant), then classify the
    exact basis: 'verified' (primal and dual feasible: optimal as it stands), 'primal_phase2'
    (feasible, Bland continues from it), 'dual_simplex' (dual feasible) or None (neither: cold)."""
    allowed = m_rows + n
    dummy = [Fraction(0)] * (len(t[0]))
    for q in hint:
        if q >= allowed or q in basis:
            continue
        p = next((r for r in range(len(t)) if basis[r] >= allowed and t[r][q] != 0), None)
        if p is not None:
            _pivot(t, dummy, p, q)
            basis[p] = q
    for p in range(len(t) - 1, -1, -1):
        if basis[p] >= allowed:
            order = list(range(m_rows, allowed)) + list(range(m_rows))
            q = next((j for j in order if j not in basis and t[p][j] != 0), None)
            if q is None:
                del t[p], basis[p]
                continue
            _pivot(t, dummy, p, q)
            basis[p] = q
    obj = [Fraction(0)] * len(t[0])
    for r in range(m_rows):
        obj[r] = b[r]
    for p, q in enumerate(basis):
        f = obj[q]
        if f:
            obj = [o - f * v for o, v in zip(obj, t[p], strict=False)]
    feasible = all(row[-1] >= 0 for row in t)
    optimal = all(obj[j] >= 0 for j in range(allowed))
    if feasible and optimal:
        return "verified", obj
    if feasible:
        return "primal_phase2", obj
    if optimal:
        return "dual_simplex", obj
    return None, obj


def _finish(t, obj, basis, m_rows, n, cols, kinds, b, extra):
    y = [Fraction(0)] * m_rows
    for p, q in enumerate(basis):
        if q < m_rows:
            y[q] = t[p][-1]
    # primal x_i = reduced cost of u_i; z_j = sum of signed canonical parts
    x = [obj[m_rows + i] for i in range(n)]
    z = [Fraction(0)] * len(kinds)
    for (j, s), xi in zip(cols, x, strict=False):
        z[j] += s * xi
    value = sum((bb * yy for bb, yy in zip(b, y, strict=False) if yy), Fraction(0))
    return {"status": "optimal", "value": value, "z": z, "y": y, **extra}


def exact_lp_max(a, b, g, kinds, hint=None):
    """Exact max g.z s.t. a z <= b, z by `kinds` (pos z >= 0, neg z <= 0, free, zero z = 0). a: rows
    of numbers (converted exactly to Fractions), b, g: numbers or Fractions. Solves the dual (rows =
    coordinates) by a two-phase tableau simplex. Returns {"status", "value", "z", "y"}; status
    'optimal', 'infeasible' (primal; dual unbounded) or 'unbounded_or_infeasible' (dual infeasible).

    `hint`: None = cold two-phase; "highs" = start from HiGHS's float basis; or a list of
    dual-tableau columns (y_r = r, u_i = len(a) + i). The basis is built and checked exactly; the
    result carries "start" and "pivots_after_start"."""
    a = [[Fraction(v) for v in row] for row in a]
    b = [Fraction(v) for v in b]
    g = [Fraction(v) for v in g]
    cols = _canonical(kinds)
    m_rows, n = len(a), len(cols)
    # dual in standard form: rows i (one per canonical x_i): sum_r a'[r][i] y_r - u_i = g'_i
    t = []
    for i, (j, s) in enumerate(cols):
        coeff = [s * a[r][j] for r in range(m_rows)]
        rhs = s * g[j]
        sg = -1 if rhs < 0 else 1
        u = [Fraction(0)] * n
        u[i] = Fraction(-sg)
        art = [Fraction(0)] * n
        art[i] = Fraction(1)
        t.append([sg * v for v in coeff] + u + art + [sg * rhs])
    width = m_rows + 2 * n
    basis = [m_rows + n + i for i in range(n)]
    if hint is not None:
        cols_hint = _highs_hint(a, b, g, kinds, cols) if hint == "highs" else list(hint)
        tw, bw = [list(row) for row in t], list(basis)
        start, obj = _warm_start(tw, bw, cols_hint, m_rows, n, b)
        p0 = _STATS["pivots"]
        allowed = range(m_rows + n)
        if start is not None:
            extra = {"start": start}
            if start == "primal_phase2" and _simplex(tw, obj, bw, allowed) == "unbounded":
                return {"status": "infeasible", **extra}
            if start == "dual_simplex" and _dual_simplex(tw, obj, bw, allowed) == "infeasible":
                return {"status": "unbounded_or_infeasible", **extra}
            extra["pivots_after_start"] = _STATS["pivots"] - p0
            return _finish(tw, obj, bw, m_rows, n, cols, kinds, b, extra)
        out = exact_lp_max(a, b, g, kinds)
        return {**out, "start": "cold_fallback", "pivots_after_start": _STATS["pivots"] - p0}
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
    return _finish(t, obj, basis, m_rows, n, cols, kinds, b, {})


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


def exact_cone_decide(rows, deltas, threshold, e_rows, w0, w_max, signs, *, reduce=True, warm=True):
    """The branch K questions decided exactly on one system (r2 sec 13 definitions, exact r1 sec 1).
    Step 1 (no band, margin cap 1): max m over the cone; m* <= 0 -> CAPACITY_IN_CONE with the exact
    dual passed through check_cone_farkas. Band (w_max not None): max m over S_B's band rows; m* >= T
    -> WITNESS_IN_BAND (|w| <= w_max and the margin verified in Fractions; the caller's real read
    decides SEPARABLE_IN_CONE); m* < T -> CAPACITY_IN_BAND with the exact dual passed through
    check_bounded_farkas on S_B at T. Anything else reads UNRESOLVED with its reason."""
    n_lab = len(signs)
    nc = rows.shape[1] // n_lab
    w0 = np.asarray(w0, float)
    flat = [s for k in range(n_lab) for s in signs[k]]
    kinds = flat + ["free"]
    out = {"T": threshold, "flat": flat}
    a1 = [list(-r) + [1.0] for r in rows] + [[0.0] * len(flat) + [1.0]]
    b1 = [Fraction(float(d)) for d in deltas] + [Fraction(1)]
    g = [0] * len(flat) + [1]
    hint = "highs" if warm else None
    r1 = exact_lp_max(a1, b1, g, kinds, hint=hint)
    out["step1"], out["start1"] = r1["status"], r1.get("start")
    if r1["status"] != "optimal":
        return {**out, "kind": "UNRESOLVED", "why": f"exact step 1 {r1['status']}"}
    if not check_primal(a1, b1, kinds, r1["z"]):
        return {**out, "kind": "UNRESOLVED", "why": "exact step 1 primal failed check_primal"}
    out["m_cone"] = r1["value"]
    out["cone_c"] = r1["z"][:-1]  # the step-1 primal (column producer's fixed c, layer 2)
    if r1["value"] <= 0:
        matrix = np.vstack(
            [np.hstack([rows, deltas[:, None]]), np.eye(1, len(flat) + 1, len(flat))]
        )
        y = r1["y"][: len(rows)] + [Fraction(0)]
        if check_cone_farkas(matrix, flat + ["pos"], y):
            return {
                **out,
                "kind": "CAPACITY_IN_CONE",
                "farkas": y,
                "matrix": matrix,
                "signs_flat": flat + ["pos"],
                "support": sum(1 for v in y if v),
            }
        return {**out, "kind": "UNRESOLVED", "why": "exact dual failed check_cone_farkas"}
    out["cone_witness_c"] = r1["z"][:-1]
    if w_max is None:
        return {**out, "kind": "UNRESOLVED", "why": "no band (w_max None)"}
    if reduce:
        sb0 = _bounded_system(rows, deltas, 0.0, e_rows, w0, w_max, signs)
        if sb0 is None:
            return {**out, "kind": "UNRESOLVED", "why": OVER_BAND_START}
        band_a = [list(r) for r in sb0["A"][len(rows) :]]
        band_b = sb0["b"][len(rows) :]
    else:
        band_a, band_b = _full_band_rows(e_rows, w0, w_max, signs, nc)
    a2 = [list(-r) + [1.0] for r in rows] + [list(r) + [0.0] for r in band_a]
    b2 = [Fraction(float(d)) for d in deltas] + list(band_b)
    r2 = exact_lp_max(a2, b2, g, kinds, hint=hint)
    out["band"], out["start_band"] = r2["status"], r2.get("start")
    if r2["status"] != "optimal":
        return {**out, "kind": "UNRESOLVED", "why": f"exact band LP {r2['status']}"}
    if not check_primal(a2, b2, kinds, r2["z"]):
        return {**out, "kind": "UNRESOLVED", "why": "exact band primal failed check_primal"}
    out["m_band"] = r2["value"]
    c = r2["z"][:-1]
    out["band_c"] = c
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
    if r2["value"] >= Fraction(float(threshold)):
        if out["max_abs_w"] > Fraction(float(w_max)):
            return {**out, "kind": "UNRESOLVED", "why": "exact witness outside the band"}
        return {**out, "kind": "WITNESS_IN_BAND", "weights": w, "margin": r2["value"]}
    lam = r2["y"]
    if reduce:
        sb = _bounded_system(rows, deltas, threshold, e_rows, w0, w_max, signs)
        ok = check_bounded_farkas(sb["A"], sb["b"], flat, lam)
        out["bounded"] = {**sb, "signs": flat}
    else:
        t = Fraction(float(threshold))
        bt = [Fraction(float(d)) - t for d in deltas] + list(band_b)
        at = [list(-r) for r in rows] + band_a
        ok = check_bounded_farkas(at, bt, flat, lam)
    if ok:
        return {
            **out,
            "kind": "CAPACITY_IN_BAND",
            "farkas_band": lam,
            "support": sum(1 for v in lam if v),
        }
    return {**out, "kind": "UNRESOLVED", "why": "exact dual failed check_bounded_farkas"}


def _threshold(lr, g_rows, psp):
    """T = max(D1 one deposit, floor x scale), unchanged (r2 sec 13 Q2)."""
    d1 = float(lr) * max(float(np.abs(g).max()) for g in g_rows)
    scale = float(max(np.abs(psp).max(), 1e-300))
    return d1, max(d1, READER["margin_floor"] * scale)


def exact_cone_read(*, w0, e_rows, psp, ys, signs, lr, w_max, reduce=True, warm=False, base=None):
    """The dev tool's entry point (r1 sec 7.3: tests/branch_k_exact_lp.py re-exports it): build the
    cone system from float data and decide it with exact_cone_decide."""
    n_lab = len(signs)
    psp = np.asarray(psp, float)
    w0 = np.asarray(w0, float)
    g_rows = [np.asarray(e_rows[k], float) @ psp.T for k in range(n_lab)]
    base = psp @ w0.T if base is None else np.asarray(base, float)
    rows, deltas = _cone_rows(base, g_rows, ys, signs)
    _, threshold = _threshold(lr, g_rows, psp)
    return exact_cone_decide(
        rows, deltas, threshold, e_rows, w0, w_max, signs, reduce=reduce, warm=warm
    )


#: weakest last: IN_CONE implies IN_BAND; AT_RESOLUTION does not rule exact feasibility out
CAPACITY_ORDER = ("CAPACITY_IN_CONE", "CAPACITY_IN_BAND", "CAPACITY_AT_RESOLUTION")


def sensitivity_verdict(base_kind, perturbed_kinds):
    """r1 sec 7.1 as amended 2026-12-07 10:11Z (A+B, pre-data): every read (base and the 14
    perturbed) on the same side licenses, and the kind reported is the WEAKEST kind that held on any
    read, with the base kind beside it; any read across sides (or UNRESOLVED) is
    UNRESOLVED-SENSITIVE: not certified, licenses nothing, counted apart."""
    kinds = [base_kind, *perturbed_kinds]
    split = {k: perturbed_kinds.count(k) for k in dict.fromkeys(perturbed_kinds)}  # 14 reads
    if all(k in CAPACITY_ORDER for k in kinds):
        weakest = max(kinds, key=CAPACITY_ORDER.index)
    elif all(k == "SEPARABLE_IN_CONE" for k in kinds):
        weakest = "SEPARABLE_IN_CONE"
    else:
        return {
            "kind": "UNRESOLVED",
            "why": UNRESOLVED_SENSITIVE,
            "verdict": UNRESOLVED_SENSITIVE,
            "base_kind": base_kind,
            "split": split,
        }
    return {
        "kind": weakest,
        "verdict": "licenses",
        "base_kind": base_kind,
        "split": split,
        "flips": sum(k != base_kind for k in perturbed_kinds),
    }


def same_side(base_kind, kind):
    """A perturbed read keeps the licence only on the base's side (CAPACITY kinds / SEPARABLE)."""
    if base_kind in CAPACITY_ORDER:
        return kind in CAPACITY_ORDER
    return kind == base_kind == "SEPARABLE_IN_CONE"


def perturb_until_crossing(base_kind, reads):
    """Cost fold (ii), A+B 2026-12-07 11:12Z: run the perturbed reads in their fixed order and stop
    at the first one that leaves the base's side (or is not a CAPACITY kind on a CAPACITY base): the
    licence is gone then. When every read stays on the side, all of them run (weakest-kind
    reporting needs them all). `reads` yields (direction, magnitude, thunk -> kind)."""
    out = []
    for d, mag, read in reads:
        kind = read()
        out.append({"direction": d, "magnitude": mag, "kind": kind})
        if not same_side(base_kind, kind):
            break
    return out


def _system_digest(w0, e_rows, psp, ys, signs, lr, w_max):
    h = hashlib.sha256()
    for arr in (w0, psp, *e_rows):
        h.update(np.ascontiguousarray(np.asarray(arr, float)).tobytes())
    h.update(json.dumps([list(ys), signs, float(lr), w_max]).encode())
    return h.hexdigest()[:16]


def _nudge(x, sign, magnitude):
    """x moved in direction `sign` (+1 / -1 per entry) by one ulp or by a relative 1e-9."""
    x = np.asarray(x, float)
    if magnitude == "ulp":
        return np.nextafter(x, np.asarray(sign, float) * np.inf)
    return x * (1.0 + np.asarray(sign, float) * 1e-9)


def _perturbations(w0, e_rows, psp, ys, signs, lr, w_max):
    """The 14 fixed perturbations (r1 sec 7.4): (direction, magnitude, psp, T multiplier sign,
    w_max)."""
    seed = zlib.crc32(
        (SENS_SEED_PREFIX + _system_digest(w0, e_rows, psp, ys, signs, lr, w_max)).encode()
    )
    rng = random.Random(seed)
    psp = np.asarray(psp, float)
    joint_psp = np.array([[rng.choice((-1, 1)) for _ in row] for row in psp])
    joint_t, joint_w = rng.choice((-1, 1)), rng.choice((-1, 1))
    one = np.ones_like(psp)
    out = []
    for mag in SENS_MAGNITUDES:
        for d in SENS_DIRECTIONS:
            p, ts, wm = psp, 0, w_max
            if d in ("psp+", "psp-"):
                p = _nudge(psp, one if d == "psp+" else -one, mag)
            elif d in ("T+", "T-"):
                ts = 1 if d == "T+" else -1
            elif d in ("w_max+", "w_max-") and w_max is not None:
                wm = float(_nudge(w_max, 1 if d == "w_max+" else -1, mag))
            elif d == "joint":
                p, ts = _nudge(psp, joint_psp, mag), joint_t
                if w_max is not None:
                    wm = float(_nudge(w_max, joint_w, mag))
            out.append((d, mag, p, ts, wm))
    return out


def cone_core(*, w0, e_rows, psp, ys, signs, lr, w_max, base=None, budget=None, t_shift=None):
    """Branch K on the cone C = {w_k = w0_k + E_k^T c_k, c by `signs`} (r1 sec 4, 11.2), decided by the
    exact core (exact design r1): resolution rule first, FREE arms out of scope, then exact step 1 and
    band. A float status or float margin never decides; HiGHS only proposes a starting basis.

    Called without t_shift this is one DECISION: the base read, plus the 14 perturbed reads on any
    CAPACITY or SEPARABLE base (amended 10:11Z), all under one `budget` (EXACT_BUDGET by default). t_shift = (sign, magnitude)
    is one perturbed or base read inside a decision (no budget set-up, no sensitivity)."""
    if t_shift is None:
        return _cone_decision(
            dict(w0=w0, e_rows=e_rows, psp=psp, ys=ys, signs=signs, lr=lr, w_max=w_max, base=base),
            EXACT_BUDGET if budget is None else budget,
        )
    n_lab = len(signs)
    psp = np.asarray(psp, float)
    g_rows = [np.asarray(e_rows[k], float) @ psp.T for k in range(n_lab)]  # G_k[x', x]
    base = psp @ np.asarray(w0, float).T if base is None else np.asarray(base, float)
    merged = _resolution_merge(g_rows, base, ys)
    if merged:  # r2 sec 13.5: rests on the pinned resolution rule, not on exact infeasibility
        return {
            "kind": "CAPACITY_AT_RESOLUTION",
            "label": CONE_RESOLUTION_LABEL,
            "code_resolution_merge": merged,
            "decided_by": "resolution",
        }
    if any(s == "free" for row in signs for s in row):  # r1 sec 7.5
        return {"kind": "UNRESOLVED", "why": CONE_FREE_OUT, "decided_by": "scope"}
    rows, deltas = _cone_rows(base, g_rows, ys, signs)
    d1, threshold = _threshold(lr, g_rows, psp)
    if t_shift[0]:
        threshold = float(_nudge(threshold, t_shift[0], t_shift[1]))
    out = {"D1": d1, "threshold": threshold, "w_max": w_max, "decided_by": "exact"}
    out["gmax"] = max(float(np.abs(g).max()) for g in g_rows)
    out["system_size"] = [len(rows), rows.shape[1] + 1]
    r = exact_cone_decide(rows, deltas, threshold, e_rows, w0, w_max, signs)
    out["start1"], out["start_band"] = r.get("start1"), r.get("start_band")
    if "m_cone" in r:
        out["margin_no_band"] = float(r["m_cone"])
        out["m_cone_exact"] = str(r["m_cone"])
    if "m_band" in r:
        out["margin"] = float(r["m_band"])
        out["m_band_exact"] = str(r["m_band"])
    if r["kind"] == "CAPACITY_IN_CONE":
        return {
            **out,
            "kind": "CAPACITY_IN_CONE",
            "farkas": r["farkas"],
            "matrix": r["matrix"],
            "signs_flat": r["signs_flat"],
        }
    if r["kind"] == "WITNESS_IN_BAND":
        w = np.array([[float(v) for v in row] for row in r["weights"]])
        max_w = float(np.abs(w).max())
        return {
            **out,
            "kind": "SEPARABLE_IN_CONE",
            "weights": w,
            "max_abs_w": max_w,
            "band_edge": max_w >= float(w_max) - READER["tol"],  # r2 sec 13.6
        }
    if "m_band" in r or "bounded" in r:
        out["gap"] = [out.get("margin"), threshold]
    if "bounded" in r:
        out["bounded"] = r["bounded"]
    if r["kind"] == "CAPACITY_IN_BAND":
        return {
            **out,
            "kind": "CAPACITY_IN_BAND",
            "farkas_band": r["farkas_band"],
            "farkas_band_source": "exact dual",
            "label": CONE_BAND_LABEL,
            "disclosure": CONE_BAND_DISCLOSURE,
        }
    return {**out, "kind": "UNRESOLVED", "why": r["why"]}


def _cone_decision(kw, budget):
    """r1 sec 7.1-7.2 as amended 10:11Z: base read, the 14 perturbed reads, one budget for all."""
    p0, t0 = _STATS["pivots"], time.monotonic()
    outer = _LIMIT["pivots"] is None and _LIMIT["deadline"] is None
    if outer:
        _LIMIT["pivots"] = p0 + int(budget["pivots"])
        _LIMIT["deadline"] = t0 + float(budget["seconds"])
    try:
        r = cone_core(**kw, t_shift=(0, "ulp"))
        r["sensitivity"] = None
        # amended 10:11Z (A+B): every CAPACITY or SEPARABLE base runs all 14 perturbed reads
        if r["kind"] in CAPACITY_ORDER or r["kind"] == "SEPARABLE_IN_CONE":
            pert = _perturbations(
                kw["w0"], kw["e_rows"], kw["psp"], kw["ys"], kw["signs"], kw["lr"], kw["w_max"]
            )
            reads = perturb_until_crossing(
                r["kind"],
                (
                    (
                        d,
                        mag,
                        lambda p=p, ts=ts, mag=mag, wm=wm: cone_core(
                            **{**kw, "psp": p, "w_max": wm}, t_shift=(ts, mag)
                        )["kind"],
                    )
                    for d, mag, p, ts, wm in pert
                ),
            )
            v = sensitivity_verdict(r["kind"], [x["kind"] for x in reads])
            r["sensitivity_reads_run"] = len(reads)
            r["sensitivity"], r["sensitivity_verdict"] = reads, v["verdict"]
            r["base_kind"], r["sensitivity_split"] = v["base_kind"], v["split"]
            if v["kind"] == "UNRESOLVED":
                r = {**r, "kind": "UNRESOLVED", "why": UNRESOLVED_SENSITIVE}
            elif v["kind"] != r["kind"]:
                r = {**r, "kind": v["kind"]}
                if v["kind"] == "CAPACITY_IN_BAND":
                    r.update(label=CONE_BAND_LABEL, disclosure=CONE_BAND_DISCLOSURE)
                elif v["kind"] == "CAPACITY_AT_RESOLUTION":
                    r["label"] = CONE_RESOLUTION_LABEL
        r["over_budget"] = False
    except ExactOverBudget as e:
        r = {
            "kind": "UNRESOLVED",
            "why": EXACT_OVER_BUDGET,
            "over_budget": True,
            "budget_hit": str(e),
            "decided_by": "exact",
            "sensitivity": None,
        }
    finally:
        if outer:
            _LIMIT["pivots"] = _LIMIT["deadline"] = None
    r["exact_pivots"] = _STATS["pivots"] - p0
    r["exact_seconds"] = round(time.monotonic() - t0, 3)
    if r["kind"] in ("CAPACITY_IN_BAND", "UNRESOLVED") and "gap" in r:
        r["needed_w"], r["lp_status_needed_w"] = _needed_w_report(kw, r["threshold"])
    return r


def _needed_w_report(kw, threshold):
    """r2 sec 13.4, report only (float), beside every band reading that is not a witness."""
    n_lab, signs = len(kw["signs"]), kw["signs"]
    psp = np.asarray(kw["psp"], float)
    g_rows = [np.asarray(kw["e_rows"][k], float) @ psp.T for k in range(n_lab)]
    base = kw["base"]
    base = psp @ np.asarray(kw["w0"], float).T if base is None else np.asarray(base, float)
    rows, deltas = _cone_rows(base, g_rows, kw["ys"], signs)
    bounds = [_CONE_BOUNDS[s] for k in range(n_lab) for s in signs[k]]
    opts = {
        "primal_feasibility_tolerance": READER["tol"],
        "dual_feasibility_tolerance": READER["tol"],
    }
    w0 = np.asarray(kw["w0"], float)
    return _needed_w(rows, deltas, threshold, kw["e_rows"], w0, signs, bounds, opts)


def cone_system(learner, codes, ys, signs):
    """The cone build `_branch_k` certifies, as data (unit-source part 2 layer 2: the column
    producer rebuilds it on staged probe keys): (rows, deltas, inputs) with inputs = the
    exact_cone_read keywords (w0, e_rows, psp, ys, signs, lr, w_max)."""
    from snn_data_lake.readout.posed_problem import canonical_out_w_max

    n_lab = len(learner.neurons)
    codes = [list(c) for c in codes]
    _rank_reader(learner)
    psp = np.array([[learner._psp(learner.t_post - t) for t in code] for code in codes])
    e_rows = [_eligibility_rows(learner, k, codes) for k in range(n_lab)]
    w0 = np.array([list(n.w) for n in learner.neurons])
    g_rows = [np.asarray(e_rows[k], float) @ psp.T for k in range(n_lab)]
    rows, deltas = _cone_rows(psp @ w0.T, g_rows, ys, signs)
    inputs = {
        "w0": w0,
        "e_rows": e_rows,
        "psp": psp,
        "ys": list(ys),
        "signs": signs,
        "lr": max(float(n.lr) for n in learner.neurons),
        "w_max": canonical_out_w_max(n_lab, learner.seed),
    }
    return rows, deltas, inputs


def _branch_k(learner, ranks_list, ys, arm, neuron_mask, log, teach_mask=None, reader_teach=None):
    """r1: coverage, the two LPs, and the real-read verification of a separator on a detached copy."""
    from snn_data_lake.readout.posed_problem import canonical_out_w_max

    why = cone_coverage(learner, arm, reader_teach)
    log.update(
        {
            "branch": "K",
            "arm": arm,
            "rule_digest": cone_rule_digest(learner, arm, reader_teach),
            **({} if reader_teach is None else {"reader_teach": reader_teach}),
        }
    )
    if why is not None:
        return Diagnosis("UNRESOLVED", 0, log={**log, "why": why})
    n_lab = len(learner.neurons)
    codes = [list(r) for r in ranks_list]
    _rank_reader(learner)
    psp = np.array([[learner._psp(learner.t_post - t) for t in code] for code in codes])
    e_rows = [_eligibility_rows(learner, k, codes) for k in range(n_lab)]
    w0 = np.array([list(n.w) for n in learner.neurons])
    w_max = canonical_out_w_max(n_lab, learner.seed)
    lr = max(float(n.lr) for n in learner.neurons)
    r = cone_core(
        w0=w0,
        e_rows=e_rows,
        psp=psp,
        ys=ys,
        signs=cone_signs(arm, ys, n_lab, neuron_mask, reader_teach),
        lr=lr,
        w_max=w_max,
    )
    log.update(
        {
            k: r[k]
            for k in (
                "margin_no_band",
                "D1",
                "threshold",
                "w_max",
                "margin",
                "gap",
                "why",
                "max_abs_w",
                "step1_why",
                "band_edge",
                "needed_w",
                "lp_status_needed_w",
                "code_resolution_merge",
                "decided_by",
                "lp_status_no_band",
                "lp_status_band",
                "farkas_band_source",
                "m_cone_exact",
                "m_band_exact",
                "start1",
                "start_band",
                "system_size",
                "sensitivity",
                "sensitivity_verdict",
                "base_kind",
                "sensitivity_split",
                "sensitivity_reads_run",
                "over_budget",
                "budget_hit",
                "exact_pivots",
                "exact_seconds",
            )
            if k in r
        }
    )
    if (
        "farkas_band" in r
    ):  # A 05:43Z: support size + the non-zero entries, for an independent check
        nz = {i: str(v) for i, v in enumerate(r["farkas_band"]) if v != 0}
        log.update({"farkas_band_support": len(nz), "farkas_band_nonzero": nz})
    if "farkas" in r:  # unit-source re-cut: the cone licence's support, as the band one above
        nz = {i: str(v) for i, v in enumerate(r["farkas"]) if v != 0}
        log.update({"farkas_support": len(nz), "farkas_nonzero": nz})
    log["w_max_source"] = "canonical stack w_max via label_band (borrowed: Part D has no stack)"
    log["teach_mask_held"] = None if teach_mask is None else sum(not b for b in teach_mask)
    if r["kind"] == "CAPACITY_IN_CONE":
        log["label"] = CONE_CAPACITY_LABEL
        return Diagnosis("CAPACITY_IN_CONE", 0, log=log)
    if r["kind"] == "CAPACITY_IN_BAND":  # r2 sec 13.3
        log.update({"label": CONE_BAND_LABEL, "disclosure": CONE_BAND_DISCLOSURE})
        return Diagnosis("CAPACITY_IN_BAND", 0, log=log)
    if r["kind"] == "CAPACITY_AT_RESOLUTION":  # r2 sec 13.5
        log["label"] = CONE_RESOLUTION_LABEL
        return Diagnosis("CAPACITY_AT_RESOLUTION", 0, log=log)
    if (
        r["kind"] == "SEPARABLE_IN_CONE"
        and neuron_mask is None
        and (teach_mask is None or not all(teach_mask))
    ):
        log.update({"why": MASK_NOT_THREADED, "real_read_reached": False})
        return Diagnosis("UNRESOLVED", 0, log=log)
    if r["kind"] == "SEPARABLE_IN_CONE":
        log["real_read_reached"] = True
        probe = _detached_copy(learner)
        for k, n in enumerate(probe.neurons):
            n.w = [float(v) for v in r["weights"][k]]
        reads = [probe._argmax_label(code) for code in codes]
        if reads == list(ys):
            log.update({"label": CONE_SEPARABLE_LABEL, "superset": CONE_SUPERSET})
            sep = Separator(
                [list(map(float, row)) for row in r["weights"]], [probe.responses[i] for i in reads]
            )
            return Diagnosis("SEPARABLE_IN_CONE", 0, separator=sep, log=log)
        log.update({"why": "the band separator failed the real read", "gap": [r["margin"], None]})
    return Diagnosis("UNRESOLVED", 0, log=log)


def diagnose_posed(
    learner,
    ranks_list,
    turns_list,
    labels,
    *,
    units=(),
    digests=None,
    arm=None,
    neuron_mask=None,
    teach_mask=None,
    reader_teach=None,
):
    """Gate 10 (design gate10-posed-certificate-DESIGN-1206.md r1): the diagnosis on the code the
    posed read uses -- `ranks_list` is the reader learner's OWN encode of each taught item's probe-turn
    features (`PosedActor.posed_keys`), so the lift is over (line, rank) of THAT code. Grown units act
    through the pool feed and are inside the key, never separate columns; `units` is recorded only.
    k > 0: identical turn lists under different labels = DATA; else STATE, reported, NO growth (the
    returned kind is UNRESOLVED). k = 0: an exact lift witness = CAPACITY; otherwise UNRESOLVED (the
    separator is not searched until the cone is reviewed, so SEPARABLE never comes from here)."""
    ys = [learner.responses.index(lab) for lab in labels]
    keys = [lift_keys(r) for r in ranks_list]
    log = {
        "code": "posed",
        "learner": type(learner).__qualname__,
        "n_in": learner.n_in,
        "units": sorted(u.unit_id for u in units),
        "digests": dict(digests or {}),
    }
    k = contradiction_count(keys, ys)
    if k > 0:
        same = {}
        for key, y, turns in zip(keys, ys, turns_list):
            same.setdefault(key, []).append((y, tuple(turns)))
        data = any(
            len({y for y, t in group if t == t0}) > 1 for group in same.values() for _, t0 in group
        )
        if data:
            return Diagnosis("DATA", k, log=log)
        return Diagnosis("UNRESOLVED", k, log={**log, "part_d_kind": "STATE", "why": PART_D_STATE})
    w = farkas_witness(keys, ys, len(learner.responses))
    if w is not None:
        return Diagnosis("CAPACITY", 0, witness=w, log={**log, "path": w.path})
    if arm is not None:  # branch K (r1): the arm's reachable cone; no arm keeps point 6's reading
        return _branch_k(learner, ranks_list, ys, arm, neuron_mask, log, teach_mask, reader_teach)
    return Diagnosis("UNRESOLVED", 0, log={**log, "why": PART_D_CONE})


def posed_stale(diagnosis, digests):
    """Gate 10 r1 point 2: the names of the key's inputs whose digest differs from the ones the
    diagnosis was computed under (fork, units, feed, afferents, encoding). Non-empty = STALE: the
    certificate is never reused, it is recomputed on the decision's own state."""
    held = (diagnosis.log or {}).get("digests") or {}
    return sorted(k for k in set(held) | set(digests) if held.get(k) != digests.get(k))


def main():
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    intents = ["GREET", "GOAL", "ARM", "CONSCIOUS", "STATUS", "MEMORY", "SLEEP", "HELP", "OTHER"]
    texts = ["cat dog sun sky", "cat dog sky sun", "dog cat sun sky", "dog cat sky sun"]
    xor = ["GREET", "GOAL", "GOAL", "GREET"]
    twin = ["GREET", "GREET", "GOAL", "GOAL"]
    learner = SpikingInteractionLearner(intents, n_in=52, seed=9900, t_post=6)
    d = diagnose(learner, texts, xor)
    assert d.kind == "CAPACITY", d.kind
    keys = [lift_keys(r) for r in item_ranks(learner, texts)]
    ys = [intents.index(x) for x in xor]
    bad = dict(d.witness.lam)
    first = next(iter(bad))
    bad[first] *= 2
    assert not check_farkas(keys, ys, bad), "red: a doubled multiplier must fail the exact check"
    assert diagnose(learner, texts, twin).kind == "SEPARABLE"
    print(
        f"capacity_certificate: XOR CAPACITY (path {d.witness.path}), twin SEPARABLE, doubled-multiplier red fires"
    )


if __name__ == "__main__":
    main()
