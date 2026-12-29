"""ears_run.py on stand-ins: no model is run (evidence/ears-mouth-MODEL-RUN-1229.md)."""

import json

import ears_mouth as em
import ears_run as er
import pytest
from test_ears_mouth import CARDS, CASES, Corrects, Honest, Steers, _facts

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
    assert er.run("heard", data, er.asker(Kept(Honest())))["passed"]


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
    assert out["exact"] == 200 and out["forced"] > 20 and not out["passed"]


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
    ):
        with pytest.raises(SystemExit, match=why):
            er.check(data | change)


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
        {"cases": data["cases"]},
        {"traps": data["traps"]},
        {"facts": [[card | {"answers": turned}, right]]},  # the same pair, asked the other way
    ):
        with pytest.raises(SystemExit, match="practice file"):
            er.check(exam | change, data | {"facts": data["facts"][:1]})


def test_a_reply_that_was_cut_says_nothing():
    ask = er.asker(Kept(Honest(), cut=True))
    out = em.converse(ask, CARDS, CASES[0][0], pytest.fail)
    assert out["reply"] == em.UNHEARD


def test_another_model_file_is_refused():
    model = Kept(Honest())
    model.digest = "0" * 64
    with pytest.raises(SystemExit, match="model file"):
        er.asker(model)
