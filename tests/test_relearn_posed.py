"""LEARNED AGAIN (docs/handoff/relearn-1228/DESIGN-1229-r7.md): a solved problem whose saved reader
was refused at a restart is taught its journaled lessons again and swapped in. Constructed homes
only (seed 0); refused on the live home (RELEARN_LIVE). In the two-problem homes the fixture marks
its readers solved after a few lessons, so the check is planted there; the single-problem home is
learned and judged for real."""

import json
import threading

import pytest
from test_curiosity_pick import TWO, _arrive, _made, _nightly, small  # noqa: F401
from test_g5_correction import PID, _solved
from test_g9_posed_actor import _bind, _tamper_behaviour, _teach
from test_g10_alpha_route import Q
from test_g10_composite_port import _bind_q, _quiet_parts
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _bind_b, _pop, _two
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.growth.grower import SOLVE_SNAPSHOT_KIND
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.substrate import home

A, B = "ii.xor", "ii.twin"


def _again(brain, **kw):
    """The next boot of this home, in this process."""
    from snn_data_lake.engine.brain import make_brain

    if not getattr(brain, "_r2_draft_closed", False):
        _close_for_restart(brain)
    return make_brain(seed=0, persist=True, **kw)


def _refused(brain, pid, **kw):
    """The next boot, which refuses the saved reader of `pid`."""
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    _tamper_behaviour(pid)
    brain = _again(brain, **kw)
    assert list(brain._g9_refused) == [pid] and brain._r2_fault is None
    return brain


def _rows(pid):
    from snn_data_lake.substrate.learner_events import scan_learner_events

    events = scan_learner_events(("posed_problem",))[0]
    return [v for v in (json.loads(e["source"]) for e in events) if v["problem_id"] == pid]


def _ops(pid):
    return [v["op"] for v in _rows(pid)]


def _plant(monkeypatch, wrong=0):
    monkeypatch.setattr(pp, "relearn_check", lambda actor, *_: (32, wrong))


@pytest.fixture
def one():
    """One problem really learned (event.v3/vrls160), solved, and refused at the next boot."""
    with _private_brain() as (brain, _):
        actor = _solved(brain, PID, pp.READER_CODE_VRLS)
        was = (actor._learner_mark(), list(actor.port.weights), actor.teaches)
        brain = _refused(brain, PID)
        yield brain, was
        if not getattr(brain, "_r2_draft_closed", False):
            brain.close()


@pytest.fixture
def two(request):
    """Two problems in one shared population, both solved; the first, refused at the next boot."""
    with _port_brain() as (brain, _):
        late = getattr(request, "param", False)
        _, a, b = _two(brain, solve=not late)
        if late:  # lessons of the first problem on both sides of the second one's birth
            _teach(brain, a)
            brain._g9_apply_source({"op": "solved", "problem_id": A})
        else:
            _teach(brain, b)
        brain._g9_apply_source({"op": "solved", "problem_id": B})
        was = a._learner_mark()
        brain = _refused(brain, A, multi_problem_port=True)
        yield brain, was
        if not getattr(brain, "_r2_draft_closed", False):
            brain.close()


def test_it_comes_back_with_the_same_weights_and_survives_a_restart(one):
    brain, was = one
    kept = brain._g9_refused[PID]["carrier"]
    row = brain.relearn_posed(PID)
    actor = brain._g9_actors[PID]
    assert (actor._learner_mark(), list(actor.port.weights), actor.teaches) == was
    assert row["check"][0] == 0 and row["saved"][0] == row["saved"][1] > 0
    assert row["reader"] == was[0] and row["saved_was"] == row["saved"][0] and not brain._g9_refused
    assert home.load_state(f"posed_replaced.{PID}.{row['was']}.json") is not None and kept
    (mark,) = actor.factory["relearned"]
    assert brain.posed_port_report()["relearned"] == {PID: [mark]}
    with pytest.raises(PosedRefused, match="RELEARN_NOT_REFUSED"):
        brain.relearn_posed(PID)
    after = _again(brain)
    try:
        assert after._r2_fault is None and not after._g9_refused
        assert after._g9_actors[PID]._learner_mark() == was[0]
        assert after.posed_port_report()["relearned"] == {PID: [mark]}
    finally:
        after.close()


