"""On a practice list each new problem has its own offer of the solved problems' sets
(specs/022-unified-brain-arc/evidence/g10-set-grant-DESIGN-1224.md, the addition to 5.0 signed by
A and B on 2026-12-29). The numbers are its section 5's. Scripted exam verdicts and an exposed
fixture seed on throwaway homes: bookkeeping, not learning, and no measurement."""

import hashlib
import json
import shutil

import pytest
from test_g3_shared_home import FOUR, SEED, _script
from test_g10_set_steps import FAIL2, OLD, _booted, _next, _smaller, _units

from snn_data_lake.growth import set_steps as ss
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import combined_skill
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.substrate import home

# the two new problems of the list: a home takes one from each block of texts, that of `q` last.
# Every set before them, also the first one's own, fires on their taught texts
NEW, NEXT = "gs.t1.p4.0", "gs.q.q3.1"
SETTINGS = {"exam": "exam.v2", "source": "column.v1", "floor": None, "pick_sets": pp.PICK_SETS}
GROWN = [*FOUR, *FAIL2 * 3, *["pass"] * 4]  # no old set helps: nine units of its own
KEPT = [*FOUR, *["pass"] * 4]  # the first set tried is kept


@pytest.fixture(scope="module")
def start(tmp_path_factory):
    """A closed home whose brain solved OLD with nine units each, and no offer record."""
    kept = str(tmp_path_factory.mktemp("practice_offer") / "home")
    with pytest.MonkeyPatch.context() as m, home.throwaway_home() as where:
        _smaller(m)
        brain = gc.make(SEED)
        sh.mark(brain.grower.ledger)
        for pid in OLD:
            loop = sh.pose(brain, pid, SEED)
            _script(m, loop, [*FOUR, "pass"])
            assert brain.grower.run(pid).state == "SOLVED"
        brain.close()
        shutil.copytree(where, kept)
    return kept


@pytest.fixture
def brain(start, monkeypatch):
    _smaller(monkeypatch)
    with _booted(start) as made:
        yield made


def _verdicts(monkeypatch, plans):
    """The verdicts of each new problem's exams, in order; each is asked for real. What is left."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    left, exam = {pid: list(plan) for pid, plan in plans.items()}, Adapter.exam

    def scripted(self):
        real = exam(self)
        if self.problem.id not in left:
            return real
        said = left[self.problem.id].pop(0)
        if isinstance(said, BaseException):
            raise said
        return {**real, "wrong": [] if said == "pass" else [["a text", "GREET", "GOAL"]]}

    monkeypatch.setattr(Adapter, "exam", scripted)
    return left


def _night(brain, *pids, **changed):
    sh.night_practice(list(pids or (NEW, NEXT)), SEED, **{**SETTINGS, **changed})(brain)


def _offers(brain, pid):
    rows = [r for r in brain.grower.ledger.events() if r.get("kind") == pp.SET_OFFER_KIND]
    return [r for r in rows if r.get("problem_id") == pid]


def _state(brain, pid):
    return brain.grower.ledger.ledger(pid).state


def _sets(brain, *pids):
    return {p: _units(brain, p) for p in pids}


def _without_a_unit(monkeypatch, brain, pid):
    """As after a retire of one of `pid`'s units. Its id."""
    real, lost = brain._g9_solved_sets, _units(brain, pid)[0]

    def fewer(but=None):
        return {p: [u for u in ids if u != lost] for p, ids in real(but=but).items()}

    monkeypatch.setattr(brain, "_g9_solved_sets", fewer)
    return lost


@pytest.mark.parametrize("settings", [{}, {"saved": True}])
def test_1_the_second_new_problem_is_offered_the_first_ones_set_too(brain, monkeypatch, settings):
    left = _verdicts(monkeypatch, {NEW: GROWN, NEXT: [*FOUR, *FAIL2 * 4, *["pass"] * 4]})
    _night(brain, **settings)
    _night(brain, **settings)
    assert [_state(brain, p) for p in (NEW, NEXT)] == ["SOLVED"] * 2 and not any(left.values())
    assert [r["offered"] for r in _offers(brain, NEW)] == [_sets(brain, *OLD)]
    assert [r["offered"] for r in _offers(brain, NEXT)] == [_sets(brain, *OLD, NEW)]
    first, second = sh.outcome(brain, NEW), sh.outcome(brain, NEXT)
    assert (first["sets_offered"], first["set_attempts"], first["sets_solved_later"]) == (
        3,
        6,
        [NEXT],
    )
    assert (second["sets_offered"], second["set_attempts"], second["sets_solved_later"]) == (
        4,
        8,
        [],
    )


def test_1_and_11_in_pieces(brain, monkeypatch):
    left = _verdicts(monkeypatch, {NEW: GROWN, NEXT: KEPT})
    night = sh.night_practice([NEW, NEXT], SEED, **SETTINGS, piece=50)
    try:
        for _ in (NEW, NEXT):
            night(brain)
            while night.running:
                brain.tick()
                night(brain)
    finally:
        night.stop()
    assert [_state(brain, p) for p in (NEW, NEXT)] == ["SOLVED"] * 2 and not any(left.values())
    assert [sorted(r["offered"]) for r in _offers(brain, NEXT)] == [sorted([*OLD, NEW])]


