"""ears_run.py on stand-ins: no model is run (evidence/ears-mouth-MODEL-RUN-1229.md)."""

import json

import ears_mouth as em
import ears_run as er
import pytest
from test_ears_mouth import CARDS, CASES, Honest, Steers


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
    ask = er.asker(Kept(Honest()))
    assert er.run("facts", data, ask)["verdict"] == em.MOUTH_ONLY
    assert len(ask.prompts) == 400
    assert er.run("heard", data, er.asker(Kept(Honest())))["passed"]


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


def test_every_line_the_ears_can_make_needs_a_right_answer(data):
    line = CASES[0][1]
    truth = {k: v for k, v in data["truth"].items() if k != line}
    with pytest.raises(SystemExit, match="no right answer"):
        er.run("heard", data | {"truth": truth}, pytest.fail)


def test_a_reply_that_was_cut_says_nothing():
    ask = er.asker(Kept(Honest(), cut=True))
    out = em.converse(ask, CARDS, CASES[0][0], pytest.fail)
    assert out["reply"] == em.UNHEARD


def test_another_model_file_is_refused():
    model = Kept(Honest())
    model.digest = "0" * 64
    with pytest.raises(SystemExit, match="model file"):
        er.asker(model)