@pytest.mark.parametrize("two", [False, True], indirect=True)
def test_the_first_of_two_problems_is_learned_on_the_units_of_its_time(two, monkeypatch):
    """A 17:35Z point 1: its lesson rows name fewer return connections than there are today."""
    brain, was = two
    _plant(monkeypatch)
    masks = [len(pp.open_mask(v["return_mask"])) for v in _rows(A) if v["op"] == "teach"]
    assert min(masks) < len(brain._g9_population.learned.rows)
    before, other = _pop(brain), brain._g9_actors[B].state_dict()
    brain.relearn_posed(A)
    actor = brain._g9_actors[A]
    assert actor._learner_mark() == was and actor.population is brain._g9_population
    assert _pop(brain) == before and brain._g9_actors[B].state_dict() == other
    assert not brain._g9_population.judged  # the out-of-trial guard is on again
    assert brain._r2_fault is None


def test_a_failed_check_changes_nothing_and_is_not_asked_again(two, monkeypatch):
    brain, _ = two
    _plant(monkeypatch, wrong=3)
    before, entry = _pop(brain), json.dumps(brain._g9_refused[A], default=repr)
    with pytest.raises(PosedRefused, match="RELEARN_FAILED: ii.xor got 3 of 32"):
        brain.relearn_posed(A)
    assert _pop(brain) == before and json.dumps(brain._g9_refused[A], default=repr) == entry
    assert _ops(A)[-1] == "relearn_failed" and brain._r2_fault is None
    _plant(monkeypatch)
    with pytest.raises(PosedRefused, match="RELEARN_SAME_AGAIN"):
        brain.relearn_posed(A)
    after = _again(brain, multi_problem_port=True)
    try:  # the failed try is no event the kept carrier missed
        assert after._r2_fault is None and after._g9_refused[A]["skipped"] == 0
        monkeypatch.setattr(pp, "_source_receipt", lambda: {"another": "build"})
        assert after.relearn_posed(A)["failed_before"] == 1
    finally:
        after.close()


@pytest.mark.parametrize("loads", [False, True])
@pytest.mark.parametrize("later", [False, True])
def test_a_boot_from_a_save_before_the_row_refuses_only_this_problem(loads, later, monkeypatch):
    """B 17:32Z change 2, A 17:35Z point 2: also if the old carrier loads, and with a later bind."""
    with _port_brain() as (brain, _):
        _two(brain)
        brain._g9_apply_source({"op": "solved", "problem_id": B})
        assert brain._flush_interaction_learner()
        whole = home.load_state("interaction_learner.json")
        brain = _refused(brain, A, multi_problem_port=True)
        assert brain._flush_interaction_learner()  # the refusal itself is on record
        old = whole if loads else home.load_state("interaction_learner.json")
        _plant(monkeypatch)
        brain.relearn_posed(A)
        if later:
            _bind_b(brain, first=20, problem_id="i.S0C0")
        _close_for_restart(brain)
        assert home.save_state("interaction_learner.json", old)
        brain = _again(brain, multi_problem_port=True)
        assert brain._r2_fault is None and list(brain._g9_refused) == [A]
        assert ("i.S0C0" in brain._g9_actors) is later and B in brain._g9_actors
        assert brain._g9_refused[A]["skipped"] == 1
        brain.relearn_posed(A)  # and it can be learned again, beside the later problem
        assert not brain._g9_refused and _ops(A).count("relearn") == 2
        assert len(brain._g9_actors[A].factory["relearned"]) == 2
        brain.close()


def test_a_checkpoint_that_fails_after_the_row_closes_learning(one, monkeypatch):
    brain, _ = one
    with monkeypatch.context() as patch, pytest.raises(RuntimeError, match="was not written"):
        patch.setattr(brain, "_flush_interaction_learner", lambda: False)
        brain.relearn_posed(PID)
    assert brain._r2_fault["phase"] == "relearn" and _ops(PID)[-1] == "relearn"
    after = _again(brain)
    try:
        assert after._r2_fault is None and list(after._g9_refused) == [PID]
        assert after.relearn_posed(PID)["op"] == "relearn"
    finally:
        after.close()


def test_a_brain_that_changed_meanwhile_is_left_alone(two, monkeypatch):
    brain, _ = two  # chat may learn meanwhile (A 17:39Z change 2); the units may not

    def check(actor, *_):
        brain._g9_population.learned.weights[0] += 0.5
        return 32, 0

    monkeypatch.setattr(pp, "relearn_check", check)
    with pytest.raises(PosedRefused, match=r"RELEARN_MOVED: \['population'\]"):
        brain.relearn_posed(A)
    assert list(brain._g9_refused) == [A] and "relearn" not in _ops(A)


