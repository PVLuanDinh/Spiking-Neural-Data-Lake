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