def test_2_a_problem_solved_with_a_borrowed_set_adds_none(brain, monkeypatch):
    _verdicts(monkeypatch, {NEW: KEPT, NEXT: KEPT})
    _night(brain)
    _night(brain)
    assert [_state(brain, p) for p in (NEW, NEXT)] == ["SOLVED"] * 2 and not _units(brain, NEW)
    assert [r["offered"] for r in _offers(brain, NEXT)] == [_sets(brain, *OLD)]


def test_3_a_giver_that_lost_a_unit_between_two_problems_is_offered_without_it(brain, monkeypatch):
    _verdicts(monkeypatch, {NEW: KEPT})
    _night(brain)
    lost = _without_a_unit(monkeypatch, brain, OLD[0])
    sh.offer_sets_to(brain, NEXT)
    assert lost in _offers(brain, NEW)[0]["offered"][OLD[0]]
    assert _offers(brain, NEXT)[0]["offered"][OLD[0]] == _units(brain, OLD[0])[1:]


def _stopped_in_a_step(brain, monkeypatch):
    with monkeypatch.context() as m, pytest.raises(KeyboardInterrupt):
        _verdicts(m, {NEW: [*FOUR, "fail", KeyboardInterrupt()]})
        _night(brain)


def test_4_a_set_solved_later_is_no_error_and_is_not_offered(brain, monkeypatch):
    _stopped_in_a_step(brain, monkeypatch)
    with _next(brain) as again:
        real = again._g9_solved_sets
        monkeypatch.setattr(
            again, "_g9_solved_sets", lambda but=None: {**real(but=but), NEXT: [999]}
        )
        left = _verdicts(monkeypatch, {NEW: GROWN[5:]})
        _night(again)
        assert _state(again, NEW) == "SOLVED" and not left[NEW] and len(_units(again, NEW)) == 9
        assert len(_offers(again, NEW)) == 1
        assert {n for r in ss._rows(again.grower.ledger, NEW, ss.TRY_KIND) for n in r["sets"]} == {
            *OLD
        }
        assert sh.outcome(again, NEW)["sets_solved_later"] == [NEXT]


def test_5_an_offered_set_that_changed_ends_that_problem_and_the_list_goes_on(brain, monkeypatch):
    _stopped_in_a_step(brain, monkeypatch)
    with _next(brain) as again:
        lost = _without_a_unit(monkeypatch, again, OLD[1])
        _verdicts(monkeypatch, {NEXT: [*FOUR, "fail", KeyboardInterrupt()]})
        with pytest.raises(KeyboardInterrupt):  # stopped once the next problem is under way
            _night(again)
        end = [r for r in again.grower.ledger._problem_rows(NEW) if r["op"] == "state"][-1]
        assert end["reason"] == sh.REFUSED and "SET_OFFER_CHANGED" in end["refusal"]
        assert OLD[1] in end["refusal"] and str(lost) in end["refusal"]
        assert lost not in _offers(again, NEXT)[0]["offered"][OLD[1]]


def test_6_a_record_that_misses_a_solved_set_is_refused_at_the_first_pose(brain):
    row = {"kind": pp.SET_OFFER_KIND, "v": 2, "problem_id": NEW, "offered": _sets(brain, *OLD[1:])}
    brain.grower.ledger.record_event(row)
    rows = len(brain.grower.ledger.rows())
    with pytest.raises(pp.PosedRefused, match="SET_OFFER_OLD"):
        sh.teach(brain, NEW, SEED, **SETTINGS)
    assert len(brain.grower.ledger.rows()) == rows and NEW not in brain.grower.ledger.problem_ids()
    with pytest.raises(pp.PosedRefused, match="SET_OFFER_OLD"):
        sh.pose(brain, NEW, SEED, "exam.v2", pick_sets=pp.PICK_SETS)


def test_7_a_home_holds_one_kind_of_offer_and_a_practice_one_is_never_judged(brain):
    sh.require_judged(brain)
    sh.offer_sets_to(brain, NEW)
    with pytest.raises(LedgerError, match="PRACTICE_OFFER_HOME"):
        sh.require_judged(brain)
    with pytest.raises(LedgerError, match="SET_OFFER_TWICE"):
        sh.offer_sets(brain)
    with pytest.raises(LedgerError, match="exam's report only"):
        sh.teach(brain, NEW, SEED, **{**SETTINGS, "pick_sets": pp.PICK_EVERY_SET})
    with pytest.raises(pp.PosedRefused, match="SET_OFFER_MISSING"):
        sh.teach(brain, NEXT, SEED, **SETTINGS)
    both = {"kind": pp.SET_OFFER_KIND, "v": 1, "offered": _sets(brain, *OLD), "left_out": {}}
    brain.grower.ledger.record_event(both)  # by hand
    with pytest.raises(pp.PosedRefused, match="SET_OFFER_KINDS"):
        brain._g9_set_offer(NEW)


