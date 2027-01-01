"""Giving a solved problem's set of grown units to a new problem
(specs/022-unified-brain-arc/evidence/g10-set-grant-DESIGN-1224.md, sections 3, 4 and 6 with 14.1).
The numbers are its section 8's. Planted sets on throwaway homes and an exposed fixture seed only:
nothing here is a measurement."""

import copy
import hashlib
import json
import shutil
from contextlib import contextmanager
from dataclasses import replace

import pytest
from test_g3_shared_home import FOUR, ONE, SEED, TWO, _answers, _script, _small
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth.grower import TaughtRefused
from snn_data_lake.growth.grown_cascade import Link
from snn_data_lake.instruments import g5_readout_cells as cells
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

THREE = "gs.t2.p4.2"


def _ids(brain, pid):
    return brain._g9_actors[pid].segment_ids()


def _gift(brain, p=ONE, **changed):
    value = {
        "op": "grant",
        "problem_id": TWO,
        "from": p,
        "unit_ids": sorted(_ids(brain, p)),
        "v": 1,
    }
    return {**value, **changed}


def _grow(monkeypatch, loop):
    """TWO grows with no step before it, which test_g10_set_steps.py shows is refused."""
    _script(monkeypatch, loop, [*FOUR, "pass"])
    loop.steps = None
    monkeypatch.setattr(loop.learner, "sets_tried", lambda ledger: None)
    monkeypatch.setattr(loop.learner, "step_zero_real", lambda: None)


def _digest(tree):
    return hashlib.sha256(json.dumps(tree, sort_keys=True, default=repr).encode()).hexdigest()


@pytest.fixture(scope="module")
def start(tmp_path_factory):
    """A closed home whose brain solved ONE and THREE with nine units each, and no offer record."""
    m = pytest.MonkeyPatch()
    kept = str(tmp_path_factory.mktemp("set_grant") / "home")
    try:
        _small(m)
        with home.throwaway_home() as where:
            brain = gc.make(SEED)
            sh.mark(brain.grower.ledger)
            for pid in (ONE, THREE):
                loop = sh.pose(brain, pid, SEED)
                _script(m, loop, [*FOUR, "pass"])
                assert brain.grower.run(pid).state == "SOLVED"
            brain.close()
            shutil.copytree(where, kept)
    finally:
        m.undo()
    return kept


@contextmanager
def _booted(kept):
    """A brain on its own copy of the home `kept`."""
    with home.throwaway_home() as where:
        shutil.copytree(kept, where, dirs_exist_ok=True)
        brain = gc.make(SEED)
        try:
            yield brain
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()


@pytest.fixture
def brain(start, monkeypatch):
    _small(monkeypatch)
    with _booted(start) as made:
        assert made._r2_fault is None and not made._g9_refused
        yield made


@contextmanager
def _crashed(brain):
    """The next process after this one died here: a brain on a copy of the home on the disk."""
    with home.throwaway_home() as where:
        shutil.copytree(brain._boot_home, where, dirs_exist_ok=True)
        again = gc.make(SEED)
        try:
            yield again
        finally:
            again.close()


def _posed(brain, left_out=()):
    """TWO posed with the setting on, over one offer record; returns its loop."""
    sh.offer_sets(brain, left_out)
    return sh.pose(brain, TWO, SEED, pick_sets=pp.PICK_SETS)


def _lessons(brain, mask=None):
    """TWO's eight taught texts, once, as the trial door takes them."""
    actor = brain._g9_actors[TWO]
    (epoch,) = tp.GS_PROBLEMS[TWO].teach_epochs(SEED, 1)
    return [
        {
            "op": "teach",
            "problem_id": TWO,
            "turns": [[t.text, t.role, t.label] for t in episode],
            "shifted_label": None,
            "neuron_mask": [True] * len(actor.reader.learner.neurons),
            "return_mask": actor.open_rows() if mask is None else mask,
            "return_neutered": False,
        }
        for episode in epoch
    ]


def _body():
    held = {"held_gained": {}, "held_gained_then_lost": {}}
    return {"problem_id": TWO, "unit_ids": [], "epochs": 1, "solved": False, "report": {}} | held


def _give(brain, p=ONE, lessons=True):
    """One try that is kept: a trial gives TWO the set of `p` and teaches it, then the commit."""
    brain._g9_trial_open(TWO)
    brain._g9_trial_apply(_gift(brain, p))
    for lesson in _lessons(brain) if lessons else ():
        brain._g9_trial_apply(lesson)
    brain._g9_trial_commit(_body())


