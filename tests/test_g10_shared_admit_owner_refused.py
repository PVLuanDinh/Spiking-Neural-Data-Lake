"""Shared-admit row (y) first-use item 1 (design g10-shared-admit-DESIGN-1207.md sec 10.1,
A 08:53Z): a replay of a shared admit row whose OWNER's carrier is refused at a later boot must
never stop the boot. The population change replays as recorded (built from the owner's kept
factory and the row's own segment fields); only the owner's actor-local half is skipped and
counted. When the owner's kept factory cannot rebuild the row, the port enters a NAMED degraded
state (every posed actor refused by name, carriers kept, every later posed row skipped and
counted); the brain still boots.

Boots are driven through `_boot_from` (test_multi_problem_port_2dii): restore a checkpoint's
carrier map after damaging one carrier, then replay every later posed row through
`_g9_replay_event`."""

import json

from test_g10_shared_admit import _live_true, _pop, _unit, _value_and_ticket
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _two
from test_multi_problem_port_2dii import _boot_from, _checkpoint, _damage, _posed_events


def _admitted(brain, monkeypatch):
    """ii.xor solved, ii.twin unsolved; a checkpoint BEFORE ii.twin's shared admit of unit 12."""
    _two(brain)
    carriers, n = _checkpoint(brain)
    with monkeypatch.context() as m:
        _live_true(m)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
    return carriers, n


def test_owner_refused_at_boot_the_other_actors_still_boot_and_the_population_replays(monkeypatch):
    with _port_brain() as (brain, _):
        carriers, n = _admitted(brain, monkeypatch)
        pop = _pop(brain)
        rec = brain.held_output_record("ii.xor")
        actors = _boot_from(brain, carriers, n, _damage("ii.twin"))  # never raises
        brain._g9_actors = actors
        assert set(actors) == {"ii.xor"} and set(brain._g9_refused) == {"ii.twin"}
        assert brain._g9_port_degraded is None
        assert _pop(brain) == pop  # the population change replayed as recorded
        assert actors["ii.xor"].population is brain._g9_population
        assert [u.unit_id for u in actors["ii.xor"].units] == [0, 1, 2, 10, 11, 12]
        assert brain.held_output_record("ii.xor") == rec  # the solved actor reads bit-identical
        entry = brain._g9_refused["ii.twin"]
        assert entry["skipped"] == 1  # the owner's own half (its factory) is held back, counted
        assert entry["first"] == entry["last"] == _posed_events()[-1]["event_id"]


def test_owner_refused_boot_is_replay_consistent_and_the_next_boot_keeps_it(monkeypatch):
    """Crash/replay consistency: the same checkpoint + rows boot to the same bytes every time, and a
    checkpoint written by that boot restores to the same population with the owner still refused."""
    with _port_brain() as (brain, _):
        carriers, n = _admitted(brain, monkeypatch)
        first = _boot_from(brain, json.loads(json.dumps(carriers)), n, _damage("ii.twin"))
        once = json.dumps(brain._g9_carrier_map(first), sort_keys=True, default=repr)
        second = _boot_from(brain, json.loads(json.dumps(carriers)), n, _damage("ii.twin"))
        assert json.dumps(brain._g9_carrier_map(second), sort_keys=True, default=repr) == once
        actors, brain._g9_refused = brain._g9_restore_carriers(json.loads(once))
        assert set(actors) == {"ii.xor"} and set(brain._g9_refused) == {"ii.twin"}
        assert json.dumps(brain._g9_carrier_map(actors), sort_keys=True, default=repr) == once


def test_owner_factory_unusable_the_port_is_named_degraded_and_the_boot_completes(monkeypatch):
    """No kept factory can rebuild the row: the population cannot advance as decided, so the port
    is refused whole BY NAME (SHARED_ADMIT_REPLAY_DEGRADED), carriers kept as replayed so far, the
    population left at the last row it holds; nothing raises."""

    def tamper(c):
        _damage("ii.twin")(c)
        c["ii.twin"]["factory"]["seed"] = "damaged"

    with _port_brain() as (brain, _):
        carriers, n = _admitted(brain, monkeypatch)
        before = json.loads(json.dumps(carriers["~population"]))
        actors = _boot_from(brain, carriers, n, tamper)
        assert actors == {} and set(brain._g9_refused) == {"ii.xor", "ii.twin"}
        assert brain._g9_port_degraded.startswith("SHARED_ADMIT_REPLAY_DEGRADED")
        assert "SHARED_ADMIT_REPLAY_DEGRADED" in brain._g9_refused["ii.xor"]["reason"]
        assert brain._g9_refused["ii.xor"]["skipped"] == 1  # the row it could not take
        assert brain._g9_population.state() == before
        assert brain.posed_port_report()["degraded"] == brain._g9_port_degraded
