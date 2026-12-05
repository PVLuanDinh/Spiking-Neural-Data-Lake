"""GAP5 V1 (decided 2026-12-05 by reviewers C + D, option A): the manifest's `key` dtype.

A key is a UTF-8 id (a posed problem's taught_problems key, "i.3", "c1d"). The decision's
conditions, one test group each:
  1. it is refused on any dense or vector port and under any join but arbitrate (construction
     refuses; a loaded artifact that slips past construction is a check_types finding);
  2. an over-length, empty or non-UTF-8 id is REFUSED, never truncated;
  3. a key is never readable as numeric drive (a key frame on a numeric port refuses, and a
     numeric frame on a key port refuses);
  4. the manifest file round trip keeps it (and a stripped key port reds on the load path);
  5. the posed-problem edge declares it at both ends.
The key edge's CHARGE (swap in another valid key) is in tests/test_engine_port_charge.py.
"""

import pytest

from snn_data_lake.engine.signal_ring import JoinConsumer, KeyFanIn, SignalRing
from snn_data_lake.engine.wiring_manifest import KEY_MAX_BYTES, Port, WiringManifest, check_key
from snn_data_lake.gates.manifest_gate import rebuild_from_registrants


def _key_port(kind="IN", **over):
    d = dict(
        name="problem_in" if kind == "IN" else "problem_out",
        region="cortex",
        shape=(1,),
        dtype="key",
        unit="problem_id",
        encoding="EVENT",
        kind=kind,
        declaring_module="growth_stop" if kind == "IN" else "brain",
    )
    d["join_policy" if kind == "IN" else "delivery_policy"] = (
        "arbitrate" if kind == "IN" else "all-or-none"
    )
    d.update(over)
    return Port(**d)


def test_a_well_formed_key_port_constructs():
    assert _key_port().dtype == "key" and _key_port("OUT").dtype == "key"


@pytest.mark.parametrize(
    "over",
    [
        {"encoding": "VEC_DENSE"},
        {"encoding": "SCALAR_DENSE"},
        {"shape": (4,)},
        {"join_policy": "sum"},
        {"join_policy": "max"},
        {"join_policy": "concat"},
        {"join_policy": "typed-merge"},
    ],
)
def test_key_refused_on_dense_vector_ports_and_non_arbitrate_joins(over):
    with pytest.raises(ValueError, match="key"):
        _key_port(**over)


def test_key_out_port_refuses_graded_delivery():
    with pytest.raises(ValueError, match="key"):
        _key_port("OUT", delivery_policy=("graded", "assoc"))


@pytest.mark.parametrize("bad", ["", "x" * (KEY_MAX_BYTES + 1), "\ud800", 3, None, b"c1d"])
def test_bad_ids_are_refused_never_truncated(bad):
    with pytest.raises(ValueError):
        check_key(bad)


def test_ids_at_the_limit_pass_whole():
    k = "é" * (KEY_MAX_BYTES // 2)  # two UTF-8 bytes each
    assert check_key(k) == k and len(k.encode("utf-8")) <= KEY_MAX_BYTES


def _ring_with(port):
    ring = SignalRing(slots=16)
    return ring, JoinConsumer(ring, port)


def test_key_frames_deliver_the_id_under_arbitrate():
    ring, cons = _ring_with(_key_port())
    ring.publish(JoinConsumer.key_frame(1, "brain", "c1d"))
    ring.publish(JoinConsumer.key_frame(2, "brain", "i.S0C1"))
    joined, lost = cons.poll_joined()
    assert lost == 0 and joined == [(1, "c1d"), (2, "i.S0C1")]


def test_two_keys_in_one_tick_refuse():
    ring, cons = _ring_with(_key_port())
    ring.publish(JoinConsumer.key_frame(1, "brain", "c1d"))
    ring.publish(JoinConsumer.key_frame(1, "other", "aii"))
    with pytest.raises(KeyFanIn):
        cons.poll_joined()


def test_a_key_is_never_readable_as_numeric_drive():
    numeric = _key_port(dtype="f4", encoding="VEC_DENSE", shape=(1,), join_policy="sum")
    ring, cons = _ring_with(numeric)
    ring.publish(JoinConsumer.key_frame(1, "brain", "c1d"))
    with pytest.raises(TypeError, match="key"):
        cons.poll_joined()
    ring2, cons2 = _ring_with(_key_port())
    ring2.publish(JoinConsumer.frame(1, "brain", [1.0]))
    with pytest.raises(TypeError, match="key"):
        cons2.poll_joined()


def test_key_frame_refuses_a_bad_id():
    with pytest.raises(ValueError):
        JoinConsumer.key_frame(1, "brain", "x" * (KEY_MAX_BYTES + 1))


def _manifest():
    m = WiringManifest()
    m.declare_port("brain", _key_port("OUT"))
    m.declare_port("growth_stop", _key_port())
    m.declare_edge("brain", "problem_out", "growth_stop", "problem_in")
    return m


def test_manifest_file_round_trip_keeps_the_key():
    pytest.importorskip("nir")
    m = _manifest()
    back = WiringManifest.from_hdf5_bytes(m.to_hdf5_bytes())
    assert back.to_dict() == m.to_dict()
    assert back.ports[("growth_stop", "problem_in")].dtype == "key"
    assert back.all_findings() == []


@pytest.mark.parametrize(
    "field,value", [("encoding", "VEC_DENSE"), ("join_policy", "sum"), ("shape", [3])]
)
def test_a_stripped_key_port_reds_on_the_load_path(field, value):
    d = _manifest().to_dict()
    for _key, pd in d["ports"]:
        if pd["kind"] == "IN":
            pd[field] = value
    loaded = WiringManifest.from_dict(d, strict=False)
    assert any("key" in f for f in loaded.check_types()), loaded.check_types()


def test_posed_problem_edge_declares_key_at_both_ends():
    m = rebuild_from_registrants()
    for k in (("brain", "problem_out"), ("growth_stop", "problem_in")):
        assert m.ports[k].dtype == "key", k


def test_teaching_edge_declares_key_at_both_ends():
    """GAP5 V2 (decided): the teaching deposit is a separate producer with its own port."""
    m = rebuild_from_registrants()
    assert ("brain", "teach_out", "interaction_learning", "teach_in") in m.edges
    for k in (("brain", "teach_out"), ("interaction_learning", "teach_in")):
        assert m.ports[k].dtype == "key" and m.ports[k].unit == "response_label", k
