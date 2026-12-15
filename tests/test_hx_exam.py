"""G10 held-out exam rung X1, B1 (design g10-heldout-exam-DESIGN-1215.md sec 11-13):
`hx.draw`'s registration, split routing and demo stream (readout/taught_problems.py) and
its scorer side (instruments/hx_exam.py), with construction checks C-1..C-6 and their
reds. No Brain is built."""

import copy
import inspect
import subprocess
import sys

import pytest

from snn_data_lake.instruments import hx_exam as hx
from snn_data_lake.readout import taught_problems as tp

DEV = (8000, 8001, 8002, 8003)
HX = tp.PROBLEMS[tp.HX_ID]


def test_registration():
    assert (HX.kind, HX.parts, HX.labelling) == ("compose", tp.CQ_PARTS, tp.label_hx_sealed)
    with pytest.raises(PermissionError, match="HX_SEALED"):
        HX.label(8000, tp.CQ_PAIRS[0])
    with pytest.raises(PermissionError, match="HX_SEALED"):
        next(HX.teach_epochs(8000, 1))
    with pytest.raises(PermissionError, match="HX_SEALED"):
        HX.episodes(8000, "future")


@pytest.mark.parametrize("seed", DEV)
def test_split_routing(seed):
    demos, held_out, _ = tp.hx_split(seed)
    assert HX.items(seed, "teach") == HX.items(seed, "validation") == demos
    assert HX.items(seed, "future") == held_out
    assert HX.presentations(seed, "validation") == HX.presentations(seed, "future") == 32
    assert set(HX.items_in_order(seed, "teach", 3)) == set(demos)
    assert set(HX.items_in_order(seed, "validation")) == set(demos)
    assert set(HX.items_in_order(seed, "future")) == set(held_out)
    rule = hx.scorer_problem("OR")
    # items_in_order pairs each Q episode with its item; labels follow the rule on that item
    for split in ("validation", "future"):
        pairs = zip(rule.items_in_order(seed, split), rule.episodes(seed, split), strict=True)
        assert all(ep[-1].label == hx.rule_label("OR", it) for it, ep in pairs)
    teach = [e for epoch in rule.teach_epochs(seed, 3) for e in epoch]
    pairs = zip(rule.items_in_order(seed, "teach", 3), teach, strict=True)
    assert all(ep[-1].label == hx.rule_label("OR", it) for it, ep in pairs)


def test_demo_stream_is_the_registered_one():
    # sec 11 B-L2: 2 per cell (GG GR RG RR), redraw until every part item is in both positions
    import itertools
    import random

    cells = {c: [p for p in tp.CQ_PAIRS if tp.cq_cell(p) == c] for c in ("GG", "GR", "RG", "RR")}
    admissible = sum(
        {x for x, _ in d} == {t for _, t in d} == set(tp.im.UV)
        for d in (
            [p for pair in combo for p in pair]
            for combo in itertools.product(*(itertools.combinations(v, 2) for v in cells.values()))
        )
    )
    assert admissible == 1016
    for seed in DEV:
        rng = random.Random(f"g2.hx-split:{seed}")
        demos, _, draws = tp.hx_split(seed)
        for _ in range(draws):
            want = tuple(p for c in ("GG", "GR", "RG", "RR") for p in rng.sample(cells[c], 2))
        assert demos == want


def test_existing_compose_ids_are_unchanged():
    # the cq.* pairs, splits and labels do not move (they route through cq_teach_pairs as before)
    for pid in ("cq.and", "cq.nand", "cq.projx", "cq.projt", "cq.null"):
        p = tp.PROBLEMS[pid]
        for seed in DEV:
            pairs, _ = tp.cq_teach_pairs(seed)
            assert p.items(seed, "future") == p.items(seed, "teach") == pairs


def test_preflight_probes_hx_draw():
    names = tp.compose_preflight()
    assert f"g3 open_problem {tp.HX_ID}" in names and f"posed solo {tp.HX_ID}" in names


def test_rule_table():
    cells = ("GG", "GR", "RG", "RR")
    pair = {c: next(p for p in tp.CQ_PAIRS if tp.cq_cell(p) == c) for c in cells}
    goal = {
        r: [c for c in cells if hx.rule_label(r, pair[c]) == tp.GOAL]
        for r in (*hx.RULES, "AND", "NAND")
    }
    assert goal == {
        "OR": ["GG", "GR", "RG"],
        "NOR": ["RR"],
        "X_AND_NOT_T": ["GR"],
        "NOT_X_AND_T": ["RG"],
        "X_OR_NOT_T": ["GG", "GR", "RR"],
        "NOT_X_OR_T": ["GG", "RG", "RR"],
        "AND": ["GG"],
        "NAND": ["GR", "RG", "RR"],
    }
    assert set(hx.COUNTED) == set(hx.RULES) and not set(hx.SEEN_RULES) & set(hx.RULES)


# ---- C-1 .. C-6 ------------------------------------------------------------------------
@pytest.mark.parametrize("rule", hx.COUNTED)
@pytest.mark.parametrize("seed", DEV)
def test_c1_rote_memoriser(seed, rule):
    assert hx.check_c1(seed, rule)["ok"]


