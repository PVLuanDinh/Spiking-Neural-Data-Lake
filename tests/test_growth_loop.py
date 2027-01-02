"""specs/022 T111 (G3) P3: the grow-attempt loop, the budget pause, the ledger and the unit journal.

Pre-registration: specs/022-unified-brain-arc/evidence/g3-growth-loop.md 2.4 (every no-growth path
is finite and persisted), 2.6 (the loop, the attempt cap, whole-batch admission, the budget
mechanism, the retry rule, one stop rule, the ledger on GoalStore's _T_GOAL rows, the IMMORTAL unit
journal, the solve event), 2.9 C8/C13/C18 and 2.12a (an explicit isolated lake path; the live lake
refused). The learner here is a scripted fixture adapter (its diagnosis and attempt outcomes are set
by the test), because the taught learner's port lands after R2's P1; the loop's own mechanics are
what these tests pin. Every lake is pytest's tmp_path.
"""

import contextlib

import pytest

from snn_data_lake.gates.unit_label_gate import UnitLabelRefused
from snn_data_lake.growth import growth_loop
from snn_data_lake.growth.grown_code import GrownUnit, admit_rows, apply_unit_row
from snn_data_lake.growth.growth_loop import (
    BudgetValues,
    Ledger,
    LedgerError,
    make_admission,
    retention_ok,
)
from snn_data_lake.growth.growth_loop import (
    GrowthLoop as _GrowthLoop,
)
from snn_data_lake.growth.growth_stop import GrowthStop
from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
# FIXTURE site/centre/density (G7's test values; G4's Part B supplies the measured density)
ADMISSION = make_admission(
    site=(0.5 / 14, 1.5 / 4),
    centre_um=(0.0, 0.0),
    density_per_mm2=DENSITY_ASSUMED_PER_MM2,
    seed=9000,
)


def GrowthLoop(*args, **kw):
    """The loop with the fixture admission and a resolve-anything resolver; omitting them is a
    TypeError (a test below pins that no ungated loop can be built)."""
    kw.setdefault("admission", ADMISSION)
    kw.setdefault("resolve_problem", lambda p: True)
    return _GrowthLoop(*args, **kw)


class ScriptedLearner:
    """Fixture adapter: `diagnoses` is consumed per diagnose() call (the last value repeats); the
    problem solves on the attempt after `solve_after_units` admitted units (None = never).

    BOUNDED (lead 2026-10-04): more than MAX_ATTEMPTS attempts fail the test with an assertion in
    milliseconds, so a loop that lost its attempt cap is a reachable RED, never a hang until a
    runner timeout."""

    MAX_ATTEMPTS = 200  # above the 52 single-neuron attempts the longest legitimate test makes

    def __init__(self, diagnoses, solve_after_units=None):
        self.diagnoses = list(diagnoses)
        self.solve_after_units = solve_after_units
        self.units = []
        self.segment = ()
        self.attempts = 0

    def diagnose(self):
        return self.diagnoses.pop(0) if len(self.diagnoses) > 1 else self.diagnoses[0]

    def admit(self, units, labels=None, ticket=None):
        # a conforming adapter: the one append is grown_code.admit_rows, which consumes the ticket
        self.segment = admit_rows(self.segment, units, labels, ticket)
        self.units.extend(units)

    def attempt(self, epochs):
        self.attempts += 1
        assert self.attempts <= self.MAX_ATTEMPTS, "unbounded attempts: the loop lost its cap"
        return self.solve_after_units is not None and len(self.units) >= self.solve_after_units


def _source(batch):
    counter = iter(range(10**6))

    def draw(n):
        return [
            GrownUnit(
                next(counter), (0.0,) * 4, 1.0, 12, 1 if i < max(1, batch - 1) else -1, (0.0,)
            )
            for i in range(n)
        ]

    return draw


def _born(ledger, units, problem, batch):
    """Journal `units` with their real G7 labels (the fixture labeler)."""
    labels, _ticket = ADMISSION(
        units, problem, batch, resolve_problem=lambda p: True, known_unit=lambda u: False
    )
    ledger.record_units(units, labels, problem, batch)


def _loop(tmp_path, learner, batch=9, gated=True, problem="xor", **kw):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    return GrowthLoop(learner, problem, ledger, _source(batch), batch, gated=gated, **kw), ledger


# ---- the live lake is refused; the path is explicit (2.12a)


def test_ledger_refuses_a_missing_path():
    with pytest.raises(LedgerError):
        Ledger(None, VALUES)


def test_ledger_refuses_the_live_lake(tmp_path, monkeypatch):
    # through THE shared guard (R1, lead ruling 16), never a row-local check. The "live" home is a
    # DECOY dir: a regression here must never open the owner's real lake (live-lake freeze)
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.home import LiveHomeRefused

    live = tmp_path / "live"
    live.mkdir()
    monkeypatch.setattr(home, "_default_live_home", lambda: str(live))
    with pytest.raises(LiveHomeRefused):
        Ledger(live / "brain_lake.bin", VALUES)
    assert not (live / "brain_lake.bin").exists()  # refused before anything was created


def test_ledger_refuses_a_symlink_alias_of_the_live_lake(tmp_path, monkeypatch):
    # Codex cp5 #1: an isolated directory's lake.bin that points at the live lake file must be
    # refused; the live home is a decoy dir (never the real one), the alias a real symlink (no
    # skip: a platform without symlinks errors loudly instead of reading green)
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.home import LiveHomeRefused

    live = tmp_path / "live"
    live.mkdir()
    (live / "brain_lake.bin").write_bytes(b"")
    iso = tmp_path / "iso"
    iso.mkdir()
    (iso / "lake.bin").symlink_to(live / "brain_lake.bin")
    monkeypatch.setattr(home, "_default_live_home", lambda: str(live))
    with pytest.raises(LiveHomeRefused):
        Ledger(iso / "lake.bin", VALUES)
    Ledger(iso / "fresh.bin", VALUES)  # control: a fresh file in the same isolated dir is admitted


def test_ledger_refuses_a_dangling_symlink_to_the_live_lake(tmp_path, monkeypatch):
    # Codex panel BLOCKER: a lake.bin symlink whose target does not exist yet (the live lake file)
    # has exists() False, so the file check was skipped and BinLog would CREATE the live lake
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.home import LiveHomeRefused

    live = tmp_path / "live"
    live.mkdir()
    iso = tmp_path / "iso"
    iso.mkdir()
    (iso / "lake.bin").symlink_to(live / "brain_lake.bin")  # dangling: the target is absent
    monkeypatch.setattr(home, "_default_live_home", lambda: str(live))
    with pytest.raises(LiveHomeRefused):
        Ledger(iso / "lake.bin", VALUES)
    assert not (live / "brain_lake.bin").exists()  # and nothing was created through the link


# ---- the loop's terminal states
# ---------------------------------------------------------------------


def test_capacity_problem_grows_until_solved_and_emits_one_solve(tmp_path):
    seen = []
    loop, ledger = _loop(tmp_path, ScriptedLearner(["CAPACITY"], solve_after_units=18))
    loop.solved_sink = seen.append
    rec = loop.run()
    assert rec.state == "SOLVED" and rec.spend_units == 18 and rec.attempts == 2
    assert [r.problem_id for r in seen] == ["xor"]


@pytest.mark.parametrize("scoped", (False, True))  # True: with G3 O4's scope stamp on both rows
def test_a_linked_units_birth_row_names_its_um_per_step_source(tmp_path, monkeypatch, scoped):
    from snn_data_lake.growth import growth_loop
    from snn_data_lake.growth.grown_cascade import Link

    tag = "assumed: a citation"
    seen = []
    monkeypatch.setattr(growth_loop, "check_wiring", lambda *a: seen.append(a[-2:]))
    record = {"source": "part_b", "frame": "tangential", "um_per_step": 10.0}
    learner = ScriptedLearner(["CAPACITY"], solve_after_units=2)
    if scoped:
        learner.birth_extra = lambda units: {u.unit_id: {"scope": ["c1d"]} for u in units}
    loop, ledger = _loop(
        tmp_path,
        learner,
        batch=2,
        wiring_record=record | {"um_per_step_source": tag},
    )
    link = Link(0, 1, 0.8, 5, 50.0, 10.0)
    plain = GrownUnit(0, (0.0,) * 4, 1.0, 12, 1, (0.0,))
    linked = GrownUnit(1, (0.0,) * 4, 1.0, 12, 1, (0.0,), pre=(link,), depth=1, chain=7)
    loop.source = lambda n: [plain, linked]
    assert loop.run().state == "SOLVED"
    rows = {r["unit_id"]: r for r in ledger.units()}
    assert rows[1]["um_per_step_source"] == tag and "um_per_step_source" not in rows[0]
    assert [rows[i].get("scope") for i in (0, 1)] == [["c1d"] if scoped else None] * 2
    assert seen == [(10.0, tag)]


