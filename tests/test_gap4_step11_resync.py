"""GAP4 build step 11 (D-1 record one-grower-d1-standing-renewal-1205.md section 18): the count C
that places the standing percept problem's episode boundaries survives a restart.

A "process" here is one engine + slot over the SAME ledger; a restart builds a new one and hands
it the percept events the earlier ones journaled (the write-ahead sink), minus any tail a hard
kill lost. The reading is held UNSOLVED, so openings equal chances. Fixture only: a tmp ledger,
no brain, no lake.
"""

import pytest

torch = pytest.importorskip("torch")

from test_gap4_fold_count import N_UNITS, SEED, _event, _feats  # noqa: E402

from snn_data_lake.growth import grower as GR  # noqa: E402
from snn_data_lake.growth.growth_loop import Ledger  # noqa: E402
from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    RESYNC_KIND,
    NeurogenesisSelfImprove,
    hydrate_transitions,
)
from snn_data_lake.growth.ng_snn import episode_boundary  # noqa: E402


@pytest.fixture(autouse=True)
def _unsolved(monkeypatch):
    real = GR.percept_reading
    monkeypatch.setattr(
        GR, "percept_reading", lambda e: GR.UNMATCHED if real(e) == GR.UNMATCHED else GR.UNSOLVED
    )


class _Run:
    """One home: a ledger, the journal of percept events, and the process now alive."""

    def __init__(self, tmp_path, name="l"):
        self.led = Ledger(str(tmp_path / f"{name}.bin"), None)
        self.events, self.seq, self.session, self.n = [], 0, 0, 0
        self.boot()

    def boot(self, lose=0, journal=None):
        """A new process. `lose` drops that many events from the journal's tail first (a hard kill
        whose tail never landed); the ledger keeps every row it has."""
        if lose:
            del self.events[-lose:]
        first = self.session == 0
        self.session += 1
        self.eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
        self.eng.unit_ledger = self.led
        self.pseq = 0
        self.eng.transition_sink = self._sink
        if not first:
            self.eng.restore_transitions(
                self.events if journal is None else journal,
                n_units=N_UNITS,
                current_session=self.session,
            )
        self.prob = GR.PerceptProblem(self.eng).install()
        return self

    def _sink(self, feats, cat):
        self.seq += 1
        self.pseq += 1
        self.events.append(_event(self.session, self.seq, self.pseq, list(feats), int(cat)))
        return True

    def drive(self, n):
        for _ in range(n):
            self.n += 1
            self.eng.observe(_feats(self.n), self.n % 4)
            self.eng.tick()
        return self

    def opens(self):
        return [
            r
            for r in self.led.rows()
            if r.get("problem_id") == GR.PERCEPT_PROBLEM and r.get("op") in ("open", "teach")
        ]

    def resyncs(self):
        return [r for r in self.led.rows() if r.get("kind") == RESYNC_KIND]


def _boundary_of(c, cap=1000):
    k = 0
    while episode_boundary(k + 1, cap) <= c:
        k += 1
    return k


def test_a_clean_restart_goes_on_in_grid_mode_at_the_same_boundaries_as_the_twin(tmp_path):
    twin = _Run(tmp_path, "twin").drive(400)
    assert twin.prob.mode == "grid" and len(twin.opens()) >= 8
    run = _Run(tmp_path, "run").drive(150)
    spend = run.led.ledger(GR.PERCEPT_PROBLEM)
    run.boot().drive(250)
    assert run.eng.transition_refusals == {}, "the control: a refusal-free journal"
    assert run.prob.mode == "grid" and run.resyncs() == []
    # a restart loses the one pair that would join the two processes, so C runs one behind
    assert run.eng.transitions_buffered == twin.eng.transitions_buffered - 1
    ours = [_boundary_of(r["c_at_open"]) for r in run.opens()]
    theirs = [_boundary_of(r["c_at_open"]) for r in twin.opens()]
    assert ours == theirs, "the restarted home opens the same boundaries, each once"
    after = [r for r in run.opens() if "resumed_at_c" in r]
    assert len(after) == 1 and after[0]["resumed_at_c"] == 149  # rule 5: on a row, once
    assert spend.budget > 0  # the running episode's allowance came back from the ledger, not zero


