"""G3 arm path: one learner's grown port holds several problems' units (design
g3-arm-port-DESIGN-1221.md; amendment (h) points 5, 6, 8, 11 and 12). Fixtures only: dev seed 9000
is a fixture (no outcome is asserted), beta is planted in the ledger's values, never in source;
taught_problems.BETA and POSED_PATH_CHECK stay None."""

import copy
import dataclasses
import json

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.growth import grower
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import Grower, TaughtRefused
from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import unit_rows

SEED = 9000
FIRST, SECOND, THIRD = (tp.PROBLEMS[p] for p in (*gc.SEQUENCE, "c1d"))


def _unit(uid, out=(0.0,) * 9):
    """Fires early on every text (every input line weighted 5)."""
    return GrownUnit(uid, (5.0,) * 52, 1.0, 12, 1, tuple(out))


def _source(start=0):
    """Silent scripted units (zero input rows), lake-unique ids from `start`, last inhibitory."""
    ids = iter(range(start, 10**6))
    return lambda n: [
        GrownUnit(next(ids), (0.0,) * 52, 1.0, 12, -1 if i == n - 1 else 1, (0.0,) * 9)
        for i in range(n)
    ]


def _admission():
    return gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )


def _ledger(path, beta=None):
    return gl.Ledger(path, gl.BudgetValues(first=tp.FIRST_BUDGET, beta=beta))


def _port(learner):
    return json.dumps(learner._g9_context)


def _ids(learner):
    return [r["unit_id"] for r in learner._g9_context["units"]]


def _seg(arm):
    return [u.unit_id for u in arm.segment]


class _Planted(gc.ArmLearner):
    """The real arm and port with a scripted diagnosis and attempt: CAPACITY at every pass, solved
    once the arm's OWN segment holds `solve_at` units. Nothing is taught."""

    def __init__(self, *args, solve_at=None, **kw):
        super().__init__(*args, **kw)
        self.solve_at = solve_at

    def diagnose(self, band_margin=False):
        self.readings.append({"kind": "CAPACITY", "size": len(self.segment), "log": {}})
        return "CAPACITY"

    def attempt(self, epochs, *, stop_early=True):
        solved = self.solve_at is not None and len(self.segment) >= self.solve_at
        self.attempts.append(
            {"size": len(self.segment), "epochs": epochs, "reads": [solved], "solved": solved}
        )
        return solved

    def future_solved(self):
        return True


def _pose(g, arm, source):
    return g.pose_arm(
        arm,
        arm.problem.id,
        source,
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        epochs=1,
        n_codes=arm.problem.n_teach_codes(SEED),
        resolve_problem=lambda pid: pid == arm.problem.id,
    )


def _first_with(out=(0.0,) * 9):
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, FIRST, SEED)
    first._install((_unit(0, out),))
    return learner, first


# ---- R1: a second arm naming the first is accepted, keeps its units and reads with them ----
def test_a_second_arm_naming_the_first_keeps_its_units_and_every_read_sees_them():
    loud = [0.0] * 9
    loud[3] = 1e6
    learner, first = _first_with(loud)
    rows, reads = copy.deepcopy(learner._g9_context["units"]), first.held_read()
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    port = learner._g9_context
    assert port["units"] == rows and port["afferents"] == [[0, []]]
    assert port["out_eligible"] == [[False] * 9]  # decision 7: held outputs frozen
    assert port["problem_id"] == "i.S0C1+ii.xor"  # decision 4: provenance only
    assert second.segment == () and _seg(first) == [0]
    # point 6: every admitted active unit drives at every read, whoever owns it
    assert {learner.route_text(t) for t in second.texts} == {learner.responses[3]}
    assert first.held_read() == reads