def test_unsolvable_problem_pauses_at_the_budget_and_stays_open(tmp_path):
    # C8 (Codex b1 G3 #12): pause when the next WHOLE batch would exceed the budget, spend <= budget
    loop, _ = _loop(tmp_path, ScriptedLearner(["CAPACITY"]), batch=9)
    rec = loop.run()
    assert rec.state == "UNSOLVED" and rec.open
    assert rec.spend_units == 45 and rec.spend_units <= rec.budget
    (tmp_path / "s").mkdir()
    single, _ = _loop(tmp_path / "s", ScriptedLearner(["CAPACITY"]), batch=1)
    assert single.run().spend_units == 52


def test_literal_loop_with_the_diagnosis_disabled_still_pauses(tmp_path):
    # C8(a): the trigger misfires (DATA ignored) and the pause must still hold
    loop, _ = _loop(tmp_path, ScriptedLearner(["DATA"]), gated=False, diagnosis=False)
    rec = loop.run()
    assert rec.state == "UNSOLVED" and rec.spend_units == 45


def test_data_diagnosis_grows_nothing_and_keeps_the_problem_open(tmp_path):
    learner = ScriptedLearner(["DATA"])
    loop, _ = _loop(tmp_path, learner)
    rec = loop.run()
    assert rec.state == "CONTRADICTORY" and rec.open and rec.spend_units == 0
    assert learner.attempts == 0


def test_literal_loop_also_refuses_to_grow_on_data(tmp_path):
    learner = ScriptedLearner(["DATA"])
    loop, _ = _loop(tmp_path, learner, gated=False)
    rec = loop.run()
    assert rec.state == "CONTRADICTORY" and rec.spend_units == 0 and learner.attempts == 0


def test_separable_problem_that_never_solves_hits_the_attempt_cap(tmp_path):
    learner = ScriptedLearner(["SEPARABLE"])
    loop, _ = _loop(tmp_path, learner)
    rec = loop.run()
    assert rec.state == "LEARNING_RULE_DEFICIT" and rec.spend_units == 0
    assert learner.attempts == 3 and rec.open


def test_unresolved_problem_hits_the_attempt_cap(tmp_path):
    loop, _ = _loop(tmp_path, ScriptedLearner(["UNRESOLVED"]))
    rec = loop.run()
    assert rec.state == "UNRESOLVED" and rec.spend_units == 0 and rec.attempts == 3


def test_separable_task_solves_without_growth_in_the_gated_loop(tmp_path):
    loop, _ = _loop(tmp_path, ScriptedLearner(["SEPARABLE"], solve_after_units=0))
    rec = loop.run()
    assert rec.state == "SOLVED" and rec.spend_units == 0 and rec.attempts == 1


def test_literal_loop_grows_before_every_attempt(tmp_path):
    learner = ScriptedLearner(["SEPARABLE"], solve_after_units=0)
    loop, _ = _loop(tmp_path, learner, gated=False)
    rec = loop.run()
    assert rec.state == "SOLVED" and rec.spend_units == 9


# ---- the budget mechanism and the retry rule
# ---------------------------------------------------------


def test_budget_baseline_counts_only_positive_spend_solves(tmp_path):
    # D-G2-10's ledger unit check: solved spends {10, 20, 30} plus one zero-spend solve -> beta x 20
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    for i, spend in enumerate([10, 20, 30, 0]):
        pid = f"p{i}"
        ledger.open_problem(pid, n_codes=4)
        if spend:
            ledger.record_spend(pid, spend, evals=spend * 32)
        ledger.record_attempt(pid, solved=True)
    rec = ledger.open_problem("next", n_codes=4)
    assert rec.budget == 1.5 * 20 and rec.baseline_at_open == 20


def test_first_problem_budget_is_the_first_value(tmp_path):
    rec = Ledger(tmp_path / "lake.bin", VALUES).open_problem("xor", n_codes=4)
    assert rec.budget == 52 and rec.baseline_at_open is None


def test_open_refuses_a_budget_below_the_distinct_codes(tmp_path):
    with pytest.raises(LedgerError):
        Ledger(tmp_path / "lake.bin", VALUES).open_problem("big", n_codes=53)


def test_new_teaching_draws_a_fresh_budget_at_most_k_times(tmp_path):
    loop, ledger = _loop(tmp_path, ScriptedLearner(["CAPACITY"]))
    assert loop.run().budgets_drawn == 1
    for expected in (2, 3):
        ledger.new_teaching("xor")
        assert loop.run().budgets_drawn == expected
    with pytest.raises(LedgerError):
        ledger.new_teaching("xor")
    rec = loop.run()
    assert rec.state == "UNSOLVED" and rec.spend_units == 3 * 45


def test_retry_after_sleep_draws_no_fresh_budget(tmp_path):
    loop, _ = _loop(tmp_path, ScriptedLearner(["CAPACITY"]))
    first = loop.run()
    again = loop.run()  # a retry with no new teaching: attempts only, no growth
    assert again.spend_units == first.spend_units and again.attempts == first.attempts + 1


def test_a_retry_that_solves_is_reported_solved_with_its_spend_in_the_baseline(tmp_path):
    # Codex cp5 #2: pause at 45/52, then a no-fresh-budget retry solves; the solve must stand
    learner = ScriptedLearner(["CAPACITY"], solve_after_units=None)
    sunk = []
    loop, ledger = _loop(tmp_path, learner, solved_sink=sunk.append)
    assert loop.run().state == "UNSOLVED"
    learner.solve_after_units = 45
    rec = loop.run()
    assert rec.state == "SOLVED" and not rec.open and rec.spend_units == 45
    assert len(sunk) == 1 and ledger.baseline() == 45


def test_a_retry_after_an_unresolved_run_never_grows_on_the_unspent_remainder(tmp_path):
    # Codex cp5 #3: 9 units spent, then UNRESOLVED (remainder 43 of 52); after "sleep" the diagnosis
    # reads CAPACITY, but with no new teaching the retry attempts once and grows nothing (2.6)
    learner = ScriptedLearner(["CAPACITY", "CAPACITY", "UNRESOLVED"])
    loop, ledger = _loop(tmp_path, learner)
    first = loop.run()
    assert first.state == "UNRESOLVED" and first.spend_units == 9
    learner.diagnoses = ["CAPACITY"]
    again = loop.run()
    assert again.spend_units == 9 and again.attempts == first.attempts + 1
    ledger.new_teaching("xor")  # control: new teaching DOES license growth again
    assert loop.run().spend_units > 9


def test_a_source_returning_more_than_the_gated_batch_is_refused_before_any_write(tmp_path):
    # Codex cp5 #4: batch=1 passes the 45/52 gate, a source that returns 9 would cross the budget
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    ledger.open_problem("b", 4)
    ledger.record_spend("b", 45, evals=0)  # b sits at 45/52
    draw = _source(9)
    with pytest.raises(LedgerError):
        GrowthLoop(ScriptedLearner(["CAPACITY"]), "b", ledger, lambda n: draw(9), 1).run()
    assert ledger.ledger("b").spend_units == 45 and not ledger.units()


def test_an_empty_source_ends_the_run_instead_of_looping(tmp_path):
    learner = ScriptedLearner(["CAPACITY"])  # bounded: a lost exit is an assertion, not a hang
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    rec = GrowthLoop(learner, "e", ledger, lambda n: [], 9).run()
    assert rec.state == "UNSOLVED" and rec.open and rec.spend_units == 0


