"""specs/022 T102 (R1) -- the incumbent recall fixes F1-F4 (r1-bounded-recall.md 2.7, 2.14, 2.16).

Each test is the fix's pre-registered red, firing on the unfixed incumbent (measured 2026-10-04 by
the P1 audit, seed 14000: F = 50 None-trap false matches, B5w boot 2 window 20 over 10 lake
records with 0 written). Every brain here runs persist=True inside `throwaway_home()`.
"""

import pytest

from snn_data_lake.substrate import home as H
from snn_data_lake.substrate import lake_recall as LR

EPS = [
    {"who": "arm", "what": f"w{i % 7}", "where": f"p{i % 5}", "when": f"t{i}", "affect": "calm"}
    for i in range(200)
]
ODD = [
    {"who": "arm", "what": "lone", "where": "px", "when": f"u{j}"} for j in range(3)
]  # no `affect`


@pytest.fixture
def lake_brain():
    """A persist brain over 203 episodes: ODD sits mid-lake, far outside the 64-episode window."""
    from snn_data_lake.engine.brain import make_brain

    with H.throwaway_home():
        for e in EPS[:100] + ODD + EPS[100:]:
            assert H.save_episode(e)
        b = make_brain(seed=0, persist=True)
        try:
            yield b
        finally:
            b.close()


def test_f1_a_missing_slot_never_matches_the_string_none(lake_brain):
    # 1.4 (a): `str(ep.get("affect")) == "None"` matched an episode LACKING affect at confidence 1.0
    got = lake_brain.recall_episode_durable({"when": "u1", "affect": "None"}, min_conf=1.0)
    assert got["source"] == "miss" and not got["episode"], got
    # the positive: the same nonresident episode IS recalled by a cue it can satisfy
    hit = lake_brain.recall_episode_durable({"when": "u1"}, min_conf=1.0)
    assert hit["source"] == "lake" and hit["episode"] == ODD[1], hit


def test_f1_the_subcue_test_is_presence_checked():
    # the same shape in LakeRecall._is_subcue (it gates the calibration null's rejection sampling)
    lr = LR.LakeRecall(episodes=[ODD[1], EPS[0]], seed=0)
    lr.attach([ODD[1], EPS[0]])  # attached mode builds its episode cache here
    assert not lr._is_subcue({"when": "u1", "affect": "None"})
    assert lr._is_subcue({"when": "u1"})
    assert LR.is_subcue({"when": "u1"}, ODD[1]) and not LR.is_subcue({"affect": "None"}, ODD[1])
    assert not LR.is_subcue({}, ODD[1])  # an empty cue addresses nothing


def test_f4_a_deep_tier_read_failure_refuses_visibly(lake_brain, monkeypatch):
    # D-b: a lake read failure was reported as source="miss" -- a hidden record, not an abstention
    def broken(*a, **k):
        raise OSError("planted read failure")

    monkeypatch.setattr(H, "load_episodes", broken)  # after construction: the boot restore is real
    got = lake_brain.recall_episode_durable(dict(EPS[0]), min_conf=1.0)  # nonresident: deep tier
    assert got["source"] == "refused", got
    assert "planted read failure" in got["reason"]


def test_f2_the_window_never_appends_an_episode_the_lake_refused(monkeypatch):
    # F2 isolated from F3: every save reports a duplicate, so the window must not grow. The patch
    # works because brain.py imports save_episode INSIDE the tick, at call time -- hoisting that
    # import
    # to module level would leave the patch unused, so `calls` must be > 0 or the red is vacuous.
    from snn_data_lake.engine.brain import make_brain

    with H.throwaway_home():
        b = make_brain(seed=0, persist=True)
        try:
            calls = []
            monkeypatch.setattr(
                H, "save_episode", lambda episode, path=None: calls.append(1) or False
            )
            before = list(b._episode_window)
            for _ in range(30):
                b.tick()
            assert calls, "the patched save_episode was never reached: a vacuous red"
            assert b._episode_window == before
        finally:
            b.close()


def test_f3_two_boots_form_distinct_episodes_and_the_window_mirrors_the_lake():
    # 1.4 (d) / B5w: boot 2 re-formed byte-identical episodes and BinLog dedup kept none of them
    from snn_data_lake.engine.brain import make_brain

    with H.throwaway_home():
        sizes, sessions = [], []
        for _boot in range(2):
            b = make_brain(seed=0, persist=True)
            for _ in range(100):
                b.tick()
            window, cap = list(b._episode_window), b._episode_consolidator.capacity
            sessions.append(b._session)
            b.close()
            lake = H.load_episodes()
            assert window == lake[-cap:]  # the window mirrors what the lake holds
            sizes.append(len(lake))
        assert sizes[0] > 0 and sizes[1] == 2 * sizes[0], sizes
        assert sessions[1] > sessions[0]
        assert {e["session"] for e in H.load_episodes()} == {str(s) for s in sessions}


def test_f3_no_boot_session_means_no_autobiographical_write(monkeypatch):
    # R2's condition on F3 (brain.py boot refusal path): next_session failing leaves
    # Brain._session None;
    # the tick must SKIP the durable write -- a session-less record is invisible to
    # home.next_session,
    # so the next boot could reuse a session number
    from snn_data_lake.engine.brain import make_brain

    def broken(*a, **k):
        raise OSError("planted session read failure")

    with H.throwaway_home():
        monkeypatch.setattr(H, "next_session", broken)
        b = make_brain(seed=0, persist=True)
        try:
            for _ in range(30):
                b.tick()
            assert b._session is None
            assert H.load_episodes() == [] and b._episode_window == []
        finally:
            b.close()


def test_f3_the_session_slot_is_provenance_not_recall_evidence():
    # F3's side effect, measured by
    # test_episode_durability::test_recall_reaches_past_working_memory:
    # with a `session` slot every same-boot neighbour matched one cue slot for free, lifting a wrong
    # window answer to confidence .5 (the default bar). Provenance never counts toward confidence.
    a = {
        "who": "self",
        "what": "rest",
        "where": "p1",
        "when": "5",
        "affect": "calm",
        "session": "1",
    }
    b = {
        "who": "owner",
        "what": "wave",
        "where": "p2",
        "when": "9",
        "affect": "joy",
        "session": "1",
    }
    lr = LR.LakeRecall(episodes=[b], seed=0)
    lr.attach([b])
    hit = lr.recall(a, k=1)[0]
    assert hit["confidence"] == 0.0 and hit["contradicted"] == 5, (
        hit
    )  # five content slots, none shared
    lr.attach([a, b])
    assert lr.recall(a, k=1)[0]["episode"] == a and lr.recall(a, k=1)[0]["confidence"] == 1.0
    assert lr.recall({"session": "1"}, k=1) == []  # a cue of provenance alone addresses nothing


def test_f3b_a_provenance_only_cue_is_a_miss_in_the_deep_tier_too():
    # R2's refutation: recall() refused a session-only cue but the deep tier's is_subcue answered it
    # at confidence 1.0 with the newest episode of that boot -- two verdicts for one cue
    ep = {
        "who": "self",
        "what": "rest",
        "where": "p1",
        "when": "5",
        "affect": "calm",
        "session": "1",
    }
    assert not LR.is_subcue({"session": "1"}, ep)
    assert LR.is_subcue(
        {"when": "5", "session": "1"}, ep
    )  # session still must agree beside content
    assert not LR.is_subcue({"when": "5", "session": "2"}, ep)
