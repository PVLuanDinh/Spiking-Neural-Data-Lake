"""GAP4 build step 7a (PREREG-GAP4-STANDING-PROBLEM.r11 3.3a item 12 and build order step 7a): the
fold's total pair count against the twin's live count of appends. TEST ONLY, no source change.

Item 12 (r7, code condition C3): hydrate_transitions returns only the last `buffer_cap` pairs and
restore_transitions returns the capped length, so the fold's TOTAL is a local; the test-only route
is to call hydrate_transitions directly with buffer_cap above the stream length and read len(x). The
twin's live count is the engine's own `transitions_buffered` (every append, popped or not),
cross-read against a count by hand. Two readings, each with its control:
  (i) a stream longer than buffer_cap: live count and fold total agree; the capped numbers do not;
  (ii) a planted unflushed tail (a crashed session's percepts with no flushed-prototype proof): the
       live count includes the tail's pairs, the fold refuses them as stale_proto. Control: the same
       tail with a durable flushed count is counted by both.
These are MEASUREMENTS of shipped code. They are expected GREEN on the base; they go red if the
engine's count or the fold's guard changes, which is the reading the home of C (item 12) rests on.
Dev seeds 15000 and up only. Nothing here touches a lake.

What these readings do and do not show (review C3, D1):
  * The events are TEST-BUILT: _event fills proto_boot, proto_flushed and pseq by hand from the
    sink rows, one event per observation, as the existing twin in
    tests/test_r2_p3_percept_transitions.py does. So the comparison is the fold's eligibility
    rules against the engine's append rule, not the production writer's records. Equality in (i)
    is close to built in (consecutive same-session events match appends).
  * _Sink, _event and _drive parallel the twin's _drive_pair fixture instead of extending it
    (item 12 said extend); same shape, minor duplication, one helper is the P2 reading.
  * Reading (ii) depends on current_session = 5 with no session 4 witness. At current_session = 4
    (the boot directly after the crashed session 3) the fold adds n_units = 9 as a proof
    (neurogenesis_engine.py:356-357) and the tail is ADMITTED (0 < 9, hand-traced by the review);
    that outcome is not pinned here and is the case most likely after a real crash (HYPOTHESIS as
    to frequency).
  * DISCLOSURE D1: the tail test pins that after an unclean stop the fold total (26) runs BELOW
    the live count (28) by the unflushed tail's pairs. If the fold becomes the home of C, a
    restarted engine's boundary origin sits behind an uninterrupted twin's after a crash, so the
    step 11 same-next-boundary property holds only on the refusal-free stream item 12 restricts it
    to. The brain.py boot-pass read (whole history or windowed) is not covered here.

MUTANTS the orchestrator can apply (HAND-VERIFIED ONLY, not run; each is one line, undo after):
  M1 drop the stale_proto guard. neurogenesis_engine.py:359
       `if not proofs or category >= max(proofs):`  becomes  `if False:`
     Red: test_an_unflushed_tail_is_in_the_live_count_but_the_fold_refuses_it (fold reads 28, not
     26, and refusals are {} not {"stale_proto": 3}). The other four tests stay green.
  M2 compare len(_buf_x) with the fold, engine side. neurogenesis_engine.py:558
       `self.transitions_buffered += 1`  becomes  `self.transitions_buffered = len(self._buf_x)`
     Red: test_above_the_cap_... (the capped twin's count reads 11, not 26). Green at buffer_cap
     1000, so only the capped twin sees it.
  M2' the same wrong reading, test side. In test_above_the_cap_..., the line
       `assert len(out["x"]) == by_hand == _adjacent_pairs(events)`  becomes
       `assert len(small._buf_x) == by_hand`
     Red: test_above_the_cap_... (10, not 26).
  M3 treat the hydrated count as the live total. The last assert of test_hydrating_... becomes
       `assert restored.transitions_buffered == live.transitions_buffered`
     Red: test_hydrating_a_capped_engine_... (10, not 26).
  M4 strictness of the guard. neurogenesis_engine.py:359 `category >= max(proofs)` becomes
       `category > max(proofs)`: category 0 against max proof 0 is then admitted.
     Red: the tail test, as M1.
"""

import random

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    NeurogenesisSelfImprove,
    hydrate_transitions,
    pack_percept,
)

