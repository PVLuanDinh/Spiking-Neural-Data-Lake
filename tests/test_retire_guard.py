"""The retire guard (C+D 2026-12-05 20:56Z rule Q, chat leg 21:00Z): a posed retire goes through
Brain.retire_posed_unit's ONE transaction. Two posed actors on one private brain (ii.xor, ii.twin),
born fixture units; nothing here is a measurement."""

import hashlib
import json

import pytest
from test_g9_posed_actor import _bind, _teach
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout.posed_problem import (
    RETIRE_RECOVERY,
    RETIRE_UNTRIALED,
    PosedRefused,
    actor_context,
    posed_source,
    sync_actor_context,
)


def _sources():
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    return [e["source"] for e in rows if e["kind"] == "posed_problem"]


def _no_receipt(value):
    if isinstance(value, dict):
        return {k: _no_receipt(v) for k, v in value.items() if k != "source_receipt"}
    if isinstance(value, (list, tuple)):
        return [_no_receipt(v) for v in value]
    return value


def _digest(actor):
    return hashlib.sha256(
        json.dumps(_no_receipt(actor.state_dict()), sort_keys=True, default=repr).encode()
    ).hexdigest()


def _held(problem_id):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[problem_id].teach_epochs(0, 1)

    def read(actor):
        return tuple(
            actor.read_held([[t.text, t.role, None] for t in ep]) == ep[-1].label for ep in epoch
        )

    return read


def _two_actors(brain):
    from snn_data_lake.growth.growth_loop import Ledger

    ledger, _, xor = _bind(brain, n=3)
    _teach(brain, xor)
    # the shared fixture's bind hands the factory EVERY birth row in the lake; a second problem's
    # factory takes only its own (the actor refuses another problem's rows), so filter here
    real = Ledger.birth_records
    Ledger.birth_records = lambda self: {
        k: r for k, r in real(self).items() if r["problem_id"] == "ii.twin"
    }
    try:
        _, _, twin = _bind(brain, n=2, problem_id="ii.twin", first=10)
    finally:
        Ledger.birth_records = real
    return ledger, xor, twin  # ii.twin was operated last: it is the published context


def _named(brain, pid):
    """Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no context to
    unnamed chat any more, so the context these chat-leg reds read is installed by hand, as a named
    chat-side read does (`Brain._g9_actor_context`). Returns the installed context."""
    assert brain.brain._ixn._g9_context is None  # P11b: the door published nothing
    context = brain._g9_actor_context(brain._g9_actors[pid], actor_context)
    brain.brain._ixn._g9_context = context
    return context


def test_a_bare_retire_source_is_refused_before_any_append():
    with _private_brain() as (brain, _):
        _, xor, _ = _two_actors(brain)
        n = len(_sources())
        value = {
            "op": "retire",
            "problem_id": "ii.xor",
            "unit_id": xor.units[0].unit_id,
            "trial": RETIRE_UNTRIALED,
            "chat_leg": {"published": "ii.twin", "out_norm": 0.0, "recovery": RETIRE_RECOVERY},
        }
        with pytest.raises(PosedRefused, match="goes through retire_posed_unit"):
            brain._g9_apply_source(value)
        assert len(_sources()) == n and brain._r2_fault is None


def test_an_unsolved_owner_retires_untrialed_and_no_other_actor_moves():
    with _private_brain() as (brain, _):
        ledger, xor, twin = _two_actors(brain)
        _named(brain, "ii.twin")  # P11b (dated 2026-12-15): the published context, by hand
        assert xor.reader.solved is None
        gone = xor.units[1].unit_id
        kept_out = {u.unit_id: u.out for u in xor.units if u.unit_id != gone}
        twin_digest, twin_held = _digest(twin), _held("ii.twin")(twin)
        n = len(_sources())
        assert brain.retire_posed_unit("ii.xor", gone, ledger=ledger) is None
        after = brain._g9_actors["ii.xor"]
        value = json.loads(_sources()[-1])
        assert len(_sources()) == n + 1 and value["trial"] == RETIRE_UNTRIALED
        assert value["chat_leg"]["published"] == "ii.twin"
        assert value["chat_leg"]["recovery"] == RETIRE_RECOVERY
        assert _sources()[-1] == posed_source(value)
        assert gone not in {u.unit_id for u in after.units}
        # every kept unit's out weights byte-identical
        assert {u.unit_id: u.out for u in after.units} == kept_out
        # the republished context lacks the unit, and the next chat turn's sync passes. P11b
        # (dated 2026-12-15): the retire publishes none; the named read of ii.xor is installed
        context = _named(brain, "ii.xor")
        assert context["problem_id"] == "ii.xor"
        assert gone not in {r["unit_id"] for r in context["units"]}
        sync_actor_context(brain.brain._ixn, brain._g9_actors)
        assert brain._r2_fault is None
        # the other actor's state and held answers are byte-identical
        assert _digest(brain._g9_actors["ii.twin"]) == twin_digest
        assert _held("ii.twin")(brain._g9_actors["ii.twin"]) == twin_held


def test_a_unit_in_the_published_chat_context_is_refused_with_a_row():
    with _private_brain() as (brain, _):
        ledger, _, twin = _two_actors(brain)
        _named(brain, "ii.twin")  # P11b (dated 2026-12-15): the published context, by hand
        uid, n = twin.units[0].unit_id, len(_sources())
        row = brain.retire_posed_unit("ii.twin", uid, ledger=ledger)
        assert row["kind"] == "retire_refused" and row["reason"].startswith("unit in the published")
        assert ledger.events()[-1] == row
        assert len(_sources()) == n and uid in {
            u.unit_id for u in brain._g9_actors["ii.twin"].units
        }


