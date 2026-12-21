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
import hashlib
import json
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


def rule_fn(rule):
    """`rule` as (name, fn(label_x, label_t) -> label) over the parts' LABELS, the form G5's compose_dev(rule=)
    takes (B3a). Scorer / B0 side only."""
    fn = RULES.get(rule) or SEEN_RULES[rule]
    return rule, lambda lx, lt: GOAL if fn(lx == GOAL, lt == GOAL) else GREET


# ---- B2: the counted assignment, the arms and the scorer-side reading (sec 12 A-1, A-3, B-1) ----------------
TSHUF_SHIFT = (
    4  # = G5's CQ_SHIFT: pair j of the distinct held-out pairs is sent pair (j + 4)'s part episodes
)
ARMS = ("INTACT", "NEUTER", "RESET", "TSHUF", "CONST")  # the held-out read arms, in read order
#: B5's dated pin line (2026-12-21): board claim SEEDS.md line 188, 9830-9853 inside G3's SEED_BLOCK; read
#: 9830-9841, reserve 9842-9853 (12 + 12, sec 12 A-3). Screen table: evidence/g10-heldout-exam/b5-screen-table.json
BLOCK = (tuple(range(9830, 9842)), tuple(range(9842, 9854)))


PARTS_AT_X1 = "planted"  # the rung's parts (a constant of the rung, never read from the examinee)


def assign(read_seeds):
    """Sec 12 A-3: each counted rule exactly twice over the 12 read seeds, placed by a permutation seeded by
    the block itself, `random.Random("g10.hx-rule-block:<seeds>")`, over the seeds in sorted order (so the
    pinned block, not the caller's listing order, fixes the assignment)."""
    read_seeds = tuple(sorted(read_seeds))
    if len(read_seeds) != 2 * len(COUNTED) or len(set(read_seeds)) != len(read_seeds):
        raise ValueError(f"a counted block is {2 * len(COUNTED)} distinct read seeds")
    rules = list(COUNTED) * 2
    random.Random(f"g10.hx-rule-block:{','.join(map(str, read_seeds))}").shuffle(rules)
    return dict(zip(read_seeds, rules, strict=True))


def rule_for(seed, replaces=None, block=None):
    """The scorer's rule for one sitting -> (rule, source). Outside the pinned block: `dev_rule`, source
    "dev" (never counted). A read seed: its assigned rule, "counted". A reserve seed takes the rule of the
    read seed it `replaces` (sec 12 A-3), "reserve"."""
    block = BLOCK if block is None else block
    if block is None or seed not in (*block[0], *block[1]):
        if replaces is not None:
            raise ValueError(f"seed {seed} is not a reserve seed of the pinned block")
        return dev_rule(seed), "dev"
    read, reserve = (tuple(b) for b in block)
    if set(read) & set(reserve):
        raise ValueError("a pinned block's read and reserve seeds are disjoint")
    table = assign(read)
    if seed in read:
        if replaces is not None:
            raise ValueError(f"read seed {seed} replaces nothing")
        return table[seed], "counted"
    if replaces not in table:
        raise ValueError(f"reserve seed {seed} must name the read seed it replaces")
    return table[replaces], "reserve"


def tshuf_order(problem, seed):
    """The distinct held-out pairs in first-pass read order, and the pair whose part episodes each is sent
    under TSHUF (the cq_read form)."""
    order = list(dict.fromkeys(problem.items_in_order(seed, "future")))
    return order, {it: order[(j + TSHUF_SHIFT) % len(order)] for j, it in enumerate(order)}


def tshuf_screen(seed, rule):
    """The learner-free label screen (sec 12 A-1, scorer side): True iff the rule's label of the SENT pair
    differs from the true label on at least one held-out pair; False = TSHUF cannot be told apart, NOT READ."""
    order, sent = tshuf_order(scorer_problem(rule), seed)
    return any(rule_label(rule, sent[it]) != rule_label(rule, it) for it in order)


def sent_digest(seed, rule):
    """sha256 (12 hex) of the seed's TSHUF sent map, held-out pair -> pair sent (pins TSHUF_SHIFT and the
    held-out split stream beside the True/False screen; rule-free by C-5)."""
    sent = sorted(tshuf_order(scorer_problem(rule), seed)[1].items())
    return hashlib.sha256(json.dumps(sent).encode()).hexdigest()[:12]


def screen_table(block=None):
    """B5: the learner-free TSHUF screen of the pinned block, scorer side (no sitting, no learner): each read
    seed under its assigned rule, each reserve seed under every counted rule (a reserve takes the rule of the
    read seed it replaces, unknown until then), with each seed's sent-map digest."""
    block = BLOCK if block is None else block
    return {
        "tshuf_shift": TSHUF_SHIFT,
        "read": {
            str(s): {"rule": r, "screen": tshuf_screen(s, r), "sent": sent_digest(s, r)}
            for s, r in assign(block[0]).items()
        },
        "reserve": {
            str(s): {
                "screen": {r: tshuf_screen(s, r) for r in COUNTED},
                "sent": sent_digest(s, COUNTED[0]),
            }
            for s in block[1]
        },
    }


