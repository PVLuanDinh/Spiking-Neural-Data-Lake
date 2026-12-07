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
from dataclasses import dataclass, field
from fractions import Fraction

import numpy as np

from snn_data_lake.readout.interaction_learning import text_features

GRADIENT_CLAIM = {
    "_constraints": (
        "NOT_A_RULE",
        "lists the multiclass constraint index pairs (item, competitor label) in a fixed order for the "
        "Farkas check; it reads labels and returns a list, changes no weight and computes no update",
    ),
}

_TOL = 1e-9  # LP support threshold: a multiplier below it is treated as zero before the exact check


def item_ranks(learner, texts):
    """The learner's frozen rank code (one integer latency per input synapse) for each text."""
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


def separating_witness(learner, texts, labels, margin=1.0):
    """A weight setting that reads every item right through the REAL float `route_text` (G2's witness
    pattern), or None. Found by the Kesler LP on the PSP code; accepted only on the real reader's reads.
    The caller's learner is never modified (a deep copy carries the weights). The copy leaves the
    learner's `event_sink` OUT (dated 2026-12-05): on a real Brain it is a bound Brain method holding a
    lock, which cannot be copied, and a probe must never journal through the brain's sink."""
    from scipy.optimize import linprog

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


def _detached_copy(learner):
    """A deep copy of the learner with every sink left out and set to None on the copy (a Brain-bound
    learner's event sink is a bound Brain method holding a lock; a plain function sink is atomic to
    `deepcopy` and would be SHARED by the copy, so the memo alone is not enough)."""
    memo = {id(s): None for s in (getattr(learner, n, None) for n in _SINKS) if s is not None}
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
    held_neuron = learner._g9_neuron_mask
    # features of the c-variables: K_k[x, n] = E_k[n] . psp[x]
    kern = [psp @ _eligibility_rows(learner, k, tcodes).T for k in range(n_lab)]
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
    elig_b = None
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
                [w0[k] + c[k] @ _eligibility_rows(learner, k, tcodes) for k in range(n_lab)]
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
        sep, log = stack_separating_witness(learner, texts, labels)
        return _stack_labelled(learner, sep, log)
    sep = separating_witness(learner, texts, labels)
    if sep is not None:
        return Diagnosis("SEPARABLE", 0, separator=sep)
    return Diagnosis("UNRESOLVED", 0)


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


