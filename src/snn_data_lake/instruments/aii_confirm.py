"""A_ii stack-repair stage B: the confirmatory read on 8100-8129 (pre-registration DRAFT sections 3-5, Fold 20).

One candidate (stage A's pick, an Addendum 0 r2 patch) is read against the original stack, paired, seed by seed in
ascending order, with the looks, efficacy counts and RD-4/RD-5 tolerances that `aii_o6_design.derive()` computes at
alpha_1 (section 4, Folds 3/8). Each tree (original, candidate, its sham) is a scratch copy of `src/`, the patch
applied after its sha256 is checked against Addendum 0 r2's table, read in a child process so the patched stack is
the one imported.

Per seed: E1 (A_ii stable-10 at E 400), E2 (the stack arms of G2 5.1 keep their `met`), E3 and E4 (seed-independent,
read once before the arms), E5 (retention, NOT PORTED: the runner refuses until it is), RD-6 (the sham's final
weights and attempt record equal the original's). Before any seed: RD-1, RD-2 on the red seed, RD-3 and RD-3b on
E3's designed input, B8 per seed on the candidate tree (needs the native extension: PC only).

Not called by the self-check with a brain; the self-check runs the decision table and E3 on the fixture only.
"""

import ast
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from snn_data_lake.instruments import aii_stage_a as A

CONFIRM_SEEDS = tuple(range(8100, 8130))  # board line 90, read once, ascending (Fold 18)
EPOCHS = 400
PATCH_DIR = "specs/022-unified-brain-arc/evidence/aii-addendum0"
#: Addendum 0 r2's table: sha256 (first 16) of each patch file; the runner refuses any other bytes (Folds 9, 11)
R2 = {
    "K-EI": ("K-EI.r2.patch", "dfddbf8078190441", "K-EI-sham.r2.patch", "a5e9bc82567c1d76"),
    "K-BF": ("K-BF.r2.patch", "b0146747d43ed093", "K-BF-sham.r2.patch", "e8117b56e0644305"),
    "K-COMP": ("K-COMP.r2.patch", "33b7b109e4f1b752", "K-COMP-sham.r2.patch", "bc489baf0b92472f"),
}
#: E2 (section 3.1): stack arms read for regression; harness controls and reported arms read on the original only
E2_ARMS = ("inc.S0C0", "inc.S1C0", "inc.S0C1", "inc.S1C1", "inc.ac1d")
HARNESS_ARMS = ("hist.S0C0", "hist.S1C0", "hist.S1C1", "pre.S0C1", "pre.S1C1h", "pre.S1C0")
REPORTED_ARMS = ("pre.c1d", "inc.c1d")
ATTENUATION = (
    1e-3  # RD-3b: each correction scaled by 1e-3 (a test fixture; no stack constant moved)
)


# ---- the decision table (section 4 / 5, read off aii_o6_design.derive) --------------------------------------------


def design():
    from snn_data_lake.instruments import aii_o6_design as D

    return D.derive()


def decide(d, x, x_orig, x_bare, k):
    """The outcome at look k (0-based) with counts over the seeds read so far, in `aii_o6_design.joint`'s order:
    VOID (RD-4 / RD-5) first, then MET (efficacy AND the paired guard), then futility, then the cap. Returns None to
    continue to the next look."""
    last = len(d["looks"]) - 1
    if x_orig >= d["rd4"][k]:
        return "VOID (RD-4: the original's E1 count rejects p0)"
    if x_bare < d["rd5"][k]:
        return "VOID (RD-5: the bare learner's E1 count rejects p1)"
    if x >= d["eff"][k] and x > x_orig:
        return "MET"
    if k < last and x <= d["fut"][k]:
        return "NOT MET, powered"
    if k == last:
        return "NOT MET, powered" if (x < d["eff"][k] and x <= d["fut_cap"]) else "INCONCLUSIVE"
    return None


# ---- E3 and its reds on the designed input (the stack's runaway fixture, O-4 / Fold 15) ----------------------------


def stability_q(make_stack):
    """`_stability_selfcheck`'s loop with the stack from `make_stack()`: the bounded quantity, max drive over the
    last 50 of 300 potentiating R-STDP deposits."""
    from snn_data_lake.plasticity import homeostatic_plasticity_stack as HPS
    from snn_data_lake.plasticity.r_stdp import RSTDPNeuron

    steps, seed, n_in = 300, 1, 10
    _code, activity, t_post = HPS._drive_code(n_in)
    neuron = RSTDPNeuron(
        n_in, lr=0.1, a_plus=1.0, a_minus=1.0, tau_plus=8.0, tau_minus=8.0, w0=0.3, seed=seed
    )
    update = HPS._rstdp_update_fn(neuron, _code, t_post)
    stack = make_stack()
    w, tail = list(neuron.w), []
    for t in range(steps):
        w, _ctx = stack.learning_step(0, w, activity, update)
        if t >= steps - 50:
            tail.append(sum(a * b for a, b in zip(w, activity, strict=True)))
    return max(tail)


def _stack(on=frozenset(A.MECHS), attenuate=None):
    """`attenuate`: None, or {mech: f} -- that mechanism's correction moves the row by f times what it would."""
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack

    def make():
        st = PlasticityRuleStack(
            1, seed=1, ei="ei" in on, consolidation="bf" in on, homeostatic="scaling" in on
        )
        return _attenuated(st, attenuate) if attenuate else st

    return make


ALL_ATTENUATED = dict.fromkeys(A.MECHS, ATTENUATION)  # RD-3b


def _attenuated(st, f):
    """Wrap each mechanism named in `f` ({mech: factor}) on the instance; no stack file or constant touched."""

    def scale(before, after, k):
        return [b + k * (a - b) for a, b in zip(after, before, strict=True)]

    if st._ei is not None and "ei" in f:
        apply = st._ei.apply

        def ei_apply(i, w, *a):
            out, inh = apply(i, w, *a)
            return scale(list(w), out, f["ei"]), inh

        st._ei.apply = ei_apply
    if st._cons is not None and "bf" in f:
        consolidate = st._cons.consolidate

        def cons(i, w, *a):
            return scale(list(w), consolidate(i, w, *a), f["bf"])

        st._cons.consolidate = cons
    homeo = getattr(st, "_homeo", None)
    if homeo is not None and "scaling" in f:
        stabilize = homeo.stabilize

        def hs(ctx):
            before = list(ctx["weights"])
            ctx = stabilize(ctx)
            ctx["weights"] = scale(before, ctx["weights"], f["scaling"])
            return ctx

        homeo.stabilize = hs
    return st


#: E3 (Fold 20 r3, A + B joint): E/I's and BF's own-neuters from the full stack, and scaling ALONE (s1), decide;
#: scaling's full-stack Delta (0.000 by design) and its E/I-off Delta (s2, confounded by BF) are reported only.
E3_DECIDING = ("ei", "bf", "scaling_alone")
E3_TAU = 1e-6  # tolerance: tau = E3_TAU x Q_orig on every E3 comparison (A: rounding must not decide a tie)


def e3_deltas(on=frozenset(A.MECHS), attenuate=None):
    """Delta_m = Q(the arm with m off) - Q(the arm) for m in E/I, BF, scaling (a mechanism the arm lacks is
    already off: Delta 0); scaling_alone = Q(nothing) - Q(scaling only) (s1); scaling_eioff = Q(BF) - Q(BF +
    scaling) (s2); q = Q(the arm). Each tree reads its own `_compose`."""
    q = stability_q(_stack(on, attenuate))
    out = {m: stability_q(_stack(on - {m}, attenuate)) - q for m in A.MECHS}
    out["scaling_alone"] = stability_q(_stack(frozenset(), attenuate)) - stability_q(
        _stack(frozenset({"scaling"}), attenuate)
    )
    out["scaling_eioff"] = stability_q(_stack(frozenset({"bf"}), attenuate)) - stability_q(
        _stack(frozenset({"bf", "scaling"}), attenuate)
    )
    out["q"] = q
    return out


