"""Out-of-trial deposit guard (G3 gap iii; out-of-trial-guard-HAZARDS-1228.md): outside a trial no
write may change a grown out weight that a solved problem relies on. One planted case per write
path; the control shows the weight moves with the guard taken out. Fixture units: nothing here is a
measurement."""

import ast
import copy
from dataclasses import replace
from pathlib import Path

import pytest
from test_g9_posed_actor import _bind, _teach
from test_g9_trial_door import _teach_value
from test_g10_alpha_route import Q
from test_g10_composite_port import _bind_q, _quiet_parts
from test_g10_unit_answer_path import _marked
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2di import _bind_b, _two
from test_r1_solved_line_set import _solve
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.growth.grown_cascade import Link
from snn_data_lake.readout.posed_problem import (
    GrownPopulation,
    PosedActor,
    PosedRefused,
    _with_units,
    _without,
    population_prefix_holds,
    sync_actor_context,
    unit_rows,
)

pytestmark = pytest.mark.pool

REFUSED = "OUT_OF_TRIAL_DEPOSIT"


def _off(monkeypatch):
    """The control: the build without the guard's one check."""
    monkeypatch.setattr(GrownPopulation, "refuse_deposit", lambda self, units, leaving=(): None)


def _outs(units):
    return {u.unit_id: tuple(float(v).hex() for v in u.out) for u in units}


def _moved(units, uid):
    """The same units with one out weight of `uid` moved."""
    return tuple(
        replace(u, out=(u.out[0] + 0.25 * u.sign, *u.out[1:])) if u.unit_id == uid else u
        for u in units
    )


def _context(brain, actor):
    from snn_data_lake.readout.posed_problem import actor_context

    return brain._g9_actor_context(actor, actor_context)


def _again(brain):
    """The home's next process: (brain, its units' out weights). The caller closes it."""
    from snn_data_lake.engine.brain import make_brain

    port = brain._g9_port_mode
    _close_for_restart(brain)
    again = make_brain(seed=0, persist=True, **({"multi_problem_port": True} if port else {}))
    assert again._r2_fault is None
    pop = again._g9_population or again._g9_actors["ii.xor"].population
    assert not pop.judged
    return again, _outs(pop.units)


# ---- path 1: the chat deposit's write-back ----------------------------------------------------


def test_path_1_a_chat_context_with_moved_weights_is_not_written_back(monkeypatch):
    """PR 171's output mask sits in `_g9_actor_context`; a context made another way skips it."""
    with _private_brain() as (brain, _):  # port off: there is no freeze set, only the solved mark
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        assert not actor.population.frozen
        ixn = brain.brain._ixn
        context = _context(brain, actor)
        context["units"] = unit_rows(_moved(actor.units, actor.units[0].unit_id))
        ixn._g9_context = context
        before = _outs(actor.units)
        with pytest.raises(PosedRefused, match=REFUSED):
            sync_actor_context(ixn, brain._g9_actors)
        assert _outs(actor.units) == before
        _off(monkeypatch)
        sync_actor_context(ixn, brain._g9_actors)
        assert _outs(actor.units) != before
        ixn._g9_context = None


