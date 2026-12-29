"""G4 Part E (T4's wiring half as G4 runs it): the record gates, N / M, the substrate, IMPOSED's
columns, and one small fixture run. Synthetic records only; the run uses G7's dev seeds 13200-13207
at a fixture N, never the confirmatory 13210-13217 and never a reading."""

import hashlib
import json
import math
import multiprocessing
import pickle
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from snn_data_lake.growth.placement import LAYER_NAMES
from snn_data_lake.growth.wiring_prior import RecordRefused, attach_probabilities, kernel_shape, xy
from snn_data_lake.instruments import g4_part_e as E

_FAST = (13900, 13901)


@pytest.mark.parametrize(
    "bad",
    [
        {"source": "t3"},
        {"frame": "euclidean, not tangential"},
        {"planted": True},
        {"reading": "REFUSED_FRAME"},
        {"reading": None},
        {"reading": "NOT READ"},
        {"keep": "pooled"},
        {"density_per_mm2": {"pooled": 0.0}},
        {"density_per_mm2": {"pooled": float("nan")}},
        {"dbar": {}},
        {"dbar": {"dbar": 0.0}},
        {"sigma_um": float("inf")},
    ],
)
def test_record_gates_refuse(bad):
    with pytest.raises(E.T4Refused):
        E.t4_inputs(E.synthetic_record(**bad))


def test_reading_absent_refuses():
    rec = E.synthetic_record()
    del rec["reading"]
    with pytest.raises(E.T4Refused):
        E.t4_inputs(rec)


def test_main_partb_record_refuses():
    """The Part B record on main reads REFUSED_FRAME (2026-12-05): T4 cannot run on it."""
    rec = json.loads(Path("tools/g4_partb_campaign.json").read_text())
    with pytest.raises(E.T4Refused):
        E.t4_inputs(rec)
    assert E.run(rec)["state"] == "REFUSED"


def test_beta_from_b2_only_when_not_fallback():
    assert E.t4_inputs(E.synthetic_record())[4:] == (0.0, True)
    assert E.t4_inputs(E.synthetic_record(beta=0.7, beta_fallback=False))[4:] == (0.7, False)


def test_choose_n_smallest_and_refuses():
    # side(1000) = 192.4 um, side(2000) = 272.2, side(4000) = 384.9 at 2.7e4 per mm^2
    assert E.choose_n(30.0, 2.7e4) == 1000
    assert E.choose_n(42.76, 2.7e4) == 2000
    assert E.choose_n(60.0, 2.7e4) == 4000
    with pytest.raises(E.T4Refused):
        E.choose_n(65.0, 2.7e4)
    with pytest.raises(E.T4Refused):  # the adopted assumed density at T3's 3-D sigma
        E.choose_n(42.76, 1.1e5)


def test_edge_count():
    assert E.edge_count(2000, 8.0) == 8000
    assert E.edge_count(1000, 9.81) == 4905


def test_substrate_drops_unmodelled_layers():
    units, pops, _ = E.substrate(300, 2.7e4)
    assert len(units) == 300 and len(pops) == 300
    names = {LAYER_NAMES[u["layer"]] if isinstance(u["layer"], int) else u["layer"] for u in units}
    assert names <= {"Layer 2", "Layer 3", "Layer 4", "Layer 5", "Layer 6"}
    assert len({u["position"][:2] for u in units}) == 1  # one map cell
    again, _, _ = E.substrate(300, 2.7e4)
    assert [u["position"] for u in again] == [u["position"] for u in units]


def test_columns_exact_and_local():
    units, _, _ = E.substrate(400, 2.7e4)
    pos = xy(units)
    cols = E.columns(pos)
    assert np.all(np.bincount(cols) == E.COLUMN_K)
    spread = np.mean([np.ptp(pos[cols == c], axis=0).max() for c in range(cols.max() + 1)])
    assert spread < 0.5 * np.ptp(pos, axis=0).max()  # columns are spatial, not random groups
    with pytest.raises(ValueError):
        E.columns(pos[:399])