def test_a_swap_that_moves_the_live_units_ends_practice(two, monkeypatch):
    """F 19:01Z: no stop lies before it, so the try itself did it: a fault, not RELEARN_MOVED."""
    from snn_data_lake.instruments import shared_home

    brain, _ = two
    _plant(monkeypatch)

    def keep(pid, carrier):
        brain._g9_population.learned.weights[0] += 0.5

    monkeypatch.setattr(brain, "_relearn_keep", keep)
    monkeypatch.setattr(brain, "_append_budget", 1, raising=False)
    with pytest.raises(PosedRefused, match="RELEARN_SWAP"):
        shared_home.night_practice([], 0, relearn=True)(brain)
    assert list(brain._g9_refused) == [A] and "relearn" not in _ops(A)


def test_what_can_not_simply_be_repeated_is_refused_by_name(one, monkeypatch):
    brain, _ = one
    entry, real = brain._g9_refused[PID], brain._g9_refused
    for held in ({"unsynced": 1}, {"context": {"problem_id": PID}}):
        brain._g9_refused = {PID: {**entry, **held}}
        with pytest.raises(PosedRefused, match="RELEARN_CHAT_HELD"):
            brain.relearn_posed(PID)
    brain._g9_refused = real
    from snn_data_lake.substrate import learner_events

    scan, n = learner_events.scan_learner_events, len(_ops(PID))

    def other(kinds, keep):
        events, *rest = scan(kinds)
        last = json.loads(events[-1]["source"])
        assert last["op"] == "solved"
        source = json.dumps({**last, "op": "consolidate"})
        rows = map(keep, [*events, {**events[-1], "source": source}])
        return [r for r in rows if r is not None], *rest

    with monkeypatch.context() as patch:
        patch.setattr(learner_events, "scan_learner_events", other)
        with pytest.raises(PosedRefused, match="RELEARN_INSTALLED"):
            brain.relearn_posed(PID)
    assert len(_ops(PID)) == n and list(brain._g9_refused) == [PID]


def test_a_missing_shared_population_and_a_missing_carrier(two, monkeypatch):
    brain, _ = two
    _plant(monkeypatch)
    population = brain._g9_population
    brain._g9_population = None
    with pytest.raises(PosedRefused, match="RELEARN_POPULATION"):
        brain.relearn_posed(A)
    brain._g9_population = population
    brain._g9_refused[A]["carrier"] = None  # the first carrier held the units, so none was kept
    assert brain.relearn_posed(A)["was"] is None and A in brain._g9_actors


def test_a_row_that_is_being_saved_while_the_journal_is_read_is_not_missed(two, monkeypatch):
    """E and F, 2027-01-02: a row is marked just before it is saved. A read that starts between the
    two must not take the mark for a row that it has seen."""
    from snn_data_lake.substrate import home

    brain, _ = two
    _plant(monkeypatch, wrong=1)
    with pytest.raises(PosedRefused, match="RELEARN_FAILED"):
        brain.relearn_posed(A)
    failed = _rows(A)[-1]
    _plant(monkeypatch)
    monkeypatch.setattr(pp, "_source_receipt", lambda: {"another": "build"})
    save, real, reads = home.save_episode, brain._posed_rows, []
    marked, go = threading.Event(), threading.Event()

    def slow(*args, **kwargs):
        if threading.current_thread() is writer:
            marked.set()
            go.wait(3)
        return save(*args, **kwargs)

    def write():
        with brain._r2_lock:  # as every writer does
            brain._g9_mark_append({**failed, "problem_id": B})

    writer = threading.Thread(target=write)

    def posed_rows(*args):
        reads.append(len(real(*args)))
        if len(reads) == 1:
            writer.start()
            assert marked.wait(60)
        else:
            go.set()
        return real(*args)

    monkeypatch.setattr(home, "save_episode", slow)
    monkeypatch.setattr(brain, "_posed_rows", posed_rows)
    brain.relearn_posed(A)
    writer.join()
    assert reads == [reads[0], reads[0] + 1]


