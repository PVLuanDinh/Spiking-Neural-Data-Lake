"""Multi-problem posed port, build step 2d-i part 2 (A+B 2026-12-05 21:56Z; part 2 plan r1 with
conditions 1-4, 22:09Z): a second bind JOINS one shared population. Flag on, throwaway homes only;
fixture units, nothing here is a measurement."""

import ast
import copy
import inspect
import json
import struct

import pytest
from test_g9_posed_actor import _bind, _teach
from test_multi_problem_port_2b import _port_brain, _sources
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.readout.posed_problem import PosedRefused


def _twin_episode():
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return next(iter(PROBLEMS["ii.twin"].teach_epochs(0, 1)))[0]


def _bind_b(brain, *, quiet=True, first=10, problem_id="ii.twin"):
    """ii.twin's factory with only its own birth rows (the shared fixture hands every row in the
    lake). quiet=True: input weights too small to cross on any text (silent on ii.xor's texts)."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import Ledger

    w = 0.001 if quiet else 0.1
    population = tuple(
        GrownUnit(first + i, (w,) * 52, 0.5, 12, -1 if i == 1 else 1, (0.0,) * 9) for i in range(2)
    )
    real = Ledger.birth_records
    Ledger.birth_records = lambda self: {
        k: r for k, r in real(self).items() if r["problem_id"] == problem_id
    }
    try:
        return _bind(brain, n=2, problem_id=problem_id, first=first, population=population)
    finally:
        Ledger.birth_records = real


def _two(brain, *, solve=True, first=10):
    ledger, _, a = _bind(brain, n=3)
    _teach(brain, a)
    if solve:
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
    _, _, b = _bind_b(brain, first=first)
    return ledger, brain._g9_actors["ii.xor"], b


def _held(actor, problem_id="ii.xor"):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[problem_id].teach_epochs(0, 1)
    return tuple(actor.read_held([[t.text, t.role, None] for t in ep]) for ep in epoch)


def _bits(weights):
    return struct.pack(f"{len(weights)}d", *weights)


def _pop(brain):
    return json.dumps(brain._g9_population.state(), sort_keys=True, default=repr)


def test_a_second_bind_joins_one_population_and_every_unit_drives_every_read(monkeypatch):
    """Join + R-ALL-DRIVE: one population object, ids in append order, every actor's read crosses
    every unit (ii.xor's read reaches ii.twin's units and the reverse)."""
    import snn_data_lake.growth.grown_code as gcode

    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        assert a.population is b.population is brain._g9_population
        assert [u.unit_id for u in a.units] == [0, 1, 2, 10, 11]
        assert a.port.rows is b.port.rows and a.port is not b.port
        assert a.shared and b.shared and _sources()[-1]["population"] is True
        seen = []
        real = gcode.kept_latencies
        monkeypatch.setattr(
            gcode,
            "kept_latencies",
            lambda units, *r, **k: seen.append(units) or real(units, *r, **k),
        )
        for actor, pid in ((a, "ii.xor"), (b, "ii.twin")):
            seen.clear()
            _held(actor, pid)
            assert seen and all([u.unit_id for u in s] == [0, 1, 2, 10, 11] for s in seen)


def test_r_id_never_selects_static_scan_with_a_planted_positive():
    """No read or deposit path picks units by the actor's own segment: `_effect`, the port's
    `apply` and `context` name no segment selector (bookkeeping only). The planted positive proves
    the scan bites."""
    from snn_data_lake.growth.grown_code import GrownReturnPort
    from snn_data_lake.readout.posed_problem import PosedActor

    banned = {"segment_ids", "segment_units", "segment_feed"}

    def names(src):
        tree = ast.parse(inspect.cleandoc(src) if not src.startswith("def") else src)
        found = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        found |= {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        return found & banned

    planted = "def f(self):\n    return [u for u in self.segment_units()]\n"
    assert names(planted) == {"segment_units"}
    for fn in (PosedActor._effect, GrownReturnPort.apply, GrownReturnPort.context):
        assert names(inspect.cleandoc("\n" + inspect.getsource(fn))) == set(), fn.__qualname__


def test_r_id_never_selects_relabel_leaves_every_read_unchanged():
    """Dynamic: the same fixture with ii.twin's units under other ids (10, 11 vs 20, 21) gives
    the same answers to every read and teach of both problems."""

    def run(first):
        with _port_brain() as (brain, _):
            _, a, b = _two(brain, solve=False, first=first)
            out = [_held(a), _held(b, "ii.twin")]
            out += [_teach(brain, b, _twin_episode()) for _ in range(2)]
            out += [_teach(brain, a), _held(a), _held(b, "ii.twin")]
            return out

    assert run(10) == run(20)


def test_r_guard_2_all_the_join_moves_no_held_unit_column_row_weight_or_freeze_row():
    from snn_data_lake.readout.posed_problem import population_prefix_holds

    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        before = a.population.state()
        _bind_b(brain)
        population_prefix_holds(before, brain._g9_population)  # the build's own guard, again
        after = brain._g9_population.state()
        r = len(before["learned"]["rows"])
        assert after["units"][:3] == before["units"] and after["frozen_by"] == before["frozen_by"]
        assert _bits(after["learned"]["weights"][:r]) == _bits(before["learned"]["weights"])
        planted = copy.deepcopy(before)
        planted["learned"]["weights"][0] = -0.0 if planted["learned"]["weights"][0] == 0 else 0.0
        with pytest.raises(PosedRefused, match="guard 2"):
            population_prefix_holds(planted, brain._g9_population)


def test_the_freeze_row_holds_teaching_another_problem_moves_no_frozen_row():
    """The freeze red: teaching ii.twin leaves every row of ii.xor's frozen units bit-identical and
    ii.xor's held answers unchanged; the control (ii.xor unsolved, nothing frozen) moves them."""
    moved = {}
    for solve in (True, False):
        with _port_brain() as (brain, _):
            _, a, b = _two(brain, solve=solve)
            frozen = brain._g9_population.frozen
            assert frozen == ({0, 1, 2} if solve else set())
            idx = [k for k, r in enumerate(a.port.rows) if r["target"] in {0, 1, 2}]
            w0, held0 = [a.port.weights[k] for k in idx], _held(a)
            for _ in range(3):
                _teach(brain, b, _twin_episode())
            moved[solve] = _bits([a.port.weights[k] for k in idx]) != _bits(w0)
            if solve:
                assert _held(a) == held0
    assert moved == {True: False, False: True}


