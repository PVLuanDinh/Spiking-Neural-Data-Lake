"""POSED-READER BAND row reds (design g10-posed-reader-band-DESIGN-1207.md r0 sec 5 + r1 sec 8; A+B
confirmed for stage A 2026-12-07 11:04Z). Written before the build. A marked posed reader (factory
`reader_band` {"form": "ratchet_v1", "w_max": <the canonical accessor's value>}) ratchet-clips every
synapse at max(w_max, |w before the deposit|), at the end of `_deposit`; unmarked readers and the
chat learner are byte-identical to the build before."""

import random
import re
import subprocess
import sys
import types
from pathlib import Path

import pytest
from test_posed_reader_rule import _bind_marked, _epoch, _w
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused

ROOT = Path(__file__).resolve().parents[1]
#: the last build before this row (r1 design commit)
BEFORE = "26540991"
FORM = "ratchet_v1"


def _band_value(seed=0):
    return posed_problem.canonical_out_w_max(9, seed)


def _bind_banded(brain, *, w_max=None, problem_id="ii.twin", teach_cap=None, **kw):
    """`_bind_marked`'s bind (label_margin_v1) with the band marker added to its factory."""
    from test_posed_reader_rule import D1, RULE, _bind

    real = brain.bind_part_d_reader

    def banded(f):
        wm = _band_value(f["seed"]) if w_max is None else w_max
        extra = {"reader_teach": RULE, "m_r": D1, "reader_band": {"form": FORM, "w_max": wm}}
        registered = posed_problem.teach_cap_for(f["problem_id"], f["seed"])  # PR 57 item 3
        extra["teach_cap"] = registered if teach_cap is None else teach_cap
        return real({**f, **extra})

    brain.bind_part_d_reader = banded
    try:
        return _bind(brain, problem_id=problem_id, origin="constructed", **kw)
    finally:
        del brain.bind_part_d_reader


