"""G2 amendment 2.19 (g2-taught-problems.md, CONFIRMED 2026-12-15): the `compose` kind, `cq.and`
and `cq.null`.

Reds of 2.19.6-2.19.8 that live in the problem contract. The posed-path and G3 composite-only
guards and the run preflight (2.19.8 item 1) are tested here against the guards that exist.

Built elsewhere and re-run here on the real ids: G3's ledger guards and the budget/beta exclusion
(2.19.7 items 2-3; PR 23, test_g3_compose_guards_real.py); the posed-path bind guard, the posed
composite-part refusal and the brain.py compose pairing refusal (2.19.7 item 3, 2.19.8 items 1 and
7; PR 93, posed_problem.compose_bind_check, test_posed_compose_guards_real.py).

Owed elsewhere, not built here:
- G5's driver: calling compose_preflight() before every compose run, the release precondition red
  (2.19.8 item 3), the read-time LEAK classification of cq.null (2.19.7 item 6 / 2.19.8 item 2),
  the delivered-pair-is-the-event's-item red and the switch to items_in_order / part_episode
  (2.19.7 item 10);
- the posed path's compose-aware pairing (2.19.8 item 7, PR 93's owner); until it lands a compose Q
  cannot be solve-marked;
- design red 3 (the planted positive control).
"""

import hashlib
import itertools
import json
import math
from collections import Counter

import pytest

from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import problem_generator as gen
from snn_data_lake.instruments import taught_campaign as tc
from snn_data_lake.readout import inseparable_problem as im
from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.inseparable_problem import GOAL, GREET

OLD_IDS = (
    "i.S0C0",
    "i.S1C0",
    "i.S0C1",
    "i.S1C1",
    "c1d",
    "ac1d",
    "ii.xor",
    "ii.twin",
    "aii",
    "U",
    "U_S",
)
SEEDS = (*range(8000, 8004), *range(8200, 8208))  # 2.19.7 item 7 / 2.19.8 item 6
CQ = ("cq.and", "cq.null", "cq.projx", "cq.projt", "cq.nand")
# sha256 of every pre-amendment id's teach (2 epochs), validation and future episodes at SEEDS,
# plus their check_b11 floors; taken at 1c0db91f (the G5 head this build stacks on) BEFORE the
# compose kind existed
PRE_COMPOSE = "ebe88a0597b164bf89d428c717c552dba17b8d0cc66b32a61f7f4a7865bd0d90"
# sha256 of [seed, teach pairs, sorted null labels] over SEEDS at the 2.19 build (lens B checked
# the draws' arithmetic independently in round 1); pins the pair order the explicit reds can't see
CQ_GOLDEN = "4f3a85a8fd146de3aab745481b42c8355df88a535f2eaf4e5b559703d48dabcf"
# the cells built here from the part labels and an explicit x-major universe, never from the code
UNIVERSE = [(x, t) for x in im.UV for t in im.UV]


def _xor_goal(x):
    return im.label_xor(*x) == GOAL


def _twin_goal(t):
    return im.label_twin(*t) == GOAL


def _cell(name):
    xg, tg = name[0] == "G", name[1] == "G"
    return [(x, t) for x, t in UNIVERSE if _xor_goal(x) == xg and _twin_goal(t) == tg]


def test_cells_are_named_xor_first_and_the_universe_is_x_major():
    assert tp.CQ_PAIRS == tuple(UNIVERSE)
    assert tp.cq_cell(((0, 1), (0, 0))) == "GR" and tp.cq_cell(((0, 0), (1, 0))) == "RG"
    for name in ("GG", "GR", "RG", "RR"):
        assert [p for p in tp.CQ_PAIRS if tp.cq_cell(p) == name] == _cell(name)


def test_the_draws_match_the_golden_pin():
    body = [[s, tp.cq_teach_pairs(s)[0], sorted(tp.cq_null_labels(s).items())] for s in SEEDS]
    assert hashlib.sha256(json.dumps(body).encode()).hexdigest() == CQ_GOLDEN