def test_the_certificate_reads_the_whole_port_and_the_size_column_the_arms_own(monkeypatch):
    learner, first = _first_with()
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    kind = second.diagnose()  # real: no "shadow segment" refusal
    assert second.readings[-1]["kind"] == kind and second.readings[-1]["size"] == 0
    seen = []

    def spy(learner, texts, labels, *, units, afferents, **kw):
        seen.append(([u.unit_id for u in units], afferents))
        return cc.Diagnosis("CAPACITY", 0)

    monkeypatch.setattr(gc.capacity_certificate, "diagnose", spy)
    assert second.diagnose() == "CAPACITY" and seen == [([0], {0: []})]


# ---- R2: an orphan refuses; a legacy arm cannot drop a held port ----
def test_a_unit_no_named_arm_owns_refuses_at_construction_and_at_install():
    learner, first = _first_with()
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    second._install((_unit(1),))
    before = _port(learner)
    with pytest.raises(ValueError, match="no named held arm owns"):
        gc.ArmLearner(learner, THIRD, SEED, held_arms=(first,))  # unit 1 is second's
    for problem in (SECOND, FIRST, THIRD):  # an arm naming no held arm drops nothing
        with pytest.raises(ValueError, match="no named held arm owns"):
            gc.ArmLearner(learner, problem, SEED)
    assert _port(learner) == before
    third = gc.ArmLearner(learner, THIRD, SEED, held_arms=(first, second))
    assert _ids(learner) == [0, 1] and learner._g9_context["out_eligible"] == [[False] * 9] * 2
    assert third.segment == () and learner._g9_context["problem_id"] == "c1d+i.S0C1+ii.xor"
    other = tp.canonical_incumbent(SEED)  # two arms built on one empty port, then both install
    a, b = gc.ArmLearner(other, FIRST, SEED), gc.ArmLearner(other, SECOND, SEED)
    a._install((_unit(0),))
    with pytest.raises(ValueError, match="owned by neither"):
        b._install((_unit(5),))  # the old port silently dropped a's unit here
    assert _ids(other) == [0] and _seg(a) == [0]


# ---- R3: guard 2 sees only the arm's own units; its rollback keeps the held units ----
def test_guard_two_reads_the_arms_own_units_and_its_rollback_keeps_the_held_ones(tmp_path):
    learner, first = _first_with((0.5,) * 9)  # the held unit has no birth row on these ledgers
    second = _Held(learner, SECOND, SEED, held_arms=(first,), solve_at=9)  # r3 (A2): scripted read
    g = Grower.over_ledger(_ledger(tmp_path / "a.bin"))
    _pose(g, second, _source(100))
    assert g.run(SECOND.id).state == "SOLVED"
    assert _seg(second) == list(range(100, 109)) and _ids(learner) == [0, *range(100, 109)]
    assert g._taught_mismatch(SECOND.id, second.segment) is None

    class _Altering(_Planted):  # changes an admitted unit's input row right after the admit
        def admit(self, units, labels, ticket):
            super().admit(units, labels, ticket)
            unit, *rest = self.segment
            self._install((dataclasses.replace(unit, w_in=(1.0,) * 52), *rest))

    learner, first = _first_with((0.5,) * 9)
    held_row = copy.deepcopy(learner._g9_context["units"][0])
    third = _Altering(learner, THIRD, SEED, held_arms=(first,), solve_at=9)
    g = Grower.over_ledger(_ledger(tmp_path / "b.bin"))
    _pose(g, third, _source(100))
    with pytest.raises(TaughtRefused, match="taught guard 2"):
        g.run(THIRD.id)
    assert third.segment == () and learner._g9_context["units"] == [held_row]
    assert learner._g9_context["out_eligible"] == [[False] * 9] and _seg(first) == [0]
    (refusal,) = [r for r in g.ledger.events() if r.get("kind") == grower.REFUSAL_KIND]
    assert refusal["rolled_back"] and refusal["unit_ids"] == list(range(100, 109))


