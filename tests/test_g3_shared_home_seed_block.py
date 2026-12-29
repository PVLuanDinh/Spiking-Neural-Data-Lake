"""The shared brain on a named seed block (g3-growth-seed-block-PROPOSAL-1228.md, 5). Throwaway
homes and the block's test-only seed 832000, which no plan may claim; no measurement."""

import pytest
from test_g3_shared_home import ONE, SEED, TWO, small  # noqa: F401
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import TRIAL_KIND
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.substrate import home

BLOCK_SEED = 832000


@pytest.fixture
def homes(small):  # noqa: F811
    """`gc.make` in one throwaway home, and every brain it made closed at the end."""
    made = []

    def make(seed):
        made.append(gc.make(seed))
        return made[-1]

    with home.throwaway_home():
        try:
            yield make
        finally:
            if made and not getattr(made[-1], "_r2_draft_closed", False):
                made[-1].close()


def _starts(brain, pid):
    return sh._rows(brain.grower.ledger, pid, sh.START_KIND)


def _passes_at(monkeypatch, units):
    """Every exam is taken for real; its verdict is "pass" once `units` units are spent."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real = Adapter.exam

    def exam(self):
        asked = real(self)
        spent = self._engine_binding["owner"].grower.ledger.ledger(self.problem.id).spend_units
        return {**asked, "wrong": [] if spent >= units else [["a text", "GREET", "GOAL"]]}

    monkeypatch.setattr(Adapter, "exam", exam)


def test_two_problems_on_the_block_go_on_after_a_restart(homes, monkeypatch):
    brain = homes(BLOCK_SEED)
    sh.mark(brain.grower.ledger)
    _passes_at(monkeypatch, 9)
    rec = sh.teach(brain, ONE, BLOCK_SEED, block=gl.GROWTH_BLOCK)
    assert (rec.state, rec.spend_units) == ("SOLVED", 9)
    with monkeypatch.context() as m:  # TWO stops at its first save after nine units, unsolved
        _passes_at(m, 99)

        def stop(brain):
            if brain.grower.ledger.ledger(TWO).spend_units:
                raise KeyboardInterrupt

        m.setattr(sh, "_save", stop)
        with pytest.raises(KeyboardInterrupt):
            sh.teach(brain, TWO, BLOCK_SEED, block=gl.GROWTH_BLOCK)
    _close_for_restart(brain)
    brain = homes(BLOCK_SEED)
    rows = len(list(brain.grower.ledger.events()))
    with pytest.raises(LedgerError, match="SHARED_BLOCK"):
        sh.teach(brain, TWO, BLOCK_SEED)
    assert len(list(brain.grower.ledger.events())) == rows
    rec = sh.teach(brain, TWO, BLOCK_SEED, block=gl.GROWTH_BLOCK)
    assert (rec.state, rec.spend_units) == ("SOLVED", 9)
    assert sh.outcome(brain, TWO)["restarts"] == ["stopped"]
    assert [r["block"] for r in _starts(brain, TWO)] == [[832000, 880000]] * 2


@pytest.mark.parametrize(
    "seed, block, error",
    [
        (BLOCK_SEED, None, ValueError),  # a block is used by name only
        (BLOCK_SEED + 1, gl.GROWTH_BLOCK, ValueError),  # not on the spacing
        (SEED, gl.GROWTH_BLOCK, ValueError),
        (672000, gl.G9_BLOCK, LedgerError),  # another test family's
        (BLOCK_SEED, (832000, 832064), LedgerError),
    ],
)
def test_a_wrong_seed_or_block_is_refused_before_anything_is_written(homes, seed, block, error):
    brain = homes(SEED)
    sh.mark(brain.grower.ledger)
    before = [list(brain.grower.ledger.events()), list(brain.grower.ledger.rows())]
    with pytest.raises(error):
        sh.teach(brain, ONE, seed, block=block)
    assert [list(brain.grower.ledger.events()), list(brain.grower.ledger.rows())] == before


@pytest.mark.parametrize("setting", ["saved", "words"])
def test_a_block_with_another_new_setting_is_refused_before_anything_is_written(homes, setting):
    brain = homes(BLOCK_SEED)
    sh.mark(brain.grower.ledger)
    before = list(brain.grower.ledger.rows())
    with pytest.raises(LedgerError, match="SHARED_SETTING"):
        sh.teach(brain, ONE, BLOCK_SEED, block=gl.GROWTH_BLOCK, **{setting: True})
    assert list(brain.grower.ledger.rows()) == before


def test_without_a_block_the_start_row_is_as_it_was(homes, monkeypatch):
    brain = homes(SEED)
    sh.mark(brain.grower.ledger)
    _passes_at(monkeypatch, 9)
    sh.teach(brain, ONE, SEED)
    assert "block" not in _starts(brain, ONE)[0]
    assert "allowed_block" not in sh._start_factory(brain, ONE, SEED)[1]


def test_a_run_past_the_seeds_own_numbers_is_void_and_no_crash(homes, monkeypatch):
    """Reviewers E and F: `SeedBlockSpent` is no answer of the brain. Here a seed has 1 number"""
    brain = homes(BLOCK_SEED)
    sh.mark(brain.grower.ledger)
    monkeypatch.setattr(gl, "G9_SPACING", 1)
    _passes_at(monkeypatch, 99)
    rec = sh.teach(brain, ONE, BLOCK_SEED, block=gl.GROWTH_BLOCK)
    assert (rec.state, rec.spend_units) == ("UNSOLVED", 9)
    rows = len(list(brain.grower.ledger.rows()))
    assert sh.outcome(brain, ONE)["result"] == sh.BLOCK_VOID
    assert not sh._rows(brain.grower.ledger, ONE, sh.FAULT_KIND)
    sh.teach(brain, ONE, BLOCK_SEED, block=gl.GROWTH_BLOCK)
    assert len(list(brain.grower.ledger.rows())) == rows  # it stays ended
    lost = {"kind": TRIAL_KIND, "problem_id": ONE, "unit_ids": [1], "reason": "unfinished trial"}
    brain.grower.ledger.record_event(lost)  # a batch lost to a stop as well: still void
    assert sh.outcome(brain, ONE)["result"] == sh.BLOCK_VOID


def test_a_seed_of_the_block_and_the_offered_sets_work_together(homes, monkeypatch):
    """G10's exam uses both: the set is tried first, and the start row names both settings."""
    from test_g10_set_steps import _smaller

    from snn_data_lake.growth import set_steps as ss
    from snn_data_lake.readout import posed_problem as pp

    _smaller(monkeypatch)
    old, new = "gs.t3.q4.2", "gs.q.q3.1"  # the old one's units fire on every text of the new one
    both = {"exam": "exam.v2", "pick_sets": pp.PICK_SETS, "block": gl.GROWTH_BLOCK}
    brain = homes(BLOCK_SEED)
    sh.mark(brain.grower.ledger)
    with monkeypatch.context() as m:
        _passes_at(m, 9)
        assert sh.teach(brain, old, BLOCK_SEED, block=gl.GROWTH_BLOCK).state == "SOLVED"
    sh.offer_sets(brain)
    _passes_at(monkeypatch, 9)  # no set passes, so nine units grow
    rec = sh.teach(brain, new, BLOCK_SEED, **both)
    assert (rec.state, rec.spend_units) == ("SOLVED", 9)
    (row,) = _starts(brain, new)
    assert (row["block"], row["pick_sets"]) == ([832000, 880000], pp.PICK_SETS)
    assert [list(r["sets"]) for r in ss._rows(brain.grower.ledger, new, ss.TRY_KIND)][:1] == [[old]]
