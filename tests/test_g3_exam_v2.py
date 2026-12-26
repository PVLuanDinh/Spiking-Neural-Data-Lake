"""exam.v2 (amendment (p) 11; g10-grown-set-practice-PLAN-1224.md 10.3): four attempts at every
level of units, passed with three of them of which the fourth is one, on 288 texts for an earlier
problem. Tiny problems, throwaway homes and an exposed seed: the bookkeeping, not learning."""

import itertools

import pytest
from test_g3_shared_home import ONE, SEED, TWO, Stop, _ops, _restarted, _small, _stop

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

V2 = "exam.v2"


@pytest.fixture
def brain(monkeypatch):
    _small(monkeypatch)
    real = tp.gs_spare
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: real(seed, slot)[:2])
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            yield made
        finally:
            if not getattr(made, "_r2_draft_closed", False):
                made.close()


def _levels(monkeypatch, plan):
    """Exams for real; the verdict is `plan`'s letter for this attempt (p: right), read off the
    ledger alone, so a restart changes none. -> each exam's (size, the reader's weights)."""
    real, read = Adapter.exam, []

    def exam(self):
        true, ledger = real(self), self._engine_binding["owner"].grower.ledger
        rec = ledger.ledger(self.problem.id)
        letter = plan[self.problem.id][rec.attempts]
        reader = self._require_engine()[1].reader
        read.append((true["exam"], pp.reader_weights_digest(reader.learner.neurons)))
        return {**true, "wrong": [] if letter == "p" else [["a text", "GREET", "GOAL"]]}

    monkeypatch.setattr(Adapter, "exam", exam)
    return read


def _solved_flags(brain, pid):
    rows = brain.grower.ledger._problem_rows(pid)
    return [r["solved"] for r in rows if r["op"] == "attempt"]


# ---- the texts ----
@pytest.mark.parametrize("seed", [9900, 9901, 9907])
def test_an_earlier_problem_has_160_more_texts_that_are_in_no_part_of_it_or_of_the_new_one(seed):
    slots = tp.gs_deal(seed)[0]
    for slot in slots:
        spare = tp.gs_spare(seed, slot)
        if slot == tp.GS_NEW:
            assert spare == ()  # it has none of its own
            continue
        assert len(set(spare)) == len(spare) == 40
        for part in (*slots[slot].values(), *slots[tp.GS_NEW].values()):
            assert not set(part) & set(spare)


def test_the_exam_reads_288_texts_of_an_earlier_problem_and_128_of_the_new_one():
    one, new = tp.GS_PROBLEMS[ONE], tp.GS_PROBLEMS["gs.q.x4.2"]
    assert [len(tp.exam_items(p, SEED, V2)) for p in (one, new)] == [288, 128]
    assert tp.exam_items(one, SEED, V2)[:128] == tuple(one.items(SEED, "validation"))
    held = {
        tp.combo_text(tp.GS, i) for i in (*one.items(SEED, "future"), *new.items(SEED, "future"))
    }
    assert not held & {tp.combo_text(tp.GS, i) for i in tp.exam_items(one, SEED, V2)}
    for p in (one, new, tp.GF_PROBLEMS["gf.easy"]):
        assert tuple(tp.exam_items(p, SEED, "exam.v1")) == tuple(p.items(SEED, "validation"))


# ---- the rule ----
def test_three_of_four_pass_and_the_fourth_is_one_of_them():
    for rights in itertools.product((True, False), repeat=4):
        want = sum(rights) >= 3 and rights[3]
        assert gl.level_passed(rights) is want
        assert all(gl.level_passed(rights[:n]) is None for n in range(4))
        # a set that exists already: when only the fourth fails, a fifth attempt decides
        only_fourth = rights == (True, True, True, False)
        assert gl.level_passed(rights, fifth=True) is (None if only_fourth else want)
    for last in (True, False):
        assert gl.level_passed((True, True, True, False, last), fifth=True) is last
        with pytest.raises(ValueError, match="EXAM_LEVEL"):  # growth has no fifth attempt
            gl.level_passed((True, True, True, False, last))
        with pytest.raises(ValueError, match="EXAM_LEVEL"):  # and none after a decided level
            gl.level_passed((True, False, True, False, last), fifth=True)
        with pytest.raises(ValueError, match="EXAM_LEVEL"):
            gl.level_passed((True, True, True, False, False, last), fifth=True)


def test_only_a_gs_problem_takes_the_new_exam():
    fix = {"check": V2, "fit_epochs": 25}
    gl.check_growth_fix(fix, tp.GS_PROBLEMS[ONE])
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_EXAM_V2"):
        gl.check_growth_fix(fix, tp.GF_PROBLEMS["gf.easy"])
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_EXAM"):
        gl.check_growth_fix({"check": V2}, tp.GS_PROBLEMS[ONE])