def test_path_1_a_chat_turn_that_would_teach_a_solved_unit_is_refused_before_its_row():
    """After the append a refusal would latch all learning until a restart."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        assert brain._flush_interaction_learner()
        before, seq, ixn = _outs(actor.units), brain._r2_seq, brain.brain._ixn
        context = _context(brain, actor)
        ixn._g9_context = context
        brain.brain.teach("hello there", "GREET")  # masked, as PR 171 left it: accepted
        assert brain._r2_seq == seq + 1 and _outs(actor.units) == before
        context["out_eligible"] = [[True] * len(m) for m in context["out_eligible"]]  # PLANTED
        with pytest.raises(PosedRefused, match=REFUSED):
            brain.brain.teach("hello there", "GREET")
        assert brain._r2_seq == seq + 1 and brain._r2_fault is None
        ixn._g9_context = None
        brain.brain.teach("hello there", "GREET")  # learning goes on
        again, outs = _again(brain)
        try:
            assert outs == before
        finally:
            again.close()


# ---- path 2: a composite's own deposit --------------------------------------------------------


def _loud_composite(brain):
    """Q's unit 40 crosses on ii.xor's texts and Q joins first, so solving ii.xor freezes unit 40
    although it is Q's own unit; Q itself is unsolved."""
    a, b = _quiet_parts(brain)
    factory = _marked(brain)
    factory["units"][0]["w_in"] = [0.5] * 52
    q = _bind_q(brain, factory)
    _teach(brain, a)
    _solve(brain)
    q = brain._g9_actors[Q]
    assert 40 in q.population.frozen and q.reader.solved is None
    return q


def _q_value(q):
    turns = _teach_value(q)["turns"]
    return {**_teach_value(q), "part_turns": [[[t, r, None] for t, r, _ in turns]] * 2}


def test_path_2_a_live_composite_teach_on_a_frozen_unit_is_refused_before_the_append():
    with _port_brain() as (brain, _):
        q = _loud_composite(brain)
        before, rows, seq = _outs(q.population.units), len(_sources()), brain._r2_seq
        with pytest.raises(PosedRefused, match=REFUSED):
            brain._g9_apply_source(_q_value(q))
        assert _outs(q.population.units) == before
        assert len(_sources()) == rows and brain._r2_seq == seq and brain._r2_fault is None
        # still open, and no lesson was counted: the caller has the refusal by its name, each time
        assert q.reader.solved is None and q.teaches == 0
        with pytest.raises(PosedRefused, match="takes no lesson outside a trial and stays open"):
            brain._g9_apply_source(_q_value(q))
        again, outs = _again(brain)
        try:
            assert outs == before
            with pytest.raises(PosedRefused, match=REFUSED):  # and on after the boot
                again._g9_apply_source(_q_value(again._g9_actors[Q]))
        finally:
            again.close()


def test_path_2_control_without_the_guard_the_frozen_weight_moves(monkeypatch):
    with _port_brain() as (brain, _):
        q = _loud_composite(brain)
        before = _outs(q.population.units)
        with monkeypatch.context() as control:
            control.setattr(GrownPopulation, "guarded_ids", lambda self: frozenset())
            brain._g9_apply_source(_q_value(q))
        after = _outs(brain._g9_population.units)
        assert after[40] != before[40]
        assert {k: v for k, v in after.items() if k != 40} == {
            k: v for k, v in before.items() if k != 40
        }
        # path 8: a row an older build accepted replays with the guard in, and the brain boots
        again, outs = _again(brain)
        try:
            assert outs == after
        finally:
            again.close()


# ---- path 3: any write through the shared population ------------------------------------------


def test_path_3_another_actor_or_the_population_itself_cannot_move_a_frozen_weight(monkeypatch):
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)  # ii.xor solved (units 0-2); ii.twin unsolved (units 10, 11)
        pop, uid = brain._g9_population, a.units[0].unit_id
        assert uid in pop.frozen and 10 not in pop.frozen
        before, rows = _outs(pop.units), len(_sources())
        for holder in (a, b, pop):
            with pytest.raises(PosedRefused, match=REFUSED):
                holder.units = _moved(pop.units, uid)
            assert _outs(pop.units) == before and len(_sources()) == rows
        b.units = _moved(pop.units, 10)  # an unsolved problem's own unit still learns
        assert _outs(pop.units)[10] != before[10]
        a.units = tuple(u.silenced() for u in pop.units)  # path 10: `active` only, never `out`
        _off(monkeypatch)
        b.units = _moved(pop.units, uid)
        assert _outs(pop.units)[uid] != before[uid]


