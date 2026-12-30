"""Sleep-tick fault report (SLEEP-FAULT-1123): a sleep-path step that raises is COUNTED per
site, remembered, and said on stderr -- never swallowed (P3 shape 6) -- and still never escapes.

RED on the base commit: no `_sleep_faults` attribute exists, so the first assertion
(`b._sleep_faults` read) raises AttributeError in every site test and the control.
"""

import pytest

SITES = ("grow", "drives", "episode_replay", "attractor", "value_replay")
ENTER_SITES = (
    "enter_reason",
    "enter_lifelong",
    "enter_critic",
    "enter_klog_open",
    "enter_schema",
    "enter_rose",
    "enter_lake_consolidate",
    "enter_skills",
    "enter_grid_rebind",
    "enter_state_save",
    "enter_lm",
)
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
        assert tuple(b._sleep_faults) == SITES + ENTER_SITES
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


# ---- part 2: the eleven sites of Brain._enter_sleep ----------------------------------------------
# A fresh brain has _nights == 0, so nights % 4 == 0 and nights % 8 == 0: with persist=True the
# klog / schema / lake blocks all run on one direct call to b._enter_sleep().


class _FakeKlog:
    """KnowledgeLog stand-in: four real-shaped triples, no durable write."""

    def replay(self):
        return [{"triple": ["a", "r", str(i)], "src": "x"} for i in range(4)]

    def append(self, rec):
        return False


class _RaisingCtor:
    def __init__(self, *a, **k):
        raise RuntimeError(MSG)


class _FakeInducer:
    def __init__(self, *a, **k):
        pass

    def consolidate(self, triples, budget=32):
        return {"derived": [], "kept": 0, "confidence_gate_ran": True}


def _persist_brain():
    from snn_data_lake.engine.brain import make_brain

    return make_brain(seed=0, persist=True)


def _plant_enter(b, site, monkeypatch):
    """Plant a raise at the call the block makes; return a skip reason when the object is absent."""
    from snn_data_lake.substrate import home

    if not b._persist:
        return "brain is not persisting"
    if site == "enter_reason":
        b._reason.replay_consolidate = _boom
    elif site == "enter_lifelong":
        b._metacog.learn_gate = _boom
    elif site == "enter_critic":
        if b._critic is None:
            return "no criticality regulator on this brain"
        b._critic.run = _boom
    elif site == "enter_klog_open":
        monkeypatch.setattr(home, "KnowledgeLog", _RaisingCtor)
    elif site in ("enter_schema", "enter_rose"):
        from snn_data_lake.reasoning import schema_induction

        b._nights = 4  # %4 == 0 (klog + schema run), %8 != 0 (lake block does not)
        monkeypatch.setattr(home, "KnowledgeLog", _FakeKlog)
        if site == "enter_schema":
            monkeypatch.setattr(schema_induction, "SchemaInducer", _RaisingCtor)
        else:
            monkeypatch.setattr(schema_induction, "SchemaInducer", _FakeInducer)

            class _Rose:
                nightly_refit = staticmethod(_boom)

            b._rose_serve = lambda: _Rose()
    elif site == "enter_lake_consolidate":
        from snn_data_lake.sleep import lake_consolidation

        monkeypatch.setattr(lake_consolidation, "LakeConsolidation", _RaisingCtor)
    elif site == "enter_skills":

        class _Skills:
            night = staticmethod(_boom)

        b._skills = _Skills()
    elif site == "enter_grid_rebind":  # a held set, so the night block calls the rebind
        from snn_data_lake.readout.grid_answer import HeldSet

        b._grid_held = HeldSet()
        b.rebind_grid_held = _boom
    elif site == "enter_state_save":
        real = home.save_state

        def picky(name, *a, **k):
            if name == "reasoning_curriculum.json":
                raise RuntimeError(MSG)
            return real(name, *a, **k)

        monkeypatch.setattr(home, "save_state", picky)
    elif site == "enter_lm":

        class _Lm:
            save = staticmethod(_boom)

        b._acq_lm = _Lm()
    else:
        raise AssertionError(site)
    return None


@pytest.mark.parametrize("site", ENTER_SITES)
def test_a_faulted_enter_sleep_site_is_counted_named_and_never_raised(site, capsys, monkeypatch):
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        b = _persist_brain()
        reason = _plant_enter(b, site, monkeypatch)
        if reason:
            pytest.skip(f"site {site!r}: {reason}")
        capsys.readouterr()
        b._enter_sleep()  # must not raise
        err = capsys.readouterr().err
        assert b._sleep_faults[site] == 1, b._sleep_faults
        assert all(v == 0 for k, v in b._sleep_faults.items() if k != site), b._sleep_faults
        assert site in b._sleep_fault_last and MSG in b._sleep_fault_last
        assert site in err and MSG in err, err
        assert err.count("sleep tick fault") == 1
        assert b.state()["sleep_faults"] == 1
        if site == "enter_skills":
            assert b._skills_state is None  # the old fallback assignment is kept


def test_a_missing_skills_dependency_stays_silent_and_keeps_the_fallback(capsys):
    from snn_data_lake.substrate.home import throwaway_home

    def no_numpy(*a, **k):
        raise ModuleNotFoundError("No module named 'numpy'", name="numpy")

    class _Skills:
        night = staticmethod(no_numpy)

    with throwaway_home():
        b = _persist_brain()
        if not b._persist:
            pytest.skip("brain is not persisting")
        b._skills = _Skills()
        capsys.readouterr()
        b._enter_sleep()
        err = capsys.readouterr().err
        assert b._sleep_faults["enter_skills"] == 0, b._sleep_faults
        assert b._skills_state is None
        assert "sleep tick fault" not in err


def test_an_in_tree_import_defect_in_the_skills_block_is_reported(capsys):
    from snn_data_lake.substrate.home import throwaway_home

    def bad_import(*a, **k):
        raise ImportError("cannot import name 'X'")

    class _Skills:
        night = staticmethod(bad_import)

    with throwaway_home():
        b = _persist_brain()
        if not b._persist:
            pytest.skip("brain is not persisting")
        b._skills = _Skills()
        capsys.readouterr()
        b._enter_sleep()
        err = capsys.readouterr().err
        assert b._sleep_faults["enter_skills"] == 1, b._sleep_faults
        assert b._skills_state is None
        assert err.count("sleep tick fault") == 1 and "enter_skills" in err


def test_an_unplanted_enter_sleep_reports_no_enter_fault(capsys):
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        b = _persist_brain()
        capsys.readouterr()
        b._enter_sleep()
        err = capsys.readouterr().err
        assert {k: b._sleep_faults[k] for k in ENTER_SITES} == dict.fromkeys(ENTER_SITES, 0), (
            b._sleep_faults,
            b._sleep_fault_last,
        )
        assert "sleep tick fault" not in err
