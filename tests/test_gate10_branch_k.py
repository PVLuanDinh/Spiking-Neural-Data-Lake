"""Gate 10 branch K (DESIGN gate10-posed-cone-branch-K-DESIGN-1207.md r1, A+B confirmed for build
2026-12-07 05:20Z): the per-arm reachable cone on the posed path (rank.v0). Pure LP reds on planted
matrices, plus the coverage refusals on real learner objects."""

import copy
from fractions import Fraction

import numpy as np
import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

LABELS = ["GREET", "GOAL", "ARM"]


def _learner(n_in=8, t_post=10.0, seed=9900):
    return SpikingInteractionLearner(LABELS, n_in=n_in, seed=seed, t_post=t_post)


def _codes(n_in, rows):
    """Distinct rank codes (one latency per line)."""
    return [tuple(int(v) for v in r) for r in rows]


# --- the pure core: planted G matrices -------------------------------------------------------


def _planted(g, base, ys, signs):
    """A 2-label problem on planted G (shared by both labels) and planted base drives."""
    n = len(ys)
    eye = np.eye(n)
    return cc.cone_core(
        w0=np.zeros((2, n)),
        e_rows=[eye, eye],
        psp=np.asarray(g, float).T,
        ys=ys,
        signs=signs,
        lr=0.1,
        w_max=None,
        base=np.asarray(base, float),
    )


def test_r1_planted_capacity_in_cone_with_exact_certificate():
    """x0 (label 0) and x1 (label 1) with proportional G rows: d = c0 - c1 moves both items the same
    way, and the planted base drives make the strict system infeasible (s > 1 and s < 0.5)."""
    g = [[1.0, 2.0], [1.0, 2.0]]
    base = [[-1.0, 0.0], [0.0, 1.0]]  # base[x][k]: x0 needs s > 1, x1 needs 2s < 1
    signs = [["pos", "neg"], ["neg", "pos"]]  # signs[k][x]: label sign cone
    r = _planted(g, base, [0, 1], signs)
    assert r["kind"] == "CAPACITY_IN_CONE", r
    y = r["farkas"]
    assert cc.check_cone_farkas(r["matrix"], r["signs_flat"], y)
    bad = list(y)
    i = next(k for k, v in enumerate(bad) if v > 0)
    bad[i] = bad[i] * 2 + Fraction(1)
    assert not cc.check_cone_farkas(r["matrix"], r["signs_flat"], bad), "doubled multiplier red"


def test_r2_planted_feasible_is_not_capacity():
    g = [[1.0, 0.0], [0.0, 1.0]]
    base = [[0.0, 0.0], [0.0, 0.0]]
    r = _planted(g, base, [0, 1], [["pos", "neg"], ["neg", "pos"]])
    assert r["kind"] != "CAPACITY_IN_CONE"
    assert r["margin_no_band"] > 0


def test_r3_box_independence_infeasible_only_under_a_box_is_not_capacity():
    """Feasible only with |c| large: no box in the CAPACITY step, so never CAPACITY_IN_CONE."""
    g = [[1.0, 1.0], [1.0, 1.0 + 1e-3]]
    base = [[0.0, 0.0], [0.0, 0.0]]
    r = _planted(g, base, [0, 1], [["pos", "neg"], ["neg", "pos"]])
    assert r["kind"] != "CAPACITY_IN_CONE"