def _heard(brain):
    """What TWO's reader lines get from grown units on every problem's taught texts, unlearned."""
    actor, lines, real = brain._g9_actors[TWO], [], cells.pool_features
    with pytest.MonkeyPatch.context() as m:
        m.setattr(
            cells, "pool_features", lambda *a, **k: (lines.append(k["feed"]), real(*a, **k))[1]
        )
        for problem in (tp.GS_PROBLEMS[p] for p in (ONE, TWO, THREE)):
            for item in problem.items(SEED, "teach"):
                actor.read_held([[tp.combo_text(problem.family, item), "probe", None]])
    return lines


def _all(brain):
    """What a refused gift may not move: the brain, the open trial, the journal, the ledger."""
    trial = brain._g9_trial
    return (
        brain._g9_slice_digest(brain._g9_actors, brain._g9_population),
        trial and brain._g9_slice_digest(trial["actors"], trial["population"]),
        trial and len(trial["ops"]),
        brain._g9_chat_digest(),
        brain._r2_seq,
        brain._r2_fault,
        len(list(brain.grower.ledger.events())),
    )


# ---- 3 and 4: what a gift does, and to whom ------------------------------------------------------


def test_3_a_given_set_is_heard_and_every_other_set_is_exactly_silent(brain):
    _posed(brain)
    assert not any(map(any, _heard(brain)))
    _give(brain)
    first, real = _heard(brain), pp.scoped_feed

    def only_one(rows, scopes, pid):
        return real(rows, [s if ONE in s else () for s in scopes], pid)

    with pytest.MonkeyPatch.context() as m:
        m.setattr(pp, "scoped_feed", only_one)
        assert any(map(any, first)) and _heard(brain) == first
    people = brain._g9_actors[TWO].population
    kept = people.scopes
    leaks = []
    for unit in _ids(brain, THREE):  # one column let through at a time
        people.scopes = {**kept, unit: tuple(sorted((THREE, TWO)))}
        leaks.append(_heard(brain) != first)
    people.scopes = kept
    assert any(leaks)  # and not because the other set never fires
    _close_for_restart(brain)
    again = gc.make(SEED)
    try:
        assert again._g9_population.scopes == kept and _heard(again) == first
    finally:
        again.close()


def test_4_a_kept_gift_changes_no_other_reader_unit_column_or_weight(brain):
    _posed(brain)

    def others():
        actors = {p: brain._g9_actors[p] for p in (ONE, THREE)}
        return {
            p: (json.dumps(a.state_dict(), sort_keys=True), a.held_digest(), _answers(brain, p))
            for p, a in actors.items()
        }

    def people():
        state = brain._g9_population.state()
        return state.pop("scopes"), json.dumps(state, sort_keys=True)

    before, (lists, rest), mine = others(), people(), brain._g9_actors[TWO].held_digest()
    _give(brain)
    now, rest_now = people()
    assert others() == before and rest_now == rest
    given = {str(u) for u in _ids(brain, ONE)}
    assert now == {u: sorted([*s, TWO]) if u in given else s for u, s in lists.items()}
    assert brain._g9_actors[TWO].held_digest() != mine
    names = [json.loads(e["source"]) for e in _posed_events()]
    assert [v["from"] for v in names if v["op"] == "grant"] == [ONE]


def _posed_events():
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    events = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)[0]
    return [e for e in events if e["kind"] == "posed_problem"]


def test_a_reader_given_a_set_has_the_lists_that_name_it_in_its_digest(brain):
    _posed(brain)
    _give(brain, lessons=False)
    people, reader = brain._g9_population, brain._g9_actors[TWO]
    before, owner, kept = reader.held_digest(), brain._g9_actors[ONE].held_digest(), people.scopes
    people.scopes = {**kept, _ids(brain, ONE)[0]: (ONE,)}  # one unit of the set lost
    assert reader.held_digest() != before and brain._g9_actors[ONE].held_digest() == owner
    people.scopes = {u: s for u, s in kept.items() if u != _ids(brain, ONE)[0]}
    assert brain._g9_actors[ONE].held_digest() != owner  # a lost list still shows for its owner
    people.scopes = kept


def test_a_set_given_twice_moves_the_digest_of_its_new_reader_only(brain):
    """TWO, solved with ONE's set, keeps its digest when a later problem is given the same set."""
    five = "gs.t3.p5.3"
    _posed(brain)
    _give(brain)
    brain._g9_apply_source({"op": "solved", "problem_id": TWO})
    sh.pose(brain, five, SEED, pick_sets=pp.PICK_SETS)
    before = {p: a.held_digest() for p, a in brain._g9_actors.items()}
    brain._g9_trial_open(five)
    brain._g9_trial_apply(_gift(brain, problem_id=five))
    brain._g9_trial_commit({**_body(), "problem_id": five})
    assert brain._g9_population.scopes[_ids(brain, ONE)[0]] == tuple(sorted((ONE, TWO, five)))
    after = {p: a.held_digest() for p, a in brain._g9_actors.items()}
    assert {p for p in after if after[p] != before[p]} == {five}


