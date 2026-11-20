"""G9LIVE live-home tests (DESIGN-G9-LIVE-HOME.md section 6): the shared fixture and RED 5.

A TEMP directory X is DECLARED the live home through the guard's own input
(`substrate.home._default_live_home` is monkeypatched to return X), `NORD_HOME` is pinned to X
OUTSIDE monkeypatch (restored in teardown), and the guard is disarmed PER CALL by `unarmed()`.
The real `~/.snn_data_lake` is only STAMPED (session fixture in conftest.py), cheaply.
Later G9LIVE steps extend this file; this step lands the fixture and RED 5 only.
"""

import contextlib
import os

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


def test_the_real_home_was_not_written_by_these_tests(real_home_stamp):
    """KEEP LAST IN THE FILE. Green on base by design. An unchanged real home (size, mtime, tail
    hash of each .bin) shows these tests wrote nothing. A change is SKIPPED, never failed and
    never passed: it cannot be attributed, and a running daemon appends to the real lake."""
    changed = real_home_stamp()
    if changed:
        pytest.skip(
            "the real home changed during the session (a running daemon or another process is "
            f"the expected cause; this check cannot attribute writes): {changed[:3]}"
        )