def test_the_cue_is_pinned():
    """2.19.7 item 1: the cue is fixed in code and equals the dated line."""
    assert tp.CQ_CUE == "rum ten"
    assert tp.CQ_PARTS == ("ii.xor", "ii.twin")
    for pid in CQ:
        assert tp.PROBLEMS[pid].kind == "compose" and tp.PROBLEMS[pid].parts == tp.CQ_PARTS


# ---- design red 1: AND on all 16 pairs; constant cue; no collision -------------------------------
def test_cq_and_is_the_and_of_the_parts_labels_on_all_16_pairs():
    assert len(tp.CQ_PAIRS) == 16
    for x, t in tp.CQ_PAIRS:
        want = GOAL if (_xor_goal(x) and _twin_goal(t)) else GREET
        assert tp.label_cq_and(8000, (x, t)) == want


def test_every_cq_episode_is_one_probe_turn_of_the_constant_cue():
    for pid in CQ:
        p = tp.PROBLEMS[pid]
        for seed in SEEDS:
            eps = [e for epoch in p.teach_epochs(seed, 2) for e in epoch]
            eps += p.episodes(seed, "validation") + p.episodes(seed, "future")
            assert {(len(e), e[0].text, e[0].role) for e in eps} == {(1, tp.CQ_CUE, "probe")}


def test_the_cue_words_collide_with_no_registered_vocabulary():
    """2.19.8 item 4: in no registered problem's text and not in problem_generator_pure.WORDS."""
    words = set(tp.CQ_CUE.split())
    texts = set()
    for pid in OLD_IDS:
        p = tp.PROBLEMS[pid]
        for seed in (8000, 8001):
            eps = [e for epoch in p.teach_epochs(seed, 1) for e in epoch]
            eps += p.episodes(seed, "validation") + p.episodes(seed, "future")
            if p.kind == "combo":
                eps += p.construction_episodes(seed, "future_d", purpose="construction_check")
            for e in eps:
                texts |= {turn.text for turn in e}
    assert not words & {w for text in texts for w in text.split()}
    assert not words & set(pg.WORDS)
    assert not words & set(gen.registered_buckets())


def test_b1_passes_on_the_cue_with_every_registered_bucket_forbidden():
    """2.19.6 / 2.19.7 item 1: distinct buckets >= 8, outside every family's buckets, firewall
    `reject`. This runs the real firewall (lens B's r1 run had it stubbed)."""
    import mujoco

    assert mujoco.__version__ == "3.13.0", "the firewall must be the real one, not a stub"
    words = tuple(tp.CQ_CUE.split())
    result = dc.check_b1(words, [tp.CQ_CUE], forbidden=set(gen.registered_buckets().values()))
    assert result["ok"], result["conditions"]
    assert result["buckets"] == {"rum": 10, "ten": 39}


# ---- design red 2: splits balanced and covering --------------------------------------------------
def test_teach_is_four_gg_two_gr_two_rg_and_balanced():
    for seed in SEEDS:
        pairs = tp.PROBLEMS["cq.and"].items(seed, "teach")
        assert len(pairs) == len(set(pairs)) == 8
        assert [tp.cq_cell(p) for p in pairs] == ["GG"] * 4 + ["GR"] * 2 + ["RG"] * 2
        assert Counter(tp.label_cq_and(seed, p) for p in pairs) == {GOAL: 4, GREET: 4}
        assert (
            {x for x, _ in pairs} == {t for _, t in pairs} == set(im.UV)
        )  # every part item taught
        for split in ("validation", "future"):
            assert tp.PROBLEMS["cq.and"].items(seed, split) == pairs


def test_exactly_16_of_36_teach_sets_are_admissible():
    gr, rg, gg = _cell("GR"), _cell("RG"), _cell("GG")
    sets = [
        gg + list(a) + list(b)
        for a in itertools.combinations(gr, 2)
        for b in itertools.combinations(rg, 2)
    ]
    assert len(sets) == 36
    assert sum({x for x, _ in s} == {t for _, t in s} == set(im.UV) for s in sets) == 16


