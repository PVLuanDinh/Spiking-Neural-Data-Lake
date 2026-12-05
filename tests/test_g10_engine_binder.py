"""G10 engine binder: real sealed sittings (three processes) on copies of a throwaway brain home."""

from pathlib import Path

import pytest

from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import g10_engine_binder as gb
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp

SEED = 9900  # the exposed fixture seed the engine driver's own tests use; not a claimed seed
HOOK = "snn_data_lake.instruments.g10_engine_binder:apply_nothing"
VALUES = {"readout.learning_rate": 0.1}


@pytest.fixture
def root():
    from snn_data_lake.substrate import home as H

    with H.throwaway_home() as d:
        yield Path(d)


def _engine(root, **kw):
    kw = {
        "bind": lambda *a: None,
        "B": 400,
        "G": 100,
        "teach_ticks": 1,
        "wake_ticks": 3,
        "sleep_ticks": 3,
        "fresh_process": False,
        "settings": dict(VALUES),
        "apply_settings": HOOK,
        **kw,
    }
    return eg.carried_lake_engine(root / "arm", SEED, "CARRIED", **kw)


def _cap(pid):
    return 2 * tp.STABLE * len(tp.PROBLEMS[pid].items(SEED, "teach"))


def test_keep_and_cost_sit_sealed_exams_on_fresh_copies_and_leave_the_arm_unchanged(root):
    store = root / "scores"
    with _engine(root) as e:
        b = gb.EngineBinder(
            e, store, "LOOP:t", lambda g: ["ii.twin"], lambda g: ["ii.xor"], _cap("ii.xor")
        )
        after = dict(VALUES, **{"readout.learning_rate": 0.2})
        kept = b.keep(VALUES, after, 0)
        home = eg.home_digest(e.home(0))
        cost = b.cost(VALUES, 0)
        assert eg.home_digest(e.home(0)) == home  # sittings never touch the arm's home
        assert not list(e.root.glob(".exam-*"))  # every copy was discarded
    assert kept is False  # the fixture hook applies nothing: equal sides, and a tie is not kept
    roles = [(r["role"], r["problem"]) for r in b.sittings]
    assert roles == [("keep-before", "ii.twin"), ("keep-after", "ii.twin"), ("exam", "ii.xor")]
    assert b.sittings[0]["presentations"] == b.sittings[1]["presentations"]  # the same state twice
    assert 0 < cost <= _cap("ii.xor")
    assert all(r["examinee_children"] == 0 and r["taught"] > 0 for r in b.sittings)
    rows = se.read_scores(store)
    assert len(rows) == 6 and not se.void_sittings(rows)


def test_red_refusals(root):
    with _engine(root) as e:
        with pytest.raises(se.Unsealed, match="disjoint"):
            gb.EngineBinder(e, e.root / "scores", "t", None, None, 1)
        b = gb.EngineBinder(e, root / "scores", "t", lambda g: ["ii.twin"], None, 1)
        with pytest.raises(gb.BinderRefused, match="asked after"):
            b._ready(1, VALUES)
        b._ids("keep", 0)
        with pytest.raises(gb.BinderRefused, match="already used"):
            b._ids("keep", 1)
        with pytest.raises(gb.BinderRefused, match="not a setting"):
            gb.apply_nothing(None, {"growth.k_max": 3})
    with pytest.raises(gb.BinderRefused, match="settings hook"):
        with _engine(root, settings=None, apply_settings=None) as e:
            gb.EngineBinder(e, root / "scores", "t", None, None, 1)


def test_run_arm_drives_two_generations_through_the_engine_binder(root, monkeypatch):
    from snn_data_lake.infra import brain_native_selfbuild as sb
    from snn_data_lake.instruments import g10_arms as ga

    name = "readout.learning_rate"
    monkeypatch.setitem(sb._SETTINGS, name, ga.FIXTURE_RANGES[name])
    ids = sorted(tp.PROBLEMS)
    assert len(ids) >= 4
    cap = max(_cap(p) for p in ids[:4])
    initial = {name: 0.1, "selfbuild.select_lr": 0.02, "selfbuild.step_size": 0.05}
    with _engine(root, settings=dict(initial)) as e:
        b = gb.EngineBinder(
            e, root / "scores", "LOOP:t", lambda g: [ids[g]], lambda g: [ids[2 + g]], cap
        )
        rows = ga.run_arm("LOOP", 2, b, str(root / "settings.bin"), initial, 2.0, 7)
    assert [r["generation"] for r in rows] == [0, 1] and all(r["id"] for r in rows)
    assert all(
        r["kept"] is False and r["values"] == initial for r in rows
    )  # the hook applies nothing
    assert len(e.receipts) == 2  # one engine generation per arm generation
    assert [r["role"] for r in b.sittings] == ["keep-before", "keep-after", "exam"] * 2
