"""G10 alpha step 3 (DESIGN g10-composite-port-brain-DESIGN-1207.md r0 + A+B 2026-12-07 06:00Z
folds; confirmed for build with (S)): a composite actor JOINS the one population of a
multi-problem-port Brain. Reds written before the build. Throwaway homes, fixture units only."""

import json
import struct
import subprocess
import sys
import types
from pathlib import Path

import pytest
from test_g9_posed_actor import _bind, _episode
from test_g10_alpha_route import PARTS, Q, _masks, _part_events, _q_factory
from test_g10_unit_answer_path import _marked
from test_multi_problem_port_2b import _port_brain
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.growth import grown_code
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused, composite_sources

ROOT = Path(__file__).resolve().parents[1]
#: the last build before step 3 (exact composite field set, no composite_port)
OLD = "88e9e546"


def _quiet_parts(brain):
    """ii.xor (units 0-2) and ii.twin (units 10-11) with only their own birth rows; twin's units
    cannot cross on any text, so it may join after ii.xor is solved."""
    from test_multi_problem_port_2di import _bind_b

    _, _, a = _bind(brain, n=3)
    _, _, b = _bind_b(brain)
    return brain._g9_actors["ii.xor"], b


def _bind_q(brain, factory=None, **kw):
    brain.bind_part_d_reader(factory or _q_factory(brain, **kw))
    assert brain._r2_fault is None
    return brain._g9_actors[Q]


def _segment_state(brain, actor):
    """An actor's own rows, weights (bit for bit), units and feed under the port."""
    ids = set(actor.segment_ids())
    rows = [(k, r) for k, r in enumerate(actor.port.rows) if r["target"] in ids]
    w = [actor.port.weights[k] for k, _ in rows]
    return (
        json.dumps([r for _, r in rows], sort_keys=True),
        struct.pack(f"{len(w)}d", *w),
        posed_problem.unit_rows(actor.segment_units()),
        actor.segment_feed(),
    )


