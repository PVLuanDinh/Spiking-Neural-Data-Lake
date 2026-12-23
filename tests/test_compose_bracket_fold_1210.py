"""The boot's bracket scan rides the strict scan pass (A+B ruled 2026-12-10, G3 onto main).

`BracketScan` (stepped by `scan_learner_events(observe=...)`) must give exactly `bracket_scan`'s
answer over the same events, so the boot keeps its walk pins (3 re-walks; 6 or fewer overall).
Equivalence on fixtures with an open, a closed and an abandoned bracket, and on a real lake with a
torn tail after them.
"""

import json
import os

import pytest
from test_g9_posed_actor import _bind, _teach
from test_g9_trial_door import _commit_body, _crash_in_bracket, _open_with_ops
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart

from snn_data_lake.readout.posed_problem import BracketScan, PosedRefused, bracket_scan

OPEN = {"op": "trial_commit_open", "problem_id": "p", "n_ops": 1, "trial_digest_masked": "0" * 64}
T = {"op": "teach", "problem_id": "p", "bracket": "1-1"}
CLOSE = {"op": "trial_commit_close", "problem_id": "p", "bracket": "1-1", "commit": {"x": 1}}
AB = {"op": "trial_commit_abandoned", "problem_id": "p", "bracket": "1-1"}


def _ev(eid, value):
    return {"kind": "posed_problem", "event_id": eid, "source": json.dumps(value)}


def _stepped(events):
    scan = BracketScan()
    for e in events:
        scan.step(e)
    return scan.result()


@pytest.mark.parametrize(
    "events",
    [
        [_ev("1-1", OPEN), _ev("1-2", T), {"kind": "teach", "event_id": "1-3"}],  # open
        [_ev("1-1", OPEN), _ev("1-2", T), _ev("1-4", CLOSE)],  # closed
        [_ev("1-1", OPEN), _ev("1-2", T), _ev("2-1", AB)],  # abandoned
        [
            _ev("1-1", OPEN),
            _ev("1-2", T),
            _ev("1-4", CLOSE),
            _ev("2-1", {**OPEN}),
            _ev("2-2", {**T, "bracket": "2-1"}),
            _ev("3-1", {**AB, "bracket": "2-1"}),
            _ev("3-2", {**OPEN}),
        ],  # all three
    ],
)
def test_the_stepper_equals_the_list_scan(events):
    assert _stepped(events) == bracket_scan(events)


@pytest.mark.parametrize(
    ("events", "code"),
    [
        ([_ev("1-1", OPEN), _ev("1-2", OPEN)], "BRACKET_NESTED"),
        ([_ev("1-4", CLOSE)], "BRACKET_ORPHAN"),
        ([_ev("1-1", OPEN), _ev("1-4", CLOSE), _ev("1-5", T)], "BRACKET_TAG"),
        (
            [_ev("1-1", OPEN), _ev("1-2", {"op": "teach", "problem_id": "p"})],
            "BRACKET_INCONSISTENT",
        ),
    ],
)
def test_the_stepper_refuses_where_the_list_scan_refuses(events, code):
    with pytest.raises(PosedRefused, match=code):
        bracket_scan(events)
    with pytest.raises(PosedRefused, match=code):
        _stepped(events)


def _folded_and_separate():
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    scan = BracketScan()
    events = scan_learner_events(
        tuple(KIND_SPECS), strict=True, return_receipt=True, observe=scan.step
    )[0]
    return scan.result(), bracket_scan(events)


def _tear(private):
    lake = os.path.join(str(private), "brain_lake.bin")
    with open(lake, "ab") as f:
        f.write(b"\x40\x00\x00\x00torn")  # a length prefix with too few bytes behind it


@pytest.mark.pool
def test_on_a_real_lake_with_a_torn_tail_the_folded_scan_equals_the_separate_one():
    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        brain._g9_trial_commit(_commit_body())  # a closed bracket
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        _crash_in_bracket(brain, 1)  # an open bracket
        _close_for_restart(brain)
        _tear(private)
        folded, separate = _folded_and_separate()
        assert folded == separate and folded[0] and folded[2], folded  # open + closed seen
        assert _restart(private)["fault"] is None  # the boot writes the abandoned row
        _tear(private)
        folded, separate = _folded_and_separate()
        assert folded == separate and folded[0] and not folded[1], folded  # now abandoned