def test_a_gift_starts_the_count_of_quiet_lessons_again(brain):
    _posed(brain)
    brain._g9_trial_open(TWO)
    brain._g9_trial_apply(_lessons(brain)[0])
    actor = brain._g9_trial["actors"][TWO]
    actor.busy = 0  # as if that lesson had changed nothing
    brain._g9_trial_apply(_gift(brain))
    assert actor.busy == actor.teaches == 1


# ---- 5: lessons may only change the new problem's own units (section 4) --------------------------


@pytest.mark.parametrize("setting", [False, True])
def test_5_a_reader_that_tunes_return_weights_moves_none_of_an_earlier_set(brain, setting):
    """The first case is today's rule: the same lessons move weights of ONE's units."""
    sh.offer_sets(brain)
    factory = sh._start_factory(brain, TWO, SEED)[0]
    # taught by a reward, not by margin
    for k in ("reader_teach", "m_r", "teach_cap", "reader_band"):
        del factory[k]
    if setting:
        factory["engine_binding"] = {
            "schedule": [[[["a text", "probe", "GREET"]]]],
            "projections": {},
            "pick_sets": pp.PICK_SETS,
        }
    brain.bind_part_d_reader(factory)
    actor, people = brain._g9_actors[TWO], brain._g9_population
    # as for units that no taught text of their owner fires: a solve freezes only the others
    people.frozen_by, people.frozen = {}, frozenset()
    if not setting:  # no gift without the setting: the list is planted
        given = {u: tuple(sorted((ONE, TWO))) for u in _ids(brain, ONE)}
        people.scopes = {**people.scopes, **given}
    brain._g9_trial_open(TWO)
    if setting:
        brain._g9_trial_apply(_gift(brain))
    trial = brain._g9_trial
    # the answer comes after the units fired: only so do the two pair within one lesson
    trial["actors"][TWO].reader.learner.t_post = 5.5
    weights = list(trial["population"].learned.weights)
    everything = [True] * len(actor.port.rows)
    # the one answer whose return line reaches the units
    lessons = _lessons(brain, None if setting else everything) * 6
    for lesson in lessons:
        lesson["turns"][-1][2] = gc.RETURN_LABEL
        if setting:
            assert lesson["return_mask"] == [False] * len(actor.port.rows)
            with pytest.raises(pp.PosedRefused, match="GRANT_FOREIGN_ROW"):
                brain._g9_trial_apply({**lesson, "return_mask": everything})
        brain._g9_trial_apply(lesson)
    assert (trial["population"].learned.weights == weights) is setting


def test_the_loops_own_lessons_open_only_rows_of_its_own_units(brain, monkeypatch):
    """Grown beside two sets with the setting on: TWO's own nine rows are open, no other."""
    loop = _posed(brain)
    _grow(monkeypatch, loop)
    assert brain.grower.run(TWO).state == "SOLVED"
    rows = brain._g9_actors[TWO].port.rows
    own = [r["target"] in _ids(brain, TWO) for r in rows]
    assert sum(own) == 9 and len(own) == 27
    taught = [json.loads(e["source"]) for e in _posed_events() if e["target"] == TWO]
    masks = [v["return_mask"] for v in taught if v["op"] == "teach"]
    assert masks[-1] == own and not any(any(m) for m in masks if len(m) == 18)


# ---- 6, 21 and 14.1: the refusals of a gift ------------------------------------------------------