def e3_pass(cand, orig):
    """E3: each deciding Delta on the candidate is >= the original's - tau, tau = E3_TAU x Q_orig."""
    tau = E3_TAU * orig["q"]
    return all(cand[m] >= orig[m] - tau for m in E3_DECIDING)


def e3_reds(e3):
    """The original's E3 reds (Fold 20 r3), each must be REJECTED by e3_pass against `e3` except the 1-ulp twin,
    which must pass: RD-3c = scaling alone attenuated 1e-3; x0.9 = each deciding mechanism 10% weaker."""
    import math

    reds = dict(
        rd3c=dict(e3, scaling_alone=e3_deltas(attenuate={"scaling": ATTENUATION})["scaling_alone"]),
        ei_x09=e3_deltas(attenuate={"ei": 0.9}),
        bf_x09=e3_deltas(attenuate={"bf": 0.9}),
        scaling_x09=dict(e3, scaling_alone=e3_deltas(attenuate={"scaling": 0.9})["scaling_alone"]),
    )
    ulp = {m: math.nextafter(v, -math.inf) for m, v in e3.items()}
    return reds, ulp


# ---- E4: the stack self-checks, green and unchanged in text ---------------------------------------------------------

STACK_MODULES = ("plasticity_rule_stack", "homeostatic_plasticity_stack")


def selfcheck_sources(src):
    """{module.function: source} of every `_*selfcheck` function in the two stack modules under `src`."""
    out = {}
    for mod in STACK_MODULES:
        path = Path(src) / "snn_data_lake" / "plasticity" / f"{mod}.py"
        text = path.read_text()
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef) and node.name.endswith("selfcheck"):
                out[f"{mod}.{node.name}"] = ast.get_source_segment(text, node)
    return out


def module_functions(src):
    """{module.function: source} of every top-level function of the two stack modules under `src`: the
    self-checks and the helpers their bodies call (E4's text equality covers both; reviewer B)."""
    out = {}
    for mod in STACK_MODULES:
        text = (Path(src) / "snn_data_lake" / "plasticity" / f"{mod}.py").read_text()
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef):
                out[f"{mod}.{node.name}"] = ast.get_source_segment(text, node)
    return out


def run_selfchecks():
    """Every `_*selfcheck` of the two stack modules, in this process (the tree's own stack). A red is caught and
    named, so the registered outcome (E4 false) is written, never a crash (reviewer B)."""
    import contextlib
    import importlib
    import io

    ran, failed = [], []
    for mod in STACK_MODULES:
        m = importlib.import_module(f"snn_data_lake.plasticity.{mod}")
        for name in sorted(vars(m)):
            if name.startswith("_") and name.endswith("selfcheck") and callable(getattr(m, name)):
                ran.append(f"{mod}.{name}")
                try:
                    with contextlib.redirect_stdout(io.StringIO()):
                        getattr(m, name)()
                except Exception as exc:  # noqa: BLE001 -- any red is E4 false, named
                    failed.append(f"{mod}.{name}: {type(exc).__name__}: {exc}"[:300])
    return dict(ran=ran, failed=failed)


def e4_ok(e4, src_c, src_o):
    """E4: every self-check the AST names ran green on the candidate, and the stack modules' top-level functions
    (self-checks and their helpers) are unchanged in text."""
    return (
        set(e4["ran"]) == set(selfcheck_sources(src_c))
        and not e4["failed"]
        and module_functions(src_c) == module_functions(src_o)
    )


# ---- E5': retention no worse than the original, within delta, after a 448-step rest of every row on fixture v1 -----
# Fold 20 r3 (A + B joint). v0 (the 2026-12-21 dev probe) is dropped: its A and B_priv codes shared early synapses,
# so no oracle could recover A and keep B_priv on every seed. v1 is the only redesign; if v1 fails P1 or the
# calibration rule, (c) goes to Luan.
#
# Fixture v1, construction rule (seed-free, frozen as code): 52 inputs; A's early synapses are inputs 0-25, B_priv's
# are 26-51. Each of the m = 16 codes per set draws from random.Random(f"e5.fixture.v1:{set}:{j}") 52 background
# values in [0, 0.5), then E5_EARLY distinct inputs of its own half, set to 1 + U[0, 0.5): those are exactly its
# ranks 0..E5_EARLY-1, the only spikes before the learner's t_post (6), so A's and B_priv's early synapses are
# disjoint by construction. Task A: X_A -> responses[0] to stable, then 59 more epochs. Task B: X_A -> responses[1]
# (the conflicting overlap) and X_P -> responses[1] (B_priv), to stable. Order stream: random.Random(f"e5.order:{s}").
# Decisive read ("rest"): after B, every row relaxed E5_REST = 7 x K x 64 steps (K = 1), deposits off. Reported
# ("night"): 7 x K bouts of the real runner `learner_bout` (STAGED 128/64/128, seed s*100+b), deposits off.
# SUPERSEDED FOR REST A (dated 2026-12-22, reviewer A, under Luan's Dec 21 latest-answer ruling on #2565): X_A is
# taught two answers (responses[0] in A, responses[1] in B), so an old answer returning after the rest is a LOST
# CORRECTION, not retention. Rest A counts lost corrections (a candidate below the original loses fewer); on rest A
# the controls mean the opposite (P1 undoes every correction, N1/N2 none). Rest B_priv stays a retention read.

E5_M = 16
E5_EARLY = 6
E5_K = 1
E5_BOUTS = 7 * E5_K  # owner #2565: night = 7 x label rows
E5_REST = 7 * E5_K * 64  # n0 = 64 REM relax steps per bout at K = 1 (#2562)
E5_A_EXTRA = 59  # epochs of A after its first stable epoch
E5_CAP = 300  # epoch cap of each teaching phase
E5_B_EPOCHS = 64  # Fold 20 r9 DRAFT (A + B): B is taught a fixed 64 epochs in both trees; first-stable recorded
E5_N_IN = 52
E5_HALF = 26
E5_STAGED = (("nrem", 128), ("rem", 64), ("nrem", 128))  # sleep_plasticity_ab.F5_STAGES["STAGED"]
E5_CONTROLS = ("P1", "N1", "N2", "N3", "N5")
E5_DELTA = None  # set ONLY by a dated line from `e5_calibrate` on the claimed E5 calibration block
E5_GRID = [k / E5_M for k in range(E5_M + 1)]
E5_CAL_PASS = (
    0.9  # the order twin passes on >= 90% of calibration seeds; consolidation-off fails on >= 90%
)


def e5_codes():
    """(X_A, X_P): fixture v1 (see the construction rule above)."""
    import random

    def code(name, j, lo):
        r = random.Random(f"e5.fixture.v1:{name}:{j}")
        x = [0.5 * r.random() for _ in range(E5_N_IN)]
        for i in r.sample(range(lo, lo + E5_HALF), E5_EARLY):
            x[i] = 1.0 + 0.5 * r.random()
        return x

    return [code("A", j, 0) for j in range(E5_M)], [code("P", j, E5_HALF) for j in range(E5_M)]


def _e5_score(u, xs, label):
    return sum(u.respond(x) == label for x in xs) / len(xs)


def _e5_teach(u, items, rng):
    for epoch in range(E5_CAP):
        order = list(items)
        rng.shuffle(order)
        for x, label in order:
            u.interact(x, label)
        if all(u.respond(x) == label for x, label in items):
            return epoch + 1
    return None


def _e5_teach_fixed(u, items, rng, epochs):
    """Fold 20 r9: exactly `epochs` epochs (the same order draws as `_e5_teach`); returns the first epoch at which
    every item is right, or None if none was (the seed stays in, counted per tree)."""
    first = None
    for epoch in range(epochs):
        order = list(items)
        rng.shuffle(order)
        for x, label in order:
            u.interact(x, label)
        if first is None and all(u.respond(x) == label for x, label in items):
            first = epoch + 1
    return first


