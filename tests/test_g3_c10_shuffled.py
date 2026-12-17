"""specs/022 T111 (G3) C10: candidates trained on shuffled labels (g3-c10-shuffled-labels-1205.md).

Exposed dev seed 9000 only, short fixture epochs; no confirmatory seed is read.
"""

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9000
TRAIN = {**gc.TRAIN, "epochs": 2}


def _arm(problem="ii.xor"):
    return gc.ArmLearner(tp.canonical_incumbent(SEED), tp.PROBLEMS[problem], SEED)


def _admission():
    return make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )


def _ledger(path):
    return Ledger(path, BudgetValues(first=tp.FIRST_BUDGET, beta=None))


def test_shuffle_changes_the_trained_rows_and_nothing_else_about_a_draw():
    true, _ = gc.targeted_source(_arm(), train=TRAIN, k=1)(3)
    shuffled, evals = gc.targeted_source(_arm(), train=TRAIN, k=1, shuffle=True)(3)
    arm = _arm()
    assert [u.w_in for u in true] != [u.w_in for u in shuffled]
    assert [(u.unit_id, u.sign, u.threshold, u.window) for u in true] == [
        (u.unit_id, u.sign, u.threshold, u.window) for u in shuffled
    ]
    assert evals == 3 * (len(arm.texts) * TRAIN["epochs"] + len(arm.validation_rows()))
    again, _ = gc.targeted_source(_arm(), train=TRAIN, k=1, shuffle=True)(3)
    assert [u.w_in for u in again] == [u.w_in for u in shuffled]  # the draw's own stream


def test_the_shuffled_arm_admits_exactly_the_true_arms_batch_count(tmp_path):
    true, shuffled = _arm(), _arm()
    got = gc.c10_pair(
        true,
        shuffled,
        _ledger(tmp_path / "t.bin"),
        _ledger(tmp_path / "s.bin"),
        admission=_admission(),
        epochs=2,
        train=TRAIN,
        k=1,
    )
    assert got["state"] == "READ" and got["batches"] >= 1
    assert len(shuffled.segment) <= len(true.segment) == got["batches"] * 9
    if got["shuffled"]["state"] != "SOLVED":
        assert len(shuffled.segment) == len(true.segment)
    assert got["d"] == got["true"]["score"] - got["shuffled"]["score"]
    assert got["epochs"] == {"true": true.epochs_taught, "shuffled": shuffled.epochs_taught}
    assert got["shuffled_trained_less"] == (shuffled.epochs_taught < true.epochs_taught)
    assert got["agreement"] and all(0.0 <= a <= 1.0 for a in got["agreement"])
    assert 0.0 <= got["shuffled"]["score"] <= 1.0


def test_the_future_split_is_read_once_per_arm():
    arm, calls = _arm(), []
    real = tp.read_split

    def counting(*a, **k):
        calls.append(a[2])
        return real(*a, **k)

    tp.read_split = counting
    try:
        first = gc.future_score(arm)
        arm.future_solved()
        assert gc.future_score(arm) == first
    finally:
        tp.read_split = real
    assert calls.count("future") == 1


def test_a_true_arm_that_admits_nothing_gives_no_pair(tmp_path):
    true = _arm("ii.twin")  # separable: the certificate licenses no growth
    got = gc.c10_pair(
        true,
        _arm("ii.twin"),
        _ledger(tmp_path / "t.bin"),
        _ledger(tmp_path / "s.bin"),
        admission=_admission(),
        epochs=1,
        train=TRAIN,
        k=1,
    )
    assert got["state"] == "REFUSED" and true.segment == ()