# ---- in the growth loop ----
@pytest.mark.parametrize(
    "plan, units",
    [
        ("ffffpppp", 9),
        ("ffffpfpp", 9),
        ("pppffppp", 9),  # three right, but the reader that is kept was wrong
        ("ffpppffpppfp", 18),
        ("pppp", 0),
    ],
)
def test_every_level_runs_four_attempts_and_the_fourth_reader_is_the_one_kept(
    brain, monkeypatch, plan, units
):
    read = _levels(monkeypatch, {ONE: plan})
    rec = sh.teach(brain, ONE, SEED, exam=V2)
    assert (rec.state, rec.spend_units, rec.attempts) == ("SOLVED", units, len(plan))
    level = ["attempt"] * 4
    assert _ops(brain, ONE) == (level + ["spend"]) * (units // 9) + level
    assert _solved_flags(brain, ONE) == [False] * (len(plan) - 1) + [True]
    assert {size for size, _ in read} == {16}  # eight texts of each part here
    assert len({w for _, w in read}) == len(plan)  # every attempt a new reader
    kept = brain._g9_actors[ONE].reader
    assert pp.reader_weights_digest(kept.learner.neurons) == read[-1][1]


def test_a_draw_whose_last_level_was_right_twice_is_used_up_all_the_same(brain, monkeypatch):
    """Amendment (p) 2, read as "four attempts at a level without a solve"."""
    _levels(monkeypatch, {ONE: "ffff" * 5 + "ppff" + "pppp"})
    rec = sh.teach(brain, ONE, SEED, exam=V2)
    assert (rec.state, rec.spend_units, rec.budgets_drawn) == ("SOLVED", 54, 2)


@pytest.mark.parametrize("where, after", [("mid lessons", 8 * 6 + 3), ("before the row", 6)])
def test_a_level_cut_by_a_stop_goes_on_with_the_attempts_it_has(brain, monkeypatch, where, after):
    plan = {ONE: "ffffpfpp"}
    with monkeypatch.context() as m, pytest.raises(Stop):
        _levels(m, plan)
        _stop(m, where, ONE, after)
        sh.teach(brain, ONE, SEED, exam=V2)
    brain = _restarted(brain)
    try:
        _levels(monkeypatch, plan)
        rec = sh.teach(brain, ONE, SEED, exam=V2)
        assert (rec.state, rec.spend_units, rec.attempts) == ("SOLVED", 9, 8)
    finally:
        brain.close()


def test_a_problem_that_began_under_one_exam_does_not_go_on_under_the_other(brain, monkeypatch):
    with monkeypatch.context() as m, pytest.raises(Stop):
        _levels(m, {ONE: "f" * 8})
        _stop(m, "before the exam", ONE, 1)
        sh.teach(brain, ONE, SEED, exam=V2)
    brain = _restarted(brain)
    try:
        with pytest.raises(LedgerError, match="SHARED_EXAM"):
            sh.teach(brain, ONE, SEED)
    finally:
        brain.close()


def test_an_unknown_exam_is_refused_before_anything_is_written(brain):
    with pytest.raises(LedgerError, match="SHARED_SETTING"):
        sh.teach(brain, ONE, SEED, exam="exam.v3")
    ledger = brain.grower.ledger
    assert ONE not in ledger.problem_ids()
    assert not [r for r in ledger.events() if r.get("kind") == sh.START_KIND]


def test_a_problem_from_before_the_setting_still_has_a_result(brain, monkeypatch):
    _levels(monkeypatch, {ONE: "ffffp"})
    assert sh.teach(brain, ONE, SEED).state == "SOLVED"
    now, real = sh.outcome(brain, ONE), sh._rows
    assert now["exam"] == "exam.v1" and "exams" not in now

    def older(*a):  # start rows written before exam.v2 have neither field
        return [{k: v for k, v in r.items() if k not in ("exam", "source")} for r in real(*a)]

    monkeypatch.setattr(sh, "_rows", older)
    then = sh.outcome(brain, ONE)
    assert then["exam"] is None and then["result"] == now["result"] == "passed"


def test_the_result_counts_the_wrong_answers_of_each_part_apart(brain, monkeypatch):
    """Per attempt: units, wrong of the 128, and of the 160: an earlier try was taught, the rest."""
    taught = tuple(tp.GS_PROBLEMS[ONE].items(SEED, "teach"))
    old, new = taught[:4], tuple(tp.combo_items(tp.gs_spare(SEED, "t1")[:1]))
    monkeypatch.setattr(
        tp,
        "gs_spare",
        lambda seed, slot: tuple({i[2:] for i in (*old, *new)}) if slot == "t1" else (),
    )
    with monkeypatch.context() as m:
        _levels(m, {ONE: "ffffpppp"})
        sh.teach(brain, ONE, SEED, exam=V2)
    texts = [
        tp.combo_text(tp.GS, i)
        for i in (tp.GS_PROBLEMS[TWO].items(SEED, "validation")[0], *old[:2], *new[:3])
    ]
    real = Adapter.exam

    def exam(self):
        out, n = real(self), self._engine_binding["owner"].grower.ledger.ledger(TWO).attempts
        return {**out, "wrong": [[t, "GREET", "GOAL"] for t in texts] if n < 4 else []}

    monkeypatch.setattr(Adapter, "exam", exam)
    sh.teach(brain, TWO, SEED, exam=V2)
    out = sh.outcome(brain, TWO)
    assert out["exams"] == [[0, 1, 2, 3]] * 4 + [[9, 0, 0, 0]] * 4
    assert out["spare_taught_before"] == 4 and out["result"] == "passed"
    later = tuple({i[2:] for i in tp.GS_PROBLEMS[TWO].items(SEED, "teach")})
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: later)
    assert sh.outcome(brain, ONE)["spare_taught_before"] == 0  # a later problem's texts don't count
