"""G9LIVE live-home tests (DESIGN-G9-LIVE-HOME.md section 6): the shared fixture and RED 5.

A TEMP directory X is DECLARED the live home through the guard's own input
(`substrate.home._default_live_home` is monkeypatched to return X), `NORD_HOME` is pinned to X
OUTSIDE monkeypatch (restored in teardown), and the guard is disarmed PER CALL by `unarmed()`.
The real `~/.snn_data_lake` is only STAMPED (session fixture in conftest.py), cheaply.
Later G9LIVE steps extend this file; this step lands the fixture and RED 5 only.
"""

import contextlib
import os
import socket

import pytest

from snn_data_lake.growth import growth_loop
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.substrate import home
from snn_data_lake.substrate.home import (
    LiveHomeRefused,
    assert_not_live_home,
    require_isolated_home,
)

GUARD_VARS = ("PYTEST_CURRENT_TEST", "SNDL_LIVE_HOME_GUARD")
VALUES = BudgetValues(52, None)


@pytest.fixture(scope="module", autouse=True)
def _stamp_the_real_home_first(real_home_stamp):
    """Force the session stamp (tests/conftest.py) to be taken before any test here runs."""
    return real_home_stamp


@contextlib.contextmanager
def unarmed():
    """Disarm the guard for one call: pop both arming variables, restore both in finally."""
    saved = {k: os.environ.pop(k) for k in GUARD_VARS if k in os.environ}
    try:
        yield
    finally:
        os.environ.update(saved)


@pytest.fixture
def live_x(tmp_path, monkeypatch):
    """X, a temp dir declared the live home; NORD_HOME pinned to X outside monkeypatch."""
    x = tmp_path / "declared_live_home"
    x.mkdir()
    monkeypatch.setattr(home, "_default_live_home", lambda: str(x))
    prev = os.environ.get("NORD_HOME")
    os.environ["NORD_HOME"] = str(x)
    try:
        assert home._guard_armed()
        with pytest.raises(LiveHomeRefused, match="equal"):
            assert_not_live_home(str(x))
        with unarmed():
            assert not home._guard_armed()
        yield str(x)
    finally:
        if prev is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = prev


def _lake(x):
    return os.path.join(x, "brain_lake.bin")


def test_the_fixture_declares_the_temp_home_live(live_x):
    """Fixture precondition pin (green on base by design): X is live to the guard, armed and
    disarmed, and NORD_HOME is X."""
    assert os.environ["NORD_HOME"] == live_x
    with unarmed(), pytest.raises(LiveHomeRefused, match="equal"):
        assert_not_live_home(live_x)
    with pytest.raises(LiveHomeRefused):
        home.home()


def test_an_instrument_is_still_refused_on_the_live_home_after_the_opening(live_x):
    """RED 5, GREEN on base by design (regression pin; its red is the mutation companion below).
    Disarmed, a path-naming Ledger on the declared-live home is refused through _refuse_path,
    and nothing is created."""
    with unarmed(), pytest.raises(LiveHomeRefused):
        Ledger(_lake(live_x), VALUES)
    assert not os.path.exists(_lake(live_x))


def test_require_isolated_home_and_the_decoy_check_stay_green(live_x):
    """Same file as RED 5, green on base by design: require_isolated_home() on X as NORD_HOME
    keeps raising, and growth_loop.main() (its own decoy live-home self-check) still passes."""
    with pytest.raises(LiveHomeRefused):
        require_isolated_home()
    growth_loop.main()


def test_mutating_the_bound_guard_lets_the_ledger_write_to_the_live_home(live_x, monkeypatch):
    """RED 5 MUTATION COMPANION (green on base: it proves the pin can fail). Patching
    growth.growth_loop.assert_not_live_home, the binding _refuse_path really calls, to a no-op
    that RETURNS the path makes the construction succeed and the write happen (X is a temp dir)."""
    lake = _lake(live_x)
    with monkeypatch.context() as m:
        m.setattr(growth_loop, "assert_not_live_home", lambda path, live_home=None: path)
        with unarmed():
            ledger = Ledger(lake, VALUES)
            ledger.record_event({"kind": "sleep_bout", "bout": 1})
            assert [r["kind"] for r in GoalStore(lake).events()] == ["sleep_bout"]
    with unarmed(), pytest.raises(LiveHomeRefused):  # the patch is undone: refused again
        Ledger(lake, VALUES)


def test_patching_the_wrong_binding_leaves_the_refusal_in_place(live_x, monkeypatch):
    """WRONG-BINDING CONTROL (green on base): patching substrate.home.assert_not_live_home
    leaves growth_loop's own imported binding untouched, so the Ledger is still refused."""
    with monkeypatch.context() as m:
        m.setattr(home, "assert_not_live_home", lambda path, live_home=None: path)
        with unarmed(), pytest.raises(LiveHomeRefused):
            Ledger(_lake(live_x), VALUES)
    assert not os.path.exists(_lake(live_x))


