"""G3 N37.0 reader rate path (g3-n37-reader-rate-path-DESIGN-1215.md r0 + r1, A and B confirm with
changes): the 2b setting `readout.learning_rate` reaches the posed actor's reader learner through
one bind-time field `reader_lr`, stamped by the Brain's door. Reds' intents, committed first.
Throwaway homes only; nothing here is a measurement."""

import gc
import inspect
import math
import subprocess
from pathlib import Path

import pytest
from test_posed_reader_rule import D1, RULE, _bind_marked
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.instruments import g10_engine_binder as gb
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused

ROOT = Path(__file__).resolve().parents[1]
RATE = "readout.learning_rate"
PID = "ii.twin"


def _adopt(brain, rate):
    brain.adopt_harness_settings({RATE: rate}, {gb.CONSTRUCTOR_RATE})


def _rates(actor):
    learner = actor.reader.learner
    return {learner.lr} | {n.lr for n in learner.neurons}


def _bound_m_r(brain, rate):
    labels = tuple(brain.brain._ixn.responses)
    return posed_problem.bound_m_r(labels, 0, rate)


# R0: no harness rate: no stamp, the constructor's rate, m_r unchanged (byte-identical behaviour)
def test_no_harness_rate_no_stamp():
    with _private_brain() as (brain, _):
        _, _, actor = _bind_marked(brain, problem_id=PID)
        assert "reader_lr" not in actor.factory
        assert _rates(actor) == {actor.reader.learner.neurons[0].lr}
        assert actor.factory["m_r"] == D1


# R1: a harness rate is stamped on every new bind; the reader learner and every neuron take it;
# m_r is judged at the bound rate (the default-rate m_r refuses)
def test_harness_rate_is_stamped_and_reaches_the_reader():
    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        assert brain.posed_reader_lr() == 0.37
        m_r = _bound_m_r(brain, 0.37)
        assert m_r == pytest.approx(D1 * 0.37 / posed_problem.reader_default_lr(), rel=1e-12)
        _, _, actor = _bind_marked(brain, problem_id=PID, m_r=m_r)
        assert actor.factory["reader_lr"] == 0.37 and type(actor.factory["reader_lr"]) is float
        assert _rates(actor) == {0.37}
        assert actor.reader.learner._syn_delta is None


def test_default_rate_m_r_under_a_harness_rate_refuses():
    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        with pytest.raises(PosedRefused, match="m_r"):
            _bind_marked(brain, problem_id=PID, m_r=D1)


def test_an_int_harness_rate_is_stamped_as_float():
    with _private_brain() as (brain, _):
        brain.adopt_harness_settings({RATE: 1}, {gb.CONSTRUCTOR_RATE})
        _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 1.0))
        assert type(actor.factory["reader_lr"]) is float


def test_a_factory_already_carrying_trace_is_still_stamped():
    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        real = brain.bind_part_d_reader
        brain.bind_part_d_reader = lambda f: real({**f, "trace": "per_event"})
        try:
            _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))
        finally:
            brain.__dict__.pop("bind_part_d_reader", None)
        assert actor.factory["reader_lr"] == 0.37 and _rates(actor) == {0.37}


# R2: one source, never a hand value
def _with_field(brain, **extra):
    real = brain.bind_part_d_reader
    brain.bind_part_d_reader = lambda f: real({**f, **extra})
    return real


def test_a_caller_reader_lr_differing_from_the_harness_rate_refuses():
    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        _with_field(brain, reader_lr=0.2)
        try:
            with pytest.raises(PosedRefused, match="READER_LR_SOURCE"):
                _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.2))
        finally:
            brain.__dict__.pop("bind_part_d_reader", None)


def test_a_caller_reader_lr_equal_to_the_harness_rate_passes():
    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        _with_field(brain, reader_lr=0.37)
        try:
            _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))
        finally:
            brain.__dict__.pop("bind_part_d_reader", None)
        assert _rates(actor) == {0.37}


def test_a_reader_lr_without_a_harness_rate_refuses():
    with _private_brain() as (brain, _):
        _with_field(brain, reader_lr=0.37)
        try:
            with pytest.raises(PosedRefused, match="READER_LR_SOURCE"):
                _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))
        finally:
            brain.__dict__.pop("bind_part_d_reader", None)


