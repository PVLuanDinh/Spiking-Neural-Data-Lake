"""(c) In-code exact posed certificate: REDS (DESIGN g3-exact-posed-certificate-DESIGN-1207.md r1,
sections 5 and 7.6; A confirmed r0 for build, B confirmed r1, 2026-12-07 09:57Z). Written before the
code.

UNBUILT = strict xfail on a missing name only. UNBUILT_BEHAVIOR = strict xfail on today's float path
(any failure), which the exact path must turn into a pass. The parity reds read the real ii.xor /
ii.twin fixture (brain seed 0, throwaway home) like tests/branch_k_exact_read.py.
"""

import inspect
from fractions import Fraction

import numpy as np
import pytest

from snn_data_lake.growth import capacity_certificate as cc

UNBUILT = pytest.mark.xfail(
    strict=True,
    raises=(AttributeError, ImportError, TypeError, KeyError),
    reason="UNBUILT: exact posed certificate (build after the reds commit)",
)
UNBUILT_BEHAVIOR = pytest.mark.xfail(
    strict=True, reason="UNBUILT: today's float decision path; the exact path must pass this"
)


def _planted(g, base, ys, signs, w_max=None, **kw):
    n = len(ys)
    eye = np.eye(n)
    return cc.cone_core(
        w0=np.zeros((2, n)),
        e_rows=[eye, eye],
        psp=np.asarray(g, float).T,
        ys=ys,
        signs=signs,
        lr=0.1,
        w_max=w_max,
        base=np.asarray(base, float),
        **kw,
    )


STRUCT = [["pos", "neg"], ["neg", "pos"]]


# ---- 1. R-EXACT-ONE-PATH -------------------------------------------------------------------------
def test_r_exact_one_path_no_float_decision():
    """cone_core decides through the exact core: no float status / float margin comparison picks a
    kind (static scan of cone_core's source), and the row says decided_by exact."""
    src = inspect.getsource(cc.cone_core)
    assert "exact_cone_decide(" in src
    for banned in ("r1.status == 0", "m_free <= READER", "r2.status == 0 and m_band >= threshold"):
        assert banned not in src, banned


# ---- 2. R-EXACT-NO-FLOAT-VERDICT -----------------------------------------------------------------
def test_r_exact_no_float_verdict_when_highs_fails(monkeypatch):
    """With every HiGHS call returning status 2 (no warm start), the exact path still decides: a
    planted cone-infeasible system reads CAPACITY_IN_CONE and a feasible one is not
    UNRESOLVED-by-status."""
    import scipy.optimize

    class Bad:
        status, x, fun = 2, None, None

    monkeypatch.setattr(scipy.optimize, "linprog", lambda *a, **k: Bad())
    r = _planted([[1.0, 2.0], [1.0, 2.0]], [[-1.0, 0.0], [0.0, 1.0]], [0, 1], STRUCT)
    assert r["kind"] == "CAPACITY_IN_CONE" and r["decided_by"] == "exact", r
    r = _planted([[1.0, 0.0], [0.0, 1.0]], [[0.0, 0.0], [0.0, 0.0]], [0, 1], STRUCT, w_max=10.0)
    assert r["kind"] == "SEPARABLE_IN_CONE" and r["decided_by"] == "exact", r


# ---- 3. R-EXACT-THRESHOLDS-UNCHANGED -------------------------------------------------------------
def test_r_exact_thresholds_unchanged():
    """READER's floors and the T formula stay bit for bit (passes today; must keep passing)."""
    assert (cc.READER["margin_cap"], cc.READER["margin_floor"]) == (1.0, 1e-6)
    r = _planted([[1.0, 0.0], [0.0, 1.0]], [[0.0, 0.0], [0.0, 0.0]], [0, 1], STRUCT, w_max=10.0)
    g = np.eye(2)
    assert r["threshold"] == max(0.1 * float(np.abs(g).max()), 1e-6 * 1.0)
    assert r["w_max"] == 10.0


