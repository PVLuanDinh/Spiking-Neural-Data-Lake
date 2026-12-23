"""FCC E6 phase 1 (gap-analysis 2.3 item 6): save-on-solve is unwired -- the red and its control.

P4d (docs/POLICIES.md, lines 580-582): "After a solve, sleep prunes and saves the new neurons and
the problem's data". Ledger.record_sleep_save (growth/growth_loop.py:354-356) exists but has no
production caller: GrowthLoop._attempt (growth_loop.py:572-578) marks a problem SOLVED and stops.
The RED test below drives a solved problem through the REAL loop path (grow, admit, journal,
attempt, fold -- the fixture shape of tests/test_growth_loop.py) and asserts the sleep_save row is
in the lake, read back from disk after the writer's cached BinLog instance is dropped (P4b's
honesty guard, docs/POLICIES.md lines 433-436: "'it persists' is a claim about a NEW process").
It fails on the base because nothing in the loop calls record_sleep_save -- the right reason, not
a harness defect (the third test proves the readback is not deaf). The CONTROL drives an UNSOLVED
problem (the budget pause) through the same path and asserts NO save row: an UNSOLVED problem
stays OPEN (P4d, docs/POLICIES.md lines 577-579) and owes sleep nothing; it passes on the base,
where nothing writes one anywhere. Every lake is pytest's tmp_path and NORD_HOME points into the
same throwaway directory; the live lake is never touched (the Ledger refuses it by construction,
growth_loop.py:106-121).
"""

import pytest

from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
from snn_data_lake.growth.growth_loop import GrowthLoop as _GrowthLoop
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
# FIXTURE site/centre/density/seed (tests/test_growth_loop.py's G7 fixture values)
ADMISSION = make_admission(
    site=(0.5 / 14, 1.5 / 4),
    centre_um=(0.0, 0.0),
    density_per_mm2=DENSITY_FIXTURE_PER_MM2,
    seed=9000,
)


@pytest.fixture(autouse=True)
def throwaway_home(tmp_path, monkeypatch):
    """Point NORD_HOME into the throwaway dir so no resolution can reach the live lake."""
    home = tmp_path / "throwaway_home"
    home.mkdir()
    monkeypatch.setenv("NORD_HOME", str(home))
    return home


class ScriptedLearner:
    """CAPACITY fixture: solves once >= `solve_after_units` units are admitted (None: never)."""

    MAX_ATTEMPTS = 200  # bounded: a loop that lost its exit is an assertion, not a hang

    def __init__(self, solve_after_units):
        self.solve_after_units = solve_after_units
        self.units = []
        self.segment = ()
        self.attempts = 0

    def diagnose(self):
        """The diagnosis that licenses growth on every cycle of the fixture."""
        return "CAPACITY"

    def admit(self, units, labels=None, ticket=None):
        """The conforming adapter append: grown_code.admit_rows consumes the ticket."""
        self.segment = admit_rows(self.segment, units, labels, ticket)
        self.units.extend(units)

    def attempt(self, epochs):
        """One attempt: solved iff enough units were admitted (the scripted predicate)."""
        self.attempts += 1
        assert self.attempts <= self.MAX_ATTEMPTS, "unbounded attempts: the cap was lost"
        return self.solve_after_units is not None and len(self.units) >= self.solve_after_units


def _source(batch):
    """A unit source with fresh ids, one inhibitory unit per batch (the G7 fixture shape)."""
    counter = iter(range(10**6))

    def draw(n):
        return [
            GrownUnit(
                next(counter),
                (0.0,) * 4,
                1.0,
                12,
                1 if i < max(1, batch - 1) else -1,
                (0.0,),
            )
            for i in range(n)
        ]

    return draw


def _loop(tmp_path, learner):
    """The real loop path over a throwaway lake: the fixture admission, the real Ledger."""
    lake = tmp_path / "lake.bin"
    loop = _GrowthLoop(
        learner,
        "xor",
        Ledger(lake, VALUES),
        _source(9),
        9,
        admission=ADMISSION,
        resolve_problem=lambda p: True,
    )
    return loop, lake


def _fresh_view(lake):
    """A from-disk restart view: the BinLog cache is dropped first (learning_progress.py:486-489),
    so the read cannot be the writer's shared live instance -- P4b's new-process shape."""
    from snn_data_lake.substrate import home

    home._LOG_CACHE.clear()
    return Ledger(lake, VALUES)


def test_a_solved_problem_leaves_one_sleep_save_row_in_the_lake(tmp_path):
    """RED on base: a real solved run must durably save (P4d); no caller exists yet."""
    loop, lake = _loop(tmp_path, ScriptedLearner(solve_after_units=18))
    rec = loop.run()
    assert rec.state == "SOLVED" and not rec.open and rec.attempts == 2
    born = sorted(r["unit_id"] for r in loop.ledger.units() if r["problem_id"] == "xor")
    assert len(born) == 18  # the solve grew neurons: there is something to save
    saved = [r for r in _fresh_view(lake).events() if r["kind"] == "sleep_save"]
    assert len(saved) == 1, (
        "P4d save-on-solve: a solved problem left no durable sleep_save row "
        "(record_sleep_save has no production caller)"
    )
    row = saved[0]
    assert row["problem_id"] == "xor"
    assert sorted(row["unit_ids"]) == born
    # pass-through fold: a restart still rebuilds the identical solved record beside the row
    assert _fresh_view(lake).ledger("xor") == rec


def test_an_unsolved_problem_saves_nothing(tmp_path):
    """CONTROL (passes on base): the budget pause stays OPEN and owes sleep no save row."""
    loop, lake = _loop(tmp_path, ScriptedLearner(solve_after_units=None))
    rec = loop.run()
    assert rec.state == "UNSOLVED" and rec.open and rec.spend_units == 45
    kinds = [r["kind"] for r in _fresh_view(lake).events()]
    assert "sleep_save" not in kinds


def test_the_readback_detects_a_sleep_save_row(tmp_path):
    """Harness positive control: the detector hears a row the public API wrote."""
    lake = tmp_path / "lake.bin"
    ledger = Ledger(lake, VALUES)
    ledger.open_problem("xor", n_codes=4)
    ledger.record_sleep_save({"problem_id": "xor", "unit_ids": [0, 1]})
    rows = [r for r in _fresh_view(lake).events() if r["kind"] == "sleep_save"]
    assert rows == [{"kind": "sleep_save", "problem_id": "xor", "unit_ids": [0, 1]}]