def test_r4_sign_set_mutant_free_signs_change_the_reading():
    g = [[1.0, 2.0], [1.0, 2.0]]
    base = [[-1.0, 0.0], [0.0, 1.0]]
    free = [["free", "free"], ["free", "free"]]
    r = _planted(g, base, [0, 1], free)
    # with free signs d is still one number, so the planted system stays infeasible; the exact
    # certificate must hold equality on free coordinates or the reading falls to UNRESOLVED
    assert r["kind"] in ("CAPACITY_IN_CONE", "UNRESOLVED")
    struct = _planted(
        [[1.0, 0.0], [0.0, 1.0]],
        [[-1.0, 0.0], [0.0, 1.0]],
        [0, 1],
        [["pos", "neg"], ["neg", "pos"]],
    )
    zero = _planted(
        [[1.0, 0.0], [0.0, 1.0]],
        [[-1.0, 0.0], [0.0, 1.0]],
        [0, 1],
        [["zero", "zero"], ["zero", "zero"]],
    )
    assert struct["kind"] != "CAPACITY_IN_CONE"
    assert zero["kind"] == "CAPACITY_IN_CONE"  # NOTUNE: nothing moves, the base drives decide


def test_r5_masked_neuron_is_fixed():
    signs = cc.cone_signs("RSTDP_D", [0, 1], 2, neuron_mask=[True, False])
    assert signs[1] == ["zero", "zero"]
    assert signs[0] == ["pos", "neg"]


def test_sign_table_per_arm():
    assert cc.cone_signs("RSTDP_BYPASS", [0, 1], 3) == [
        ["pos", "neg"],
        ["neg", "pos"],
        ["neg", "neg"],
    ]
    assert cc.cone_signs("RSTDP_BRAIN", [0, 1], 2) == [["free", "free"], ["free", "free"]]
    assert cc.cone_signs("RSTDP_NOTUNE", [0, 1], 2) == [["zero", "zero"], ["zero", "zero"]]
    assert cc.cone_signs("SOM", [0, 1], 2) is None  # an arm not derived is refused


# --- coverage (K1-K4) on real learner objects -------------------------------------------------


def _codes4(n_in):
    rng = np.random.default_rng(3)
    return [tuple(int(v) for v in rng.permutation(n_in)) for _ in range(4)]


def test_k1_a_neuron_whose_eligibility_reads_w_is_refused():
    learner = _learner()
    from snn_data_lake.plasticity.r_stdp import RSTDPNeuron

    class WReading(RSTDPNeuron):
        def post_spike(self, t):
            super().post_spike(t)
            self.e = [e * (1.0 + w) for e, w in zip(self.e, self.w, strict=True)]

    learner.neurons[0].__class__ = WReading
    why = cc.cone_coverage(learner, "RSTDP_D")
    assert why is not None and "K1" in why


def test_k2_k3_stack_or_naca_learner_is_refused():
    learner = _learner()
    learner.naca = object()
    assert "K3" in cc.cone_coverage(learner, "RSTDP_D")
    learner = _learner()
    learner.stack = object()
    assert "K2" in cc.cone_coverage(learner, "RSTDP_D")


def test_k2a_no_clip_contact_and_learned_w_in_span_of_e():
    """40 epochs of the real label deposit on 4 codes: every learned w - w0 lies in span(E) of the
    taught codes (residual <= 1e-9), so C contains it (r0 red 8)."""
    learner = _learner()
    codes = _codes4(learner.n_in)
    ys = [0, 1, 1, 0]
    w0 = [list(n.w) for n in learner.neurons]
    for _ in range(40):
        for code, y in zip(codes, ys, strict=True):
            learner._deposit(y, code, +1.0)
            pred = learner._argmax_label(code)
            if pred != y:
                learner._deposit(pred, code, -1.0)
    for k, n in enumerate(learner.neurons):
        e = cc._eligibility_rows(learner, k, codes)
        dw = np.array(n.w) - np.array(w0[k])
        coef, *_ = np.linalg.lstsq(e.T, dw, rcond=None)
        assert np.abs(e.T @ coef - dw).max() <= 1e-9


def test_covered_part_d_reader_reads_a_branch_k_kind_with_log():
    learner = _learner()
    codes = _codes4(learner.n_in)
    d = cc.diagnose_posed(
        learner,
        codes,
        [((t,),) for t in range(4)],
        ["GREET", "GOAL", "GOAL", "GREET"],
        arm="RSTDP_D",
    )
    assert d.kind in ("CAPACITY", "CAPACITY_IN_CONE", "SEPARABLE_IN_CONE", "UNRESOLVED", "DATA")
    if d.kind != "CAPACITY":
        assert d.log["branch"] == "K" and d.log["arm"] == "RSTDP_D"
        assert "rule_digest" in d.log