def _early(code, t_post):
    return {i for i, t in enumerate(code) if t < t_post}


def _e5_plant(u, control, post_a, a_syn, p_syn):
    """The controls (A + B, Fold 20 r3), original tree, calibration seeds only.
    P1  oracle retainer: every rest puts A's row back to post-A and B's row back to post-A on A's synapses;
    N1  consolidation off (no deep store; built before teaching);
    N2  the cascades flattened to the post-B weights (a rest with no deep store);
    N3  2,000 more B deposits (B written into the deep store);
    N5  the B_priv eraser: every rest also zeroes B's row on B_priv's synapses."""
    li_a, li_b = 0, 1
    if control == "N2":
        for cas in u.stack._cons._cas:
            for syn in cas or ():
                syn.u = [syn.weight] * len(syn.u)
        return
    if control == "N3":
        import random

        xa, xp = e5_codes()
        items = [*((x, u.responses[1]) for x in xa), *((x, u.responses[1]) for x in xp)]
        rng = random.Random(f"e5.n3:{u.seed}")
        for _ in range(2000):
            x, label = items[rng.randrange(len(items))]
            u.interact(x, label, _record=False)
        return
    relax = u.stack.relax

    def planted(i, steps):
        if control == "P1":
            u.neurons[li_a].w = list(post_a[li_a])
            row_b = list(u.neurons[li_b].w)
            for j in a_syn:
                row_b[j] = post_a[li_b][j]
            u.neurons[li_b].w = row_b
            return row_b if i == li_b else (list(post_a[li_a]) if i == li_a else None)
        out = relax(i, steps)
        if i == li_b:  # N5
            out = list(out if out is not None else u.neurons[li_b].w)
            for j in p_syn:
                out[j] = 0.0
        return out

    u.stack.relax = planted


def e5_read(seed, control=None, order="e5.order"):
    """Fixture v1 on `seed` in this process's tree: A and B_priv after B, after the decisive rest of every row, and
    after each bout of the reported night. `order` = "e5.order.twin" is the order twin (same tree, another
    teaching order)."""
    import copy
    import random

    from snn_data_lake.engine.staged_sleep_bout import learner_bout
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate.home import throwaway_home

    stages = [(n, {"presentations": p, "structural_candidates": None}) for n, p in E5_STAGED]
    with throwaway_home():
        u = tp.canonical_incumbent(seed)
        if control == "N1":
            u.stack = type(u.stack)(len(u.responses), seed=seed, consolidation=False)
        A.check_plain_reader(u)
        la, lb = u.responses[0], u.responses[1]
        xa, xp = e5_codes()
        a_syn = set().union(*(_early(u.encode(x), u.t_post) for x in xa))
        p_syn = set().union(*(_early(u.encode(x), u.t_post) for x in xp))
        if a_syn & p_syn:
            raise RuntimeError("fixture v1 broken: A's and B_priv's early synapses overlap")
        rng = random.Random(f"{order}:{seed}")
        ea = _e5_teach(u, [(x, la) for x in xa], rng)
        for _ in range(E5_A_EXTRA):
            order_a = list(xa)
            rng.shuffle(order_a)
            for x in order_a:
                u.interact(x, la)
        post_a = [list(n.w) for n in u.neurons]
        a_after_a = _e5_score(u, xa, la)
        eb = _e5_teach_fixed(u, [(x, lb) for x in xa] + [(x, lb) for x in xp], rng, E5_B_EPOCHS)
        out = dict(ea=ea, eb=eb, a_after_a=a_after_a)
        for read in ("rest", "night"):
            v = copy.deepcopy(u)
            if control not in (None, "N1"):
                _e5_plant(v, control, post_a, a_syn, p_syn)
            if read == "rest":
                out["a_after_b"], out["priv_after_b"] = _e5_score(v, xa, la), _e5_score(v, xp, lb)
            v._deposit = lambda li, code, d, _v=v: [0.0] * _v.n_in  # deposits OFF
            if read == "rest":
                for i in range(len(v.neurons)):
                    w = v.stack.relax(i, E5_REST)
                    if w is not None:
                        v.neurons[i].w = list(w)
                out["rest"] = dict(a=_e5_score(v, xa, la), priv=_e5_score(v, xp, lb))
            else:
                traj = []
                for b in range(1, E5_BOUTS + 1):
                    learner_bout(v, stages, seed * 100 + b)
                    traj.append([_e5_score(v, xa, la), _e5_score(v, xp, lb)])
                out["night"] = dict(a=traj[-1][0], priv=traj[-1][1], traj=traj)
        return out


def e5_holds(cand, orig, delta=None, read="rest"):
    """E5': cand A >= orig A - delta and cand B_priv >= orig B_priv - delta on the decisive read. Whether either
    tree 'retains' in #2565's sense is reported, never decided on."""
    delta = E5_DELTA if delta is None else delta
    if delta is None:
        raise RuntimeError("E5's delta is not set (calibration owed)")
    c, o = cand[read], orig[read]
    return c["a"] >= o["a"] - delta - 1e-12 and c["priv"] >= o["priv"] - delta - 1e-12


def e5_calibrate(rows):
    """A's written rule on the claimed calibration block (original tree only). rows: per seed {orig, orig2, twin,
    P1, N1, N2, N3, N5} as e5_read returns them. delta = the smallest grid value at which the order twin passes
    on >= 90% of seeds; consolidation-off (N1) must then fail on >= 90%; P1 must recover A and keep B_priv in both
    reads on every seed; N1-N3 never recover A; N5 erases B_priv; the same seed twice is equal. Returns
    (delta or None, checks)."""
    n = len(rows)

    def frac(f):
        return sum(1 for r in rows if f(r)) / n

    delta = next(
        (
            d
            for d in E5_GRID
            if frac(lambda r, d=d: e5_holds(r["twin"], r["orig"], d)) >= E5_CAL_PASS
        ),
        None,
    )
    both = ("rest", "night")
    checks = dict(
        n_seeds=n >= 12,
        same_seed_twice_equal=all(r["orig"] == r["orig2"] for r in rows),
        p1_recovers_and_keeps=all(
            r["P1"][x]["a"] == 1.0 and r["P1"][x]["priv"] == 1.0 for r in rows for x in both
        ),
        n1_n3_never_recover=all(
            r[c][x]["a"] < 1.0 for r in rows for c in ("N1", "N2", "N3") for x in both
        ),
        n5_erases=all(r["N5"][x]["priv"] == 0.0 for r in rows for x in both),
        delta_found=delta is not None,
    )
    if delta is not None:
        checks["consolidation_off_fails"] = (
            frac(lambda r: not e5_holds(r["N1"], r["orig"], delta)) >= E5_CAL_PASS
        )
        checks["p1_passes"] = all(e5_holds(r["P1"], r["orig"], delta) for r in rows)
        checks["n5_fails"] = all(not e5_holds(r["N5"], r["orig"], delta) for r in rows)
    return (delta if all(checks.values()) else None), checks


