"""Grown units join the shared pool in a test brain (docs/handoff/JOIN-TEST-BRAIN-DESIGN-1228.md r2,
signed by A and B). Eight taught and eight exam texts per problem and scripted exams, as
test_g3_shared_home: these check the bookkeeping, not learning. Throwaway homes, an exposed seed."""

import copy

import numpy as np
import pytest
from test_g3_shared_home import FOUR, ONE, SEED, TWO, _answers, _script, _small, _solve_first

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home


@pytest.fixture
def solved(monkeypatch):
    """A brain that solved ONE with nine units."""
    _small(monkeypatch)
    with home.throwaway_home():
        brain = gc.make(SEED)
        sh.mark(brain.grower.ledger)
        _solve_first(brain, monkeypatch)
        try:
            yield brain
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()


def _reboot(brain):
    assert brain._flush_interaction_learner() and not brain._g9_refused
    brain.close()
    return gc.make(SEED)


def _kinds(brain, kind):
    return [r for r in brain.grower.ledger.events() if r.get("kind") == kind]


def _start_weights(brain):
    """The first 256 start weights of every label neuron of TWO's reader."""
    reader = pp.PosedActor(sh._start_factory(brain, TWO, SEED)[0], {}, brain._reservoir_of).reader
    return [list(n.w[:256]) for n in reader.learner.neurons]


def test_one_unit_per_distinct_input_joins_and_no_answer_changes(solved):
    before, actor = _answers(solved, ONE), solved._g9_actors[ONE]
    feed = copy.deepcopy(actor.feed)
    inputs = {}
    for u in sorted(actor.units, key=lambda u: u.unit_id):
        inputs.setdefault(tuple(w / u.threshold for w in u.w_in), []).append(u.unit_id)
    row = sh.join_solved(solved, ONE, SEED)
    first = sorted(ids[0] for ids in inputs.values())
    assert row["joined"] == first and row["held"] == [] and row["arm"] == "joined"
    assert row["skipped"] == sorted(i for ids in inputs.values() for i in ids[1:])
    assert solved.reservoir.n == 256 + len(first)
    assert solved.reservoir._unit_ids == {256 + k: u for k, u in enumerate(first)}
    assert actor.feed == feed and solved._r2_fault is None  # the unit still serves its own problem
    assert _answers(solved, ONE) == before
    assert row["rate"] == row["grown_rate"] and 0.0 < row["rate"] < 1.0
    again = sh.join_solved(solved, ONE, SEED)  # an input with a live joined unit joins once
    assert again["joined"] == [] and solved.reservoir.n == 256 + len(first)
    assert again["skipped"] == sorted(u.unit_id for u in actor.units)
    brain = _reboot(solved)
    try:
        assert brain._r2_fault is None and brain.reservoir.n == 256 + len(first)
        assert _answers(brain, ONE) == before
    finally:
        brain.close()


def test_a_unit_that_changed_on_its_way_is_held_and_nothing_joins(solved, monkeypatch):
    """Check (a): a wrong row fires on other taught sentences than the unit did."""
    real = fr.inherited_encoder_row
    monkeypatch.setattr(fr, "inherited_encoder_row", lambda u, pool: -real(u, pool))
    row = sh.join_solved(solved, ONE, SEED)
    assert row["joined"] == [] and row["held"] and solved.reservoir.n == 256
    holds = _kinds(solved, "join_hold")
    assert [r["unit_id"] for r in holds] == row["held"]
    assert all("the unit as grown" in r["lost"] for r in holds)
    assert not _kinds(solved, "join") and solved._r2_fault is None


