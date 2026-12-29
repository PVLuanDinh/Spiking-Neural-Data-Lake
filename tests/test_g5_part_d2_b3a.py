"""Exam X1 B3a (G10 design PR 106 sec 12-13; build note 2): compose_dev's planted mode under a
rule passed in by the scorer, and cq_tshuf_screen on hx's own held-out split. hx.draw is registered
by G10's B1; until it lands these reds register a LOCAL stub (parts as cq.*, labelling raises)."""

import pytest

from snn_data_lake.instruments import g5_part_d2 as d2
from snn_data_lake.readout import taught_problems as tp

G, R = tp.GOAL, tp.GREET
B = {G: True, R: False}
L = {True: G, False: R}


def _scorer_rule(name):
    """The scorer's rule (instruments.hx_exam, G10 B1) as (name, fn over the parts' LABELS)."""
    from snn_data_lake.instruments import hx_exam

    fn = hx_exam.RULES[name]
    return name, lambda x, t: L[fn(B[x], B[t])]


#: the six exam rules over the parts' LABELS (sec 11), as the scorer passes them in
RULES = {
    name: _scorer_rule(name)[1]
    for name in ("OR", "NOR", "X_AND_NOT_T", "NOT_X_AND_T", "X_OR_NOT_T", "NOT_X_OR_T")
}


def _raises(seed, item):
    raise AssertionError("hx.draw's labelling was called on the examinee side")


@pytest.fixture
def hx(monkeypatch):
    if "hx.draw" not in tp.PROBLEMS:  # B1 not landed: a local stub
        monkeypatch.setitem(
            tp.PROBLEMS,
            "hx.draw",
            tp.Problem("hx.draw", "compose", labelling=_raises, parts=tp.CQ_PARTS),
        )
    return tp.PROBLEMS["hx.draw"]


def test_rule_is_required_for_hx_and_refused_elsewhere(hx):
    with pytest.raises(d2.D2Refused, match="rule"):
        d2.compose_dev(9901, "hx.draw", planted=True)
    with pytest.raises(d2.D2Refused, match="rule"):
        d2.compose_dev(9901, "hx.draw", rule=("OR", RULES["OR"]))  # not planted
    with pytest.raises(d2.D2Refused, match="rule"):
        d2.compose_dev(9901, "cq.and", planted=True, rule=("OR", RULES["OR"]))
    with pytest.raises(d2.D2Refused, match="rule"):
        d2.cq_tshuf_screen(9901, "hx.draw")
    with pytest.raises(d2.D2Refused, match="rule"):
        d2.cq_tshuf_screen(9901, "cq.and", rule=("OR", RULES["OR"]))
    for bad in (RULES["OR"], ("OR",), (1, RULES["OR"]), ("OR", "x")):
        with pytest.raises(d2.D2Refused, match="rule"):
            d2.compose_dev(9901, "hx.draw", planted=True, rule=bad)


def test_ruled_view_labels_by_the_rule_and_leaves_the_registry(hx):
    v = d2._ruled(hx, ("OR", RULES["OR"]))
    for it in hx.items(9901, "future"):
        x, t = (tp.PROBLEMS[p].label(9901, z) for p, z in hx.part_items(it))
        assert v.label(9901, it) == RULES["OR"](x, t)
    assert tp.PROBLEMS["hx.draw"] is hx and hx.labelling is not v.labelling


def test_tshuf_screen_reads_hx_split_under_the_rule(hx, monkeypatch):
    seen = []
    real = type(hx).items_in_order

    def spy(self, seed, split, epochs=None):
        seen.append((self.id, split))
        return real(self, seed, split, epochs)

    monkeypatch.setattr(type(hx), "items_in_order", spy)
    for name, fn in RULES.items():
        assert isinstance(d2.cq_tshuf_screen(9901, "hx.draw", rule=(name, fn)), bool)
    assert set(seen) == {("hx.draw", "future")}
    seen.clear()
    d2.cq_tshuf_screen(9901, "cq.and")
    assert seen == [("cq.and", "future")]