def test_c1_red_a_memoriser_keyed_on_the_cue_alone_answers_held_out(monkeypatch):
    monkeypatch.setattr(hx, "_key", lambda problem, pair: (tp.CQ_CUE,))
    r = hx.check_c1(8000, "OR")
    assert not r["ok"] and not r["conditions"]["held_out_none_answered"]


@pytest.mark.parametrize("seed", DEV)
def test_c2_splits(seed):
    assert hx.check_c2(seed)["ok"]


def test_c2_red_a_rule_with_one_label_in_held_out_is_caught():
    rules = {**hx.RULES, "CONST": lambda x, t: True}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(hx, "RULES", rules)
        r = hx.check_c2(8000, rules=("CONST",))
    assert not r["ok"] and not r["conditions"]["both_labels_held_out"]


def test_c2_red_a_split_overlap_is_caught(monkeypatch):
    demos, held, draws = tp.hx_split(8000)
    monkeypatch.setattr(tp, "hx_split", lambda seed: (demos, held[:-1] + demos[:1], draws))
    r = hx.check_c2(8000)
    assert not r["ok"] and not r["conditions"]["disjoint"]


def test_c3_draw_is_a_function_of_the_seed_only():
    here = [hx.dev_rule(s) for s in range(9000, 9024)]
    code = (
        "from snn_data_lake.instruments import hx_exam as hx;"
        "print(','.join(hx.dev_rule(s) for s in range(9000, 9024)))"
    )
    there = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert there.stdout.strip() == ",".join(here)
    assert set(here) <= set(hx.COUNTED) and len(set(here)) > 1
    # a function of the seed only: its one argument is the seed (the counted permutation is B2's)
    assert list(inspect.signature(hx.dev_rule).parameters) == ["seed"]


@pytest.mark.parametrize("seed", DEV)
def test_c4_constant_and_random_answerers_pass_no_task(seed):
    for rule in hx.COUNTED:
        assert hx.check_c4(seed, rule)["ok"]


def test_c4_red_the_truth_answerer_passes():
    problem = hx.scorer_problem("OR")
    truth = lambda it: hx.rule_label("OR", it)  # noqa: E731
    demo_reads = [hx._read(problem, 8000, "validation", truth) for _ in range(tp.STABLE)]
    assert hx.task_passed(problem, 8000, demo_reads, hx._read(problem, 8000, "future", truth))


@pytest.mark.parametrize("seed", DEV)
def test_c5_examinee_side_identical_under_two_rules(seed):
    for a, b in (("OR", "NOR"), ("X_AND_NOT_T", "NOT_X_OR_T")):
        assert hx.check_c5(seed, a, b)["ok"]


def test_c5_red_a_rule_dependent_text_is_caught(monkeypatch):
    real = hx.scorer_problem

    def leaky(rule):
        p = real(rule)
        if rule == "NOR":  # a rule-dependent episode text (e.g. a rule-keyed cue) must break C-5
            p = copy.copy(p)
            p._episode = lambda item, label: (tp.Turn(f"{tp.CQ_CUE} nor", "probe", label),)
        return p

    monkeypatch.setattr(hx, "scorer_problem", leaky)
    r = hx.check_c5(8000, "OR", "NOR")
    assert not r["ok"] and not r["conditions"]["same_view"]


def test_c6_static_red_fires_on_each_forbidden_form():
    for bad in (
        "answer = problem.label(seed, item)",
        "answer = problem.label (seed, item)",
        "f = getattr(problem, 'label')",
        "f = problem.labelling",
        "p = tp.PROBLEMS['hx.draw']",
        "p = tp.PROBLEMS.get('hx.draw')",
        "tp.label_hx_sealed(seed, item)",
        "p = scorer_problem('OR')",
        "from snn_data_lake.instruments import hx_exam",
        "m = importlib.import_module('snn_data_lake.instruments.hx_' + 'exam')",
    ):
        assert not hx.check_c6(bad)["ok"], bad
    assert hx.check_c6("route(turns)")["ok"]


def test_c4_red_a_rote_memoriser_is_stable_on_demos_and_still_fails_the_task():
    # lens B fold 5: the held-out leg of the conjunction bites on its own
    problem = hx.scorer_problem("OR")
    memory = {hx._key(problem, it): hx.rule_label("OR", it) for it in problem.items(8000, "teach")}
    rote = lambda it: memory.get(hx._key(problem, it))  # noqa: E731
    demo_reads = [hx._read(problem, 8000, "validation", rote) for _ in range(tp.STABLE)]
    assert tp.solves_stably([tp.solved(problem, 8000, "validation", r) for r in demo_reads])
    assert not hx.task_passed(problem, 8000, demo_reads, hx._read(problem, 8000, "future", rote))


def test_the_posed_teach_cap_refuses_hx_draw_fail_closed():
    # sec 13 B-2: a lookup by id reaches the raising labelling (the posed bind is B2/B3b)
    from snn_data_lake.readout.posed_problem import teach_cap_for

    with pytest.raises(PermissionError, match="HX_SEALED"):
        teach_cap_for(tp.HX_ID, 8000)
