"""G10 N39 (prereg sec 28, 2026-12-15): the cap4d served pose. Reds R1, R3 (with 134 refused),
R6 and R2's bind half, run through G3's served examinee fixture (test_g3_served_sitting). The
admission seed is a test value: G3 does not yet send one (N39.3 B1), so the fixture's 3-argument
call goes through a wrapper. R5 and R7-R11 wait on B1-B4."""

import pytest
from test_g3_served_sitting import _gen_id, _items_script, _opened, _sit, root  # noqa: F401

from snn_data_lake.instruments import g10_engine_binder as gb

ADMIT = 9123  # a test admission seed inside SEED_BLOCK; never a claimed run value
SEEN = []


def _n39(brain, problem, seed):
    kw = gb.served_pose(brain, problem, seed, ADMIT)
    SEEN.append((brain, problem, seed, kw))
    return kw


def _n39_short(brain, problem, seed):
    kw = gb.served_pose(brain, problem, seed, ADMIT)
    kw["projections"].pop(str(len(kw["projections"]) - 1))
    return kw


def test_red_the_pose_refuses_without_an_admission_seed():
    for bad in (None, 9123.0, True, "9123"):
        with pytest.raises(gb.BinderRefused, match="B1"):
            gb.served_pose(object(), object(), 1, bad)


def test_red_r1_the_binder_refuses_any_other_served_pose(monkeypatch):
    from test_g10_engine_binder import DENSE, ON, _good, _serve, _served_self

    seen = _serve(monkeypatch, _good())
    for other in ("test_g3_served_sitting:_served_pose", "g10_pose:pose"):
        with pytest.raises(gb.BinderRefused, match="N39"):
            gb.EngineBinder._sit(
                _served_self(served_pose=other), "exam", 0, DENSE, "copy", dict(ON)
            )
    assert seen == {}


def test_r3_the_served_pose_golden_binds_on_a_served_sitting(root, monkeypatch):  # noqa: F811
    from test_engine_generation import SEED

    from snn_data_lake.growth import grower as gr
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout import posed_problem as pp

    _opened(monkeypatch)
    SEEN.clear()
    receipt, _ = _sit(
        root,
        monkeypatch,
        _items_script(_gen_id(), SEED, epochs=1),
        served_kw={"pose": "test_g10_served_pose:_n39"},
    )
    assert receipt["state"] in ("SOLVED_SERVED", "UNSOLVED", "CLOSED_SERVED")
    ((brain, problem, seed, kw),) = SEEN
    labels = list(_IXN_INTENTS)
    f = kw["factory"]
    assert seed == SEED and set(kw) == {"factory", "projections", "unit_arm", "k", "admission"}
    assert f == {
        "problem_id": problem.id,
        "labels": labels,
        "seed": SEED,
        "arm": "RSTDP_D",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[]] * 256,
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
        "reader_teach": "label_margin_v1",
        "reader_band": {"form": "ratchet_v1", "w_max": pp.canonical_out_w_max(len(labels), SEED)},
        "m_r": gb.pose_m_r(brain, labels, SEED),
        "teach_cap": 1600,
    }
    assert f["w_feed"][0] is not f["w_feed"][1]  # never [[]] * 256 (B9)
    assert "reader_lr" not in f  # R6: the door stamps it
    assert f["reader_band"]["w_max"] == 4.0
    ret = [{"source": lab, "sign": 1, "weight": 0.0, "delay": 0} for lab in labels]
    assert kw["projections"] == {str(i): {"feed": [0.0] * 256, "return": ret} for i in range(135)}
    assert (kw["unit_arm"], kw["k"]) == ("BATCH9", 8)
    a = kw["admission"]  # a closure over make_admission's arguments
    cells = dict(zip(a.__code__.co_freevars, (c.cell_contents for c in a.__closure__), strict=True))
    assert {k: cells[k] for k in ("site", "centre_um", "density_per_mm2", "seed")} == {
        "site": gr.PERCEPT_SITE,
        "centre_um": gr.PERCEPT_CENTRE_UM,
        "density_per_mm2": DENSITY_ASSUMED_PER_MM2,
        "seed": ADMIT,
    }
    # R2's bind half: the actor carries the pose's m_r (the door rechecked it vs reader_d1)
    assert brain._g9_actors[problem.id].factory["m_r"] == f["m_r"]


def test_r3_a_table_one_short_134_is_refused(root, monkeypatch):  # noqa: F811
    from test_engine_generation import SEED

    from snn_data_lake.growth.grower import AdmissionRefused

    _opened(monkeypatch)
    with pytest.raises(AdmissionRefused, match="G9_PROJECTION_TABLE_SHORT"):
        _sit(
            root,
            monkeypatch,
            _items_script(_gen_id(), SEED, epochs=1),
            served_kw={"pose": "test_g10_served_pose:_n39_short"},
        )
