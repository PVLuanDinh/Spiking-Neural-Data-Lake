"""Tests of reuse.py. The brain tests use the small shared brain of tests/test_g3_shared_home.py (eight texts for each
split, one round, the exam's verdict set by the test): they check the program's steps, not learning.

run, from the tree: OLD_ANSWERS=<folder of practice.py> PYTHONPATH=<this folder>:src:tests python -m pytest -o addopts="" -q -p no:cacheprovider <this folder>/test_reuse.py"""

import collections
import copy
import json
import os

import pytest
import reuse as ru
import test_g3_shared_home as small

from snn_data_lake.readout import taught_problems as tp

SEED = small.SEED
pr = ru.pr


# ---- the problems and the texts --------------------------------------------------------------------------------
def test_each_old_problem_is_the_rule_the_table_says_and_the_third_is_both():
    for pid, (which, place, split) in ru.OLD.values():
        assert pid.split(".", 2)[2] == f"{'pq'[which]}{place + 3}.{split}"
        assert all(tp.LABELS[pr.step(which, place, split)(i)] == tp.GS_PROBLEMS[pid].label(0, i) for i in pr.TEXTS)
    a, b = (pr.step(*ru.OLD[n][1]) for n in "AB")
    assert all(ru.TRUTH(i) == (a(i) and b(i)) for i in pr.TEXTS)
    assert len({pid.split(".")[1] for pid, _ in ru.OLD.values()}) == 4  # one slot each


@pytest.mark.parametrize("seed", ru.SEEDS)
def test_no_old_problem_was_taught_or_examined_on_a_text_of_the_third(seed, tmp_path):
    run = ru.Run(seed, tmp_path)
    third = {*run.order, *run.exam, *run.held}
    assert [len(x) for x in (run.order, run.exam, run.held)] == [128, 128, 96] and len(third) == 352
    for pid, _ in ru.OLD.values():
        problem = tp.GS_PROBLEMS[pid]
        assert not third & {i for s in ("teach", "validation", "future") for i in problem.items(seed, s)}
        assert not third & set(tp.exam_items(problem, seed, "exam.v2"))


@pytest.mark.parametrize("seed", ru.SEEDS)
def test_perfect_old_answers_name_a_and_b_by_the_deciding_count(seed, tmp_path):
    said = {n: {i: pr.step(*s)(i) for i in pr.TEXTS} for n, (_, s) in ru.OLD.items()}
    found = pr.search(said, ru.TRUTH, ru.Run(seed, tmp_path).order)
    assert found["pair"] == ("A", "B") and found["lessons"] <= ru.DECIDING


def test_shuffled_answers_have_as_many_yes_and_are_right_about_half_the_time():
    for name, (_, s) in ru.OLD.items():
        mixed, says = ru.shuffled(name, 9923), pr.step(*s)
        assert mixed == ru.shuffled(name, 9923) != ru.shuffled(name, 9938)
        assert sum(mixed.values()) == sum(map(says, pr.TEXTS))
        assert 0.42 < sum(mixed[i] == says(i) for i in pr.TEXTS) / 864 < 0.58


# ---- the counting ------------------------------------------------------------------------------------------------
def test_wrong_yes_and_wrong_no_are_counted_apart(tmp_path):
    run = ru.Run(9923, tmp_path)
    always_no = run.misses(lambda i: 0)
    assert always_no[2] == 0 and always_no[3] == sum(always_no[:2]) == sum(map(ru.TRUTH, run.exam + run.held))
    assert run.misses(lambda i: int(ru.TRUTH(i))) == [0, 0, 0, 0]
    assert run.misses(lambda i: -1) == [128, 96, 0, 0]


def test_the_bar():
    assert ru.meets([2, 2, 4, 0]) and not ru.meets([3, 0, 3, 0]) and not ru.meets([2, 3, 5, 0])