def test_fixture_run_scores_and_marks_fixture():
    out = E.run(E.synthetic_record(), n=160, louvain_seeds=_FAST)
    assert out["fixture"] is True and out["state"] == "SCORED"
    assert out["m"] == 640 and out["shared_partner"].startswith("untested")
    assert out["ir"]["ir1_ok"] and out["ir"]["ir2_ok"]
    assert set(out["half"]["q"]) >= {"RULE", "RANDOM", "RANDOM-SEQ"}
    # dbar 8 > 7: the primary at k = 8 refuses by the count limit (160 x 7 / 2 = 560 < 640), named;
    # the k* secondary (20) is scored beside its within-column random control and is labelled
    assert "IMPOSED" in out["half"]["refused"]
    p = out["imposed_primary"]
    assert p["state"] == "REFUSED" and p["cause"].startswith("count limit")
    assert "NOT RUN at the engine's column size 8" in p["label"]
    sec = out["imposed_secondary"]
    assert (
        sec["state"] == "SCORED"
        and sec["k"] == 20
        and "not the engine's column size" in sec["label"]
    )
    assert set(sec["q"]) == {"IMPOSED", "IMPOSED-RANDOM"} and sec["q_note"] == E.IMPOSED_Q_NOTE
    assert "to be reported to the owner by name" in p["label"]
    # beta = 0: RULE and DIST-ONLY are the same draw, so the shared-partner term is never credited
    assert out["half"]["q"]["RULE"] == out["half"]["q"]["DIST-ONLY"]
    assert out["half"]["verdicts"]["shared-partner"]["met"] is False


def test_primary_imposed_scores_at_dbar_7_with_its_share_and_label():
    out = E.run(E.synthetic_record(dbar={"dbar": 7.0}), n=160, louvain_seeds=_FAST)
    p = out["imposed_primary"]
    assert p["state"] == "SCORED" and p["share"] == 1.0 and "near-complete" in p["label"]
    assert set(p["q"]) == {"IMPOSED", "IMPOSED-RANDOM"}
    assert E.k_star(160, 3.0) == 8  # a k* of 8 is written as such, never left absent (reviewer D)


def test_k_star_of_8_writes_same_as_primary(monkeypatch):
    # sparse fixtures (dbar <= 4, N <= 480) refuse at IR1 before IMPOSED is read: k* = 8 is forced
    monkeypatch.setattr(E, "k_star", lambda n, dbar: 8)
    same = E.run(E.synthetic_record(dbar={"dbar": 7.0}), n=160, louvain_seeds=_FAST)
    assert same["imposed_secondary"] == {"state": "SAME AS PRIMARY", "k": 8}


def test_k_star_rule_and_imposed_reading_boundary():
    assert E.K_STAR_FACTOR == 2.0
    assert [E.k_star(1000, 9.8), E.k_star(2000, 8.0), E.k_star(4000, 3.5)] == [25, 20, 8]
    assert E.k_star(16, 10.0) is None
    # C (2): M = 7N/2 is within the count limit at k = 8, M + 1 is refused by it
    assert "cause" not in E.imposed_reading(80, 280, 8, {"IMPOSED": [0.1]}, {})
    assert "label" not in E.imposed_reading(80, 140, 8, {"IMPOSED": [0.1]}, {})  # share 0.5


def test_lower_bound_dbar_is_carried_and_labelled():
    # PR 123's f4_dbar_by_z writes dbar["lower_bound"] (bool) and dbar["label"]; both are carried
    lab = "LOWER BOUND: degree rises toward the slab centre (fixture)"
    with pytest.raises(E.T4Refused):
        E.t4_inputs(E.synthetic_record(dbar={"dbar": 8.0, "lower_bound": "yes"}))
    low8 = {"dbar": 8.0, "lower_bound": True, "label": lab}
    out = E.run(E.synthetic_record(dbar=low8), n=160, louvain_seeds=_FAST)
    assert out["dbar_bound"] == "lower" and out["dbar_label"] == E.DBAR_LOWER_LABEL
    assert out["dbar_record_label"] == lab
    assert out["imposed_primary"]["dbar_lower"] == "count-limit refusal holds at the true dbar"
    assert out["imposed_primary"]["cause_kind"] == "count limit"
    assert out["imposed_primary"]["cause"].startswith("count limit: M = 640 exceeds")
    assert "lower bound" in out["imposed_secondary"]["dbar_lower"]
    low7 = {"dbar": 7.0, "lower_bound": True, "label": lab}
    low = E.run(E.synthetic_record(dbar=low7), n=160, louvain_seeds=_FAST)
    assert "may exceed 7" in low["imposed_primary"]["dbar_lower"]
    plain = E.run(
        E.synthetic_record(dbar={"dbar": 8.0, "lower_bound": False}), n=160, louvain_seeds=_FAST
    )
    assert "dbar_label" not in plain and plain["dbar_bound"] is None
    # an H01-read record (names the artifact) is a lower bound whatever its flag says (reviewer A)
    h01 = E.synthetic_record(dbar={"dbar": 8.0, "lower_bound": False}, artifact_sha256="a1d0491a")
    assert E.run(h01, n=160, louvain_seeds=_FAST)["dbar_label"] == E.DBAR_LOWER_LABEL