def reserve_due(hx_rows, block=None):
    """B5 pinned reserve order (dated pin line, 2026-12-21) -> (replaced read seed, reserve seed) due next,
    or None. Replaced read seeds: screen-outs first in seed order, then later NOT READs (abandoned,
    parts_pre_unsolved) in the order their closed rows land; each takes the smallest reserve seed with no
    opened row (any tag) that passes the screen under the inherited rule (None if none is left). A reserve
    screened out under one rule stays available to others; a reserve is never itself replaced."""
    block = BLOCK if block is None else block
    read, reserve = (tuple(b) for b in block)
    table = assign(read)
    opened = [r for r in hx_rows if r["kind"] == "opened"]
    replaced = {r.get("replaces") for r in opened} - {None}
    used = {r["seed"] for r in opened}
    due = [s for s in sorted(read) if not tshuf_screen(s, table[s])]
    for r in hx_rows:
        if (
            r["kind"] == "closed"
            and r.get("rule_source") == "counted"
            and r["seed"] in read
            and (r.get("abandoned") or r.get("not_read") == "parts_pre_unsolved")
            and r["seed"] not in due
        ):
            due.append(r["seed"])
    pending = [s for s in due if s not in replaced]
    if not pending:
        return None
    rule = table[pending[0]]
    free = [s for s in sorted(reserve) if s not in used and tshuf_screen(s, rule)]
    return pending[0], (free[0] if free else None)


def read_row(row):
    """A closed hx sitting row -> the scorer's per-seed reading (sec 6, 12 B-1): INTACT passes when stable
    on the demos and every held-out presentation right; each control 'passes' the held-out read when every
    presentation is right (it must not); on a seed the learner-free screen rules out, TSHUF reads None (NOT
    READ: its right answers are expected there); TSHUF follows the shift when its answer on each distinct pair is
    the rule's label of the pair it was sent."""
    arms = row.get("arms") or {}
    rule, seed = row["rule"], row["seed"]
    pre_unsolved = sorted(
        p for p, ok in ((row.get("part_reads") or {}).get("pre") or {}).items() if not ok
    )
    # sec 5 amendment: NOT READ only on the scorer's own grounds (the TSHUF screen voids its arm only)
    not_read = (
        "parts_pre_unsolved" if pre_unsolved else "abandoned" if row.get("abandoned") else None
    )
    order, sent = tshuf_order(scorer_problem(rule), seed)
    screen = tshuf_screen(seed, rule)
    tshuf = arms.get("TSHUF", {}).get("by_pair") if screen else None  # screened out: TSHUF NOT READ
    controls = {a: arms[a]["solved"] for a in ARMS[1:] if a in arms}
    if not screen and "TSHUF" in controls:
        controls["TSHUF"] = None
    return {
        "seed": seed,
        "rule": rule,
        "rule_source": row.get("rule_source"),
        "tag": row.get("tag"),
        "replaces": row.get("replaces"),
        "not_read": not_read,
        # sec 5 amendment: at X1 the parts are planted, so a pre-unsolved part is an apparatus red; the
        # examinee's reported release never changes it (sec 12 B-1: unsealed, never a verdict)
        "apparatus_red": bool(pre_unsolved) and PARTS_AT_X1 == "planted",
        # None on a NOT READ seed (never a pass); False on a P4b red (sec 5)
        "intact_passed": None if not_read else bool(row.get("solved")),
        "p4b_red": row.get("p4b_red"),  # None = NOT JUDGED (sitting ended early): never read as []
        "part_reads": row.get("part_reads"),
        # sec 6 premise: the parts solve before Q; a part unsolved before is reported (owner question)
        "parts_pre_unsolved": pre_unsolved,
        "controls_pass_held_out": controls,
        "tshuf_screen": screen,
        "tshuf_follows": None
        if tshuf is None
        else all(tshuf[repr(it)] == rule_label(rule, sent[it]) for it in order),
    }


def tally(reads, block=None):
    """Sec 5 amendment + sec 12 A-3, over `read_row` outputs of ONE tag's counted block (a reserve counts
    for the rule it inherits): NOT READ seeds per rule and per reason (screened-out read seeds of the
    pinned block, never opened by serve, counted here as "tshuf_screen"), read seeds per rule, the rung
    NOT READ when any counted rule has fewer than 2 read seeds, and HALT (the design returns to the
    lenses) when any seed raised the apparatus red."""
    block = BLOCK if block is None else block
    if block is None:
        raise ValueError("the tally needs the pinned block (B5)")
    if len({r["tag"] for r in reads}) > 1:
        raise ValueError("one tag's block at a time")
    seeds = [r["seed"] for r in reads]
    if len(set(seeds)) != len(seeds):
        raise ValueError("a seed is tallied twice")
    by_seed = {r["seed"]: r for r in reads}
    per_rule = {r: {"read": 0, "not_read": {}} for r in COUNTED}

    def miss(rule, why):
        per_rule[rule]["not_read"][why] = per_rule[rule]["not_read"].get(why, 0) + 1

    for r in reads:
        if r["rule_source"] not in ("counted", "reserve"):
            raise ValueError(f"seed {r['seed']}: only counted and reserve sittings are tallied")
        if r["rule_source"] == "reserve":
            gone = by_seed.get(r["replaces"])
            if gone is not None and gone["not_read"] is None:
                raise ValueError(
                    f"reserve {r['seed']} replaces read seed {r['replaces']}, which was read"
                )
        if r["not_read"] is None:
            per_rule[r["rule"]]["read"] += 1
        else:
            miss(r["rule"], r["not_read"])
    for seed, rule in assign(block[0]).items():
        if not tshuf_screen(seed, rule):
            miss(rule, "tshuf_screen")
    short = sorted(r for r, v in per_rule.items() if v["read"] < 2)
    red = sorted(r["seed"] for r in reads if r["apparatus_red"])
    return {
        "per_rule": per_rule,
        "short_rules": short,
        "apparatus_red": red,
        "halt": bool(red),  # returns the design to the lenses (sec 5 amendment)
        "rung_not_read": bool(short or red),
    }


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
    ("hands a rule to G5's driver", re.compile(r"\brule\s*=|\brule_fn\b")),
    ("reads the B5 screen table", re.compile(r"b5-screen-table|g10-heldout-exam/")),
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