def test_the_sets_switched_off_have_one_size_and_the_draws_are_whole_batches():
    units = {"A": list(range(99)), "B": list(range(99, 207)), "C": list(range(300, 399)), "D": list(range(400, 499))}
    off = ru.off_sets(units, 9923)
    assert len(off["used"]) == len(off["other"]) == 198 and off["used"] == list(range(198))
    halves = [off[f"used_half_{d}"] for d in range(ru.DRAWS)]
    assert all(len(h) == 99 and set(h) <= set(off["used"]) and all(i // 9 * 9 in h for i in h) for h in halves)
    assert len({tuple(h) for h in halves}) == ru.DRAWS


# ---- the rule ------------------------------------------------------------------------------------------------------
def results():
    at = lambda wrong: {str(n): wrong for n in ru.CURVE}  # noqa: E731
    return {
        "grow": {"solved": True, "problems": {n: {"units_in_use": 99} for n in "AB"}},
        "twin_A": {"units_in_use": 99},
        "twin_B": {"units_in_use": 99},
        "answers": {
            "search": {"end": "one pair", "pair": ["A", "B"], "lessons": 36},
            "own_wrong_of_224_on_and_off": {n: [0, 100] for n in "ABCD"},
        },
        "groups": {"reuse": at([1, 0, 1, 0]), "other": at([32, 24, 0, 56])},
        "twin_groups": {"twin": at([32, 24, 0, 56])},
        "fresh_48": {"wrong": [12, 9, 5, 16]},
        "in_brain": {
            "wrong": [1, 0, 1, 0],
            "beside_answers_the_same": True,
            "old_answers_kept": True,
            "quiet": {"used": [12, 9, 0, 21], "other": [1, 0, 1, 0]},
        },
    }


def test_a_brain_reuses_only_when_every_line_holds():
    assert ru.judge(results()) == []
    for path, value, why in (
        (("grow", "solved"), False, "not solved"),
        (("answers", "search", "pair"), ["A", "C"], "the search"),
        (("answers", "search", "lessons"), 52, "the search"),
        (("groups", "reuse", "48"), [3, 0, 3, 0], "misses the bar"),
        (("fresh_48", "wrong"), [12, 8, 4, 16], "no speed-up"),  # 19 more
        (("fresh_48", "wrong"), [0, 0, 0, 0], "no speed-up"),
        (("twin_groups", "twin", "48"), [12, 8, 4, 16], "shuffled twin"),
        (("groups", "other", "48"), [12, 8, 4, 16], "other history"),
        (("in_brain", "quiet", "used"), [12, 8, 0, 20], "switching off"),
        (("answers", "own_wrong_of_224_on_and_off", "C"), [0, 19], "void: switching"),
        (("twin_B", "units_in_use"), 90, "void: a twin"),
        (("grow", "problems", "A", "units_in_use"), 90, "void: a twin"),
        (("in_brain", "old_answers_kept"), False, "changed its answers"),
        (("in_brain", "beside_answers_the_same"), False, "void"),
    ):
        r = copy.deepcopy(results())
        at = r
        for key in path[:-1]:
            at = at[key]
        at[path[-1]] = value
        assert any(why in line for line in ru.judge(r)), path


def test_a_search_that_named_no_pair_is_said_as_it_ended():
    r = results()
    r["answers"]["search"] = {"end": "no old answer fits", "lessons": 20}
    assert "no old answer fits at 20 lessons" in ru.judge(r)[0]


def test_lessons_to_the_bar_need_every_later_point_too():
    curve = {str(n): [0, 0, 0, 0] for n in ru.CURVE} | {"8": [40, 9, 0, 49], "24": [5, 0, 5, 0]}
    assert ru.first_met(curve) == 32
    assert ru.first_met(curve | {"128": [5, 0, 5, 0]}) is None


def test_nothing_is_shown_before_every_step_is_there(tmp_path, capsys):
    os.makedirs(tmp_path / "9923")
    (tmp_path / "9923" / "grow.json").write_text("{}")
    assert ru.show(tmp_path) is None and "not complete: 9923" in capsys.readouterr().out


def test_only_the_longer_never_learned_brains_may_be_missing(tmp_path, capsys):
    row = {"program": "p", "code": {"commit": "c", "clean": True}, "cost": {"cpu_s": 3600}, "solved": False}
    for seed in ru.SEEDS:
        os.makedirs(tmp_path / str(seed))
        for s in set(ru.STEPS) - {"fresh_64", "fresh_128"}:
            (tmp_path / str(seed) / f"{s}.json").write_text(json.dumps(row))
    assert set(ru.show(tmp_path)) == set(ru.SEEDS)
    said = capsys.readouterr().out
    assert "planned, not run (core-hours): 9923 ['fresh_64', 'fresh_128']" in said and "0 of 4 brains" in said
    os.remove(tmp_path / "9923" / "fresh_48.json")
    assert ru.show(tmp_path) is None and "not complete: 9923" in capsys.readouterr().out


def test_the_limit_counts_stopped_processes_and_stops_the_next_step(tmp_path):
    os.makedirs(tmp_path / "9923")
    rows = [{"process": "a", "cpu_s": 10}, {"process": "a", "cpu_s": 3600}, {"process": "b", "cpu_s": 17.1 * 3600}]
    (tmp_path / "9923" / "grow.json.cost").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert ru.spent(tmp_path) == pytest.approx(18.1)
    with pytest.raises(SystemExit, match="core-hours are used"):
        ru.main(["9938", str(tmp_path), "grow"])
    with pytest.raises(SystemExit, match="refused"):
        ru.main(["9000", str(tmp_path), "grow"])


# ---- brains ----------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def grown(tmp_path_factory):
    """The reuse brain on the small texts: A, B, C, D with nine units each, the exam's verdict by the test."""
    with pytest.MonkeyPatch.context() as m:
        small._small(m)
        m.setattr(pr, "SETTING", {})
        m.setattr(pr, "ROUNDS", 2)
        m.setitem(ru.GROUP_PLACE, SEED, 9912)
        m.setenv("NORD_HOME", str(tmp_path_factory.mktemp("before")))
        m.setattr(tp, "GS_PROBLEMS", dict(tp.GS_PROBLEMS))
        m.setattr(tp, "EXAM_PROBLEMS", dict(tp.EXAM_PROBLEMS))
        run = ru.Run(SEED, tmp_path_factory.mktemp("root"))
        small._exams(m, collections.defaultdict(lambda: 9))
        run.write("grow", ru.do_grow(run))
        run.write("answers", ru.do_answers(run))
        yield run


def test_four_problems_are_grown_and_their_answers_saved(grown):
    rows, old = grown.read("grow"), grown.read("answers")
    assert rows["solved"] and [rows["problems"][n]["units_in_use"] for n in "ABCD"] == [9] * 4
    assert old["units"] == dict.fromkeys("ABCD", 9) and old["off"]["used"] == old["off"]["other"] == 18
    assert all(len(row) == 864 for row in old["said"].values()) and set(old["own_wrong_of_224_on_and_off"]) == set("ABCD")
    asked = grown.exam + grown.held
    for n in "AB":  # switching off units that a reader doesn't hear changes nothing
        assert old["quiet"]["other"][n] == [ru.table(old["said"][n])[i] for i in asked]


def test_the_group_beside_the_brain_answers_as_the_one_born_in_it(grown):
    out = ru.do_in_brain(grown)
    assert out["beside_answers_the_same"] and out["old_answers_kept"] and out["new_neurons"] == 36
    assert out["quiet"]["other"] == out["wrong"] and set(out["quiet"]) == set(grown.read("answers")["quiet"])


def test_a_group_learns_from_the_answers_it_is_handed(grown, monkeypatch):
    monkeypatch.setattr(pr, "ROUNDS", 25)
    parts, labels = [ru.OLD[n][0] for n in "AB"], grown.labels(8)
    right = {ru.OLD[n][0]: {i: tp.LABELS[pr.step(*ru.OLD[n][1])(i)] for i in pr.TEXTS} for n in "AB"}
    empty = {p: dict.fromkeys(pr.TEXTS, tp.LABELS[0]) for p in parts}  # answers that say nothing
    brain = pr.opened(grown, grown.copy("test"))
    try:
        wrong = []
        for said in (right, empty):
            actor = ru.group(brain, SEED, parts, said, labels)
            wrong.append(sum(ru.bit(ru.ask(actor, i, parts=[said[p][i] for p in parts])) != ru.TRUTH(i) for i in pr.TEXTS))
        # eight lessons can be kept by heart without the old answers; texts never taught can't
        assert wrong[0] + 100 < wrong[1], wrong
    finally:
        brain.close()


def test_a_twin_stops_at_its_partners_size_and_learns_the_shuffled_answers(grown, monkeypatch):
    before = tp.GS_PROBLEMS[ru.OLD["A"][0]]
    small._exams(monkeypatch, collections.defaultdict(lambda: 999))  # it never passes
    out = ru.do_twin(grown, "A")
    says = ru.shuffled("A", SEED)
    assert out["result"] == ru.AT_PARTNER and out["units_spent"] == 9 and len(out["said"]) == 864
    assert all(tp.GS_PROBLEMS[ru.OLD["A"][0]].label(SEED, i) == tp.LABELS[says[i]] for i in pr.TEXTS)
    tp.GS_PROBLEMS[ru.OLD["A"][0]] = tp.EXAM_PROBLEMS[ru.OLD["A"][0]] = before


def test_a_fresh_brain_is_empty_and_gets_its_lessons_only(grown, monkeypatch):
    small._exams(monkeypatch, collections.defaultdict(lambda: 9))
    out = ru.do_fresh(grown, 4)
    assert out["result"] == "passed" and out["lessons"] == 4 and len(out["wrong"]) == 4
    pid = pr.new_id(2, ru.PLAN)
    assert len(tp.GS_PROBLEMS[pid].items(SEED, "teach")) == 4
    brain = pr.opened(grown, grown.home("fresh_4"))
    try:
        assert set(brain._g9_actors) == {pid}
    finally:
        brain.close()