# ---- 4. R-EXACT-RESOLUTION-FIRST -----------------------------------------------------------------
def test_r_exact_resolution_first():
    """A sub-ulp merged pair with different labels reads CAPACITY_AT_RESOLUTION before any LP
    (passes today through the unchanged _resolution_merge; must keep passing)."""
    a = 1.0
    b = float(np.nextafter(a, 2.0))
    r = _planted([[a, 1.0], [b, 1.0]], [[0.0, 0.0], [0.0, 0.0]], [0, 1], STRUCT, w_max=10.0)
    assert r["kind"] == "CAPACITY_AT_RESOLUTION"


# ---- 5. R-EXACT-BUDGET / 13. R-BUDGET-INCLUDES-PERTURBATIONS -------------------------------------
def test_r_exact_budget_values_and_cap():
    assert cc.EXACT_BUDGET == {"seconds": 600.0, "pivots": 200_000}
    r = _planted(
        [[1.0, 2.0], [1.0, 2.0]],
        [[-1.0, 0.0], [0.0, 1.0]],
        [0, 1],
        STRUCT,
        budget={"seconds": 600.0, "pivots": 0},
    )
    assert r["kind"] == "UNRESOLVED" and r["why"] == "exact certificate over budget"
    assert r["over_budget"] is True


# ---- 6/7. R-PARITY-XOR / R-PARITY-TWIN (real fixture) --------------------------------------------
def _diagnose_real(pid, arm="RSTDP_D"):
    from test_g9_posed_actor import _bind

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        _bind(b, problem_id=pid, origin="constructed", arm=arm)
        a = b._g9_actors[pid]
        eps = list(next(iter(PROBLEMS[pid].teach_epochs(0, 1))))
        r = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])
        return cc.diagnose_posed(
            a.reader.learner,
            r["keys"],
            r["turns"],
            tuple(ep[-1].label for ep in eps),
            units=tuple(a.units),
            digests=r["digests"],
            arm=a.reader.arm,
            teach_mask=[True] * len(a.reader.learner.neurons),
        )


#: DATED FINDING 2026-12-11 (A+B via the coordinator 16:11Z): ii.xor's BASE kind is a knife edge
#: (signed 2026-12-07: exact cone margin m = -1.98e-10; 1-ulp nudges flip 6 of 7 to
#: CAPACITY_IN_BAND). On win32 (landing run, CPython 3.14.6t, numpy 2.5.1, scipy 1.18.0) the base
#: reads CAPACITY_IN_BAND where linux reads CAPACITY_IN_CONE. ONLY base_kind and the sensitivity
#: split are keyed by platform; the kind, the licence and the verdict stay pinned exactly on every
#: platform, and a flip in any of those on any platform is a FINDING, never a re-key (A). An
#: unlisted platform fails; a None split is not yet captured there (fails, printing what it read).
#: win32 reads split 11 BAND / 3 CONE (linux 5 / 9): further evidence of the knife edge.
XOR_BASE_BY_PLATFORM = {
    "linux": ("CAPACITY_IN_CONE", {"CAPACITY_IN_BAND": 5, "CAPACITY_IN_CONE": 9}),
    # landing run at lane a8c087135 (CPython 3.14.6t, numpy 2.5.1), 2026-12-11
    "win32": ("CAPACITY_IN_BAND", {"CAPACITY_IN_BAND": 11, "CAPACITY_IN_CONE": 3}),
}


def test_r_parity_xor_capacity_in_band_robust():
    """Re-pinned by the dated amendment of R-SENS row 1 (A+B 2026-12-07 10:11Z, pre-data):
    CAPACITY_IN_BAND, licenses, base IN_CONE, 9/5 split recorded (base + split keyed 2026-12-11)."""
    import sys

    d = _diagnose_real("ii.xor")
    assert d.kind == "CAPACITY_IN_BAND", (d.kind, d.log.get("why"))
    assert d.log["sensitivity_verdict"] == "licenses"
    assert sys.platform in XOR_BASE_BY_PLATFORM, (sys.platform, d.log["base_kind"])
    base, split = XOR_BASE_BY_PLATFORM[sys.platform]
    assert d.log["base_kind"] == base
    assert split is not None, ("split not yet pinned here", d.log["sensitivity_split"])
    assert d.log["sensitivity_split"] == split


