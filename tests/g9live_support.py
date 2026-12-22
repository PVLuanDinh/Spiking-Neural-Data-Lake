"""Shared helpers for the G9LIVE tests (not a test module; the `live_x` fixture is in conftest.py).

A TEMP directory X is DECLARED the live home; these helpers build a persist Brain on it inside
`unarmed()` and real ledger rows on an ISOLATED scratch lake that is neither inside nor a parent
of X (the guard refuses both).
"""

import contextlib
import os

from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

GUARD_VARS = ("PYTEST_CURRENT_TEST", "SNDL_LIVE_HOME_GUARD")


#: main's default-deny (7618fd387, 2026-12-11): an unarmed process reaches the live home only with
#: the launcher's opt-in. These tests stand in for the live daemon on the DECLARED live home X, so
#: the unarmed region carries the opt-in too (tests/ is outside the launcher-setter grep, R5).
LIVE_HOME_OK = "SNDL_LIVE_HOME_OK"


@contextlib.contextmanager
def unarmed():
    """Disarm the guard for one call: pop both arming variables and set the live daemon's opt-in,
    restore all three in finally (compose of the G3 landing onto main, 2026-12-14)."""
    saved = {k: os.environ.pop(k) for k in GUARD_VARS if k in os.environ}
    ok = os.environ.get(LIVE_HOME_OK)
    os.environ[LIVE_HOME_OK] = "1"
    try:
        yield
    finally:
        if ok is None:
            os.environ.pop(LIVE_HOME_OK, None)
        else:
            os.environ[LIVE_HOME_OK] = ok
        os.environ.update(saved)


class NeverEqualStr(str):
    """A str subclass that never equals anything (not even a same-text str) but hashes as plain
    text: as a dict key beside "kind" it survives a snapshot as a SECOND key that json.dumps
    writes under the same text (a duplicate "kind" key, last one wins on decode)."""

    __hash__ = str.__hash__

    def __eq__(self, other):
        return False


def _lake(x):
    """The brain lake path inside the declared-live home X."""
    return os.path.join(x, "brain_lake.bin")


@contextlib.contextmanager
def _live_brain(seed=0):
    """A persist Brain built on the declared-live home INSIDE unarmed() (its owner store is
    folded in the unarmed region); closed on exit. Each test builds its own: no test depends on
    another having run. `seed` 9900 is the canonical-adapter seed block's."""
    import gc

    from snn_data_lake.engine.brain import make_brain

    with unarmed():
        brain = make_brain(seed=seed, persist=True)
    try:
        yield brain
    finally:
        brain.close()
        del brain
        gc.collect()


def _journal_rows(tmp_path, *, spend):
    """Real problem/unit(/spend) rows, built by a Ledger on an ISOLATED scratch lake (a SIBLING
    directory of the declared-live home: the guard refuses a path that contains or sits inside
    it), read back."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.growth.learning_progress import GoalStore

    scratch_dir = tmp_path / "scratch_isolated"
    scratch_dir.mkdir()
    scratch = scratch_dir / "lake.bin"
    ledger = Ledger(scratch, BudgetValues(52, None))
    ledger.open_problem("fx", 4)
    units = [GrownUnit(0, (0.0,) * 52, 1.0, 12, 1, (0.0,))]
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9900,
    )
    labels, _ = admission(
        units, "fx", 0, resolve_problem=lambda _: True, known_unit=lambda _: False
    )
    ledger.record_units(units, labels, "fx", 0)
    if spend:
        ledger.record_spend("fx", 1, 0)
    return GoalStore(str(scratch)).events()
