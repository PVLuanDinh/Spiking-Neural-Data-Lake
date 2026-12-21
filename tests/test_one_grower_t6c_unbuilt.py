"""One-grower T6c, the pieces that do not wait on the taught retention read
(one-grower-t6c-unbuilt-DESIGN-1221.md): the label gate's percept path and guard 4 for every taught
batch (D1, D2), a sleep age beside the row age in the state report (D3), the closed-mask rule at the
grower's taught retire sites (D4) and at the Brain's retire op (D5). Scripted learners, throwaway
lakes and a private brain; dev seed 9000 is a fixture, nothing is read from it."""

import dataclasses
from types import SimpleNamespace

import pytest
from test_g9_posed_actor import _bind
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _bind_b
from test_one_grower_retention import _crashed_mid_trial, _h, _Restorable, _rows
from test_one_grower_retention import _pose as _held_pose
from test_one_grower_t6c_guard import PID, SEED, TAMPERS, _grower, _Learner, _pose, _source
from test_r2_replay_hydration import _private_brain
from test_retire_guard import _sources

from snn_data_lake.gates.unit_label_gate import AdmissionTicket, UnitLabelRefused
from snn_data_lake.growth import grower
from snn_data_lake.growth import grown_cascade as cascade
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import Grower, PerceptProblem
from snn_data_lake.growth.grown_cascade import Link
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2


def _real_admission():
    return gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )


def _pose_with(g, learner, admission, source=None):
    return g.pose_arm(
        learner,
        PID,
        source or _source(),
        unit_arm="BATCH9",
        k=8,
        admission=admission,
        resolve_problem=lambda pid: pid == PID,
    )


# ---- D1: the label gate's percept path, the grower's own call ----


def _forging(field, value):
    """A caller's admission that labels through the real one, changes one field of the first label
    and mints its OWN ticket over the changed labels, without the gate."""
    real = _real_admission()

    def admission(units, problem_id, batch_id, **kw):
        labels, _ = real(units, problem_id, batch_id, **kw)
        labels = [dict(lab) for lab in labels]
        labels[0][field] = value
        return labels, AdmissionTicket(labels)

    return admission


FORGED = [
    ("layer", "L9", "not a cortical layer"),  # the birth row would carry it
    ("problem_id", "another", "does not resolve"),  # the grower's resolver, not the caller's
]


@pytest.mark.parametrize("field, value, why", FORGED)
def test_a_callers_ungated_ticket_never_reaches_the_learner(tmp_path, field, value, why):
    """r2 (lens A 8 = B5): the refused batch's search is PAID, as any refused batch's."""
    inner, g, learner = _source(), _grower(tmp_path), _Learner()
    _pose_with(g, learner, _forging(field, value), source=lambda n: (inner(n), 7))
    with pytest.raises(UnitLabelRefused, match=why):
        g.run(PID)
    assert not g.ledger.units() and learner.segment == ()  # no birth row, nothing installed
    rec = g.ledger.ledger(PID)
    assert (rec.spend_units, rec.spend_evals) == (0, 7)


class _Spy(_Learner):
    def __init__(self):
        super().__init__()
        self.tickets = []

    def admit(self, units, labels, ticket):
        self.tickets.append(ticket)
        super().admit(units, labels, ticket)


def test_the_learner_spends_the_growers_ticket_and_the_callers_is_dropped_unspent(tmp_path):
    real, minted = _real_admission(), []

    def admission(*args, **kw):
        out = real(*args, **kw)
        minted.append(out[1])
        return out

    g, learner = _grower(tmp_path), _Spy()
    _pose_with(g, learner, admission)
    assert g.run(PID).state == "UNSOLVED"
    assert len(minted) == len(learner.tickets) >= 2
    assert all(t.consumed for t in learner.tickets) and not any(t.consumed for t in minted)
    assert not {id(t) for t in learner.tickets} & {id(t) for t in minted}


# ---- D2: guard 4's taught form, the source's evaluation count ----