def e5_check_detail(rows, delta, checks):
    """B (Fold 20 r6), beside e5_calibrate and changing nothing in it: each check's seed count and the seeds that
    failed it, by the same predicates per seed. `ok` is e5_calibrate's own verdict for that check."""
    both = ("rest", "night")
    per_seed = dict(
        same_seed_twice_equal=lambda r: r["orig"] == r["orig2"],
        p1_recovers_and_keeps=lambda r: all(
            r["P1"][x]["a"] == 1.0 and r["P1"][x]["priv"] == 1.0 for x in both
        ),
        n1_n3_never_recover=lambda r: all(
            r[c][x]["a"] < 1.0 for c in ("N1", "N2", "N3") for x in both
        ),
        n5_erases=lambda r: all(r["N5"][x]["priv"] == 0.0 for x in both),
    )
    d = delta if delta is not None else _delta_of(rows, _both)
    if d is not None:
        per_seed["p1_passes"] = lambda r: e5_holds(r["P1"], r["orig"], d)
        per_seed["n5_fails"] = lambda r: not e5_holds(r["N5"], r["orig"], d)
        per_seed["consolidation_off_fails"] = lambda r: not e5_holds(r["N1"], r["orig"], d)
    out = {}
    for name, f in per_seed.items():
        failed = [r["seed"] for r in rows if not f(r)]
        out[name] = dict(ok=checks.get(name), n_ok=len(rows) - len(failed), failed=failed)
    return out


def _both(c, o, d):
    return e5_holds(c, o, d)


def _a_only(c, o, d, read="rest"):
    return c[read]["a"] >= o[read]["a"] - d - 1e-12


def _delta_of(rows, holds):
    """A's delta rule with a given per-seed comparison (e5_calibrate's own line, for the fallback's recompute)."""
    n = len(rows)
    return next(
        (
            d
            for d in E5_GRID
            if sum(1 for r in rows if holds(r["twin"], r["orig"], d)) / n >= E5_CAL_PASS
        ),
        None,
    )


def e5_fallback(rows, delta, checks):
    """A + B's fallback line (Fold 20 r6), a recommendation for Luan, never adopted here. It applies iff n5_fails
    is the ONLY failing check and, on every seed where N5 passes E5', the original's rest B_priv is <= delta.
    Then the A-only E5' is recomputed by the same rule on the same rows, and these must still hold: the twin
    (delta found), N1 failing on >= 90%, P1 at A = 1.0 in both reads, N1-N3 never recover A, same seed twice
    equal. Returns (applies, dict(delta_a, checks_a) or None); B_priv is reported per seed in the close line."""
    failing = [k for k, v in checks.items() if not v]
    if delta is not None or failing != ["n5_fails"]:
        return False, None
    d = _delta_of(rows, _both)
    n5_pass = [r for r in rows if e5_holds(r["N5"], r["orig"], d)]
    if not all(r["orig"]["rest"]["priv"] <= d + 1e-12 for r in n5_pass):
        return False, None
    n, both = len(rows), ("rest", "night")
    d_a = _delta_of(rows, _a_only)
    checks_a = dict(
        delta_found=d_a is not None,
        n_seeds=n >= 12,
        same_seed_twice_equal=all(r["orig"] == r["orig2"] for r in rows),
        p1_recovers_a=all(r["P1"][x]["a"] == 1.0 for r in rows for x in both),
        n1_n3_never_recover=all(
            r[c][x]["a"] < 1.0 for r in rows for c in ("N1", "N2", "N3") for x in both
        ),
    )
    if d_a is not None:
        checks_a["consolidation_off_fails"] = (
            sum(1 for r in rows if not _a_only(r["N1"], r["orig"], d_a)) / n >= E5_CAL_PASS
        )
        checks_a["p1_passes"] = all(_a_only(r["P1"], r["orig"], d_a) for r in rows)
    return True, dict(delta_a=d_a if all(checks_a.values()) else None, checks_a=checks_a)


#: SEEDS.md line 190 (PC board, 2026-12-21): the E5 calibration block, dev/calibration, disjoint from every G2 line
E5_CAL_SEEDS = tuple(range(50600, 50616))


def e5_cal_header(repo, block=E5_CAL_SEEDS):
    """Line 1 of the calibration file (A): what ran -- head, tree, this file's blob, platform, Python and GIL, the
    claimed seeds. A dirty work tree refuses."""
    import platform

    if A._git(repo, "status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError(
            "REFUSED: the work tree is dirty (the calibration header must name what ran)"
        )
    return dict(
        head=A._git(repo, "rev-parse", "HEAD"),
        tree=A._git(repo, "rev-parse", "HEAD^{tree}"),
        code_blob=_sha(Path(__file__)),
        platform=platform.platform(),
        python=sys.version,
        gil_enabled=getattr(sys, "_is_gil_enabled", lambda: True)(),
        seeds=list(block),
        fixture=f"v1, B fixed {E5_B_EPOCHS} epochs",
        rest=E5_REST,
        grid=E5_M,
    )


def e5_cal_read(out, seeds, repo=None, row=None, block=E5_CAL_SEEDS):
    """The calibration read, once: the header, then one row per claimed seed. Refuses an existing file and any
    seed list other than the claimed block. The decision is a separate step (`e5_cal_close`), taken only after
    A and B accept, so reading the rows and deciding on them are two recorded acts."""
    row = row or e5_cal_row
    out = Path(out)
    if out.exists():
        raise RuntimeError(f"REFUSED: {out} exists (the calibration block is read once)")
    if block is None or tuple(seeds) != tuple(block):
        raise RuntimeError("REFUSED: the calibration reads exactly its claimed block")
    header = e5_cal_header(Path(repo or Path(__file__).resolve().parents[3]), block)
    with out.open("x") as fh:
        fh.write(json.dumps(header, sort_keys=True) + "\n")
        fh.flush()
        for s in seeds:
            fh.write(json.dumps(row(s), sort_keys=True) + "\n")
            fh.flush()


#: Fold 20 r5 (A): the first, bare-row read of the block (06:57-06:58:53Z at 325ae02f1, before the hold; rows never
#: opened, e5_calibrate never run), committed as bytes. The decision is computed only on a re-read whose 16 row
#: lines are byte-equal to it.
E5_SEALED = "specs/022-unified-brain-arc/evidence/aii-e5-cal/e5cal-50600-50615.sealed.jsonl"
E5_SEALED_SHA = "3b4a57e982fa5530863fee7097836ee56e087aa07eec60b0931b8ada4e54ed7d"


def e5_cal_close(out, sealed=None, sealed_sha=E5_SEALED_SHA):
    """Append e5_calibrate's (delta, checks) to a whole calibration file, once; returns them. Refuses a partial
    or already closed file, and -- computing nothing -- a file whose row lines are not byte-equal to the sealed
    first read (both files then go to A and B)."""
    sealed = Path(sealed or Path(__file__).resolve().parents[3] / E5_SEALED)
    raw = sealed.read_bytes()
    if hashlib.sha256(raw).hexdigest() != sealed_sha:
        raise RuntimeError(f"REFUSED: {sealed} is not the sealed read ({sealed_sha[:12]})")
    text = Path(out).read_bytes().decode()
    got, want = text.splitlines(keepends=True)[1:], raw.decode().splitlines(keepends=True)
    if got != want:  # B: only "unequal" and the differing seeds are printed; nothing is computed
        differ = [
            s
            for i, s in enumerate(E5_CAL_SEEDS)
            if i >= len(got) or i >= len(want) or got[i] != want[i]
        ]
        print(f"unequal: {differ}")
        raise RuntimeError(
            f"STOP: {out}'s rows differ from the sealed first read; nothing computed, both files go to A and B"
        )
    print("equal")
    lines = [json.loads(x) for x in text.splitlines()]
    rows = lines[1:]
    if [r.get("seed") for r in rows] != list(E5_CAL_SEEDS) or lines[0].get("seeds") != list(
        E5_CAL_SEEDS
    ):
        raise RuntimeError(f"REFUSED: {out} is not one whole, unclosed calibration read")
    delta, checks = e5_calibrate(rows)
    detail = e5_check_detail(rows, delta, checks)
    fallback = e5_fallback(rows, delta, checks)
    learned_then = {  # B: B_priv after B beside the rest value, per seed (original)
        r["seed"]: dict(priv_after_b=r["orig"]["priv_after_b"], priv_rest=r["orig"]["rest"]["priv"])
        for r in rows
    }
    with Path(out).open("a") as fh:
        fh.write(
            json.dumps(
                dict(
                    delta=delta,
                    checks=checks,
                    detail=detail,
                    fallback=fallback,
                    b_priv=learned_then,
                ),
                sort_keys=True,
            )
            + "\n"
        )
    return delta, checks


