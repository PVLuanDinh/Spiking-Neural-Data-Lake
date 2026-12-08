"""Reds for growth_loop.context_witness_target (context-witness DESIGN r1: R1, R2, R6, keyed)."""

from snn_data_lake.growth import growth_loop as gl

OWN = ["oak", "owl", "fox", "elm", "oak owl"]


def test_keyed_case_marks_only_x_side_context():
    texts = [["oak", "fox", "oak owl"], ["elm", "oak owl"], ["owl", "fox"]]
    target, partner, fallback = gl.context_witness_target(texts, [0, 1, 0], OWN, 0)
    assert (partner, fallback) == (1, None)
    assert target == (1, -1, 1, -1, -1)  # oak, fox in x's context and not the partner's; probe -1


def test_r1_no_conflicting_pair_falls_back_to_text_target():
    texts = [["oak", "oak owl"], ["elm", "oak owl"]]
    target, partner, fallback = gl.context_witness_target(texts, [0, 0], OWN, 0)
    assert (partner, fallback) == (None, "NO_PARTNER")
    assert target == (-1, -1, -1, -1, 1)  # today's per-text target, byte for byte


def test_r2_identical_contexts_fall_back_counted():
    texts = [["oak", "oak owl"], ["oak", "oak owl"]]
    target, partner, fallback = gl.context_witness_target(texts, [0, 1], OWN, 0)
    assert (partner, fallback) == (1, "NO_SEPARATING_TEXT")
    assert target == (-1, -1, -1, -1, 1)


def test_r6_superset_partner_falls_back():
    texts = [["oak", "oak owl"], ["oak", "fox", "oak owl"]]
    _, partner, fallback = gl.context_witness_target(texts, [0, 1], OWN, 0)
    assert (partner, fallback) == (1, "NO_SEPARATING_TEXT")


def test_lowest_index_partner_wins():
    texts = [["oak", "oak owl"], ["fox", "oak owl"], ["elm", "oak owl"]]
    assert gl.context_witness_target(texts, [0, 1, 1], OWN, 0)[1] == 1