@pytest.mark.parametrize("evals", [4.5, True, -1, None])
def test_a_count_that_is_not_a_non_negative_int_is_refused_before_any_birth_or_spend_row(
    tmp_path, evals
):
    inner, g = _source(), _grower(tmp_path)
    _pose(g, _Learner(), source=lambda n: (inner(n), evals))
    with pytest.raises(grower.TaughtRefused, match="guard 4"):
        g.run(PID)
    rec = g.ledger.ledger(PID)
    assert not g.ledger.units() and rec.spend_units == 0 and rec.spend_evals == 0


@pytest.mark.parametrize("evals", [4.5, True, -1, None])
def test_a_refused_count_leaves_one_row_naming_what_the_source_reported(tmp_path, evals):
    """r2 (lens A 7; G7 refutation 1): the search ran and its count cannot be paid, so the refusal
    is durable: one row names what the source reported, before any birth or spend row."""
    inner, g = _source(), _grower(tmp_path)
    _pose(g, _Learner(), source=lambda n: (inner(n), evals))
    with pytest.raises(grower.TaughtRefused, match="guard 4"):
        g.run(PID)
    (row,) = _rows(g.ledger, grower.COUNT_KIND)
    assert (row["problem_id"], row["reported"]) == (PID, repr(evals))
    assert not g.ledger.units() and g.ledger.ledger(PID).spend_evals == 0


@pytest.mark.parametrize("wrap", [lambda u: u, lambda u: (u, 0), lambda u: (u, 3, {"drawn": 3})])
def test_a_plain_list_or_a_counted_batch_still_passes(tmp_path, wrap):
    inner, g = _source(), _grower(tmp_path)
    _pose(g, _Learner(), source=lambda n: wrap(inner(n)))
    assert g.run(PID).state == "UNSOLVED" and g.ledger.units()


# ---- D3: a sleep age beside the row age ----


def _mark(ledger, n):
    ledger.record_event({"kind": "percept_sleep", "sleep_n": n, "tick": n, "percepts": 0})


def _crash_birth(ledger, problem_id=PID):
    row = dict(ledger.units()[-1], unit_id=ledger.next_unit_id(), problem_id=problem_id)
    ledger._append_raw(row)  # a crash's birth row: journaled, never charged


def _settled_lake(tmp_path, name="l.bin"):
    g = _grower(tmp_path, name)
    _pose(g, _Learner())
    g.run(PID)
    return g.ledger


def _with_engine(ledger):  # the Brain's grower: a percept engine over the same lake
    return Grower(PerceptProblem(SimpleNamespace(unit_ledger=ledger)))


def test_the_unsettled_row_carries_the_sleep_marks_since_its_birth(tmp_path):
    from snn_data_lake.engine.brain import Brain

    ledger = _settled_lake(tmp_path)
    g = _with_engine(ledger)
    assert g.unposed_unsettled() == []
    _mark(ledger, 1)  # a sleep BEFORE the crash birth row is not counted
    _crash_birth(ledger)
    (row,) = g.unposed_unsettled()
    assert (row["rows_since_birth"], row["sleep_marks_since_birth"]) == (0, 0)
    _mark(ledger, 2)
    _mark(ledger, 3)
    _crash_birth(ledger, grower.PERCEPT_PROBLEM)  # a percept birth ages the row, not the sleeps
    (row,) = g.unposed_unsettled()
    assert (row["problem_id"], row["unsettled"]) == (PID, 1)
    assert (row["rows_since_birth"], row["sleep_marks_since_birth"]) == (3, 2)
    brain = SimpleNamespace(grower=g, neuro=SimpleNamespace(_sleep_n=3))
    report = Brain._taught_growth_state(brain)
    assert report["unposed_unsettled"] == [row] and report["sleeps"] == 3


def test_a_lake_with_no_sleep_mark_gives_no_sleep_age(tmp_path):
    ledger = _settled_lake(tmp_path)
    _crash_birth(ledger)
    (row,) = _with_engine(ledger).unposed_unsettled()
    assert row["sleep_marks_since_birth"] is None  # unknown, never 0


def test_a_ledger_only_growers_rows_are_unchanged(tmp_path):
    ledger = _settled_lake(tmp_path)
    _crash_birth(ledger)
    _mark(ledger, 1)
    assert Grower.over_ledger(ledger).unposed_unsettled() == [
        {"problem_id": PID, "unsettled": 1, "rows_since_birth": 1}
    ]