def test_n_gate_is_sigma_um_and_the_sd_is_reported_only():
    # settled choice 2 (A+B 2026-12-21): the N rule reads sigma_um; the per-axis SD (60 / 115 / 168
    # um at c / a = 0.01 / 0.1 / 1 on T3's widths) is printed beside it and gates nothing
    sd = [E.kernel_sd_um(1.0, 42.76, c, 104.27) for c in (0.01, 0.1, 1.0)]
    assert [round(v) for v in sd] == [60, 115, 168]
    assert E.kernel_sd_um(1.0, 42.76, 0.0, 104.27) == pytest.approx(42.76)
    rec = E.synthetic_record(c=1.0)
    assert E.t4_inputs(rec)[1] == 42.76
    out = E.run(rec, n=160, louvain_seeds=_FAST)
    assert out["sigma_um"] == 42.76 and round(out["kernel_sd_um"]) == 168


def test_tail_line_sizes_the_larger_n_row_and_labels_kernel_not_mets():
    # the radial tail at N 4000, 5.12e4 per mm^2 and the N that brings it under e^-4.5 (reviewer B's
    # 20k / 64k / 89k); a pure Gaussian reads 0.48 %
    assert E.TAIL_BAR == pytest.approx(0.01111, abs=1e-5)
    half = E.sheet_side_um(4000, 5.12e4) / 2.0
    assert E.tail_mass(E.synthetic_record(), half) == pytest.approx(0.0048, abs=1e-4)
    assert E.tail_mass(E.synthetic_record(c=1.0), half) == pytest.approx(0.525, abs=1e-3)
    n = [E.n_for_tail(E.synthetic_record(c=c), 5.12e4) for c in (0.01, 0.1, 1.0)]
    assert [round(v, -3) for v in n] == [20000, 64000, 89000]
    assert E.mean_partner_um(E.synthetic_record(c=1.0)) == pytest.approx(186.2, abs=0.05)
    assert E.mean_partner_um(E.synthetic_record()) == pytest.approx(42.76 * (math.pi / 2) ** 0.5)
    out = E.run(E.synthetic_record(c=1.0), n=160, louvain_seeds=_FAST)
    t = out["tail"]
    assert t["measure"] == E.TAIL_MEASURE and t["value"] > E.TAIL_BAR
    assert "credit RULE" in t["scope"]
    low = E.run(E.synthetic_record(), n=160, louvain_seeds=_FAST)["tail"]  # pure Gaussian, small N
    assert ("scope" in low) == (low["value"] > E.TAIL_BAR)
    assert set(t["inputs"]) == {"a", "sigma_um", "c", "lambda_um", "half_side_um"}
    assert out["edge_length"]["kernel_mean_partner_um"] == pytest.approx(186.2, abs=0.05)
    assert 0 < out["edge_length"]["rule_mean_um"] < out["side_um"] * 2**0.5
    labelled = out["not_met_labels"]
    assert set(labelled) <= set(E.KERNEL_VERDICTS)
    assert set(labelled) == {
        k for k in E.KERNEL_VERDICTS if not out["half"]["verdicts"].get(k, {"met": True})["met"]
    }
    assert all(v == E.TAIL_LABEL for v in labelled.values())


