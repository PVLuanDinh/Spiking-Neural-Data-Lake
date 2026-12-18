"""G10 N39 (prereg sec 28, 2026-12-15): the cap4d served pose on G3's served examinee (PR 102
B1/B2/B4).
Reds R3 (golden, 135, 134 refused), R5 (the admission seed and the problem's own ledger reach
make_admission), R6, R7 (the largest batch seed stays in SEED_BLOCK) and R2's bind half. R1, R4, the
R7 claim and N37.2's golden are in test_g10_engine_binder. The admission seed is G3's fixture value
(test_g3_served_sitting.ADMISSION), never a claimed run value; the boot seed is G3's G10_SEED."""

import pytest
from test_g3_n39_seed_block import G10_SEED, _sit_at
from test_g3_served_sitting import ADMISSION, _opened, root  # noqa: F401

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import g10_engine_binder as gb


def _n39_short(brain, problem, seed, admission_seed):
    kw = gb.served_pose(brain, problem, seed, admission_seed)
    kw["projections"].pop(str(len(kw["projections"]) - 1))
    return kw


def _spy(monkeypatch):
    from snn_data_lake.growth.grower import Grower

    seen = {"admission": [], "pose": []}
    real_adm, real_pose = gl.make_admission, Grower.pose_taught

    def adm(**kw):
        seen["admission"].append(kw)
        return real_adm(**kw)

    def pose(self, owner, problem, **kw):
        seen["pose"].append((owner, problem, kw))
        return real_pose(self, owner, problem, **kw)

    monkeypatch.setattr(gl, "make_admission", adm)
    monkeypatch.setattr(Grower, "pose_taught", pose)
    return seen


def test_red_the_pose_refuses_without_an_int_admission_seed_or_a_served_family():
    import types

    for bad in (None, 9123.0, True, "9123"):
        with pytest.raises(gb.BinderRefused, match="B1"):
            gb.served_pose(object(), object(), 1, bad)
    with pytest.raises(gb.BinderRefused, match="no served family"):
        gb.served_pose(object(), types.SimpleNamespace(id="ii.xor"), 1, 9123)


def test_r3_r5_r6_the_served_pose_golden_binds_on_a_g10_seed(root, monkeypatch):  # noqa: F811
    from snn_data_lake.growth import grower as gr
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout import posed_problem as pp

    _opened(monkeypatch)
    seen = _spy(monkeypatch)
    receipt, out, script = _sit_at(root, monkeypatch, G10_SEED, gb.SERVED_POSE)
    assert receipt["admission_seed"] == ADMISSION and len(out) == len(script)
    ((brain, problem, kw),) = seen["pose"]
    labels = list(_IXN_INTENTS)
    f = kw["factory"]
    assert set(kw) - {"teach_schedule", "diagnosis", "epochs"} == {
        "factory",
        "projections",
        "unit_arm",
        "k",
        "admission",
        "allowed_block",
    }
    assert kw["allowed_block"] == gl.G10_RUN_BLOCK  # B2
    m_r = pp.bound_m_r(labels, G10_SEED, brain.posed_reader_lr())  # independent of pose_m_r
    assert f == {
        "problem_id": problem.id,
        "labels": labels,
        "seed": G10_SEED,  # the boot seed, never the admission seed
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
        "reader_band": {"form": "ratchet_v1", "w_max": 4.0},
        "m_r": m_r,
        "teach_cap": 1600,
    }
    assert f["w_feed"][0] is not f["w_feed"][1]  # never [[]] * 256 (B9)
    assert "reader_lr" not in f  # R6: the door stamps it
    assert f["reader_band"]["w_max"] == pp.canonical_out_w_max(len(labels), G10_SEED)  # R6
    ret = [{"source": lab, "sign": 1, "weight": 0.0, "delay": 0} for lab in labels]
    assert kw["projections"] == {str(i): {"feed": [0.0] * 256, "return": ret} for i in range(135)}
    assert (kw["unit_arm"], kw["k"]) == ("BATCH9", 8)
    # R5: the received admission seed and this problem's own ledger reach make_admission, no block
    assert seen["admission"] == [
        {
            "site": gr.PERCEPT_SITE,
            "centre_um": gr.PERCEPT_CENTRE_UM,
            "density_per_mm2": DENSITY_ASSUMED_PER_MM2,
            "seed": ADMISSION,
            "per_problem_ledger": brain.grower.ledger,
        }
    ]
    # R2's bind half: the bind passed the door's reader_d1 recheck of m_r (posed_problem.py:2309)
    assert brain._g9_actors[problem.id].factory["m_r"] == m_r


def test_r3_a_table_one_short_134_is_refused_by_the_135_bound(root, monkeypatch):  # noqa: F811
    from snn_data_lake.growth.grower import AdmissionRefused

    _opened(monkeypatch)
    with pytest.raises(AdmissionRefused, match=r"may admit 135 .*lacks ordinals \[134\]$"):
        _sit_at(root, monkeypatch, G10_SEED, "test_g10_served_pose:_n39_short")