def test_path_3_a_guarded_unit_cannot_be_dropped_and_brought_back(monkeypatch):
    """Reviewers A and B: compared only over ids held before AND after, each write would pass."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        pop, uid = brain._g9_population, a.units[0].unit_id
        held, moved = pop.units, _moved(pop.units, uid)
        with pytest.raises(PosedRefused, match=REFUSED):
            b.units = tuple(u for u in held if u.unit_id != uid)
        assert pop.units is held
        _off(monkeypatch)
        b.units = tuple(u for u in held if u.unit_id != uid)
        b.units = moved
        assert _outs(pop.units) != _outs(held)


def test_path_3_the_solved_problems_own_units_are_held_outside_its_freeze_set_too():
    """The freeze set holds only the units that fire on the taught texts."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        pop, uid = brain._g9_population, a.units[0].unit_id
        pop.frozen_by, pop.frozen = {"ii.xor": []}, frozenset()  # PLANTED: none of them fires
        assert pop.guarded_ids() == set(a.segment_ids())
        with pytest.raises(PosedRefused, match=REFUSED):
            b.units = _moved(pop.units, uid)


@pytest.mark.parametrize("field", ["w_in", "threshold", "window", "sign", "pre", "depth", "chain"])
def test_path_3_the_whole_unit_is_held(field):
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        u = a.units[0]
        new = {"w_in": (u.w_in[0] + 1, *u.w_in[1:]), "threshold": u.threshold + 1}
        new |= {"window": u.window + 1, "sign": -u.sign, "depth": 1, "chain": 1}
        new["pre"] = (Link(1, 1, 0.5, 1, 10.0, 10.0),)
        with pytest.raises(PosedRefused, match=REFUSED):
            b.units = (replace(u, **{field: new[field]}), *a.units[1:])


# ---- path 4: appends --------------------------------------------------------------------------


def test_path_4_a_second_bind_that_moves_a_frozen_weight_is_refused(monkeypatch):
    """`_join` appends through the setter. PLANTED: the append also moves a held weight."""
    real = PosedActor._join

    def leaky(self, shared, attach):
        real(self, shared, attach)
        if not attach:
            shared.units = _moved(shared.units, 0)

    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        _solve(brain)
        before, rows = _outs(a.population.units), len(_sources())
        monkeypatch.setattr(PosedActor, "_join", leaky)
        with pytest.raises(PosedRefused, match=REFUSED):
            _bind_b(brain)
        assert _outs(brain._g9_actors["ii.xor"].units) == before
        assert "ii.twin" not in brain._g9_actors and len(_sources()) == rows


def test_path_4_guard_2_refuses_a_moved_out_weight_by_itself(monkeypatch):
    """The older check behind it, planted with this guard taken out."""
    with _port_brain() as (brain, _):
        _, a, _ = _two(brain)
        pop = brain._g9_population
        saved = copy.deepcopy(pop.state())
        population_prefix_holds(saved, pop)
        _off(monkeypatch)
        pop.units = _moved(pop.units, a.units[0].unit_id)
        with pytest.raises(PosedRefused, match="guard 2"):
            population_prefix_holds(saved, pop)


