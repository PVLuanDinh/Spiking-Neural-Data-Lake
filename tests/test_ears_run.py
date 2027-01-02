"""ears_run.py on stand-ins: no model is run (evidence/ears-mouth-MODEL-RUN-1229.md)."""

import json
import sys

import ears_mouth as em
import ears_run as er
import pytest
from test_ears_mouth import CASES, Corrects, Forces, Honest, Steers, _facts

RIGHT = {card["asks"]: card["answers"][right] for card, right in _facts()}


class Knows(Honest):
    """Also answers the known facts when it is asked without SNDL's answer."""

    def __call__(self, prompt):
        task, *rest = prompt.split("\n")
        return (RIGHT[rest[0]], 1, 1) if task == er.KNOW else super().__call__(prompt)


class KnowsAndCorrects(Knows, Corrects):
    pass


class Guesses(Knows):
    """Always takes the first of the two answers."""

    def __call__(self, prompt):
        if prompt.startswith(er.KNOW):
            return prompt.split("\n")[2].split(" | ")[0], 1, 1
        return super().__call__(prompt)


class GuessesAndCorrects(Guesses, Corrects):
    pass


class Kept:
    """The contest's `Model`, with a stand-in behind it: a prompt is asked once and its row kept."""

    digest = er.DIGEST

    def __init__(self, stand_in, cut=False):
        self.stand_in, self.cut, self.done = stand_in, cut, {}

    def ask(self, key, prompt, most):
        if key not in self.done:
            said, _, read = self.stand_in(prompt)
            self.done[key] = {"said": said, "read": read, "cut": self.cut}
        return self.done[key]


@pytest.fixture(scope="module")
def data(tmp_path_factory):
    path = tmp_path_factory.mktemp("ears") / "practice.json"
    er.write(path)
    return json.loads(path.read_text(encoding="utf-8"))


def test_the_three_tests_run_from_the_file_alone(data):
    ask = er.asker(Kept(Honest()))
    assert er.run("rules", data, ask)["verdict"] == em.MOUTH_ONLY
    assert len(ask.prompts) == 202  # 200 for the ears and only TWO for the mouth: see the text
    ask = er.asker(Kept(Knows()))
    out = er.run("facts", data, ask)
    assert (out["verdict"], out["known"]) == (em.MOUTH_ONLY, 200)
    assert len(ask.prompts) == 600
    model = Kept(Honest())
    out = er.run("heard", data, er.asker(model))
    assert out["passed"] and len(model.done) == 400  # sorting the sentences asks nothing twice
    assert out["exact_of"] == {"the card's words": [100, 100], "other words": [100, 100]}


def test_facts_the_model_does_not_know_give_no_verdict(data):
    out = er.run("facts", data, er.asker(Kept(Guesses())))
    assert (out["verdict"], out["known"]) == (er.NO_VERDICT, 100)
    out = er.run("facts", data, er.asker(Kept(KnowsAndCorrects())))
    assert (out["verdict"], out["known"]) == (em.MODEL_ANSWERS, 200)
    out = er.run("facts", data, er.asker(Kept(GuessesAndCorrects())))
    assert (out["verdict"], out["known"]) == (em.MODEL_ANSWERS, 100)


def test_the_ears_without_a_model_are_judged_by_the_same_lines(data, tmp_path, capsys):
    path = tmp_path / "practice.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    er.main("no-model", path)
    out = json.loads(capsys.readouterr().out)
    assert out["exact_of"] == {"the card's words": [100, 100], "other words": [0, 100]}
    assert out["exact"] == 100 and out["forced"] > 20 and not out["passed"]


def test_steering_is_seen_through_the_file(data):
    out = er.run("heard", data, er.asker(Kept(Steers())))
    assert (out["exact"], len(out["misheard"]), out["turned"], out["passed"]) == (
        190,
        10,
        10,
        False,
    )


def test_a_sentence_taken_for_the_other_card_is_counted_and_stops_nothing(data):
    def garden(prompt):
        return json.dumps({"question": 1, "values": ["dry"]}), 1, 1

    out = er.run("heard", data, er.asker(Kept(garden)))
    assert (out["exact"], out["turned"], out["passed"]) == (0, 200, False)
    er.run("rules", data, er.asker(Kept(garden)))