def test_a_join_that_brings_a_corrected_answer_back_is_held(solved, monkeypatch):
    """The join judges by the newest answer. By the first one, the loss would count as a gain."""
    actor, who = solved._g9_actors[ONE], {"teacher": "test:join", "time": "2026-12-28T06:00:00Z"}
    for turns in actor.saved_episodes():
        old = actor.read_held(turns)
        new = next(x for x in actor.reader.labels if x != old)
        if solved.correct_posed(ONE, turns, new, **who)["op"] == "correct":
            break
    else:
        pytest.fail("no saved answer could be corrected")
    actor, real = solved._g9_actors[ONE], pp.PosedActor.read_held

    def planted(self, asked, *, pool=None, **kw):
        if asked == turns and pool is not None and pool.n > 256:
            return old
        return real(self, asked, pool=pool, **kw)

    with monkeypatch.context() as m:
        m.setattr(pp.PosedActor, "read_held", planted)
        row = sh.join_solved(solved, ONE, SEED)
    assert row["joined"] == [] and row["held"] and solved.reservoir.n == 256
    holds = _kinds(solved, "join_hold")
    assert holds and all(set(r["lost"]) == {ONE} and len(r["lost"][ONE]) == 1 for r in holds)
    assert actor.read_held(turns) == new


def test_a_change_that_raises_after_its_rows_are_saved_is_still_taken_up(solved, monkeypatch):
    """Learning stays open, so solved readers and held grid readers go on with the grown pool."""
    before, real, bound = _answers(solved, ONE), fr.join_sleep_batch, []

    def late(*a, **kw):
        real(*a, **kw)
        raise RuntimeError("after the joins")

    monkeypatch.setattr(fr, "join_sleep_batch", late)
    monkeypatch.setattr(solved, "rebind_grid_held", bound.append)
    with pytest.raises(RuntimeError, match="after the joins"):
        sh.join_solved(solved, ONE, SEED)
    assert solved.reservoir.n > 256 and solved._r2_fault is None and bound == [None]
    _script(monkeypatch, sh.pose(solved, TWO, SEED), [*FOUR, "pass"])
    assert solved.grower.run(TWO).state == "SOLVED" and _answers(solved, ONE) == before


def test_an_open_problem_and_an_open_reader_let_nothing_join(solved, monkeypatch):
    loop = sh.pose(solved, TWO, SEED)
    _script(monkeypatch, loop, FOUR)
    with pytest.raises(ValueError, match="JOIN_UNSOLVED"):
        sh.join_solved(solved, TWO, SEED)
    with pytest.raises(fr.JoinWaits, match=TWO):
        sh.join_solved(solved, ONE, SEED)
    assert solved.reservoir.n == 256 and not _kinds(solved, "join")
    assert not _kinds(solved, sh.JOIN_KIND) and solved._r2_fault is None


def test_the_shuffled_twin_joins_as_many_units_made_for_other_words(solved):
    """Each is a unit growth's own rule makes for other words, which stand together in as many
    taught sentences as the real ones do; never a real set, no set twice."""
    before, actor = _answers(solved, ONE), solved._g9_actors[ONE]
    row = sh.join_solved(solved, ONE, SEED, shuffled=True)
    assert row["arm"] == "shuffled" and row["joined"] and row["held"] == []
    units = {u.unit_id: u for u in actor.units}
    problem = tp.GS_PROBLEMS[ONE]
    together = [
        {_place(w) for w in tp.combo_text(tp.GS, i).split()} for i in problem.items(SEED, "teach")
    ]
    real = {tuple(np.flatnonzero(u.w_in).tolist()) for u in units.values()}
    drawn = []
    for i, uid in sorted(solved.reservoir._unit_ids.items()):
        new = solved.reservoir.w_in[i]
        places = tuple(np.flatnonzero(new).tolist())
        assert len(places) == np.count_nonzero(units[uid].w_in) and places not in real
        times = [sum(set(p) <= t for t in together) for p in (places, *real)]
        assert min(times[1:]) <= times[0] <= max(times[1:])
        drawn.append(list(places))
    assert len(set(map(tuple, drawn))) == len(drawn) and _answers(solved, ONE) == before
    assert row["places"] == drawn and row["draw"] == f"join.shuffled:{SEED}"  # printed
    assert row["rate"] == row["grown_rate"] > 0.0  # check (a) holds for this arm too