def _held(actor):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    pid = actor.factory["problem_id"]
    (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
    return tuple(actor.read_held([[t.text, t.role, None] for t in ep]) for ep in epoch)


# ---- 1. bind under (S) ----------------------------------------------------------------------


def test_composite_binds_on_a_port_brain_into_the_one_population():
    with _port_brain() as (brain, _):
        a, b = _quiet_parts(brain)
        q = _bind_q(brain)
        assert q.shared and q.population is brain._g9_population is a.population
        assert [u.unit_id for u in q.population.units] == [0, 1, 2, 10, 11, 40]
        assert q.segment_ids() == [40]
        assert q.factory["composite_port"] == posed_problem.COMPOSITE_PORT == "shared_v1"
        sources = q.population.learned.factory["sources"]
        labels = list(brain.brain._ixn.responses)
        assert sources[: len(labels)] == labels  # plain labels first, unchanged
        assert set(composite_sources(PARTS, labels)) <= set(sources)


def test_plain_actors_rows_weights_units_and_held_reads_identical_across_the_join():
    with _port_brain() as (brain, _):
        a, b = _quiet_parts(brain)
        before = [(_segment_state(brain, x), _held(x)) for x in (a, b)]
        _bind_q(brain)
        a, b = (brain._g9_actors[p] for p in ("ii.xor", "ii.twin"))
        assert [(_segment_state(brain, x), _held(x)) for x in (a, b)] == before


# ---- 2. held silence at join (S2 / F5) --------------------------------------------------------


def test_a_composite_unit_that_fires_on_a_solved_problems_text_is_refused_at_join():
    from test_g9_posed_actor import _teach

    with _port_brain() as (brain, _):
        a, b = _quiet_parts(brain)
        _teach(brain, a)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        f = _q_factory(brain)
        f["units"][0]["w_in"] = [0.5] * 52  # a loud frozen input: crosses on ii.xor's texts
        before = brain._g9_port_counts["bind_refused_not_silent_session_only"]
        with pytest.raises(PosedRefused, match="fire on solved ii.xor"):
            brain.bind_part_d_reader(f)
        assert brain._g9_port_counts["bind_refused_not_silent_session_only"] == before + 1
        assert Q not in brain._g9_actors


def test_f5_q_unit_never_spikes_in_another_actors_events_or_held_items(monkeypatch):
    """w_in = 0: Q's unit's only drive is keyed arrivals inside Q's own episodes."""
    with _port_brain() as (brain, _):
        a, b = _quiet_parts(brain)
        q = _bind_q(brain, w_target=0.9)
        assert all(w == 0.0 for w in q.segment_units()[0].w_in)
        fired, asked = [], []
        real = grown_code.kept_latencies

        def spy(units, *args, **kwargs):
            out = real(units, *args, **kwargs)
            asked.append(40 in [u.unit_id for u in units])
            fired.extend(
                lat
                for u, lat in zip(units, out, strict=True)
                if u.unit_id == 40 and lat is not None
            )
            return out

        monkeypatch.setattr(grown_code, "kept_latencies", spy)
        for x in (brain._g9_actors["ii.xor"], brain._g9_actors["ii.twin"]):
            for _ in range(3):
                brain.learn_part_d_episode(x.factory["problem_id"], _episode(), **_masks(x))
            _held(x)
        assert any(asked)  # the spy sat on the reads, and Q's unit was in them
        assert fired == []


# ---- 3. owner check and freeze (S6, S4) --------------------------------------------------------


def test_composite_out_deposit_writes_only_its_own_unit():
    with _port_brain() as (brain, _):
        a, b = _quiet_parts(brain)
        q = _bind_q(brain, _marked(brain, "plain", w_target=0.9))
        others = posed_problem.unit_rows([u for u in q.population.units if u.unit_id != 40])
        events = _part_events(brain, brain._g9_actors["ii.xor"], brain._g9_actors["ii.twin"])
        q = brain._g9_actors[Q]
        for _ in range(3):
            brain.learn_part_d_episode(
                Q, _episode(), **_masks(q), part_events=[e for e, _ in events]
            )
        assert posed_problem.unit_rows([u for u in q.population.units if u.unit_id != 40]) == others


def test_a_solved_composite_freezes_its_own_unit_and_part_teaching_never_moves_it():
    with _port_brain() as (brain, _):
        a, b = _quiet_parts(brain)
        q = _bind_q(brain, w_target=0.9)
        for pid in ("ii.xor", "ii.twin", Q):
            brain._g9_apply_source({"op": "solved", "problem_id": pid})
        pop = brain._g9_population
        assert 40 in pop.frozen_by[Q]
        q = brain._g9_actors[Q]
        rows = [k for k, r in enumerate(q.port.rows) if r["target"] == 40]
        w0 = struct.pack(f"{len(rows)}d", *[q.port.weights[k] for k in rows])
        unit0 = posed_problem.unit_rows(q.segment_units())
        from test_multi_problem_port_2di import _bind_b

        _bind_b(brain, first=50, problem_id="i.S0C0")  # P: an unsolved problem joins and teaches
        p = brain._g9_actors["i.S0C0"]
        for _ in range(3):
            brain.learn_part_d_episode("i.S0C0", _episode(), **_masks(p))
        q = brain._g9_actors[Q]
        assert struct.pack(f"{len(rows)}d", *[q.port.weights[k] for k in rows]) == w0
        assert posed_problem.unit_rows(q.segment_units()) == unit0


# ---- 4. replay, one-way door, port-off ---------------------------------------------------------


def test_restart_replays_the_shared_composite_bind_with_identical_held_digests():
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain, w_target=0.9)
        digest = brain.composite_held_digest(Q)
        pop = brain._g9_population.state()
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert again._g9_population.state() == pop
            assert again.composite_held_digest(Q) == digest
        finally:
            again.close()