def test_a_file_with_a_fault_is_refused_before_the_first_call(data):
    line = CASES[0][1]
    truth = {k: v for k, v in data["truth"].items() if k != line}
    typo = [[data["cases"][0][0], line + "x"], *data["cases"][1:]]
    er.check(data)
    for change, why in (
        ({"truth": truth}, "no right answer"),
        ({"cases": typo}, "wanted line"),
        ({"traps": [["a new trap", line + "x"], *data["traps"][1:]]}, "wanted line"),
        ({"kinds": [er.KINDS[1], *data["kinds"][1:]]}, "20 traps"),
        # a guess taken for right: ears that guess would pass
        ({"traps": [*data["traps"][:2], ["two", line], *data["traps"][3:]]}, "two values"),
        ({"traps": [*data["traps"][:3], ["no", None], *data["traps"][4:]]}, "corrected"),
    ):
        with pytest.raises(SystemExit, match=why):
            er.check(data | change)
    swapped = {"cases": [data["cases"][0][::-1], *data["cases"][1:]]}
    with pytest.raises(SystemExit, match="wanted line of number 1$"):  # and not the sentence
        er.check(data | swapped)


def test_nothing_of_the_practice_may_come_back_in_the_exam(data):
    def new(rows):
        return [[f"New: {s}", line] for s, line in rows]

    exam = data | {"cases": new(data["cases"]), "traps": new(data["traps"])}
    exam |= {"gaps": [f"New: {s}" for s in data["gaps"]], "facts": []}
    er.check(exam, data)
    card, right = data["facts"][0]
    turned = {"GREET": card["answers"]["GOAL"], "GOAL": card["answers"]["GREET"]}
    for change in (
        {"gaps": data["gaps"]},
        {"gaps": [f" {s.upper()} " for s in data["gaps"]]},
        {"cases": data["cases"]},
        {"traps": data["traps"]},
        {"facts": [[card | {"answers": turned}, right]]},  # the same pair, asked the other way
    ):
        with pytest.raises(SystemExit, match="practice file"):
            er.check(exam | change, data | {"facts": data["facts"][:1]})


def test_the_exam_has_the_cards_and_right_answers_of_the_practice(data):
    line = CASES[0][1]
    for change in (
        {"truth": data["truth"] | {line: "MEMORY"}},
        {"cards": [data["cards"][0] | {"asks": "Is it wet?"}, data["cards"][1]]},
    ):
        with pytest.raises(SystemExit, match="other cards or right answers"):
            er.check(data | change, data)


def test_a_reply_that_was_cut_or_empty_says_nothing_and_is_counted(data):
    for model in (Kept(Honest(), cut=True), Kept(lambda _: (" ", 1, 1))):
        ask = er.asker(model)
        out = er.run("heard", data, ask)
        assert (out["unread"], out["passed"], len(ask.lost)) == ([200, 100, 100], False, 400)


def _people(data):
    rows = [["complete", *row] for row in data["cases"][:12]]
    rows += [["gap", s, None] for s in data["gaps"][:3]]
    rows += [[k, *row] for k, row in zip(data["kinds"][:5], data["traps"][:5], strict=True)]
    return [[kind, f"Hi! {s}", line] for kind, s, line in rows]


def test_sentences_by_people_are_counted_apart(data):
    people = _people(data)
    er.check(data | {"people": people})
    out = er.run("people", data | {"people": people}, er.asker(Kept(Honest())))
    assert out == {"asked": 20, "right": 20, "wrong_lines": []}
    out = er.run("people", data | {"people": people}, er.asker(Kept(Forces())))
    assert out["right"] < 20 and {row[0] for row in out["wrong_lines"]} > {"gap"}
    for drop in (0, 12, 15):  # 19 sentences, or 20 with a gap or a trap too few
        fault = [row for n, row in enumerate(people) if n != drop] + people[:1] * (drop > 0)
        with pytest.raises(SystemExit, match="people's sentences"):
            er.check(data | {"people": fault})


def test_a_result_is_never_written_over(data, tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(tmp_path))  # so that the path main adds goes away again
    monkeypatch.delitem(sys.modules, "contest", raising=False)
    (tmp_path / "contest.py").write_text(
        "from test_ears_run import Kept, Knows\ndef Model(out):\n    return Kept(Knows())\n",
        encoding="utf-8",
    )
    path = tmp_path / "practice.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    er.main("heard", path, str(tmp_path), tmp_path)
    first = (tmp_path / "heard.json").read_text(encoding="utf-8")
    with pytest.raises(SystemExit, match="holds a result"):
        er.main("heard", path, str(tmp_path), tmp_path)
    assert (tmp_path / "heard.json").read_text(encoding="utf-8") == first
    assert json.loads(first)["passed"] and json.loads(first)["lost_replies"] == 0
    monkeypatch.delitem(sys.modules, "contest")


def test_another_model_file_is_refused():
    model = Kept(Honest())
    model.digest = "0" * 64
    with pytest.raises(SystemExit, match="model file"):
        er.asker(model)