def test_no_arm_keeps_the_point_6_reading():
    learner = _learner()
    codes = _codes4(learner.n_in)
    d = cc.diagnose_posed(
        learner, codes, [((t,),) for t in range(4)], ["GREET", "GOAL", "GOAL", "GREET"]
    )
    assert d.kind in ("CAPACITY", "UNRESOLVED")
    if d.kind == "UNRESOLVED":
        assert d.log["why"] == cc.PART_D_CONE


def test_separable_in_cone_verified_by_the_real_read_and_labelled():
    learner = _learner()
    codes = _codes4(learner.n_in)
    d = cc.diagnose_posed(
        learner,
        codes,
        [((t,),) for t in range(4)],
        ["GREET", "GREET", "GOAL", "GOAL"],
        arm="RSTDP_D",
        teach_mask=[True] * len(learner.neurons),
    )
    if d.kind == "SEPARABLE_IN_CONE":
        assert d.log["label"] == cc.CONE_SEPARABLE_LABEL
        assert d.log["margin"] >= d.log["threshold"]
        probe = copy.deepcopy(learner)
        for k, n in enumerate(probe.neurons):
            n.w = list(d.separator.weights[k])
        assert [probe.responses[probe._argmax_label(c)] for c in codes] == [
            "GREET",
            "GREET",
            "GOAL",
            "GOAL",
        ]
    else:
        assert d.kind == "UNRESOLVED" and "gap" in d.log


def test_q4_stale_rule_digest_is_refused():
    learner = _learner()
    a = cc.cone_rule_digest(learner, "RSTDP_D")
    learner.neurons[0].tau_plus += 1.0
    assert cc.cone_rule_digest(learner, "RSTDP_D") != a
    assert cc.cone_rule_digest(learner, "RSTDP_BYPASS") != cc.cone_rule_digest(learner, "RSTDP_D")


@pytest.mark.parametrize("arm", ["RSTDP_D", "RSTDP_BYPASS"])
def test_below_band_margin_reads_unresolved_with_gap(arm):
    """A planted feasible system whose only separators sit below one deposit reads UNRESOLVED."""
    g = [[1.0, 1.0], [1.0, 1.0 + 1e-7]]
    r = cc.cone_core(
        w0=np.zeros((2, 2)),
        e_rows=[np.eye(2), np.eye(2)],
        psp=np.asarray(g).T,
        ys=[0, 1],
        signs=cc.cone_signs(arm, [0, 1], 2),
        lr=0.1,
        w_max=4.0,
        base=np.zeros((2, 2)),
    )
    assert r["kind"] != "SEPARABLE_IN_CONE"


def test_mask_not_threaded_withholds_separable_but_not_capacity(monkeypatch):
    """B (05:26Z): a held teaching mask (or an unknown one) with no neuron_mask passed never reads
    SEPARABLE_IN_CONE; the planted separable case reads UNRESOLVED with MASK_NOT_THREADED."""
    learner = _learner()
    codes = _codes4(learner.n_in)
    labels = ["GREET", "GREET", "GOAL", "GOAL"]
    turns = [((t,),) for t in range(4)]
    free = cc.diagnose_posed(
        learner, codes, turns, labels, arm="RSTDP_D", teach_mask=[True] * len(learner.neurons)
    )
    held = cc.diagnose_posed(
        learner,
        codes,
        turns,
        labels,
        arm="RSTDP_D",
        teach_mask=[False] + [True] * (len(learner.neurons) - 1),
    )
    unknown = cc.diagnose_posed(learner, codes, turns, labels, arm="RSTDP_D")
    assert held.log["teach_mask_held"] == 1 and free.log["teach_mask_held"] == 0
    for d in (held, unknown):
        assert d.kind != "SEPARABLE_IN_CONE"
    if free.kind == "SEPARABLE_IN_CONE":
        assert held.log["why"] == cc.MASK_NOT_THREADED == unknown.log["why"]
    # CAPACITY stays allowed under a held mask (planted NOTUNE-style infeasible core)
    r = cc.cone_core(
        w0=np.zeros((2, 2)),
        e_rows=[np.eye(2), np.eye(2)],
        psp=np.eye(2),
        ys=[0, 1],
        signs=[["zero", "zero"], ["zero", "zero"]],
        lr=0.1,
        w_max=4.0,
        base=np.array([[-1.0, 0.0], [0.0, 1.0]]),
    )
    assert r["kind"] == "CAPACITY_IN_CONE"


