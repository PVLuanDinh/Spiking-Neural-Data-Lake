"""near_misses.py: its table, its lines, and that each arm hears its own two recipes. No brain is taught here."""

import copy
import json

import near_misses as nm
import pytest
from snn_data_lake.readout import taught_problems as tp

pr, ru = nm.pr, nm.ru
SEED = 9048
NAMES = [("E1", "E2"), ("near1", "near2"), ("E1", "near2"), ("other1a", "other2a")]  # the text's table, by hand


def saved():
    plan = pr.draw(SEED)
    rules = {n: r for n, (_, r) in pr.recipes(plan).items()}
    said = {n: [int(r(i)) for i in pr.TEXTS] for n, r in rules.items()}
    notes = {n: {"problem": None} for n in rules}
    for k, (w, p, c) in enumerate(plan["q2"]):
        notes[f"E{k + 1}"]["problem"] = f"gs.t{k}.{'pq'[w]}{p + 3}.{c}"
    for n, right in (("near1", "E1"), ("near2", "E2")):
        notes[n]["wrong_of_864_by_the_right_step"] = sum(a != b for a, b in zip(said[n], said[right], strict=True))
    return {"said": said, "recipes": notes}


def test_a_table_over_the_right_answers_is_right_and_over_near_misses_is_not():
    old, plan = saved(), pr.draw(SEED)
    truth, (order, exam, held) = pr.rule(2, plan), pr.dealt(SEED)
    row = {n: ru.table(v) for n, v in old["said"].items()}
    wrong = {a: nm.by_a_table(row[x], row[y], truth, order[:48], exam + held) for a, (x, y) in nm.ARMS.items()}
    assert wrong["right"] == 0 and 9 <= wrong["near"] <= 40 and 0 < wrong["one near"] < wrong["near"] < wrong["other"]
    # nothing seen: always the commoner label
    assert nm.by_a_table(row["E1"], row["E2"], truth, [i for i in order if not truth(i)][:1], exam) == sum(map(truth, exam))


def test_every_arm_hears_its_own_recipes_under_the_same_names(monkeypatch, tmp_path):
    heard, old = [], saved()

    class Brain:
        def close(self):
            heard.append("closed")

    def group(brain, seed, parts, handed, labels):
        heard.append((parts, [list(handed[p].values()) for p in parts], len(labels)))
        assert all(labels[i] == int(pr.rule(2, pr.draw(SEED))(i)) for i in labels)

    monkeypatch.setattr(ru, "PLAN", ru.PLAN)
    monkeypatch.setattr(ru, "TRUTH", ru.TRUTH)
    monkeypatch.setattr(pr, "opened", lambda run, home: Brain())
    asked = []
    monkeypatch.setattr(ru, "ask", lambda actor, i, parts: asked.append((i, parts)) or parts[0])
    (tmp_path / "home").mkdir()
    out = nm.run_brain(SEED, old, tmp_path / "home", group)
    assert heard.pop() == "closed" and len(heard) == 4
    for (parts, rows, n), names in zip(heard, NAMES, strict=True):
        assert (parts, n) == ([old["recipes"][e]["problem"] for e in ("E1", "E2")], 48)
        assert rows == [[tp.LABELS[x] for x in old["said"][n]] for n in names]
    for k, (one, two) in enumerate(NAMES):  # at the exam too, each text gets both of the arm's own answers
        for i, parts in asked[224 * k : 224 * (k + 1)]:
            assert parts == [tp.LABELS[old["said"][n][pr.TEXTS.index(i)]] for n in (one, two)]
    assert len(asked) == 4 * 224
    assert out["by_the_right_step"] == {"near1": 72, "near2": 72} and set(out["arms"]) == set(nm.ARMS)


def test_the_lines():
    good = {
        "arms": {a: {"wrong": w} for a, w in zip(nm.ARMS, ([0, 1, 0, 1], [9, 6, 5, 10], [3, 1, 2, 2], [30, 24, 0, 54]), strict=True)},
        "by_the_right_step": {"near1": 72, "near2": 73},
    }
    assert nm.lines(good) == []
    for path, value, why in (
        (("arms", "right", "wrong"), [3, 0, 3, 0], "1: "),
        (("arms", "near", "wrong"), [2, 2, 2, 2], "2: the near misses meet"),
        (("by_the_right_step", "near2"), 35, "2: ['near2'] learned"),
        (("arms", "other", "wrong"), [12, 8, 0, 20], "3: "),
        (("arms", "other", "wrong"), [20, 0, 0, 20], "3: "),
    ):
        r = copy.deepcopy(good)
        at = r
        for key in path[:-1]:
            at = at[key]
        at[path[-1]] = value
        assert [line for line in nm.lines(r) if line.startswith(why)], path


def test_a_missing_brain_stops_the_reading(tmp_path):
    (tmp_path / "9000.json").write_text(json.dumps({}))
    with pytest.raises(SystemExit, match="9015"):
        nm.show(tmp_path, [9000, 9015])


def test_a_reading_must_say_go_for_any_other_brain(tmp_path):
    says = "part 1: 20 of 20 brains won, go (go at 16)\npart 2: {} (go at 16)\n"
    assert nm.part_2_says_go(says.format("16 of 20 brains won, go"))
    assert not nm.part_2_says_go(says.format("15 of 20 brains won, in between"))
    (tmp_path / "r.txt").write_text(says.format("16 of 20 brains won, not passed"))
    for more in ([], [str(tmp_path / "r.txt")]):
        with pytest.raises(SystemExit, match="refused"):
            nm.main(["9610", "none.json", "none", str(tmp_path), *more])


def test_a_wrong_file_is_refused_and_an_answer_that_is_neither_is_named(monkeypatch, tmp_path):
    monkeypatch.setattr(ru, "PLAN", ru.PLAN)
    monkeypatch.setattr(ru, "TRUTH", ru.TRUTH)
    old = saved()
    with pytest.raises(SystemExit, match="refused"):
        nm.run_brain(9015, old, tmp_path)
    old["said"]["near2"][5] = -1
    why = nm.run_brain(SEED, old, tmp_path)
    assert "near2" in why["why"] and nm.lines(why) == [why["why"]]