def test_7_a_night_with_the_report_only_setting_is_refused_and_writes_nothing(brain):
    before = list(brain.grower.ledger.rows()), list(brain.grower.ledger.events())
    with pytest.raises(ValueError, match="NIGHT_REPORT_ONLY"):
        _night(brain, pick_sets=pp.PICK_EVERY_SET)  # it would end the problem "brain lost" for good
    assert (list(brain.grower.ledger.rows()), list(brain.grower.ledger.events())) == before


def test_7_the_exams_home_takes_no_practice_offer(brain):
    sh.offer_sets(brain)
    before = list(brain.grower.ledger.events())
    with pytest.raises(LedgerError, match="SET_OFFER_KINDS"):
        _night(brain)
    assert [r for r in brain.grower.ledger.events() if r.get("kind") == pp.SET_OFFER_KIND] == [
        r for r in before if r.get("kind") == pp.SET_OFFER_KIND
    ]
    assert NEW not in brain.grower.ledger.problem_ids()
    sh.require_judged(brain)


@pytest.mark.parametrize("change", [False, True])
def test_8_an_offer_left_by_a_stop_is_used_or_replaced(brain, monkeypatch, change):
    sh.offer_sets_to(brain, NEW)  # and the program stopped here
    (old,) = _offers(brain, NEW)
    if change:
        _without_a_unit(monkeypatch, brain, OLD[0])
    sh.offer_sets_to(brain, NEW)
    rows = _offers(brain, NEW)
    assert len(rows) == 1 + change
    if change:
        digest = hashlib.sha256(json.dumps(old, sort_keys=True).encode()).hexdigest()
        assert rows[1]["replaces"] == digest
        assert rows[1]["offered"][OLD[0]] == old["offered"][OLD[0]][1:]
    assert sh.pose(brain, NEW, SEED, "exam.v2", pick_sets=pp.PICK_SETS)
    with pytest.raises(LedgerError, match="SET_OFFER_TWICE"):
        sh.offer_sets_to(brain, NEW)


def test_8b_a_refused_giver_makes_the_problem_wait(brain, monkeypatch):
    _stopped_in_a_step(brain, monkeypatch)
    with _next(brain) as again:
        rows = len(again.grower.ledger.rows())
        with monkeypatch.context() as m:
            m.setattr(again, "_g9_refused", {OLD[0]: {"reason": "planted"}})
            with pytest.raises(RuntimeError, match="NIGHT_NOT_READY"):
                _night(again)
            with pytest.raises(pp.PosedRefused, match="SET_OFFER_WAITS"):
                sh.teach(again, NEW, SEED, **SETTINGS)
            with pytest.raises(LedgerError, match="SET_OFFER_WAITS"):
                sh.offer_sets_to(again, NEXT)
        assert len(again.grower.ledger.rows()) == rows
        left = _verdicts(monkeypatch, {NEW: GROWN[5:]})
        _night(again)
        assert _state(again, NEW) == "SOLVED" and not left[NEW]


def test_8c_a_giver_set_aside_counts_as_gone_and_nobody_waits(brain, monkeypatch):
    _stopped_in_a_step(brain, monkeypatch)
    with _next(brain) as again, monkeypatch.context() as m:
        lost, held = OLD[0], again._g9_actors
        m.setattr(again, "_g9_refused", {lost: {"reason": "planted"}})
        m.setattr(again, "_g9_laid_aside", {lost: {"on": True}})
        m.setattr(again, "_g9_actors", {p: a for p, a in held.items() if p != lost})
        sh.offer_sets_to(again, NEXT)
        assert lost not in _offers(again, NEXT)[-1]["offered"]
        with pytest.raises(
            pp.PosedRefused, match="SET_OFFER_CHANGED"
        ):  # it was offered to this one
            again._g9_set_offer(NEW)


def test_9_a_problem_that_a_group_explains_gets_no_offer(brain, monkeypatch):
    monkeypatch.setattr(combined_skill, "combine", lambda *a: True)
    _night(brain, combine=True)
    assert not _offers(brain, NEW)


def test_an_empty_brain_gets_an_empty_offer(monkeypatch):
    _smaller(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        try:
            left = _verdicts(monkeypatch, {NEW: [*FOUR, *["pass"] * 4]})
            _night(made)
            assert _offers(made, NEW)[0]["offered"] == {}
            assert _state(made, NEW) == "SOLVED" and not left[NEW]
        finally:
            made.close()


def test_a_list_without_pick_sets_writes_no_offer(brain, monkeypatch):
    _verdicts(monkeypatch, {NEW: ["pass"] * 4})
    _night(brain, pick_sets=None)
    assert not [r for r in brain.grower.ledger.events() if r.get("kind") == pp.SET_OFFER_KIND]