# ---- R4: a trial discard keeps ownership right ----
def test_a_trial_discard_leaves_ownership_and_the_held_units_right():
    learner, first = _first_with()
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    committed = _port(learner)
    second.trial_open()
    second._install((_unit(5),))
    assert second.learner is not learner and _ids(second.learner) == [0, 5] and _seg(second) == [5]
    second.trial_discard()
    assert second.learner is learner and second.segment == () and _port(learner) == committed
    second.trial_open()
    second._install((_unit(6),))
    second.trial_commit()
    assert _ids(learner) == [0, 6] and _seg(second) == [6] and _seg(first) == [0]
    second.trial_open()  # a trial that takes a committed unit out, then is discarded
    second._install(())
    second.trial_discard()
    assert _seg(second) == [6]
    second._install(second.segment)  # nothing in the port is an orphan
    third = gc.ArmLearner(learner, THIRD, SEED, held_arms=(first, second))
    assert _ids(learner) == [0, 6] and third.segment == ()


# ---- R5: the carried sequence constructs and runs its second arm through C1 ----
def test_the_carried_sequence_runs_its_second_arm_held_on_the_first_arms_learner(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(gc, "CARRIED_CHECK_OPENED", "fixture: planted, not A+B's dated line")
    path, learner, arms, reads = tmp_path / "sequence.bin", tp.canonical_incumbent(SEED), {}, {}

    def make_arm(pid, first):
        if first is not None:
            reads["before"] = first.held_read()
        solve_at = {FIRST.id: 18, SECOND.id: 9}[pid]
        held = () if first is None else (first,)
        arms[pid] = _Planted(learner, tp.PROBLEMS[pid], SEED, held_arms=held, solve_at=solve_at)
        return arms[pid]

    out = gc.sequence_outcome(
        make_arm,
        lambda: _ledger(path, beta=1.5),  # planted in the ledger's values (a fixture), never BETA
        path,
        source=_source(),
        admission=_admission(),
        epochs=1,
    )
    first, second = arms[FIRST.id], arms[SECOND.id]
    assert out["state"] == "READ" and out["s_b"] == 18 and out["budget"] == 27.0
    assert out["budget_is_beta_x_s_b"] and out["second"]["solved"] and out["second_spend"] == 9
    assert first.held_read() == reads["before"]
    assert out["second"]["held_lost"] == {FIRST.id: reads["before"].count(False)}
    ledger = _ledger(path, beta=1.5)
    (pose,) = [
        r
        for r in ledger.events()
        if r.get("kind") == grower.POSE_KIND and r["problem_id"] == SECOND.id
    ]
    assert set(pose["held"]) == {FIRST.id}
    born = {
        pid: sorted(r["unit_id"] for r in ledger.units() if r["problem_id"] == pid)
        for pid in (FIRST.id, SECOND.id)
    }
    assert born == {FIRST.id: list(range(18)), SECOND.id: list(range(18, 27))}
    assert _seg(first) == born[FIRST.id] and _seg(second) == born[SECOND.id]
    assert _ids(learner) == list(range(27)) and learner._g9_context["out_eligible"] == [
        [uid >= 18] * 9 for uid in range(27)
    ]
    assert tp.BETA is None and tp.POSED_PATH_CHECK is None


# ---- R6: held outputs are frozen while the next problem teaches ----
@pytest.mark.parametrize("hold", [False, True])
def test_held_outputs_stay_frozen_while_the_next_problem_teaches(hold):
    learner, first = _first_with((0.5,) * 9)
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,), hold_outputs=hold)
    second._install((_unit(1),))
    assert learner._g9_context["out_eligible"] == [[False] * 9, [not hold] * 9]
    second.attempt(2, stop_early=False)
    held, own = (tuple(r["out"]) for r in learner._g9_context["units"])
    assert held == (0.5,) * 9  # the held problem's output synapses took no deposit
    assert (own == (0.0,) * 9) is hold  # own outputs learn; SHAM holds its own