def _plant(brain, monkeypatch, case):
    """Arrange one refused case inside an open trial: the gift to try."""
    trial = brain._g9_trial
    actors, people = trial["actors"], trial["population"]
    owner, reader, gift = actors[ONE], actors[TWO], _gift(brain)
    units = gift["unit_ids"]
    if case == "live home":
        monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
    elif case == "port off":
        monkeypatch.setattr(brain, "_g9_port_mode", False)
    elif case == "a problem is refused":
        ghost = {"carrier": None, "reason": "planted"}
        monkeypatch.setattr(brain, "_g9_refused", {"ghost": ghost})
    elif case == "solved":
        monkeypatch.setattr(reader.reader, "solved", reader.reader.line_stamp())
    elif case == "itself":
        gift["from"] = TWO
    elif case == "owner unsolved":
        monkeypatch.setattr(owner.reader, "solved", None)
    elif case == "owner unknown":
        gift["from"] = "gs.t3.p3.0"
    elif case in ("reader composite", "owner composite", "reader group", "owner group"):
        who = reader if case.startswith("reader") else owner
        form = {"form": "pairs.v1"} if case.endswith("group") else {}
        monkeypatch.setattr(who, "factory", {**who.factory, "composite": {"parts": [], **form}})
    elif case == "no offer record":
        real = brain._g9_store.events
        rows = [r for r in real() if r.get("kind") != pp.SET_OFFER_KIND]
        monkeypatch.setattr(brain._g9_store, "events", lambda: iter(rows))
    elif case == "part of the set":
        gift["unit_ids"] = units[:-1]
    elif case == "more than the set":
        gift["unit_ids"] = sorted([*units, *_ids(brain, THREE)])
    elif case == "own units":
        monkeypatch.setattr(reader, "segment_ids", lambda: [99])
    elif case == "a second set":
        brain._g9_trial_apply(_gift(brain, THREE))
    elif case == "the same set twice":
        brain._g9_trial_apply(gift)
    elif case == "heard by a birth list":
        monkeypatch.setattr(people, "scopes", {**people.scopes, units[0]: (ONE, TWO)})
    elif case == "heard as a pool line":
        monkeypatch.setattr(brain.reservoir, "_unit_ids", {256: units[0]})
    elif case == "a unit hears another set":
        link = Link(_ids(brain, THREE)[0], 1, 0.1, 1, 1.0, 1.0)
        linked = tuple(
            replace(u, pre=(link,)) if u.unit_id == units[0] else u for u in people.units
        )
        monkeypatch.setattr(people, "_units", linked)
    else:
        raise AssertionError(case)
    return gift


@pytest.mark.parametrize(
    "case, name",
    [
        ("live home", "GRANT_LIVE_HOME"),
        ("port off", "GRANT_PORT_OFF"),
        ("a problem is refused", "GRANT_ACTOR_REFUSED"),
        ("solved", "SOLVED_SCOPE_FROZEN"),
        ("itself", "GRANT_TO_ITSELF"),
        ("owner unsolved", "GRANT_OWNER_UNSOLVED"),
        ("owner unknown", "GRANT_OWNER_UNSOLVED"),
        ("reader composite", "GRANT_COMPOSITE"),
        ("owner composite", "GRANT_COMPOSITE"),
        ("reader group", "GRANT_GROUP"),
        ("owner group", "GRANT_GROUP"),
        ("no offer record", "SET_OFFER_MISSING"),
        ("part of the set", "GRANT_NOT_THE_SET"),
        ("more than the set", "GRANT_NOT_THE_SET"),
        ("own units", "GRANT_OWN_UNITS"),
        ("a second set", "GRANT_SECOND_SET"),
        ("the same set twice", "HEARD_TWICE"),
        ("heard by a birth list", "HEARD_TWICE"),
        ("heard as a pool line", "HEARD_TWICE"),
        ("a unit hears another set", "GRANT_CASCADE"),
    ],
)
def test_6_a_refused_gift_has_its_own_name_and_changes_nothing(brain, monkeypatch, case, name):
    _posed(brain)
    brain._g9_trial_open(TWO)
    with monkeypatch.context() as m:
        gift = _plant(brain, m, case)
        before = _all(brain)
        with pytest.raises(pp.PosedRefused, match=name):
            brain._g9_trial_apply(gift)
        assert _all(brain) == before
    assert brain._g9_trial is not None


def test_6_a_gift_outside_a_trial_or_without_the_setting_is_refused(brain):
    sh.offer_sets(brain)
    sh.pose(brain, TWO, SEED)
    before = _all(brain)
    with pytest.raises(pp.PosedRefused, match="GRANT_OUTSIDE_TRIAL"):
        brain._g9_apply_source(_gift(brain))
    assert _all(brain) == before
    brain._g9_trial_open(TWO)
    before = _all(brain)
    with pytest.raises(pp.PosedRefused, match="GRANT_SETTING_OFF"):
        brain._g9_trial_apply(_gift(brain))
    assert _all(brain) == before


@pytest.mark.parametrize(
    "change",
    [{"v": 2}, {"v": True}, {"unit_ids": []}, {"unit_ids": [2, 1]}, {"unit_ids": [1, 1]}]
    + [{"unit_ids": [True]}, {"unit_ids": "12"}, {"from": ""}, {"from": 1}, {"more": 1}],
)
def test_6_a_malformed_gift_is_no_posed_source(change):
    good = {"op": "grant", "problem_id": TWO, "from": ONE, "unit_ids": [1, 2], "v": 1}
    assert pp.posed_source(good) and pp.posed_source({**good, "bracket": "e1"})
    with pytest.raises(pp.PosedRefused, match="grant fields"):
        pp.posed_source({**good, **change})