BORN = {"kind": "unit", "origin": "born", "unit_id": 7, "problem_id": "p"}


@contextlib.contextmanager
def _live_brain():
    """A persist Brain built on the declared-live home INSIDE unarmed() (its owner store is
    folded in the unarmed region); closed on exit. Each test builds its own: no test depends on
    another having run."""
    import gc

    from snn_data_lake.engine.brain import make_brain

    with unarmed():
        brain = make_brain(seed=0, persist=True)
    try:
        yield brain
    finally:
        brain.close()
        del brain
        gc.collect()


def test_birth_records_fold_on_a_declared_live_home(live_x, monkeypatch):
    """RED 1. RED on base: with the guard armed, Brain._g9_birth_records() raises LiveHomeRefused
    at its own require_isolated_home(). Green: the planted born unit row (written through an
    unarmed GoalStore AFTER boot, so it reaches the owner store by catch_up) comes back from the
    owner store. CONTROL: a fresh GoalStore over a cleared BinLog cache returns the same row."""
    with _live_brain() as brain:
        assert brain._r2_fault is None
        with unarmed():
            GoalStore(_lake(live_x)).append_event(dict(BORN))
        assert home._guard_armed()
        assert brain._g9_birth_records() == {7: BORN}
        monkeypatch.setattr(home, "_LOG_CACHE", {})
        with unarmed():
            fresh = GoalStore(_lake(live_x)).events()
        assert [r for r in fresh if r.get("kind") == "unit"] == [BORN]


def test_birth_records_read_the_owner_store_not_a_fresh_fold(live_x, monkeypatch):
    """RED on base (LiveHomeRefused at the guard). CONTROL for RED 1: a call builds no GoalStore
    (the per-call fold is gone): the owner store built at boot is the only source."""
    with _live_brain() as brain:
        built = []
        real_init = GoalStore.__init__

        def spy(self, *a, **k):
            built.append(a)
            return real_init(self, *a, **k)

        monkeypatch.setattr(GoalStore, "__init__", spy)
        assert brain._g9_birth_records() == {}
        assert built == []


def test_a_non_persist_brain_has_no_owner_store_and_refuses_by_name(live_x):
    """RED on base (LiveHomeRefused at the guard instead of the named refusal). A non-persist
    Brain never runs _r2_boot: no store, and _g9_birth_records refuses with PosedRefused."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.posed_problem import PosedRefused

    with unarmed():
        brain = make_brain(seed=0, persist=False)
    try:
        assert getattr(brain, "_g9_store", None) is None
        with pytest.raises(PosedRefused, match="owner goal store is absent"):
            brain._g9_birth_records()
    finally:
        brain.close()


def test_a_failed_owner_store_fold_fails_boot_by_name(live_x, monkeypatch):
    """RED on base (no store is built, so the boot stays open). The owner store's first fold
    failing closes R2 with the named G9_OWNER_STORE_BOOT error and leaves no store."""
    real_init = GoalStore.__init__

    def boom(self, path=None, owner=False):
        if owner:
            raise OSError("disk gone")
        real_init(self, path, owner)

    monkeypatch.setattr(GoalStore, "__init__", boom)
    with _live_brain() as brain:
        assert brain._r2_fault is not None
        assert "G9_OWNER_STORE_BOOT" in brain._r2_fault["cause"]
        assert "disk gone" in brain._r2_fault["cause"]
        assert brain._g9_store is None


def _daemon_listening():
    """True when something accepts a connection on the daemon's telemetry port (default 8137)."""
    port = int(os.environ.get("NORD_TELEMETRY_PORT", "8137"))
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def test_the_real_home_was_not_written_by_these_tests(real_home_stamp):
    """KEEP LAST IN THE FILE. Green on base by design. Size plus mtime_ns already change on any
    append, so no tail hash is kept. An unchanged real home shows the session wrote nothing. A
    CHANGE FAILS, unless the brain daemon is positively detected (something accepts a connection
    on its telemetry port, 8137 by default, the repository's own daemon signal): then it SKIPS
    naming that cause. A failure can also be a daemon the port probe missed: rerun with the
    daemon stopped, or with NORD_TELEMETRY_PORT set to its port."""
    changed = real_home_stamp()
    if not changed:
        return
    if _daemon_listening():
        pytest.skip(f"the real home changed while a daemon holds its telemetry port: {changed[:3]}")
    pytest.fail(
        f"the real home changed during the session and no daemon was detected: {changed[:3]}. "
        "A daemon on another port also causes this; stop it (or set NORD_TELEMETRY_PORT) and rerun."
    )