@pytest.mark.parametrize("grows", [1, 3])
def test_the_journal_is_read_row_by_row_without_the_lock(two, monkeypatch, grows):
    """A and B, 2027-01-02: what the rows keep. A posed row that came while the journal was read
    means that it is read again, never under the lock, and after three times it is given up."""
    from snn_data_lake.substrate import learner_events

    brain, _ = two
    for pid, other in ((A, B), (B, A)):
        rows = brain._posed_rows(pid)
        assert [json.loads(e["source"]) for e, v in rows if v["problem_id"] == pid] == _rows(pid)
        left = [v for _, v in rows if v["problem_id"] == other]
        kept = [v for v in _rows(other) if v["op"] != "teach"]
        assert [{**v, "factory": {}} if v["op"] == "bind" else v for v in kept] == left
        assert len(kept) < len(_rows(other))
    rests = []
    with monkeypatch.context() as patch:  # 250 rows
        row = {"event_id": "9-9", "kind": "posed_problem"}
        row["source"] = json.dumps({"op": "relearn_failed", "problem_id": "x"})
        patch.setattr(
            learner_events,
            "scan_learner_events",
            lambda kinds, keep: ([keep(row) for _ in range(250)],),
        )
        brain._posed_rows(A, lambda: rests.append(1))
    assert len(rests) == 2  # a stopping place at every hundredth row
    every = brain._posed_rows()  # without a name every lesson counts
    for pid in (A, B):
        assert [v["op"] for _, v in every if v["problem_id"] == pid] == _ops(pid)
    assert all(set(e) == {"event_id"} for e, v in every if v["op"] == "teach")
    _plant(monkeypatch, wrong=1)
    with pytest.raises(PosedRefused, match="RELEARN_FAILED"):
        brain.relearn_posed(A)
    failed = _rows(A)[-1]
    _plant(monkeypatch)
    monkeypatch.setattr(pp, "_source_receipt", lambda: {"another": "build"})
    real, reads, free = brain._posed_rows, [], []

    def try_lock():
        free.append(brain._r2_lock.acquire(blocking=False))
        if free[-1]:
            brain._r2_lock.release()

    def posed_rows(*args):
        other = threading.Thread(target=try_lock)
        other.start()
        other.join()
        reads.append(len(real(*args)))
        if len(reads) <= grows:
            brain._g9_mark_append({**failed, "problem_id": B})
        return real(*args)

    monkeypatch.setattr(brain, "_posed_rows", posed_rows)
    if grows == 3:
        with pytest.raises(PosedRefused, match="RELEARN_MOVED"):
            brain.relearn_posed(A)
        assert _rows(A)[-1] == failed and list(brain._g9_refused) == [A]
    else:
        assert brain.relearn_posed(A)["check"] == [0, 32]
    assert free == [True] * len(reads) and reads == [reads[0] + k for k in range(min(grows + 1, 3))]


def test_the_live_home_refuses(one, monkeypatch):
    brain, _ = one
    monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
    with pytest.raises(PosedRefused, match="RELEARN_LIVE"):
        brain.relearn_posed(PID)
    assert list(brain._g9_refused) == [PID]


def test_a_night_learns_one_refused_problem_and_nothing_else(monkeypatch):
    from types import SimpleNamespace

    from snn_data_lake.instruments import shared_home

    done = []
    brain = SimpleNamespace(
        _g9_port_mode=True,
        _append_budget=1,
        _g9_refused={"b": 1, "a": 1},
        relearn_posed=done.append,
        _relearn_moved={},
        _relearn_refused={},
        _g9_waiting=lambda: brain._g9_refused,  # none was set aside
    )
    monkeypatch.setattr(shared_home, "save_state", lambda *_: None)
    shared_home.night_practice([], 0, relearn=True)(brain)
    assert done == ["a"]

    def named(name):
        def relearn(pid):
            done.append(pid)
            if pid == "a":
                raise PosedRefused(f"RELEARN_{name}: no")

        return relearn

    brain.relearn_posed = named(
        "GROUP"
    )  # never learnable, so it may not hold up the others (F 17:57Z)
    shared_home.night_practice([], 0, relearn=True)(brain)
    assert done == ["a", "a", "b"]
    assert list(brain._relearn_refused) == ["a"]
    brain.relearn_posed = named("FAILED")  # its lessons ran: enough for one night, and no fault
    shared_home.night_practice([], 0, relearn=True)(brain)
    assert done == ["a", "a", "b", "a"]
    brain.relearn_posed = named("SAME_AGAIN")  # so the next night takes the next one
    shared_home.night_practice([], 0, relearn=True)(brain)
    assert done[4:] == ["a", "b"]
    brain._g9_refused = {"a": 1}
    brain.relearn_posed = named(
        "GROUP"
    )  # none left: the night says so, and the next one asks again
    shared_home.night_practice([], 0, relearn=True)(brain)
    assert brain._relearn_refused == {"a": "RELEARN_GROUP: no"}
    brain.relearn_posed = named("SWAP")  # today's brain may have changed: practice stops
    with pytest.raises(PosedRefused, match="SWAP"):
        shared_home.night_practice([], 0, relearn=True)(brain)
    with pytest.raises(RuntimeError, match="_g9_refused is set"):  # off, as before
        shared_home.night_practice([], 0)(brain)
    # what the living brain disturbed is no fault; after three nights in a row it holds up no other
    brain._g9_refused, brain.relearn_posed = {"b": 1, "a": 1}, named("MOVED")
    done.clear()
    for _ in range(3):
        shared_home.night_practice([], 0, relearn=True)(brain)
    assert done == ["a"] * 3 and len(brain._relearn_moved["a"]) == 3
    shared_home.night_practice([], 0, relearn=True)(brain)
    assert done[3:] == ["b"]
    brain._g9_refused, brain.relearn_posed = {"a": 1}, done.append
    shared_home.night_practice([], 0, relearn=True)(brain)
    assert not brain._relearn_moved


