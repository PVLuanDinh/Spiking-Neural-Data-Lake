"""G9's feed and source controls (A2, A6, A9, A0-shuf): each switch takes, or its arm refuses.

Throwaway homes, problem c1d and G3's spent fixture seed 9900 only; no campaign seed is read.
"""

import copy
import json

import pytest
import test_module_home_isolation
from test_one_grower_t6b import _owner

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import g9_feed_controls as fc
from snn_data_lake.instruments import g9_recut_run as rr
from snn_data_lake.instruments.g9_arms import G9Arm, G9ArmRefused
from snn_data_lake.instruments.g9_screen import pose_for
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes

SEED, PID, S = 9900, "c1d", 3


def _taught():
    """(texts, labels) of the first teach epoch, in the order the growth source reads them."""
    (epoch,) = tp.PROBLEMS[PID].teach_epochs(SEED, 1)
    return [e[-1].text for e in epoch], [e[-1].label for e in epoch]


def _batches(kind, labels=None):
    texts, truth = _taught()
    return [
        gl.column_batch(texts, labels or truth, SEED, PID, o, 9, kind, 0, first_id=o)
        for o in range(0, 135, 9)
    ]


def _sent(actor, text):
    """What each unit delivers through its feed column in the engine's own read of one text."""
    pool = copy.deepcopy(actor.reader.drive._pool)
    pool.reset_carriers()
    real, out = actor.population.feed, []
    feed = [[float(j == k) for k in range(len(actor.units))] for j in range(len(actor.units))]
    actor.population.feed = feed + [[0.0] * len(actor.units)] * (len(real) - len(feed))
    from snn_data_lake.instruments import g5_readout_cells as cells

    pool_features = cells.pool_features
    cells.pool_features = lambda p, t, feed: out.append(feed) or pool_features(p, t, feed=feed)
    try:
        actor._turn_features(pool, [(text, "probe", None)], actor.reader.learner.tau, {})
    finally:
        actor.population.feed, cells.pool_features = real, pool_features
    return out[0][: len(actor.units)]


def _inputs(units):
    return [sum(map(bool, u.w_in)) for u in units]


@pytest.mark.parametrize("arm_id, kind", sorted(fc.RANDOM_SOURCE.items()))
def test_a_matched_source_keeps_the_budget_and_not_the_units(arm_id, kind):
    texts, _ = _taught()
    pairs = list(zip(_batches("column.v1"), _batches(kind), strict=True))
    for (a0, cost), (units, own_cost) in pairs:
        assert own_cost == cost  # the same search ran
        assert [(u.unit_id, u.sign) for u in units] == [(u.unit_id, u.sign) for u in a0]
        if arm_id == "A6":
            assert _inputs(units) == _inputs(a0)
        else:
            assert fc._firing(units, texts) == fc._firing(a0, texts)
    # and each matches what the other does not: neither arm is a renamed copy of the other or of A0
    a0, units = ([u for b in side for u in b[0]] for side in zip(*pairs, strict=True))
    other = fc._firing if arm_id == "A6" else lambda x, _: _inputs(x)
    assert other(units, texts) != other(a0, texts)
    assert sum(u.w_in != v.w_in for u, v in zip(units, a0, strict=True)) > 100
    assert _batches(kind) == _batches(kind)


def test_a_matched_source_reads_the_labels_only_through_the_number_it_matches(monkeypatch):
    """With the search made blind to the labels, other labels draw the same units."""
    from snn_data_lake.growth import candidate_lifecycle

    monkeypatch.setattr(candidate_lifecycle, "contribution", lambda fired, residual: sum(fired))
    _, truth = _taught()
    other = truth[1:] + truth[:1]
    assert other != truth
    for kind in gl.MATCHED_SOURCES:
        assert _batches(kind, other) == _batches(kind)


def test_the_training_core_refuses_a_source_it_does_not_build():
    from snn_data_lake.training.many_brains import columns

    for kind in gl.MATCHED_SOURCES:
        with pytest.raises(ValueError, match="COLUMN"):
            columns(*_taught(), SEED, PID, [0], 9, kind, 0)