def test_drawn_side_equals_the_rules_side_at_the_l26_density():
    rec = E.synthetic_record(
        density_per_mm2={"pooled": 9.9e4, **{str(b): 6.0e3 for b in E.L26_BANDS}}
    )
    assert E.t4_inputs(rec)[2] == 3.0e4  # bands 1..5 summed (JSON string keys too); pooled unused
    out = E.run(rec, n=160, louvain_seeds=_FAST)
    assert out["drawn_side_um"] == pytest.approx(out["side_um"], rel=1e-12)
    with pytest.raises(E.T4Refused):
        E.t4_inputs(E.synthetic_record(density_per_mm2={"pooled": 3.0e4, 1: 6.0e3}))


def _no_draw(monkeypatch):
    """Trap the substrate draw: a red that reaches it fails, so nothing is ever drawn on 10090."""

    def trap(*a, **k):
        raise AssertionError("the substrate was drawn")

    monkeypatch.setattr(E, "substrate", trap)


def test_confirmatory_seeds_need_the_counted_substrate_seed_and_nothing_else_uses_it(monkeypatch):
    # reviewers D and A: enforced in both directions, with exact seed sets; nothing runs on 10090
    _no_draw(monkeypatch)
    rec, real = E.synthetic_record(), E.synthetic_record(synthetic=False)
    out = E.run(rec, seeds=E.CONFIRMATORY_SEEDS)
    assert out["state"] == "REFUSED" and "(exposed)" in out["why"]
    out = E.run(rec, seeds=E.CONFIRMATORY_SEEDS, substrate_seed=10091)  # unexposed but not counted
    assert out["state"] == "REFUSED" and "counted substrate seed" in out["why"]
    out = E.run(rec, seeds=E.CONFIRMATORY_SEEDS[:1], substrate_seed=10091)  # one seed is enough
    assert out["state"] == "REFUSED" and "counted substrate seed" in out["why"]
    out = E.run(rec, seeds=E.CONFIRMATORY_SEEDS, substrate_seed=E.COUNTED_SUBSTRATE_SEED)
    assert out["state"] == "REFUSED" and "fixture" in out["why"]  # synthetic record = fixture
    for kw in ({}, {"n": 160}):  # dev seeds, fixture or not
        out = E.run(rec, substrate_seed=E.COUNTED_SUBSTRATE_SEED, **kw)
        assert out["state"] == "REFUSED"
    for kw in (  # reviewer A's partial sets, on a non-fixture record
        {"seeds": E.CONFIRMATORY_SEEDS[:1]},
        {"seeds": E.DEV_SEEDS[:4] + E.CONFIRMATORY_SEEDS[:4]},
        {"seeds": E.CONFIRMATORY_SEEDS, "louvain_seeds": _FAST},
        {"seeds": E.DEV_SEEDS},
    ):
        out = E.run(real, substrate_seed=E.COUNTED_SUBSTRATE_SEED, **kw)
        assert out["state"] == "REFUSED" and "single-use" in out["why"], kw
    assert (
        E.COUNTED_SUBSTRATE_SEED == 10090
        and E.COUNTED_SUBSTRATE_SEED not in E.EXPOSED_SUBSTRATE_SEEDS
    )


def test_an_instrument_red_refuses_before_the_counted_substrate_is_drawn(monkeypatch, tmp_path):
    # reviewer A: IR1 / IR2 run first, so a failing instrument never spends 10090 (stubs only)
    _no_draw(monkeypatch)
    monkeypatch.setattr(E.U, "ir1", lambda *a, **k: {"ok": False, "nmi": [0.0]})
    monkeypatch.setattr(E.U, "ir2", lambda *a, **k: {"ok": True})
    _counted_ready(monkeypatch)
    out = E.run(
        _h01_shaped(synthetic=False),
        seeds=E.CONFIRMATORY_SEEDS,
        substrate_seed=E.COUNTED_SUBSTRATE_SEED,
        larger_n=True,
        fit_worlds=_saved(tmp_path, _fit_worlds()),
    )
    assert out["state"] == "REFUSED" and "instrument red" in out["why"]


def _counted_ready(monkeypatch):
    """The version guard met. The claimed IR seeds are never drawn: ir1 and ir2 are stubs."""
    monkeypatch.setattr(E, "_networkx", lambda: E.NETWORKX)