# ---- 5.0, 19, 20 and 21: which sets are offered, and the pose ------------------------------------


def test_21_a_left_out_set_is_not_given(brain):
    _posed(brain, left_out=[THREE])
    brain._g9_trial_open(TWO)
    before = _all(brain)
    with pytest.raises(pp.PosedRefused, match="SET_NOT_OFFERED"):
        brain._g9_trial_apply(_gift(brain, THREE))
    assert _all(brain) == before
    brain._g9_trial_apply(_gift(brain, ONE))


def _offer(brain, **changed):
    sets = {p: sorted(_ids(brain, p)) for p in (ONE, THREE)}
    return {"kind": pp.SET_OFFER_KIND, "v": 1, "offered": sets, "left_out": {}} | changed


@pytest.mark.parametrize(
    "case, name",
    [
        ("no record", "SET_OFFER_MISSING"),
        ("two records", "SET_OFFER_TWICE"),
        ("a set forgotten", "SET_OFFER_DIFFERS"),
        ("a unit forgotten", "SET_OFFER_DIFFERS"),
        ("a problem that isn't solved", "SET_OFFER_DIFFERS"),
        ("another reason", "SET_OFFER_FIELDS"),
        ("an answer in it", "SET_OFFER_FIELDS"),
        ("offered and left out", "SET_OFFER_FIELDS"),
    ],
)
def test_21_a_pose_needs_a_record_of_exactly_the_brains_own_sets(brain, case, name):
    sets, record = _offer(brain)["offered"], brain.grower.ledger.record_event
    left = {"unit_ids": sets[THREE], "reason": pp.SET_LEFT_OUT}
    good = _offer(brain, offered={ONE: sets[ONE]}, left_out={THREE: left})
    rows = {
        "no record": [],
        "two records": [good, good],
        "a set forgotten": [_offer(brain, offered={ONE: sets[ONE]})],
        "a unit forgotten": [_offer(brain, offered={**sets, ONE: sets[ONE][1:]})],
        "a problem that isn't solved": [_offer(brain, offered={**sets, "gs.t3.p3.0": [99]})],
        "another reason": [{**good, "left_out": {THREE: {**left, "reason": "it is slow"}}}],
        "an answer in it": [{**good, "left_out": {THREE: {**left, "answer": "GREET"}}}],
        "offered and left out": [{**good, "offered": sets}],
    }[case]
    for row in rows:
        record(row)
    before = _all(brain)
    with pytest.raises(pp.PosedRefused, match=name):
        sh.pose(brain, TWO, SEED, pick_sets=pp.PICK_SETS)
    assert _all(brain) == before and TWO not in brain._g9_actors


def test_a_brain_without_sets_offers_none_and_takes_the_setting(monkeypatch):
    _small(monkeypatch)
    with home.throwaway_home():
        brain = gc.make(SEED)
        try:
            sh.mark(brain.grower.ledger)
            _posed(brain)
            assert brain._g9_actors[TWO].factory["engine_binding"]["pick_sets"] == pp.PICK_SETS
        finally:
            brain.close()


def test_19_a_pose_is_refused_when_one_unit_has_no_list(brain):
    sh.offer_sets(brain)
    sh.pose(brain, "gs.t3.p3.0", SEED)  # a second reader makes the units shared; it holds none
    people = brain._g9_population
    people.scopes = {u: s for u, s in people.scopes.items() if u != _ids(brain, ONE)[0]}
    before = _all(brain)
    with pytest.raises(pp.PosedRefused, match="PICK_SETS_UNLISTED"):
        sh.pose(brain, TWO, SEED, pick_sets=pp.PICK_SETS)
    assert _all(brain) == before


def test_20_a_problem_that_borrowed_its_set_or_has_no_units_is_not_offered(brain):
    _posed(brain)
    _give(brain)
    actor = brain._g9_actors[TWO]
    brain._g9_apply_source({"op": "solved", "problem_id": TWO})
    assert actor.reader.solved is not None and not actor.segment_ids()
    assert sorted(brain._g9_solved_sets()) == [ONE, THREE]


def test_the_live_home_takes_no_pose_with_the_setting(brain, monkeypatch):
    sh.offer_sets(brain)
    factory = sh._start_factory(brain, TWO, SEED)[0]
    config = {"schedule": [[[["a text", "probe", "GREET"]]]], "projections": {}}
    factory["engine_binding"] = {**config, "pick_sets": pp.PICK_SETS}
    with pytest.raises(pp.PosedRefused, match="engine binding"):
        pp.check_engine_binding({**config, "pick_sets": "another"})
    monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
    with pytest.raises(pp.PosedRefused, match="LIVE"):  # today READER_CODE_LIVE comes first
        brain.bind_part_d_reader(factory)
    with pytest.raises(pp.PosedRefused, match="PICK_SETS_LIVE"):
        brain._g9_set_offer(TWO)