def test_seed_met_default_is_unchanged():
    delivered = [(G, G), (G, R), (R, G), (G, R), (R, G), (G, G), (G, R), (R, G)]
    fn = d2.CQ_MAPS["cq.and"]
    labels = [fn(*d) for d in delivered]
    rec = {
        "parts_exact": True,
        "preconditions": dict.fromkeys(d2.CQ_Q_INDEPENDENT + d2.CQ_Q_DEPENDENT, True),
        "labels": labels,
        "delivered": delivered,
        "answers": {
            "INTACT": labels,
            "NEUTER": [R] * 8,
            "RESET": [R] * 8,
            "TSHUF": [fn(*d) for d in d2.cq_tshuf_delivery(delivered)],
        },
        "credit_step": 0.1,
        "dw": {"ii.xor": -1.0, "ii.twin": -1.0},
        "role": "NOT_AND",
    }
    assert d2.cq_seed_met(rec) == ("MET", [])
    assert d2.cq_seed_met(rec, fn=fn, signature=d2.CQ_SIGNATURES["cq.and"]) == ("MET", [])
    rec["dw"] = {"ii.xor": 1.0, "ii.twin": 1.0}
    assert d2.cq_seed_met(rec) == ("NOT MET", ["sign_by_role"])
    assert d2.cq_seed_met(rec, fn=fn, signature=None) == ("MET", [])


@pytest.mark.slow
@pytest.mark.parametrize("name", sorted(RULES))
def test_planted_hx_runs_under_each_rule_on_one_fixture(hx, name):
    rec = d2.compose_dev(9901, "hx.draw", planted=True, rule=(name, RULES[name]))
    assert "refused" not in rec and "void" not in rec, rec.get("refused") or rec.get("void")
    assert rec["rule"] == name and rec["verdict"] in ("MET", "NOT MET", "NOT READ")
    assert rec["parts_exact"]
    assert len(rec["demo_solved_per_epoch"]) == d2.CQ_TEACHES // 8 and "demo_stable" in rec
    truth = [RULES[name](*d) for d in rec["delivered"]]
    assert rec["labels"] == truth
    if tp.PROBLEMS["hx.draw"].labelling is _raises:  # the stub: cq.and's 8 pairs, no RR cell
        # OR / NOR are constant there, so the screen reads NOT READ: a stub artefact, not B0 data.
        # B3a acceptance is re-run on B1's real registration (fixture switches over) before B0.
        assert (rec["verdict"] == "NOT READ") == (name in ("OR", "NOR"))
    print(name, rec["verdict"], rec["verdict_reasons"], rec["role"], rec["dw"], rec["accuracy"])


def test_ruled_view_equals_the_scorer_copy(hx):
    from snn_data_lake.instruments import hx_exam

    assert set(RULES) == set(hx_exam.COUNTED)
    for name in hx_exam.COUNTED:
        mine, theirs = d2._ruled(hx, _scorer_rule(name)), hx_exam.scorer_problem(name)
        for split in ("teach", "future"):
            for it in hx.items(9901, split):
                assert mine.label(9901, it) == theirs.label(9901, it)


def test_b0_read_rule():
    rec = {
        "seed": 1,
        "demo_stable": True,
        "answers": {"INTACT": [G, R]},
        "labels": [G, R],
        "credit_step": 0.1,
        "dw": {"ii.xor": -0.3, "ii.twin": 0.1},
        "verdict": "MET",
    }
    bad = {**rec, "seed": 2, "demo_stable": False}
    wrong = {**rec, "seed": 3, "answers": {"INTACT": [R, R]}}
    r = d2.hx_b0_read({"OR": [rec, bad, rec, rec], "NOR": [rec, bad, wrong, rec]})
    assert not r["OR"]["fail"] and r["OR"]["missed"] == [2]
    assert r["NOR"]["fail"] and r["NOR"]["missed"] == [2, 3]
    assert r["OR"]["signatures"][0] == {"ii.xor": -1, "ii.twin": 0}