def _saved(tmp_path, worlds):
    path = tmp_path / "planted.json"
    path.write_text(json.dumps(worlds))
    return path


def _fit_worlds(reading="RECOVERED", errors=None, exp_only="NO_MIXTURE_GAIN", **truth):
    """PR 123's planted-f4-h01fit.json, the fields Part E reads (made-up errors)."""
    flat = {"sigma": 0.0, "lambda": 0.0, "rho": 0.0}
    return {
        "plan": [
            {"truth": {"form": "mix", "width": 21.219, "lambda": 54.104, "rho": 2.832, **truth}}
        ],
        "reading": {
            "two_part": reading,
            "exp_only": exp_only,
            "errors": [flat | e for e in (errors or [{}])] + [flat] * (12 - len(errors or [{}])),
        },
    }


def _h01_shaped(**over):
    """H01's F4 sizing fields (PR 123, RECORD-f4-h01.json at 026bc3c1): arithmetic only."""
    return E.synthetic_record(
        **{
            "sigma_um": 21.219307359094067,
            "c": 2.8320442652458593,
            "lambda_um": 54.10372016214192,
            "density_per_mm2": {b: 48020.42508515423 / 5 for b in E.L26_BANDS},
            "dbar": {"dbar": 10.120886602617444},
            **over,
        }
    )


def test_larger_n_row_sizes_by_the_tail_at_the_lambda_bound_and_leaves_the_sigma_rule_alone():
    rec = _h01_shaped()
    _, sigma, dens, db, *_ = E.t4_inputs(rec)
    assert E.choose_n(sigma, dens) == 1000  # the settled rule, not edited
    assert E.n_for_tail(rec, dens) == 23437
    n = E.choose_larger_n(rec, sigma, dens)
    assert n == 25000 and n % E.COLUMN_K == 0 and n % E.IR_BLOCKS == 0
    half = E.sheet_side_um(n, dens) / 2.0
    at_bound = dict(rec, lambda_um=rec["lambda_um"] * E.LARGER_N_LAMBDA)
    assert E.tail_mass(at_bound, half) <= E.TAIL_BAR
    assert E.edge_count(n, db) > n * 7 // 2  # IMPOSED at k = 8 is over its count limit at any N
    # a kernel the settled sizes hold gets no larger row
    pure = E.synthetic_record()
    with pytest.raises(E.T4Refused, match="does not apply"):
        E.choose_larger_n(pure, 42.76, 2.7e4)
    # where the settled rule finds no N at all, the row still applies
    assert E.choose_larger_n(E.synthetic_record(sigma_um=65.0), 65.0, 2.7e4) == 5000


def test_the_counted_seed_is_kept_for_the_larger_n_row(monkeypatch):
    _no_draw(monkeypatch)
    out = E.run(
        _h01_shaped(synthetic=False),
        seeds=E.CONFIRMATORY_SEEDS,
        substrate_seed=E.COUNTED_SUBSTRATE_SEED,
    )
    assert out["state"] == "REFUSED" and "larger-N row" in out["why"]


def test_the_counted_read_needs_its_networkx_its_own_ir_seeds_and_the_planted_check(
    monkeypatch, tmp_path
):
    # A + B, 2026-12-22: each missing piece refuses before any graph is drawn
    _no_draw(monkeypatch)
    seen = []
    monkeypatch.setattr(E.U, "ir1", lambda *a, **k: seen.append(k) or {"ok": False, "nmi": [0.0]})
    monkeypatch.setattr(E.U, "ir2", lambda *a, **k: seen.append(k) or {"ok": True})

    good = _fit_worlds()

    def go(worlds=good):
        return E.run(
            _h01_shaped(synthetic=False),
            seeds=E.CONFIRMATORY_SEEDS,
            substrate_seed=E.COUNTED_SUBSTRATE_SEED,
            larger_n=True,
            fit_worlds=worlds and _saved(tmp_path, worlds),
        )

    with monkeypatch.context() as mp:
        _counted_ready(mp)
        for version in ("3.7", "3.6", "3.6.1rc0"):
            mp.setattr(E, "_networkx", lambda v=version: v)
            assert "needs networkx 3.6.1" in go()["why"]
    _counted_ready(monkeypatch)
    assert "planted check" in go(None)["why"]
    for reading in ("INCONCLUSIVE", "NOT_RECOVERED"):
        assert reading in go(_fit_worlds(reading))["why"]
    for reading in ("INCONCLUSIVE", "MIXTURE_GAINS"):  # A: world 2 beside world 1
        assert reading in go(_fit_worlds(exp_only=reading))["why"]
    assert not seen
    out = go()
    assert "instrument red" in out["why"] and out["n"] == 25000
    raw = (tmp_path / "planted.json").read_bytes()
    assert out["n_row"]["planted_check_sha256"] == hashlib.sha256(raw).hexdigest()  # B, C
    assert [k["seeds"] for k in seen] == [E.COUNTED_IR_SEEDS] * 2
    assert seen[1]["twin_seeds"] == E.COUNTED_IR_TWIN_SEEDS
    assert all(k["finish"] for k in seen)


