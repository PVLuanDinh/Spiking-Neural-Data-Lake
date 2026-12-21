"""Gate 10 held silence on the admission path (A+B, 2026-12-06 02:29Z / 02:44Z).

A posed admission is refused before the append when an admitted unit may fire, under any carried
afferents (worst-case bound), at any turn of any taught episode of a SOLVED actor its population
reaches. Fires on other UNSOLVED actors' texts are counted, never refused. A replay applies what was
decided. Fixtures only."""

import copy
from dataclasses import replace

import pytest
from test_g9_posed_actor import _bind, _private_brain, _teach
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _two
from test_retire_guard import _solved_xor, _sources

from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.readout.posed_problem import PosedRefused, held_silence, posed_source, unit_rows

COUNT = "admit_refused_not_silent_session_only"


def _value(ledger, actor, new, weight=0.2):
    """A recorded admit's value + ticket for `new` (a unit or a tuple of units) onto `actor`
    (births written to the lake)."""
    from snn_data_lake.growth.growth_loop import make_admission

    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    pid, batch = actor.factory["problem_id"], ledger.next_batch_id()
    batch_units = new if isinstance(new, tuple) else (new,)
    labels, ticket = admission(
        batch_units, pid, batch, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit
    )
    ledger.record_units(batch_units, labels, pid, batch)
    ledger.record_spend(pid, len(batch_units), 1)
    attachments = copy.deepcopy(actor.factory["attachments"])
    attachments += [
        {
            "source": label,
            "target": unit.unit_id,
            "sign": 1,
            "weight": weight,
            "delay": 0,
            "receipt": "2" * 64,
        }
        for unit in batch_units
        for label in actor.reader.labels
    ]
    value = {
        "op": "admit",
        "problem_id": pid,
        "units": unit_rows((*actor.units, *batch_units)),
        "birth_rows": [r for r in ledger.birth_records().values() if r["problem_id"] == pid],
        # one zero column per batch unit (reviewer C R4, 2026-12-21; was one per batch)
        "w_feed": [row + [0.0] * len(batch_units) for row in actor.feed],
        "attachments": attachments,
    }
    return value, ticket


def _admit(brain, ledger, actor, new, weight=0.2):
    value, ticket = _value(ledger, actor, new, weight)
    brain._g9_apply_source(value, ticket=ticket)
    return brain._g9_actors[actor.factory["problem_id"]]


def _new(actor, *, silent, first=None):
    uid = max(u.unit_id for u in actor.units) + 1 if first is None else first
    unit = replace(actor.units[0], unit_id=uid)
    return replace(unit, threshold=1e9) if silent else unit


def _solve(brain, actor):
    for _ in range(3):
        _teach(brain, actor)
    brain._g9_apply_source({"op": "solved", "problem_id": actor.factory["problem_id"]})
    return brain._g9_actors[actor.factory["problem_id"]]


def _cold_peak(actor, unit):
    """The unit's largest frozen-code drive over the actor's taught texts and its window."""
    from snn_data_lake.growth.grown_code import _drive
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout import taught_problems as tp

    (epoch,) = tp.PROBLEMS[actor.factory["problem_id"]].teach_epochs(actor.factory["seed"], 1)
    tau = actor.reader.learner.tau
    return max(
        _drive(unit, ip.ranks(turn.text), tau, t)
        for episode in epoch
        for turn in episode
        for t in range(1, unit.window + 1)
    )


@pytest.mark.parametrize("solved", [False, True])
def test_a_loud_admission_is_refused_only_while_a_solved_actor_holds_the_texts(solved):
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        if solved:
            actor = _solve(brain, actor)
        loud = _new(actor, silent=False)
        assert actor.fires_on_taught([loud]) == [loud.unit_id]  # the plant really fires
        n_units = len(actor.units)
        if not solved:
            assert len(_admit(brain, ledger, actor, loud).units) == n_units + 1
            assert brain._g9_port_counts[COUNT] == 0
            return
        appended = len(_sources())
        with pytest.raises(PosedRefused, match="GATE10_HELD_SILENCE"):
            _admit(brain, ledger, actor, loud)
        assert len(_sources()) == appended  # refused before the common writer appends
        assert brain._g9_port_counts[COUNT] == 1
        assert brain._g9_port_counts["admit_refused_bound_only_session_only"] == 0  # loud cold
        assert len(brain._g9_actors["ii.xor"].units) == n_units  # nothing installed