def test_21_a_pose_after_a_restart_checks_the_record_again(brain):
    _posed(brain)
    with _crashed(brain) as again:
        assert sh.pose(again, TWO, SEED, pick_sets=pp.PICK_SETS)
    with _crashed(brain) as again:
        again.grower.ledger.record_event(_offer(again))  # by hand: `offer_sets` writes one only
        with pytest.raises(pp.PosedRefused, match="SET_OFFER_TWICE"):
            sh.pose(again, TWO, SEED, pick_sets=pp.PICK_SETS)


def test_a_home_takes_one_offer(brain):
    with pytest.raises(sh.LedgerError, match="not a solved problem with a set of its own"):
        sh.offer_sets(brain, left_out=[TWO])
    sh.offer_sets(brain)
    before = list(brain.grower.ledger.events())
    with pytest.raises(sh.LedgerError, match="SET_OFFER_TWICE"):
        sh.offer_sets(brain, left_out=[THREE])
    assert list(brain.grower.ledger.events()) == before
    assert sh.pose(brain, TWO, SEED, pick_sets=pp.PICK_SETS)


def test_an_offer_on_the_live_home_is_refused(brain, monkeypatch):
    before = list(brain.grower.ledger.events())

    def live(where):
        raise RuntimeError(f"live home: {where}")

    monkeypatch.setattr(home, "assert_not_live_home", live)
    with pytest.raises(RuntimeError, match="live home"):
        sh.offer_sets(brain)
    assert list(brain.grower.ledger.events()) == before


@pytest.mark.parametrize("kept", [True, False])
def test_a_problem_that_was_given_a_set_grows_no_units(brain, monkeypatch, kept):
    """One set or units of its own, never both. A gift that was not kept forbids nothing. The
    refused batch is spent and its birth rows stay, as for any admission the door refuses."""
    loop = _posed(brain)
    if kept:
        _give(brain)
    else:
        brain._g9_trial_open(TWO)
        brain._g9_trial_apply(_gift(brain))
        brain._g9_trial = None  # the failed try
    units, lists = len(brain._g9_population.units), brain._g9_population.scopes
    _grow(monkeypatch, loop)
    if kept:
        with pytest.raises(pp.PosedRefused, match="GRANT_NO_GROWTH"):
            brain.grower.run(TWO)
        assert len(brain._g9_population.units) == units and not _ids(brain, TWO)
        with _crashed(brain) as again:
            _healthy(again, lists)
    else:
        assert brain.grower.run(TWO).state == "SOLVED" and len(_ids(brain, TWO)) == 9


# ---- 14: the setting off -------------------------------------------------------------------------


def test_14_without_the_setting_nothing_new_is_written_and_every_digest_is_as_before(brain):
    sh.pose(brain, TWO, SEED)
    actor = brain._g9_actors[TWO]
    assert set(actor.factory["engine_binding"]) == {
        "schedule",
        "projections",
        "scope",
        "feed_law",
        "growth_fix",
    }
    assert actor.open_rows() == [True] * len(actor.port.rows)
    assert "grant" not in {json.loads(e["source"])["op"] for e in _posed_events()}
    for one in brain._g9_actors.values():  # the digest of batch 17, spelled out
        pool = pp.reservoir_fork(one.reader.reservoir_of())
        pool.reset_carriers()
        pool.count = 0
        people = one.population
        heard = [
            [u.unit_id, u.unit_id in people.equal_pulse, people.scopes.get(u.unit_id)]
            for u in one.units
        ]
        parts = [one.reader.state_mark(), pp.unit_rows(one.units), one.feed, pool.fingerprint()]
        blob = json.dumps([*parts, heard], sort_keys=True)
        assert one.held_digest() == "v2:" + hashlib.sha256(blob.encode()).hexdigest()


# ---- 14.1: what was read before a gift is read again ---------------------------------------------


def test_a_gift_puts_a_new_list_object_and_the_check_of_the_lists_runs_again(brain, monkeypatch):
    _posed(brain)
    brain._g9_trial_open(TWO)
    trial, looked, real = brain._g9_trial, [], pp.refuse_scoped_cascade
    monkeypatch.setattr(pp, "refuse_scoped_cascade", lambda *a: (looked.append(1), real(*a))[1])
    first, second = _lessons(brain)[:2]
    brain._g9_trial_apply(first)
    once = len(looked)
    brain._g9_trial_apply(second)
    assert once and len(looked) == once
    old = trial["population"].scopes
    kept = copy.deepcopy(old)
    brain._g9_trial_apply(_gift(brain))
    assert trial["population"].scopes is not old and old == kept
    brain._g9_trial_apply(second)
    assert len(looked) > once