def test_networkx_version_is_the_imported_one():
    assert E._networkx() == pytest.importorskip("networkx").__version__


def test_counted_ir_seeds_are_the_claimed_block():
    assert E.COUNTED_IR_SEEDS == tuple(range(13300, 13308))  # SEEDS.md line 210, single use
    assert E.COUNTED_IR_TWIN_SEEDS == tuple(range(13310, 13318))


@pytest.mark.parametrize(
    "error, n",  # B's own figures: a true lambda 5 % / 10 % above the fit gives 26,000 / 29,000
    [
        ({}, 25000),
        ({"lambda": 0.10}, 25000),  # an overestimate never lowers N
        ({"lambda": 1 / 1.05 - 1}, 26000),
        ({"lambda": 1 / 1.10 - 1}, 29000),
        (
            {"sigma": 0.3, "lambda": 1 / 1.10 - 1, "rho": 0.5},
            29000,
        ),  # B: lambda alone is not offset
        ({"rho": -0.3, "lambda": 1 / 1.05 - 1}, 27000),  # A: the three together
    ],
)
def test_planted_errors_only_ever_raise_n(error, n):
    rec = _h01_shaped()
    dens = E.t4_inputs(rec)[2]
    assert E.n_after_planted_check(rec, dens, _fit_worlds(errors=[{}, error]), 25000) == n


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {},
        _fit_worlds("INCONCLUSIVE"),
        _fit_worlds(exp_only="INCONCLUSIVE"),
        _fit_worlds(width=30.0),
        _fit_worlds(**{"lambda": 50.2}),
        {**_fit_worlds(), "reading": {**_fit_worlds()["reading"], "errors": []}},
    ],
)
def test_a_planted_check_that_does_not_fit_the_record_refuses(bad):
    with pytest.raises(E.T4Refused):
        E.n_after_planted_check(_h01_shaped(), 48020.0, bad, 25000)


@pytest.mark.parametrize("larger_n", [True, False])
def test_one_switch_reaches_every_graph_the_run_scores(monkeypatch, larger_n):
    # IR1 (8 planted + 8 random), IR2 (16), 8 arms x 8, the k* secondary (2 x 8)
    real, seen = E.U.best_partitions, []

    def spy(edges, n, seeds=(), finish=False):
        seen.append(finish)
        return real(edges, n, seeds, finish)

    monkeypatch.setattr(E.U, "best_partitions", spy)
    rec = E.synthetic_record(dbar={"dbar": 7.0})
    out = E.run(rec, n=160, louvain_seeds=_FAST[:1], larger_n=larger_n)
    assert out["imposed_primary"]["state"] == out["imposed_secondary"]["state"] == "SCORED"
    assert seen == [larger_n] * (16 + 16 + 64 + 16)
    new = {"search", "search_labels", "layer_claimed"}
    assert (new <= set(out)) is larger_n and (larger_n or not new & set(out))
    assert ("plain" in out["half"]) is larger_n
    assert ("q_plain" in out["imposed_secondary"]) is larger_n
    if larger_n:
        assert set(out["half"]["plain"]["q"]) == set(out["half"]["q"])
        assert out["layer_claimed"] or out["layer_label"] == E.LAYER_LABEL
    json.dumps(out)