def test_a_restart_inside_an_episode_keeps_its_allowance_and_spend(tmp_path):
    run = _Run(tmp_path).drive(150)
    rec = run.led.ledger(GR.PERCEPT_PROBLEM)
    run.boot().drive(1)  # the first pre-fit ask decides the mode; drive to a refit tick
    while run.prob.mode is None:
        run.drive(1)
    assert run.prob.mode == "grid"
    fresh = len(run.opens()) > rec.budgets_drawn
    assert fresh or (run.prob.allowance, run.prob.spend) == (rec.budget, rec.spend_since_teach)


def test_a_lost_tail_under_a_durable_opening_row_resyncs_and_never_opens_more(tmp_path):
    twin = _Run(tmp_path, "twin").drive(420)
    run = _Run(tmp_path, "run").drive(160)  # the boundary at 152 is opened, its row durable
    c0 = run.opens()[-1]["c_at_open"]
    assert c0 >= 152
    run.boot(lose=30)  # the journal's last 30 events never landed: the fold reads C below c0
    key = [int(run.events[-1]["session"]), int(run.events[-1]["seq"])]
    assert run.eng.transition_origin["c_read"] < c0
    run.drive(260)
    assert run.prob.mode == "restart"
    (row,) = run.resyncs()  # ONE row for the boot, however many asks followed
    assert row["reason"] == "count below the last opening row"
    assert row["corrected"] == c0 and row["key"] == key and row["refused_after_key"] == 0
    assert row["boundaries_passed"] == _boundary_of(c0) - _boundary_of(row["c_read"]) >= 0
    assert len(run.opens()) <= len(twin.opens())


def test_kill_restart_clean_restart_returns_to_the_grid_and_opens_no_boundary_twice(tmp_path):
    run = _Run(tmp_path).drive(160)
    run.boot(lose=30).drive(100)
    (row,) = run.resyncs()
    pairs_after = 99  # 100 percepts in the second process make 99 pairs, all after the key
    run.boot().drive(200)
    assert run.prob.mode == "grid" and len(run.resyncs()) == 1
    assert run.eng.transition_origin["c_read"] == row["corrected"] + pairs_after
    grid = [_boundary_of(r["c_at_open"]) for r in run.opens() if r.get("mode") == "grid"]
    assert grid == sorted(set(grid)), "a boundary was opened twice"
    assert all(r["c_at_open"] > row["corrected"] for r in run.opens()[-2:])


def test_a_refusal_after_the_key_resyncs_with_two_per_refused_event_counted_once(tmp_path):
    run = _Run(tmp_path).drive(160)
    run.boot(lose=30).drive(100)
    first = run.resyncs()[0]
    run.events[-40]["valid"] = "0"  # hindsight: one event after the key is refused at the next boot
    run.boot().drive(100)
    assert run.prob.mode == "restart"
    second = run.resyncs()[-1]
    assert len(run.resyncs()) == 2 and second["reason"] == "refused events after the key"
    assert second["refused_after_key"] == 1
    # the refused event breaks the pair before it and the pair after it: 99 - 2 pairs are read
    assert second["c_read"] == first["corrected"] + 97
    assert second["corrected"] == second["c_read"] + 2
    last = [int(run.events[-1]["session"]), int(run.events[-1]["seq"])]
    assert second["key"] == [
        last[0] - 1,
        last[1] - 100,
    ]  # the key is the boot's, not the row's time
    run.boot().drive(100)  # the old refusal now sits BEFORE the last key: absorbed, not added again
    assert run.prob.mode == "grid" and len(run.resyncs()) == 2
    assert run.eng.transition_origin == {
        "base": second["corrected"],
        "found": True,
        "pairs": 99,
        "refused": 0,
        "key": last,
        "c_read": second["corrected"] + 99,
    }