def test_a_silent_admission_onto_a_solved_actor_passes_the_check():
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        actor = _solve(brain, actor)
        quiet = _new(actor, silent=True)
        assert actor.fires_on_taught([quiet]) == []
        assert len(_admit(brain, ledger, actor, quiet).units) == len(actor.units) + 1
        assert brain._g9_port_counts[COUNT] == 0


@pytest.mark.parametrize("weight", [0.0, 0.2])
def test_a_unit_silent_cold_but_loud_under_carried_afferents_is_refused(weight):
    """A's condition 1, form (a): threshold just above the unit's largest cold drive. Cold it never
    fires; with positive return rows onto it the worst-case bound reaches threshold, so refused;
    with no positive row the bound is zero and it passes."""
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        actor = _solve(brain, actor)
        base = _new(actor, silent=False)
        edge = replace(base, threshold=_cold_peak(actor, base) + 1e-3)
        assert actor.fires_on_taught([edge]) == []  # silent on every held text cold
        if weight == 0.0:
            assert len(_admit(brain, ledger, actor, edge, weight).units) == len(actor.units) + 1
            return
        with pytest.raises(PosedRefused, match="GATE10_HELD_SILENCE"):
            _admit(brain, ledger, actor, edge, weight)
        # A 02:50Z: the over-refusal is visible: refused by the bound while silent cold
        assert brain._g9_port_counts["admit_refused_bound_only_session_only"] == 1


def test_actors_on_another_population_are_not_walked():
    """Scale note (A): a unit admitted to ii.twin reaches no read of ii.xor when the two hold
    separate populations (port off), so ii.xor's solved texts neither refuse nor report it."""
    with _private_brain() as (brain, _):
        _, xor = _solved_xor(brain)
        actors = brain._g9_actors
        assert actors["ii.twin"].population is not xor.population
        loud = _new(actors["ii.twin"], silent=False, first=40)
        assert xor.reader.solved is not None and xor.fires_on_taught([loud]) == [40]
        rows = [{"target": 40, "weight": 0.2}]
        assert held_silence(actors, "ii.twin", (loud,), rows) == ({}, {}, {})


@pytest.mark.parametrize("solve", [True, False])
def test_on_a_shared_population_another_actors_texts_refuse_if_solved_and_report_if_not(solve):
    """A's low: the 'every solved actor' clause. ii.twin (unsolved) admits; ii.xor shares the
    population. Solved -> refused naming ii.xor; unsolved -> reported, not refused. The admit op on
    a shared population is still refused by its own step, so the walk is read directly."""
    with _port_brain() as (brain, _):
        _two(brain, solve=solve)
        actors = brain._g9_actors
        assert actors["ii.twin"].population is actors["ii.xor"].population
        assert actors["ii.twin"].reader.solved is None
        loud = _new(actors["ii.twin"], silent=False, first=40)
        rows = [{"target": 40, "weight": 0.2}]
        refused, unsolved, bound_only = held_silence(actors, "ii.twin", (loud,), rows)
        assert bound_only == {}  # loud cold, so none of the refusal is the bound's alone
        if solve:
            assert refused == {"ii.xor": [40]} and unsolved == {}
        else:
            assert refused == {} and unsolved == {"ii.xor": [40]}


def test_a_replayed_loud_admission_applies_without_a_recheck():
    """A's low: replay applies what was decided. A recorded admit of a unit that fires on the solved
    owner's texts is applied by the replay body, not refused, and nothing is counted."""
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        actor = _solve(brain, actor)
        loud = _new(actor, silent=False)
        value, _ticket = _value(ledger, actor, loud)
        event = {
            "kind": "posed_problem",
            "source": posed_source(value),
            "target": "ii.xor",
            "event_id": "replayed-admit",
        }
        actors = dict(brain._g9_actors)
        brain._g9_replay_event(brain.brain._ixn, actors, event, False)
        assert loud.unit_id in {u.unit_id for u in actors["ii.xor"].units}
        assert brain._g9_port_counts[COUNT] == 0