def test_two_actor_isolation_one_actors_episode_never_reaches_the_other():
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        a_view = a.port.episode_state()
        a_reader = json.dumps(a.reader.state_dict(), sort_keys=True, default=repr)
        for _ in range(2):
            _teach(brain, b, _twin_episode())
        assert b.port.episode_state() != a_view  # b's own view moved
        assert a.port.episode_state() == a_view
        assert json.dumps(a.reader.state_dict(), sort_keys=True, default=repr) == a_reader


def test_sparse_views_equal_the_dense_all_rows_view_on_the_two_problem_fixture():
    from snn_data_lake.growth.grown_code import SparseRows

    with _port_brain() as (brain, _):
        _, a, b = _two(brain, solve=False)
        _teach(brain, b, _twin_episode())
        _teach(brain, a)
        for actor in (a, b):
            for v, default in (
                (actor.port.eligibility, 0.0),
                (actor.port.pre, None),
                (actor.port.post, None),
            ):
                dense = v.dense()
                assert len(dense) == len(actor.port.rows) == 45
                again = SparseRows.from_dense(dense, default)
                assert again.items == v.items and json.dumps(again.dense()) == json.dumps(dense)
                assert all(not v._resting(x) for x in v.items.values())


def test_mid_episode_append_solved_owner_reads_are_identical_also_after_restore():
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        held0 = _held(a)
        _bind_b(brain)
        assert _held(brain._g9_actors["ii.xor"]) == held0
        assert brain._flush_interaction_learner()
        pop = _pop(brain)
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert _pop(again) == pop
            assert _held(again._g9_actors["ii.xor"]) == held0
        finally:
            again.close()


