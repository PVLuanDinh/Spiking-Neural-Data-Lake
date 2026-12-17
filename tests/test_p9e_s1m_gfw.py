"""P9e design r1: the S1-M teacher (label_margin_v1's step off the posed actor; reds M-R1..3) and
GF-W's `widen_lines` (reds W-R1, W-R3, W-R4 and the replay ring), on constructed fixtures."""

import copy
import random

import pytest

from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, widen_lines
from snn_data_lake.readout.posed_problem import MarginTeacher, margin_counted, reader_d1

LABELS, N_IN = ["a", "b", "c"], 16


def _learner(seed=3):
    return SpikingInteractionLearner(LABELS, N_IN, seed=seed)


def _items(seed, n=6):
    rng = random.Random(seed)
    return [([rng.random() for _ in range(N_IN)], LABELS[i % 3]) for i in range(n)]


def _weights(lr):
    return [list(n.w) for n in lr.neurons]


def _drives(lr, x):
    code = lr.encode(x)
    return [lr._drive(n, code) for n in lr.neurons]


def test_m_r2_a_thin_right_answer_deposits_and_a_clear_one_does_not():
    lr = _learner()
    x, _ = _items(1)[0]
    d = _drives(lr, x)
    top = max(range(3), key=lambda k: d[k])
    lead = d[top] - max(v for k, v in enumerate(d) if k != top)
    t = MarginTeacher(lr, cap=10)
    assert lead < t.m_r  # a fresh reader: right, but thin
    before = _weights(lr)
    assert t.teach_one(x, LABELS[top]) == LABELS[top] and _weights(lr) != before
    clear = _learner()
    t2 = MarginTeacher(clear, cap=10)
    t2.m_r = lead  # same answer, now counted right by the margin
    before = _weights(clear)
    t2.teach_one(x, LABELS[top])
    assert _weights(clear) == before


def test_m_r1_one_margin_body_and_the_reader_d1_floor():
    lr = _learner()
    x, _ = _items(2)[0]
    d = _drives(lr, x)
    top = max(range(3), key=lambda k: d[k])
    lead = d[top] - max(v for k, v in enumerate(d) if k != top)
    assert margin_counted(lr, x, top, lead) == top
    assert margin_counted(lr, x, top, lead + 1e-9) == -1
    assert MarginTeacher(lr, cap=1).m_r == reader_d1(lr)


def test_m_r1_a_the_teacher_step_is_the_posed_label_margin_body():
    """M-R1 (a), structural part: the teacher calls PosedActor._reader_label_1a itself (one arm-1a
    gate in the file), and equals that body called by hand on a copy (byte-identical weights and
    ring). OWED: the end-to-end compare against a bound label_margin_v1 PosedActor."""
    import inspect
    import re
    from types import SimpleNamespace

    a, b = _learner(), _learner()
    t = MarginTeacher(a, cap=50)
    actor = SimpleNamespace(
        _teach_pass=None,
        factory={"reader_teach": pp.READER_TEACH_RULE, "m_r": t.m_r},
        reader=SimpleNamespace(learner=b),
    )
    for x, y in _items(8, n=12):
        t.teach_one(x, y)
        value = {"neuron_mask": [True] * 3, "turns": [[None]]}
        pp.PosedActor._reader_label_1a(actor, value, None, x, b.respond(x), y)
    assert _weights(a) == _weights(b) and len(a._replay) == len(b._replay) > 0
    assert "PosedActor._reader_label_1a(" in inspect.getsource(MarginTeacher.teach_one)
    assert len(re.findall(r'out_arm_d\(\s*"1a"', inspect.getsource(pp))) == 1


def test_band_is_canonical_or_none():
    lr = _learner()
    MarginTeacher(lr, cap=1, band=True)
    assert lr._g9_reader_band == pp.canonical_out_w_max(3, lr.seed)
    with pytest.raises(Exception, match="band is True"):
        MarginTeacher(_learner(), cap=1, band=0.5)


