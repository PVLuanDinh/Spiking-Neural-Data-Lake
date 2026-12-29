"""The shared brain's word family (g3-five-word-shared-home-DESIGN-1223.md r3, sections 2 and 7):
`gs.` ids, their texts and labels. String seeds and exposed ones only; no learner runs here."""

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout import taught_problems as tp

SEEDS = range(9900, 9908)
SLOTS = [f"t{k}" for k in range(30)]


def _one(slot):
    return tp.GS_PROBLEMS[f"gs.{slot}.p3.0"]


def _texts(problem, seed, split):
    return [tp.combo_text(problem.family, item) for item in problem.items(seed, split)]


@pytest.mark.parametrize("seed", range(9900, 9920))
def test_no_text_of_the_new_problem_is_used_by_an_earlier_one(seed):
    new = {t for split in ("teach", "validation", "future") for t in _texts(_one("q"), seed, split)}
    assert len(new) == 128 + 128 + 96
    for slot in SLOTS:
        for split in ("teach", "validation", "future"):
            assert not new & set(_texts(_one(slot), seed, split))
        exam = tp.exam_items(_one(slot), seed, "exam.v2")  # with the spare ones
        assert len(exam) == 288 and not new & {tp.combo_text(tp.GS, item) for item in exam}


@pytest.mark.parametrize("seed", SEEDS)
def test_no_tested_text_of_the_earlier_problems_is_ever_taught(seed):
    taught = {t for slot in (*SLOTS, "q") for t in _texts(_one(slot), seed, "teach")}
    tested = [
        {t for split in ("validation", "future") for t in _texts(_one(slot), seed, split)}
        for slot in SLOTS
    ]
    assert all(t == tested[0] and len(t) == 224 for t in tested) and not tested[0] & taught
    assert len({t for slot in SLOTS for t in _texts(_one(slot), seed, "teach")}) <= 72 * 4


@pytest.mark.parametrize("seed", SEEDS)
def test_every_word_of_a_tested_text_is_taught_in_five_or_six_groups(seed):
    for slot in (*SLOTS, "q"):
        teach = tp.gs_deal(seed)[0][slot]["teach"]
        assert len(set(teach)) == 32
        for place in range(3):
            assert {sum(g[place] == w for g in teach) for w in range(6)} <= {5, 6}


def test_the_deal_is_fixed_by_the_seed_and_counts_its_redraws():
    tp.gs_deal.cache_clear()
    first = tp.gs_deal(9900)
    tp.gs_deal.cache_clear()
    assert tp.gs_deal(9900) == first and first[1] >= 0
    assert tp.gs_deal(9901)[0] != first[0]
    blocks = [first[0][slot]["teach"] for slot in SLOTS]
    assert len({frozenset(b) for b in blocks}) == 30  # each try has a block of its own


@pytest.mark.parametrize("seed", SEEDS)
def test_twenty_more_slots_leave_the_first_ten_and_the_new_problem_as_they_were(seed, monkeypatch):
    now, redraws = tp.gs_deal(seed)
    monkeypatch.setattr(tp, "GS_TRIES", 10)
    ten, before = tp.gs_deal.__wrapped__(seed)
    assert set(now) - set(ten) == {f"t{k}" for k in range(10, 30)}
    assert redraws == before and all(now[slot] == ten[slot] for slot in ten)


def test_no_future_d():
    with pytest.raises(PermissionError):
        _one("t0").items(9900, "future_d")
    with pytest.raises(KeyError):
        _one("t0").construction_episodes(9900, "future_d")


def test_the_words_reach_different_input_lines():
    words = [w for place in tp.GS_WORDS.values() for w in place]
    assert len(words) == len(set(words)) == 22 == len({ip._bucket(w) for w in words})


def test_the_labels_and_the_ten_even_splits():
    assert len(tp.GS_SPLITS) == 10
    both = {frozenset(s) for s in tp.GS_SPLITS} | {
        frozenset(range(6)) - set(s) for s in tp.GS_SPLITS
    }
    assert len(both) == 20
    odd = tp.GS_SPLITS[7]
    for word in range(6):
        for p, q in tp.PQ:
            item = (p, q, 1, word, 4)
            for kind, base in (("p", p), ("q", q), ("x", p ^ q)):
                problem = tp.GS_PROBLEMS[f"gs.q.{kind}4.7"]
                assert problem.label(9900, item) == tp.LABELS[base ^ (word in odd)]


def test_the_ids_are_posable_but_never_registered():
    assert len(tp.GS_PROBLEMS) == 30 * 60 + 90 + 30  # and one of the owner's own for each slot
    assert "gs.t0.x3.0" not in tp.GS_PROBLEMS and "gs.t30.p3.0" not in tp.GS_PROBLEMS
    others = {*tp.PROBLEMS, *tp.DEV_PROBLEMS, *tp.GF_PROBLEMS}
    assert not set(tp.GS_PROBLEMS) & (others | {*gl.CANONICAL_PROBLEMS, *gl.CONFIRM_PROBLEMS})
    problem = _one("t3")
    assert tp.growth_problem(problem.id) is problem and tp.is_growth_problem(problem)
    assert problem.n_teach_codes(9900) == 128
    copy = tp.Problem(problem.id, "combo", family=tp.GS, labelling=problem.labelling)
    assert not tp.is_growth_problem(copy)


@pytest.mark.parametrize("other", ["c1d", "c1dw.t64", "gf.easy", "gc.m1"])
def test_a_shared_home_holds_no_other_family(other):
    assert "SOLO_HOME" in tp.solo_home([other], "gs.t0.p3.0")
    assert "SOLO_HOME" in tp.solo_home(["gs.t0.p3.0"], other)


def test_a_shared_home_takes_thirty_problems_then_one_new_problem():
    home = [f"gs.{slot}.p3.{k % 10}" for k, slot in enumerate(SLOTS)]
    for k, pid in enumerate(home):
        assert tp.solo_home(home[:k], pid) is None
    assert "SOLO_HOME" in tp.solo_home(home, "gs.t4.q5.1")  # a taught block is used once
    assert tp.solo_home(home, "gs.q.x3.2") is None
    full = [*home, "gs.q.x3.2"]
    assert "SOLO_HOME" in tp.solo_home(full, "gs.q.p4.1")
    assert tp.solo_home(full, home[0]) is None  # a restart


def test_a_shared_home_learns_on_after_the_new_problem_only_as_a_marked_group():
    home = ["gs.t0.p3.2", "gs.t1.p4.3", "gs.q.x3.2"]
    today = tp.solo_home(home, "gs.t2.q3.0")
    assert "SOLO_HOME" in today and "gs.q.x3.2" in today
    for marked in ((), ["gs.t0.p3.2", "gs.t1.p4.3"]):  # another problem's mark opens nothing
        assert tp.solo_home(home, "gs.t2.q3.0", marked) == today
    marked = ["gs.q.x3.2"]
    assert tp.solo_home(home, "gs.t2.q3.0", marked) is None
    for used in ("gs.t1.q3.0", "gs.q.p4.1"):  # each block is used once, marked or not
        assert tp.solo_home(home, used, marked) == tp.solo_home(home, used) is not None
    assert "SOLO_HOME" in tp.solo_home([*home, "c1d"], "gs.t2.q3.0", marked)
