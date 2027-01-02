"""A home made with the slow quarter (removed 2027-01-02, docs/handoff/G5-LEAK-MASK-OWED-1224.md) is
refused by name: its readers were taught on another reservoir. Scratch homes only."""

import pytest

from snn_data_lake.substrate import home

MARK, POOL = "slow_quarter.json", "reservoir_pool.json"
SLOW = {"frac": 0.25, "decay": 0.99}


def _refused():
    from snn_data_lake.engine.brain import make_brain

    rows = home.KnowledgeLog()._bin.count()
    with pytest.raises(RuntimeError, match="SLOW_QUARTER_HOME.*f9fccb6de"):
        make_brain(seed=0, persist=True)
    assert home.KnowledgeLog()._bin.count() == rows  # refused before the boot writes


@pytest.mark.parametrize("mark", [b'{"frac": 0.25, "decay": 0.99}', b"{broken"])
def test_a_home_that_carries_the_mark_is_refused(mark):
    with home.throwaway_home():
        assert home.save_named_state(MARK, mark)
        _refused()


def test_a_home_whose_reservoir_record_says_slow_is_refused_even_if_its_mark_can_not_be_read(
    monkeypatch,
):
    """Reviewers E and F (PR 313): the mark can be damaged, or its read can fail."""
    real = home.load_named_state

    def fails(name, *args):
        if name == MARK:
            raise OSError("planted")
        return real(name, *args)

    with home.throwaway_home():
        assert home.save_state(POOL, {"slow": SLOW})
        _refused()
        monkeypatch.setattr(home, "load_named_state", fails)
        _refused()


def test_a_slow_reservoir_record_and_a_snapshot_with_per_unit_decay_are_refused():
    """The mask under the quarter is gone too: what was saved with it is never run without it."""
    import io

    import numpy as np

    from snn_data_lake.engine.brain import make_reservoir, reservoir_carrier, restore_reservoir
    from snn_data_lake.gates.replay_gate import SnapshotRefused, capture, restore

    pool = make_reservoir(3)
    rec = reservoir_carrier(pool, 3, 0)
    restore_reservoir(rec, 3)
    with pytest.raises(ValueError, match="slow units.*f9fccb6de"):
        restore_reservoir(dict(rec, slow=SLOW), 3)
    with np.load(io.BytesIO(capture(pool._kt, {}))) as z:
        arrays = {k: z[k] for k in z.files}
    buf = io.BytesIO()
    np.savez(buf, unit_decay_crc=np.array(1), **arrays)
    with pytest.raises(SnapshotRefused, match="per-unit decay.*f9fccb6de"):
        restore(buf.getvalue(), pool._kt)
