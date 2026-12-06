"""Gate 10 held silence on the admission path (A, 2026-12-06 02:29Z): a posed admission is refused
before the append when an admitted unit fires at any turn of any taught episode of a solved actor,
under the afferents a held read uses (the reset context). Fixtures only."""

import copy
from dataclasses import replace

import pytest
from test_g9_posed_actor import _bind, _private_brain, _teach
from test_retire_guard import _sources

from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.readout.posed_problem import PosedRefused, unit_rows


def _admit(brain, ledger, actor, new):
    from snn_data_lake.growth.growth_loop import make_admission

    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    pid, batch = actor.factory["problem_id"], ledger.next_batch_id()
    labels, ticket = admission(
        (new,), pid, batch, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit
    )
    ledger.record_units((new,), labels, pid, batch)
    ledger.record_spend(pid, 1, 1)
    attachments = copy.deepcopy(actor.factory["attachments"])
    attachments += [
        {
            "source": label,
            "target": new.unit_id,
            "sign": 1,
            "weight": 0.2,
            "delay": 0,
            "receipt": "2" * 64,
        }
        for label in actor.reader.labels
    ]
    brain._g9_apply_source(
        {
            "op": "admit",
            "problem_id": pid,
            "units": unit_rows((*actor.units, new)),
            "birth_rows": list(ledger.birth_records().values()),
            "w_feed": [row + [0.0] for row in actor.feed],
            "attachments": attachments,
        },
        ticket=ticket,
    )
    return brain._g9_actors[pid]


def _new(actor, *, silent):
    unit = replace(actor.units[0], unit_id=max(u.unit_id for u in actor.units) + 1)
    return replace(unit, threshold=1e9) if silent else unit


@pytest.mark.parametrize("solved", [False, True])
def test_a_loud_admission_is_refused_only_while_a_solved_actor_holds_the_texts(solved):
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        if solved:
            for _ in range(3):
                _teach(brain, actor)
            brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
            actor = brain._g9_actors["ii.xor"]
        loud = _new(actor, silent=False)
        assert actor.fires_on_taught([loud]) == [loud.unit_id]  # the plant really fires
        n_units = len(actor.units)
        if not solved:
            assert len(_admit(brain, ledger, actor, loud).units) == n_units + 1
            assert brain._g9_port_counts["admit_refused_not_silent_session_only"] == 0
            return
        appended = len(_sources())
        with pytest.raises(PosedRefused, match="GATE10_HELD_SILENCE"):
            _admit(brain, ledger, actor, loud)
        assert len(_sources()) == appended  # refused before the common writer appends
        assert brain._g9_port_counts["admit_refused_not_silent_session_only"] == 1
        assert len(brain._g9_actors["ii.xor"].units) == n_units  # nothing installed


def test_a_silent_admission_onto_a_solved_actor_passes_the_check():
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        for _ in range(3):
            _teach(brain, actor)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        actor = brain._g9_actors["ii.xor"]
        quiet = _new(actor, silent=True)
        assert actor.fires_on_taught([quiet]) == []
        assert len(_admit(brain, ledger, actor, quiet).units) == len(actor.units) + 1
        assert brain._g9_port_counts["admit_refused_not_silent_session_only"] == 0