def test_the_draw_is_byte_exact():
    """2.19.8 item 5: GG in UV-product order, then rng.sample(GR, 2), then rng.sample(RG, 2),
    redrawn on a gap."""
    import random

    for seed in SEEDS:
        gr, rg, gg = _cell("GR"), _cell("RG"), _cell("GG")
        rng = random.Random(f"g2.cq-split:{seed}")
        while True:
            pairs = tuple(gg) + tuple(rng.sample(gr, 2)) + tuple(rng.sample(rg, 2))
            if {x for x, _ in pairs} == {t for _, t in pairs} == set(im.UV):
                break
        assert tp.cq_teach_pairs(seed)[0] == pairs


def test_flipping_either_part_label_changes_cq_and_on_some_teach_pair():
    """2.19.3: no one-part reader holds the label."""
    for seed in SEEDS:
        pairs = tp.PROBLEMS["cq.and"].items(seed, "teach")
        truth = [tp.label_cq_and(seed, p) for p in pairs]
        for flip in (0, 1):
            flipped = []
            for x, t in pairs:
                a, b = _xor_goal(x), _twin_goal(t)
                a, b = (not a, b) if flip == 0 else (a, not b)
                flipped.append(GOAL if a and b else GREET)
            assert flipped != truth


# ---- design red 6: the null is balanced inside every cell ----------------------------------------
def _mutual_information(pairs):
    n = len(pairs)
    joint, cells, labels = (
        Counter(pairs),
        Counter(c for c, _ in pairs),
        Counter(lab for _, lab in pairs),
    )
    return sum(
        k / n * math.log((k / n) / (cells[c] / n * labels[lab] / n))
        for (c, lab), k in joint.items()
    )


def test_cq_null_shares_zero_information_with_the_cell_and_is_half_goal():
    for seed in SEEDS:
        p = tp.PROBLEMS["cq.null"]
        pairs = p.items(seed, "teach")
        assert pairs == tp.PROBLEMS["cq.and"].items(seed, "teach")
        rows = [(tp.cq_cell(it), p.label(seed, it)) for it in pairs]
        assert abs(_mutual_information(rows)) < 1e-12
        assert sum(lab == GOAL for _, lab in rows) == 4
        for cell in ("GG", "GR", "RG"):
            got = Counter(lab for c, lab in rows if c == cell)
            assert got[GOAL] == got[GREET]


def test_the_cell_only_reader_caps_at_half_on_cq_null():
    """2.19.7 item 6 / 2.19.8 item 2: a stateless learning-off Q reading only the cell answers a
    function of the cell, so its best cq.null accuracy over the 8 pairs is 4/8; above that is a
    LEAK red, never a result."""
    for seed in SEEDS:
        p = tp.PROBLEMS["cq.null"]
        pairs = p.items(seed, "teach")
        best = 0
        for answers in itertools.product((GOAL, GREET), repeat=3):
            reader = dict(zip(("GG", "GR", "RG"), answers, strict=True))
            best = max(best, sum(reader[tp.cq_cell(it)] == p.label(seed, it) for it in pairs))
        assert best == 4


def test_the_null_draw_is_byte_exact():
    import random

    for seed in SEEDS:
        pairs = tp.cq_teach_pairs(seed)[0]
        rng, want = random.Random(f"g2.cq.null-label:{seed}"), {}
        for cell, fixed in (
            ("GG", [GOAL, GOAL, GREET, GREET]),
            ("GR", [GOAL, GREET]),
            ("RG", [GOAL, GREET]),
        ):
            rng.shuffle(fixed)
            want.update(zip([q for q in pairs if tp.cq_cell(q) == cell], fixed, strict=True))
        assert tp.cq_null_labels(seed) == want


# ---- alignment, parts, contract fields -----------------------------------------------------------
def test_items_in_order_is_aligned_one_to_one_with_the_episodes(monkeypatch):
    """2.19.1: the only pairing a driver has, since every Q episode has the same text."""
    real = tp.Problem._episode

    def tagged(self, item, label):
        if self.kind == "compose":
            return (tp.Turn(json.dumps(item), "probe", label),)
        return real(self, item, label)

    for pid in CQ:
        p = tp.PROBLEMS[pid]
        for seed in SEEDS:
            want_teach = p.items_in_order(seed, "teach", epochs=3)
            want = {s: p.items_in_order(seed, s) for s in ("validation", "future")}
            with monkeypatch.context() as m:
                m.setattr(tp.Problem, "_episode", tagged)
                teach = [json.loads(e[0].text) for epoch in p.teach_epochs(seed, 3) for e in epoch]
                got = {s: [json.loads(e[0].text) for e in p.episodes(seed, s)] for s in want}
            assert teach == json.loads(json.dumps(want_teach))
            for s in want:
                assert got[s] == json.loads(json.dumps(want[s])) and len(want[s]) == 32