def test_a_labelled_failing_credit_verdict_labels_rule_credited(monkeypatch):
    # reviewer A: rule_credited is never a plain False beside a labelled credit NOT MET
    real_half = E.U.t4_wiring_half

    def planted(*a, **k):
        half = real_half(*a, **k)
        half["verdicts"]["RULE>RANDOM"] = SimpleNamespace(t=-1.0, met=False)
        half["rule_credited"] = False
        return half

    monkeypatch.setattr(E.U, "t4_wiring_half", planted)
    out = E.run(E.synthetic_record(c=1.0), n=160, louvain_seeds=_FAST)
    assert out["half"]["rule_credited"] is False
    assert out["rule_credited_label"] == E.TAIL_LABEL
    assert out["not_met_labels"]["RULE>RANDOM"] == E.TAIL_LABEL
    monkeypatch.undo()  # unplanted: at n=160, c/a = 1 both credit verdicts are MET (reviewer A)
    assert "rule_credited_label" not in E.run(E.synthetic_record(c=1.0), n=160, louvain_seeds=_FAST)


def test_kernel_underflow_cause_is_carried_not_inferred():
    out = E.imposed_reading(
        80, 200, 8, {}, {"IMPOSED": "arrival 3 has fewer positive-weight candidates"}
    )
    assert out["cause_kind"] == "kernel underflow" and out["cause"].startswith("arrival 3")


def test_refused_n_reports_why():
    out = E.run(E.synthetic_record(sigma_um=500.0))
    assert out["state"] == "REFUSED" and "no N" in out["why"]


def test_self_check():
    assert E.main([]) == 0


def _f4_record(**over):
    """An F4 record with the keys `h01_partb_tangential.score_h01_f4` writes at PR 123 110fb3b5 (the
    fields Part E reads; made-up numbers). PR 123 owes the reverse red once both land."""
    rec = {
        "source": "part_b_lateral",
        "frame": "f4_laminar_lateral",  # agreed with PR 123's thread 2026-12-21
        "reading": "PASS",
        "form": "mix",
        "a": 1.0,
        "c": 0.0,
        "sigma_um": 42.76,
        "lambda_um": 104.27,
        "degenerate": False,
        "degenerate_bar_um": 333.0,
        "depth_scope": "the kernel is measured within 200 um of depth only; ...",
        "um_per_step": None,
        "density": {
            "pooled_per_mm2": 5.12e4,
            "per_band_per_mm2": {str(b): 8.0e3 for b in range(7)},
        },
        "dbar": {"dbar": 8.0, "lower_bound": True, "label": "LOWER BOUND: fixture"},
        "usable_by_t2": False,
        "why": [
            "density: measured ...",
            "consumers: wiring_prior._check / ... (a reviewed change)",
        ],
    }
    rec.update(over)
    return rec


def test_cross_red_part_e_reads_an_f4_record_as_score_h01_f4_builds_it():
    rec = _f4_record()
    _, sd, dens, db, beta, fallback = E.t4_inputs(rec)
    assert sd == pytest.approx(42.76) and dens == 4.0e4 and db == 8.0
    assert (beta, fallback) == (0.0, True)  # F4 carries no beta: Part B2 fallback
    out = E.run(rec, n=160, louvain_seeds=_FAST)
    assert out["fixture"] is True and out["dbar_label"] == E.DBAR_LOWER_LABEL
    assert out["depth_scope"] == rec["depth_scope"] and "extrapolated in depth" in out["depth_line"]
    assert list(out["f4_open_for_t4"]) == ["density", "consumers"]  # read from the record's `why`
    # reviewer B: T2's consumers stay closed to an F4 record; a later widening of _check fails here
    with pytest.raises(RecordRefused):
        kernel_shape(rec)
    with pytest.raises(RecordRefused):
        attach_probabilities([], [], rec)


@pytest.mark.parametrize(
    "bad",
    [
        {"density": {"pooled_per_mm2": None, "refused": "REFUSED: 2 strips"}},
        {"density": {"pooled_per_mm2": 5.12e4, "per_band_per_mm2": {"1": 8.0e3}}},
        {"degenerate": True},
        {"degenerate": None},
        {"reading": "REFUSED_NO_CONVERGENCE"},
        {"frame": None},
        {"frame": "tangential"},
        {"a": 0.0, "c": 0.4},  # reviewer B: an unidentified Gaussian part exported as a = 0
        {"why": None},
        {"why": ["density: measured", "delays: a new F4_OPEN item"]},
    ],
)
def test_f4_record_refusals(bad):
    with pytest.raises(E.T4Refused):
        E.t4_inputs(_f4_record(**bad))


