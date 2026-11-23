"""Sleep-tick fault report (SLEEP-FAULT-1123): a _sleep_tick step that raises is COUNTED per
site, remembered, and said on stderr -- never swallowed (P3 shape 6) -- and still never escapes.

RED on the base commit: no `_sleep_faults` attribute exists, so the first assertion
(`b._sleep_faults` read) raises AttributeError in every site test and the control.
"""

import pytest

SITES = ("grow", "drives", "episode_replay", "attractor", "value_replay")
MSG = "planted sleep fault"


def _boom(*a, **k):
    raise RuntimeError(MSG)


def _brain():
    from snn_data_lake.engine.brain import make_brain

    return make_brain(seed=0, persist=False)


def _plant(b, site):
    """Plant a raise at the call the site makes; return a skip reason if the object is absent."""
    if site == "grow":
        if b.neuro is None or b.grower is None:
            return "no neurogenesis tier / grower on this brain (stdlib tier)"
        b.grower.tick = _boom
    elif site == "drives":
        if b._drives is None:
            return "no homeostatic drives on this brain"
        b._drives.tick = _boom
    elif site == "episode_replay":
        if b._episode_consolidator is None:
            return "no episode consolidator on this brain (persist=False or tier absent)"
        b._episode_consolidator.replay = _boom
    elif site == "attractor":
        b.attractor.downscale_prune = _boom
    elif site == "value_replay":
        b.buffer.replay = _boom
    else:
        raise AssertionError(site)
    return None


@pytest.mark.parametrize("site", SITES)
def test_a_faulted_sleep_site_is_counted_named_and_printed_never_raised(site, capsys):
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        b = _brain()
        reason = _plant(b, site)
        if reason:
            pytest.skip(f"site {site!r}: {reason}")
        capsys.readouterr()
        st = b._sleep_tick()  # must not raise
        err = capsys.readouterr().err
        assert b._sleep_faults[site] == 1, b._sleep_faults
        assert all(v == 0 for k, v in b._sleep_faults.items() if k != site), b._sleep_faults
        assert site in b._sleep_fault_last and MSG in b._sleep_fault_last
        assert "RuntimeError" in b._sleep_fault_last
        assert site in err and MSG in err, err
        assert err.count("sleep tick fault") == 1
        assert st["sleep_faults"] == 1 and MSG in st["sleep_fault_last"]
        assert b.state()["sleep_faults"] == 1


def test_an_unplanted_sleep_tick_reports_no_fault(capsys):
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        b = _brain()
        capsys.readouterr()
        b._sleep_tick()
        err = capsys.readouterr().err
        assert all(v == 0 for v in b._sleep_faults.values()), b._sleep_faults
        assert tuple(b._sleep_faults) == SITES
        assert b._sleep_fault_last is None
        assert "sleep tick fault" not in err
        st = b.state()
        assert st["sleep_faults"] == 0 and st["sleep_fault_last"] is None


def test_an_exception_whose_str_raises_is_still_counted_and_never_escapes(capsys):
    from snn_data_lake.substrate.home import throwaway_home

    class _BadStr(Exception):
        def __str__(self):
            raise RuntimeError("str is broken")

    def bad(*a, **k):
        raise _BadStr()

    with throwaway_home():
        b = _brain()
        b.buffer.replay = bad
        capsys.readouterr()
        b._sleep_tick()  # must not raise
        err = capsys.readouterr().err
        assert b._sleep_faults["value_replay"] == 1, b._sleep_faults
        assert "value_replay" in b._sleep_fault_last
        assert "<unprintable>" in b._sleep_fault_last
        assert err.count("sleep tick fault") == 1, err