# --- r2 (dated amendment sec 13, A+B confirmed for build 2026-12-07 05:37Z) ----------------------


def _core(g, ys, signs, *, w_max=4.0, base=None, e=None):
    """cone_core on planted psp = g^T with E = I (w = c on the item lines) unless e is given."""
    n = len(ys)
    g = np.asarray(g, float)
    return cc.cone_core(
        w0=np.zeros((len(signs), g.shape[0])),
        e_rows=[np.eye(n) if e is None else np.asarray(e, float)] * len(signs),
        psp=g.T,
        ys=ys,
        signs=signs,
        lr=0.1,
        w_max=w_max,
        base=np.zeros((n, len(signs))) if base is None else np.asarray(base, float),
    )


STRUCT2 = [["pos", "neg"], ["neg", "pos"]]


def test_r2_1_bounded_infeasible_reads_capacity_in_band_with_exact_certificate():
    """(A) d.psp0 >= T and -d.psp1 >= T with psp0 = (1, 1), psp1 = (1, 1.001) need d2 <= -200 T/0.1:
    feasible in the unboxed cone (not CAPACITY_IN_CONE), infeasible at |w| <= 4
    (CAPACITY_IN_BAND)."""
    r = _core([[1.0, 1.0], [1.0, 1.001]], [0, 1], STRUCT2)
    assert r["kind"] == "CAPACITY_IN_BAND", r
    # exact design r1 (2026-12-07): the exact core decides; was "bounded check" (disclosed)
    assert r["decided_by"] == "exact"
    assert r["label"] == cc.CONE_BAND_LABEL and r["disclosure"] == cc.CONE_BAND_DISCLOSURE
    b = r["bounded"]
    assert cc.check_bounded_farkas(b["A"], b["b"], b["signs"], r["farkas_band"])
    assert r["farkas_band_source"] == "exact dual"  # exact r1: the exact band dual, no float snap
    assert "needed_w" in r  # report only, beside the certificate (A+B 05:43Z)
    relaxed = [v + 1000 for v in b["b"]]  # every bound loosened: no longer a certificate
    assert not cc.check_bounded_farkas(b["A"], relaxed, b["signs"], r["farkas_band"])


def test_r2_2_feasible_at_band_is_not_capacity_in_band():
    r = _core([[1.0, 0.0], [0.0, 1.0]], [0, 1], STRUCT2)
    assert r["kind"] == "SEPARABLE_IN_CONE"
    assert r["band_edge"] == (r["max_abs_w"] >= 4.0 - cc.READER["tol"])


def test_r2_3_box_only_miss_stays_unresolved_with_needed_w():
    """(A + B no-box) S_B is exactly feasible (|w| ~ 5e-7) but only with |c| ~ 5e5 > READER box.
    Exact design r1 (2026-12-07, disclosed): the exact path has no c box, and this planted case uses
    FREE signs, now out of scope (r1 sec 7.5): it reads UNRESOLVED CONE_FREE and no LP runs."""
    e = [[1.0, 0.0], [1.0, 1e-12]]
    g = [[0.0, 0.0], [1.0, -1.0]]  # columns are the items' psp: (0, 1) and (0, -1)
    r = _core(g, [0, 1], [["free", "free"], ["free", "free"]], e=e)
    assert r["kind"] == "UNRESOLVED", r
    assert r["why"] == cc.CONE_FREE_OUT and r["decided_by"] == "scope"