def test_part_items_and_part_episode_give_label_free_part_turns():
    p = tp.PROBLEMS["cq.and"]
    for x, t in tp.CQ_PAIRS:
        assert p.part_items((x, t)) == (("ii.xor", x), ("ii.twin", t))
        for part, item in p.part_items((x, t)):
            ep = tp.part_episode(part, item)
            assert ep == (tp.Turn(im.TEXTS[item], "probe", None),)


def test_compose_branches_do_not_fall_through_to_ii():
    """2.19.7 item 5: the compose branches are explicit, never im.UV / im.TEXTS."""
    p = tp.PROBLEMS["cq.and"]
    assert p.items(8000, "teach") != im.UV
    assert {e[0].text for e in p.episodes(8000, "validation")} == {tp.CQ_CUE}
    assert not {e[0].text for e in p.episodes(8000, "validation")} & set(im.TEXTS.values())


def test_counts_and_refusals():
    for pid in CQ:
        p = tp.PROBLEMS[pid]
        assert p.n_teach_codes() == p.n_union_codes() == 8
        assert p.presentations(8000, "validation") == p.presentations(8000, "future") == 32
        assert p.delay_turns == 0
        with pytest.raises(PermissionError):
            p.episodes(8000, "future_d")
        with pytest.raises(ValueError):
            p.construction_episodes(8000, "future_d")
        with pytest.raises(ValueError):
            p.items_in_order(8000, "future_d")
    with pytest.raises(ValueError):
        tp.PROBLEMS["ii.xor"].items_in_order(8000, "validation")
    with pytest.raises(ValueError):
        tp.PROBLEMS["ii.xor"].part_items(((0, 0), (0, 0)))


def test_solved_needs_all_32_presentations():
    p = tp.PROBLEMS["cq.and"]
    right = [(GOAL, GOAL)] * 32
    assert tp.solved(p, 8000, "validation", right)
    assert not tp.solved(p, 8000, "validation", right[:-1] + [(GREET, GOAL)])
    with pytest.raises(ValueError):
        tp.solved(p, 8000, "validation", right[:-1])


def test_the_taught_campaign_refuses_a_compose_problem():
    """2.19.7 item 5: Q's text is constant, so the campaign (and its B3 stream) never teaches a
    compose id."""
    for pid in CQ:
        with pytest.raises(ValueError, match="compose"):
            tc.make_reader("incumbent", tp.PROBLEMS[pid], 8900)


# ---- nothing else moved; registry-wide reds re-run -----------------------------------------------
def test_every_pre_amendment_id_is_byte_identical():
    """2.19.7 item 7 / 2.19.8 item 6."""
    h = hashlib.sha256()
    for pid in OLD_IDS:
        p = tp.PROBLEMS[pid]
        for seed in SEEDS:
            h.update(json.dumps([pid, seed, list(p.teach_epochs(seed, 2))]).encode())
            for split in ("validation", "future"):
                h.update(json.dumps([split, p.episodes(seed, split)]).encode())
    floors = {pid: n for pid, n in tp.check_b11()["floors"].items() if pid in OLD_IDS}
    h.update(json.dumps(floors, sort_keys=True).encode())
    assert h.hexdigest() == PRE_COMPOSE


def test_registry_wide_reds_take_in_the_new_ids():
    b11 = tp.check_b11()
    assert b11["ok"] and {b11["floors"][pid] for pid in CQ} == {8}
    assert tp.construction_reds(tp.canonical_incumbent)["all_fired"]
    tp.main()