# ---- R7: refusals before any write ----
def test_held_arms_t_post_g_and_taken_ids_are_refused_before_any_write():
    learner, first = _first_with()
    before = _port(learner)
    elsewhere = gc.ArmLearner(tp.canonical_incumbent(SEED), THIRD, SEED)
    with pytest.raises(ValueError, match="t_post_g"):
        gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,), t_post_g=14.0)
    for bad in ((first, elsewhere), (object(),)):
        with pytest.raises(ValueError, match="same learner"):
            gc.ArmLearner(learner, SECOND, SEED, held_arms=bad)
    with pytest.raises(ValueError, match="each other problem once"):
        gc.ArmLearner(learner, SECOND, SEED, held_arms=(first, first))
    with pytest.raises(ValueError, match="each other problem once"):
        gc.ArmLearner(learner, FIRST, SEED, held_arms=(first,))
    first.trial_open()
    with pytest.raises(ValueError, match="no trial open"):
        gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    first.trial_discard()
    assert _port(learner) == before
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    after = _port(learner)
    with pytest.raises(ValueError, match="lake-unique"):
        second._install((_unit(7), _unit(0)))
    assert second.segment == () and _port(learner) == after


# ---- R8: the held runner's source, its held list and source= ----
def test_the_held_runner_starts_past_the_ledgers_births_and_refuses_a_short_held_list(
    tmp_path, monkeypatch
):
    learner, ledger = tp.canonical_incumbent(SEED), _ledger(tmp_path / "l.bin")
    first = _Held(learner, FIRST, SEED, solve_at=9)  # r3 (lens A A2): its solve snapshot scripted
    run = gc.run_arm("TARGETED", first, ledger, source=_source(), admission=_admission(), epochs=1)
    assert run["solved"] and ledger.next_unit_id() == 9
    other = gc.ArmLearner(learner, THIRD, SEED, held_arms=(first,))  # holds no unit
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first, other))
    with pytest.raises(ValueError, match="held_arms must hold"):
        gc.run_held_arm("C1", second, ledger, [first], admission=_admission())
    with pytest.raises(ValueError, match="source="):
        gc.run_held_arm("F", second, ledger, [first, other], source=_source(50))
    seen = []

    class _Stop(Exception):
        pass

    def spy(arm, **kw):
        seen.append(kw.get("first_id", 0))
        raise _Stop

    monkeypatch.setattr(gc, "targeted_source", spy)
    with pytest.raises(_Stop):
        gc.run_held_arm("C1", second, ledger, [first, other], admission=_admission())
    assert seen == [9]


def test_the_targeted_source_starts_at_first_id_and_its_default_is_unchanged():
    arm = gc.ArmLearner(tp.canonical_incumbent(SEED), THIRD, SEED)
    train = {**gc.TRAIN, "epochs": 2}
    plain = gc.targeted_source(arm, train=train, k=1)(2)[0]
    moved = gc.targeted_source(arm, train=train, k=1, first_id=5)(2)[0]
    assert [u.unit_id for u in plain] == [0, 1] and [u.unit_id for u in moved] == [5, 6]


# ---- R9 (passes before and after the build): one problem's port is written exactly as before ----
def test_a_port_of_one_problem_is_written_exactly_as_before():
    learner = tp.canonical_incumbent(SEED)
    arm = gc.ArmLearner(learner, THIRD, SEED)
    units = (_unit(3), _unit(1))
    arm._install(units)
    want = {
        "problem_id": THIRD.id,
        "units": unit_rows(sorted(units, key=lambda u: u.unit_id)),
        "afferents": [[1, []], [3, []]],
        "t_post_g": gc.T_POST_G,
        "out_eligible": [[True] * 9, [True] * 9],
    }
    assert _port(learner) == json.dumps(want) and _seg(arm) == [1, 3]  # values and key order
    sham = gc.ArmLearner(tp.canonical_incumbent(SEED), THIRD, SEED, hold_outputs=True)
    sham._install(units)
    assert sham.learner._g9_context["out_eligible"] == [[False] * 9] * 2
    with pytest.raises(ValueError, match="holds problem 'c1d'"):
        gc.ArmLearner(learner, FIRST, SEED)
    assert _port(learner) == json.dumps(want)  # the refused arm wrote nothing
    again = gc.ArmLearner(learner, THIRD, SEED)  # the same problem: free, its units dropped
    assert learner._g9_context["units"] == [] and again.segment == ()
    gc.ArmLearner(learner, FIRST, SEED)  # an EMPTY port of another problem is free