@pytest.mark.parametrize("build", ["with_units", "without"])
def test_paths_4_and_5_a_rebuilt_population_keeps_the_guard(build):
    """`_with_units` and `_without` make a NEW population: the old weights, and the guard on."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        pop, before = brain._g9_population, _outs(brain._g9_population.units)
        if build == "without":
            new = _without(pop, 11)
        else:
            unit = replace(pop.units[-1], unit_id=12)
            own = GrownPopulation.from_state(
                {**_without(_without(_without(_without(pop, 0), 1), 2), 10).state()}
            )
            own.units = (unit,)
            for r in own.learned.rows:
                r["target"] = 12
            for key in ("attachments",):
                for r in own.learned.factory[key]:
                    r["target"] = 12
            own.learned.factory["targets"] = [12]
            own.learned.factory["birth_rows"] = [
                [12, *p[1:]] for p in own.learned.factory["birth_rows"]
            ]
            new = _with_units(pop, own, [12])
        assert new is not pop and not new.judged
        assert all(_outs(new.units)[uid] == before[uid] for uid in pop.frozen)
        with pytest.raises(PosedRefused, match=REFUSED):
            new.units = _moved(new.units, a.units[0].unit_id)


@pytest.mark.parametrize("op", ["expanded", "retired"])
def test_paths_4_and_5_one_actors_own_restage_refuses_a_moved_weight(op, monkeypatch):
    """Port off: `expanded` and `retired` build a new actor from the factory. PLANTED: the factory's
    copy of a kept unit's out weight has moved."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        _teach(brain, actor)
        _solve(brain)
        kept = actor.units[0].unit_id
        actor.factory["units"] = unit_rows(_moved(actor.units, kept))
        born = brain._g9_birth_records()
        if op == "retired":
            with pytest.raises(PosedRefused, match="retire removes exactly the named unit"):
                actor.retired({"unit_id": actor.units[-1].unit_id}, born)
        else:
            monkeypatch.setattr(PosedActor, "admit_factory", lambda self, v, ids: self.factory)
            with pytest.raises(PosedRefused, match="cannot erase old learned outputs"):
                actor.expanded({}, born)


# ---- path 6: a trial, its commit, and the guard after it --------------------------------------


def _commit(brain, pid):
    body = {"problem_id": pid, "unit_ids": [10, 11], "epochs": 1, "solved": False, "report": {}}
    return brain._g9_trial_commit({**body, "held_gained": {}, "held_gained_then_lost": {}})


def test_path_6_a_trial_copy_may_move_it_and_the_guard_is_on_again_after_the_commit():
    """No op moves out weights in a trial today (a composite takes none, COMPOSITE_LIVE_ONLY), so
    the write on the copy is PLANTED."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        before, uid = _outs(brain._g9_population.units), a.units[0].unit_id
        brain._g9_trial_open("ii.twin")
        copy_ = brain._g9_trial["population"]
        assert copy_.units is brain._g9_population.units  # one tuple of frozen units
        copy_.units = _moved(copy_.units, uid)
        assert _outs(copy_.units) != before == _outs(brain._g9_population.units)
        brain._g9_trial_discard()
        brain._g9_trial_open("ii.twin")
        brain._g9_trial_apply(_teach_value(b))
        _commit(brain, "ii.twin")
        pop = brain._g9_population
        assert pop is not b.population and _outs(pop.units) == before and not pop.judged
        with pytest.raises(PosedRefused, match=REFUSED):
            pop.units = _moved(pop.units, uid)
        again, outs = _again(brain)
        try:
            assert outs == before
        finally:
            again.close()


def test_a_solved_unit_left_switched_off_is_refused_at_the_next_live_event():
    """Reviewer B: `active` passes the setter, for silenced reads; left off, answers change."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        pop, held, seq = brain._g9_population, brain._g9_population.units, brain._r2_seq
        pop.units = tuple(u.silenced() if u.unit_id == 0 else u for u in held)
        with pytest.raises(PosedRefused, match=r"OUT_OF_TRIAL_SILENCED: unit\(s\) \[0\]"):
            _teach(brain, b)
        assert brain._r2_seq == seq and brain._r2_fault is None
        brain._g9_silenced_here = frozenset({0})  # G10's 13b named it, on a discarded copy
        _teach(brain, b)
        brain._g9_silenced_here = frozenset({1})
        with pytest.raises(PosedRefused, match=r"OUT_OF_TRIAL_SILENCED: unit\(s\) \[0\]"):
            _teach(brain, b)
        brain._g9_silenced_here = frozenset()
        pop.units = held
        _teach(brain, b)


