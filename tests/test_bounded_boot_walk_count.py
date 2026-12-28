"""Bounded boot (design r3): how many times one persisting construction reads the lake, counted at
runtime over a real `make_brain(persist=True)` reopen, not read off the code. Today: pass 1 (the
strict scan) plus three re-walks of its verified prefix (learner apply, grower fold, grower settle)
= 4. RED: restore a second learner walk in `hydrate` (planted and seen red, 2026-12-05), or a
third grower pass, and the count rises."""

from snn_data_lake.engine import brain as B
from snn_data_lake.substrate import home


def test_one_reopen_reads_the_lake_four_times(monkeypatch):
    calls = {"pass": 0, "replay": 0}
    real_pass, real_replay = home.strict_episode_pass, home.strict_episode_replay

    def counted_pass(*a, **kw):
        calls["pass"] += 1
        return real_pass(*a, **kw)

    def counted_replay(*a, **kw):
        calls["replay"] += 1
        return real_replay(*a, **kw)

    with home.throwaway_home():
        B.make_brain(seed=0, persist=True).close()  # a fresh lake
        monkeypatch.setattr(home, "strict_episode_pass", counted_pass)
        monkeypatch.setattr(home, "strict_episode_replay", counted_replay)
        B.make_brain(seed=0, persist=True).close()  # the reopen that is counted
    assert calls == {"pass": 1, "replay": 3}, calls


def test_a_reopen_copies_the_posed_problems_no_more_often_with_more_rows(monkeypatch):
    """2026-12-28: every chat, sleep or percept row, and every lesson after the last save, built the
    whole carrier map again. RED: build the map in `_g9_replay_event` for each such row, and the
    second count is higher. The sleep after the lessons is redone only if its digests match: they
    hold the map."""
    from test_g9_posed_actor import _teach
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _twin_episode, _two
    from test_multi_problem_port_2dii import _carriers
    from test_r2_replay_hydration import _close_for_restart

    maps = []
    real = B.Brain._g9_carrier_map
    monkeypatch.setattr(
        B.Brain, "_g9_carrier_map", lambda self, *a, **k: maps.append(1) or real(self, *a, **k)
    )
    with _port_brain() as (brain, _):
        _two(brain)  # the first one solved: its freeze row is read again at every reopen
        counts = []
        for n in (1, 6):
            ixn = brain.brain._ixn
            for i in range(n):
                ixn.learn_turn(f"hello {n} {i}", ixn.responses[0])
            assert brain._flush_interaction_learner()
            brain._flush_interaction_learner = lambda *a, **k: True  # a kill: nothing more is saved
            for _ in range(n):
                _teach(brain, brain._g9_actors["ii.twin"], _twin_episode())
            assert brain._r2_sleep_learning()
            _teach(brain, brain._g9_actors["ii.twin"], _twin_episode())
            before = _carriers(brain)
            _close_for_restart(brain)
            maps.clear()
            brain = B.make_brain(seed=0, persist=True, multi_problem_port=True)
            counts.append(len(maps))
            assert brain._r2_fault is None and brain._g9_refused == {}
            assert brain.brain._ixn._redo_count >= n + 2
            assert _carriers(brain) == before
            assert brain.brain._ixn._g9_carriers == brain._g9_carrier_map(brain._g9_actors)
        brain.close()
    assert counts[0] == counts[1], counts


def test_a_chat_row_after_a_refused_problems_row_puts_it_in_the_map():
    """Reviewer E, 2026-12-28: the map also holds what a refused problem missed. RED: leave
    `or self._g9_refused` out of `_g9_replay_event`, and the live map misses the lesson."""
    from test_g9_posed_actor import _teach
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _twin_episode, _two
    from test_r2_replay_hydration import _close_for_restart

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        real = brain._g9_carrier_map

        def damaged(*a, **k):
            carriers = real(*a, **k)
            carriers["ii.twin"]["units"][0]["threshold"] = 0.25
            return carriers

        brain._g9_carrier_map = damaged
        brain.brain._ixn._g9_carriers = damaged(brain._g9_actors)
        assert brain._flush_interaction_learner()
        brain._flush_interaction_learner = lambda *a, **k: True  # a kill: nothing more is saved
        brain._g9_carrier_map = real
        _teach(brain, brain._g9_actors["ii.twin"], _twin_episode())
        ixn = brain.brain._ixn
        ixn.learn_turn("hello", ixn.responses[0])
        _close_for_restart(brain)
        brain = B.make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert brain._r2_fault is None and set(brain._g9_refused) == {"ii.twin"}
            assert brain._g9_refused["ii.twin"]["skipped"] == 1
            assert brain.brain._ixn._g9_carriers == brain._g9_carrier_map(brain._g9_actors)
        finally:
            brain.close()