def test_m_r3_the_cap_counts_events_over_both_tasks_and_cuts_at_the_planted_cap():
    task_a, task_b = _items(10), _items(11)
    items = len(task_a)

    def run(cap):
        t = MarginTeacher(_learner(), cap=cap)
        for _ in range(60):
            for x, y in task_a:
                t.teach_one(x, y)
        cut_a = t.cut
        for _ in range(60):
            for x, y in task_b:
                t.teach_one(x, y)
        return cut_a, t.cut

    assert run(59 * items) == (True, True)  # cuts A60
    assert run(119 * items) == (False, True)  # cuts B60
    assert run(120 * items) == (False, False)


def test_wrong_answer_runs_the_label_step_under_a_full_mask_and_restores_the_mask():
    lr = _learner()
    lr._g9_neuron_mask = None
    x, _ = _items(3)[0]
    wrong = next(y for y in LABELS if y != lr.respond(x))
    before = _weights(lr)
    MarginTeacher(lr, cap=5).teach_one(x, wrong)
    assert _weights(lr) != before and lr._g9_neuron_mask is None


def test_the_step_runs_under_an_all_true_mask_over_a_planted_closed_mask():
    lr = _learner()
    lr._g9_neuron_mask = planted = [False] * 3
    x, _ = _items(3)[0]
    wrong = next(y for y in LABELS if y != lr.respond(x))
    before = _weights(lr)
    MarginTeacher(lr, cap=5).teach_one(x, wrong)
    assert _weights(lr) != before and lr._g9_neuron_mask == planted


def test_w_r1_old_drives_unchanged_on_padded_percepts_and_w_r4_d1_unchanged():
    lr = _learner()
    for x, y in _items(4):
        lr.interact(x, y)
    xs = [x for x, _ in _items(5)]
    d_before = [_drives(lr, x) for x in xs]
    d1 = reader_d1(lr)
    assert widen_lines(lr, 5) == N_IN + 5
    assert [_drives(lr, x + [0.0] * 5) for x in xs] == d_before
    assert reader_d1(lr) == d1
    assert all(len(n.w) == len(n.e) == len(n.t_pre) == n.n == N_IN + 5 for n in lr.neurons)
    assert all(n.w[-5:] == [0.0] * 5 for n in lr.neurons)


def test_widened_ring_and_last_deposit_are_padded_and_learning_continues():
    lr = _learner()
    for x, y in _items(6):
        lr.interact(x, y)
    widen_lines(lr, 3)
    assert all(len(x) == N_IN + 3 for x, _, _ in lr._replay)
    assert len(lr._last[1]) == len(lr._last[2]) == N_IN + 3
    x = [0.5] * (N_IN + 3)
    lr.interact(x, "a")
    assert lr.respond(x) in LABELS
    assert lr.replay(k=4) == 4  # a pre-widen item replays its padded percept


def test_widen_refuses_a_ring_with_a_feature_below_the_pad():
    lr = _learner()
    x = [random.Random(9).uniform(-1.0, 1.0) for _ in range(N_IN)]
    lr.interact(x, "a")
    with pytest.raises(ValueError, match="below the 0.0 pad"):
        widen_lines(lr, 3)


def test_w_r3_another_reader_is_byte_identical_after_one_widens():
    a, b = _learner(7), _learner(7)
    snap = copy.deepcopy(b.__dict__)
    widen_lines(a, 4)
    assert b.__dict__.keys() == snap.keys() and _weights(b) == [n.w for n in snap["neurons"]]
    assert b.n_in == N_IN


@pytest.mark.parametrize(
    "setup, match",
    [
        (lambda lr: setattr(lr, "stack", object()), "stack or naca"),
        (lambda lr: setattr(lr, "delta_sink", print), "synapse-delta"),
        (lambda lr: setattr(lr, "_g9_carriers", {"p": 1}), "never the chat learner"),
    ],
)
def test_widen_refuses_state_it_does_not_extend(setup, match):
    lr = _learner()
    setup(lr)
    with pytest.raises(ValueError, match=match):
        widen_lines(lr, 2)
    with pytest.raises(ValueError, match="positive int"):
        widen_lines(_learner(), 0)