def test_an_install_that_forgets_the_guard_is_refused_at_the_next_live_event(monkeypatch):
    from snn_data_lake.engine.brain import Brain

    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        monkeypatch.setattr(Brain, "_g9_guard", staticmethod(lambda actors: None))  # PLANTED
        brain._g9_trial_open("ii.twin")
        brain._g9_trial_apply(_teach_value(b))
        _commit(brain, "ii.twin")
        assert brain._g9_population.judged
        seq = brain._r2_seq
        with pytest.raises(PosedRefused, match="OUT_OF_TRIAL_GUARD_OFF"):
            _teach(brain, brain._g9_actors["ii.twin"])
        with pytest.raises(PosedRefused, match="OUT_OF_TRIAL_GUARD_OFF"):
            brain.brain.teach("hello there", "GREET")
        assert brain._r2_seq == seq and brain._r2_fault is None


@pytest.mark.parametrize("op", ["admit", "retire"])
def test_paths_4_and_5_the_swap_is_checked_before_the_append(op, monkeypatch):
    """PLANTED: the judged staged registry holds a moved weight of a solved unit."""
    import test_g10_shared_admit as shared
    from test_multi_problem_port_2dii import _grower

    from snn_data_lake.engine.brain import Brain

    name = f"_g9_population_{op}"
    real = getattr(Brain, name)

    def leaky(self, actors, *args):
        staged, pop = real(self, actors, *args)
        with pop.judging():
            pop.units = _moved(pop.units, 0)
        return staged, pop

    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        before, rows = _outs(brain._g9_population.units), len(_sources())
        shared._live_true(monkeypatch)
        monkeypatch.setattr(Brain, name, leaky)
        with pytest.raises(PosedRefused, match=REFUSED):
            if op == "admit":
                value, ticket = shared._value_and_ticket(brain, "ii.twin", shared._unit(12))
                brain._g9_apply_source(value, ticket=ticket)
            else:
                brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert _outs(brain._g9_population.units) == before and len(_sources()) == rows
        assert brain._r2_fault is None


def test_a_failed_event_puts_the_guard_back_on():
    """`_r2_restore` installs actors made from their carriers."""
    with _port_brain() as (brain, _):
        _, a, _ = _two(brain)
        ixn = brain.brain._ixn
        brain._r2_restore(ixn, brain._r2_snapshot(ixn))
        pop = brain._g9_population
        assert brain._g9_actors["ii.xor"].population is pop and not pop.judged
        with pytest.raises(PosedRefused, match=REFUSED):
            pop.units = _moved(pop.units, a.units[0].unit_id)