SEED = 15000
WIDTH = 64
N_UNITS = 9
SESSION_LEN = 14  # percepts per session; a session forms SESSION_LEN - 1 pairs (hand)
CAP = 10  # buffer_cap below the stream: 2 sessions give 26 pairs (hand), 10 are kept
ABOVE = 10**6  # buffer_cap above any stream here


def _feats(seed):
    rng = random.Random(seed)
    return [rng.random() for _ in range(WIDTH)]


def _event(session, seq, pseq, x, cat, *, boot="9", flushed="9"):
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
        "proto_boot": boot,
        "proto_flushed": flushed,
        "pseq": str(pseq),
        "provenance": "self",
        "encoder": f"arm.percept gained width={len(x)}",
    }


class _Sink:
    """What the engine would write: the engine calls it once per observation, in order."""

    def __init__(self):
        self.rows = []

    def __call__(self, feats, cat):
        self.rows.append((list(feats), int(cat)))
        return True


def _drive(cap, sessions, *, tail_proto=None):
    """A twin engine with buffer_cap `cap` observing SESSION_LEN percepts in each of `sessions`
    sessions (a restart between them), then, if `tail_proto` is a (boot, flushed) pair, a 3-percept
    category-0 tail in the next session. Returns (engine, events in lake order)."""
    eng = NeurogenesisSelfImprove(
        refit_every=4, device="cpu", seed=SEED, online_readout=None, buffer_cap=cap
    )
    events, seq = [], 0
    plan = [(s, SESSION_LEN, None) for s in range(1, sessions + 1)]
    if tail_proto is not None:
        plan.append((sessions + 1, 3, tail_proto))
    for session, length, proto in plan:
        sink = _Sink()
        eng.transition_sink = sink
        eng._prev = None  # a restart: the first percept of a session has no predecessor
        for i in range(length):
            cat = 0 if proto is not None else i % 4
            eng.observe(_feats(session * 100 + i), cat)
        for i, (feats, cat) in enumerate(sink.rows):
            seq += 1
            kw = {} if proto is None else {"boot": proto[0], "flushed": proto[1]}
            events.append(_event(session, seq, i + 1, feats, cat, **kw))
    return eng, events


def _fold(events, *, current_session, cap=ABOVE):
    return hydrate_transitions(
        events, width=WIDTH, n_units=N_UNITS, buffer_cap=cap, current_session=current_session
    )


def _adjacent_pairs(events):
    """Pairs by hand: consecutive events of one session. No eligibility rule at all."""
    return sum(1 for a, b in zip(events, events[1:], strict=False) if a["session"] == b["session"])


# ---- (i) a stream longer than buffer_cap ------------------------------------------------------
def test_above_the_cap_the_fold_total_equals_the_live_appends_and_the_capped_numbers_do_not():
    """Kills reading the home of C from a capped number: the live buffer length (10) and the value
    restore_transitions returns (10) are both below the live appends (26); only the fold total read
    with buffer_cap above the stream (26) agrees. Mutant: compare len(_buf_x) with the fold."""
    big, events = _drive(1000, 2)
    small, small_events = _drive(CAP, 2)
    by_hand = 2 * (SESSION_LEN - 1)
    assert by_hand == 26
    assert big.transitions_buffered == len(big._buf_x) == by_hand
    assert small.transitions_buffered == by_hand and len(small._buf_x) == CAP
    assert small_events == events, "the recorded events do not depend on the engine's cap"
    out = _fold(events, current_session=3)
    assert len(out["x"]) == by_hand == _adjacent_pairs(events)
    assert out["refusals"] == {}, "a refusal-free stream, the control of item 12"
    assert len(_fold(events, current_session=3, cap=CAP)["x"]) == CAP