# ---- r2: the lens folds (A and B, CONFIRM WITH CHANGES on 5c62cb753), reds before the fixes ----
def _boom(*args, **kwargs):
    raise AssertionError("read past the refusal")


class _Held(_Planted):
    """A planted arm whose held read is scripted (every item right): held without reading a seed."""

    def held_read(self, state=None):
        return (True,) * len(self.texts)


# A1: a solo runner reads no held problem at any commit (INCUMBENT teaches the learner directly)
def test_the_solo_runners_refuse_an_arm_that_names_held_arms(tmp_path):
    learner = tp.canonical_incumbent(SEED)
    first = _Planted(learner, FIRST, SEED)
    first._install((_unit(0, (0.5,) * 9),))
    second = _Planted(learner, SECOND, SEED, held_arms=(first,))
    before, path = _port(learner), tmp_path / "solo.bin"
    runs = {
        "TARGETED": {"source": _source(100), "admission": _admission()},
        "INCUMBENT": {"incumbent_epochs": 2},
    }
    for name, kw in runs.items():
        with pytest.raises(ValueError, match="names held arm"):
            gc.run_arm(name, second, _ledger(path), epochs=1, **kw)
    with pytest.raises(ValueError, match="names held arm"):
        gc.presized_outcome(
            "PRESIZED_FROZEN", lambda: second, second, budget=9, source=lambda a: _source(100)
        )
    assert _port(learner) == before and second.attempts == [] and _ledger(path).rows() == []


# A2: the carried route needs A+B's dated line ((h) point 5 OPEN; the check half BLOCKED)
def test_the_source_keeps_the_carried_check_closed():
    """Static, on the SOURCE text (tests that run the carried route monkeypatch it at runtime)."""
    import ast
    import inspect

    tree = ast.parse(inspect.getsource(gc))
    (value,) = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        for t in node.targets
        if isinstance(t, ast.Name) and t.id == "CARRIED_CHECK_OPENED"
    ]
    assert isinstance(value, ast.Constant) and value.value is None


def test_the_carried_sequence_refuses_while_the_check_half_is_blocked(tmp_path):
    path, learner, arms = tmp_path / "blocked.bin", tp.canonical_incumbent(SEED), {}

    def make_arm(pid, first):
        held = () if first is None else (first,)
        solve_at = 18 if first is None else 9
        arms[pid] = _Held(learner, tp.PROBLEMS[pid], SEED, held_arms=held, solve_at=solve_at)
        return arms[pid]  # r3 (lens A A2): _Held, so the first arm's solve snapshot is scripted

    with pytest.raises(gc.HRunnerRefused, match="H5_CARRIED_CHECK_BLOCKED"):
        gc.sequence_outcome(
            make_arm,
            lambda: _ledger(path, beta=1.5),  # planted in the ledger's values (a fixture)
            path,
            source=_source(),
            admission=_admission(),
            epochs=1,
        )
    assert gc.CARRIED_CHECK_OPENED is None and tp.BETA is None
    # r3 (lens B B3): refused at the second arm's construction, so no second arm is ever built
    assert SECOND.id not in _ledger(path).problem_ids() and SECOND.id not in arms


# A3 = B3: the reading records the port the certificate read; the frozen-only label reads it
def test_readings_carry_the_port_size_and_the_frozen_only_label_reads_it(monkeypatch):
    separable = cc.Diagnosis("SEPARABLE", 0)
    monkeypatch.setattr(gc.capacity_certificate, "diagnose", lambda *a, **k: separable)
    learner, first = _first_with()
    carried = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))  # no own unit
    bare = gc.ArmLearner(tp.canonical_incumbent(SEED), THIRD, SEED)  # an empty port
    for arm in (carried, bare):
        for _ in range(gc.A_MAX + 1):
            arm.diagnose()
        arm.terminal_readings = tuple(arm.readings)
    assert {(r["size"], r["port_size"]) for r in carried.readings} == {(0, 1)}
    deficit = {"state": "LEARNING_RULE_DEFICIT"}
    assert gc.disposition(deficit, carried)["disposition"] == "LEARNING_RULE_DEFICIT"
    assert gc.disposition(deficit, bare)["disposition"] == (
        "LEARNING_RULE_DEFICIT (frozen-only witness, interim)"
    )