def test_r_parity_twin_separable_margin():
    d = _diagnose_real("ii.twin")
    assert d.kind == "SEPARABLE_IN_CONE", (d.kind, d.log.get("why"))
    assert d.log["decided_by"] == "exact"
    assert f"{float(d.log['margin']):.8f}" == "0.50793157"


# ---- 8/10-12. R-SENSITIVITY / R-SENS-* -----------------------------------------------------------
@pytest.mark.parametrize(
    "base,perturbed,kind",
    [
        # amended 10:11Z (A+B, pre-data): a CAPACITY flip licenses and reports the WEAKEST kind
        ("CAPACITY_IN_CONE", ["CAPACITY_IN_BAND"] * 14, "CAPACITY_IN_BAND"),
        ("CAPACITY_IN_BAND", ["CAPACITY_IN_BAND"] * 13 + ["SEPARABLE_IN_CONE"], "UNRESOLVED"),
        ("CAPACITY_IN_BAND", ["CAPACITY_IN_BAND"] * 13 + ["UNRESOLVED"], "UNRESOLVED"),
        ("SEPARABLE_IN_CONE", ["SEPARABLE_IN_CONE"] * 13 + ["CAPACITY_IN_BAND"], "UNRESOLVED"),
        ("SEPARABLE_IN_CONE", ["SEPARABLE_IN_CONE"] * 14, "SEPARABLE_IN_CONE"),
    ],
)
def test_r_sens_licensing_rule(base, perturbed, kind):
    out = cc.sensitivity_verdict(base, perturbed)
    assert out["kind"] == kind
    if kind == "UNRESOLVED":
        assert out["why"] == "UNRESOLVED-SENSITIVE"


# ---- 14. R-CLEAR-NO-PERTURB, replaced by R-ALWAYS-PERTURB (amended 10:11Z, A+B, pre-data) --------
def test_r_always_perturb_every_capacity_or_separable_base():
    r = _planted([[1.0, 2.0], [1.0, 2.0]], [[-1.0, 0.0], [0.0, 1.0]], [0, 1], STRUCT)
    assert r["kind"] == "CAPACITY_IN_CONE" and r["sensitivity_verdict"] == "licenses"
    assert [(x["direction"], x["magnitude"]) for x in r["sensitivity"]] == [
        (d, m) for m in cc.SENS_MAGNITUDES for d in cc.SENS_DIRECTIONS
    ]
    r = _planted([[1.0, 0.0], [0.0, 1.0]], [[0.0, 0.0], [0.0, 0.0]], [0, 1], STRUCT, w_max=10.0)
    assert r["kind"] == "SEPARABLE_IN_CONE" and len(r["sensitivity"]) == 14


def test_r_sens_crossing_sides_is_sensitive():
    out = cc.sensitivity_verdict(
        "CAPACITY_IN_CONE", ["CAPACITY_IN_CONE"] * 13 + ["SEPARABLE_IN_CONE"]
    )
    assert out["kind"] == "UNRESOLVED" and out["verdict"] == "UNRESOLVED-SENSITIVE"


def test_r_budget_includes_perturbations():
    """A base that fits but whose 14 perturbed reads overrun the cap reads UNRESOLVED (budget)."""
    kw = ([[1.0, 2.0], [1.0, 2.0]], [[-1.0, 0.0], [0.0, 1.0]], [0, 1], STRUCT)
    base = _planted(*kw)
    cap = base["exact_pivots"] // 2  # the base read alone takes about a fifteenth of this
    r = _planted(*kw, budget={"seconds": 600.0, "pivots": cap})
    assert r["kind"] == "UNRESOLVED" and r["why"] == "exact certificate over budget", r


