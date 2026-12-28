"""The learned gates of `PrefrontalExecutive` (design: executive-gate-DESIGN-1228, step 4 of the
LLM gap plan): `write_top`, `release` and `GatedExecutive`."""

import random

from snn_data_lake.faculties.prefrontal_executive import GatedExecutive, PrefrontalExecutive

ONE, MANY = [2.0, 0.0], [0.0, 2.0]
NOUNS = ["key", "keys", "box", "boxes"]


def _taught(**kw):
    """Weights as the lessons leave them, written by hand: `near` blocks, `that` sets aside."""
    g = GatedExecutive(NOUNS, seed=0, **kw)
    for i, w in enumerate(NOUNS):
        g.number[w] = [float(i % 2 == 0), float(i % 2 == 1)]
    g.block["near"], g.aside["that"] = 1.0, 1.0
    return g


def _says(g, text):
    return ["is" if a == 0 else "are" if a == 1 else None for a in g.hear(text.split())]


# ---- the two new writes of the executive ----


def test_write_top_leaves_the_base_goal_alone():
    p = PrefrontalExecutive(2, seed=0)
    p.update(ONE)
    p.push_subgoal(ONE)
    assert p.write_top(MANY) == 1
    assert p.goals == [0, 1]


def test_write_top_on_an_empty_store_makes_the_first_goal():
    p = PrefrontalExecutive(2, seed=0)
    assert p.write_top(MANY) == 1
    assert p.goals == [1]


def test_release_returns_to_the_parent_and_never_drops_the_base():
    p = PrefrontalExecutive(2, seed=0)
    p.update(ONE)
    p.push_subgoal(MANY)
    assert p.release() == 0
    assert p.release() == 0
    assert p.goals == [0]
    assert PrefrontalExecutive(2, seed=0).release() is None


# ---- the gates ----


def test_no_gate_word_the_nearest_noun_decides():
    assert _says(_taught(), "the keys or the box _") == ["is"]


def test_a_blocking_word_keeps_the_next_noun_out_and_only_that_one():
    assert _says(_taught(), "the keys near the old old box _") == ["are"]
    assert _says(_taught(), "near the box the keys _") == ["are"]


def test_a_noun_set_aside_comes_back_after_the_verb():
    assert _says(_taught(), "the keys that the box _ _") == ["is", "are"]
    assert _says(_taught(), "the keys that the box or the boxes _ _") == ["are", "are"]


def test_both_gates_in_one_sentence():
    assert _says(_taught(), "the keys that near the boxes the box _ _") == ["is", "are"]
    assert _says(_taught(), "the key near the boxes that the boxes near the box _ _") == [
        "are",
        "is",
    ]


def test_a_clause_inside_a_clause():
    assert _says(_taught(), "the keys that the box that the boxes _ _ _") == ["are", "is", "are"]


def test_each_gate_cut_alone():
    assert _says(_taught(blocks=False), "the keys near the box _") == ["is"]
    assert _says(_taught(asides=False), "the keys that the box _ _") == ["is", "is"]


def test_an_unknown_noun_is_answered_with_silence():
    assert _says(GatedExecutive(NOUNS, seed=0), "the keys _") == [None]


def test_nothing_is_left_from_the_sentence_before():
    g = _taught()
    _says(g, "the keys that")
    assert _says(g, "the box _") == ["is"]
    _says(g, "the keys near")
    assert _says(g, "the box _") == ["is"]


# ---- learning and restart ----


def _lesson(r):
    """One of three kinds, short, no hint which."""
    s, q = r.randrange(2), r.randrange(2)

    def n(p):
        return r.choice(NOUNS[p::2])

    kind = r.randrange(3)
    if kind == 0:
        return f"the {n(q)} or the {n(s)} _".split(), [s]
    if kind == 1:
        after = f"the {n(s)} near the {n(q)} _"
        return (after if r.random() < 0.5 else f"near the {n(q)} the {n(s)} _").split(), [s]
    mid = f"the {n(1 - q)} or " if r.random() < 0.5 else ""
    return f"the {n(s)} that {mid}the {n(q)} _ _".split(), [q, s]


def _learned(lessons=1500):
    g, r = GatedExecutive(NOUNS, seed=0), random.Random(0)
    for _ in range(lessons):
        g.hear(*_lesson(r))
    return g


def test_mixed_lessons_teach_which_words_block_and_which_set_aside():
    g = _learned()
    assert {w for w, x in g.block.items() if x > 0.5} == {"near"}
    assert {w for w, x in g.aside.items() if x > 0.5} == {"that"}
    assert _says(g, "the key near the boxes that the boxes near the box _ _") == ["are", "is"]


def test_answering_without_verbs_changes_no_weight():
    g = _learned(200)
    before = g.state_dict()
    g.hear("the keys near the box that the key _ _".split())
    assert g.state_dict() == before


def test_the_learned_words_survive_a_restart():
    import json

    g = _learned(600)
    h = GatedExecutive(NOUNS, seed=0)
    h.load_state_dict(json.loads(json.dumps(g.state_dict())))
    assert h.state_dict() == g.state_dict()
    r = random.Random(1)
    lines = [_lesson(r)[0] for _ in range(100)]
    assert [g.hear(x) for x in lines] == [h.hear(x) for x in lines]