def test_synthetic_record_runs_are_fixtures_and_tail_line():
    assert E.synthetic_record()["synthetic"] is True
    # reviewer B: 52 % of T3's c/a = 1 mixture lies beyond a 140 um half-side; 3 sigma leaves 1.1 %
    assert E.tail_mass(E.synthetic_record(c=1.0), 140.0) == pytest.approx(0.524, abs=1e-3)
    assert E.tail_mass(E.synthetic_record(), 3 * 42.76) == pytest.approx(E.TAIL_BAR, abs=2e-4)


# ---- the counted run's pool: dev seeds and made-up records only ----------------------------------


# the pool forks (a kernel is a closure and does not pickle): Linux only; run() works anywhere
_NEEDS_FORK = pytest.mark.skipif(
    "fork" not in multiprocessing.get_all_start_methods(), reason="the counted pool needs fork"
)


def _call():
    # H01's dbar: IMPOSED at k = 8 is refused and k* = 25 scores, as in the counted run
    return E.run(E.synthetic_record(dbar={"dbar": 10.12}), n=400, larger_n=True)


@_NEEDS_FORK
def test_pooled_equals_run_and_a_stopped_run_resumes(tmp_path, monkeypatch):
    before = {k: getattr(E.U, k) for k in (*E.GRAPHS, "best_partitions")} | {"s": E.substrate}
    plain = _call()
    assert plain["state"] == "SCORED" and plain["imposed_secondary"]["state"] == "SCORED"
    out, scored = E.pooled(_call, tmp_path, tag="t", workers=2)
    assert json.dumps(out) == json.dumps(plain) and scored > 80
    assert before == {k: getattr(E.U, k) for k in before if k != "s"} | {"s": E.substrate}
    # stopped before one graph was saved: only that graph is scored again, same result
    lost = next(p for p in tmp_path.glob("*.pkl") if pickle.loads(p.read_bytes())[2] is None)
    lost.unlink()
    again, scored = E.pooled(_call, tmp_path, tag="t", workers=2)
    assert json.dumps(again) == json.dumps(plain) and scored == 1
    assert "10598" in (tmp_path / "draws.txt").read_text()
    with pytest.raises(SystemExit, match="another run"):
        E.pooled(_call, tmp_path, tag="u")
    # A + B: another commit is another run, whichever file it changed
    monkeypatch.setattr(E, "_git", lambda *a: "0" * 40)
    with pytest.raises(SystemExit, match="another run"):
        E.pooled(_call, tmp_path, tag="t")


@_NEEDS_FORK
def test_an_instrument_red_never_reaches_the_draw(tmp_path, monkeypatch):
    monkeypatch.setattr(E, "IR_BETWEEN", 0.9)
    out, scored = E.pooled(_call, tmp_path, tag="t", workers=2)
    assert out["state"] == "REFUSED" and "instrument red" in out["why"]
    assert scored == 24 and not (tmp_path / "draws.txt").exists()  # IR1 8 + 8, IR2's 8 twins


def test_the_counted_command_keeps_runs_refusals(tmp_path, monkeypatch):
    # the wrong networkx on the counted seed: run() refuses, no graph is asked for
    monkeypatch.setattr(E, "_networkx", lambda: "3.7")
    monkeypatch.setattr(E.subprocess, "run", lambda *a, **k: type("R", (), {"stdout": ""}))
    record, worlds = tmp_path / "r.json", tmp_path / "w.json"
    record.write_text(json.dumps({"record": E.synthetic_record(synthetic=False)}))
    worlds.write_text("{}")
    assert E.main(["counted", str(tmp_path / "out"), str(record), str(worlds)]) == 0
    got = json.loads((tmp_path / "out" / "RESULT.json").read_text())
    assert got["state"] == "REFUSED" and "networkx 3.6.1" in got["why"]
    assert not list((tmp_path / "out").glob("*.pkl"))