@pytest.mark.parametrize("bad", [0.0, -0.1, math.inf, math.nan, "0.37"])
def test_posed_source_types_the_field(bad):
    from test_g9_posed_actor import _bind  # noqa: F401  (fixture module import order)

    with pytest.raises(PosedRefused, match="reader_lr"):
        posed_problem.check_reader_lr({"reader_lr": bad})


# F4: every 2b setting reaches a posed learner or the bind refuses
def test_a_harness_setting_that_reaches_no_posed_learner_refuses_the_bind():
    with _private_brain() as (brain, _):
        brain.adopt_harness_settings(
            {RATE: 0.37, "sleep.teach_replay_ratio": 0.5}, {gb.CONSTRUCTOR_RATE}
        )
        with pytest.raises(PosedRefused, match="SETTING_UNREACHED"):
            _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))


def test_chooser_values_do_not_refuse():
    with _private_brain() as (brain, _):
        brain.adopt_harness_settings(
            {RATE: 0.37, "selfbuild.select_lr": 0.1, "selfbuild.step_size": 1},
            {gb.CONSTRUCTOR_RATE},
        )
        _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))
        assert _rates(actor) == {0.37}


# R3 + R4: restore keeps the bind rate; a later boot's different rate reaches only new binds
def test_restart_keeps_the_bind_rate_and_new_binds_take_the_new_rate():
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            again.adopt_harness_settings({RATE: 0.2}, {0.37})
            assert _rates(again._g9_actors[PID]) == {0.37}  # never re-rated (one-way per actor)
            _, _, fresh = _bind_marked(again, problem_id="ii.xor", m_r=_bound_m_r(again, 0.2))
            assert _rates(fresh) == {0.2}
        finally:
            again.close()
            gc.collect()


def test_restore_refuses_a_saved_rate_that_differs_from_the_bind():
    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))
        actor.reader.learner.neurons[0].lr = 0.06
        with pytest.raises(PosedRefused, match="READER_LR_RESTORE"):
            posed_problem.check_restored_reader_lr(actor)


# R5: the chat learner's path is unchanged
def test_adopt_harness_settings_is_byte_identical():
    from snn_data_lake.engine.brain import Brain

    old = subprocess.run(
        ["git", "show", "248df83f4:src/snn_data_lake/engine/brain.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert inspect.getsource(Brain.adopt_harness_settings) in old


# R7 (F2): the lever on the gated rule body is the margin floor: the same teach at two rates leaves
# different reader weights (report: the step saturates at the band cap above some rate)
def test_the_same_teach_at_two_rates_moves_the_reader_differently():
    from snn_data_lake.instruments import g5_part_d_cells as cells

    labels = ["A", "B", "C"]
    x = [1.0 if k % 7 == 0 else 0.0 for k in range(256)]
    weights = {}
    for rate in (0.06, 0.37):
        learner = cells._learner(labels, cells.PD_H, 0)
        posed_problem.set_reader_rate(learner, rate)
        teacher = posed_problem.MarginTeacher(learner, cap=10, band=True)
        teacher.teach_one(x, "B")
        weights[rate] = [list(n.w) for n in learner.neurons]
    assert weights[0.06] != weights[0.37]


def test_pa1_step_cancels_lr_and_label_margin_steps_through_the_learner():
    """Disclosure pins (F2 as corrected): pa1_band_v1 deposits tau / lr through a neuron scaling by
    lr (lr cancels; the rate acts via m_r only); label_margin_v1 steps through learner.interact (its
    own lr-scaled step) with the m_r floor."""
    assert "tau / lr" in inspect.getsource(posed_problem.PosedActor._pa1_step)
    assert "learner.interact(" in inspect.getsource(posed_problem.PosedActor._reader_label_1a)


assert RULE == "label_margin_v1"


# ---- as-built lens round (A1/B1, A4/B2, B4; 2026-12-15): reds' intents first ----


def test_a_non_rate_harness_setting_alone_refuses_the_bind():
    with _private_brain() as (brain, _):
        brain.adopt_harness_settings({"sleep.teach_replay_ratio": 0.5}, {gb.CONSTRUCTOR_RATE})
        with pytest.raises(PosedRefused, match="SETTING_UNREACHED"):
            _bind_marked(brain, problem_id=PID)


def test_set_reader_rate_is_called_only_at_bind_and_by_bound_m_r():
    import ast

    src = ROOT / "src" / "snn_data_lake"
    callers = []
    for path in src.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if isinstance(fn, ast.FunctionDef):
                for node in ast.walk(fn):
                    if isinstance(node, ast.Call):
                        f = node.func
                        name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
                        if name == "set_reader_rate":
                            callers.append((path.relative_to(src).as_posix(), fn.name))
    assert sorted(callers) == [
        ("readout/posed_problem.py", "__init__"),
        # 2026-12-24 (PR 174): an exam.v1 attempt's fresh learner gets the bind's own rate
        ("readout/posed_problem.py", "_start_learner"),
        ("readout/posed_problem.py", "bound_m_r"),
    ], callers


def test_posed_actor_restore_refuses_a_saved_rate_that_differs_from_the_bind():
    with _private_brain() as (brain, _):
        _adopt(brain, 0.37)
        _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, 0.37))
        saved = actor.state_dict()
        actor.reader.learner.neurons[0].lr = 0.06
        planted = actor.state_dict()
        assert posed_problem.PosedActor.restore(
            saved, brain._g9_birth_records(), brain._reservoir_of
        )
        with pytest.raises(PosedRefused, match="READER_LR_RESTORE"):
            posed_problem.PosedActor.restore(
                planted, brain._g9_birth_records(), brain._reservoir_of
            )