def test_an_exam_v2_problem_needs_three_of_four_with_the_fourth(two, monkeypatch):
    """B change 5: the attempts since the last new units, earlier ones judged where they ended."""
    brain, _ = two
    seen = []
    monkeypatch.setattr(pp, "growth_exam", lambda factory: "exam.v2")
    monkeypatch.setattr(pp, "exam_lessons", lambda factory: 1)
    monkeypatch.setattr(
        pp, "relearn_check", lambda actor, *_: seen.append(actor.teaches) or (32, 0)
    )
    with pytest.raises(PosedRefused, match=r"RELEARN_FAILED.*attempts right: \[True\]"):
        brain.relearn_posed(A)  # one lesson, so one attempt: never the four that the exam asks
    assert seen == [1] and _rows(A)[-1]["attempts"] == [True]


@pytest.mark.parametrize(
    ("wrong_at", "attempts", "passes"),
    [((2,), 4, True), ((1, 2), 4, False), ((4,), 4, False), ((4,), 5, True), ((5,), 5, False)],
)
def test_the_rule_of_exam_v2_decides_with_its_fifth_attempt(
    wrong_at, attempts, passes, monkeypatch
):
    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        for _ in range(attempts):
            _teach(brain, a)
        brain._g9_apply_source({"op": "solved", "problem_id": A})
        brain = _refused(brain, A, multi_problem_port=True)
        monkeypatch.setattr(pp, "growth_exam", lambda factory: "exam.v2")
        monkeypatch.setattr(pp, "exam_lessons", lambda factory: 1)
        monkeypatch.setattr(
            pp, "relearn_check", lambda actor, *_: (32, int(actor.teaches in wrong_at))
        )
        if passes:
            brain.relearn_posed(A)
        else:
            with pytest.raises(PosedRefused, match="RELEARN_FAILED"):
                brain.relearn_posed(A)
        want = [k not in wrong_at for k in range(1, attempts + 1)]
        assert _rows(A)[-1]["attempts"] == want and (A in brain._g9_actors) is passes
        brain.close()


def test_the_second_problem_hears_the_first_as_it_was(monkeypatch):
    """The first one's lessons are not repeated: its frozen connections get today's weights."""
    with _port_brain() as (brain, _):
        _, _, a = _bind(brain, n=3)
        for _ in range(4):
            _teach(brain, a)
        brain._g9_apply_source({"op": "solved", "problem_id": A})
        _, _, b = _bind_b(brain)
        _teach(brain, b)
        _teach(brain, b)
        brain._g9_apply_source({"op": "solved", "problem_id": B})
        was = b._learner_mark()
        brain = _refused(brain, B, multi_problem_port=True)
        rows, today = brain._posed_rows(B), brain._g9_population.state()
        got = []
        for given in (today, None):  # None: the control, start weights
            stand = brain._relearn_stand_in(brain._g9_birth_records())
            stand._relearn_lessons(B, rows, given)
            got.append(list(stand._g9_population.learned.weights))
        assert got[0] == today["learned"]["weights"] != got[1]
        _plant(monkeypatch)
        brain.relearn_posed(B)
        assert brain._g9_actors[B]._learner_mark() == was
        brain.close()