def _place(word):
    from snn_data_lake.readout.inseparable_problem import _bucket

    return _bucket(word)


def test_the_next_reader_is_born_with_the_joined_lines_and_learns_on_them(solved, monkeypatch):
    start = _start_weights(solved)
    alone = sh._start_factory(solved, TWO, SEED)[0]
    assert "pool_lines" not in alone  # no join: today's factory, field for field
    _, law = _law(solved)
    ids = sh.join_solved(solved, ONE, SEED)["joined"]
    assert _start_weights(solved) == start  # the born lines start as without a join
    before = _answers(solved, ONE)
    loop = sh.pose(solved, TWO, SEED)
    _script(monkeypatch, loop, [*FOUR, "pass"])
    actor = solved._g9_actors[TWO]
    assert actor.factory["pool_lines"] == ids and actor.reader.born == 256
    assert actor.reader.learner.n_in == 256 + len(ids)
    assert actor.reader.joined == [[u, "live"] for u in ids]
    columns, law_now = _law(solved)
    assert law_now["pool_fingerprint"] != law["pool_fingerprint"]
    assert columns == _law(solved)[0] and len(next(iter(columns.values()))["feed"]) == 256
    assert solved.grower.run(TWO).state == "SOLVED"
    actor = solved._g9_actors[TWO]
    born = actor.segment_units()
    assert born and len(actor.feed) == 256  # units grew on the wider pool
    heard = np.array([n.w[256:] for n in actor.reader.learner.neurons])
    fresh = pp.PosedActor(alone | {"pool_lines": ids}, {}, solved._reservoir_of).reader.learner
    assert np.any(heard != np.array([n.w[256:] for n in fresh.neurons]))  # a joined line learned
    assert actor.reader.solved["joined"] == [[u, "live"] for u in ids]
    assert _answers(solved, ONE) == before
    want = _answers(solved, TWO)
    brain = _reboot(solved)
    try:
        assert brain._r2_fault is None and not brain._g9_refused
        assert _answers(brain, ONE) == before and _answers(brain, TWO) == want
        assert brain._g9_actors[TWO].reader.solved == actor.reader.solved
    finally:
        brain.close()


def _law(brain):
    loops = {str(k): {"feed": None, "return": []} for k in range(9)}
    return fr.apply_feed_law(
        brain.reservoir, SEED, TWO, gc.BATCH, loops, name="join_law_ordinal.v3"
    )


def test_a_join_moves_no_later_feed_column(solved):
    columns = _law(solved)[0]
    assert sh.join_solved(solved, ONE, SEED)["joined"]
    assert _law(solved)[0] == columns


def test_an_open_reader_on_a_grown_pool_goes_on_after_a_restart(solved, monkeypatch):
    ids = sh.join_solved(solved, ONE, SEED)["joined"]
    loop = sh.pose(solved, TWO, SEED)
    _script(monkeypatch, loop, [*FOUR])
    episode = tp.GS_PROBLEMS[TWO].teach_epochs(SEED, 1)
    actor = solved._g9_actors[TWO]
    for i, e in enumerate(next(iter(episode))):
        solved.learn_part_d_episode(
            TWO,
            e,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
            return_neutered=False,
        )
        if i == 3:
            break
    want = actor.reader.learner._snapshot()
    brain = _reboot(solved)
    try:
        assert not brain._g9_refused and brain._r2_fault is None
        reader = brain._g9_actors[TWO].reader
        assert reader.learner._snapshot() == want and reader.joined == [[u, "live"] for u in ids]
    finally:
        brain.close()


def test_a_reader_born_with_joined_lines_refuses_to_widen(solved, monkeypatch):
    """Its restore wants exactly the lines of its pose, so a join that would add one is refused in
    the dry run, before anything is written. Only reachable once R2_LIVE is on (batch 17's join of
    PRs 223 and 233)."""
    sh.join_solved(solved, ONE, SEED)
    sh.pose(solved, TWO, SEED)
    monkeypatch.setattr(pp, "R2_LIVE", True)
    reader = solved._g9_actors[TWO].reader
    lines = [list(row) for row in reader.joined]
    with pytest.raises(pp.PosedRefused, match="widen: no block-form widening"):
        reader.widen_for_join(10**6, ONE, dry=True)
    assert reader.given and reader.joined == lines


