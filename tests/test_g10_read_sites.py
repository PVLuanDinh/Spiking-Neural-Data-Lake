"""G10 prereg 2b: the brain's harness settings field and its one read site (the readout rate)."""

import inspect
import re
from pathlib import Path

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import g10_arms as ga
from snn_data_lake.instruments import g10_engine_binder as gb
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate.home import LiveHomeRefused

SEED, RATE = 9900, gb.RATE
SRC = Path(gb.__file__).resolve().parents[1]


@pytest.fixture
def home(monkeypatch):
    from snn_data_lake.substrate import home as H

    for k, v in ga.FIXTURE_RANGES.items():
        monkeypatch.setitem(sb._SETTINGS, k, v)
    with H.throwaway_home() as d:
        monkeypatch.setenv("NORD_HOME", d)
        yield Path(d)


def _row(home, before, after, g):
    row = {"kind": "setting", "target": RATE, "value": after}
    sb.record_setting(row, before, g, "t", str(home / gb.SETTINGS_FILE))


def _taught(brain):
    reader = tp.Reader(brain.brain._ixn)
    (epoch,) = tp.PROBLEMS["ii.twin"].teach_epochs(SEED, 1)
    for episode in epoch:
        reader.teach(episode, episode[-1].label)
    return eg.learner_digest(brain.brain._ixn)


def test_red_no_source_is_the_same_brain_and_an_empty_source_changes_nothing(home):
    b = make_brain(seed=SEED, persist=False)
    assert b._harness_settings is None and "harness_settings" not in b.state()
    assert b.brain._ixn.lr == gb.CONSTRUCTOR_RATE  # the initial row's `before` is read, not retyped
    plain = _taught(b)
    b.close()
    b = make_brain(seed=SEED, persist=False)
    assert b.adopt_harness_settings({}, set()) is None  # no rate named: the site is not reached
    assert _taught(b) == plain and b.state()["harness_settings"] == {}
    b.close()
    b = make_brain(seed=SEED, persist=False)
    b.adopt_harness_settings({RATE: 0.2}, {gb.CONSTRUCTOR_RATE})
    assert _taught(b) != plain  # the site is live: a different rate teaches differently
    b.close()


def test_first_boot_then_a_boot_after_a_kept_change_and_the_reds(home, monkeypatch):
    _row(home, gb.CONSTRUCTOR_RATE, 0.1, -1)
    b = make_brain(seed=SEED, persist=True)
    assert gb.apply_recorded(b, {gb.FROM_RECORD: True, RATE: 0.1}) == gb.CONSTRUCTOR_RATE
    ixn = b.brain._ixn
    assert {ixn.lr} | {n.lr for n in ixn.neurons} == {0.1} and ixn._syn_delta is None
    assert b.state()["harness_settings"] == {RATE: 0.1}
    with pytest.raises(RuntimeError, match="once per boot"):
        b.adopt_harness_settings({}, set())
    b.tick()
    b.close()

    _row(
        home, 0.1, 0.2, 0
    )  # a kept change: the saved rate is now the fold BEFORE the latest decision
    b = make_brain(seed=SEED, persist=True)
    assert b._harness_settings is None  # never saved
    with pytest.raises(gb.BinderRefused, match="differ from the home's own record"):
        gb.apply_recorded(b, {gb.FROM_RECORD: True, RATE: 0.1})
    assert gb.apply_recorded(b, {gb.FROM_RECORD: True, RATE: 0.2}) == 0.1
    assert {b.brain._ixn.lr} | {n.lr for n in b.brain._ixn.neurons} == {0.2}
    b.tick()
    b.close()

    b = make_brain(seed=SEED, persist=True)  # red: a planted saved rate the record never held
    b.brain._ixn.lr = 0.3
    for n in b.brain._ixn.neurons:
        n.lr = 0.3
    with pytest.raises(RuntimeError, match="not one the settings record allows"):
        gb.apply_recorded(b, {gb.FROM_RECORD: True, RATE: 0.2})
    assert (
        gb.apply_recorded(b, {RATE: 0.3}) == 0.3
    )  # by argument (a fork): its own value is allowed
    b.close()

    b = make_brain(seed=SEED, persist=True)  # red: one neuron out of step with the learner
    b.brain._ixn.neurons[0].lr = 0.3
    with pytest.raises(RuntimeError, match="not one the settings record allows"):
        gb.apply_recorded(b, {gb.FROM_RECORD: True, RATE: 0.2})
    b.close()

    b = make_brain(seed=SEED, persist=True)  # red: the guard reads the home opened at BOOT
    assert b._boot_home == str(home)
    monkeypatch.setenv("NORD_HOME", str(home / "elsewhere"))  # today's environment is not consulted
    opened, b._boot_home = b._boot_home, ""
    with pytest.raises(LiveHomeRefused):
        b.adopt_harness_settings({}, set())
    b._boot_home = opened
    monkeypatch.setenv("NORD_HOME", str(home))
    b.close()


def test_red_static_nothing_else_writes_the_field_or_a_label_neurons_rate():
    """The field is assigned in two places (constructor, adopter). A rate is assigned outside a
    constructor only by the adopter and by three files that each own what they write."""
    field, rates = [], []
    for path in sorted(SRC.rglob("*.py")):
        rel = path.relative_to(SRC).as_posix()
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            code = line.split("#")[0]
            if re.search(r"_harness_settings\s*=[^=]", code):
                field.append(rel)
            if re.search(r"\b(?!self\b)\w+(\.\w+)*\.lr\s*=[^=]", code):
                rates.append(f"{rel}:{n}")
    assert field == ["engine/brain.py", "engine/brain.py"]
    owners = {r.rsplit(":", 1)[0] for r in rates}
    assert owners == {
        "engine/brain.py",  # adopt_harness_settings: the learner and its label neurons
        "instruments/g10_arms.py",  # the SELECTOR's own rate (a chooser value), not a neuron's
        "plasticity/eligibility_algebra.py",  # a self-check case on its own fresh neuron
        "plasticity/meta_plasticity.py",  # its own private unit's neuron, never the learner's
        # G3 N37.0 (g3-n37-reader-rate-path-DESIGN-1215.md r1 F5, 2026-12-15; adopted by G10's
        # dated line N38.5): the posed reader's bound rate, at bind only, in ONE helper
        # (set_reader_rate; callers __init__ and bound_m_r's throwaway learner)
        "readout/posed_problem.py",
    }, rates
    from snn_data_lake.readout import posed_problem

    lines, start = inspect.getsourcelines(posed_problem.set_reader_rate)
    inside = range(start, start + len(lines))
    posed = [int(r.rsplit(":", 1)[1]) for r in rates if r.startswith("readout/posed_problem.py:")]
    assert posed and all(n in inside for n in posed), posed