# N38 witness (coordinator 11:10Z, G10 N38.4/N38.5; design r1 F3): the examinee writes the rate
# its posed reader was GIVEN at bind -- the stamped factory value itself, never recomputed from
# the settings -- as `examinee_reader_lr`; None when the bind carried no rate; a reader that no
# longer holds it refuses.
WITNESS_RATE = 0.1 + 0.2  # non-terminating: exact float64 equality, as through JSON


def test_the_witness_is_the_bound_value_not_a_recomputed_one():
    import json

    from snn_data_lake.instruments import engine_generation as eg

    with _private_brain() as (brain, _):
        _adopt(brain, WITNESS_RATE)
        _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, WITNESS_RATE))
        brain._harness_settings[RATE] = 0.5  # a later settings value is never read by the witness
        got = eg.reader_witness(actor)
        assert list(got) == [eg.WITNESS] == ["examinee_reader_lr"]
        assert got[eg.WITNESS] is actor.factory["reader_lr"]
        back = json.loads(json.dumps(got))[eg.WITNESS]
        assert type(back) is float and back == WITNESS_RATE == 0.30000000000000004


def test_the_witness_is_none_without_a_bound_rate():
    from snn_data_lake.instruments import engine_generation as eg

    with _private_brain() as (brain, _):
        _, _, actor = _bind_marked(brain, problem_id=PID)
        assert eg.reader_witness(actor) == {"examinee_reader_lr": None}


@pytest.mark.parametrize("where", ["learner", "neuron"])
def test_the_witness_refuses_a_reader_that_no_longer_holds_the_bound_rate(where):
    from snn_data_lake.instruments import engine_generation as eg

    with _private_brain() as (brain, _):
        _adopt(brain, WITNESS_RATE)
        _, _, actor = _bind_marked(brain, problem_id=PID, m_r=_bound_m_r(brain, WITNESS_RATE))
        learner = actor.reader.learner
        (learner if where == "learner" else learner.neurons[-1]).lr = 0.3
        with pytest.raises(PosedRefused, match="READER_LR_WITNESS"):
            eg.reader_witness(actor)


def test_the_witness_reads_no_settings():
    from snn_data_lake.instruments import engine_generation as eg

    for fn in (eg.reader_witness, posed_problem.bound_reader_lr):
        src = inspect.getsource(fn)
        assert "settings" not in src.split('"""')[-1] and "posed_reader_lr" not in src
