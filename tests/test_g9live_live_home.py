"""G9LIVE live-home tests (DESIGN-G9-LIVE-HOME.md section 6): the shared fixture and RED 5.

A TEMP directory X is DECLARED the live home through the guard's own input
(`substrate.home._default_live_home` is monkeypatched to return X), `NORD_HOME` is pinned to X
OUTSIDE monkeypatch (restored in teardown), and the guard is disarmed PER CALL by `unarmed()`.
The real `~/.snn_data_lake` is only STAMPED (session fixture in conftest.py), cheaply.
Later G9LIVE steps extend this file; this step lands the fixture and RED 5 only.
"""

import os
import socket

import pytest
from g9live_support import _journal_rows, _lake, _live_brain, unarmed

from snn_data_lake.growth import growth_loop
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.substrate import home
from snn_data_lake.substrate.home import (
    LiveHomeRefused,
    assert_not_live_home,
    require_isolated_home,
)

VALUES = BudgetValues(52, None)


@pytest.fixture(scope="module", autouse=True)
def _stamp_the_real_home_first(real_home_stamp):
    """Force the session stamp (tests/conftest.py) to be taken before any test here runs."""
    return real_home_stamp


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


# ---- STEP 5: Ledger._over_owner_store and the reconcile opening (RED 5b, RED 2) ----------

LEDGER_PUBLIC_NAMES = set(
    "events units ledger problem_ids baseline open_problem record_spend record_run "
    "record_attempt set_state new_teaching known_unit record_units unsettled next_batch_id "
    # next_unit_id: added deliberately by 9416996a (lake-unique unit ids), pin dated 2026-12-05
    "next_unit_id "
    # rows: added by PR 23's one-grower T2 (4fb27341, restart fold reads birth order), pin dated
    # 2026-12-05 with the file owner's written leave (steps 6-8 thread)
    "rows "
    # budget_for: added by merge 4f0852be7 (PR 50 fold 3, posed trial fork, grower half), pin
    # dated 2026-12-10 with A+B leave and the owner's yes (G3 land-fixes thread)
    "budget_for "
    # composite_groups, composite, open_composite: added by PR 23's G3 composite budget (53e49181b),
    # composed into H' at merge 62142fbb8 without this pin moving; pin dated 2026-12-15 on the
    # landing batch (hprime-local), the file owner's leave still owed
    "composite_groups composite open_composite "
    # problem_batches (7f0728039), flat_first and mark_flat_first_gen (aa5d66666): PR 102 (G3), each
    # with a caller outside Ledger; pin dated 2026-12-23 on landing batch 4
    "problem_batches flat_first mark_flat_first_gen "
    # flat_rule, mark_flat_shared: amendment (p), 2026-12-24 (instruments/shared_home.py)
    "flat_rule mark_flat_shared "
    # mark_flat_mixed, mixed_terms, rule_for: amendment (r), 2027-01-02 (instruments/shared_home.py,
    # growth/grower.py); mark_flat_memory of amendment (q) went with it
    "mark_flat_mixed mixed_terms rule_for "
    # failed_exams, run_ended, shared_draw_used_up: PR 185 (amendment (p)), three reads, each
    # with a caller outside Ledger; pin dated 2026-12-24 on landing batch 10
    "failed_exams run_ended shared_draw_used_up "
    "birth_records first_sign record_event record_sleep_save".split()
)


def _plant(live_x, rows):
    """Plant rows on the declared-live lake through an unarmed plain GoalStore (legal)."""
    with unarmed():
        store = GoalStore(_lake(live_x))
        for row in rows:
            store.append_event(dict(row))


def test_ledger_public_surface_is_unchanged_and_refuses_a_non_owner_store(tmp_path):
    """RED 5b. RED on base for the refusal half (no _over_owner_store); the names half is green
    on base by design and fails if step 5 adds a public name to Ledger."""
    assert {n for n in vars(Ledger) if not n.startswith("_")} == LEDGER_PUBLIC_NAMES
    plain = GoalStore(str(tmp_path / "plain.bin"))
    with pytest.raises(ValueError, match=r"takes an owner-mode GoalStore \(GoalStore\(path, owner"):
        Ledger._over_owner_store(plain, VALUES)
    owner = GoalStore(str(tmp_path / "owner.bin"), owner=True)
    view = Ledger._over_owner_store(owner, VALUES)
    assert view._store is owner and view.values is VALUES


def test_reconcile_folds_on_a_declared_live_home(live_x, tmp_path):
    """RED 2. RED on base: with the guard armed Brain._g9_reconcile(["fx"]) raises LiveHomeRefused
    at its require_isolated_home(). Green: it completes through Ledger._over_owner_store and
    appends nothing (lake bytes unchanged). The rows are a real open/unit/spend journal."""
    with _live_brain() as brain:
        _plant(live_x, _journal_rows(tmp_path, spend=True))
        size = os.path.getsize(_lake(live_x))
        assert home._guard_armed()
        brain._g9_reconcile(["fx"])
        assert os.path.getsize(_lake(live_x)) == size


def test_reconcile_still_refuses_an_unsettled_batch_by_name(live_x, tmp_path):
    """RED 2 CONTROL. RED on base (LiveHomeRefused first). A planted birth WITHOUT its spend row
    still raises the reconciler's named LedgerError, and nothing is appended."""
    from snn_data_lake.growth.growth_loop import LedgerError

    with _live_brain() as brain:
        _plant(live_x, _journal_rows(tmp_path, spend=False))
        size = os.path.getsize(_lake(live_x))
        with pytest.raises(LedgerError, match="unsettled batch 0"):
            brain._g9_reconcile(["fx"])
        assert os.path.getsize(_lake(live_x)) == size


def test_a_non_persist_brain_refuses_reconcile_by_name(live_x):
    """RED on base (LiveHomeRefused). No owner store, so a non-empty reconcile refuses by name;
    the empty population still returns (green on base: nothing to reconcile)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.posed_problem import PosedRefused

    with unarmed():
        brain = make_brain(seed=0, persist=False)
    try:
        brain._g9_reconcile([])
        with pytest.raises(PosedRefused, match="owner goal store is absent"):
            brain._g9_reconcile(["fx"])
    finally:
        brain.close()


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
