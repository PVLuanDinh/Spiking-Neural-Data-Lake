"""Pins the avalanche code merged into reservoir/criticality_regulator by GAP7 commit 10."""

import pytest

from snn_data_lake.reservoir import criticality_regulator
from snn_data_lake.reservoir.criticality_regulator import BranchingNetwork, _lstsq_slope


def test_merged_avalanche_selfcheck_asserts_hold():
    # Arrange / Act / Assert: the old module's main, now a function of bare asserts, must not raise.
    criticality_regulator._avalanche_selfcheck()


def test_lstsq_slope_recovers_exact_slope_of_points_on_a_line():
    # Arrange: y = 2x + 1 on exactly representable floats
    xs = [0.0, 1.0, 2.0, 3.0]
    ys = [1.0, 3.0, 5.0, 7.0]
    # Act
    slope = _lstsq_slope(xs, ys)
    # Assert
    assert slope == 2.0
    assert _lstsq_slope(xs, [-y for y in ys]) == -2.0
    assert _lstsq_slope([0.0, 1.0, 2.0], [0.0, 1.0, 1.0]) == pytest.approx(0.5)


def test_branching_network_cascade_is_exact_at_the_probability_extremes():
    # Arrange: sigma=0 means p=0 (every cascade is the lone seed); sigma=fanout means p=1
    dead = BranchingNetwork(n=10**6, sigma=0.0, fanout=4, seed=0, max_size=100)
    full = BranchingNetwork(n=10**6, sigma=4.0, fanout=4, seed=0, max_size=100)
    # Act
    dead_records = dead.run(5)
    full_records = full.run(3)
    # Assert: generations 1, 4, 16, 64, 256 stop at the runaway cutoff -> size 341, duration 5
    assert dead_records == [(1, 1)] * 5
    assert full_records == [(341, 5)] * 3
    assert BranchingNetwork.measured_branching_ratio(full.branching_trace) == 4.0


def test_branching_network_caps_each_generation_at_n_when_the_cap_binds():
    # Arrange: p=1, n=10 -> generations 1, 4, then 10 per generation (cap) until size >= 100
    net = BranchingNetwork(n=10, sigma=4.0, fanout=4, seed=0, max_size=100)
    # Act
    records = net.run(2)
    # Assert: sizes 1+4 then ten generations of 10 -> 105 (95 < 100 <= 105), 12 generations
    assert records == [(105, 12)] * 2
    # raw descendants are pre-cap: 4 + 16 + 10 * 40 = 420 over 105 ancestors per cascade
    assert BranchingNetwork.measured_branching_ratio(net.branching_trace) == 4.0
    assert net.branching_trace[:3] == [(1, 4), (4, 16), (10, 40)]


def test_cutoff_is_inclusive_and_avalanche_and_fanout_are_pinned_exactly():
    # Arrange: p=1; fanout 4 gives cumulative sizes 1, 5, 21, 85, 341; fanout 2 gives ... 63, 127
    at_cutoff = BranchingNetwork(n=10**6, sigma=4.0, fanout=4, seed=0, max_size=21)
    single = BranchingNetwork(n=10**6, sigma=4.0, fanout=4, seed=0, max_size=100)
    binary = BranchingNetwork(n=10**6, sigma=2.0, fanout=2, seed=0, max_size=100)
    # Act / Assert
    # size 21 is hit exactly at generation 3 and must stop there (>=), not continue to 85
    assert at_cutoff.run(1) == [(21, 3)]
    # avalanche() reports active units (1+4+16+64+256), not raw descendants (1364); 5 generations
    assert single.avalanche() == (341, 5)
    # sigma == fanout == 2 means p = 1 (sigma / fanout, not sigma / 4): 1+2+...+64 = 127, 7 gens
    assert binary.avalanche() == (127, 7)


def test_different_seeds_give_different_avalanche_sizes():
    # Arrange
    first = BranchingNetwork(n=1000, sigma=1.0, seed=1)
    second = BranchingNetwork(n=1000, sigma=1.0, seed=2)
    # Act
    sizes_first = [first.avalanche() for _ in range(100)]
    sizes_second = [second.avalanche() for _ in range(100)]
    # Assert: the seed drives the private RNG, so distinct seeds must not replay the same stream
    assert sizes_first != sizes_second


def test_constructor_rejects_sigma_outside_zero_to_fanout():
    # Arrange / Act / Assert: p = sigma / fanout must be a probability
    with pytest.raises(ValueError):
        BranchingNetwork(sigma=-0.5, fanout=4)
    with pytest.raises(ValueError):
        BranchingNetwork(sigma=5.0, fanout=4)


def test_constructor_rejects_zero_fanout():
    # Arrange / Act / Assert: sigma=0.0 passes the sigma check, so only the fanout check can raise
    with pytest.raises(ValueError):
        BranchingNetwork(sigma=0.0, fanout=0)


def test_same_seed_gives_identical_avalanche_sizes():
    # Arrange
    first = BranchingNetwork(n=1000, sigma=1.0, seed=7)
    second = BranchingNetwork(n=1000, sigma=1.0, seed=7)
    # Act
    sizes_first = [first.avalanche() for _ in range(100)]
    sizes_second = [second.avalanche() for _ in range(100)]
    # Assert
    assert sizes_first == sizes_second
