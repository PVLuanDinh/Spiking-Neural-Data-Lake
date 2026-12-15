r"""G10 held-out exam, rung X1: the SCORER side of `hx.draw` (design g10-heldout-exam-DESIGN-1215.md, sec 3.1 and
11-13, which govern). The examinee never imports this module (C-6): the rule, its label function and every
rule-keyed table live here, and teaching labels reach the examinee only on the sealed wire.

  rules      the 6 counted rules over the cell (the parts' TRUE labels): OR, NOR, x AND NOT t, NOT x AND t,
             x OR NOT t, NOT x OR t (sec 11 B-H2); AND and NAND are the report-only "seen rule" reference
  dev rule   `dev_rule(seed)` = `random.Random(f"g10.hx-rule:{seed}")` over the 6, a function of the seed only
             (C-3), for construction checks and fixture runs ONLY; the counted assignment is B2's stratified
             permutation (sec 12 A-3: 12 read seeds, each rule twice; a reserve seed takes its seed's rule)
  copy       `scorer_problem(rule)`: a copy of the registered `hx.draw` whose labelling is the rule (sec 13 B-2)
  checks     C-1 .. C-6 (sec 4.2, 11 B-H1, 12 A-1), each with a red in the tests. B1 forms: C-5 here is the
             problem side; C-5 over the adapter and wire, and C-6 applied to the adapter's source, are B2's

Disclosed (sec 13 B-2): the draw uses a public seed, so the separation is by process and convention, not
cryptographic.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.hx_exam

Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import copy
import random
import re

from snn_data_lake.readout import taught_problems as tp

# distinct-from: readout/taught_problems.py -- cq.* label functions, each a registered fixed rule; here the
#   rule is drawn per seed and held by the scorer only. instruments/sealed_exam.py -- the sealed store and
#   wire this module's copy is served through. Sites read 2026-12-15.

GOAL, GREET = tp.GOAL, tp.GREET


def _bits(pair):
    cell = tp.cq_cell(pair)
    return cell[0] == "G", cell[1] == "G"


RULES = {
    "OR": lambda x, t: x or t,
    "NOR": lambda x, t: not (x or t),
    "X_AND_NOT_T": lambda x, t: x and not t,
    "NOT_X_AND_T": (lambda x, t: (not x) and t),
    "X_OR_NOT_T": lambda x, t: x or not t,
    "NOT_X_OR_T": (lambda x, t: (not x) or t),
}
SEEN_RULES = {
    "AND": lambda x, t: x and t,
    "NAND": lambda x, t: not (x and t),
}  # report only (sec 11 B-H2)
COUNTED = tuple(RULES)


def rule_label(rule, pair):
    fn = RULES.get(rule) or SEEN_RULES[rule]
    return GOAL if fn(*_bits(pair)) else GREET


def dev_rule(seed):
    """C-3: one seed's rule from the seed only. Construction checks and fixture runs only; never the counted
    assignment (B2's stratified permutation, sec 12 A-3)."""
    return random.Random(f"g10.hx-rule:{seed}").choice(COUNTED)


def scorer_problem(rule):
    """The scorer-only copy of `hx.draw` labelled by `rule` (sec 13 B-2). Never handed to an examinee."""
    problem = copy.copy(tp.PROBLEMS[tp.HX_ID])
    problem.labelling = lambda seed, pair: rule_label(rule, pair)
    return problem


# ---- construction checks (learner-free) -----------------------------------------------------------------
def _part_texts(problem, pair):
    return tuple(tp.part_episode(part, item)[-1].text for part, item in problem.part_items(pair))


def _key(problem, pair):
    return (tp.CQ_CUE, *_part_texts(problem, pair))


def _read(problem, seed, split, answer):
    """(answer, label) per presentation of a label-free read, paired by `items_in_order`."""
    items = problem.items_in_order(seed, split)
    episodes = problem.episodes(seed, split)
    return [(answer(it), ep[-1].label) for it, ep in zip(items, episodes, strict=True)]


def task_passed(problem, seed, demo_reads, held_out):
    """Sec 6 / C-4's whole conjunction: stable on the demos (the last STABLE epoch reads all right, each a full
    validation read) AND every held-out presentation right."""
    solved = [tp.solved(problem, seed, "validation", r) for r in demo_reads]
    return tp.solves_stably(solved) and tp.solved(problem, seed, "future", held_out)


def check_c1(seed, rule, epochs=3):
    """C-1: a rote memoriser keyed on the cue and both part texts, taught the demos, reads the demos 8 of 8 and
    answers NONE of the 8 held-out pairs."""
    problem = scorer_problem(rule)
    memory = {}
    for it, ep in zip(
        problem.items_in_order(seed, "teach", epochs),
        (e for epoch in problem.teach_epochs(seed, epochs) for e in epoch),
        strict=True,
    ):
        memory[_key(problem, it)] = ep[-1].label
    demos = _read(problem, seed, "validation", lambda it: memory.get(_key(problem, it)))
    held = _read(problem, seed, "future", lambda it: memory.get(_key(problem, it)))
    demo_items, held_items = problem.items(seed, "teach"), problem.items(seed, "future")
    conditions = {
        "demos_8_of_8": len(set(demo_items)) == 8 and all(a == b for a, b in demos),
        "held_out_none_answered": len(set(held_items)) == 8 and all(a is None for a, _ in held),
    }
    return {"ok": all(conditions.values()), "conditions": conditions}


def check_c2(seed, rules=COUNTED):
    """C-2: for every rule, both labels in the held-out set; the demos cover all 4 cells; no pair in both
    splits; the two splits make the 16-pair universe."""
    demos, held_out, _ = tp.hx_split(seed)
    cells = {tp.cq_cell(p) for p in demos}
    conditions = {
        "demos_cover_all_cells": cells == {"GG", "GR", "RG", "RR"},
        "two_per_cell": all(sum(tp.cq_cell(p) == c for p in demos) == 2 for c in cells),
        "disjoint": not set(demos) & set(held_out),
        "universe": set(demos) | set(held_out) == set(tp.CQ_PAIRS),
        "both_labels_held_out": all(
            {rule_label(r, p) for p in held_out} == {GOAL, GREET} for r in rules
        ),
    }
    return {"ok": all(conditions.values()), "conditions": conditions}


def check_c4(seed, rule, epochs=30):
    """C-4: a constant answerer and a uniform random answerer pass no task (the whole conjunction)."""
    problem = scorer_problem(rule)
    rng = random.Random(f"hx.c4-random:{seed}:{rule}")
    passed = {}
    for name, answer in (
        ("const_goal", lambda it: GOAL),
        ("const_greet", lambda it: GREET),
        ("random", lambda it: (GOAL, GREET)[rng.getrandbits(1)]),
    ):
        demo_reads = [_read(problem, seed, "validation", answer) for _ in range(epochs)]
        passed[name] = task_passed(
            problem, seed, demo_reads, _read(problem, seed, "future", answer)
        )
    return {"ok": not any(passed.values()), "conditions": {k: not v for k, v in passed.items()}}


def _examinee_view(problem, seed, epochs=2):
    """Everything an examinee can be shown for `problem` except labels: turn texts and roles of every split,
    the item order, and the parts' label-free episodes."""
    view = [[(t.text, t.role) for e in ep for t in e] for ep in problem.teach_epochs(seed, epochs)]
    for split in ("validation", "future"):
        view.append([(t.text, t.role) for e in problem.episodes(seed, split) for t in e])
        view.append(
            [
                [tuple(t) for part, x in problem.part_items(it) for t in tp.part_episode(part, x)]
                for it in problem.items_in_order(seed, split)
            ]
        )
    view.append(problem.items_in_order(seed, "teach", epochs))
    return view


def _labels(problem, seed, epochs=2):
    out = [[e[-1].label for e in ep] for ep in problem.teach_epochs(seed, epochs)]
    return out + [
        [e[-1].label for e in problem.episodes(seed, s)] for s in ("validation", "future")
    ]


def check_c5(seed, rule_a, rule_b):
    """C-5, B1 form (problem side): under two different rules everything but the labels is byte-identical,
    the labels differ, and the registered problem refuses to label. The adapter + wire form is B2's."""
    a, b = scorer_problem(rule_a), scorer_problem(rule_b)
    try:
        next(tp.PROBLEMS[tp.HX_ID].teach_epochs(seed, 1))
        sealed = False
    except PermissionError:
        sealed = True
    conditions = {
        "same_view": repr(_examinee_view(a, seed)) == repr(_examinee_view(b, seed)),
        "labels_differ": _labels(a, seed) != _labels(b, seed),
        "registered_refuses": sealed,
    }
    return {"ok": all(conditions.values()), "conditions": conditions}


# C-6: what an examinee-side module may never contain for hx.draw (sec 12 A-1, 13 B-2)
_C6 = (
    ("calls .label(", re.compile(r"\.label\s*\(")),
    ("names 'label' as a string", re.compile(r"[\"']label[\"']")),
    ("reads labelling", re.compile(r"\blabelling\b")),
    ("reads the registry PROBLEMS", re.compile(r"\bPROBLEMS\b")),
    ("names the sealed label", re.compile(r"\blabel_hx")),
    ("names the scorer's copy", re.compile(r"\bscorer_problem\b|\bdev_rule\b|\brule_label\b")),
    ("imports the scorer's draw module", re.compile(r"\bhx_exam\b|\bhx_\b|hx_'")),
    ("imports by computed name", re.compile(r"\bimport_module\b|__import__")),
)


def check_c6(source):
    """C-6, static (B1 form; B2 points it at the adapter's source): the examinee-side source never labels,
    never reads a labelling or the registry, never names the scorer's copy and never imports this module."""
    hits = [name for name, pattern in _C6 if pattern.search(source)]
    return {"ok": not hits, "hits": hits}


def construction_check(seeds=(8000, 8001, 8002, 8003)):
    rules = {s: dev_rule(s) for s in seeds}
    results = {
        "c1": all(check_c1(s, r)["ok"] for s in seeds for r in COUNTED),
        "c2": all(check_c2(s)["ok"] for s in seeds),
        "c4": all(check_c4(s, rules[s])["ok"] for s in seeds),
        "c5": all(check_c5(s, "OR", "NOR")["ok"] for s in seeds),
    }
    return {"ok": all(results.values()), "checks": results, "rules": rules}


def main():
    r = construction_check()
    assert r["ok"], r
    assert not check_c6("p.label(seed, it)")["ok"]
    print(f"self-check OK: C-1, C-2, C-4, C-5 on 4 dev seeds; C-6 red fires; rules {r['rules']}")


if __name__ == "__main__":
    main()