def test_c9_refuses_a_carried_port_before_any_read(monkeypatch):
    """C9 silences "every grown unit": on a carried port the held units would stay active."""
    learner, first = _first_with()
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    monkeypatch.setattr(gc.tp, "read_split", _boom)
    for arm in (second, first):  # the arm that holds, and the arm held
        row = gc.c9_read(arm)
        assert row["state"] == "REFUSED" and "carried port" in row["why"]
        assert gc.c9_verdict(row) == "REFUSED"


# A4 = B1 (B's probes P1 and P2): a held arm never writes the port; the held read time never moves
def test_a_held_arm_never_writes_the_port_once_a_later_arm_names_it():
    learner, first = _first_with((0.5,) * 9)
    gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    frozen = _port(learner)
    for units in (first.segment, ()):  # a rewrite re-opened its outputs; an empty one dropped them
        with pytest.raises(ValueError, match="is held by"):
            first._install(units)
    assert _port(learner) == frozen and _seg(first) == [0] and first.held_by == SECOND.id


def test_the_held_units_read_time_never_moves_after_construction():
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, FIRST, SEED)  # t_post_g 13.0, no unit yet
    gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,), t_post_g=14.0)
    with pytest.raises(ValueError, match="is held by"):
        first._install((_unit(0),))  # P2: held units arriving after the construction check
    learner, first = _first_with()
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    second.t_post_g, before = 14.0, _port(learner)  # the writing arm re-timed after construction
    with pytest.raises(ValueError, match="t_post_g"):
        second._install((_unit(1),))
    assert _port(learner) == before


def test_every_runner_refuses_a_held_arm_before_any_row(tmp_path):
    """Its port write would refuse after the birth rows (a problem stuck with unsettled births)."""
    learner = tp.canonical_incumbent(SEED)
    first = _Planted(learner, FIRST, SEED, solve_at=9)
    second = _Held(learner, SECOND, SEED, held_arms=(first,))
    path = tmp_path / "held.bin"
    with pytest.raises(ValueError, match="is held by"):
        gc.run_arm(
            "TARGETED", first, _ledger(path), source=_source(), admission=_admission(), epochs=1
        )
    with pytest.raises(ValueError, match="is held by"):
        gc.run_held_arm(
            "C1", first, _ledger(path), [second], source=_source(), admission=_admission()
        )
    assert _ledger(path).rows() == [] and first.segment == ()


# lens A's answer A4: "+" joins the port's provenance, so no problem id carries it
def test_a_problem_id_carrying_the_provenance_separator_is_refused():
    plus = copy.copy(THIRD)
    plus.id = "c1d+ii.xor"
    learner = tp.canonical_incumbent(SEED)
    with pytest.raises(ValueError, match=r"'\+'"):
        gc.ArmLearner(learner, plus, SEED)
    assert getattr(learner, "_g9_context", None) is None


# B2 (B's probe P3) and lens A's answer A5: guard 2 over every held arm at the carried pose
@pytest.mark.parametrize("case", ["unborn", "altered"])
def test_the_held_runner_runs_guard_two_over_every_held_arm_before_any_row(tmp_path, case):
    path, learner = tmp_path / "g2.bin", tp.canonical_incumbent(SEED)
    first = _Held(learner, FIRST, SEED, solve_at=9)
    ledger = _ledger(path, beta=1.5)  # planted in the ledger's values (a fixture)
    if case == "unborn":  # installed directly: no birth row, and the source's first id is its id
        first._install((_unit(0, (0.5,) * 9),))
        start = 0
    else:  # born on this ledger, then its port row changed
        gc.run_arm("TARGETED", first, ledger, source=_source(), admission=_admission(), epochs=1)
        learner._g9_context["units"][0]["w_in"] = [1.0] * 52
        start = 9
    second = _Planted(learner, SECOND, SEED, held_arms=(first,), solve_at=9)
    rows, before = ledger.rows(), _port(learner)
    with pytest.raises(TaughtRefused, match=f"taught guard 2, held problem '{FIRST.id}'"):
        gc.run_held_arm(
            "C1",
            second,
            ledger,
            [first],
            source=_source(start),
            admission=_admission(),
            epochs=1,
        )
    assert ledger.rows() == rows and _port(learner) == before and second.segment == ()