def _older_il():
    src = subprocess.run(
        [
            "git",
            "show",
            f"{BEFORE}:src/snn_data_lake/readout/interaction_learning.py",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    mod = types.ModuleType("_older_interaction_learning")
    mod.__dict__["__package__"] = "snn_data_lake.readout"
    sys.modules["_older_interaction_learning"] = mod
    exec(compile(src, "interaction_learning.py@" + BEFORE, "exec"), mod.__dict__)
    return mod


def _sequence(learner, n=40, seed=3):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        code = learner.encode([rng.random() for _ in range(learner.n_in)])
        out.append((rng.randrange(len(learner.neurons)), code, rng.choice([1.0, -1.0, 0.37])))
    return out


def _new(labels=("A", "B", "C"), n_in=64):
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    return SpikingInteractionLearner(list(labels), n_in, seed=0)


# ---- 1. band None: byte-identical to the build before ------------------------------------------


def test_1_band_none_deposits_are_byte_identical_to_the_build_before():
    old_cls = _older_il().SpikingInteractionLearner
    new, old = _new(), old_cls(["A", "B", "C"], 64, seed=0)
    for li, code, d in _sequence(new):
        a, b = new._deposit(li, code, d), old._deposit(li, code, d)
        assert a == b
    assert [n.w for n in new.neurons] == [n.w for n in old.neurons]


# ---- 2 / 4 / 5 / 13. band set: the ratchet, applied deltas, clipped count ----------------------


def test_2_band_set_every_synapse_stays_under_max_band_and_its_prior():
    learner = _new()
    learner._g9_reader_band = 0.05
    learner.neurons[1].w[0] = 0.3  # an over-band start on one synapse
    for li, code, d in _sequence(learner, n=80):
        prior = [list(n.w) for n in learner.neurons]
        learner._deposit(li, code, d)
        for n, p in zip(learner.neurons, prior, strict=True):
            assert all(abs(x) <= max(0.05, abs(q)) for x, q in zip(n.w, p, strict=True))


def test_3_a_deposit_inside_the_band_is_bit_equal_to_the_unclipped_one():
    old_cls = _older_il().SpikingInteractionLearner
    new, old = _new(), old_cls(["A", "B", "C"], 64, seed=0)
    new._g9_reader_band = 1e6  # never reached
    for li, code, d in _sequence(new):
        new._deposit(li, code, d)
        old._deposit(li, code, d)
    assert [n.w for n in new.neurons] == [n.w for n in old.neurons]


def test_4_an_over_band_synapse_never_grows():
    learner = _new()
    learner._g9_reader_band = 0.01
    n = learner.neurons[0]
    n.w = [0.5] * learner.n_in
    code = list(range(learner.n_in))
    for _ in range(20):
        before = list(n.w)
        learner._deposit(0, code, +1.0)
        assert all(abs(x) <= abs(b) for x, b in zip(n.w, before, strict=True))


def test_5_13_returned_deltas_and_last_are_the_applied_change_and_clips_are_counted():
    learner = _new()
    learner._g9_reader_band = 0.02
    seen = 0
    for li, code, d in _sequence(learner, n=60):
        before = list(learner.neurons[li].w)
        deltas = learner._deposit(li, code, d)
        applied = [x - b for x, b in zip(learner.neurons[li].w, before, strict=True)]
        assert deltas == applied and learner._last[2] == applied
        seen = learner._g9_reader_clipped
    assert seen > 0  # the band was reached and counted (session only)
    assert "_g9_reader_clipped" not in learner.state_dict()


# ---- 6 / 12. replay byte-equal; older build refuses the marker ---------------------------------


def _small_band(monkeypatch, value=0.5):
    """PLANTED accessor (disclosed): the canonical w_max is 4.0, which this fixture's readers reach
    only after ~150 epochs; the band reds plant the ACCESSOR (bind, check and replay all read it)
    at a value the fixture reaches in a few epochs. Fixture fact (measured before planting):
    ii.twin's unbanded max |w| is 0.372 at bind, 0.579 after 5 epochs, 1.374 after 20; ii.xor's
    reader stops moving after epoch 1 on this fixture (max |w| stays 0.372), so it cannot cross."""
    monkeypatch.setattr(posed_problem, "canonical_out_w_max", lambda n, seed: value)


def test_6_12_a_replayed_clipped_teach_is_byte_equal_to_live(monkeypatch):
    import gc

    from test_r2_replay_hydration import _close_for_restart

    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _small_band(monkeypatch)
        _, _, a = _bind_banded(brain, problem_id="ii.twin")
        assert brain._flush_interaction_learner()  # checkpoint BEFORE the teaching
        for _ in range(20):
            _epoch(brain, a, "ii.twin")
        assert a.reader.learner._g9_reader_clipped > 0, "this fixture must reach the band"
        want = _w(a)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None
            assert _w(again._g9_actors["ii.twin"]) == want
        finally:
            again.close()
            del again
            gc.collect()


def test_6_an_older_build_refuses_the_band_marker_by_the_factory_field_set():
    from test_posed_reader_rule import _older

    with _private_brain() as (brain, _):
        _, _, a = _bind_banded(brain)
        value = {"op": "bind", "problem_id": "ii.twin", "factory": a.factory}
        assert posed_problem.posed_source(value)
        old = _older(BEFORE, "src/snn_data_lake/readout/posed_problem.py")
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source(value)


# ---- 7 / 8. the band value is the one accessor's ------------------------------------------------


def test_7_a_bind_whose_w_max_differs_from_the_accessor_is_refused():
    with _private_brain() as (brain, _):
        with pytest.raises(PosedRefused, match="reader_band"):
            _bind_banded(brain, w_max=_band_value() + 1.0)


def test_8_the_band_is_the_canonical_accessors_w_max_that_branch_k_borrows():
    with _private_brain() as (brain, _):
        _, _, a = _bind_banded(brain)
        assert a.reader.learner._g9_reader_band == _band_value(a.factory["seed"]) == 4.0


def test_8b_an_unmarked_reader_carries_no_band():
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        assert a.reader.learner._g9_reader_band is None


# ---- 9. the restore path keeps the band -------------------------------------------------------


def test_9_a_restored_marked_reader_keeps_its_band():
    with _private_brain() as (brain, _):
        _, _, a = _bind_banded(brain)
        saved = a.reader.state_dict()
        a.reader.load_state_dict(saved)  # installs a staged learner (the restore path)
        assert a.reader.learner._g9_reader_band == _band_value(a.factory["seed"])


# ---- 10. a growing reader stays bounded ------------------------------------------------------


def test_10_a_growing_reader_stays_bounded_where_unbanded_crosses_the_band(monkeypatch):
    """Fixture is ii.twin, not xor: xor's reader does not grow on this fixture (see _small_band)."""
    _small_band(monkeypatch)

    def run(banded):
        with _private_brain() as (brain, _):
            bind = _bind_banded if banded else _bind_marked
            _, _, a = bind(brain, problem_id="ii.twin")
            start = max(abs(x) for n in a.reader.learner.neurons for x in n.w)
            assert start <= 0.5
            for _ in range(20):
                _epoch(brain, a, "ii.twin")
            return max(abs(x) for n in a.reader.learner.neurons for x in n.w)

    assert run(False) > 0.5  # control: unbanded crosses the (planted) band on this fixture
    assert run(True) <= 0.5


# ---- 11. static: every writer of a reader neuron's weights is listed --------------------------


WRITERS = {
    # (file, enclosing function): how a reader neuron's `w` is written
    ("r_stdp.py", "reward"),  # w += lr d e, inside _deposit
    ("interaction_learning.py", "_deposit"),  # NACA, stack, the band (end of the deposit)
    ("r_stdp.py", "__init__"),  # construction, not learning
}


def test_11_static_every_writer_of_a_reader_neurons_weights_is_listed():
    found = set()
    for rel in ("plasticity/r_stdp.py", "readout/interaction_learning.py"):
        path = ROOT / "src" / "snn_data_lake" / rel
        func = None
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*def (\w+)\(", line)
            if m:
                func = m.group(1)
            if re.search(r"\b(?:n|self|neuron)\.w(?:\[[^\]]*\])?\s*(?:[+\-*]?=)(?!=)", line):
                found.add((path.name, func))
    assert found == WRITERS


# ---- 14. live: a marked label_margin_v1 bind on the live home needs the band ------------------


def test_14_live_home_refuses_a_rule_bind_without_the_band(monkeypatch):
    from snn_data_lake.engine.brain import Brain

    with _private_brain() as (brain, _):
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="READER_BAND_LIVE"):
            _bind_marked(brain)


def test_14b_live_home_takes_a_banded_rule_bind(monkeypatch):
    """Dated change at the PR 57 merge (item 3, A+B 11:01Z): the rule lands DORMANT, so the live
    home refuses even a banded rule bind (READER_RULE_DORMANT, after READER_BAND_LIVE passes); the
    banded bind is taken off the live home. Lifting the dormancy is Luan's first live use."""
    from snn_data_lake.engine.brain import Brain

    with _private_brain() as (brain, _):
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="READER_RULE_DORMANT"):
            _bind_banded(brain)
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: False)
        _, _, a = _bind_banded(brain)
        assert a.factory["reader_band"]["form"] == FORM