def test_a_non_positive_batch_is_refused(tmp_path):
    for bad in (0, -9):
        with pytest.raises(ValueError):
            GrowthLoop(
                ScriptedLearner(["CAPACITY"]),
                "z",
                Ledger(tmp_path / "l.bin", VALUES),
                _source(9),
                bad,
            )


def test_a_reused_unit_id_is_refused_before_any_birth_row_is_written(tmp_path):
    # Codex cp5 #5 + the 2026-10-04 amendment's red: re-admitting a journaled id is refused
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    units = _source(9)(9)
    _born(ledger, units[:3], "p", 0)
    assert ledger.known_unit(units[0].unit_id) and not ledger.known_unit(10**9)
    n = len(ledger.units())
    with pytest.raises(LedgerError):  # across batches
        _born(ledger, [units[0]], "p", 1)
    with pytest.raises(
        LedgerError
    ):  # within one batch, nothing written even for the fresh first id
        ledger.record_units([units[5], units[5]], [], "p", 1)
    assert len(ledger.units()) == n


def test_a_reconstructed_source_that_restarts_its_ids_stops_the_loop_with_nothing_spent(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    GrowthLoop(ScriptedLearner(["CAPACITY"]), "p", ledger, _source(9), 9).run()  # ids 0..44
    with pytest.raises(
        UnitLabelRefused, match="duplicate across batches"
    ):  # a fresh source counts from 0 again
        GrowthLoop(ScriptedLearner(["CAPACITY"]), "q", ledger, _source(9), 9).run()
    assert ledger.ledger("q").spend_units == 0


def test_candidate_evaluations_are_persisted_beside_the_admissions(tmp_path):
    # Codex cp5 #7: a searching source returns (units, evaluations); a failed search still pays
    draw = _source(9)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    rec = GrowthLoop(ScriptedLearner(["CAPACITY"]), "s", ledger, lambda n: (draw(n), 32), 9).run()
    assert rec.spend_units == 45 and rec.spend_evals == 5 * 32
    rec = GrowthLoop(ScriptedLearner(["CAPACITY"]), "f", ledger, lambda n: ([], 32), 9).run()
    assert rec.spend_units == 0 and rec.spend_evals == 32 and rec.state == "UNSOLVED"


def test_a_learning_rule_deficit_journals_the_separating_witness_and_survives_a_restart(tmp_path):
    # Codex cp5 #9: the terminal row must substantiate that a verified real-reader separator existed
    witness = {"weights": [[1.0, -1.0]], "reads": [0, 1, 1, 0]}

    class Witnessing(ScriptedLearner):
        def evidence(self):
            return witness

    learner = Witnessing(["SEPARABLE"])
    loop, _ = _loop(tmp_path, learner)
    assert loop.run().state == "LEARNING_RULE_DEFICIT"
    rec = Ledger(tmp_path / "lake.bin", VALUES).ledger("xor")  # a fresh process's fold
    assert rec.evidence == witness
    # control: an adapter without evidence() still terminates, with none recorded
    other, _ = _loop(tmp_path, ScriptedLearner(["SEPARABLE"]), problem="plain")
    assert other.run().evidence is None


def test_unit_birth_rows_are_measured_against_the_immortal_class_append_budget(tmp_path):
    # Codex cp5 #6 / 2.6: the unit journal writes weight-bearing rows into IMMORTAL 0x0B. One
    # ordinary 9-unit batch (measured from the lake file itself, not a constant) must sit under
    # the recorded bar; a flood -- the same loop un-batched, 12 batches in one tick -- must trip it.
    import os
    import random

    from snn_data_lake.substrate.lake_engine import FLOOD_FACTOR, AppendBudget

    rng = random.Random(9040)
    ids = iter(range(10**6))

    def batch():
        return [
            GrownUnit(
                next(ids),
                tuple(rng.gauss(0, 1) for _ in range(52)),
                rng.uniform(0.5, 2),
                12,
                1,
                tuple(rng.gauss(0, 1) for _ in range(9)),
            )
            for _ in range(9)
        ]

    lake = tmp_path / "lake.bin"
    ledger = Ledger(lake, VALUES)
    ledger.open_problem("p", 4)
    before = os.path.getsize(lake)
    _born(ledger, batch(), "p", 0)
    ledger.record_spend("p", 9, evals=0)
    one = os.path.getsize(lake) - before
    bud = AppendBudget()  # the recorded baseline (tools/lake_append_baseline.json), 0x0B included
    bar, source = bud.bar(0x0B)
    assert bar is not None and "seeded" in source, (
        "0x0B must be baselined, not 'a budget nobody measured'"
    )
    bud.on_append(0x0B, one)
    assert bud.end_tick() == []  # control: an ordinary batch tick is green
    for b in range(12):
        _born(ledger, batch(), "p", 1 + b)
    flood = os.path.getsize(lake) - before - one
    assert flood > FLOOD_FACTOR * one  # 12 batches in one tick is past the 8x factor
    bud.on_append(0x0B, flood)
    assert any("0x0b" in v.lower() for v in bud.end_tick()), "the flood must trip the budget"


def test_a_wrong_size_batch_still_journals_the_evaluations_its_search_paid(tmp_path):
    # G7 refutation 1: the refusal must not lose the matched-search-budget currency
    draw = _source(9)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    with pytest.raises(LedgerError):
        GrowthLoop(ScriptedLearner(["CAPACITY"]), "w", ledger, lambda n: (draw(4), 40), 9).run()
    assert ledger.ledger("w").spend_evals == 40 and ledger.ledger("w").spend_units == 0


def test_ids_are_refused_not_coerced(tmp_path):
    # G7 refutation 2: 1.5 / True / "7" must not be journaled as 1 / 1 / 7 while the learner
    # holds the original
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    good = GrownUnit(3, (0.0,), 1.0, 12, 1, (0.0,))
    for bad in (1.5, True, "7", -1):
        unit = GrownUnit(bad, (0.0,), 1.0, 12, 1, (0.0,))
        with pytest.raises(LedgerError):
            ledger.record_units([unit], [], "p", 0)
        with pytest.raises(LedgerError):
            ledger.known_unit(bad)
    for bad in (1.5, True, "0", -1):
        with pytest.raises(LedgerError):
            ledger.record_units([good], [], "p", bad)
    for bad in (2.5, True, 0):
        with pytest.raises((ValueError, LedgerError)):
            GrowthLoop(ScriptedLearner(["CAPACITY"]), "z", ledger, _source(9), bad)
    assert ledger.units() == []


def test_run_one_on_a_fresh_problem_grows_and_run_two_under_the_same_budget_does_not(tmp_path):
    # G7 refutation 3: both halves of the retry rule named in one test
    learner = ScriptedLearner(["CAPACITY"])
    loop, ledger = _loop(tmp_path, learner)
    assert loop.run().spend_units == 45  # run 1 GROWS
    assert loop.run().spend_units == 45  # run 2, same budget: attempts only


def test_a_run_that_journals_nothing_does_not_turn_the_next_run_into_a_retry(tmp_path):
    # a wrong-size batch with NO evaluations raises before any write: no run happened
    draw = _source(9)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    with pytest.raises(LedgerError):
        GrowthLoop(ScriptedLearner(["CAPACITY"]), "n", ledger, lambda n: draw(4), 9).run()
    rec = GrowthLoop(ScriptedLearner(["CAPACITY"]), "n", ledger, _source(9), 9).run()
    assert rec.spend_units == 45  # grew: the failed run left no run row


def test_no_ungated_loop_can_be_built(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    with pytest.raises(TypeError):  # no admission, no resolver: nothing to put on a ticket
        _GrowthLoop(ScriptedLearner(["CAPACITY"]), "x", ledger, _source(9), 9)


def test_every_admitted_batch_reaches_the_learner_with_its_ticket_and_labels(tmp_path):
    seen = []

    class Recording(ScriptedLearner):
        def admit(self, units, labels=None, ticket=None):
            seen.append((units, labels, ticket))
            super().admit(units, labels, ticket)

    loop, ledger = _loop(tmp_path, Recording(["CAPACITY"]))
    loop.run()
    assert len(seen) == 5 and all(t is not None and len(lab) == 9 for _u, lab, t in seen)


def test_the_gate_refuses_before_any_birth_row_and_the_refused_search_is_still_paid(tmp_path):
    # a problem the resolver does not know: the gate refuses the batch; nothing is born, the
    # evals are journaled
    draw = _source(9)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    loop = GrowthLoop(
        ScriptedLearner(["CAPACITY"]),
        "ghost",
        ledger,
        lambda n: (draw(n), 32),
        9,
        resolve_problem=lambda p: False,
    )
    with pytest.raises(UnitLabelRefused, match="does not resolve"):
        loop.run()
    assert ledger.units() == [] and ledger.ledger("ghost").spend_evals == 32


def test_the_birth_row_carries_the_label_and_feeds_the_gates_three_readers(tmp_path):
    from snn_data_lake.gates.unit_label_gate import LABEL_FIELDS, classify_restored

    loop, ledger = _loop(tmp_path, ScriptedLearner(["CAPACITY"], solve_after_units=9))
    loop.run()
    births = ledger.birth_records()
    assert len(births) == 9 and all(set(LABEL_FIELDS) <= set(r) for r in births.values())
    assert ledger.first_sign() == {u: r["sign"] for u, r in births.items()}
    assert ledger.known_unit(0) and not ledger.known_unit(10**6)
    # the restore reader: the journal's own rows classify as born; a changed label on a born
    # unit is refused
    rows = [dict(r) for r in births.values()]
    assert set(classify_restored(rows, births)) == {"born"}
    tampered = [
        dict(rows[0], layer="Layer 6" if rows[0]["layer"] != "Layer 6" else "Layer 2")
    ] + rows[1:]
    with pytest.raises(UnitLabelRefused, match="tampered"):
        classify_restored(tampered, births)


def test_a_label_that_is_not_the_units_is_refused_before_any_write(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    units = _source(9)(9)
    labels, _ticket = ADMISSION(
        units, "p", 0, resolve_problem=lambda p: True, known_unit=lambda u: False
    )
    with pytest.raises(growth_loop.LedgerError):  # the batch id on the labels is not this batch's
        ledger.record_units(units, labels, "p", 1)
    flipped = [dict(labels[0], sign=-labels[0]["sign"])] + labels[1:]
    with pytest.raises(growth_loop.LedgerError):  # a unit sign that is not its label's
        ledger.record_units(units, flipped, "p", 0)
    assert ledger.units() == []


def test_a_unit_the_segment_would_refuse_writes_no_birth_row_and_still_pays_its_search(tmp_path):
    # G7 finding 3: grown_code's own refusals (a non-finite weight) must fire BEFORE the immortal
    # birth rows,
    # or known_unit would block the id of a unit the learner never held
    draw = _source(9)

    def bad_source(n):
        units = draw(n)
        units[0] = GrownUnit(units[0].unit_id, (float("nan"),) * 4, 1.0, 12, units[0].sign, (0.0,))
        return units, 32

    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    with pytest.raises(ValueError, match="not finite"):
        GrowthLoop(ScriptedLearner(["CAPACITY"]), "nf", ledger, bad_source, 9).run()
    assert ledger.units() == [] and ledger.ledger("nf").spend_evals == 32


def test_an_adapter_that_ignores_the_ticket_is_caught(tmp_path):
    # G7 finding 2 (AdmissionTicket.consumed): detection after the fact, loud
    class Ignoring(ScriptedLearner):
        def admit(self, units, labels=None, ticket=None):
            self.units.extend(units)  # appends without admit_rows: the ticket stays unspent

    loop, _ = _loop(tmp_path, Ignoring(["CAPACITY"]))
    with pytest.raises(LedgerError, match="without consuming"):
        loop.run()


def test_an_adapter_that_holds_no_ticket_and_ignores_it_is_still_caught(tmp_path):
    # ticket rule D (A+B 2026-12-06): only a learner that HOLDS this exact ticket inside its open
    # trial passes the amendment (e) check unconsumed; saying "not held" changes nothing
    class Pretending(ScriptedLearner):
        def admit(self, units, labels=None, ticket=None):
            self.units.extend(units)

        def holds_ticket(self, ticket):
            return False

    loop, _ = _loop(tmp_path, Pretending(["CAPACITY"]))
    with pytest.raises(LedgerError, match="without consuming"):
        loop.run()


def test_an_adapter_that_consumes_the_ticket_but_smuggles_a_unit_is_caught(tmp_path):
    # G7 finding 4: the ticket is spent (labels gated) but the segment holds a unit nobody labelled
    class Smuggling(ScriptedLearner):
        def admit(self, units, labels=None, ticket=None):
            super().admit(units, labels, ticket)
            uid = 10_000 + len(self.segment)  # a fresh id per batch
            extra = GrownUnit(uid, (0.1,), 1.0, 4, 1, (0.0,))
            self.segment = apply_unit_row(self.segment, {"op": "admit", "unit": extra})

    loop, _ = _loop(tmp_path, Smuggling(["CAPACITY"]))
    with pytest.raises(LedgerError, match="incumbent plus exactly"):
        loop.run()


def test_unsettled_births_stop_growth_until_the_reconciler_lands(tmp_path):
    # Codex panel MAJOR / amendment (d): birth rows with no spend row (a crash between them)
    # must not be replayed as a fresh unspent run (54 born, 45 charged, budget 52)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    ledger.open_problem("u", 4)
    _born(ledger, _source(9)(9), "u", 0)  # nine births, no spend row: the crash window
    assert ledger.unsettled("u") == 9
    learner = ScriptedLearner(["CAPACITY"])
    with pytest.raises(LedgerError, match="unsettled"):
        GrowthLoop(learner, "u", ledger, _source(9), 9).run()
    assert len(ledger.units()) == 9 and learner.units == []  # nothing more was born or admitted
    ledger.record_spend("u", 9, evals=0)  # control: once settled, the loop grows again
    assert ledger.unsettled("u") == 0


def test_a_bad_window_anywhere_in_a_batch_writes_no_birth_row(tmp_path):
    # Codex panel MAJOR: nine units, the ninth with a window that cannot be journaled or
    # evaluated, left eight immortal birth rows, zero spend and zero runs before the ValueError
    for bad in ("bad", float("nan"), 12.5, True, 0, -3):
        draw = _source(9)

        def source(n, bad=bad, draw=draw):
            units = draw(n)
            units[-1] = GrownUnit(units[-1].unit_id, (0.0,) * 4, 1.0, bad, units[-1].sign, (0.0,))
            return units, 32

        ledger = Ledger(tmp_path / f"lake-{abs(hash(str(bad)))}.bin", VALUES)
        with pytest.raises(ValueError, match="window"):
            GrowthLoop(ScriptedLearner(["CAPACITY"]), "w", ledger, source, 9).run()
        assert ledger.units() == [] and ledger.ledger("w").spend_evals == 32, bad


def test_every_birth_row_is_serialised_before_any_is_appended(tmp_path):
    # the second line of defence behind the unit check: an unserialisable field in the LAST row
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    units = _source(9)(9)
    labels, _ticket = ADMISSION(
        units, "p", 0, resolve_problem=lambda p: True, known_unit=lambda u: False
    )
    units[-1] = GrownUnit(units[-1].unit_id, (float("inf"),) * 4, 1.0, 12, units[-1].sign, (0.0,))
    with pytest.raises(ValueError):
        ledger.record_units(units, labels, "p", 0)
    assert ledger.units() == []


def test_the_preflight_runs_against_the_learners_incumbent_segment(tmp_path):
    # Codex panel MAJOR: an id the learner already holds but the journal does not know must be
    # refused BEFORE any birth/spend row, not by admit_rows after them
    learner = ScriptedLearner(["CAPACITY"])
    learner.segment = (
        GrownUnit(0, (0.0,) * 4, 1.0, 12, 1, (0.0,)),
    )  # held by the learner, unjournaled
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    draw = _source(9)
    with pytest.raises(ValueError, match="already admitted"):
        GrowthLoop(learner, "i", ledger, lambda n: (draw(n), 32), 9).run()
    assert ledger.units() == [] and ledger.ledger("i").spend_units == 0
    assert ledger.ledger("i").spend_evals == 32


def test_batch_ids_are_allocated_from_the_journal_not_per_loop_instance(tmp_path):
    # Codex panel MAJOR: batch_id restarted at 0 per loop, merging distinct columns (two I units in
    # one batch label); allocation is monotone over the lake birth rows, across problems/restarts
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    ids = iter(range(10**6))

    def source(n):
        return [
            GrownUnit(next(ids), (0.0,) * 4, 1.0, 12, 1 if i < n - 1 else -1, (0.0,))
            for i in range(n)
        ]

    GrowthLoop(ScriptedLearner(["CAPACITY"], solve_after_units=9), "p", ledger, source, 9).run()
    GrowthLoop(ScriptedLearner(["CAPACITY"], solve_after_units=9), "q", ledger, source, 9).run()
    ledger.new_teaching("p")  # a new teaching episode, a fresh loop instance for the same problem
    GrowthLoop(ScriptedLearner(["CAPACITY"], solve_after_units=18), "p", ledger, source, 9).run()
    by_batch = {}
    for r in ledger.units():
        by_batch.setdefault(r["batch_id"], []).append(r)
    assert len(by_batch) == len(ledger.units()) // 9  # no batch id was reused
    for rows in by_batch.values():  # every batch is one problem with exactly one inhibitory unit
        assert len({r["problem_id"] for r in rows}) == 1 and sum(r["sign"] < 0 for r in rows) == 1


def test_the_batch_seed_never_leaves_the_g3_block(monkeypatch):
    # Codex panel MAJOR: seed + batch_id escaped 9000-9999 (9999 + 1 -> 10000) and a default seed 0
    # + batch 300 landed ON a protected seed
    seen = []

    def spy(*args, **kw):
        seen.append(kw["seed"])
        return real(*args, **kw)

    real = growth_loop.place_labeled
    monkeypatch.setattr(growth_loop, "place_labeled", spy)
    units = _source(9)(9)
    for seed, batch in ((9999, 1), (9999, 0), (9000, 2500), (9300, 7)):
        adm = make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_ASSUMED_PER_MM2,
            seed=seed,
        )
        adm(units, "p", batch, resolve_problem=lambda p: True, known_unit=lambda u: False)
    assert seen == [9000, 9999, 9500, 9307] and all(9000 <= s <= 9999 for s in seen)
    for bad in (0, 300, 6000, 7000, 10000, 8999, True, 9000.0):
        with pytest.raises(ValueError, match="block"):
            make_admission(site=(0.1, 0.4), centre_um=(0.0, 0.0), density_per_mm2=1.0, seed=bad)
    with pytest.raises(TypeError):  # no default seed: a default is how 0 + 300 reached 300
        make_admission(site=(0.1, 0.4), centre_um=(0.0, 0.0), density_per_mm2=1.0)


# ---- one stop rule (2.6): the pause lives in GrowthStop
# -----------------------------------------------


def test_growth_stop_problem_key_verdict():
    stop = GrowthStop()
    stop.observe_problem("xor", solved=False, spend=36, budget=52, batch=9)
    assert stop.should_grow_problem("xor")
    stop.observe_problem("xor", solved=False, spend=45, budget=52, batch=9)
    assert not stop.should_grow_problem("xor")
    stop.observe_problem("xor", solved=True, spend=9, budget=52, batch=9)
    assert not stop.should_grow_problem("xor")


def test_growth_stop_problem_key_leaves_region_verdicts_alone():
    stop = GrowthStop()
    stop.observe_problem("cortex", solved=True, spend=0, budget=52, batch=9)
    assert stop.should_grow(
        "cortex"
    )  # an unobserved REGION still grows: the namespaces are disjoint


# ---- the ledger survives a restart (P4b; C13)
# ---------------------------------------------------------


def test_a_fresh_ledger_rebuilds_byte_equal(tmp_path):
    loop, ledger = _loop(tmp_path, ScriptedLearner(["CAPACITY"], solve_after_units=18))
    rec = loop.run()
    again = Ledger(tmp_path / "lake.bin", VALUES).ledger("xor")
    assert again == rec


def test_a_dropped_ledger_row_is_refused(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    ledger.open_problem("xor", n_codes=4)
    ledger.record_spend("xor", 9, evals=96)
    ledger._append_raw(
        {"kind": "problem", "problem_id": "xor", "seq": 99, "op": "attempt", "solved": False}
    )
    with pytest.raises(LedgerError):
        Ledger(tmp_path / "lake.bin", VALUES).ledger("xor")


# ---- the unit journal (2.6, P4d)
# -----------------------------------------------------------------------


def test_every_admitted_unit_is_journaled_with_its_weights(tmp_path):
    loop, ledger = _loop(tmp_path, ScriptedLearner(["CAPACITY"], solve_after_units=9))
    loop.run()
    rows = Ledger(tmp_path / "lake.bin", VALUES).units()
    assert len(rows) == 9
    assert all(r["problem_id"] == "xor" and r["origin"] == "born" for r in rows)
    assert all(len(r["w_in"]) == 4 and "sign" in r and "batch_id" in r for r in rows)
    assert len({r["unit_id"] for r in rows}) == 9


def test_unknown_kinds_pass_through_and_sleep_save_is_kept(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    ledger.record_sleep_save({"unit_ids": [1, 2], "bout": 7})
    ledger._append_raw({"kind": "sleep_verdict", "unit_id": 1, "kept": True})
    fresh = Ledger(tmp_path / "lake.bin", VALUES)
    kinds = [r["kind"] for r in fresh.events()]
    assert kinds == ["sleep_save", "sleep_verdict"]


# ---- retention (2.9 C11 / D7)
# ---------------------------------------------------------------------------


def test_retention_ok_against_the_factual_bound():
    assert retention_ok(before=4, after=4, f_bound=0)
    assert not retention_ok(before=4, after=3, f_bound=0)
    assert retention_ok(before=4, after=3, f_bound=1)


def test_a_g6_shaped_row_round_trips_through_the_one_writer(tmp_path):
    # G6's public entry point: no private _append_raw, no second GoalStore writer on the lake (P2)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    row = {
        "kind": "sleep_verdict",
        "unit_id": 7,
        "problem_id": "xor",
        "sleep_id": 3,
        "verdict": "kept",
        "mask_digest": "ab" * 32,
        "synapses": [[7, 0], [7, 1]],
        "retention_label": "immortal",
    }
    ledger.record_event(row)
    assert Ledger(tmp_path / "lake.bin", VALUES).events() == [row]
    with pytest.raises(ValueError):
        ledger.record_event({"kind": "unit", "unit_id": 8})  # the ledger's own kinds have their API
    with pytest.raises(ValueError):
        ledger.record_event({"kind": "sleep_bout", "score": float("nan")})


# ---- the trace-trained candidate source (2.5; 2.9 C7) -------------------------------------------


def _xor_items():
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, text_features

    labels = ["GREET", "GOAL", "ARM"]
    learner = SpikingInteractionLearner(labels, n_in=52, seed=9900, t_post=6)
    texts = ["cat dog sun sky", "cat dog sky sun", "dog cat sun sky", "dog cat sky sun"]
    ys = [0, 1, 1, 0]
    items = []
    for t, y in zip(texts, ys, strict=True):
        ranks = tuple(learner.encode(text_features(t, 52)))
        drives = [learner._drive(n, list(ranks)) for n in learner.neurons]
        onehot = [1.0 if c == y else 0.0 for c in range(len(labels))]
        items.append((ranks, onehot, growth_loop.label_probabilities(drives)))
    return items


def test_trace_training_is_deterministic_per_seed():
    items = _xor_items()
    a = growth_loop.trace_train([0.1] * 52, 1.0, 12, 8.0, items, 0.05, 20, seed=9901)
    b = growth_loop.trace_train([0.1] * 52, 1.0, 12, 8.0, items, 0.05, 20, seed=9901)
    c = growth_loop.trace_train([0.1] * 52, 1.0, 12, 8.0, items, 0.05, 20, seed=9902)
    assert a == b and a != c


def test_trace_training_moves_the_row():
    items = _xor_items()
    w0 = (0.1,) * 52
    assert growth_loop.trace_train(w0, 1.0, 12, 8.0, items, 0.05, 20, seed=9901) != w0
    assert growth_loop.trace_train(w0, 1.0, 12, 8.0, items, 0.0, 20, seed=9901) == w0


def _gate_findings(source):
    import ast

    from snn_data_lake.gates.eprop_transport_gate import _findings_in

    tree = ast.parse(source)
    return [f for fn in ast.walk(tree) if isinstance(fn, ast.FunctionDef) for f in _findings_in(fn)]


def test_the_trace_rule_carries_no_weight_transport():
    import inspect

    assert _gate_findings(inspect.getsource(growth_loop)) == []


def test_a_transposed_readout_in_the_trace_rule_is_flagged():
    # C7's red: L_j read through the transposed readout weights must be caught by the gate
    import inspect
    import textwrap

    src = textwrap.dedent(inspect.getsource(growth_loop.trace_train))
    variant = src.replace(
        "L = sum(b * (yc - pc) for b, yc, pc in zip(feedback, y, p))",
        "L = (W_out.T @ err)[0]",
    )
    assert variant != src
    assert _gate_findings(variant), "the transport gate did not flag a transposed readout"


def _canonical_fixture(pid="ii.xor"):
    from snn_data_lake.readout import taught_problems as tp

    learner = tp.canonical_incumbent(seed=9900)
    problem = tp.PROBLEMS[pid]
    return learner, problem


def _canonical_snapshot(learner):
    import copy
    import json

    return (
        json.dumps(learner.state_dict(), ensure_ascii=True, sort_keys=True).encode("ascii"),
        tuple(tuple(row) for row in learner.weights()),
        learner.rng.getstate(),
        copy.deepcopy(learner._authority),
        copy.deepcopy(learner._replay),
    )


def _canonical_expected_pairs(pid):
    from snn_data_lake.instruments import inseparable_mapping as im

    label = im.label_xor if pid == "ii.xor" else im.label_twin
    return {(im.TEXTS[item], label(*item)) for item in im.UV}


def _canonical_missing():
    return (
        "grown-reader/admission",
        "retention_select",
        "actual grown-source/admission binding",
        "cold restore/Brain integration",
    )


def test_canonical_adapter_xor_diagnosis(monkeypatch):
    from snn_data_lake.growth import capacity_certificate as cc

    learner, problem = _canonical_fixture()
    before = _canonical_snapshot(learner)
    actual, calls = cc.diagnose, []

    def delegated(unit, texts, labels, history_texts=None, units=()):
        assert unit is learner
        assert history_texts is None and units == ()
        assert isinstance(texts, tuple) and isinstance(labels, tuple)
        assert set(zip(texts, labels, strict=True)) == _canonical_expected_pairs("ii.xor")
        result = actual(unit, texts, labels, history_texts=history_texts, units=units)
        calls.append((unit, tuple(texts), tuple(labels), history_texts, units, result))
        return result

    monkeypatch.setattr(cc, "diagnose", delegated)
    adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
    assert adapter.diagnose() == "CAPACITY"
    assert len(calls) == 1, "diagnosis must delegate once to the real certificate"
    unit, texts, labels, history, units, result = calls[0]
    assert unit is learner and history is None and units == ()
    assert len(texts) == len(labels) == len(_canonical_expected_pairs("ii.xor"))
    assert set(zip(texts, labels, strict=True)) == _canonical_expected_pairs("ii.xor")
    assert isinstance(texts, tuple) and isinstance(labels, tuple)
    assert adapter._reader.unit is learner and adapter._reader.history is False
    assert adapter.last_diagnosis is result
    assert result.kind == "CAPACITY" and result.k == 0 and result.witness is not None
    assert _canonical_snapshot(learner) == before


def test_canonical_adapter_exact_evidence():
    import json
    from fractions import Fraction

    from snn_data_lake.growth import capacity_certificate as cc

    learner, problem = _canonical_fixture()
    before = _canonical_snapshot(learner)
    adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
    with pytest.raises(growth_loop.LedgerError, match="evidence is absent"):
        adapter.evidence()
    assert adapter.diagnose() == "CAPACITY"
    diagnosis, evidence = adapter.last_diagnosis, adapter.evidence()
    assert evidence["kind"] == diagnosis.kind
    assert evidence["k"] == diagnosis.k and evidence["k_history"] == diagnosis.k_history
    assert evidence["log"] == diagnosis.log
    assert evidence["witness"]["path"] == diagnosis.witness.path
    assert evidence["separator"] is None
    assert evidence["scope"] == "canonical-frozen-code-only"
    assert tuple(evidence["missing"]) == _canonical_missing()
    rows = evidence["witness"]["lam"]
    assert rows == sorted(rows, key=lambda row: (row[0], row[1]))
    assert all(type(v) is int for row in rows for v in row)
    assert all(row[3] > 0 for row in rows)
    lam = {(i, c): Fraction(numerator, denominator) for i, c, numerator, denominator in rows}
    assert lam == diagnosis.witness.lam
    ranks = cc.item_ranks(learner, adapter._texts)
    keys = cc.current_keys(learner, adapter._texts, units=())
    assert keys == [cc.lift_keys(row) for row in ranks]
    labels = [learner.responses.index(label) for label in adapter._labels]
    assert cc.check_farkas(keys, labels, lam)
    corrupted = dict(lam)
    first = next(key for key, value in corrupted.items() if value > 0)
    corrupted[first] *= 2
    assert not cc.check_farkas(keys, labels, corrupted), "doubled multiplier must reach exact RED"
    assert json.loads(json.dumps(evidence, sort_keys=True)) == evidence
    intact = adapter.evidence()
    evidence["witness"]["lam"][0][2] *= 2
    evidence["log"]["planted"] = "must not reach the cached Diagnosis"
    assert adapter.evidence() == intact
    assert _canonical_snapshot(learner) == before


def test_canonical_adapter_twin_real_separator():
    import copy

    learner, problem = _canonical_fixture("ii.twin")
    before = _canonical_snapshot(learner)
    adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
    assert adapter.diagnose() == "SEPARABLE"
    diagnosis, evidence = adapter.last_diagnosis, adapter.evidence()
    assert diagnosis.separator is not None and diagnosis.witness is None
    assert set(zip(adapter._texts, adapter._labels, strict=True)) == _canonical_expected_pairs(
        "ii.twin"
    )
    assert evidence["separator"]["weights"] == diagnosis.separator.weights
    assert evidence["separator"]["reads"] == diagnosis.separator.reads == list(adapter._labels)
    assert evidence["log"] == diagnosis.log and evidence["witness"] is None
    probe = copy.deepcopy(learner)
    assert len(probe.neurons) == len(evidence["separator"]["weights"])
    for neuron, row in zip(
        probe.neurons,
        evidence["separator"]["weights"],
        strict=True,
    ):
        assert len(row) == learner.n_in
        neuron.w = list(row)
    assert [probe.route_text(text) for text in adapter._texts] == list(adapter._labels)
    broken = copy.deepcopy(learner)
    for neuron in broken.neurons:
        neuron.w = [0.0] * learner.n_in
    assert [broken.route_text(text) for text in adapter._texts] != list(adapter._labels)
    changed_reads = list(evidence["separator"]["reads"])
    changed_reads[0] = next(label for label in learner.responses if label != changed_reads[0])
    assert changed_reads != [probe.route_text(text) for text in adapter._texts]
    assert _canonical_snapshot(learner) == before


def test_canonical_adapter_rejects_noncanonical_bindings():
    import copy

    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    learner, problem = _canonical_fixture()
    before = _canonical_snapshot(learner)

    class LearnerSubclass(SpikingInteractionLearner):
        pass

    class StackSubclass(PlasticityRuleStack):
        pass

    with pytest.raises(ValueError, match="canonical learner class"):
        growth_loop.CanonicalGrowthAdapter(ScriptedLearner(["CAPACITY"]), problem, seed=9900)
    subclass = LearnerSubclass(
        learner.responses,
        n_in=learner.n_in,
        seed=9900,
        t_post=learner.t_post,
    )
    subclass.stack = copy.deepcopy(learner.stack)
    with pytest.raises(ValueError, match="canonical learner class"):
        growth_loop.CanonicalGrowthAdapter(subclass, problem, seed=9900)
    # 2026-12-05: c1d entered the closed list (A+B); a registered problem outside it is refused
    for noncanonical in (copy.deepcopy(problem), tp.PROBLEMS["i.S0C1"], tp.PROBLEMS["ac1d"]):
        with pytest.raises(ValueError, match="registered ii.xor/ii.twin/c1d problem required"):
            growth_loop.CanonicalGrowthAdapter(learner, noncanonical, seed=9900)
    for field, value, reason in (
        ("stack", None, "canonical plasticity stack"),
        ("n_in", learner.n_in + 1, "canonical input width"),
        ("t_post", learner.t_post + 1, "canonical post time"),
        ("responses", list(reversed(learner.responses)), "canonical response order"),
        ("seed", 0, "canonical seed must match"),
    ):
        altered = copy.deepcopy(learner)
        setattr(altered, field, value)
        with pytest.raises(ValueError, match=reason):
            growth_loop.CanonicalGrowthAdapter(altered, problem, seed=9900)
    altered = copy.deepcopy(learner)
    altered.stack = StackSubclass(n_neurons=len(learner.responses), seed=9900)
    with pytest.raises(ValueError, match="canonical plasticity stack"):
        growth_loop.CanonicalGrowthAdapter(altered, problem, seed=9900)
    for keyword in ("reader", "labels", "segment", "solved", "retention", "callback", "diagnosis"):
        with pytest.raises(TypeError, match="unexpected keyword"):
            growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900, **{keyword: object()})
    assert _canonical_snapshot(learner) == before


def test_canonical_adapter_seed_refuses_before_construction(monkeypatch):
    from snn_data_lake.readout import taught_problems as tp

    learner, problem = _canonical_fixture()
    before, called = _canonical_snapshot(learner), []

    def bomb(*args, **kwargs):
        called.append((args, kwargs))
        assert not called, "invalid seed touched Problem construction"

    with monkeypatch.context() as patch:
        patch.setattr(tp.Problem, "teach_epochs", bomb)
        patch.setattr(tp.Problem, "n_teach_codes", bomb)
        patch.setattr(tp.Problem, "items", bomb)
        for invalid in (0, 300, 6000, 7000, 10000, 8999, True, 9000.0):
            with pytest.raises(ValueError, match="canonical seed must be an exact int"):
                growth_loop.CanonicalGrowthAdapter(learner, problem, seed=invalid)
    assert not called
    assert _canonical_snapshot(learner) == before


def test_canonical_adapter_unready_operations_are_pure(monkeypatch):
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    learner, problem = _canonical_fixture()
    adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
    before, called = _canonical_snapshot(learner), []
    assert adapter.readiness() == _canonical_missing()
    adapter.ready = True  # an unapproved caller flag cannot license a port

    class Poison:
        def __iter__(self):
            called.append("iterate")
            assert not called, "unready port consumed iterable"

        def __getattr__(self, name):
            called.append(name)
            assert not called, "unready port consumed ticket"

        def __int__(self):
            called.append("int")
            assert not called, "unready port consumed epochs"

    def bomb(*args, **kwargs):
        called.append("learner/campaign")
        assert not called, "unready port reached actual learner/campaign"

    with monkeypatch.context() as patch:
        for method in ("learn_turn", "interact", "route_text"):
            patch.setattr(SpikingInteractionLearner, method, bomb)
        patch.setattr(tc, "attempt", bomb)
        for operation in (
            adapter.require_ready,
            lambda: adapter.segment,
            lambda: adapter.admit(Poison(), Poison(), Poison()),
            lambda: adapter.attempt(Poison()),
        ):
            with pytest.raises(growth_loop.LedgerError, match="G9_A_UNREADY") as refused:
                operation()
            assert all(missing in str(refused.value) for missing in _canonical_missing())
    assert not called
    assert _canonical_snapshot(learner) == before


def test_canonical_adapter_loop_refuses_before_effects():
    learner, problem = _canonical_fixture()
    before, touched = _canonical_snapshot(learner), []

    class ClaimsReady(growth_loop.CanonicalGrowthAdapter):
        def require_ready(self):
            touched.append("overridden readiness")
            assert not touched, "unbound readiness guard dispatched to subclass override"

    class Bomb:
        def __call__(self, *args, **kwargs):
            touched.append("source/admission/solved")
            assert not touched, "unready loop effect"

        def __getattr__(self, name):
            touched.append("ledger:" + name)
            assert not touched, "unready loop accessed ledger"

    for adapter_type in (growth_loop.CanonicalGrowthAdapter, ClaimsReady):
        adapter = adapter_type(learner, problem, seed=9900)
        for gated, diagnosis in ((True, True), (False, True), (True, False), (False, False)):
            with pytest.raises(growth_loop.LedgerError, match="G9_A_UNREADY"):
                growth_loop.GrowthLoop(
                    adapter,
                    problem.id,
                    Bomb(),
                    Bomb(),
                    batch=1,
                    gated=gated,
                    diagnosis=diagnosis,
                    admission=Bomb(),
                    resolve_problem=Bomb(),
                    solved_sink=Bomb(),
                )
    assert not touched
    assert _canonical_snapshot(learner) == before


def test_canonical_adapter_no_label_or_future_access(monkeypatch):
    import ast
    import inspect
    import textwrap

    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.instruments import taught_campaign as tc
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    learner, problem = _canonical_fixture()
    before, epochs, splits, forbidden = _canonical_snapshot(learner), [], [], []
    original_epochs, original_items = tp.Problem.teach_epochs, tp.Problem.items

    def construction(unit_problem, seed, count):
        assert unit_problem is problem
        assert seed == 9900 and count == 1
        assert not epochs, "construction schedule was invoked more than once"
        epochs.append((unit_problem, seed, count))
        yield from original_epochs(unit_problem, seed, count)

    def teach_items(unit_problem, seed, split):
        splits.append(split)
        assert split == "teach", "adapter used an unapproved split"
        return original_items(unit_problem, seed, split)

    def bomb(*args, **kwargs):
        forbidden.append((args, kwargs))
        assert not forbidden, "adapter reached teaching/held-out"

    with monkeypatch.context() as patch:
        patch.setattr(tp.Problem, "teach_epochs", construction)
        patch.setattr(tp.Problem, "items", teach_items)
        patch.setattr(tp.Problem, "episodes", bomb)
        patch.setattr(tp.Problem, "construction_episodes", bomb)
        patch.setattr(tc.Reader, "teach", bomb)
        patch.setattr(tc, "attempt", bomb)
        for method in ("learn_turn", "interact", "_deposit"):
            patch.setattr(SpikingInteractionLearner, method, bomb)
        adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
        frozen = adapter._texts, adapter._labels
        assert isinstance(frozen[0], tuple) and isinstance(frozen[1], tuple)
        assert adapter.diagnose() == "CAPACITY"
        assert adapter.evidence()["scope"] == "canonical-frozen-code-only"
        assert adapter._texts == frozen[0] and adapter._labels == frozen[1]
    assert epochs == [(problem, 9900, 1)] and splits and set(splits) == {"teach"}
    assert not forbidden
    assert set(zip(adapter._texts, adapter._labels, strict=True)) == _canonical_expected_pairs(
        "ii.xor"
    )
    tree = ast.parse(textwrap.dedent(inspect.getsource(growth_loop.CanonicalGrowthAdapter)))
    constants = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
    }
    assert not constants.intersection(im.TEXTS.values()), "production copied the data texts"
    assert not constants.intersection((im.GREET, im.GOAL)), "production copied label constants"
    assert not any(
        isinstance(node, ast.Attribute)
        and node.attr
        in {
            "TEXTS",
            "UV",
            "label_xor",
            "label_twin",
            "future",
            "future_d",
            "validation",
        }
        for node in ast.walk(tree)
    ), "production contains a dataset lookup or held-out access"
    assert _canonical_snapshot(learner) == before


def test_adjacent_base_seeds_share_no_candidate_stream():
    """F25/G9 (G3 V7 keying): candidate u of base seed s and candidate u-1 of base seed s+1 drew the
    SAME stream under `seed + counter`, so paired seeds were near-copies shifted by one unit."""
    import random

    from snn_data_lake.growth.growth_loop import candidate_stream_key as key

    old = [random.Random(9100 + 1).random(), random.Random(9101 + 0).random()]
    assert old[0] == old[1]  # the defect, as the old scheme computed it
    assert random.Random(key(9100, "p", 1)).random() != random.Random(key(9101, "p", 0)).random()
    keys = {key(s, p, u) for s in range(9100, 9110) for p in ("p", "q") for u in range(10)}
    assert len(keys) == 200 and all(type(k) is str for k in keys)


# ---- readout widening law R1 and R4, the growth loop's side (2026-12-05), on test doubles ----
def test_the_adapter_is_told_of_a_solve_once_after_the_durable_rows_and_again_on_a_solved_rerun(
    tmp_path,
):
    """R1: the posed "solved" event follows the ledger's SOLVED row and the save row, precedes the
    sink, and is told again when a SOLVED problem is run again (a crash between the two writes)."""
    order = []

    class Told(ScriptedLearner):
        def on_solved(self):
            kinds = [r.get("kind") for r in ledger.rows()]
            order.append(("solved", ledger.ledger("xor").state, "sleep_save" in kinds))

    learner = Told(["CAPACITY"], solve_after_units=18)
    loop, ledger = _loop(tmp_path, learner, solved_sink=lambda rec: order.append(("sink",)))
    assert loop.run().state == "SOLVED"
    assert order == [("solved", "SOLVED", True), ("sink",)]
    assert loop.run().state == "SOLVED" and learner.attempts == 2  # no further teaching
    assert order[2:] == [("solved", "SOLVED", True)]  # told again, the sink is not

    quiet = Told(["CAPACITY"])  # never solves: told nothing
    (tmp_path / "u").mkdir()
    unsolved, _ = _loop(tmp_path / "u", quiet, problem="other")
    del order[:]
    assert unsolved.run().state == "UNSOLVED" and not order


def test_the_solved_event_is_emitted_only_once_the_posed_side_declares_the_op(monkeypatch):
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.readout import posed_problem

    class Reader:
        line_map = None

    class Actor:
        reader = Reader()

    class Owner:
        def __init__(self):
            self.events, self._g9_actors = [], {"xor": Actor()}

        def _g9_apply_source(self, value, *, ticket=None):
            self.events.append(value)
            Reader.line_map = ((7, "live"),)  # the actor pins its map when it applies the event

    owner = Owner()
    if not hasattr(posed_problem, "LINE_SET_OPS"):  # this base: the op does not exist yet
        assert gl.emit_solved(owner, "xor") is False and owner.events == []
    monkeypatch.setattr(posed_problem, "LINE_SET_OPS", ("solved", "reopen"), raising=False)
    assert gl.emit_solved(owner, "xor") is True
    assert owner.events == [{"op": "solved", "problem_id": "xor"}]  # no line map: the actor's
    assert gl.emit_solved(owner, "xor") is False and len(owner.events) == 1  # pinned: no second row


def test_held_items_reads_each_taught_episode_through_the_given_pool_copy():
    """R4: one bool per taught episode in teach order, through PosedActor.read_held; the pool copy
    is handed on untouched; nothing else of the owner is used."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.readout import taught_problems as tp

    problem, seed = tp.PROBLEMS["i.S0C0"], 9000
    (epoch,) = problem.teach_epochs(seed, 1)
    seen, snaps = [], []

    class Actor:
        factory = {}  # an ordinary problem, not a group

        @contextlib.contextmanager
        def many_reads(self):
            snaps.append(object())
            yield snaps[-1]

        def newest_label(self, episode):  # 2026-12-28, G5: no correction, so the taught label
            return episode[-1].label

        def read_held(self, turns, *, pool=None, return_neutered=False, snap=None):
            assert snap is snaps[-1]  # one copy of the actor serves every read of a call
            seen.append((tuple(map(tuple, turns)), pool))
            k = (len(seen) - 1) % len(epoch)
            return epoch[k][-1].label if k != 2 else "not the label"

    class Owner:
        _g9_actors = {problem.id: Actor()}

    pool = object()
    out = gl.held_items(Owner(), problem, seed, pool=pool)
    assert out == tuple(k != 2 for k in range(len(epoch))) and len(out) == len(epoch)
    assert all(p is pool for _, p in seen) and len(snaps) == 1
    assert seen[0][0] == tuple((t.text, t.role, None) for t in epoch[0])
    gl.held_items(Owner(), problem, seed)
    assert seen[-1][1] is None  # the live reservoir, forked by the actor

    left = []

    class Later(Actor):  # the posed side once it takes the join wrapper's keyword (PR 31)
        def read_held(self, turns, *, pool=None, left_units=(), snap=None):
            left.append(left_units)
            return None

    Owner._g9_actors = {problem.id: Later()}
    gl.held_items(Owner(), problem, seed, pool=pool, left_units=[7])
    assert left == [(7,)] * len(epoch)  # passed through; without it the keyword is not sent (above)

    heard = []

    class Part:
        def read_held(self, turns, *, pool=None, left_units=()):
            left.append(left_units)
            return "yes"

    class Group:  # it answers with its parts: they are read as if the same unit had left
        factory = {"composite": {"form": "pairs.v1", "parts": ["one", "two"]}}

        def newest_label(self, episode):
            return episode[-1].label

        @contextlib.contextmanager
        def many_reads(self):
            yield "its own"

        def read_held(self, turns, *, pool=None, left_units=(), parts=None, snap=None):
            heard.append((left_units, parts, snap))

    left.clear()
    Owner._g9_actors = {problem.id: Group(), "one": Part(), "two": Part()}
    gl.held_items(Owner(), problem, seed, pool=pool, left_units=[7])
    assert left == [(7,)] * 2 * len(epoch)
    assert heard == [((7,), ["yes", "yes"], None)] * len(epoch)  # a unit left: each read copies
    heard.clear()
    gl.held_items(Owner(), problem, seed, pool=pool)
    # one copy for all its reads; the parts read without it: they are other actors
    assert heard == [((), ["yes", "yes"], "its own")] * len(epoch)


def test_no_growth_side_code_writes_a_posed_readers_line_set_at_an_admit():
    """R3 (C+D, 2026-12-05), the admit half, static: nothing is masked or widened at an admit, so no
    growth-side module assigns a reader's `line_map`, and the only line-set op the growth side can
    emit is `emit_solved`'s. The join half and the live red belong to the posed side."""
    import ast
    from pathlib import Path

    import snn_data_lake.growth as growth
    from snn_data_lake.instruments import growth_campaign

    files = [*Path(growth.__file__).parent.glob("*.py"), Path(growth_campaign.__file__)]
    assert len(files) > 3
    stores, readers = [], []
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, ast.FunctionDef):
                continue
            for node in ast.walk(fn):
                if isinstance(node, ast.Attribute) and node.attr == "line_map":
                    if not isinstance(node.ctx, ast.Load):
                        stores.append((path.name, fn.name))
                if isinstance(node, ast.Name) and node.id == "_line_set_ops":
                    readers.append((path.name, fn.name))
                if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "setattr":
                    target = node.args[1] if len(node.args) > 1 else None
                    if isinstance(target, ast.Constant) and target.value == "line_map":
                        stores.append((path.name, fn.name))
    assert stores == []
    assert readers == [("growth_loop.py", "emit_solved")]


def test_a_fixed_schedule_refuses_diagnosis_and_a_served_sitting(tmp_path):
    for name in "abc":
        (tmp_path / name).mkdir()
    with pytest.raises(ValueError, match="fixed_schedule"):
        _loop(tmp_path / "a", ScriptedLearner(["CAPACITY"]), diagnosis=True, fixed_schedule=True)
    learner = ScriptedLearner(["CAPACITY"])
    learner.served = True
    kw = {"diagnosis": False, "served": True, "epochs": 1}
    _loop(tmp_path / "b", learner, **kw)
    with pytest.raises(ValueError, match="fixed_schedule"):
        _loop(tmp_path / "c", learner, **kw, fixed_schedule=True)