def test_w_r2_a_saved_carrier_survives_widen_and_a_widened_carrier_reloads():
    """W-R2: a carrier saved at width n, then the learner widened, then the old carrier loaded:
    width n and every drive back; and a carrier saved after widening loads into a fresh learner
    with every drive on padded percepts equal to the pre-widen drives."""
    lr = _learner()
    for x, y in _items(4):
        lr.interact(x, y)
    xs = [x for x, _ in _items(5)]
    d0 = [_drives(lr, x) for x in xs]
    saved = lr.state_dict()  # not copied: the save must not alias live per-line state
    snap = copy.deepcopy(saved)
    widen_lines(lr, 3)
    assert saved == snap  # widening moved nothing inside the saved carrier
    wide = lr.state_dict()
    lr.load_state_dict(saved)
    assert lr.n_in == N_IN and [_drives(lr, x) for x in xs] == d0
    assert all(len(n.w) == len(n.e) == len(n.t_pre) == n.n == N_IN for n in lr.neurons)
    fresh = _learner()
    fresh.load_state_dict(wide)
    assert fresh.n_in == N_IN + 3 and [_drives(fresh, x + [0.0] * 3) for x in xs] == d0


@pytest.mark.parametrize("banded", [False, True], ids=["unbanded", "banded_b6"])
def test_m_r1_a_end_to_end_the_teacher_equals_a_bound_label_margin_v1_posed_reader(
    monkeypatch, banded
):
    """M-R1 (a) end to end: a label_margin_v1 PosedActor taught two epochs of ii.twin through the
    brain, and a MarginTeacher on a copy of its reader taken at bind, fed the same (features,
    label) events in order: the same pre-teach answers and byte-identical final weights. Measured
    2026-12-15: this fixture's right answers are thin (lead / m_r 0.26-0.85), so the margin step
    runs; a teacher m_r at 0.5x fails this red, a closed mask on one neuron fails it too.
    B6 (banded_b6): the incumbent bind's form, reader_band ratchet_v1 at the canonical w_max (the
    live home requires it, Brain READER_BAND_LIVE), against MarginTeacher(band=S1M_BAND): the
    band values are equal and the weights stay byte-identical under the band."""
    from test_posed_reader_band import _bind_banded
    from test_posed_reader_rule import _bind_marked, _epoch
    from test_r2_replay_hydration import _private_brain

    seen, real = [], pp.PosedActor._reader_label_1a

    def spy(self, value, event_id, features, answer, label):
        if self._teach_pass != "warm" and self is actor[0]:
            seen.append((list(features), answer, label))
        return real(self, value, event_id, features, answer, label)

    actor = [None]
    monkeypatch.setattr(pp.PosedActor, "_reader_label_1a", spy)
    with _private_brain() as (brain, _):
        _, _, a = (_bind_banded if banded else _bind_marked)(brain)
        actor[0], lr = a, a.reader.learner
        twin = SpikingInteractionLearner(list(lr.responses), lr.n_in, seed=lr.seed)
        twin.load_state_dict(lr.state_dict())
        twin._g9_reader_band = None  # the teacher alone decides the twin's band
        assert _weights(twin) == _weights(lr)
        born = _weights(lr)
        for _ in range(2):
            _epoch(brain, a, "ii.twin")
        t = MarginTeacher(twin, cap=10**6, band=pp.S1M_BAND if banded else False)
        assert t.m_r == a.factory["m_r"] and seen
        if banded:
            assert pp.S1M_BAND is True and a.factory["reader_band"]["w_max"] == twin._g9_reader_band
            assert lr._g9_reader_band == twin._g9_reader_band
        else:
            assert "reader_band" not in a.factory and twin._g9_reader_band is None
        answers = [t.teach_one(x, y) for x, _ans, y in seen]
        assert answers == [ans for _x, ans, _y in seen]
        assert _weights(twin) == _weights(lr) != born