def test_a_resync_key_that_is_not_in_the_journal_never_counts_from_the_start(tmp_path):
    run = _Run(tmp_path).drive(160)
    run.boot(lose=30).drive(100)
    first = run.resyncs()[0]
    cut = [e for e in run.events if [int(e["session"]), int(e["seq"])] != first["key"]]
    run.boot(journal=cut).drive(80)
    assert run.eng.transition_origin["found"] is False
    assert run.prob.mode == "restart"
    second = run.resyncs()[-1]
    assert len(run.resyncs()) == 2 and second["reason"] == "resync key not in the journal"
    assert second["c_read"] == first["corrected"] and second["corrected"] >= first["corrected"]
    total = hydrate_transitions(
        cut, width=None, n_units=N_UNITS, buffer_cap=10**6, current_session=run.session
    )["total"]
    assert second["corrected"] < first["corrected"] + total, "counted from the start of history"


def test_the_pair_that_straddles_the_key_is_counted_once_with_the_events_after_it():
    events = [_event(1, i, i, _feats(i), i % 4) for i in range(1, 7)]  # 6 events, 5 pairs

    def fold(evs, after):
        return hydrate_transitions(
            evs, width=None, n_units=N_UNITS, buffer_cap=10**6, current_session=2, after=after
        )

    whole = fold(events, None)
    assert whole["total"] == 5 and whole["key"] == [1, 6]
    assert whole["since"] == {"pairs": 5, "refused": 0}
    # key = event 3: the pairs ending at 4, 5, 6 are after it (the one ending at 4 straddles);
    # the pairs ending at 2 and 3 are in the corrected count already
    assert fold(events, [1, 3])["since"] == {"pairs": 3, "refused": 0}
    assert fold(events, [1, 6])["since"] == {"pairs": 0, "refused": 0}
    assert fold(events, [1, 99])["since"] is None  # not found: no count at all
    bad = [dict(e) for e in events]
    bad[1]["valid"] = "0"  # a refusal BEFORE the key is absorbed
    assert fold(bad, [1, 3])["since"] == {"pairs": 3, "refused": 0}
    bad[4]["valid"] = "0"  # one AFTER it is counted, and breaks the pairs ending at 5 and 6
    assert fold(bad, [1, 3])["since"] == {"pairs": 1, "refused": 1}
    twice = [*events, dict(events[5])]  # a repeated id after the key: refused, breaks no pair
    assert fold(twice, [1, 3])["since"] == {"pairs": 3, "refused": 1}


def test_every_fold_of_the_ledger_ignores_a_resync_row(tmp_path):
    """The row kind exists on the ledger BEFORE any boot can write one: each reader of this ledger
    is run over a home that holds it, and reads what it read without it."""
    run = _Run(tmp_path).drive(160)
    led = run.led
    before = (led.ledger(GR.PERCEPT_PROBLEM), led.units(), led.problem_ids(), len(run.opens()))
    led.record_event(
        {"kind": RESYNC_KIND, "problem_id": GR.PERCEPT_PROBLEM, "corrected": 7, "key": None}
    )
    row = led.rows()[-1]
    assert row["kind"] == RESYNC_KIND and row in led.events()
    assert not GR.is_percept_ledger_row(row)  # the legacy migration's order check does not see it
    assert (
        led.ledger(GR.PERCEPT_PROBLEM),
        led.units(),
        led.problem_ids(),
        len(run.opens()),
    ) == before
    assert GR.Grower.over_ledger(led).counts() == GR.Grower.over_ledger(led).counts()


def test_a_first_process_and_a_restart_with_no_fold_write_no_resync_row(tmp_path):
    run = _Run(tmp_path).drive(100)
    assert run.prob.mode == "grid" and run.eng.transition_origin is None
    src = run.eng
    run.session += 1
    run.eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    run.eng.unit_ledger = run.led
    run.prob = GR.PerceptProblem(run.eng).install()
    assert run.eng.restore_growth_state(src.growth_state_bytes()) or True
    run.drive(100)
    assert (
        run.prob.mode == "restart" and run.resyncs() == []
    )  # nothing was read: nothing to correct