# B4 (B's probe P7): section 24's reuse, a new unit reading a held one, keeps `segment` readable
def test_an_own_unit_reading_a_held_unit_keeps_the_segment_readable():
    from snn_data_lake.growth.grown_cascade import Link

    learner, first = _first_with()
    second = gc.ArmLearner(learner, SECOND, SEED, held_arms=(first,))
    link = Link(source=0, sign=1, weight=0.5, delay=0, distance_um=0.0, um_per_step=1.0)
    reader = GrownUnit(1, (0.0,) * 52, 1.0, 12, 1, (0.0,) * 9, pre=(link,), depth=1, chain=2)
    second._install((reader,))
    assert _seg(second) == [1] and second.segment[0].pre == (link,) and _seg(first) == [0]


# B's answer to B2 (B's probe P9; predates this build): the uncarried branch on the shared ledger
def test_a_second_arm_on_its_own_learner_draws_ids_past_the_shared_ledgers_births(
    tmp_path, monkeypatch
):
    path, seen = tmp_path / "own.bin", []

    def spy(arm, *, first_id=0, **kw):
        seen.append((arm.problem.id, first_id))
        return _source(first_id)

    monkeypatch.setitem(gc._LOOP_SOURCES, "TARGETED", spy)
    monkeypatch.setattr(gc, "targeted_source", spy)

    def make_arm(pid, first):  # each problem on its own learner: nothing held
        return _Held(tp.canonical_incumbent(SEED), tp.PROBLEMS[pid], SEED, solve_at=9)  # r3 A2

    out = gc.sequence_outcome(
        make_arm, lambda: _ledger(path, beta=1.5), path, admission=_admission(), epochs=1
    )
    assert out["state"] == "READ" and out["second"]["solved"]
    assert seen == [(FIRST.id, 0), (SECOND.id, 9)]
    assert sorted(r["unit_id"] for r in _ledger(path).units()) == list(range(18))


# ---- r3: lenses A and B round 2 (CONFIRM WITH CHANGES on 079aa39cd); reds in 1fbe2f47d ----
def _c10_source(arm, *, train=None, k=None, shuffle=False, first_id=0):
    source = _source(first_id)
    source.agreement = []
    return source


def _held_by_later(problem):
    """An arm on its own learner that a later arm has named: held."""
    learner = tp.canonical_incumbent(SEED)
    arm = _Held(learner, problem, SEED, solve_at=9)
    gc.ArmLearner(learner, THIRD, SEED, held_arms=(arm,))
    return arm


def _carried(problem):
    """An arm that names a held arm on its learner."""
    learner, first = _first_with()
    return _Held(learner, problem, SEED, held_arms=(first,), solve_at=9)


def _free(problem):
    return _Held(tp.canonical_incumbent(SEED), problem, SEED, solve_at=9)


# MED (lenses A+B): c10_pair applies run_arm's two refusals to BOTH arms before any row
@pytest.mark.parametrize(
    "case, match",
    [
        ("held true", "is held by"),  # pins: run_arm already refused the true arm
        ("carried true", "names held arm"),
        ("held shuffled", "is held by"),
        ("carried shuffled", "names held arm"),
    ],
)
def test_c10_refuses_a_held_or_carried_arm_on_either_side_before_any_row(
    tmp_path, monkeypatch, case, match
):
    monkeypatch.setattr(gc, "targeted_source", _c10_source)
    monkeypatch.setattr(gc, "future_score", _boom)
    which, side = case.split()
    bad = (_held_by_later if which == "held" else _carried)(SECOND)
    true, shuffled = (bad, _free(SECOND)) if side == "true" else (_free(SECOND), bad)
    paths = tmp_path / "t.bin", tmp_path / "s.bin"
    with pytest.raises(ValueError, match=match):
        gc.c10_pair(
            true, shuffled, *(_ledger(p) for p in paths), admission=_admission(), epochs=1, k=1
        )
    assert [_ledger(p).rows() for p in paths] == [[], []]
    assert true.segment == () and shuffled.segment == ()


