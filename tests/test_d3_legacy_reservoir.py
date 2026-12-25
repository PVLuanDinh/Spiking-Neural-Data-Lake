"""D3 / D-369 (1)(c): a reservoir record saved under the CONSTANT threshold, frozen on the base
before any D3 rule code (tests/fixtures/d3_legacy_reservoir.json: the D14 record after 16 percepts
and the fingerprint chain of the next 64). D14 now writes such a record to the live lake each night,
so D-371's premise (no constant-threshold binding exists) no longer holds. On this base the record
must restore and replay byte-exactly; Change B must keep that, or refuse it by a ruled rule, never
misread it."""

import json
from pathlib import Path

import numpy as np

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