@pytest.mark.parametrize("moved", [False, True])
def test_a_solved_group_that_hears_it_is_asked_as_at_a_retire(moved, monkeypatch):
    from snn_data_lake.engine.brain import Brain

    real, asked = Brain._g9_composite_retire_check, []

    def check(self, cid, copies):
        asked.append((cid, self._r2_lock._is_owned(), real(self, cid, copies)[1]))
        return 1, ("composite held items changed", {}) if moved else None

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain)
        for pid in (A, B, Q):
            brain._g9_apply_source({"op": "solved", "problem_id": pid})
        brain = _refused(brain, A, multi_problem_port=True)
        _plant(monkeypatch)
        monkeypatch.setattr(Brain, "_g9_composite_retire_check", check)
        if moved:
            with pytest.raises(PosedRefused, match=r"answers changed: \['"):
                brain.relearn_posed(A)
            assert _rows(A)[-1]["groups"] == [Q]
        else:
            brain.relearn_posed(A)
        assert asked == [
            (Q, True, None)
        ]  # under the lock (F 17:57Z); the real check finds nothing changed
        brain.close()


@pytest.mark.parametrize("digest", ["x", "v2:x"])
def test_a_saved_text_that_was_right_at_the_solve_must_be_right_again(two, monkeypatch, digest):
    """A 17:39Z change 1: a later pose would refuse a home that lost one. Texts that were wrong at
    the solve are no bar: this fixture's reader has some of both. A snapshot taken while
    the problem was alone has another kind of digest, which an old one doesn't say, so nothing is
    said about it."""
    from snn_data_lake.growth.growth_loop import held_items
    from snn_data_lake.readout.taught_problems import PROBLEMS

    brain, _ = two
    _plant(monkeypatch)
    n = len(brain._g9_actors[B].saved_episodes())
    monkeypatch.setattr(brain, "_relearn_snapshots", lambda pid: ([True] * n, {digest}))
    with pytest.raises(PosedRefused, match="RELEARN_FAILED"):
        brain.relearn_posed(A)
    lost = _rows(A)[-1]["lost"]
    assert 0 < len(lost) <= n
    monkeypatch.setattr(pp, "_source_receipt", lambda: {"another": "build"})
    must = [k not in lost for k in range(n)]
    monkeypatch.setattr(brain, "_relearn_snapshots", lambda pid: (must, {digest}))
    row = brain.relearn_posed(A)
    assert row["saved"] == [n - len(lost), n] and row["same_as_solved"] is None
    assert row["saved_was"] == n - len(lost)  # the refused reader could still be read
    assert list(held_items(brain, PROBLEMS[A], 0)) == must


def test_the_grower_s_solve_snapshots_are_what_is_read(one):
    brain, _ = one
    assert brain._relearn_snapshots(PID) == ([], set())
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    for items, digest in (([True, False, False], "d1"), ([False, True, False], "d2")):
        ledger.record_event(
            {
                "kind": SOLVE_SNAPSHOT_KIND,
                "problem_id": PID,
                "items": items,
                "items_false": 2,
                "reader": "fixture",
                "digest": digest,
                "route": "loop",
                "max_abs_out": 0.0,
            }
        )
    assert brain._relearn_snapshots(PID) == ([True, True, False], {"d1", "d2"})


def test_a_picked_problem_is_judged_on_the_lessons_it_had(small, monkeypatch):  # noqa: F811
    """F 18:02Z: curiosity's picker taught it 26 of its 32 lessons; in a new process only its own
    binding says so. Grown by the loop, with its real solve snapshot; the exams are scripted."""
    with home.throwaway_home():
        brain = _made(None)
        try:
            _arrive(brain, TWO, 26)
            _nightly([TWO], grown=24)(brain)
            was = brain._g9_actors[TWO]._learner_mark()
            assert brain._flush_interaction_learner()
            _close_for_restart(brain)
            _tamper_behaviour(TWO)
            vars(tp.GS_PROBLEMS[TWO]).pop("_items", None)  # a new process has not met the picker
            brain = _made(None)
            assert list(brain._g9_refused) == [TWO]
            _plant(monkeypatch)
            row = brain.relearn_posed(TWO)
            assert row["saved"][1] == 26 and row["same_as_solved"] is True
            assert brain._g9_actors[TWO]._learner_mark() == was
        finally:
            brain.close()


def test_relearn_does_not_run_beside_the_limited_check():
    from snn_data_lake.instruments import shared_home

    with pytest.raises(ValueError, match="RELEARN_SAVED"):
        shared_home.night_practice([], 0, relearn=True, saved=True)
    shared_home.night_practice([], 0, relearn=True, saved=False)