# B3: H5 refuses before the second arm joins the port: the first arm is untouched
def test_the_blocked_carried_sequence_leaves_the_first_arm_untouched(tmp_path):
    path, learner, arms = tmp_path / "h5.bin", tp.canonical_incumbent(SEED), {}

    def make_arm(pid, first):
        held = () if first is None else (first,)
        arms[pid] = _Held(learner, tp.PROBLEMS[pid], SEED, held_arms=held, solve_at=9)
        return arms[pid]

    with pytest.raises(gc.HRunnerRefused, match="H5_CARRIED_CHECK_BLOCKED"):
        gc.sequence_outcome(
            make_arm,
            lambda: _ledger(path, beta=1.5),  # planted in the ledger's values (a fixture)
            path,
            source=_source(),
            admission=_admission(),
            epochs=1,
        )
    first = arms[FIRST.id]
    port = learner._g9_context
    assert first.held_by is None and SECOND.id not in arms
    assert port["problem_id"] == FIRST.id and port["out_eligible"] == [[True] * 9] * 9
    assert _seg(first) == list(range(9)) and _ids(learner) == list(range(9))


class _Scripted:
    """A scripted arm with no learner (test_g3_sequence's kind): solves at 9 admitted units."""

    hold_outputs = False

    def __init__(self, pid):
        self.problem, self.seed, self.segment, self.readings = tp.PROBLEMS[pid], SEED, (), []

    def diagnose(self):
        self.readings.append({"kind": "CAPACITY", "size": len(self.segment)})
        return "CAPACITY"

    def admit(self, units, labels, ticket):
        self.segment = admit_rows(self.segment, units, labels, ticket)

    def attempt(self, epochs):
        return len(self.segment) >= 9

    def future_solved(self):
        return True


# B4: the uncarried second arm's source is built through _LOOP_SOURCES (no direct targeted_source)
def test_the_uncarried_second_source_goes_through_the_loop_sources(tmp_path, monkeypatch):
    path, seen = tmp_path / "scripted.bin", []

    def spy(arm, *, first_id=0, **kw):
        seen.append((arm.problem.id, first_id))
        return _source(first_id)

    monkeypatch.setitem(gc._LOOP_SOURCES, "TARGETED", spy)  # targeted_source itself untouched
    out = gc.sequence_outcome(
        lambda pid, first: _Scripted(pid),
        lambda: _ledger(path, beta=1.5),
        path,
        admission=_admission(),
        epochs=1,
    )
    assert out["state"] == "READ" and out["second"]["solved"]
    assert seen == [(FIRST.id, 0), (SECOND.id, 9)]


# B5: a claimed held run takes no fixture source
def test_the_held_runner_refuses_a_claimed_run_with_a_fixture_source(tmp_path):
    learner, ledger = tp.canonical_incumbent(SEED), _ledger(tmp_path / "c.bin")
    first = _Held(learner, FIRST, SEED, solve_at=9)
    gc.run_arm("TARGETED", first, ledger, source=_source(), admission=_admission(), epochs=1)
    second = _Held(learner, SECOND, SEED, held_arms=(first,), solve_at=9)
    rows, before = ledger.rows(), _port(learner)
    with pytest.raises(ValueError, match="claimed run"):
        gc.run_held_arm(
            "C1",
            second,
            ledger,
            [first],
            claimed=True,
            source=_source(9),
            admission=_admission(),
            epochs=1,
        )
    assert ledger.rows() == rows and _port(learner) == before and second.segment == ()