def cone_core(*, w0, e_rows, psp, ys, signs, lr, w_max, base=None):
    """Branch K's two LPs on the cone C = {w_k = w0_k + E_k^T c_k, c by `signs`} (r1 sec 4, 11.2)."""
    from scipy.optimize import linprog

    n_lab, nc = len(signs), len(ys)
    psp = np.asarray(psp, float)
    g_rows = [np.asarray(e_rows[k], float) @ psp.T for k in range(n_lab)]  # G_k[x', x]
    if base is None:
        base = psp @ np.asarray(w0, float).T  # base[x, k] = w0_k . psp(x)
    merged = _resolution_merge(g_rows, np.asarray(base, float), ys)
    if merged:  # r2 sec 13.5: rests on the pinned resolution rule, not on exact infeasibility
        return {
            "kind": "CAPACITY_AT_RESOLUTION",
            "label": CONE_RESOLUTION_LABEL,
            "code_resolution_merge": merged,
            "decided_by": "resolution",
        }
    rows, deltas = _cone_rows(base, g_rows, ys, signs)
    bounds = [_CONE_BOUNDS[s] for k in range(n_lab) for s in signs[k]]
    flat = [s for k in range(n_lab) for s in signs[k]]
    nvar = n_lab * nc + 1
    opts = {
        "primal_feasibility_tolerance": READER["tol"],
        "dual_feasibility_tolerance": READER["tol"],
    }
    # step 1, no box: maximise m in [0, cap] subject to delta + coeffs . c >= m
    a1 = np.hstack([-rows, np.ones((len(rows), 1))])
    cost = np.zeros(nvar)
    cost[-1] = -1.0
    r1 = linprog(
        cost,
        A_ub=a1,
        b_ub=deltas,
        bounds=bounds + [(0.0, READER["margin_cap"])],
        method="highs",
        options=opts,
    )
    m_free = float(r1.x[-1]) if r1.status == 0 else 0.0
    out = {"margin_no_band": m_free, "lp_status_no_band": int(r1.status)}
    matrix = np.vstack([np.hstack([rows, deltas[:, None]]), np.eye(1, n_lab * nc + 1, n_lab * nc)])
    signs_flat = flat + ["pos"]
    out["matrix"], out["signs_flat"] = matrix, signs_flat
    if m_free <= READER["tol"]:
        # a Farkas candidate: y >= 0, sum y = 1, sign conditions on M^T y (exactness decides)
        nr = matrix.shape[0]
        a_ub, b_ub, a_eq, b_eq = [], [], [np.ones(nr)], [1.0]
        for j, kind in enumerate(signs_flat):
            col = matrix[:, j]
            if kind == "pos":
                a_ub.append(col)
                b_ub.append(0.0)
            elif kind == "neg":
                a_ub.append(-col)
                b_ub.append(0.0)
            elif kind == "free":
                a_eq.append(col)
                b_eq.append(0.0)
        rf = linprog(
            np.zeros(nr),
            A_ub=np.array(a_ub) if a_ub else None,
            b_ub=b_ub or None,
            A_eq=np.array(a_eq),
            b_eq=b_eq,
            bounds=(0, None),
            method="highs",
            options=opts,
        )
        if rf.status == 0:
            yf = [max(0.0, float(v)) for v in rf.x]
            for cand in (
                [Fraction(v) for v in yf],
                *([Fraction(v).limit_denominator(10**d) for v in yf] for d in (6, 9, 12)),
            ):
                if check_cone_farkas(matrix, signs_flat, cand):
                    return {
                        **out,
                        "kind": "CAPACITY_IN_CONE",
                        "farkas": cand,
                        "decided_by": "step 1",
                    }
            out["step1_why"] = "Farkas candidate failed the exact check"
        else:
            out["step1_why"] = "no separator at margin > 0 and no certificate"
        # r2 sec 13.2 (A+B 05:33Z): a degenerate step 1 no longer stops; step 2 runs
    # step 2, band: |w_ki| <= w_max and margin >= max(D1, floor x scale)
    d1 = float(lr) * max(float(np.abs(g).max()) for g in g_rows)
    scale = float(max(np.abs(psp).max(), 1e-300))
    threshold = max(d1, READER["margin_floor"] * scale)
    out.update({"D1": d1, "threshold": threshold, "w_max": w_max})
    if w_max is None:
        return {
            **out,
            "kind": "UNRESOLVED",
            "why": "no band (w_max None)",
            "gap": [0.0, threshold],
            "decided_by": "step 2",
        }
    a_band, b_band = [], []
    w0 = np.asarray(w0, float)
    for k in range(n_lab):
        if all(s == "zero" for s in signs[k]):
            continue
        e = np.asarray(e_rows[k], float)  # nc x n_in
        for i in range(e.shape[1]):
            row = np.zeros(nvar)
            row[k * nc : (k + 1) * nc] = e[:, i]
            a_band += [row, -row]
            b_band += [w_max - w0[k, i], w_max + w0[k, i]]
    # the SEPARABLE side only: a box on c shrinks the set, so it stays conservative (free signs gave
    # HiGHS status 4 unboxed on ii.twin, first read 2026-12-07)
    box = READER["box"]
    boxed = [(-box if lo is None else lo, box if hi is None else hi) for lo, hi in bounds]
    r2 = linprog(
        cost,
        A_ub=np.vstack([a1] + ([np.array(a_band)] if a_band else [])),
        b_ub=np.concatenate([deltas, np.array(b_band)]) if b_band else deltas,
        bounds=boxed + [(0.0, READER["margin_cap"])],
        method="highs",
        options=opts,
    )
    m_band = float(r2.x[-1]) if r2.status == 0 else 0.0
    out["margin"], out["lp_status_band"] = m_band, int(r2.status)
    if r2.status == 0 and m_band >= threshold:
        c = r2.x[:-1].reshape(n_lab, nc)
        w = np.array([w0[k] + c[k] @ np.asarray(e_rows[k], float) for k in range(n_lab)])
        max_w = float(np.abs(w).max())
        return {
            **out,
            "kind": "SEPARABLE_IN_CONE",
            "weights": w,
            "max_abs_w": max_w,
            "band_edge": max_w >= float(w_max) - READER["tol"],  # r2 sec 13.6
            "decided_by": "step 2",
        }
    # r2 sec 13.3: a step-2 miss runs the bounded exact check (S_B, no c box)
    miss = f"band LP status {r2.status}" if r2.status != 0 else "margin below the band threshold"
    out["gap"] = [m_band if r2.status == 0 else None, threshold]
    out["decided_by"] = "bounded check"
    sb = _bounded_system(rows, deltas, threshold, e_rows, w0, w_max, signs)
    if sb is None:
        return {**out, "kind": "UNRESOLVED", "why": OVER_BAND_START}
    out["bounded"] = {**sb, "signs": flat}
    y, source = _bounded_check(sb, flat, opts)
    out["needed_w"], out["lp_status_needed_w"] = _needed_w(
        rows, deltas, threshold, e_rows, w0, signs, bounds, opts
    )  # report only, beside every bounded-check reading (A+B 05:43Z)
    if y is not None:
        return {
            **out,
            "kind": "CAPACITY_IN_BAND",
            "farkas_band": y,
            "farkas_band_source": source,
            "label": CONE_BAND_LABEL,
            "disclosure": CONE_BAND_DISCLOSURE,
        }
    return {**out, "kind": "UNRESOLVED", "why": f"{miss}; bounded exact check found no certificate"}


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
            )
            if k in r
        }
    )
    if (
        "farkas_band" in r
    ):  # A 05:43Z: support size + the non-zero entries, for an independent check
        nz = {i: str(v) for i, v in enumerate(r["farkas_band"]) if v != 0}
        log.update({"farkas_band_support": len(nz), "farkas_band_nonzero": nz})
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