@pytest.mark.parametrize("arm_id", ["A2", "A6"])
def test_a_random_arm_grows_its_own_units_and_a_planted_failure_refuses(arm_id, monkeypatch):
    with home.throwaway_home(), _owner() as brain:
        arm = G9Arm(arm_id, pose=pose_for(PID, SEED, 1), sleep_ticks=S)
        arm.teach(brain, PID)
        (row,) = arm.taught
        did, kw = row["control"], arm._pose(brain, tp.PROBLEMS[PID])
        assert (did["units"], did["batches"]) == (135, 15) == (row["spend_units"], 15)
        assert did["not_a0s"] > 100
        check = fc.CONTROLS[arm_id].check
        assert check(brain, PID, kw) == did
        if arm_id == "A6":
            assert did["inputs"] == did["a0_inputs"] and 0 <= did["every_word_batches"] < 15
        else:
            assert did["drive_norm"] == did["a0_drive_norm"] > 0
            assert len(did["text_norms"]) == len(did["a0_text_norms"]) == len(_taught()[0])
            assert (
                did["text_norms"] != did["a0_text_norms"]
            )  # joint firing is not matched: reported
            zero = {k: {**e, "feed": [0.0] * 256} for k, e in kw["projections"].items()}
            with pytest.raises(G9ArmRefused, match="^G9_A2_NORM"):
                check(brain, PID, {**kw, "projections": zero})
            with pytest.raises(G9ArmRefused, match="^G9_A2_UNFED"):
                check(brain, PID, {**kw, "feed_law": None})
            # what the engine really feeds the pool, per taught text: 1 for each unit that fires
            actor, texts = brain._g9_actors[PID], _taught()[0]
            sent = [sum(col) for col in zip(*(_sent(actor, t) for t in texts), strict=True)]
            assert sent == fc._firing(actor.units, texts)
        # planted: the source ignores the switch and grows other units than the arm's
        for source in ("column.random.v1", "column.v1"):
            monkeypatch.setitem(fc.RANDOM_SOURCE, arm_id, source)
            with pytest.raises(G9ArmRefused, match=f"^G9_{arm_id}_NOT_ITS_SOURCE"):
                check(brain, PID, kw)
        monkeypatch.undo()
        # planted: A0's own units pass for the arm's
        monkeypatch.setattr(fc, "SOURCE", fc.RANDOM_SOURCE[arm_id])
        with pytest.raises(G9ArmRefused, match=f"^G9_{arm_id}_SAME_AS_A0"):
            check(brain, PID, kw)


def test_a_drive_that_is_not_matched_refuses(monkeypatch):
    """A6's units under A2's check: as many inputs, another drive."""
    with home.throwaway_home(), _owner() as brain:
        G9Arm("A6", pose=pose_for(PID, SEED, 1), sleep_ticks=S).teach(brain, PID)
        kw = G9Arm("A6", pose=pose_for(PID, SEED, 1), sleep_ticks=S)._pose(brain, tp.PROBLEMS[PID])
        monkeypatch.setitem(fc.RANDOM_SOURCE, "A2", "column.random.v2")
        with pytest.raises(G9ArmRefused, match="^G9_A2_NORM"):
            fc.source_check("A2")(brain, PID, kw)
        monkeypatch.setattr(fc, "SOURCE", "column.random.v1")
        with pytest.raises(G9ArmRefused, match="^G9_A6_BUDGET"):
            fc.source_check("A6")(brain, PID, kw)


def test_the_twins_checks_hold_on_planted_readers():
    assert all(fc.planted_checks().values()), fc.planted_checks()


@pytest.mark.parametrize("arm_id", ["A9", "A0-shuf"])
def test_a_twin_that_leaves_a0s_weights_in_place_refuses_and_an_error_puts_them_back(arm_id):
    def same(actor, pid, lines):
        return [list(n.w) for n in actor.reader.learner.neurons], {}

    brain = fc.planted_brain()
    neurons = brain._g9_actors[PID].reader.learner.neurons
    before = copy.deepcopy([n.w for n in neurons])
    name = "G9_A9_NOT_SEEDED" if arm_id == "A9" else "G9_A0-shuf_NOT_A_SHUFFLE"
    with pytest.raises(G9ArmRefused, match=f"^{name}"):
        with fc.twin(arm_id, same)(brain):
            pass
    assert [n.w for n in neurons] == before
    with pytest.raises(RuntimeError, match="planted"):
        with fc.CONTROLS[arm_id].read(brain):
            raise RuntimeError("planted")
    assert [n.w for n in neurons] == before