def test_items_in_order_for_teach_needs_the_epoch_count():
    with pytest.raises(ValueError, match="epoch count"):
        tp.PROBLEMS["cq.and"].items_in_order(8000, "teach")


def test_an_attempt_and_b3_on_stream_refuse_a_compose_problem():
    """Lens A/B round 1: a hand-built Reader must not bypass the campaign bar."""
    reader = tp.Reader(None)
    for pid in CQ:
        with pytest.raises(ValueError, match="compose"):
            tc.attempt(tp.PROBLEMS[pid], reader, 8900, 1)
        with pytest.raises(ValueError, match="compose"):
            tc.b3_on_stream(reader, tp.PROBLEMS[pid], 8900, 1)


# ---- the run preflight (2.19.7 item 1, 2.19.8 item 1) -------------------------------------------
def test_the_preflight_passes_with_every_guard_on_the_real_ids():
    assert tp.compose_preflight() == [
        "cue",
        "posed wired",
        "g3 open_problem",
        "g3 other parts",
        "g3 as part",
        "posed solo",
        "posed other parts",
        "posed as part",
        *(
            f"{g} {pid}"
            for pid in ("cq.nand", "cq.null", "cq.projt", "cq.projx", "hx.draw")  # + G10 X1 B-5
            for g in ("g3 open_problem", "posed solo")
        ),
    ]


def _without(monkeypatch, obj, name, code):
    """Disable ONE guard by stripping its refusal: the guarded call raises only on other codes."""
    real = getattr(obj, name)

    def call(*a, **k):
        try:
            return real(*a, **k)
        except Exception as e:
            if code not in str(e):
                raise

    monkeypatch.setattr(obj, name, call)


@pytest.mark.parametrize(
    "where,code,named",
    [
        ("open_problem", "COMPOSE_SOLO", "g3 open_problem accepts"),
        ("open_composite", "COMPOSE_PARTS", "g3 other parts accepts"),
        ("open_composite", "COMPOSE_AS_PART", "g3 as part accepts"),
        ("compose_bind_check", "COMPOSE_COMPOSITE_ONLY", "posed solo accepts"),
        ("compose_bind_check", "COMPOSE_NOT_A_PART", "posed as part accepts"),
    ],
)
def test_the_preflight_refuses_each_guard_missing_alone(monkeypatch, where, code, named):
    from snn_data_lake.growth.growth_loop import Ledger
    from snn_data_lake.readout import posed_problem

    obj = posed_problem if where == "compose_bind_check" else Ledger
    _without(monkeypatch, obj, where, code)
    with pytest.raises(PermissionError, match=named):
        tp.compose_preflight()


def test_the_preflight_refuses_a_posed_check_that_ignores_part_order(monkeypatch):
    from snn_data_lake.readout import posed_problem

    real = posed_problem.compose_bind_check

    def sorted_parts(factory):
        comp = factory.get("composite")
        if comp is not None:
            factory = {**factory, "composite": {**comp, "parts": sorted(comp["parts"])[::-1]}}
        return real(factory)

    monkeypatch.setattr(posed_problem, "compose_bind_check", sorted_parts)
    with pytest.raises(PermissionError, match="posed other parts accepts"):
        tp.compose_preflight()


def test_the_preflight_refuses_an_unwired_posed_check(monkeypatch):
    import inspect

    from snn_data_lake.readout import posed_problem

    real = inspect.getsource

    def unwired(obj):
        src = real(obj)
        return src.replace("compose_bind_check(", "_x(") if obj is posed_init else src

    posed_init = posed_problem.PosedActor.__init__
    monkeypatch.setattr(inspect, "getsource", unwired)
    with pytest.raises(PermissionError, match="posed wired"):
        tp.compose_preflight()


def test_cq_null_labels_hands_out_a_fresh_dict():
    got = tp.cq_null_labels(8000)
    first = next(iter(got))
    want = got[first]
    got[first] = "MUTATED"
    got.clear()
    assert tp.cq_null_labels(8000)[first] == want == tp.label_cq_null(8000, first)


def test_the_preflight_refuses_a_changed_cue(monkeypatch):
    monkeypatch.setattr(tp, "CQ_CUE", "rum ash")
    with pytest.raises(PermissionError, match="dated line"):
        tp.compose_preflight()


