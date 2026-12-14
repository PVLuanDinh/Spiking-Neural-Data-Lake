"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) 0b item 2c: the width-700 percept journal tag.

A persisted CI1 brain's learner is 700 wide; before this tag the write-ahead sink refused every
percept, so no CI1 arm could hydrate across a per-task reopen. The tag must pass all THREE width
checks, each with its own red: the journal write (Brain._record_percept), hydration
(hydrate_transitions) and the codec (pack/unpack at 700). An unregistered width stays a counted
refusal that never latches. Dev seed 15000 (the R2 P3 block). RED FIRST: the registry and journal
tests failed before the tag existed."""

import random

import pytest

DEV_SEED = 15000
CI1_WIDTH = 700


def _vec(seed, width=CI1_WIDTH):
    rng = random.Random(seed)
    return [rng.random() for _ in range(width)]


def _ev(session, seq, pseq, x, cat, *, encoder=None):
    from snn_data_lake.growth.neurogenesis_engine import pack_percept

    return {
        "kind": "percept",
        "event_id": f"{session}-{seq}",
        "stream": "wake",
        "session": str(session),
        "seq": str(seq),
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
        "x": pack_percept(x),
        "category": str(cat),
        "n_protos": "9",
        "proto_boot": "9",
        "proto_flushed": "9",
        "pseq": str(pseq),
        "provenance": "self",
        "encoder": encoder or f"arm.percept gained width={len(x)}",
    }


def _hydrate(events, width=CI1_WIDTH):
    from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions

    return hydrate_transitions(events, width=width, n_units=9, buffer_cap=1000, current_session=2)


def _percept_events():
    from snn_data_lake.substrate import home

    return [e for e in home.load_episodes(all_kinds=True) if e.get("kind") == "percept"]


def test_the_width_700_tag_is_registered_beside_64():
    from snn_data_lake.substrate.learner_events import KIND_SPECS

    assert {"arm.percept gained width=64", "arm.percept gained width=700"} <= KIND_SPECS["percept"][
        "encoders"
    ]


@pytest.mark.parametrize("width, journaled", [(CI1_WIDTH, 1), (701, 0)])
def test_journal_write_takes_700_and_still_refuses_an_unregistered_width(width, journaled):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=DEV_SEED, persist=True, device="cpu")
        try:
            brain.brain.arm.learner.dim = width
            if journaled:
                brain.neuro.observe(_vec(1, width), 0)
            else:
                with pytest.raises(RuntimeError, match="not buffered"):
                    brain.neuro.observe(_vec(1, width), 0)
            events = _percept_events()
            assert len(events) == journaled and brain._r2_fault is None
            if journaled:
                assert events[0]["encoder"] == "arm.percept gained width=700"
        finally:
            brain.close()


def test_hydration_pairs_700_wide_events_and_refuses_a_short_one():
    good = [_ev(1, 1, 1, _vec(1), 0), _ev(1, 2, 2, _vec(2), 1), _ev(1, 3, 3, _vec(3), 2)]
    out = _hydrate(good)
    assert not out["refusals"] and len(out["x"]) == 2 and out["y"] == [1, 2]
    short = _ev(1, 2, 2, _vec(2, 699), 1, encoder="arm.percept gained width=700")
    assert _hydrate([good[0], short, good[2]])["refusals"] == {"width": 1}


def test_the_codec_round_trips_700_wide_bit_exact_and_a_cut_payload_is_refused():
    from snn_data_lake.growth.neurogenesis_engine import pack_percept, unpack_percept

    x = _vec(5)
    blob = pack_percept(x)
    assert unpack_percept(blob) == x and len(unpack_percept(blob)) == CI1_WIDTH
    assert unpack_percept(blob[: len(blob) // 2]) is None