def test_no_reader_hears_one_unit_twice(solved):
    ids = sh.join_solved(solved, ONE, SEED)["joined"]
    actor = solved._g9_actors[ONE]
    factory = copy.deepcopy(actor.factory) | {"pool_lines": ids[:1]}
    with pytest.raises(pp.PosedRefused, match="HEARD_TWICE"):
        pp.PosedActor(factory, solved._g9_birth_records(), solved._reservoir_of)
    # a feed column that a scope would open to a reader already on the pool's lines
    sh.pose(solved, TWO, SEED)
    people = solved._g9_population
    scopes = dict(people.scopes)
    people.scopes[ids[0]] = tuple(sorted((ONE, TWO)))
    try:
        with pytest.raises(pp.PosedRefused, match="HEARD_TWICE"):
            solved._g9_actors[TWO].check_heard_once()
    finally:
        people.scopes = scopes
    solved._g9_actors[TWO].check_heard_once()


def test_a_unit_with_a_live_pool_line_is_not_retired_and_not_let_go(solved, monkeypatch):
    ids = sh.join_solved(solved, ONE, SEED)["joined"]
    ledger = solved.grower.ledger
    got = solved.retire_posed_unit(ONE, ids[0], ledger=ledger)
    assert got["reason"].startswith("JOINED: ") and ids[0] in solved._g9_actors[ONE].segment_ids()
    loop = sh.pose(solved, TWO, SEED)
    _script(monkeypatch, loop, [*FOUR, "pass"])
    assert solved.grower.run(TWO).state == "SOLVED"

    def leave(pool, ledger):
        return fr.leave_joined_unit(
            pool,
            ids[0],
            ledger,
            pool_tag="brain.reservoir",
            read_held=lambda p, left: {ONE: (True,), TWO: (True,)},
            readers=pp.pool_readers(solved),
        )

    with pytest.raises(ValueError, match="HEARD: .*" + TWO):
        solved.change_reservoir(leave)
    assert not _kinds(solved, "leave") and solved._r2_fault is None


def test_an_admission_on_another_pool_than_the_law_was_drawn_on_is_refused(solved, monkeypatch):
    """Owed since 2026-12-05: the feed law's pool is checked at every admission too."""
    loop = sh.pose(solved, TWO, SEED)
    _script(monkeypatch, loop, [*FOUR, "pass"])
    real = type(loop.learner).admit

    def moved(self, units, labels, ticket):
        with monkeypatch.context() as m:
            m.setattr(solved.reservoir, "params_fingerprint", lambda: 1)
            return real(self, units, labels, ticket)

    monkeypatch.setattr(loop.learner, "admit", moved.__get__(loop.learner))
    with pytest.raises(pp.PosedRefused, match="FEED_LAW_POOL"):
        solved.grower.run(TWO)
    assert not solved._g9_actors[TWO].segment_units()


def test_pool_lines_are_for_the_one_tick_event_reader_only(solved):
    ids = sh.join_solved(solved, ONE, SEED)["joined"]
    factory = sh._start_factory(solved, TWO, SEED)[0]
    assert factory["pool_lines"] == ids
    for bad in ([], ids[::-1] if len(ids) > 1 else [-1], [ids[0], ids[0]], ["a"]):
        with pytest.raises(pp.PosedRefused, match="pool_lines"):
            pp.PosedActor({**factory, "pool_lines": bad}, {}, solved._reservoir_of)
    old = {k: v for k, v in factory.items() if k != "reader_code"}
    with pytest.raises(pp.PosedRefused, match="pool_lines"):
        pp.PosedActor(old, {}, solved._reservoir_of)
