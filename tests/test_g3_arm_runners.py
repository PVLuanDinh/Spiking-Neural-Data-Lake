"""specs/022 T111 (G3): the arm runners' learner adapter and the INCUMBENT / TARGETED / SHAM arms.

Pre-registration g3-growth-loop.md 2.6, 2.8 and the 2026-10-15 amendment's 2.6 debt (E = 400,
stable-10 early end, the actual recorded exposure). Exposed dev seed 9000 only; no confirmatory
family is read. The fixtures that need a learner that CAN learn the separable twin drop the
plasticity stack (the canonical stack blocks it: owner relay #2135 "Fix the stack first"); that is
a fixture choice, never an arm.
"""

import pytest

from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9000
T_POST_G = 15.0  # fixture value only (the registered value is owed)
TRAIN = {"init": 0.1, "threshold": 1.0, "window": 12, "tau": 8.0, "eta": 0.05, "epochs": 2}


def _learner(stack=True):
    unit = tp.canonical_incumbent(SEED)
    if not stack:
        unit.stack = None
    return unit


def _arm(problem="ii.twin", stack=False, hold=False):
    return gc.ArmLearner(
        _learner(stack), tp.PROBLEMS[problem], SEED, t_post_g=T_POST_G, hold_outputs=hold
    )


def test_attempt_ends_early_at_the_first_stable_ten_run_and_records_exposure():
    arm = _arm()
    assert arm.attempt(400)
    (row,) = arm.attempts
    assert row["solved"] and row["size"] == 0 and row["epochs"] < 400
    reads = row["reads"]
    assert len(reads) == row["epochs"] and all(reads[-tp.STABLE :])
    assert not all(reads[-tp.STABLE - 1 :])  # it stopped at the FIRST run of ten
    assert arm.epochs_taught == row["epochs"]


def test_an_unsolved_attempt_runs_all_epochs_and_the_schedule_continues():
    arm = _arm("ii.xor")
    assert not arm.attempt(3)
    assert not arm.attempt(2)
    assert [r["epochs"] for r in arm.attempts] == [3, 2] and arm.epochs_taught == 5
    # the second attempt teaches epochs 4-5 of the ONE schedule, never redraws 1-2
    fresh = _arm("ii.xor")
    fresh.attempt(5)
    assert fresh.learner.state_dict() == arm.learner.state_dict()


def test_attempt_refuses_a_nonpositive_epoch_count():
    with pytest.raises(ValueError):
        _arm().attempt(0)


def test_the_adapter_refuses_a_seed_outside_g3s_block():
    with pytest.raises(ValueError):
        gc.ArmLearner(_learner(), tp.PROBLEMS["ii.xor"], 8000, t_post_g=T_POST_G)


def test_t_post_g_must_follow_every_grown_window():
    arm = _arm()
    unit = GrownUnit(0, (0.1,) * 52, 1.0, 12, 1, (0.0,) * 9)
    with pytest.raises(ValueError):
        gc.ArmLearner(_learner(), tp.PROBLEMS["ii.xor"], SEED, t_post_g=12.0)._install((unit,))
    arm._install((unit,))
    assert arm.segment == (unit,)


def test_the_port_is_the_learners_own_chat_grown_port():
    """No second port (P2): the grown drive reaches the real argmax through _g9_context."""
    arm = _arm("ii.xor", stack=True)
    texts = arm.texts
    before = [arm.learner.route_text(t) for t in texts]
    strong = GrownUnit(0, (5.0,) * 52, 1.0, 12, 1, tuple(1e6 if k == 3 else 0.0 for k in range(9)))
    arm._install((strong,))
    assert [arm.learner.route_text(t) for t in texts] == [arm.learner.responses[3]] * len(texts)
    arm._install(())
    assert [arm.learner.route_text(t) for t in texts] == before


def test_held_outputs_never_learn_and_read_nothing():
    arm = _arm(hold=True)
    unit = GrownUnit(0, (5.0,) * 52, 1.0, 12, 1, (0.0,) * 9)
    arm._install((unit,))
    arm.attempt(3)
    assert arm.segment[0].out == (0.0,) * 9