# ---- D4: the closed-mask rule at the grower's taught retire sites ----


def _reader_of(source_id, unit_id=500):
    """A unit linking to `source_id` (planted by a faulty learner: no birth row)."""
    link = Link(source_id, 1, 0.8, 0, 0.0, 10.0)
    return GrownUnit(unit_id, (0.25, 0.5), 1.0, 12, 1, (0.0,), pre=(link,), depth=1, chain=2)


class _RestoresAReader(_Learner):
    """Guard 2 fires on it; its restore puts the segment back WITH a reader of batch unit 0."""

    def _install(self, units):
        self.segment = (*units, _reader_of(0))


def test_guard_2s_rollback_that_leaves_a_reader_writes_no_retire_row_and_voids(tmp_path):
    g = _grower(tmp_path)
    _pose(g, _RestoresAReader(TAMPERS["a missing unit"]))
    with pytest.raises(grower.TaughtRefused, match="closed-mask rule"):
        g.run(PID)
    (refusal,) = _rows(g.ledger, grower.REFUSAL_KIND)
    assert refusal["rolled_back"] is False and "closed-mask rule" in refusal["reason"]
    assert not _rows(g.ledger, "unit_retire") and g.taught_closed().startswith("VOID home")


class _RestoresNothing(_Learner):
    """Guard 2 fires on it; its restore does nothing, so the batch's units stay in."""

    def _install(self, units):
        pass


@pytest.mark.parametrize("learner", [_RestoresNothing, _RestoresAReader])
def test_a_restore_that_does_not_give_back_the_pre_batch_segment_voids_and_says_it_ran(
    tmp_path, learner
):
    """r2 (lens A 1): a retire row is true only when the units really left: after `_install` the
    segment must BE the pre-batch segment. (lens A 3): the VOID row says the restore ran."""
    g = _grower(tmp_path)
    _pose(g, learner(TAMPERS["a missing unit"]))
    with pytest.raises(grower.TaughtRefused, match="restored, but not to the pre-batch segment"):
        g.run(PID)
    (refusal,) = _rows(g.ledger, grower.REFUSAL_KIND)
    assert refusal["rolled_back"] is False and refusal["restored"] is True
    assert not _rows(g.ledger, "unit_retire") and g.taught_closed().startswith("VOID home")


class _RestoresAnExtraUnit(_Learner):
    """Guard 2 fires on it; its restore takes the batch out but adds unit 999 (reads nothing)."""

    def _install(self, units):
        self.segment = (*units, GrownUnit(999, (0.25, 0.5), 1.0, 12, 1, (0.0,)))


class _RestoresAChangedUnit(_Learner):
    """The first batch is admitted clean; guard 2 fires on the second, and the restore gives the
    first batch back with unit 0's input row changed."""

    def __init__(self):
        self.admits = 0
        super().__init__(tamper=self._second)

    def _second(self, segment):
        self.admits += 1
        return segment if self.admits == 1 else segment[:-1]

    def _install(self, units):
        units = tuple(units)
        if units:
            units = (dataclasses.replace(units[0], w_in=(0.25, 0.75)), *units[1:])
        self.segment = units


REASONS = [  # r3 (A9): the VOID reason names the actual cause, and only that
    (_RestoresNothing, "batch units still held [1, 2, 3, 4, 5, 6, 7, 8]"),
    (_RestoresAnExtraUnit, "pre-batch units changed [999]"),
    (_RestoresAChangedUnit, "pre-batch units changed [0]"),
]


@pytest.mark.xfail(strict=True, reason="r3 A9 intent: built in the next commit")
@pytest.mark.parametrize("learner, cause", REASONS, ids=[r[0].__name__ for r in REASONS])
def test_guard_2s_void_reason_names_its_actual_cause_and_the_changed_units(
    tmp_path, learner, cause
):
    """r3 (lens A A9): the reason named the closed-mask rule even with no reader, and never said
    which pre-batch units changed. Now each cause is named only when it holds."""
    g = _grower(tmp_path)
    _pose(g, learner() if learner is _RestoresAChangedUnit else learner(TAMPERS["a missing unit"]))
    with pytest.raises(grower.TaughtRefused, match="restored, but not to the pre-batch segment"):
        g.run(PID)
    (refusal,) = _rows(g.ledger, grower.REFUSAL_KIND)
    assert cause in refusal["reason"] and "closed-mask rule" not in refusal["reason"]
    assert refusal["rolled_back"] is False and refusal["restored"] is True
    assert not _rows(g.ledger, "unit_retire") and g.taught_closed().startswith("VOID home")