def test_r2_4_capacity_certificates_are_computed_without_the_c_box():
    """(B) the bounded system carries no c bounds beyond the cone signs (the box is SEPARABLE
    only)."""
    r = _core([[1.0, 1.0], [1.0, 1.001]], [0, 1], STRUCT2)
    assert r["bounded"]["c_box"] is None
    assert cc.READER["box"] not in [abs(float(v)) for v in r["bounded"]["b"]]


def test_r2_5_code_resolution_merges_sub_ulp_pairs_only():
    x = 0.75
    one_ulp = [[x, np.nextafter(x, 1.0)], [0.5, 0.5]]  # columns = items
    r = _core(one_ulp, [0, 1], STRUCT2)
    assert r["kind"] == "CAPACITY_AT_RESOLUTION", r
    assert r["code_resolution_merge"] == [(0, 1)]
    assert r["label"] == cc.CONE_RESOLUTION_LABEL
    far = [[x, x + 1e3 * np.spacing(x)], [0.5, 0.5]]
    assert _core(far, [0, 1], STRUCT2)["kind"] != "CAPACITY_AT_RESOLUTION"


def test_r2_6_degenerate_step_1_routes_to_step_2():
    """Columns 1e-10 apart (xor-like): whatever step 1 reads at tolerance, it never stops there
    without an exact certificate; step 2 / the bounded check decide (needs |w| ~ 1e9 -> IN_BAND)."""
    r = _core([[1.0, 1.0], [1.0, 1.0 + 1e-10]], [0, 1], STRUCT2)
    assert r["kind"] in ("CAPACITY_IN_BAND", "UNRESOLVED")
    assert "D1" in r and r["decided_by"] == "exact"  # exact r1 (2026-12-07): was step 2 / bounded


def test_r2_7_adapter_withholds_every_cone_capacity_kind():
    from snn_data_lake.growth import growth_loop as gl

    for kind in ("CAPACITY_IN_CONE", "CAPACITY_IN_BAND", "CAPACITY_AT_RESOLUTION"):
        d = cc.Diagnosis(kind, 0, log={})
        assert gl._cone_kind_to_loop(d) == "UNRESOLVED"
        assert d.log["why"] == gl.CONE_ADMISSION_WITHHELD
    assert gl._cone_kind_to_loop(cc.Diagnosis("SEPARABLE_IN_CONE", 0, log={})) == "SEPARABLE"


def test_r2_8_over_band_fixed_weight_reads_unresolved():
    """Label 1 is fixed (NOTUNE-style) at w0 = (5, 0) > w_max and drives v1(x) = 5 on psp (1, 0):
    the
    band step misses and a constant over-band row can never give CAPACITY_IN_BAND."""
    r = cc.cone_core(
        w0=np.array([[0.0, 0.0], [5.0, 0.0]]),
        e_rows=[np.eye(2), np.eye(2)],
        psp=np.array([[1.0, 0.0], [1.0, 0.0]]),
        ys=[0, 0],
        signs=[["pos", "pos"], ["zero", "zero"]],
        lr=0.1,
        w_max=4.0,
    )
    assert r["kind"] == "UNRESOLVED" and r["why"] == cc.OVER_BAND_START, r


def test_r2_9_band_edge_flag_on_a_separator_at_w_max():
    """psp = 0.125 I: margin 1.0 (the cap) needs d = 8 = w_max - (-w_max): the separator sits at
    the edge."""
    r = _core([[0.125, 0.0], [0.0, 0.125]], [0, 1], STRUCT2)
    assert r["kind"] == "SEPARABLE_IN_CONE"
    assert r["band_edge"] is True
