"""GAP5 (gap 2.3 item 5), the rest: MEASURED charge on the owner-drawn engine connections.

Lane E5 declared the six connections on the wiring manifest (tests/test_fcc_e5_engine_ports.py).
A declared port is anatomy, not liveness (P3: registration alone never greens). This file holds
the measured half for the five edges the manifest can carry today: each edge's replay-twice A/B
(port_charge_probe.measure_engine_charge) must

  * read every frame on the pinned arm (a neuter nobody read proves nothing),
  * DIVERGE (live vs pinned payload, through the edge's real consumer code),
  * RESPOND in the direction the mechanism predicts (divergence alone attributes nothing),
  * NOT diverge on a dead stream whose every frame equals the pin (the specificity control:
    the T029 lesson, a null that is only arithmetic or a quantization leak must not green),

and the committed attribution in tools/region_charge_evidence.json must reproduce exactly.
The sixth edge (posed problem) waits on its payload type (GAP5-OPEN-VALUES-1205.md, V1).
"""

import pytest

from snn_data_lake.gates.manifest_gate import rebuild_from_registrants
from snn_data_lake.instruments import port_charge_probe as pcp

MEASURABLE = ("feed", "transport", "reservoir", "readout", "return")


@pytest.fixture(scope="module")
def measured():
    return {name: pcp.measure_engine_charge(name) for name in MEASURABLE}


@pytest.fixture(scope="module")
def dead():
    return {name: pcp.measure_engine_charge(name, dead=True) for name in MEASURABLE}


def test_every_engine_edge_named_here_is_a_declared_edge():
    edges = set(rebuild_from_registrants().edges)
    for name in MEASURABLE:
        assert pcp.ENGINE_EDGES[name] in edges, f"{name}: {pcp.ENGINE_EDGES[name]} not declared"


@pytest.mark.parametrize("name", MEASURABLE)
def test_engine_edge_is_charged(measured, name):
    m = measured[name]
    assert m["reads"] == m["measured"]["n_frames"] > 0, f"{name}: the pin must be read every frame"
    assert m["diverged"], f"{name}: pinning the payload changed nothing downstream"
    assert m["responded"], f"{name}: diverged, but not in the direction the mechanism predicts"


@pytest.mark.parametrize("name", MEASURABLE)
def test_dead_stream_does_not_diverge(dead, name):
    d = dead[name]
    assert d["reads"] > 0
    assert not d["diverged"], f"{name}: a stream equal to the pin diverged -- the A/B leaks"
    assert not d["responded"], f"{name}: a dead stream 'responded' -- the criterion is vacuous"


@pytest.mark.parametrize("name", MEASURABLE)
def test_committed_attribution_reproduces(measured, name):
    rec = pcp.read_attribution(pcp.ENGINE_EDGES[name])
    assert rec is not None and rec["diverged"] is True, (
        f"{name}: no committed attribution -- run "
        "`python -m snn_data_lake.instruments.port_charge_probe --record-engine` and commit it"
    )
    assert rec["measured"] == measured[name]["measured"], (
        f"{name}: committed attribution does not reproduce: {rec['measured']} vs "
        f"{measured[name]['measured']}"
    )


def test_posed_problem_edge_is_not_measured_yet():
    """V1 open: the posed-problem payload is a string key the f4 ring cannot carry. Refusing is
    the honest state; this pin goes when the debate's outcome lands."""
    assert "posed problem" not in pcp.ENGINE_EDGES
    with pytest.raises(KeyError):
        pcp.measure_engine_charge("posed problem")