class _DiscardLeavesAReader(_Restorable):
    """A refused trial's discard puts the committed state back WITH a reader of trial unit 0."""

    def trial_discard(self):
        if self._kept is not None:
            super().trial_discard()
            self.segment = (*self.segment, _reader_of(0))


def test_a_refused_trial_whose_discard_leaves_a_reader_voids_with_no_trial_or_retire_row(
    tmp_path,
):
    items = [True]
    g = _grower(tmp_path)
    learner = _DiscardLeavesAReader(items, lambda: items.__setitem__(0, False))
    _held_pose(g, learner, {"old": _h(lambda: tuple(items))})
    with pytest.raises(grower.TaughtRefused, match="closed-mask rule"):
        g.run("p")
    (refusal,) = _rows(g.ledger, grower.REFUSAL_KIND)
    assert refusal["rolled_back"] is False and refusal["unit_ids"] == list(range(9))
    assert not _rows(g.ledger, grower.TRIAL_KIND) and not _rows(g.ledger, "unit_retire")
    assert g.taught_closed().startswith("VOID home")


def test_the_void_row_of_a_refused_trial_keeps_the_trials_own_reason_and_lost(tmp_path):
    items = [True]
    g = _grower(tmp_path)
    learner = _DiscardLeavesAReader(items, lambda: items.__setitem__(0, False))
    _held_pose(g, learner, {"old": _h(lambda: tuple(items))})
    with pytest.raises(grower.TaughtRefused, match="closed-mask rule"):
        g.run("p")
    (refusal,) = _rows(g.ledger, grower.REFUSAL_KIND)
    assert refusal["reason"].startswith("retention: held items lost 'old' [0]; ")
    assert refusal["lost"] == {"old": [0]}


class _DiscardKeepsTheTrial(_Restorable):
    """A refused trial's discard puts the held items back and KEEPS the trial's units."""

    def trial_discard(self):
        if self._kept is not None:
            self.items[:] = self._kept[1]
            self._kept = None


def test_a_refused_trial_whose_discard_keeps_its_units_voids_with_no_trial_or_retire_row(
    tmp_path,
):
    """r2 (lens A 1): the trial's retire rows are true only when its units left the learner; else
    the VOID refusal row comes first and no trial or retire row is written."""
    items = [True]
    g = _grower(tmp_path)
    learner = _DiscardKeepsTheTrial(items, lambda: items.__setitem__(0, False))
    _held_pose(g, learner, {"old": _h(lambda: tuple(items))})
    with pytest.raises(
        grower.TaughtRefused, match="after the discard the learner holds trial units"
    ):
        g.run("p")
    (refusal,) = _rows(g.ledger, grower.REFUSAL_KIND)
    assert refusal["rolled_back"] is False and refusal["unit_ids"] == list(range(9))
    assert not _rows(g.ledger, grower.TRIAL_KIND) and not _rows(g.ledger, "unit_retire")
    assert g.taught_closed().startswith("VOID home") and len(learner.segment) == 9


def test_an_unfinished_trial_is_not_retired_while_the_learner_holds_a_reader_of_it(tmp_path):
    g, _, items = _crashed_mid_trial(tmp_path)
    learner = _Restorable(items, lambda: None)
    learner.segment = (_reader_of(0),)  # the trial's units are out; a unit reading one is not
    with pytest.raises(grower.TaughtRefused, match="closed-mask rule"):
        _held_pose(Grower.over_ledger(g.ledger), learner, {"old": _h(lambda: tuple(items))})
    assert not _rows(g.ledger, grower.TRIAL_KIND) and not _rows(g.ledger, "unit_retire")
    # the reader gone, the same pose finishes the trial as before
    _held_pose(
        Grower.over_ledger(g.ledger),
        _Restorable(items, lambda: None),
        {"old": _h(lambda: tuple(items))},
    )
    assert len(_rows(g.ledger, grower.TRIAL_KIND)) == 1
    assert len(_rows(g.ledger, "unit_retire")) == 9


