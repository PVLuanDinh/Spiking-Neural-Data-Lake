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


def test_same_seed_gives_identical_avalanche_sizes():
    # Arrange
    first = BranchingNetwork(n=1000, sigma=1.0, seed=7)
    second = BranchingNetwork(n=1000, sigma=1.0, seed=7)
    # Act
    sizes_first = [first.avalanche() for _ in range(100)]
    sizes_second = [second.avalanche() for _ in range(100)]
    # Assert
    assert sizes_first == sizes_second
