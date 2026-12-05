"""T131 readout encoding row: the event-code subclass, the red that the incumbent is untouched, and
the contest runner's code paths on SYNTHETIC masks (no pool, no contest seed, no lake, no Brain)."""

import hashlib
import random

import pytest

from snn_data_lake.instruments import readout_contest
from snn_data_lake.readout import event_code as ec
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

#: sha256 of the incumbent's drives on the fixture below, with the incumbent's files as they are on
#: the landing branch at fae307ec (this branch does not edit them). A change to the incumbent's
#: encode, kernel or drive moves it.
INCUMBENT_DIGEST = "f45db898f3cff5b9de99f94a1c1e253c24b85945713f6ccac5f9e94bfb71310d"


def _masks(seed, items, n, p=0.115):
    rng = random.Random(seed)
    return [[1.0 if rng.random() < p else 0.0 for _ in range(n)] for _ in range(items)]


def _incumbent_digest(learner_cls=SpikingInteractionLearner):
    xs = _masks(8900, 12, 64)
    lr = learner_cls(["A", "B", "C"], 64, seed=8900)
    for i, x in enumerate(xs):
        lr.interact(x, "ABC"[i % 3], _record=False)
    rows = [[lr._drive(nr, lr.encode(x)) for nr in lr.neurons] for x in xs]
    return hashlib.sha256(repr(rows).encode()).hexdigest()


def test_incumbent_is_untouched():
    assert _incumbent_digest() == INCUMBENT_DIGEST


def test_incumbent_red_fires_on_a_planted_kernel_change():
    class Planted(SpikingInteractionLearner):
        def _psp(self, dt):
            return super()._psp(dt) * 1.0000001

    assert _incumbent_digest(Planted) != INCUMBENT_DIGEST


def test_self_check_runs():
    ec.main()


def test_no_carrier_until_adoption():
    lr = ec.EventCodeLearner(["A", "B"], 8, scale="raw")
    with pytest.raises(NotImplementedError):
        lr.state_dict()
    with pytest.raises(ValueError):
        ec.EventCodeLearner(["A", "B"], 8, scale="drive_over_active")


def test_runner_paths_and_reading_on_synthetic_masks():
    run = readout_contest
    row = run.run_seed(8900, X8=_masks(8900, 400, 2048), epochs=1, cap=1, t4=False)
    d = row["diag"]
    for w in ("256", "1024", "2048"):
        assert d[w]["R"]["t6_mults_per_neuron"] == int(w)
        assert not d[w]["R"]["t1_same"], "the incumbent's drives depend on line numbering"
        for arm in run.CANDS:
            assert d[w][arm]["t1_same"] and d[w][arm]["t2_same"]
            assert d[w][arm]["t6_ok"] and d[w][arm]["t8_ok"]
    assert d["256"]["T0"] == {"same": True, "red_fires": True}
    stub = {"R": True, **{arm: {"solved": True, "shuffled_solved": False} for arm in run.CANDS}}
    rows = [{**row, "seed": s, "t4": {"pd_p1": stub}} for s in run.SEEDS]
    out = run.reading(rows)
    assert set(out["arms"]) == set(run.CANDS) and out["t4_cells_counted"] == 10
    for arm in run.CANDS:
        tests = out["arms"][arm]["tests"]
        assert tests["T1"] and tests["T2"] and tests["T6"] and tests["T8"]
