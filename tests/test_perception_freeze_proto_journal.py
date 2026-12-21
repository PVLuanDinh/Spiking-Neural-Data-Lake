"""Merge-time red owed by PR 61/63 (perception freeze) and PR 55 (prototype journal r1), for
whichever lands second (PERCEPTION-BOOT-NAMING-1208.md owed list). On a boot where vision is
FROZEN (home prototypes, no real vision percepts):
  (1) the frozen kind writes no `proto_recruit` row, and the arm writes no `percept` row (its
      grower feed is refused);
  (2) the healthy kind (audio, nothing at home) still journals its own recruits;
  (3) after a kill before the prototype flush, the next boot's rebuild re-adds the healthy kind's
      recruits exactly and recruits nothing for the frozen kind.
Recruits are PLANTED through `_consume_perception` (one-hot percepts), never seed-dependent. The
kill is a close whose `_flush_prototypes` is skipped (the journal rows stay, the record is the
previous boot's). Dev seed 15000 (R2's block)."""

from collections import Counter

import pytest

SEED = 15000
_ASSET_VARS = ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK")


@pytest.fixture
def no_assets(monkeypatch):
    for var in _ASSET_VARS:
        monkeypatch.setenv(var, "")


def _kinds():
    from snn_data_lake.substrate import home

    return Counter(
        (str(e.get("kind")), str(e.get("store", ""))) for e in home.load_episodes(all_kinds=True)
    )


def _one_hot(i, n):
    return [1.0 if j == i else 0.0 for j in range(n)]


def test_a_frozen_kind_journals_nothing_and_a_kill_rebuilds_only_the_healthy_kind(no_assets):
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.growth.growing_learner import GrowingLearner
    from snn_data_lake.substrate.home import load_state, save_state

    vis = GrowingLearner(vigilance=0.86, dim=8)
    vis.observe([0.5] * 8)
    save_state(PROTOTYPES_STATE, {"vis": vis.state_dict()})
    restored = vis.state_dict()

    b = make_brain(seed=SEED, persist=True, device="cpu")
    try:
        assert b._perception_frozen == {"vision"} and b._r2_fault is None
        before = _kinds()
        for i in range(3):  # each a novel percept of both kinds: would recruit in both learners
            b._real_percept, b._audio_percept = _one_hot(i, 8), _one_hot(i, 16)
            b._consume_perception()
        rows = _kinds() - before
        # (1) the frozen kind writes nothing; no percept row (the grower feed is not reached here)
        assert rows[("proto_recruit", "vis")] == 0
        assert rows[("percept", "")] == 0
        assert b._perception_refused == {"vision": 3}
        assert b._vis_learner.state_dict() == restored
        # (2) the healthy kind journals each recruit write-ahead
        assert rows[("proto_recruit", "aud")] == 3
        assert b._aud_learner.n_units == 3 and b._proto_recruit_refused == 0
        aud = b._aud_learner.state_dict()["prototypes"]
        b._flush_prototypes = lambda: None  # the kill: no prototype flush
    finally:
        b.close()

    c = make_brain(seed=SEED, persist=True, device="cpu")
    try:
        # (3) the rebuild re-adds the audio recruits exactly; vision has no row and stays restored
        stores = (c._r2_proto_rebuild or {}).get("stores", {})
        assert stores.get("aud") == {"rows": 3, "added": 3}, stores
        assert "vis" not in stores, stores
        assert c._aud_learner.state_dict()["prototypes"] == aud
        assert c._perception_frozen == {"vision"}
        assert c._vis_learner.state_dict() == restored
    finally:
        c.close()
    saved = load_state(PROTOTYPES_STATE, default=None)
    assert saved["vis"].pop("r2_cursor", None) is None
    assert saved["vis"] == restored
