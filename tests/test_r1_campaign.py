"""specs/022 T102 (R1): the campaign apparatus (r1-bounded-recall.md A2, A4) -- the generator and fixture
fixes the real brain needed (DRAFT R1-CAMP-A1/A2), then the campaign driver's arms, controls and
aggregation. Brains run in a tmp NORD_HOME; nothing here reads a confirmatory or reserve seed."""

import importlib
import os
import sys

import pytest

from snn_data_lake.instruments import recall_audit as ra

sys.path.insert(0, os.path.dirname(__file__))
from r1_c8_fixture import TEACH_TARGETS, distractor_events, legacy_teach_records  # noqa: E402

TINY = dict(n_auto=240, boots=3, n_filler=40, filler_bytes=64, capacity=64, counts=ra.TINY_COUNTS)
DEV = 14000  # exposed dev seed (2.8)


def _wl(seed=DEV):
    return ra.make_workload(seed, teach=legacy_teach_records(), learner=distractor_events(), **TINY)


@pytest.fixture
def H(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.substrate import home

    return importlib.reload(home)


def _write(H, wl):
    for r in wl.records:
        if r.episode is None:
            H._log().append(r.blob)
        else:
            H.save_episode(r.episode)


@pytest.mark.parametrize("seed", [DEV, DEV + 1, DEV + 2])
def test_camp_a1_the_learner_journal_keeps_its_chronology_in_the_stream(seed):
    rows = [r.episode for r in _wl(seed).records if r.label in ("teach", "learner")]
    order = [(int(e["session"]), int(e["seq"])) for e in rows]
    assert order == sorted(order) and len(order) == len(legacy_teach_records()) + len(
        distractor_events()
    )


def test_camp_a1_red_a_scattered_journal_closes_the_r2_writer(H):
    """The red the fix answers: the same records with two teach rows swapped refuse at boot."""
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    t = legacy_teach_records()
    for e in [t[1], t[0], *t[2:]]:
        assert H.save_episode(e)
    *_rest, receipt = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)
    import json

    assert json.loads(receipt)["complete"] is False


def test_camp_a2_an_intact_workload_boots_with_a_session_and_no_r2_fault(H):
    """A2's INTACT arm through the real consumer: no critical refusal, writer open, session installed,
    the teach targets are the live learner's labels, and the window equals the oracle's."""
    from snn_data_lake.engine.brain import make_brain

    wl = _wl()
    _write(H, wl)
    b = make_brain(seed=0, persist=True)
    try:
        assert b._r2_fault is None and b._session is not None
        assert set(TEACH_TARGETS) <= set(b.brain._ixn.responses)
        assert b._episode_consolidator.capacity == TINY["capacity"]
        assert b._episode_window == ra.Oracle(wl.records).expected_window(TINY["capacity"])
    finally:
        b.close()