# ---- 15/16. R-TOOL-SAME-OBJECT / R-CALLERS-IMPORT-SRC --------------------------------------------
def test_r_tool_same_object():
    import branch_k_exact_lp as tool

    assert tool.exact_cone_read is cc.exact_cone_read
    assert tool.exact_lp_max is cc.exact_lp_max


def test_r_callers_import_src():
    """No second implementation: the tests/ tool defines no function body of its own."""
    import branch_k_exact_lp as tool

    own = [
        n for n, f in vars(tool).items() if inspect.isfunction(f) and f.__module__ == tool.__name__
    ]
    assert own == []


# ---- 17. R-FREE-OUT-OF-SCOPE ---------------------------------------------------------------------
def test_r_free_out_of_scope():
    r = _planted(
        [[1.0, 0.0], [0.0, 1.0]],
        [[0.0, 0.0], [0.0, 0.0]],
        [0, 1],
        [["free", "free"], ["free", "free"]],
        w_max=10.0,
    )
    assert r["kind"] == "UNRESOLVED" and r["why"].startswith("CONE_FREE")


# ---- 18. R-DIRECTIONS-FIXED ----------------------------------------------------------------------
def test_r_directions_fixed():
    assert cc.SENS_DIRECTIONS == ("psp+", "psp-", "T+", "T-", "w_max+", "w_max-", "joint")
    assert cc.SENS_MAGNITUDES == ("ulp", "rel1e-9")
    assert cc.SENS_SEED_PREFIX == "exact-sens:"


# ---- exactness of a returned certificate ---------------------------------------------------------
def test_r_exact_certificate_checks_in_fractions():
    r = _planted([[1.0, 2.0], [1.0, 2.0]], [[-1.0, 0.0], [0.0, 1.0]], [0, 1], STRUCT)
    assert r["decided_by"] == "exact"
    assert all(isinstance(v, Fraction) for v in r["farkas"])
    assert cc.check_cone_farkas(r["matrix"], r["signs_flat"], r["farkas"])


# ---- cost fold (ii), A+B 2026-12-07 11:12Z: early stop at the first read that leaves the side ----
@pytest.mark.parametrize(
    "base,kinds",
    [
        (
            "CAPACITY_IN_BAND",
            ["CAPACITY_IN_BAND"] * 3 + ["SEPARABLE_IN_CONE"] + ["CAPACITY_IN_BAND"] * 10,
        ),
        ("CAPACITY_IN_CONE", ["CAPACITY_IN_CONE", "UNRESOLVED"] + ["CAPACITY_IN_BAND"] * 12),
        ("SEPARABLE_IN_CONE", ["SEPARABLE_IN_CONE"] * 5 + ["CAPACITY_IN_BAND"] * 9),
        ("CAPACITY_IN_CONE", ["CAPACITY_IN_CONE"] * 9 + ["CAPACITY_IN_BAND"] * 5),
        ("SEPARABLE_IN_CONE", ["SEPARABLE_IN_CONE"] * 14),
    ],
)
def test_r_early_stop_same_verdict_as_full_run(base, kinds):
    calls = []

    def thunk(k):
        def read():
            calls.append(k)
            return k

        return read

    reads = cc.perturb_until_crossing(base, (("d", "m", thunk(k)) for k in kinds))
    early = cc.sensitivity_verdict(base, [x["kind"] for x in reads])
    full = cc.sensitivity_verdict(base, kinds)
    assert (early["kind"], early["verdict"]) == (full["kind"], full["verdict"])
    crossing = next((i for i, k in enumerate(kinds) if not cc.same_side(base, k)), None)
    assert len(calls) == (14 if crossing is None else crossing + 1)
    if crossing is None:
        assert early == full  # weakest kind and split need every read