def test_r7_every_batch_seed_of_the_top_admission_seed_lies_in_the_board_claim(monkeypatch):
    """Board claim (9985, 10000) gives one admission seed, 9985; its ordinals 0 and 14 place at 9985
    and 9999, both inside the claim, whatever the ledger-global batch id (two per ordinal).
    Equal streams on two differing ledgers: test_g3_n39_admission_stream.py."""
    import types

    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

    claim = (9985, 10000)
    (admit,) = {gb.admission_seed(bytes([i]) * 32, "gen.cap4d.v1.w0.i0", claim) for i in range(8)}
    seeds = []

    class Stop(Exception):
        pass

    def place(*a, **kw):
        seeds.append(kw["seed"])
        raise Stop

    monkeypatch.setattr(gl, "place_labeled", place)
    for ordinal in (0, 14):
        ledger = types.SimpleNamespace(problem_batches=lambda pid, o=ordinal: o)
        adm = gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_ASSUMED_PER_MM2,
            seed=admit,
            per_problem_ledger=ledger,
        )
        for batch_id in (3, 777):
            with pytest.raises(Stop):
                adm([], "gen.cap4d.v1.w0.i0", batch_id, resolve_problem=None, known_unit=None)
    assert seeds == [9985, 9985, 9999, 9999]
    assert all(claim[0] <= s < claim[1] for s in seeds)


def test_r2_r11_two_arms_bind_equal_poses_and_equal_m_r_end_to_end(root, monkeypatch):  # noqa: F811
    """R2/R11, weak form (N39.6a): two identical CARRIED sittings at rate None bind actors whose m_r
    (read from the bound actors) equals bound_m_r at that rate, with equal pose dicts. Parity across
    distinct arm modes, shams and controls at a set rate is owed."""
    from pathlib import Path

    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout import posed_problem as pp

    _opened(monkeypatch)
    seen = _spy(monkeypatch)
    actors = []
    for arm in ("LOOP", "FROZEN"):
        with monkeypatch.context() as m:  # _sit_at's item guard ends with each arm's sitting
            _sit_at(str(Path(root) / arm), m, G10_SEED, gb.SERVED_POSE)
        brain, problem, _ = seen["pose"][-1]
        actors.append(brain._g9_actors[problem.id].factory["m_r"])
    (a, pa, ka), (b, pb, kb) = seen["pose"]
    assert actors[0] == actors[1] == pp.bound_m_r(list(_IXN_INTENTS), G10_SEED, None)
    assert a is not b and a.posed_reader_lr() == b.posed_reader_lr() is None
    for key in ("factory", "projections", "unit_arm", "k", "allowed_block"):
        assert ka[key] == kb[key]
    one, two = seen["admission"]
    assert one.pop("per_problem_ledger") is not two.pop("per_problem_ledger")
    assert one == two


def test_r9_the_real_pose_on_a_port_copy_carries_train_units(root, monkeypatch):  # noqa: F811
    """R9 (B3, G3 PR 102 995ff8849): on a port-on exam copy the served actor posed by N39's pose
    joins the one population, reads the TRAIN units, judges only the served id, and admits units.
    Fixture TRAIN units (G3's `_train`); results come from discarded port-on copies, never the
    live brain."""
    from pathlib import Path

    from test_engine_generation import TeachArm
    from test_g3_n39_served_port import _spies, _train
    from test_g3_served_sitting import JOB, _gen_id, _items_script, _no_items, _play

    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.instruments import engine_generation as eg

    _opened(monkeypatch)
    pop = []
    real_close = Brain.close

    def close(self, *a, **k):
        actor = self._g9_actors.get(_gen_id())
        if actor is not None:
            pop.append(sorted(u.unit_id for u in actor.population.units))
        return real_close(self, *a, **k)

    script = _items_script(_gen_id(), 9900, epochs=2)
    kw = {"bind": TeachArm, "B": 400, "G": 10_000, "teach_ticks": 1, "wake_ticks": 3}
    with eg.carried_lake_engine(
        root, G10_SEED, "CARRIED", sleep_ticks=3, fresh_process=False, port=True, **kw
    ) as e:
        e.make_learner()
        train = _train(e.brain)
        e.finish()
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            calls = _spies(monkeypatch)  # G3's judge spies (R-B3a/b/e)
            monkeypatch.setattr(Brain, "close", close)
            served = {
                "problem_id": _gen_id(),
                "job": JOB,
                "pose": gb.SERVED_POSE,
                "admission_seed": ADMISSION,
            }
            out = []
            receipt = eg.examinee_session(
                copy,
                G10_SEED,
                400,
                1,
                {},
                None,
                None,
                out,
                _play(script),
                eg.saved_harness(Path(copy).parent),
                served=served,
            )
    assert len(out) == len(script) and pop and set(train) <= set(pop[-1])
    assert receipt["multi_problem_port"] is True and receipt["judge_skipped"] == ["ii.xor"]
    assert receipt["units_admitted"] > 0 and receipt["state"] in gb.SERVED_STATES
    assert [c for c in calls if c[1] not in (_gen_id(), None)] == []  # no other id judged (G3 form)
    assert not [
        c for c in calls if c[0] in ("trial_open", "retire_posed_unit", "consolidate_posed")
    ]
