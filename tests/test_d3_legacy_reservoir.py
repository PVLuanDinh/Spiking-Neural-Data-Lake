"""D3 / D-369 (1)(c): a reservoir record saved under the CONSTANT threshold, frozen on the base
before any D3 rule code (tests/fixtures/d3_legacy_reservoir.json: the D14 record after 16 percepts
and the fingerprint chain of the next 64). D14 now writes such a record to the live lake each night,
so D-371's premise (no constant-threshold binding exists) no longer holds. On this base the record
must restore and replay byte-exactly; Change B must keep that, or refuse it by a ruled rule, never
misread it."""

import json
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.engine import brain as B

FIXTURE = Path(__file__).parent / "fixtures" / "d3_legacy_reservoir.json"


def test_the_constant_threshold_record_restores_and_replays_byte_exactly():
    frozen = json.loads(FIXTURE.read_text())
    pool, ticks = B.restore_reservoir(frozen["record"], frozen["brain_seed"])
    assert ticks == 16
    chain = []
    for x in np.random.default_rng(32).uniform(0, 1, (64, 64)):
        pool.percept(x)
        chain.append(pool.fingerprint())
    assert chain == frozen["chain"]


def test_the_frozen_record_is_what_this_code_writes():
    frozen = json.loads(FIXTURE.read_text())
    pool = B.make_reservoir(0)
    for x in np.random.default_rng(31).uniform(0, 1, (16, 64)):
        pool.percept(x)
    written = json.loads(json.dumps(B.reservoir_carrier(pool, 0, 16)))
    # Phase B (A22.4) bumped the writer to v3 with "models"; the frozen v2 record reads as pure LIF,
    # so everything else this code writes must still equal it byte for byte
    from snn_data_lake.growth.neuron_zoo import PURE_LIF

    expect = dict(frozen["record"], schema=B.RESERVOIR_SCHEMA, models=PURE_LIF.record(pool.lam))
    assert written == json.loads(json.dumps(expect))


@pytest.mark.parametrize("key", ["thr_c_q", "thr_ext_c_q"])
def test_a_record_that_names_a_deleted_threshold_rule_is_refused_by_name(key):
    """D3's two rules were deleted on 2026-12-28; a record saved under either must never be read as
    the constant threshold."""
    frozen = json.loads(FIXTURE.read_text())
    with pytest.raises(ValueError, match=f"REFUSED: reservoir record bound to {key} 99416"):
        B.restore_reservoir({**frozen["record"], key: 99416}, frozen["brain_seed"])


def test_a_pool_refusal_on_the_live_path_is_named_not_only_counted():
    """Reviewer D: Brain._drive_reservoir catches what the pool raises, so the brain must name the
    reason; otherwise the pool could stop quietly."""
    from snn_data_lake.substrate.home import throwaway_home

    def refuse(*args, **kwargs):
        raise ValueError("REFUSED: planted pool refusal")

    with throwaway_home():
        b = B.make_brain(seed=0, persist=False)
        try:
            b.reservoir.step = refuse
            before = b.state()
            b._drive_reservoir(np.zeros(64))
            after = b.state()
        finally:
            b.close()
    assert after["reservoir_refusals"] == before["reservoir_refusals"] + 1
    assert after["reservoir_last_refusal"] == "ValueError: REFUSED: planted pool refusal"
