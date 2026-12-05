"""D8 harness tests: T2 (equal synapses), T3 (R1 tied voting), T4 (R2 silent knockout), T12 (both sides of
the MoE P2 bar reachable, routing beats k=1 on the must-adopt stream; A4 item 4, A5: 8 seeds)."""

import os
import sys

import pytest

torch = pytest.importorskip("torch")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import d8_harness as H  # noqa: E402

SEEDS = tuple(range(8))  # A5


def _planted(seed=0, n=200):
    S, y, k, m = H.stream_redundant(seed, n)
    Y = torch.nn.functional.one_hot(y, m).float()
    model = H.solver_model(y, m)
    return model, S, y, Y, k, m


# ---- T2 ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("L,k", [(4, 2), (7, 2), (7, 3), (12, 2), (12, 3)])
def test_T2_arms_carry_equal_synapses(L, k):
    torch.set_num_threads(1)
    g = torch.Generator().manual_seed(L * 10 + k)
    S = torch.rand(60, L, generator=g)
    y = torch.randint(0, 3, (60,), generator=g)
    Y = torch.nn.functional.one_hot(y, 3).float()
    arms = H.build_arms(H.solver_model(y, 3), S, Y, k)
    n = H.assert_equal_synapses(arms["synapses"])
    assert n == k * (L // k) * 3  # L_k * m


def test_T2_red_a_planted_extra_head_is_caught():
    head = H.NGSNN.heads(8, 2)
    groups = H.groups_of(head, 2)
    counts = {
        "vote": H.synapse_count(groups + [groups[0]], 3),  # an extra head on reused units
        "k1": H.synapse_count([torch.nonzero(head >= 0).flatten()], 3),
    }
    with pytest.raises(H.SynapseMismatch):
        H.assert_equal_synapses(counts)


# ---- T3 (R1) ------------------------------------------------------------------------------------
def test_T3_tied_voting_gives_D_exactly_zero_under_linear_sum():
    torch.set_num_threads(1)
    model, S, y, Y, k, m = _planted()
    arms = H.build_arms(model, S, Y, k)
    arms["vote_key"] = "tied"
    r = H.matched_D(model, S, y, arms, k, draws=16, seed=0, mode="linear")
    assert r["D"] == 0.0 and r["intact_vote"] == r["intact_k1"], r


def test_T3_red_a_harness_that_lesions_one_arm_only_reports_D_nonzero():
    """The reachable side of R1: if the harness forgot to lesion the tied arm, D != 0 -- so T3's exact-zero
    assert can fire. Built by scoring the tied arm intact against a lesioned k1 arm."""
    torch.set_num_threads(1)
    model, S, y, Y, k, m = _planted()
    arms = H.build_arms(model, S, Y, k)
    head = arms["head"]
    gen = torch.Generator().manual_seed(0)
    drops = []
    for _ in range(16):
        h_star = H.lesion_draw(gen, k, m)
        k1_les, _ = H.lesion_synapses(arms["k1"], head, h_star)
        a_intact = H.accuracy(
            H.decide_from_scores(model, S, H.linear_block_scores(S, arms["tied"], head, k), head), y
        )
        a_les = H.accuracy(
            H.decide_from_scores(model, S, H.linear_block_scores(S, k1_les, head, k), head), y
        )
        drops.append(a_intact - a_les)
    assert sum(drops) / len(drops) != 0.0


# ---- T4 (R2) ------------------------------------------------------------------------------------
def test_T4_a_noop_lesion_mask_is_caught():
    model, S, y, Y, k, m = _planted()
    arms = H.build_arms(model, S, Y, k)
    expected = (int((arms["head"] >= 0).sum()) // k) * m
    with pytest.raises(H.LesionNoOp):  # zero synapses targeted
        H.check_lesion(S, arms["k1"], arms["k1"].clone(), 0, expected)


def test_T4_a_lesion_on_silent_units_only_is_caught():
    model, S, y, Y, k, m = _planted()
    arms = H.build_arms(model, S, Y, k)
    head = arms["head"]
    S_silent = S.clone()
    S_silent[:, head == 0] = 0.0  # head 0's units never fire on these rows
    h_star = torch.zeros(m, dtype=torch.long)  # every class loses head 0's block
    les, n = H.lesion_synapses(arms["k1"], head, h_star)
    expected = (int((head >= 0).sum()) // k) * m
    assert n == expected
    with pytest.raises(H.LesionNoOp):
        H.check_lesion(S_silent, arms["k1"], les, n, expected)


def test_T4_a_real_lesion_passes_the_check():
    model, S, y, Y, k, m = _planted()
    arms = H.build_arms(model, S, Y, k)
    head = arms["head"]
    h_star = H.lesion_draw(torch.Generator().manual_seed(3), k, m)
    les, n = H.lesion_synapses(arms["k1"], head, h_star)
    H.check_lesion(S, arms["k1"], les, n, (int((head >= 0).sum()) // k) * m)


# ---- T12 ----------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def t12_rows():
    torch.set_num_threads(1)
    return {
        kind: [H.t12_seed(s, kind) for s in SEEDS] for kind in ("specialized", "redundant")
    }


def test_T12i_must_adopt_stream_routing_beats_k1_and_vote_and_the_bar_fires(t12_rows):
    rows = t12_rows["specialized"]
    gain = [r["intact_moe"] - r["intact_k1"] for r in rows]
    assert sum(gain) / len(gain) > H.paired_se(gain), rows  # (a) routing beats k=1 by > 1 paired SE
    mv = [r["intact_moe"] - r["intact_vote"] for r in rows]
    assert sum(mv) / len(mv) > 0.0, rows  # (b) MoE intact > voting intact
    assert H.moe_bar_fires(rows), rows  # (c) the adopt-toward-MoE bar fires


def test_T12ii_redundant_stream_the_bar_does_not_fire(t12_rows):
    rows = t12_rows["redundant"]
    assert not H.moe_bar_fires(rows), rows