def e5_cal2_close(out):
    """Append the r9 calibration's (ok, checks, report) to a whole read of the claimed fresh block, once."""
    lines = [json.loads(x) for x in Path(out).read_text().splitlines()]
    block = list(E5_CAL2_SEEDS or ())
    if not block or lines[0].get("seeds") != block or [r.get("seed") for r in lines[1:]] != block:
        raise RuntimeError(
            f"REFUSED: {out} is not one whole, unclosed read of the r9 calibration block"
        )
    ok, checks, report = e5_calibrate_b64(lines[1:])
    with Path(out).open("a") as fh:
        fh.write(json.dumps(dict(ok=ok, checks=checks, report=report), sort_keys=True) + "\n")
    return ok, checks, report


def e5_cal_row(seed):
    row = dict(
        seed=seed,
        orig=e5_read(seed),
        orig2=e5_read(seed),
        twin=e5_read(seed, order="e5.order.twin"),
    )
    for c in E5_CONTROLS:
        row[c] = e5_read(seed, c)
    return row


# ---- per-tree child reads ------------------------------------------------------------------------------------------


def _weights_hash(weights):
    return hashlib.sha256(repr([[x.hex() for x in row] for row in weights]).encode()).hexdigest()


def e1_read(seed, subset="full", *, epochs=EPOCHS, lr=None, shuffled=False):
    """A_ii taught for E 400 through `taught_campaign.attempt` on the incumbent with `subset` (aii_stage_a's builder);
    returns stable, the attempt record and the final weight hash."""
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        if lr is None:
            reader = A.make_reader(seed, subset)
        else:  # RD-1: the incumbent with lr 0 (B5's red)
            reader = tc.make_reader("incumbent", tp.PROBLEMS["aii"], seed, lr=lr)
            A.check_plain_reader(reader.unit)
        res = tc.attempt(tp.PROBLEMS["aii"], reader, seed, epochs, shuffled=shuffled)
        return dict(
            stable=res["stable"],
            record=hashlib.sha256(json.dumps(res, sort_keys=True).encode()).hexdigest(),
            weights=_weights_hash(reader.unit.weights()),
        )


def arms_read(seed, arms):
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.substrate.home import throwaway_home

    table = {a[0]: a for a in tc.ARMS}
    out = {}
    for arm in arms:
        with throwaway_home():
            out[arm] = tc.run_arm(table[arm], seed)["met"]
    return out


def child_main(job):
    """The child process entry: one job dict in, one JSON result out (run with the tree's src on sys.path)."""
    kind = job["kind"]
    if kind == "seed_orig":
        s = job["seed"]
        out = dict(
            e1=e1_read(s),
            bare=e1_read(s, "bare"),
            three_off=e1_read(s, ()),
            e2=arms_read(s, E2_ARMS),
            harness=arms_read(s, HARNESS_ARMS),
            reported=arms_read(s, REPORTED_ARMS),
        )
    elif kind == "seed_cand":
        s = job["seed"]
        out = dict(e1=e1_read(s), e2=arms_read(s, E2_ARMS), harness=arms_read(s, HARNESS_ARMS))
    elif kind == "seed_sham":
        out = dict(e1=e1_read(job["seed"]))
    elif kind == "b8":
        from snn_data_lake.instruments import taught_campaign as tc

        out = dict(ok=bool(tc.b8_twin(job["seed"], tc.EPOCHS).get("ok")))
    elif kind == "once":
        out = dict(
            e3=e3_deltas(),
            e4=run_selfchecks(),
            rd1=e1_read(job["red_seed"], lr=0.0)["stable"],
            rd2=e1_read(job["red_seed"], shuffled=True)["stable"],
            q_twin=q_twin(),
        )
    elif kind == "once_orig":
        e3 = e3_deltas()
        out = dict(
            e3=e3,
            rd3=e3_deltas(on=frozenset()),
            rd3b=e3_deltas(attenuate=ALL_ATTENUATED),
            q_twin=q_twin(),
        )
        out["e3_reds"], out["ulp"] = e3_reds(e3)
        out["e4"] = (
            run_selfchecks()
        )  # A: the original's own self-checks must be green, else HALT (environment)
    elif kind == "e5":
        out = e5_read(job["seed"])
    elif kind == "q_twin":
        out = dict(q_twin=q_twin())
    else:
        raise ValueError(f"unknown job {kind!r}")
    out["prov"] = provenance()
    return out


def q_twin():
    """Reviewer A's red on every tree: E3's Q of the full stack equals `_stability_selfcheck`'s s_drive bit for
    bit (E3 reads the self-check's own loop, not a copy that drifted)."""
    import contextlib
    import io

    from snn_data_lake.plasticity import plasticity_rule_stack as prs

    with contextlib.redirect_stdout(io.StringIO()):
        s_drive = prs._stability_selfcheck()[0]
    return stability_q(_stack()) == s_drive


def provenance():
    """Which snn_data_lake this process imported, and the sha256 of the two stack modules as imported."""
    import importlib

    import snn_data_lake

    return dict(
        python=sys.version,
        gil_enabled=getattr(sys, "_is_gil_enabled", lambda: True)(),
        file=snn_data_lake.__file__,
        stack={
            m: _sha(Path(importlib.import_module(f"snn_data_lake.plasticity.{m}").__file__))
            for m in STACK_MODULES
        },
    )


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_provenance(src, prov):
    """Reviewer B: a child's import root and stack modules must be the tree it was sent to (a shadow package on
    the path, or a tree changed after it was built, refuses the read); reviewer A: its interpreter and GIL state
    must be the parent's (the header's), since -I drops PYTHON_GIL."""
    root = Path(src).resolve() / "snn_data_lake"
    want = {m: _sha(root / "plasticity" / f"{m}.py") for m in STACK_MODULES}
    if Path(prov["file"]).resolve().parent != root or prov["stack"] != want:
        raise RuntimeError(
            f"VOID: the child imported {prov['file']}, not the tree {src} (provenance)"
        )
    here = (sys.version, getattr(sys, "_is_gil_enabled", lambda: True)())
    if (prov["python"], prov["gil_enabled"]) != here:
        raise RuntimeError(
            f"VOID: the child ran {prov['python']!r} gil={prov['gil_enabled']}, not {here}"
        )


# ---- trees and the parent ------------------------------------------------------------------------------------------


def patch_file(repo, name, want):
    path = Path(repo) / PATCH_DIR / name
    got = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16]
    if got != want:
        raise RuntimeError(f"REFUSED: {name} is {got}, Addendum 0 r2 registers {want} (no r3)")
    return path


#: Fold 21: the only repo files outside src/ that B8's full Brain reads (traced by audit hook, 2026-12-22)
BRAIN_FILES = ("tools/determinism_baseline.json", "tools/kernel_partition_baseline.json")