# ---- D5: the closed-mask rule at the Brain's retire op ----


def _linked_actor(brain):
    """ii.xor bound with three born units, unit 2 linking to unit 0 (posed carriers hold links)."""
    n = len(brain.brain._ixn.responses)
    src = GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (0.0,) * n)
    other = GrownUnit(1, (0.1,) * 52, 0.5, 12, -1, (0.0,) * n)
    link = Link(0, 1, 0.5, 0, 5.0, 10.0)
    reader = GrownUnit(2, (0.1,) * 52, 0.5, 12, 1, (0.0,) * n, pre=(link,), depth=1, chain=2)
    ledger, _, actor = _bind(brain, n=3, population=(src, other, reader))
    return ledger, actor


def test_the_brains_retire_op_refuses_a_unit_another_unit_links_to_with_a_row():
    with _private_brain() as (brain, _):
        ledger, actor = _linked_actor(brain)
        assert actor.reader.solved is None
        n = len(_sources())
        row = brain.retire_posed_unit("ii.xor", 0, ledger=ledger)
        assert row["reason"].startswith("closed-mask rule") and row["readers"] == [2]
        (written,) = [r for r in ledger.events() if r.get("kind") == "retire_refused"]
        assert {k: written[k] for k in row} == row
        assert len(_sources()) == n and brain._r2_fault is None
        assert [u.unit_id for u in brain._g9_actors["ii.xor"].units] == [0, 1, 2]
        # leaf first: the reader goes, then its source
        assert brain.retire_posed_unit("ii.xor", 2, ledger=ledger) is None
        assert brain.retire_posed_unit("ii.xor", 0, ledger=ledger) is None
        assert [u.unit_id for u in brain._g9_actors["ii.xor"].units] == [1]
        assert len(_sources()) == n + 2


def test_the_brains_retire_op_refuses_a_linked_unit_of_the_shared_population_with_a_row():
    """r2 (lens A 5, the branch lens B ran as B2): the multi-problem port's shared population,
    ii.xor bound with unit 2 linking to unit 0 and ii.twin joined; the retire of unit 0 writes its
    row."""
    with _port_brain() as (brain, _):
        ledger, _ = _linked_actor(brain)
        _bind_b(brain)
        assert brain._g9_population is not None
        n = len(_sources())
        row = brain.retire_posed_unit("ii.xor", 0, ledger=ledger)
        assert row["reason"].startswith("closed-mask rule") and row["readers"] == [2]
        (written,) = [r for r in ledger.events() if r.get("kind") == "retire_refused"]
        assert {k: written[k] for k in row} == row and len(_sources()) == n


class _Read(Exception):
    """Raised by the spy below: the retire op asked the grower's helper for its readers."""


def test_the_brains_retire_op_reads_links_through_the_growers_one_helper(monkeypatch):
    """r2 (lens A 5 = B1): one implementation of the rule, read strictly (a unit's `pre`, never a
    default): the retire op calls `grower._retire_readers` over its carrier."""
    from test_g3_generated_growth_admission import _actor, _brain_stub

    from snn_data_lake.engine.brain import Brain

    def spy(segment, ids):
        raise _Read([u.unit_id for u in segment], list(ids))

    monkeypatch.setattr(grower, "_retire_readers", spy)
    with pytest.raises(_Read) as got:
        Brain.retire_posed_unit(_brain_stub({"p": _actor()}), "p", 1, ledger=SimpleNamespace())
    assert got.value.args == ([1], [1])


# ---- the two SILENCING_SITES rows (flipped in the build commit, with the reds above) ----


def test_the_taught_retire_rows_and_the_brains_retire_op_enforce_the_rule():
    assert cascade.SILENCING_SITES["growth/grower.py::taught trial unit_retire"] is True
    assert cascade.SILENCING_SITES["engine/brain.py::retire_posed_unit"] is True