def test_the_preflight_refuses_without_g3s_guards(monkeypatch):
    from snn_data_lake.growth.growth_loop import Ledger

    monkeypatch.setattr(Ledger, "_compose_parts", staticmethod(lambda pid: None))
    with pytest.raises(PermissionError, match="g3 open_problem .*g3 as part"):
        tp.compose_preflight()


def test_the_preflight_refuses_without_the_posed_guards(monkeypatch):
    from snn_data_lake.readout import posed_problem

    monkeypatch.setattr(posed_problem, "is_compose", lambda pid: False)
    with pytest.raises(PermissionError, match="posed solo accepts.*posed as part accepts"):
        tp.compose_preflight()
    monkeypatch.delattr(posed_problem, "compose_bind_check")
    with pytest.raises(PermissionError, match="compose_bind_check not built"):
        tp.compose_preflight()


# ---- G2 2.20 (2026-12-15): G5's control block, cq.projx / cq.projt / cq.nand ----
CONTROL = {
    "cq.projx": {"GG": GOAL, "GR": GOAL, "RG": GREET, "RR": GREET},
    "cq.projt": {"GG": GOAL, "GR": GREET, "RG": GOAL, "RR": GREET},
    "cq.nand": {"GG": GREET, "GR": GOAL, "RG": GOAL, "RR": GOAL},
}


def test_each_control_is_its_cell_map_on_all_16_pairs():
    for pid, cells in CONTROL.items():
        p = tp.PROBLEMS[pid]
        for seed in SEEDS:
            for pair in tp.CQ_PAIRS:
                assert p.label(seed, pair) == cells[tp.cq_cell(pair)]
    for x, t in tp.CQ_PAIRS:  # stated from the parts' own labels, not from cq_cell
        assert tp.label_cq_projx(0, (x, t)) == (GOAL if _xor_goal(x) else GREET)
        assert tp.label_cq_projt(0, (x, t)) == (GOAL if _twin_goal(t) else GREET)
        assert tp.label_cq_nand(0, (x, t)) != tp.label_cq_and(0, (x, t))


def test_the_controls_share_cq_ands_pairs_split_streams_and_episodes_but_their_labels():
    """Same parts, pairs, split and streams as cq.and (G5 7p): every episode equals
    cq.and's with only the label changed, and items_in_order is identical."""
    base = tp.PROBLEMS["cq.and"]
    for pid in CONTROL:
        p = tp.PROBLEMS[pid]
        assert p.parts == base.parts and p.kind == "compose"
        for seed in SEEDS:
            assert p.items(seed, "teach") == base.items(seed, "teach")
            assert p.items_in_order(seed, "teach", epochs=3) == base.items_in_order(
                seed, "teach", epochs=3
            )
            for s in ("validation", "future"):
                assert p.items_in_order(seed, s) == base.items_in_order(seed, s)
                for e, b, item in zip(
                    p.episodes(seed, s),
                    base.episodes(seed, s),
                    p.items_in_order(seed, s),
                    strict=True,
                ):
                    assert (e[0].text, e[0].role) == (b[0].text, b[0].role)
                    assert e[0].label == p.label(seed, item)
            order = p.items_in_order(seed, "teach", epochs=2)
            eps = [e for ep in p.teach_epochs(seed, 2) for e in ep]
            beps = [b for bp in base.teach_epochs(seed, 2) for b in bp]
            assert len(eps) == len(beps) == len(order)
            for e, b, item in zip(eps, beps, order, strict=True):
                assert (e[0].text, e[0].role) == (b[0].text, b[0].role)
                assert e[0].label == p.label(seed, item)


def test_each_control_differs_from_cq_and_on_some_teach_pair_and_is_not_constant():
    for pid in CONTROL:
        p = tp.PROBLEMS[pid]
        for seed in SEEDS:
            labels = [p.label(seed, it) for it in p.items(seed, "teach")]
            assert len(set(labels)) == 2
            assert labels != [tp.label_cq_and(seed, it) for it in p.items(seed, "teach")]