def test_no_answer_kept_from_before_a_gift_is_used_after_it(brain):
    _posed(brain)
    before = {p: brain.held_output_record(p) for p in (ONE, TWO)}
    brain._g9_trial_open(TWO)
    trial = brain._g9_trial
    trial["judged"] = {
        ONE: (trial["actors"][ONE], before[ONE])
    }  # as an admission's judge leaves it
    brain._g9_trial_apply(_gift(brain))
    assert not trial.get("judged")
    seen, real = [], type(brain)._g9_door

    def door(self, value, **kw):
        if kw["mode"] == "bracket":
            self._g9_judged = {ONE: "kept from before"}
        out = real(self, value, **kw)
        if kw["mode"] == "bracket":
            seen.append(dict(self._g9_judged))
        return out

    with pytest.MonkeyPatch.context() as m:
        m.setattr(type(brain), "_g9_door", door)
        brain._g9_trial_commit(_body())
    assert seen == [{}]
    assert brain.held_output_record(ONE) == before[ONE]
    assert brain.held_output_record(TWO)["items"] != before[TWO]["items"]


# ---- 16: a unit that is read stays protected with its reader -------------------------------------


def test_16_removing_a_unit_the_borrower_needs_is_refused(brain, monkeypatch):
    """The owner keeps every answer without the unit; TWO, which was only given it, loses one."""
    _posed(brain)
    _give(brain)
    brain._g9_apply_source({"op": "solved", "problem_id": TWO})
    unit, real = _ids(brain, ONE)[0], type(brain)._g9_held

    def held(actor, epoch, record=None):
        real(actor, epoch, record)  # it is read on both copies
        without = unit not in {u.unit_id for u in actor.units}
        mine = actor.factory["problem_id"] == TWO
        return tuple(not (k == 3 and mine and without) for k in range(len(epoch)))

    monkeypatch.setattr(brain, "_g9_held", held)
    got = brain.retire_posed_unit(ONE, unit, ledger=brain.grower.ledger)
    assert got["reason"] == "held items lost" and got["lost"] == {TWO: [3]}
    assert unit in _ids(brain, ONE)


# ---- 9: after a restart the lists are the record's (section 6) -----------------------------------


@contextmanager
def _damaged(brain, change):
    """The next process, after `change` was made to the lists in the saved checkpoint."""
    _close_for_restart(brain)
    name = "interaction_learner.json"
    saved = home.load_state(name)
    carriers = saved["tree"]["attrs"]["_g9_carriers"]["items"]
    change(carriers[type(brain)._G9_POPULATION]["items"])
    assert home.save_state(name, saved)
    again = gc.make(SEED)
    try:
        yield again
    finally:
        again.close()


def _widen(people):
    lists = people["scopes"]["items"]
    unit = next(u for u, s in lists.items() if s == [THREE])
    lists[unit] = sorted([THREE, TWO])


def _narrow(people):
    lists = people["scopes"]["items"]
    unit = next(u for u, s in lists.items() if s == sorted([ONE, TWO]))
    lists[unit] = [ONE]


def _lose(people):
    people["scopes"]["items"].popitem()


def _strip(people):
    del people["scopes"]


@pytest.mark.parametrize("change", [_widen, _narrow, _lose, _strip])
def test_9_a_checkpoint_whose_lists_differ_from_the_record_is_refused(brain, change):
    _posed(brain)
    _give(brain)
    with _damaged(brain, change) as again:
        assert not again._g9_actors and again._g9_population is None
        assert sorted(again._g9_refused) == [ONE, TWO, THREE]
        for entry in again._g9_refused.values():
            assert "SCOPES_DIFFER" in entry["reason"] and entry["carrier"] is not None


@pytest.mark.parametrize("change", [_widen, _lose, _strip])
def test_9_the_lists_are_checked_on_a_brain_without_any_gift(brain, change):
    with _damaged(brain, change) as again:
        assert not again._g9_actors and sorted(again._g9_refused) == [ONE, THREE]


def _healthy(again, lists):
    assert not again._g9_refused and again._g9_population.scopes == lists