def _solved_xor(brain):
    ledger, xor, twin = _two_actors(brain)
    for _ in range(3):
        _teach(brain, brain._g9_actors["ii.xor"])
    brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
    # publish ii.twin again so ii.xor's units are not in the chat context
    _teach(brain, brain._g9_actors["ii.twin"], _twin_episode())
    return ledger, brain._g9_actors["ii.xor"]


def _twin_episode():
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return next(iter(PROBLEMS["ii.twin"].teach_epochs(0, 1)))[0]


class _Eq:
    """A planted answer: equal (or never equal) to every label."""

    def __init__(self, equal):
        self.equal = equal

    def __eq__(self, other):
        return self.equal

    __hash__ = None


def _plant(monkeypatch, answer):
    """PLANTED held read (disclosed): PosedActor.read_held answers by `answer(actor, k)` for the
    k-th read on that actor; the transaction's own comparison and loss rule run unchanged."""
    from snn_data_lake.readout.posed_problem import PosedActor

    counts = {}

    def fake(self, turns, **kw):
        k = counts.get(id(self), 0)
        counts[id(self)] = k + 1
        return _Eq(answer(self, k))

    monkeypatch.setattr(PosedActor, "read_held", fake)


def _items():
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS["ii.xor"].teach_epochs(0, 1)
    return len(epoch)


def test_a_solved_owner_losing_a_held_item_is_refused_and_keeps_the_unit(monkeypatch):
    with _private_brain() as (brain, _):
        ledger, xor = _solved_xor(brain)
        assert xor.reader.solved is not None
        uid, n = xor.units[0].unit_id, len(_sources())
        _plant(monkeypatch, lambda actor, k: actor is xor or k == 0)  # copy loses items 1..
        row = brain.retire_posed_unit("ii.xor", uid, ledger=ledger)
        assert row["reason"] == "held items lost" and row["items"] == _items()
        assert row["lost"] == list(range(1, _items()))
        assert ledger.events()[-1] == row and len(_sources()) == n
        assert brain._g9_actors["ii.xor"] is xor and uid in {u.unit_id for u in xor.units}


def test_a_solved_owner_whose_held_read_holds_nothing_is_refused_with_a_row(monkeypatch):
    with _private_brain() as (brain, _):
        ledger, xor = _solved_xor(brain)
        uid, n = xor.units[0].unit_id, len(_sources())
        _plant(monkeypatch, lambda actor, k: False)
        row = brain.retire_posed_unit("ii.xor", uid, ledger=ledger)
        assert row["reason"] == "held read holds no item" and ledger.events()[-1] == row
        assert len(_sources()) == n


def test_a_stale_published_context_is_refused_with_a_row():
    with _private_brain() as (brain, _):
        ledger, xor, _ = _two_actors(brain)
        uid = xor.units[0].unit_id
        # P11b (dated 2026-12-15): ii.twin's context installed by hand, then planted stale
        context = dict(_named(brain, "ii.twin"), problem_id="ii.xor")  # PLANTED stale context
        brain.brain._ixn._g9_context = context
        row = brain.retire_posed_unit("ii.xor", uid, ledger=ledger)
        assert row["reason"].startswith("stale published context") and ledger.events()[-1] == row


def test_a_solved_owner_with_zero_loss_retires_judged_and_stays_frozen(monkeypatch):
    with _private_brain() as (brain, _):
        ledger, xor = _solved_xor(brain)
        stamp, uid = xor.reader.solved, xor.units[0].unit_id
        with monkeypatch.context() as m:
            _plant(m, lambda actor, k: True)
            assert brain.retire_posed_unit("ii.xor", uid, ledger=ledger) is None
        value = json.loads(_sources()[-1])
        assert value["trial"] == {"judged": ["ii.xor"], "items": _items(), "lost": 0}
        after = brain._g9_actors["ii.xor"]
        assert after.reader.solved == stamp and uid not in {u.unit_id for u in after.units}
        # the real read runs on the committed actor (no event, no journal row)
        n = len(_sources())
        _held("ii.xor")(after)
        assert len(_sources()) == n and brain._r2_fault is None


def test_the_retire_transaction_takes_no_caller_judge():
    import inspect

    from snn_data_lake.engine.brain import Brain

    params = inspect.signature(Brain.retire_posed_unit).parameters
    assert list(params) == ["self", "problem_id", "unit_id", "ledger"]


def test_no_src_caller_issues_a_retire_yet():
    """P3 census (C, 2026-12-05): retire_posed_unit has no caller under src, so the dated P3 line's
    trigger (the first loop or owner caller that issues a retire) cannot pass silently. The day a
    caller lands, this goes red and the owed fixed-probe chat read comes due."""
    import re
    from pathlib import Path

    import snn_data_lake

    root = Path(snn_data_lake.__file__).parent
    callers = sorted(
        str(p.relative_to(root))
        for p in root.rglob("*.py")
        if re.search(r"\.retire_posed_unit\(", p.read_text(encoding="utf-8"))
    )
    assert callers == [], callers
    # control: the scan sees the definition
    assert "def retire_posed_unit(" in (root / "engine" / "brain.py").read_text(encoding="utf-8")