def test_mid_episode_append_unsolved_owner_keeps_its_view_and_the_bind_is_counted():
    """ii.xor unsolved and mid-episode (return context carried) when ii.twin joins: its view keeps
    every old row's entry, the new rows are resting, its next read and teach run on the grown
    population, the bind is recorded in the population carrier and in the port read, and a
    restart restores the view byte for byte."""
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        assert a.port.pending
        old = {k: (dict(getattr(a.port, k).items)) for k in ("eligibility", "pre", "post")}
        _bind_b(brain)
        a = brain._g9_actors["ii.xor"]
        assert {k: dict(getattr(a.port, k).items) for k in old} == old
        assert all(len(getattr(a.port, k)) == 45 for k in old)
        assert brain._g9_population.mid_episode_binds == [["ii.twin", ["ii.xor"]]]
        assert brain.posed_port_report()["mid_episode_binds"] == [["ii.twin", ["ii.xor"]]]
        _teach(brain, a)
        view = a.port.episode_state()
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None
            assert again._g9_actors["ii.xor"].port.episode_state() == view
            assert again.posed_port_report()["mid_episode_binds"] == [["ii.twin", ["ii.xor"]]]
        finally:
            again.close()


def test_keyed_restore_a_carrier_under_another_problems_key_is_refused_by_name():
    with _port_brain() as (brain, _):
        _two(brain)
        carriers = brain._g9_carrier_map(brain._g9_actors)
        assert carriers["ii.xor"]["schema"] == "g9.posed.actor.shared.v1"
        assert [r["unit_id"] for r in carriers["ii.xor"]["units"]] == [0, 1, 2]  # segment only
        assert "~population" in carriers
        swapped = {**carriers, "ii.xor": carriers["ii.twin"], "ii.twin": carriers["ii.xor"]}
        actors, refused = brain._g9_restore_carriers(swapped)
        assert actors == {} and set(refused) == {"ii.xor", "ii.twin"}
        actors, refused = brain._g9_restore_carriers(carriers)  # control
        assert set(actors) == {"ii.xor", "ii.twin"} and refused == {}
        bad = copy.deepcopy(carriers)
        tree = bad["ii.xor"]["port"]["tree"]["attrs"]
        tree["pre"] = tree["pre"] + [None]  # an entry for a row the population lacks
        actors, refused = brain._g9_restore_carriers(bad)
        assert set(refused) == {"ii.xor"} and "lacks" in refused["ii.xor"]["reason"]


def test_a_damaged_population_carrier_refuses_the_whole_port_by_name():
    with _port_brain() as (brain, _):
        _two(brain)
        carriers = brain._g9_carrier_map(brain._g9_actors)
        carriers["~population"] = {**carriers["~population"], "schema": "g9.posed.population.v0"}
        actors, refused = brain._g9_restore_carriers(carriers)
        assert actors == {} and set(refused) == {"ii.xor", "ii.twin"}
        assert all("population carrier refused" in e["reason"] for e in refused.values())
        assert brain._g9_population is None
        brain._g9_actors, brain._g9_refused = actors, refused
        again = brain._g9_carrier_map(actors)  # the next save holds every carrier as it was
        assert {p: again[p] for p in carriers} == carriers and set(again) - set(carriers) == {
            "~refused"
        }