def test_targeted_source_trains_against_the_current_residual():
    arm = _arm("ii.xor", stack=True)
    source = gc.targeted_source(arm, **TRAIN)
    units, evals = source(3)
    assert [u.unit_id for u in units] == [0, 1, 2] and [u.sign for u in units] == [1, 1, -1]
    assert evals == 3 * len(arm.texts) * TRAIN["epochs"]
    assert all(u.out == (0.0,) * 9 and len(u.w_in) == 52 for u in units)
    again, _ = source(1)
    assert again[0].unit_id == 3  # ids never reused
    # the residual is read through the CURRENT drives: a different segment trains a different row
    other = _arm("ii.xor", stack=True)
    other._install((GrownUnit(99, (5.0,) * 52, 1.0, 12, 1, (3.0,) + (0.0,) * 8),))
    moved, _ = gc.targeted_source(other, **TRAIN)(3)
    assert moved[0].w_in != units[0].w_in


def _admission():
    from snn_data_lake.growth.growth_loop import make_admission

    return make_admission(
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=SEED
    )  # fixture values, as growth_loop's own self-check uses


def _ledger(tmp_path):
    return Ledger(tmp_path / "lake.bin", BudgetValues(first=tp.FIRST_BUDGET, beta=None))


def test_incumbent_arm_never_grows_and_scores_the_penalty(tmp_path):
    arm = _arm("ii.xor", stack=True)
    out = gc.run_arm("INCUMBENT", arm, _ledger(tmp_path), epochs=3, incumbent_attempts=2)
    assert out == {"solved": False, "future_solved": False, "size": None, "state": "UNSOLVED"}
    assert arm.segment == () and len(arm.attempts) == 2
    assert gc.restricted_score(out, 52, 9) == 54


def test_incumbent_needs_its_attempt_count(tmp_path):
    with pytest.raises(ValueError):
        gc.run_arm("INCUMBENT", _arm(), _ledger(tmp_path), epochs=3)


def test_a_solved_incumbent_reads_future_once(tmp_path):
    arm = _arm()
    out = gc.run_arm("INCUMBENT", arm, _ledger(tmp_path), epochs=400, incumbent_attempts=1)
    assert out["solved"] and out["future_solved"] and out["size"] == 0


def test_targeted_arm_runs_the_gated_loop_and_journals_every_unit(tmp_path):
    arm = _arm("ii.xor", stack=True)
    ledger = _ledger(tmp_path)
    out = gc.run_arm(
        "TARGETED",
        arm,
        ledger,
        source=gc.targeted_source(arm, **TRAIN),
        batch=9,
        admission=_admission(),
        epochs=2,
    )
    rec = ledger.ledger("ii.xor")
    assert out["state"] == rec.state
    assert len(arm.segment) == rec.spend_units == len(ledger.units())
    if not out["solved"]:
        assert gc.restricted_score(out, 52, 9) == 54
    assert all(a["epochs"] <= 2 for a in arm.attempts)


def test_sham_arm_grows_but_reads_like_the_incumbent(tmp_path):
    sham = _arm("ii.xor", stack=True, hold=True)
    out = gc.run_arm(
        "SHAM",
        sham,
        _ledger(tmp_path),
        source=gc.targeted_source(sham, **TRAIN),
        batch=9,
        admission=_admission(),
        epochs=2,
    )
    assert sham.segment and all(u.out == (0.0,) * 9 for u in sham.segment)
    incumbent = _arm("ii.xor", stack=True)
    for row in sham.attempts:
        incumbent.attempt(row["epochs"])
    assert [r["reads"] for r in incumbent.attempts] == [r["reads"] for r in sham.attempts]
    assert not out["solved"]


def test_sham_needs_held_outputs_and_targeted_refuses_them(tmp_path):
    with pytest.raises(ValueError):
        gc.run_arm("SHAM", _arm("ii.xor"), _ledger(tmp_path), source=None, batch=9, admission=None)
    with pytest.raises(ValueError):
        gc.run_arm(
            "TARGETED",
            _arm("ii.xor", hold=True),
            _ledger(tmp_path),
            source=None,
            batch=9,
            admission=None,
        )


@pytest.mark.parametrize("arm", ["RANDOM", "PRESIZED_FROZEN", "PRESIZED_SELECTED", "COL"])
def test_unruled_arms_are_refused_by_name(tmp_path, arm):
    with pytest.raises(NotImplementedError if arm in gc.ARMS else ValueError):
        gc.run_arm(arm, _arm(), _ledger(tmp_path))