def test_hydrating_a_capped_engine_reads_the_live_count_not_the_capped_buffer():
    """CLAIM CHANGED BY STEP 11 (D-1 record section 18): before it a restored engine's count was the
    capped buffer length; now, on a refusal-free stream, it is the count the uninterrupted engine
    holds. Mutant: C set to len(buffer) again."""
    live, events = _drive(CAP, 2)
    restored = NeurogenesisSelfImprove(
        refit_every=4, device="cpu", seed=SEED, online_readout=None, buffer_cap=CAP
    )
    kept = restored.restore_transitions(events, n_units=N_UNITS, current_session=3)
    assert kept == len(restored._buf_x) == CAP
    assert live.transitions_buffered == 2 * (SESSION_LEN - 1) == restored.transitions_buffered
    assert restored.transitions_buffered != CAP
    assert restored.transition_origin == {
        "base": 0,
        "found": True,
        "pairs": 2 * (SESSION_LEN - 1),
        "refused": 0,
        "key": [2, len(events)],
        "trailing": 0,
        "total": 2 * (SESSION_LEN - 1),
        "refused_events": 0,
        "resync": None,
        "c_read": 2 * (SESSION_LEN - 1),
    }


# ---- (ii) a planted unflushed tail -------------------------------------------------------------
def test_an_unflushed_tail_is_in_the_live_count_but_the_fold_refuses_it():
    """The crashed session's three category-0 percepts carry boot 0 and flushed 0, so prototype 0 is
    unproven (category 0 is not below 0): the engine buffered 2 pairs from them, the fold refuses
    the 3 events as stale_proto. Kills a fold that counts an unproven tail, and a reading that the
    two counts always agree. Mutant: drop the stale_proto guard (counts then both read 28; M1 in the
    module docstring). current_session = 5 is what leaves the tail unproven: with 4, the n_units
    proof would admit it (see the module docstring)."""
    live, events = _drive(1000, 2, tail_proto=("0", "0"))
    assert live.transitions_buffered == 2 * (SESSION_LEN - 1) + 2 == 28  # hand
    assert _adjacent_pairs(events) == 28, "the chain itself is unbroken: only the proof refuses"
    out = _fold(events, current_session=5)
    assert len(out["x"]) == 26 and out["refusals"] == {"stale_proto": 3}


def test_control_the_same_tail_with_a_flushed_count_is_counted_by_both():
    """The negative twin of the test above: the tail carries a durable flushed count (9), the fold
    admits it, and the two counts agree at 28. Kills a fold that refuses every tail."""
    live, events = _drive(1000, 2, tail_proto=("9", "9"))
    out = _fold(events, current_session=5)
    assert live.transitions_buffered == len(out["x"]) == 28
    assert out["refusals"] == {}


# ---- step 11, measure first: the read-only bounded count tool ---------------------------------
def test_the_refusal_count_tool_reads_a_torn_lake_without_touching_it(tmp_path, capsys):
    """The tool walks the file itself (no BinLog: no resident payloads, no tail repair). On a lake
    with a torn tail it leaves every byte as it was, reports the torn bytes, and its fold equals
    the fold over the same events; under a cap smaller than the events it gives a census only."""
    import hashlib
    import importlib.util
    import json
    from pathlib import Path

    from snn_data_lake.substrate import home

    spec = importlib.util.spec_from_file_location(
        "step11_count",
        Path(__file__).parents[1]
        / "specs/022-unified-brain-arc/evidence/gap4_step11_refusal_count_1205.py",
    )
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    _eng, events = _drive(ABOVE, 2)
    lake = tmp_path / "copy.bin"
    for event in events:
        assert home.save_episode(event, path=str(lake))
    with open(lake, "ab") as f:
        f.write(b"\x40\x00\x00\x00torn")  # a frame that promises 64 bytes and holds 4
    before = hashlib.sha256(lake.read_bytes()).hexdigest()
    tool.main([str(lake)])
    out = json.loads(capsys.readouterr().out)
    assert hashlib.sha256(lake.read_bytes()).hexdigest() == before
    assert out["census"]["bytes_after_last_whole_frame"] == 8
    assert out["census"]["frames"] == len(events) and out["events"] == {"percept": len(events)}
    direct = hydrate_transitions(
        events, width=None, n_units=10**9, buffer_cap=10**9, current_session=out["next_session"]
    )
    assert out["next_session"] == 3
    assert out["fold"]["lenient"]["total_pairs"] == len(direct["x"]) > 0
    assert out["fold"]["lenient"]["refusals"] == dict(direct["refusals"])
    tool.main([str(lake), "1"])
    capped = json.loads(capsys.readouterr().out)
    assert capped["fold"] is None and capped["census"] == out["census"]
    assert hashlib.sha256(lake.read_bytes()).hexdigest() == before