def test_split_a_damaged_actor_is_refused_alone_and_its_units_stay_frozen(monkeypatch):
    """Conditions 1, 2 and 4: damage ii.twin's carrier (solved, frozen). ii.twin is refused alone;
    ii.xor's held reads are byte-identical; ii.twin's units stay in the population and keep
    driving ii.xor's reads; the port read names the refusal; ii.twin cannot teach; every retire is
    refused; teaching ii.xor leaves ii.twin's frozen rows bit-identical. Installed the way the
    R2 rollback path installs a restored registry (`_g9_restore_carriers`)."""
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
    from snn_data_lake.substrate import home

    with _port_brain() as (brain, _):
        _, a, b = _two(brain, solve=False)
        _teach(brain, b, _twin_episode())
        frozen_b = b.freeze_set()
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.twin"})
        assert set(brain._g9_population.frozen_by["ii.twin"]) == set(frozen_b)
        held_a = _held(a)
        carriers = brain._g9_carrier_map(brain._g9_actors)
        carriers["ii.twin"]["units"][0]["threshold"] = 0.25
        brain._g9_actors, brain._g9_refused = brain._g9_restore_carriers(carriers)
        assert set(brain._g9_actors) == {"ii.xor"} and set(brain._g9_refused) == {"ii.twin"}
        a = brain._g9_actors["ii.xor"]
        assert [u.unit_id for u in a.units] == [0, 1, 2, 10, 11]
        assert _held(a) == held_a
        report = brain.posed_port_report()
        assert set(report["refused"]) == {"ii.twin"} and report["frozen_by"]["ii.twin"] == frozen_b
        with pytest.raises(PosedRefused, match="G9_ACTOR_REFUSED"):
            brain._g9_apply_source(
                {
                    "op": "teach",
                    "problem_id": "ii.twin",
                    "turns": [[t.text, t.role, t.label] for t in _twin_episode()],
                    "shifted_label": None,
                    "neuron_mask": [True] * 9,
                    "return_mask": [True] * 45,
                    "return_neutered": False,
                }
            )
        ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
        row = brain.retire_posed_unit("ii.xor", 0, ledger=ledger)
        assert row["kind"] == "retire_refused" and row["reason"] == "a posed actor is refused"
        idx = [k for k, r in enumerate(a.port.rows) if r["target"] in set(frozen_b)]
        w0 = _bits([a.port.weights[k] for k in idx])
        for _ in range(3):
            _teach(brain, a)
        assert _bits([a.port.weights[k] for k in idx]) == w0


