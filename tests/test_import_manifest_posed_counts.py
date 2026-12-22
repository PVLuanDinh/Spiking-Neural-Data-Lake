"""A+B condition 1 (2026-12-11): the two posed_problem -> g5_* allow-list counts are exact, and
the GAP7 direction gate reds on a drift in EITHER direction (one statement more or one fewer)."""

import pytest

from snn_data_lake.gates import import_manifest as im

PAIRS = {
    # 2026-12-15, PR 93 (T131): +1, posed_problem._reader_learner (gates/import_manifest.py line)
    ("readout.posed_problem", "instruments.g5_part_d_cells"): 5,  # + 2026-12-17 PR 102 N37 helpers
    ("readout.posed_problem", "instruments.g5_readout_cells"): 4,
    # 2026-12-15, landing batch PR 89: the disclosed feed_readout pair (PR 31), pinned the same way
    ("growth.feed_readout", "instruments.g5_readout_cells"): 2,
}


def test_counts_are_pinned_exactly():
    for pair, n in PAIRS.items():
        assert im.ENGINE_INSTRUMENTS_ALLOWLIST[pair] == n


@pytest.mark.parametrize("pair", sorted(PAIRS))
@pytest.mark.parametrize("delta", [-1, +1])
def test_drift_either_way_reds(pair, delta):
    sites = {p: [f"x.py:{i}" for i in range(n)] for p, n in im.ENGINE_INSTRUMENTS_ALLOWLIST.items()}
    assert im.direction_reds(sites) == []
    n = PAIRS[pair] + delta
    sites[pair] = [f"x.py:{i}" for i in range(n)]
    reds = im.direction_reds(sites)
    assert len(reds) == 1 and reds[0].startswith(f"COUNT {pair[0]} -> {pair[1]}")


def test_tree_matches_the_pins():
    sites = im.direction_sites()
    for pair, n in PAIRS.items():
        assert len(sites[pair]) == n