def test_9_a_healthy_brain_boots_with_a_gift_after_and_before_its_checkpoint(brain):
    _posed(brain)
    _give(brain)
    lists = brain._g9_population.scopes
    with _crashed(brain) as again:  # its checkpoint is older than the gift
        _healthy(again, lists)
        _close_for_restart(again)
        third = gc.make(SEED)  # and this one's is newer
        try:
            _healthy(third, lists)
        finally:
            third.close()


def test_9_after_a_crash_the_next_process_goes_on_teaching_like_one_that_did_not_crash(brain):
    """The gift is only in the journal, not in a checkpoint, when the first process dies."""
    _posed(brain)
    _give(brain)

    def go_on(b):
        b._g9_trial_open(TWO)
        for lesson in _lessons(b):
            b._g9_trial_apply(lesson)
        b._g9_trial_commit(_body())
        actors = b._g9_actors
        held = [actors[p].held_digest() for p in (ONE, THREE)]
        # TWO's own digest holds the ids of its last lessons, and a new process counts from its own
        held.append(pp.reader_weights_digest(actors[TWO].reader.learner.neurons))
        return held, b._g9_population.state(), _heard(b), _answers(b, TWO)

    with _crashed(brain) as again:
        after = go_on(again)
        lists = again._g9_population.scopes
        _close_for_restart(again)
        third = gc.make(SEED)
        try:
            _healthy(third, lists)
        finally:
            third.close()
    assert go_on(brain) == after


def test_9_a_healthy_brain_boots_after_a_unit_was_removed(brain, monkeypatch):
    unit = _ids(brain, ONE)[0]
    monkeypatch.setattr(brain, "_g9_held", lambda actor, epoch, record=None: (True,) * len(epoch))
    brain.retire_posed_unit(ONE, unit, ledger=brain.grower.ledger)
    assert unit not in _ids(brain, ONE)
    _close_for_restart(brain)
    again = gc.make(SEED)
    try:
        assert not again._g9_refused and unit not in _ids(again, ONE)
    finally:
        again.close()


def _broken_commits(brain, monkeypatch, units=0):
    """Commits of `brain` with more than `units` units find a mismatch: the bracket stays open."""
    real = brain._g9_slice_digest

    def digest(actors, people, *ids):
        broken = brain._g9_bracket and len(people.units) > units
        return brain._g9_bracket if broken else real(actors, people, *ids)

    monkeypatch.setattr(brain, "_g9_slice_digest", digest)


def test_9_a_gift_in_an_abandoned_bracket_gives_nothing(brain, monkeypatch):
    _posed(brain)
    lists = brain._g9_population.scopes
    _broken_commits(brain, monkeypatch)
    with pytest.raises(pp.PosedRefused, match="G9_TRIAL_MISMATCH"):
        _give(brain)
    assert "grant" in {json.loads(e["source"])["op"] for e in _posed_events()}
    with _crashed(brain) as again:  # the bracket is open at this boot
        _healthy(again, lists)
        _close_for_restart(again)
        third = gc.make(SEED)  # and abandoned at this one, before its checkpoint
        try:
            _healthy(third, lists)
        finally:
            third.close()


def test_9_a_birth_in_an_abandoned_bracket_gives_nothing(brain, monkeypatch):
    loop = sh.pose(brain, TWO, SEED)
    lists = brain._g9_population.scopes
    born = len(brain._g9_birth_records())
    _script(monkeypatch, loop, [*FOUR, "pass"])
    _broken_commits(brain, monkeypatch, units=18)
    with pytest.raises(TaughtRefused, match="G9_TRIAL_MISMATCH"):
        brain.grower.run(TWO)
    with _crashed(brain) as again:
        assert len(again._g9_birth_records()) > born
        _healthy(again, lists)
        _close_for_restart(again)
        third = gc.make(SEED)
        try:
            _healthy(third, lists)
        finally:
            third.close()


def test_9_a_gift_after_the_checkpoint_counts_when_its_reader_is_refused(brain):
    """The lists are the population's: the owner's units keep the record's lists, and a later boot,
    whose checkpoint is newer than the gift, finds them equal."""
    _posed(brain)
    _close_for_restart(brain)
    kept = home.load_state("interaction_learner.json")
    second = gc.make(SEED)
    _give(second)
    lists = second._g9_population.scopes
    with home.throwaway_home() as where:
        shutil.copytree(second._boot_home, where, dirs_exist_ok=True)
        carriers = kept["tree"]["attrs"]["_g9_carriers"]["items"]
        carriers[TWO]["items"]["clock"] = "not a clock"
        assert home.save_state("interaction_learner.json", kept)
        for _ in range(2):
            again = gc.make(SEED)
            try:
                assert sorted(again._g9_refused) == [TWO]
                assert again._g9_population.scopes == lists
            finally:
                again.close()
    second.close()
