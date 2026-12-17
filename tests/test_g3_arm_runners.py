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
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9000
T_POST_G = gc.T_POST_G
TRAIN = {**gc.TRAIN, "epochs": 2}  # fixture: fewer training epochs than V5's 20, for speed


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
    source = gc.targeted_source(arm, train=TRAIN, k=1)
    units, evals = source(3)
    assert [u.unit_id for u in units] == [0, 1, 2] and [u.sign for u in units] == [1, 1, -1]
    assert evals == 3 * (len(arm.texts) * TRAIN["epochs"] + len(arm.validation_rows()))
    assert all(u.out == (0.0,) * 9 and len(u.w_in) == 52 for u in units)
    again, _ = source(1)
    assert again[0].unit_id == 3  # ids never reused
    # the residual is read through the CURRENT drives: a different segment trains a different row
    other = _arm("ii.xor", stack=True)
    other._install((GrownUnit(99, (5.0,) * 52, 1.0, 12, 1, (3.0,) + (0.0,) * 8),))
    moved, _ = gc.targeted_source(other, train=TRAIN, k=1)(3)
    assert moved[0].w_in != units[0].w_in


def _admission():
    from snn_data_lake.growth.growth_loop import make_admission

    return make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )  # fixture values, as growth_loop's own self-check uses


def _ledger(tmp_path):
    return Ledger(tmp_path / "lake.bin", BudgetValues(first=tp.FIRST_BUDGET, beta=None))


def test_incumbent_arm_never_grows_and_scores_the_penalty(tmp_path):
    arm = _arm("ii.xor", stack=True)
    out = gc.run_arm("INCUMBENT", arm, _ledger(tmp_path), epochs=3, incumbent_epochs=6)
    assert out == {
        "solved": False,
        "future_solved": False,
        "size": None,
        "state": "UNSOLVED",
        "admitted": 0,
    }
    assert arm.segment == () and len(arm.attempts) == 2
    assert gc.restricted_score(out, 52, 9) == 54


def test_incumbent_needs_its_attempt_count(tmp_path):
    with pytest.raises(ValueError):
        gc.run_arm("INCUMBENT", _arm(), _ledger(tmp_path), epochs=3)


def test_a_solved_incumbent_reads_future_once(tmp_path):
    arm = _arm()
    out = gc.run_arm("INCUMBENT", arm, _ledger(tmp_path), epochs=400, incumbent_epochs=400)
    assert out["solved"] and out["future_solved"] and out["size"] == 0