def test_a_failed_event_after_a_deposit_leaves_the_population_bytes_unchanged(monkeypatch):
    """Condition 3: the deposit has happened (actor.apply returned) when the event fails; the
    rollback restores the learned half in place."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain, solve=False)
        before = _pop(brain)
        real = type(brain)._g9_publish_context
        deposited = []

        def boom(self, actor):
            deposited.append(_pop(self) != before)
            raise RuntimeError("after the deposit")

        monkeypatch.setattr(type(brain), "_g9_publish_context", boom)
        with pytest.raises(RuntimeError, match="after the deposit"):
            _teach(brain, b, _twin_episode())
        monkeypatch.setattr(type(brain), "_g9_publish_context", real)
        assert deposited == [True]  # the event did move the population before it failed
        assert _pop(brain) == before


def test_a_join_that_fails_after_the_append_rolls_the_population_back(monkeypatch):
    import snn_data_lake.readout.posed_problem as pp

    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        before, view = _pop_of(a), a.port.episode_state()
        n = len(_sources())

        def planted(before_state, population):
            raise PosedRefused("planted guard 2 failure")

        monkeypatch.setattr(pp, "population_prefix_holds", planted)
        with pytest.raises(PosedRefused, match="planted"):
            _bind_b(brain)
        assert len(_sources()) == n and brain._g9_population is None
        a = brain._g9_actors["ii.xor"]
        assert set(brain._g9_actors) == {"ii.xor"} and not a.shared
        assert _pop_of(a) == before and a.port.episode_state() == view


def _pop_of(actor):
    return json.dumps(actor.population.state(), sort_keys=True, default=repr)


def test_a_join_whose_units_fire_on_a_solved_problems_texts_is_refused_and_counted():
    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        before, n = _pop_of(a), len(_sources())
        from snn_data_lake.growth.growth_loop import Ledger

        real = Ledger.birth_records
        Ledger.birth_records = lambda self: {
            k: r for k, r in real(self).items() if r["problem_id"] == "ii.twin"
        }
        try:
            with pytest.raises(PosedRefused, match=r"fire on solved ii.xor.*session_only = 1"):
                _bind(brain, n=2, problem_id="ii.twin", first=10)  # the loud fixture units
        finally:
            Ledger.birth_records = real
        assert len(_sources()) == n and _pop_of(a) == before and brain._g9_population is None
        assert brain.posed_port_report()["bind_refused_not_silent_session_only"] == 1


def test_admission_on_a_shared_population_is_refused():
    """(Retire on the shared population is step 2d-ii: tests/test_multi_problem_port_2dii.py.)
    Shared-admit row (y) r1 (A+B 2026-12-07 08:35Z) lifted the blanket refusal: an admit on the
    shared population goes through its staged transaction (tests/test_g10_shared_admit.py). This
    helper's admit names the whole population as the actor's segment, so it is still refused,
    now by the segment rule, and still writes no row."""
    from test_g9_posed_actor import _admit

    with _port_brain() as (brain, _):
        ledger, a, _ = _two(brain, solve=False)
        n = len(_sources())
        with pytest.raises(PosedRefused, match="full actual segment differs from G7 ticket"):
            _admit(brain, ledger, a)
        assert len(_sources()) == n


def test_chat_publishes_the_operated_actors_segment_only():
    """Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no context to
    unnamed chat any more; the segment rule is read on the named chat-side read's context
    (`Brain._g9_actor_context`) of the actor each event operated, on the shared population. The
    actor is picked by name, so which actor chat follows is moot under P11b and not tested here;
    only the segment the context carries is (lens B re-check fold)."""
    from snn_data_lake.readout.posed_problem import actor_context

    def named(pid):
        assert brain.brain._ixn._g9_context is None  # P11b: the door published nothing
        return brain._g9_actor_context(brain._g9_actors[pid], actor_context)

    with _port_brain() as (brain, _):
        _, a, b = _two(brain, solve=False)
        context = named("ii.twin")
        assert context["problem_id"] == "ii.twin"
        assert [r["unit_id"] for r in context["units"]] == [10, 11]
        _teach(brain, a)
        context = named("ii.xor")
        assert [r["unit_id"] for r in context["units"]] == [0, 1, 2]
        assert {uid for uid, _ in context["afferents"]} <= {0, 1, 2}


def _replay_last_bind(brain, carriers, tamper):
    """The boot path on a throwaway home: the last journaled bind row is replayed onto a registry
    restored from `carriers` (taken before that bind) after `tamper(carriers)` damages it."""
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    event = [e for e in rows if e["kind"] == "posed_problem"][-1]
    assert json.loads(event["source"])["op"] == "bind"
    tamper(carriers)
    actors, brain._g9_refused = brain._g9_restore_carriers(carriers)
    brain._g9_replay_event(brain.brain._ixn, actors, event, False)
    return actors


def _damage_xor(carriers):
    carriers["ii.xor"]["units"][0]["threshold"] = 0.25


def test_replay_a_damaged_actor_then_a_valid_bind_row_refuses_that_actor_alone():
    """A+B 22:33Z fix (2): boot applies a recorded bind as decided at apply. ii.xor's carrier was
    healthy at the bind and is damaged NOW: ii.xor alone is refused (its units stay in the
    population, frozen), the later bind of aii joins as recorded, the home does not lock."""
    with _port_brain() as (brain, _):
        _two(brain)  # ii.xor solved + frozen, ii.twin joined
        carriers = brain._g9_carrier_map(brain._g9_actors)
        _bind_b(brain, problem_id="aii", first=20)
        actors = _replay_last_bind(brain, carriers, _damage_xor)
        assert set(actors) == {"ii.twin", "aii"} and set(brain._g9_refused) == {"ii.xor"}
        assert [u.unit_id for u in brain._g9_population.units] == [0, 1, 2, 10, 11, 20, 21]
        assert brain._g9_population.frozen_by["ii.xor"] == [0, 1, 2]


def test_replay_a_bind_whose_population_sits_in_a_damaged_carrier_refuses_the_new_actor_alone():
    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        carriers = brain._g9_carrier_map(brain._g9_actors)  # one actor: no population carrier
        _bind_b(brain)
        actors = _replay_last_bind(brain, carriers, _damage_xor)
        assert actors == {} and set(brain._g9_refused) == {"ii.xor", "ii.twin"}
        assert "held by a refused carrier: ii.xor" in brain._g9_refused["ii.twin"]["reason"]
        carriers = brain._g9_carrier_map(actors)  # the next boot refuses it again, by name
        assert brain._g9_restore_carriers(carriers)[0] == {}


def test_replay_a_bind_row_after_a_recorded_refusal_refuses_the_whole_boot():
    """The log's own order: the checkpoint's ledger already records ii.xor refused, and a bind row
    follows it. Apply never writes that, so the boot refuses whole."""
    with _port_brain() as (brain, _):
        _two(brain)
        carriers = brain._g9_carrier_map(brain._g9_actors)
        _damage_xor(carriers)
        brain._g9_actors, brain._g9_refused = brain._g9_restore_carriers(carriers)
        logged = brain._g9_carrier_map(brain._g9_actors)  # ~refused now records ii.xor
        assert "ii.xor" in logged["~refused"]
        brain._g9_refused = {}  # a bind row in the log as if written after that checkpoint
        _bind_b(brain, problem_id="aii", first=20)
        with pytest.raises(
            PosedRefused, match=r"bind row after the recorded refusal of \['ii.xor'\]"
        ):
            _replay_last_bind(brain, logged, lambda c: None)


def test_replay_population_in_a_damaged_carrier_with_units_admitted_before_the_second_bind():
    """B 22:57Z: the same case when ii.xor ADMITTED a unit before ii.twin's bind: the admitted
    unit sits in the damaged carrier too; ii.twin is refused alone, and again at the next boot."""
    from test_g9_posed_actor import _admit

    with _port_brain() as (brain, _):
        ledger, _, a = _bind(brain, n=3)
        _teach(brain, a)
        _admit(brain, ledger, a)
        a = brain._g9_actors["ii.xor"]
        assert [u.unit_id for u in a.units] == [0, 1, 2, 3]
        carriers = brain._g9_carrier_map(brain._g9_actors)
        _bind_b(brain)
        actors = _replay_last_bind(brain, carriers, _damage_xor)
        assert actors == {} and set(brain._g9_refused) == {"ii.xor", "ii.twin"}
        assert "held by a refused carrier: ii.xor" in brain._g9_refused["ii.twin"]["reason"]
        assert brain._g9_restore_carriers(brain._g9_carrier_map(actors))[0] == {}


def test_a_rollback_keeps_only_the_rows_with_activity_and_brings_back_every_bit():
    """A question's undo holds only the return rows with activity, not every row."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        _teach(brain, b, _twin_episode())
        before, snap = json.dumps(b.state_dict(), sort_keys=True, default=repr), b.snapshot()
        active = len(b.port.pre.items)
        assert snap["port"]["pre"].items == b.port.pre.items and active < len(b.port.rows)
        for _ in range(2):  # the same snapshot serves many reads in a row
            b.port.reset_context()
            b.port.pre[len(b.port.rows) - 1] = 3.0
            b.port.pending.append((0, 9.0))
            b.rollback(snap)
            assert json.dumps(b.state_dict(), sort_keys=True, default=repr) == before
        snap["port"]["pre"].n += 1  # a snapshot of another population
        with pytest.raises(ValueError, match="row the population lacks"):
            b.rollback(snap)


def test_a_trial_copy_hands_on_the_frozen_units_and_nothing_that_moves():
    """What was timed on a tuple of units holds for its copy; a lesson there puts in new units."""
    with _port_brain() as (brain, _):
        a, _ = _two(brain)[1:]
        live = brain._g9_population
        before = copy.deepcopy(live.state())
        actors, staged = brain._g9_copy_slice([a.factory["problem_id"]])
        (twin,) = actors.values()
        assert staged.units is live.units and twin.units is live.units
        assert staged.feed is not live.feed and staged.learned is not live.learned
        staged.units = tuple(u.silenced() for u in staged.units)
        staged.feed[0][0] += 1.0
        assert live.state() == before