def _old_posed_problem():
    src = subprocess.run(
        ["git", "show", f"{OLD}:src/snn_data_lake/readout/posed_problem.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    mod = types.ModuleType("old_posed_problem")
    mod.__dict__["__name__"] = "snn_data_lake.readout.old_posed_problem"
    mod.__dict__["__package__"] = "snn_data_lake.readout"
    exec(compile(src, "old_posed_problem.py", "exec"), mod.__dict__)
    return mod


def test_an_older_build_refuses_the_shared_composite_bind_by_its_exact_field_set():
    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        q = _bind_q(brain)
        value = {"op": "bind", "problem_id": Q, "factory": q.factory, "population": True}
        assert posed_problem.posed_source(value)  # this build accepts it
        old = _old_posed_problem()
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source(value)


def test_composite_port_marker_only_on_a_port_bind_of_a_composite():
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
        q = _bind_q(brain)
        assert "composite_port" not in q.factory and not q.shared
        bad = {
            "op": "bind",
            "problem_id": Q,
            "factory": {**q.factory, "composite_port": "shared_v1"},
        }
        with pytest.raises(PosedRefused, match="composite_port"):
            posed_problem.posed_source(bad)


# ---- 5. namespacing (B) -------------------------------------------------------------------------


def test_keyed_sources_never_collide_with_plain_labels():
    with pytest.raises(PosedRefused, match="SOURCE_NAMESPACE"):
        composite_sources(["ii.xor", "ii.twin"], ["GO:AL", "GREET"])
    with pytest.raises(PosedRefused, match="SOURCE_NAMESPACE"):
        composite_sources(["ii:xor", "ii.twin"], ["GOAL"])
    with pytest.raises(PosedRefused, match="SOURCE_NAMESPACE"):
        posed_problem.check_source_namespace(["GOAL", "GO:AL"])


# ---- 6. join / admit silence covers composite actors (A+B 06:12Z MEDIUM) ------------------------


def _loud(first):
    from snn_data_lake.growth.grown_code import GrownUnit

    return tuple(GrownUnit(first + i, (0.1,) * 52, 0.5, 12, 1, (0.0,) * 9) for i in range(2))


def test_a_joining_unit_that_fires_on_an_unsolved_composites_items_is_refused_naming_it():
    """Q unsolved: the old join check walked SOLVED actors only, so a loud P joined silently."""
    from test_multi_problem_port_2di import _bind_b

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain)
        assert brain._g9_actors[Q].reader.solved is None
        assert brain._g9_actors[Q].fires_on_taught(_loud(50))  # the planted unit is loud on Q
        with pytest.raises(PosedRefused, match=f"composite {Q}"):
            _bind_b(brain, quiet=False, first=50, problem_id="i.S0C0")
        assert brain._g9_port_counts["composite_refused_not_silent_session_only"] == {Q: 1}
        assert "i.S0C0" not in brain._g9_actors


def test_admission_silence_refuses_a_unit_loud_on_an_unsolved_composite():
    from test_multi_problem_port_2di import _bind_b

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        refused, unsolved, _ = posed_problem.held_silence(brain._g9_actors, "i.S0C0", _loud(60), [])
        assert Q in refused and Q not in unsolved


def _literal_vs_cold(brain, p_ids):
    """Test-only (A+B 06:17Z): Q's LITERAL held reads (compose_held_read over every pair of part
    items and every Q teach episode, parts' real answers) on a staged population that holds P's
    units, against the cold check the join uses. Returns (literal fired ids, cold fired ids)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    q = brain._g9_actors[Q]
    p_units = [u for u in q.population.units if u.unit_id in p_ids]

    def eps(pid):
        (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
        return [[[t.text, t.role, None] for t in ep] for ep in epoch]

    fired, asked = set(), set()
    real = grown_code.kept_latencies

    def spy(units, *args, **kwargs):
        out = real(units, *args, **kwargs)
        asked.update(u.unit_id for u in units)
        fired.update(
            u.unit_id
            for u, t in zip(units, out, strict=True)
            if u.unit_id in p_ids and t is not None
        )
        return out

    grown_code.kept_latencies = spy
    try:
        for qa in eps(Q):
            for pa in eps(PARTS[0]):
                for pb in eps(PARTS[1]):
                    brain.compose_held_read(Q, [pa, pb], qa)
    finally:
        grown_code.kept_latencies = real
    assert set(p_ids) <= asked  # the spy sat on the reads
    return sorted(fired), q.fires_on_taught(p_units)


@pytest.mark.parametrize("quiet", [True, False])
def test_cold_join_check_equals_a_literal_composite_held_read_on_a_staged_port(monkeypatch, quiet):
    from test_multi_problem_port_2di import _bind_b

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain)
        # stage: the loud plant joins only because the check is bypassed for this staging
        with monkeypatch.context() as m:
            m.setattr(posed_problem.PosedActor, "fires_on_taught", lambda self, units: [])
            _bind_b(brain, quiet=quiet, first=50, problem_id="i.S0C0")
        literal, cold = _literal_vs_cold(brain, {50, 51})
        assert literal == cold
        assert (cold == []) is quiet


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