def test_a_shuffle_that_moves_a_line_no_taught_text_uses_refuses():
    def everywhere(actor, pid, lines):
        return fc._shuffled(actor, pid, list(range(actor.reader.learner.n_in)))

    brain = fc.planted_brain()
    with pytest.raises(G9ArmRefused, match="^G9_A0-shuf_NOT_A_SHUFFLE"):
        with fc.twin("A0-shuf", everywhere)(brain):
            pass


def test_a_read_is_scored_among_the_taught_labels_and_a_guess_counts_as_one():
    names, right = ["SAFETY", "GOAL", "GREET"], ["GREET", "GREET", "GOAL", "GOAL"]
    assert names[0] not in tp.LABELS
    drives = [[9.0, 1.0, 2.0], [9.0, 2.0, 1.0], [9.0, 1.0, 1.0], [9.0, -2.0, -1.0]]
    assert rr.among_taught(tp.PROBLEMS[PID], SEED, names, drives, right) == {
        "taught_labels": ["GOAL", "GREET"],
        "taught_right": 1,  # then one wrong, a tie and a silent read
        "taught_guesses": 2,
        "taught_score": 2.0,
    }


def test_a_twin_is_refused_as_a_taught_arm_and_on_any_arm_but_a0():
    with home.throwaway_home(), _owner() as brain:
        for arm_id in ("A9", "A0-shuf"):
            arm = G9Arm(arm_id, pose=pose_for(PID, SEED, 1), sleep_ticks=S)
            with pytest.raises(G9ArmRefused, match=f"^G9_{arm_id}_READ_ONLY"):
                arm.teach(brain, PID)
    for arm_id, twins in (("A6", ("A9",)), ("A0", ("A99",))):
        arm = G9Arm(arm_id, pose=None, sleep_ticks=S)
        with pytest.raises(rr.G9RunRefused, match="^G9_TWIN_OF_A0"):
            rr.run_row((PID,), arm, seed=SEED, twins=twins)


@pytest.mark.pool  # spawns a brain child python
def test_the_twins_are_read_from_a0s_saved_brain_in_the_fresh_process():
    grown = []

    def units(brain, pid):
        grown[:] = [(u.w_in, u.threshold, u.window, u.out) for u in brain._g9_actors[pid].units]

    arm = G9Arm("A0", pose=pose_for(PID, SEED, 1), sleep_ticks=S, after_attempt=units)
    row = rr.run_row((PID,), arm, seed=SEED, twins=("A9", "A0-shuf", "A6"))
    assert row["void"] is None, row["void"]
    # after the last lesson the units are as they were drawn: only the reader is trained
    drawn = [u for batch, _ in _batches("column.v1") for u in batch]
    assert [g[:3] for g in grown] == [(u.w_in, u.threshold, u.window) for u in drawn]
    assert not any(any(g[3]) for g in grown)
    (intact,), twins = row["reads"], row["twin_reads"]
    assert twins["A6"] == {"refused": "G9RunRefused: G9_NOT_A_TWIN: A6 has no read switch"}
    did = {a: twins[a]["control"][PID] for a in ("A9", "A0-shuf")}
    assert did["A9"]["twin"] == did["A9"]["seeded"] == did["A0-shuf"]["seeded"]
    assert did["A9"]["trained"] == did["A0-shuf"]["trained"]  # A9's read put A0's weights back
    assert len({did["A9"]["twin"], did["A9"]["trained"], did["A0-shuf"]["twin"]}) == 3
    assert did["A0-shuf"]["stream"] == f"g9:a0-shuf:{SEED}:{PID}"
    for a in ("A9", "A0-shuf"):
        assert 0 < did[a]["active_lines"] <= did[a]["lines"]
        (read,) = twins[a]["reads"]
        assert (read["split"], read["n"]) == (intact["split"], intact["n"])
        assert read["answers"] != intact["answers"]
        assert set(read["taught_labels"]) == set(tp.LABELS)
        assert read["right"] <= read["taught_score"] < read["n"]
    assert intact["taught_score"] >= intact["right"]
    json.dumps(row)


@pytest.mark.pool  # spawns a brain child python
def test_a_random_arm_is_read_in_a_fresh_process_and_a_row_without_twins_is_unchanged():
    arm = G9Arm("A6", pose=pose_for(PID, SEED, 1), sleep_ticks=S)
    row = rr.run_row((PID,), arm, seed=SEED)
    assert row["void"] is None and row["arm"] == "A6" and "twin_reads" not in row
    assert row["silenced_reads"][0]["silenced"] == 135
