"""The posed-path compose guard reds (tests/test_posed_compose_guards.py, PR 93 944165948) re-run
on the REAL registered ids cq.and / cq.null (G2 2.19), with nothing planted: that file planted the
kind on c1d because the kind was not registered yet."""

import pytest
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS, _q_factory
from test_r2_replay_hydration import _private_brain

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import PosedRefused, composite_sources

CQ = ("cq.and", "cq.null")


def test_the_registered_kind_matches_what_the_guards_read():
    for pid in CQ:
        assert tp.PROBLEMS[pid].kind == "compose"
        assert tuple(tp.PROBLEMS[pid].parts) == tuple(PARTS) == ("ii.xor", "ii.twin")


def _parts(brain):
    _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
    _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")


def _q(brain, pid, parts=PARTS):
    """alpha route's Q factory under `pid`, with its keyed sources rebuilt for `parts`."""
    factory = _q_factory(brain)
    labels, row = factory["labels"], factory["attachments"][0]
    keyed = composite_sources(list(parts), labels)
    factory["problem_id"] = pid
    factory["source_signs"] = {s: 1 for s in (*labels, *keyed)}
    factory["attachments"] = [{**row, "source": s, "weight": 0.0} for s in keyed]
    factory["composite"] = {**factory["composite"], "parts": list(parts)}
    return factory


def _spy_part_reads(brain, monkeypatch):
    """Each part's held-read turn texts, in call order, as (part, texts)."""
    seen = []
    for part in PARTS:
        actor = brain._g9_actors[part]
        real = actor.read_held

        def spy(turns, _real=real, _part=part, **kw):
            seen.append((_part, tuple(t[0] for t in turns)))
            return _real(turns, **kw)

        monkeypatch.setattr(actor, "read_held", spy)
    return seen


def _expected_pairs(brain, pid):
    """G2 2.19: Q's teach epoch i <-> items_in_order(seed, "teach", 1)[i] -> part_items ->
    part_episode, per part in the composite's order."""
    prob = tp.PROBLEMS[pid]
    seed = brain._g9_actors[pid].factory["seed"]
    return [
        (p, tuple(t.text for t in tp.part_episode(p, x)))
        for item in prob.items_in_order(seed, "teach", epochs=1)
        for p, x in prob.part_items(item)
    ]


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_q_binds_and_pairs_each_episode_with_its_items_parts(pid, monkeypatch):
    """Compose-aware pairing (2.19.8 item 7, posed-path owner): the probe and the held record read
    each part on the part episode of Q's item i, never on index modulo the part's own epoch."""
    with _private_brain() as (brain, _):
        _parts(brain)
        brain.bind_part_d_reader(_q(brain, pid))
        assert brain._r2_fault is None and pid in brain._g9_actors
        want = _expected_pairs(brain, pid)
        assert len(want) == 2 * 8
        seen = _spy_part_reads(brain, monkeypatch)
        assert len(brain._g9_composite_probe(pid, {})) == 8
        assert seen == want
        seen.clear()
        assert brain.held_output_record(pid)["digest"]
        assert seen == want


@pytest.mark.pool
def test_the_modulo_pairing_would_read_other_part_episodes(monkeypatch):
    """The red the pairing answers: on cq.and the old index-modulo pairing reads different part
    episodes than the item pairing (so a modulo regression is caught by the test above)."""
    with _private_brain() as (brain, _):
        _parts(brain)
        brain.bind_part_d_reader(_q(brain, "cq.and"))
        modulo = []
        for i in range(8):
            for p in PARTS:
                (pe,) = tp.PROBLEMS[p].teach_epochs(brain._g9_actors[p].factory["seed"], 1)
                ep = list(pe)[i % len(pe)]
                modulo.append((p, tuple(t.text for t in ep)))
        assert modulo != _expected_pairs(brain, "cq.and")


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_pairing_out_of_step_with_the_teach_epoch_refuses(pid, monkeypatch):
    with _private_brain() as (brain, _):
        _parts(brain)
        brain.bind_part_d_reader(_q(brain, pid))
        prob = tp.PROBLEMS[pid]
        real = type(prob).items_in_order
        monkeypatch.setattr(prob, "items_in_order", lambda *a, **k: real(prob, *a, **k)[:-1])
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING"):
            brain._g9_composite_probe(pid, {})
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING"):
            brain.held_output_record(pid)


@pytest.mark.pool
def test_a_plain_composite_keeps_the_index_modulo_pairing(monkeypatch):
    """Alpha route unchanged: c1d's parts are read on their own first teach epoch at index i
    modulo its length, exactly as before the compose branch."""
    with _private_brain() as (brain, _):
        _parts(brain)
        brain.bind_part_d_reader(_q_factory(brain))
        want = []
        for i in range(
            len(
                next(
                    iter(
                        tp.PROBLEMS["c1d"].teach_epochs(brain._g9_actors["c1d"].factory["seed"], 1)
                    )
                )
            )
        ):
            for p in PARTS:
                (pe,) = tp.PROBLEMS[p].teach_epochs(brain._g9_actors[p].factory["seed"], 1)
                pe = list(pe)
                want.append((p, tuple(t.text for t in pe[i % len(pe)])))
        seen = _spy_part_reads(brain, monkeypatch)
        brain._g9_composite_probe("c1d", {})
        assert seen == want


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_id_bound_solo_is_refused(pid):
    with _private_brain() as (brain, _):
        # composed with G3's ledger guards (PR 23 60bb8ea15) the ledger refuses first, before the
        # posed check: either refusal holds the line and nothing is bound
        with pytest.raises((PosedRefused, LedgerError), match="COMPOSE_(COMPOSITE_ONLY|SOLO)"):
            _bind(brain, problem_id=pid, first=40, origin="constructed")
        assert pid not in brain._g9_actors


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_q_over_its_parts_reversed_is_refused(pid):
    with _private_brain() as (brain, _):
        _parts(brain)
        with pytest.raises(PosedRefused, match="COMPOSE_COMPOSITE_ONLY"):
            brain.bind_part_d_reader(_q(brain, pid, list(reversed(PARTS))))
        assert pid not in brain._g9_actors


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_id_as_a_part_is_refused(pid):
    with _private_brain() as (brain, _):
        _parts(brain)
        with pytest.raises(PosedRefused, match="COMPOSE_NOT_A_PART"):
            brain.bind_part_d_reader(_q(brain, "c1d", ["ii.xor", pid]))
        assert "c1d" not in brain._g9_actors


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_q_solve_mark_records_its_paired_probe(pid, monkeypatch):
    with _private_brain() as (brain, _):
        _parts(brain)
        brain.bind_part_d_reader(_q(brain, pid))
        for part in PARTS:
            monkeypatch.setattr(
                brain._g9_actors[part].reader, "solved", {"planted": True, "joined": []}
            )
        value = brain._g9_composite_solved({"op": "solved", "problem_id": pid})
        assert len(value["composite_solved"]["probe"]) == 8


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_id_bound_solo_is_refused_by_the_posed_guard_alone(pid, monkeypatch):
    """Lens B round 2: with G3's ledger guards off, the bind path itself refuses, exactly."""
    from snn_data_lake.growth.growth_loop import Ledger

    monkeypatch.setattr(Ledger, "_compose_parts", staticmethod(lambda p: None))
    with _private_brain() as (brain, _):
        with pytest.raises(PosedRefused, match="COMPOSE_COMPOSITE_ONLY"):
            _bind(brain, problem_id=pid, first=40, origin="constructed")
        assert pid not in brain._g9_actors