def make_tree(repo, patch=None):
    """A scratch copy of `src/` (and BRAIN_FILES) with one r2 patch applied; returns its src path (None patch: the
    original)."""
    tmp = Path(tempfile.mkdtemp(prefix="aii_confirm_"))
    shutil.copytree(
        Path(repo) / "src", tmp / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
    )
    (tmp / "tools").mkdir()
    for f in BRAIN_FILES:
        shutil.copy2(Path(repo) / f, tmp / f)
    if patch is not None:
        patch = Path(patch).resolve()
        touched = subprocess.run(
            ["git", "apply", "--numstat", str(patch)],
            cwd=tmp,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.split()[2::3]
        if touched != [f"src/snn_data_lake/plasticity/{STACK_MODULES[0]}.py"]:
            raise RuntimeError(f"REFUSED: {patch} touches {touched}, not the stack module alone")
        subprocess.run(["git", "apply", str(patch)], cwd=tmp, check=True)
    return tmp / "src"


def run_child(src, job, env=None):
    import os

    e = dict(os.environ, **(env or {}))
    e["PYTHONPATH"] = str(src)
    p = subprocess.run(
        [
            sys.executable,
            "-I",  # isolated: the tree's src is the only import root (put first below), never the cwd
            "-c",
            f"import runpy, sys; sys.path.insert(0, {str(src)!r}); "
            "runpy.run_module('snn_data_lake.instruments.aii_confirm', run_name='__main__')",
            "child",
            json.dumps(job),
        ],
        env=e,
        capture_output=True,
        text=True,
        cwd=str(Path(src).parent),
        check=False,
    )
    lines = [x for x in p.stdout.splitlines() if x.startswith("RESULT ")]
    if p.returncode or not lines:
        raise RuntimeError(f"child {job} failed: {p.stderr[-3000:]}")
    out = json.loads(lines[-1][len("RESULT ") :])
    check_provenance(src, out["prov"])
    return out


def seed_passes(orig, cand, once_c, once_o, e5):
    """The per-seed parts E1-E5 for the candidate (E2: no stack arm the original meets is lost); the seed passes
    iff all five hold."""
    return dict(
        e1=bool(cand["e1"]["stable"]),
        e2=all(cand["e2"][a] or not orig["e2"][a] for a in E2_ARMS),
        e3=e3_pass(once_c["e3"], once_o["e3"]),
        e4=bool(once_c["e4_ok"]),
        e5=bool(e5),
    )


#: E5's per-seed rule; None until E5_DELTA is set by the calibration's dated line (no stage-B seed runs before)
E5_READER = e5_holds if E5_DELTA is not None else None
#: Fold 20 r8 DRAFT, pending Luan's ruling on #2527: None = E5 undecided (stage B refuses); "report" = the joint
#: A + B recommendation -- E5 leaves the conjunction (x counts E1-E4), fixture v1 is read on every confirmatory
#: seed as a report-only row ("failed calibration (Fold 20 r7), decides nothing"), on all 30 seeds even after MET,
#: and `e5_summary` routes a shortfall to Luan (a hold, not a gate).
#: RULED 2026-12-21 15:08Z, Luan "I approve all as recommended" on the A + B joint recommendation (report, the
#: #2527 narrowing in the prereg's Fold 20 r9 entry); dated line in the prereg.
E5_RULING = "report"
E5_REPORT_LABEL = (
    "fixture v1, B 64 epochs, r9 calibration PASS (50800-50815) after r7's failed (50600-50615); A is scored on "
    "inputs B corrected, so an A return is a lost correction (Luan 2026-12-21); B_priv = retention of the newest task (no later answer); report only, "
    "decides nothing"
)


def _ci95(d):
    """Paired mean, SD and two-sided 95% t interval of the differences `d` (None interval under 2 seeds)."""
    import statistics

    from scipy.stats import t

    if len(d) < 2:
        return dict(mean=statistics.fmean(d) if d else None, sd=None, ci95=None, n=len(d))
    m, sd = statistics.fmean(d), statistics.stdev(d)
    half = float(t.ppf(0.975, len(d) - 1)) * sd / len(d) ** 0.5
    return dict(mean=m, sd=sd, ci95=[m - half, m + half], n=len(d))


def _upper95_one_sided(d):
    import statistics

    from scipy.stats import t

    return (
        statistics.fmean(d) + float(t.ppf(0.95, len(d) - 1)) * statistics.stdev(d) / len(d) ** 0.5
    )


def e5_summary(pairs):
    """The pre-written E5 summary (Fold 20 r9 draft, A + B): over seeds with both trees read, the paired mean
    difference cand - orig with a two-sided 95% t interval, for rest A and rest B_priv, plus each tree's count of
    seeds where B was not stable by epoch 64. Routing in BOTH directions: an interval that excludes zero either way
    on either read holds A_ii's return and any live use until Luan rules. A report, never a gate."""
    out = dict(label=E5_REPORT_LABEL, n=len(pairs))
    changed = False
    for k in ("a", "priv"):
        out[k] = _ci95([c["rest"][k] - o["rest"][k] for c, o in pairs])
        ci = out[k]["ci95"]
        changed = changed or (ci is not None and (ci[1] < 0 or ci[0] > 0))
    out["b_unstable"] = dict(
        cand=sum(1 for c, _ in pairs if c.get("eb") is None),
        orig=sum(1 for _, o in pairs if o.get("eb") is None),
    )
    out["measured_change"] = changed
    out["reading"] = dict(  # 2026-12-22, A + B, under Luan's Dec 21 latest-answer ruling
        a="lost corrections: X_A was re-taught B's answer, so A returning after the rest undoes a correction; "
        "cand - orig < 0 = the candidate loses fewer (controls: P1 undoes every correction, N1/N2 none)",
        priv="retention of the newest task (no later answer): B_priv is taught last, so it shows whether new "
        "learning survives the rest; cand - orig > 0 = keeps more",
    )

    def moved(k):
        ci = out[k]["ci95"]
        return ci is not None and (ci[1] < 0 or ci[0] > 0)

    out["note"] = (
        "B_priv moved without A: B_priv's inputs are private (no later conflicting answer), so a B_priv gain on"
        " its own is pure retention, not a trade"
        if moved("priv") and not moved("a")
        else None
    )
    out["routing"] = (
        "HOLD: A_ii's return and any live use wait for Luan's ruling (a measured E5 change from the original)"
        if changed
        else "no measured E5 change from the original on fixture v1 (B fixed 64 epochs)"
    )
    return out


#: Fold 20 r9 DRAFT: the fresh one-shot calibration block on the B-64 fixture; None until the board claims it
#: (after Luan's ruling). Its checks below are committed before it runs.
E5_CAL2_SEEDS = tuple(
    range(50800, 50816)
)  # SEEDS.md line 194 (2026-12-21): one-shot, original tree only


def e5_calibrate_b64(rows):
    """The r9 calibration (A + B), one shot, no redesign after it: on rest A, N1 and N2 each below the original
    (one-sided 95% upper bound of the paired mean < 0); the order twin's 95% interval contains zero; P1 not below
    the original (its 95% interval's upper end >= 0); the same seed twice byte-equal. Reported: the original's
    mean rest A and rest B_priv and its seeds at zero, and B's first-stable epochs. Returns (ok, checks, report)."""
    import statistics

    def d(ctrl, k="a"):
        return [r[ctrl]["rest"][k] - r["orig"]["rest"][k] for r in rows]

    twin = _ci95(d("twin"))["ci95"]
    p1 = _ci95(d("P1"))["ci95"]
    checks = dict(
        n1_below=_upper95_one_sided(d("N1")) < 0,
        n2_below=_upper95_one_sided(d("N2")) < 0,
        twin_contains_zero=twin is not None and twin[0] <= 0 <= twin[1],
        p1_not_below=p1 is not None and p1[1] >= 0,
        same_seed_twice_equal=all(r["orig"] == r["orig2"] for r in rows),
    )
    report = dict(
        orig_mean_rest_a=statistics.fmean(r["orig"]["rest"]["a"] for r in rows),
        orig_mean_rest_priv=statistics.fmean(r["orig"]["rest"]["priv"] for r in rows),
        orig_rest_a_zero=sum(1 for r in rows if r["orig"]["rest"]["a"] == 0.0),
        orig_rest_priv_zero=sum(1 for r in rows if r["orig"]["rest"]["priv"] == 0.0),
        eb={r["seed"]: r["orig"]["eb"] for r in rows},
        twin_ci95=twin,
        p1_ci95=p1,
    )
    return all(checks.values()), checks, report


#: Fold 20 (reviewer A): the stage-A code blobs a pick may come from (bf21fd4d214f signed; 7442e394bcbe = ruff
#: format plus `v, r_desc = {}, {}` -> `v = {}`, AST-checked by A and B). Any other blob in the header refuses.
#: 718f5d537dac (dated 2026-12-22) = 7442e394bcbe with REGISTERED_PINS' interaction_learning value moved to the
#: fifth main blob plus its two-line dated comment, nothing else (Fold 19 item 4, after merge a3ad4e61e).
STAGE_A_BLOBS = ("bf21fd4d214f", "7442e394bcbe", "718f5d537dac")


def stage_a_pick(path):
    """Reviewer B: the pick is read from stage A's output -- its header (registered pins, a registered stage-A
    blob), one row per stage-A seed, then the one selection line. Refuses a missing, partial or other file, or a
    selection that is not a candidate. Returns (pick, sha256 of the file's bytes)."""
    path = Path(path)
    raw = path.read_bytes() if path.is_file() else b""
    try:
        lines = [json.loads(x) for x in raw.decode().splitlines()]
    except ValueError:
        lines = []
    ok = (
        len(lines) == len(A.STAGE_A_SEEDS) + 2
        and lines[0].get("pins") == A.REGISTERED_PINS
        and str(lines[0].get("code_blob", ""))[:12] in STAGE_A_BLOBS
        and [r.get("seed") for r in lines[1:-1]] == list(A.STAGE_A_SEEDS)
        and set(lines[-1]) == {"selection"}
        and lines[-1]["selection"] in R2
    )
    if ok:  # B: recompute the pick from the rows with stage A's own rule; a mismatch refuses
        rows = lines[1:-1]
        ok = lines[-1]["selection"] == (
            "VOID (RA-3)" if not all(r.get("ra3") for r in rows) else A.select(rows)
        )
    if not ok:
        raise RuntimeError(
            f"REFUSED: {path} is not a whole stage-A read that picks a candidate (missing, partial, another"
            " stage-A blob, no K-EI / K-BF / K-COMP selection, or one its rows do not give)"
        )
    return lines[-1]["selection"], hashlib.sha256(raw).hexdigest()


def tree_pins(src):
    """Each tree's three pinned files after patching: sha256 of the LF-normalised bytes (reviewer A)."""
    root = Path(src) / "snn_data_lake"
    return {
        f: hashlib.sha256((root / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for f in A.PINNED_FILES
    }


class _ChildFailed(Exception):
    pass


def read_confirm(
    out, stage_a, *, repo=None, red_seed=None, child=run_child, e5=None, e5_ruling=None
):
    """The confirmatory read, once. Line 1: stage A's header fields plus the pick (read from `stage_a`, the
    stage-A output file, whose sha256 is recorded), the r2 hashes, each tree's pinned files and the design; then
    the once-stage line; then one line per seed; then the outcome. Refuses an existing file (crash rule as stage A,
    Fold 19: a parent that dies leaves the partial file, kept, and the block goes back to A and B).

    Child errors (reviewer A, written before seed 8100): an error on the candidate tree at a seed = that seed does
    not pass; on the sham = RD-6 VOID; on the original (its E1, bare, arms or E5) or B8 = VOID (section 5). An error
    in a once-stage child = HALT before any seed. E3 or E4 failing on the designed input = stop before 8100,
    "NOT MET (fails E3/E4 on the designed input)", 8100-8129 unread."""
    from snn_data_lake.instruments import taught_campaign as tc

    ruling = e5_ruling or E5_RULING
    e5 = e5 or E5_READER
    if ruling != "report" and e5 is None:
        raise RuntimeError(
            "REFUSED: E5 is undecided (Fold 20 r7 failed calibration; Luan rules on #2527); no confirmatory"
            " seed runs"
        )
    if ruling == "report":
        e5 = None
    out = Path(out)
    if out.exists():
        raise RuntimeError(
            f"REFUSED: {out} exists (the block is read once; a partial read goes back to A and B)"
        )
    if red_seed is not None and red_seed != tc.RED_SEED:
        raise RuntimeError(f"REFUSED: the reds run on tc.RED_SEED = {tc.RED_SEED} only")
    red_seed = tc.RED_SEED
    pick, stage_a_sha = stage_a_pick(stage_a)
    repo = Path(repo or Path(__file__).resolve().parents[3])
    A.assert_pins(A.REGISTERED_PINS)
    blobs = A.main_blobs(repo)
    why = A.main_void(blobs)
    if why:
        raise RuntimeError(why)
    head = A.run_header(repo, blobs, EPOCHS)
    if head["dirty"]:
        raise RuntimeError("REFUSED: the work tree is dirty (the header must name what ran)")
    cname, chash, sname, shash = R2[pick]
    trees = {}
    try:
        trees["orig"] = make_tree(repo)
        trees["cand"] = make_tree(repo, patch_file(repo, cname, chash))
        trees["sham"] = make_tree(repo, patch_file(repo, sname, shash))
        return _read(out, head, pick, stage_a_sha, trees, child, e5, red_seed, ruling)
    finally:
        for t in trees.values():
            shutil.rmtree(t.parent, ignore_errors=True)


def _read(out, head, pick, stage_a_sha, trees, child, e5, red_seed, ruling=None):
    d = design()
    header = dict(
        head,
        e5_ruling=ruling,
        pick=pick,
        stage_a_sha256=stage_a_sha,
        r2=R2[pick],
        tree_pins={k: tree_pins(v) for k, v in trees.items()},
        design=d,
    )

    def call(tree, job):
        try:
            return child(trees[tree], job)
        except Exception as exc:  # noqa: BLE001 -- the error rules above decide what it means
            raise _ChildFailed(f"{tree} {job['kind']}: {type(exc).__name__}: {exc}"[:500]) from exc

    rows, outcome = [], None
    with out.open("x") as fh:
        fh.write(json.dumps(header, sort_keys=True, default=str) + "\n")
        fh.flush()

        def emit(obj):
            fh.write(json.dumps(obj, sort_keys=True, default=str) + "\n")
            fh.flush()

        # before any seed: E3, E4 (text + green), RD-1..RD-3b, the Q twin on every tree; a red that does not fire
        # halts (section 3.3)
        try:
            once_o = call("orig", dict(kind="once_orig"))
            once_c = call("cand", dict(kind="once", red_seed=red_seed))
            twin_s = call("sham", dict(kind="q_twin"))
        except _ChildFailed as exc:
            emit(dict(once_error=str(exc)))
            outcome = f"HALT (a once-stage child failed: {exc})"
            emit(dict(outcome=outcome, seeds_read=0))
            return outcome
        once_c["e4_ok"] = e4_ok(once_c["e4"], trees["cand"], trees["orig"])
        reds = dict(
            rd1=not once_c["rd1"],
            rd2=not once_c["rd2"],
            rd3=not e3_pass(once_o["rd3"], once_o["e3"]),
            rd3b=not e3_pass(once_o["rd3b"], once_o["e3"]),
            q_twin=once_o["q_twin"] and once_c["q_twin"] and twin_s["q_twin"],
            ulp_twin_passes=e3_pass(once_o["ulp"], once_o["e3"]),
            orig_selfchecks_green=not once_o["e4"]["failed"]
            and set(once_o["e4"]["ran"]) == set(selfcheck_sources(trees["orig"])),
            **{k: not e3_pass(v, once_o["e3"]) for k, v in once_o["e3_reds"].items()},
        )
        e3_ok = e3_pass(once_c["e3"], once_o["e3"])
        emit(dict(once_orig=once_o, once_cand=once_c, once_sham=twin_s, reds=reds, e3=e3_ok))
        if not all(reds.values()):
            outcome = f"HALT (a red did not fire: {sorted(k for k, v in reds.items() if not v)})"
        elif not (e3_ok and once_c["e4_ok"]):
            outcome = "NOT MET (fails E3/E4 on the designed input)"
        x = x_orig = x_bare = 0
        parts = dict.fromkeys(("e1", "e2", "e3", "e4", "e5"), 0)
        k = 0
        for seed in CONFIRM_SEEDS if outcome is None else ():
            row = dict(seed=seed)
            try:
                b8 = call("cand", dict(kind="b8", seed=seed))
                row["b8"] = b8["ok"]
            except _ChildFailed as exc:
                row["error"], outcome = (
                    str(exc),
                    "VOID (B8 errored on the candidate tree, section 5)",
                )
            if outcome is None:
                try:
                    row["orig"] = call("orig", dict(kind="seed_orig", seed=seed))
                    row["e5_orig"] = call("orig", dict(kind="e5", seed=seed))
                except _ChildFailed as exc:
                    row["error"], outcome = str(exc), "VOID (the original tree errored, section 5)"
            if outcome is None:
                try:
                    row["sham"] = call("sham", dict(kind="seed_sham", seed=seed))
                    row["e5_sham"] = call("sham", dict(kind="e5", seed=seed))
                except _ChildFailed as exc:
                    row["error"], outcome = str(exc), "VOID (RD-6: the sham tree errored)"
            if outcome is not None:
                emit(row)
                break
            orig = row["orig"]
            try:
                cand = row["cand"] = call("cand", dict(kind="seed_cand", seed=seed))
                row["e5_cand"] = call("cand", dict(kind="e5", seed=seed))
                e5_ok = True if e5 is None else e5(row["e5_cand"], row["e5_orig"])
                part = seed_passes(orig, cand, once_c, once_o, e5_ok)
                if e5 is None:  # report mode: E5 is not a conjunct
                    part["e5"] = None
                row["harness_same"] = (
                    cand["harness"] == orig["harness"]
                )  # reported; decides nothing
            except _ChildFailed as exc:
                row["cand_error"], part = str(exc), dict.fromkeys(parts, False)
            passed = all(v for v in part.values() if v is not None)
            row.update(parts=part, passed=passed)
            row["rd6"] = rd6 = row["sham"]["e1"] == orig["e1"] and _strip(row["e5_sham"]) == _strip(
                row["e5_orig"]
            )
            x, x_orig, x_bare = (
                x + passed,
                x_orig + orig["e1"]["stable"],
                x_bare + orig["bare"]["stable"],
            )
            parts = {p: parts[p] + bool(part[p]) for p in parts}
            rows.append(row)
            emit(row)
            if not row["b8"]:
                outcome = "VOID (B8: the Brain's learner differs from the factory's on the candidate tree)"
            elif not rd6:
                outcome = "VOID (RD-6: the sham is not bit-identical to the original)"
            elif len(rows) == d["looks"][k]:
                outcome = decide(d, x, x_orig, x_bare, k)
                emit(
                    dict(
                        look=k + 1,
                        n=len(rows),
                        x=x,
                        x_orig=x_orig,
                        x_bare=x_bare,
                        parts=parts,
                        outcome=outcome,
                    )
                )
                k += 1
            if outcome is not None:
                break
        summary = None
        if e5 is None and outcome in ("MET", "NOT MET, powered", "INCONCLUSIVE"):
            # report mode: E5 rows continue on every remaining confirmatory seed (the outcome stays final)
            pairs = [(r["e5_cand"], r["e5_orig"]) for r in rows if "e5_cand" in r]
            for seed in CONFIRM_SEEDS[len(rows) :]:
                row = dict(seed=seed, e5_only=True)
                try:
                    row["e5_orig"] = call("orig", dict(kind="e5", seed=seed))
                    row["e5_cand"] = call("cand", dict(kind="e5", seed=seed))
                    pairs.append((row["e5_cand"], row["e5_orig"]))
                except _ChildFailed as exc:
                    row["error"] = str(exc)
                emit(row)
            summary = e5_summary(pairs)
            emit(dict(e5_summary=summary))
        emit(
            dict(
                outcome=outcome,
                e5_routing=None if summary is None else summary["routing"],
                x=x,
                x_orig=x_orig,
                x_bare=x_bare,
                parts=parts,
                seeds_read=len(rows),
            )
        )
    return outcome


def _strip(r):
    return {k: v for k, v in r.items() if k != "prov"}


# ---- self-check: fixture only, no brain ----------------------------------------------------------------------------


def selfcheck():
    d = design()
    assert d["looks"] == [10, 20, 30] and d["eff"] == [8, 10, 12] and d["rd4"] == [7, 10, 14]
    assert (
        d["rd5"] == [1, 4, 8] and d["fut"] == [-1, -1] and d["fut_cap"] == 9
    )  # Fold 8: no interim futility
    assert decide(d, 8, 0, 10, 0) == "MET" and decide(d, 8, 8, 10, 0).startswith("VOID (RD-4")
    assert decide(d, 8, 7, 10, 0).startswith("VOID (RD-4") and decide(d, 8, 6, 0, 0).startswith(
        "VOID (RD-5"
    )
    assert decide(d, 0, 0, 10, 0) is None  # no futility stop at L1 (Fold 8)
    assert decide(d, 12, 12, 30, 2) == "INCONCLUSIVE"  # crossing with the guard failing at the cap
    assert (
        decide(d, 9, 0, 30, 2) == "NOT MET, powered" and decide(d, 10, 0, 30, 2) == "INCONCLUSIVE"
    )
    # E3 on the designed input: the original's own-neuters, and both reds reject
    orig = e3_deltas()
    assert orig["ei"] > 0 and orig["bf"] > 0, orig
    assert not e3_pass(e3_deltas(on=frozenset()), orig), "RD-3: three-off accepted by E3"
    assert not e3_pass(e3_deltas(attenuate=ALL_ATTENUATED), orig), (
        "RD-3b: attenuated stack accepted by E3"
    )
    assert e3_pass(orig, orig)
    reds, ulp = e3_reds(orig)
    assert e3_pass(ulp, orig), "E3's 1-ulp twin of the original must pass (tau)"
    for name, red in reds.items():
        assert not e3_pass(red, orig), f"E3 red {name} accepted"
    # E2: an arm the original meets and the candidate loses fails the seed; a pre-existing original failure does not
    base = dict(e1=dict(stable=True), e2=dict.fromkeys(E2_ARMS, True))
    once = dict(e3=orig, e4_ok=True)

    def ok(*a):
        return all(seed_passes(*a).values())

    assert ok(base, base, once, once, True)
    lost = dict(base, e2=dict(base["e2"], **{"inc.S0C0": False}))
    assert not ok(base, lost, once, once, True) and ok(lost, lost, once, once, True)
    assert not ok(base, base, once, once, False)  # E5 is a conjunct
    print(
        "aii_confirm selfcheck OK: decision table at alpha_1 (looks, MET, RD-4/5, cap), E3 + RD-3/3b/3c, x0.9 and 1-ulp on the"
        " designed input, E2/E5 conjunction"
    )


if __name__ == "__main__":
    cmd = sys.argv[1:2]
    if cmd == [
        "e5cal"
    ]:  # e5cal OUT.jsonl: header + the r9 fresh block's rows, original tree (refuses until claimed)
        e5_cal_read(sys.argv[2], E5_CAL2_SEEDS or (), block=E5_CAL2_SEEDS)
    elif cmd == [
        "e5cal2-close"
    ]:  # e5cal2-close OUT.jsonl: the r9 calibration's checks, appended once
        print(json.dumps(e5_cal2_close(sys.argv[2])))
    elif cmd == ["e5cal-close"]:  # the r7 block's close (record of the failed v1 calibration)
        print(json.dumps(e5_cal_close(sys.argv[2])))
    elif cmd == ["child"]:
        print(
            "RESULT " + json.dumps(child_main(json.loads(sys.argv[2])), sort_keys=True, default=str)
        )
    else:
        selfcheck()