def test_one_rows_arrivals_are_at_least_one_step_apart_on_real_timing():
    """B 02:50Z: the bound's premise as a red. A planted run of taught events on one actor's real
    clock (one taught episode eight times, so answers, and so rows, repeat), never reset between
    episodes (the carry), so the queue keeps every arrival. On every row the smallest gap between
    successive arrivals is at least 1.0 (else the warm check fails open)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    episode = next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1)))[0]
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        for _ in range(8):
            _teach(brain, actor, episode)
        port = brain._g9_actors["ii.xor"].port
        by_row = {}
        for k, arrival in port.pending:
            by_row.setdefault(k, []).append(arrival)
        gaps = [
            b - a
            for arrivals in by_row.values()
            for a, b in zip(arrivals, arrivals[1:], strict=False)
        ]
        assert sum(len(v) >= 2 for v in by_row.values()) >= 1 and gaps  # rows really repeat
        assert min(gaps) >= 1.0, min(gaps)


def test_the_bound_reads_the_rows_the_installed_port_delivers():
    """A 02:50Z point 4: afferent_bound is fed the admit's attachments; after install, the port's
    own rows and weights onto the new unit give the same bound (the port is built from them)."""
    from snn_data_lake.readout.posed_problem import afferent_bound

    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        new = _new(actor, silent=True)
        value, ticket = _value(ledger, actor, new)
        brain._g9_apply_source(value, ticket=ticket)
        after = brain._g9_actors["ii.xor"]
        delivered = [
            {"target": r["target"], "weight": w}
            for r, w in zip(after.port.rows, after.port.weights, strict=True)
        ]
        tau = after.reader.learner.tau
        bound = afferent_bound((new,), value["attachments"], tau)
        assert bound == afferent_bound((new,), delivered, tau) and bound[new.unit_id] > 0


def test_the_bound_only_count_skips_an_admission_that_a_cold_loud_unit_refuses_anyway():
    """A's fix (02:53Z): one cold-loud and one bound-only unit in ONE admission is refused, and the
    over-refusal count does not move (the cold-loud unit refuses it whatever the bound says)."""
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        actor = _solve(brain, actor)
        loud = _new(actor, silent=False)
        edge = replace(loud, unit_id=loud.unit_id + 1, sign=-1)
        edge = replace(edge, threshold=_cold_peak(actor, edge) + 1e-3)
        assert actor.fires_on_taught([loud, edge]) == [loud.unit_id]
        with pytest.raises(PosedRefused, match="GATE10_HELD_SILENCE"):
            _admit(brain, ledger, actor, (loud, edge))
        assert brain._g9_port_counts[COUNT] == 1
        assert brain._g9_port_counts["admit_refused_bound_only_session_only"] == 0


@pytest.mark.xfail(strict=True, reason="reviewer C R4 (2026-12-21): door names a bad w_feed shape")
def test_the_door_refuses_a_feed_matrix_without_one_column_per_unit_by_name():
    """Reviewer C R4 (2026-12-21): a caller w_feed with too few columns for the admitted units is
    refused by name (FEED_SHAPE) before the live feed fence indexes it, and nothing is written."""
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain, n=3)
        actor = _solve(brain, actor)
        loud = _new(actor, silent=False)
        edge = replace(loud, unit_id=loud.unit_id + 1)
        value, ticket = _value(ledger, actor, (loud, edge))
        value["w_feed"] = [row[:-1] for row in value["w_feed"]]  # one column short
        before = len(brain._g9_actors[actor.factory["problem_id"]].units)
        with pytest.raises(PosedRefused, match="FEED_SHAPE"):
            brain._g9_apply_source(value, ticket=ticket)
        assert len(brain._g9_actors[actor.factory["problem_id"]].units) == before