def test_targeted_arm_runs_the_gated_loop_and_journals_every_unit(tmp_path):
    arm = _arm("ii.xor", stack=True)
    ledger = _ledger(tmp_path)
    out = gc.run_arm(
        "TARGETED",
        arm,
        ledger,
        source=gc.targeted_source(arm, train=TRAIN, k=1),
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
        source=gc.targeted_source(sham, train=TRAIN, k=1),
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
        gc.run_arm("SHAM", _arm("ii.xor"), _ledger(tmp_path), source=None, admission=None)
    with pytest.raises(ValueError):
        gc.run_arm(
            "TARGETED",
            _arm("ii.xor", hold=True),
            _ledger(tmp_path),
            source=None,
            admission=None,
        )


@pytest.mark.parametrize("arm", ["PRESIZED_FROZEN", "PRESIZED_SELECTED", "COL"])
def test_presized_and_unknown_arms_are_refused_by_run_arm(tmp_path, arm):
    with pytest.raises(ValueError):
        gc.run_arm(arm, _arm(), _ledger(tmp_path))


def test_incumbent_is_taught_exactly_its_epoch_budget(tmp_path):
    arm = _arm("ii.xor", stack=True)
    gc.run_arm("INCUMBENT", arm, _ledger(tmp_path), epochs=4, incumbent_epochs=10)
    assert [a["epochs"] for a in arm.attempts] == [4, 4, 2] and arm.epochs_taught == 10


def test_selection_draws_k_per_slot_and_keeps_the_best_eq6_score():
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.growth.grown_code import segment_psp

    arm = _arm("ii.xor", stack=True)
    units, evals = gc.targeted_source(arm, train=TRAIN, k=3)(2)
    val = arm.validation_rows()
    assert [u.sign for u in units] == [1, -1]
    assert evals == 2 * 3 * (len(arm.texts) * TRAIN["epochs"] + len(val))
    # rebuild slot 1's three candidates (ids 0-2) and check the kept one has the top score
    all3, _ = gc.targeted_source(arm, train=TRAIN, k=1)(3)
    residual = [[y - p for y, p in zip(r[1], r[2], strict=True)] for r in val]
    scores = [
        contribution([segment_psp((u,), r[0], 8.0, T_POST_G)[0] for r in val], residual)
        for u in all3
    ]
    best = max(range(3), key=lambda i: (scores[i], -i))
    assert units[0].unit_id == best and units[0].w_in == all3[best].w_in
    assert units[1].unit_id in (3, 4, 5)


def test_random_source_is_untrained_label_free_and_fires_on_about_half():
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    arm = _arm("ii.xor", stack=True)
    units = gc.random_source(arm)(9)
    again = gc.random_source(_arm("ii.xor", stack=True))(9)
    assert units == again  # a pure function of (seed, unit_id)
    assert [u.sign for u in units] == [1] * 8 + [-1] and len({u.w_in for u in units}) == 9
    codes = [list(arm.learner.encode(text_features(t, 52))) for t in arm.texts]
    for u in units:
        fired = sum(latency(u, c, 8.0) is not None for c in codes)
        assert 0 < fired <= len(codes)
        assert fired >= len(codes) / 2  # the median threshold: at least half fire


def test_matched_epochs_follow_the_targeted_attempts_and_never_exceed_them():
    attempts = [{"size": 0, "epochs": 30}, {"size": 9, "epochs": 400}, {"size": 18, "epochs": 12}]
    assert gc.matched_epochs(attempts, 9) == 430
    assert gc.matched_epochs(attempts, 18) == 442
    assert gc.matched_epochs(attempts, 36) == 442  # no m x E above the last size (2.8)


def test_unit_streams_are_distinct_across_seeds_and_roles():
    """V7 red: 8 confirmatory seeds x 2 roles x 400 ids, no two units share a stream."""
    import random

    keys = [
        gc._unit_stream(role, s, uid)
        for s in gc.CONFIRMATORY_SEEDS
        for role in ("candidate", "random")
        for uid in range(400)
    ]
    assert len(set(keys)) == len(keys)
    firsts = [random.Random(k).random() for k in keys]
    assert len(set(firsts)) == len(firsts)
    # the r1 rule's failure: seed s unit 1 must not equal seed s+1 unit 0
    a = gc.random_source(_arm("ii.xor"))(2)[1].w_in
    b = gc.random_source(gc.ArmLearner(_learner(), tp.PROBLEMS["ii.xor"], SEED + 1))(1)[0].w_in
    assert a != b


def test_presized_networks_use_the_growth_batch_layout():
    seen = []

    def spy(arm):
        src = gc.random_source(arm)

        def draw(n):
            units = src(n)
            seen.append([u.sign for u in units])
            return units

        return draw

    targeted = _arm("ii.xor", stack=True)
    targeted.attempt(1)
    gc.presized_outcome(
        "PRESIZED_FROZEN", lambda: _arm("ii.xor", stack=True), targeted, budget=18, source=spy
    )
    assert seen == [[1] * 8 + [-1]] * 3  # size 9: one batch; size 18: two batches


def test_presized_solves_at_the_first_grid_size_with_matched_teaching():
    targeted = _arm()
    targeted.attempt(400)  # the twin solves without growth: every grid size gets its epochs
    out = gc.presized_outcome("PRESIZED_FROZEN", lambda: _arm(), targeted, budget=52)
    assert out == {
        "solved": True,
        "future_solved": True,
        "size": 9,
        "state": "SOLVED",
        "admitted": 9,
    }


def test_presized_reports_unsolved_when_no_size_solves():
    targeted = _arm("ii.xor", stack=True)
    targeted.attempt(2)
    out = gc.presized_outcome(
        "PRESIZED_SELECTED",
        lambda: _arm("ii.xor", stack=True),
        targeted,
        budget=18,
        source=lambda a: gc.targeted_source(a, train=TRAIN, k=1),
    )
    assert out["state"] == "UNSOLVED" and gc.restricted_score(out, 52, 9) == 54
    with pytest.raises(ValueError):
        gc.presized_outcome("RANDOM", lambda: _arm(), targeted, budget=18)


def test_the_seed_guard_defaults_to_g3s_block_and_another_block_must_be_passed_by_name():
    problem = tp.PROBLEMS["ii.xor"]
    with pytest.raises(ValueError):
        gc.ArmLearner(_learner(), problem, 10400)
    arm = gc.ArmLearner(_learner(), problem, 10400, allowed_block=(10400, 10600))
    assert arm.seed == 10400
    with pytest.raises(ValueError):
        gc.ArmLearner(_learner(), problem, SEED, allowed_block=(10400, 10600))