def test_path_13_a_restored_copy_may_be_written_and_the_live_one_stays():
    """What the mask search does (g6_posed_binding.py): out weights set to zero on a copy."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        before = _outs(actor.units)
        held = PosedActor.restore(
            actor.state_dict(), brain._g9_birth_records(), brain._reservoir_of
        )
        held.units = _moved(held.units, held.units[0].unit_id)
        assert _outs(held.units) != before == _outs(actor.units)
        assert "judged" not in str(actor.state_dict())


# ---- the list is complete ---------------------------------------------------------------------

SRC = Path(__file__).resolve().parents[1] / "src" / "snn_data_lake"

#: every place in src/ that sets a `.units`, `._units` or `.population` attribute, or calls
#: `replace(..., out=...)`.
#: A new one belongs in out-of-trial-guard-HAZARDS-1228.md with a case above, then here.
LISTED = {
    "engine/brain.py": {"Brain._g9_copy_slice"},  # 6: a trial's copy takes the live, equal tuple
    "readout/posed_problem.py": {
        "GrownPopulation.__init__",  # empty
        "GrownPopulation.units",  # the guard itself
        "GrownPopulation.from_state",  # a new object
        "GrownPopulation.restore_in_place",  # 7
        "_without",  # 5: checked at the swap
        "_with_units",  # 4: checked at the swap
        "PosedActor.__init__",  # a new object
        "PosedActor._join",  # 4; also takes the shared population for its own (a new actor)
        "PosedActor.rollback",  # 7
        "PosedActor._out_deposit",  # 2
        "PosedActor._effect",  # 10
        "PosedActor.restore",  # 8, 13: a copy
        "PosedActor.read_pair",  # silenced units for one held read, put back in its `finally`
        "sync_actor_context",  # 1
        "grown_out_deposit",  # 1, 2: returns units, its two callers write them
    },
    # 13: the trial's copy takes the live population's tuple, and only when both are equal
    "engine/brain.py": {"Brain._g9_copy_slice"},
    # 13: a staged unit appended for one read and taken off again
    "growth/growth_loop.py": {"witness_column", "staged_pair_dphi"},
    # not a population: unit values before an admission
    "growth/column_batch.py": {"as_column"},
    "growth/grown_code.py": {"apply_unit_row"},
    # 13: restored copies and learners of their own
    "instruments/capacity_family.py": {"witness"},
    "instruments/g10_shared_weights.py": {"witness_full", "install_pc", "pr2_clip"},
    "instruments/g11_cost.py": {"add_units"},  # a throwaway brain, for measuring
    "instruments/g4_t2_cascade.py": {
        "Sources.__init__",
        "O2Gate.__init__",  # another `units`: the credit gate's own trace per unit id, no weights
    },
    "instruments/g6_posed_binding.py": {"PosedReader._stage"},
    "instruments/growth_campaign.py": {"c16g_units"},
    # 13: a discarded exam copy; carried units go silent (`active`), no out weight changes
    "instruments/engine_generation.py": {"silence_carried"},
    "instruments/joint_mask_search.py": {"SolvedMaskProblem._masked"},
    # the units whose cells step through one episode: read, never written back
    "growth/neuron_zoo.py": {"MemoryCells.__init__"},
    # a copy for one held read, with the units it hears and no other
    "readout/saved_reads.py": {"on_own_units"},
    # another `units`: not grown units
    "plasticity/competitive_learning.py": {"CompetitiveLearner.__init__"},
}


def _writers(tree):
    """Qualified names of the functions that write a unit's out weights, by the two shapes above."""
    found = set()

    def flat(target):
        if isinstance(target, (ast.Tuple, ast.List)):
            for t in target.elts:
                yield from flat(t)
        else:
            yield target

    def walk(node, name):
        for child in ast.iter_child_nodes(node):
            inner = name
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                inner = f"{name}.{child.name}" if name else child.name
            targets = []
            if isinstance(child, ast.Assign):
                targets = child.targets
            elif isinstance(child, (ast.AugAssign, ast.AnnAssign)):
                targets = [child.target]
            for t in (t for top in targets for t in flat(top)):
                if isinstance(t, ast.Attribute) and t.attr in ("units", "_units", "population"):
                    found.add(name)
            if (
                isinstance(child, ast.Call)
                and getattr(child.func, "id", getattr(child.func, "attr", None))
                in ("replace", "setattr", "__setattr__")
                and (
                    any(k.arg == "out" for k in child.keywords)
                    or any(
                        isinstance(a, ast.Constant) and a.value in ("units", "_units", "out")
                        for a in child.args
                    )
                )
            ):
                found.add(name)
            walk(child, inner)

    walk(tree, "")
    return found


def test_census_every_writer_of_out_weights_in_src_is_listed():
    found = {
        p.relative_to(SRC).as_posix(): w
        for p in sorted(SRC.rglob("*.py"))
        if (w := _writers(ast.parse(p.read_text(encoding="utf-8"))))
    }
    assert found == LISTED


def test_census_sees_a_planted_writer():
    planted = (
        "class A:\n def f(self, p):\n  p.population.units = ()\n"
        "def g(u):\n return replace(u, out=())\ndef h(a, b):\n a.population = b\n"
    )
    assert _writers(ast.parse(planted)) == {"A.f", "g", "h"}
