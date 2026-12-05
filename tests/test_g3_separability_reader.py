"""The grown-segment separability reader (DRAFT, specs/022-unified-brain-arc/evidence/
g3-separability-reader-DRAFT-1205.md, A+B decided): reds R1-R8, lake bytes, E built on the
real teach path, the NACA rule, the G3 disposition rule. Fixture seed 9900 only (C16's control
seed); stack OFF throughout."""

import dataclasses
import hashlib
import pickle
from unittest import mock

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import _chat_context

SEED = 9900


def _arm(problem="c1d", hold=False):
    learner = tp.canonical_incumbent(SEED)
    learner.stack = None
    return gc.ArmLearner(learner, tp.PROBLEMS[problem], SEED, hold_outputs=hold)


def _witness():
    return gc.c16_units(_arm(), "WITNESS", "c1d")


def _bytes(learner):
    return hashlib.sha256(pickle.dumps(cc._detached_copy(learner))).hexdigest()


def _only_column(arm, label):
    k = arm.learner.responses.index(label)
    n = len(arm.learner.responses)
    arm.learner._g9_context["out_eligible"] = [[j == k for j in range(n)] for _ in arm.segment]


def test_r1_separable_but_unlearned_reads_separable_and_mutates_nothing():
    arm = _arm()
    # the frozen code alone is inseparable
    assert cc.diagnose(arm.learner, arm.texts, arm.labels).kind == "CAPACITY"
    arm._install(_witness())
    right = sum(arm.learner.route_text(t) == y for t, y in zip(arm.texts, arm.labels, strict=True))
    assert right <= len(arm.texts) // 2  # untaught: reads at most half
    before = _bytes(arm.learner)
    assert arm.diagnose() == "SEPARABLE"
    assert arm.last_diagnosis.separator.reads == list(arm.labels)
    assert _bytes(arm.learner) == before
    log = arm.last_diagnosis.log
    assert log["reader_config"] == {"stack": "OFF"} and log["bounds"] == "span+cone"
    assert log["solver"].startswith("scipy ") and len(log["return_rows_digest"]) == 64


def test_r2_planted_inseparable_reads_capacity_never_separable():
    arm = _arm()
    arm._install(gc.c16_units(arm, "INCAPABLE", "c1d"))
    assert arm.diagnose() == "CAPACITY"


def test_r3_held_outputs_sham_read_unresolved():
    arm = _arm(hold=True)
    arm._install(_witness())
    assert arm.diagnose() == "UNRESOLVED"


@pytest.mark.parametrize(("sign", "kind"), [(1, "SEPARABLE"), (-1, "UNRESOLVED")])
def test_r3_dales_sign_binds(sign, kind):
    """One witness unit, its output eligible on GOAL only: as E it separates; as I (out <= 0)
    it cannot."""
    first, second = _witness()
    arm = _arm()
    arm._install([dataclasses.replace(first, sign=sign), dataclasses.replace(second, active=False)])
    _only_column(arm, "GOAL")
    assert arm.diagnose() == kind


def _twin_with_held_unit():
    arm = _arm("ii.twin", hold=True)
    arm._install(_witness()[:1])
    return arm


def test_r3_a_separator_outside_the_span_is_not_found():
    """ii.twin is frozen-separable; with E stubbed to zero (marked stub: the span collapses to
    w0) and outputs held, nothing moves, so the reader must not find one."""
    assert _twin_with_held_unit().diagnose() == "SEPARABLE"
    arm = _twin_with_held_unit()
    with mock.patch.object(cc, "_eligibility_rows", lambda *a: 0 * REAL_ROWS(*a)):  # STUB
        assert arm.diagnose() == "UNRESOLVED"


REAL_ROWS = cc._eligibility_rows


def test_r3_a_separator_outside_the_cone_is_not_found_and_naca_drops_only_the_cone():
    """E negated (marked stub): the span is the same, the cone points the wrong way. With the
    cone it reads UNRESOLVED; with a NACA object present only the span is used: SEPARABLE."""
    arm = _twin_with_held_unit()
    with mock.patch.object(cc, "_eligibility_rows", lambda *a: -REAL_ROWS(*a)):  # STUB
        assert arm.diagnose() == "UNRESOLVED"
        arm.learner.naca = object()
        assert arm.diagnose() == "SEPARABLE"
        assert arm.last_diagnosis.log["bounds"] == "span only (NACA present)"


def test_the_g3_learner_has_no_naca():
    assert tp.canonical_incumbent(SEED).naca is None


def test_each_e_row_is_the_eligibility_the_real_teach_call_leaves():
    arm = _arm()
    learner = arm.learner
    for text, label in list(zip(arm.texts, arm.labels, strict=True))[:6]:
        code = learner.encode(gc.text_features(text, learner.n_in))
        k = learner.responses.index(label)
        (row,) = REAL_ROWS(learner, k, [code])
        taught = cc._detached_copy(learner)
        taught.learn_turn(text, None, feedback=label)
        if taught._last[0] != k:  # a wrong answer deposits on pred last: target-only deposit
            taught = cc._detached_copy(learner)
            taught._deposit(k, code, +1.0)
        assert taught._last[0] == k and list(row) == taught._last[1]


def test_r4_the_frozen_path_is_unchanged():
    assert cc.diagnose(_arm("ii.twin").learner, *_texts("ii.twin")).kind == "SEPARABLE"
    assert cc.diagnose(_arm("ii.xor").learner, *_texts("ii.xor")).kind == "CAPACITY"
    with mock.patch.object(cc, "grown_separator", side_effect=AssertionError("branch 3 only")):
        cc.diagnose(_arm("ii.twin").learner, *_texts("ii.twin"))


def _texts(problem):
    arm = _arm(problem)
    return arm.texts, arm.labels


def test_r6_a_shadow_segment_or_queue_is_refused():
    arm = _arm()
    arm._install(_witness())
    taught = (arm.texts, arm.labels)
    with pytest.raises(ValueError, match="shadow"):
        cc.diagnose(arm.learner, *taught, units=arm.segment[:1], afferents={}, taught=taught)
    with pytest.raises(ValueError, match="shadow"):
        cc.diagnose(
            arm.learner,
            *taught,
            units=arm.segment,
            afferents={10**9: [(1.0, 1.0)]},
            taught=taught,
        )


def test_r8_outputs_held_at_non_zero_values_read_by_the_lp_margin():
    """The one unit's GOAL output held at 0.1: separable with margin ~0.008, which a fixed
    margin of 1.0 would have refused."""
    first, second = _witness()
    arm = _arm(hold=True)
    k = arm.learner.responses.index("GOAL")
    out = tuple(0.1 if j == k else 0.0 for j in range(len(arm.learner.responses)))
    arm._install([dataclasses.replace(first, out=out), dataclasses.replace(second, active=False)])
    assert arm.diagnose() == "SEPARABLE"
    assert 0 < arm.last_diagnosis.log["margin"] < 1.0


def test_g3_arms_carry_an_empty_return_port():
    arm = _arm()
    arm._install(_witness())
    assert all(rows == [] for _, rows in arm.learner._g9_context["afferents"])


# ---- R5 / R7: LEARNING_RULE_DEFICIT after an admission; only the terminal label moves ----
def _capped(tmp_path, name, reader=None):
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger

    arm = _arm(problem="c1d")
    arm._install(_witness())  # the admitted witness (fixture install)
    for neuron in arm.learner.neurons:
        neuron.lr = 0.0  # all plasticity off: frozen weights and grown outputs (both n.lr)
    ledger = Ledger(tmp_path / f"{name}.bin", BudgetValues(first=tp.FIRST_BUDGET, beta=None))
    # one-grower T6c (2026-12-05): the grower's guard 2 refuses a segment with no birth rows, so the
    # fixture's installed witness is journaled the way an admitted batch is (births, then its spend)
    from snn_data_lake.growth.growth_loop import make_admission
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

    pid, units = arm.problem.id, list(arm.segment)
    labels, _ticket = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=arm.seed,
    )(units, pid, 0, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit)
    ledger.open_problem(pid, arm.problem.n_teach_codes(arm.seed))
    ledger.record_units(units, list(labels), pid, 0)
    ledger.record_spend(pid, len(units), evals=0)
    patch = mock.patch.object(cc, "grown_separator", reader or cc.grown_separator)
    with patch:
        out = gc.run_arm("TARGETED", arm, ledger, source=lambda n: [], epochs=1)
    return arm, ledger.ledger(arm.problem.id), out


def test_r5_and_r7(tmp_path):
    from snn_data_lake.growth.growth_loop import A_MAX

    arm, rec, out = _capped(tmp_path, "new")

    def pre_reader(*a, **k):
        return None, {"why": "pre-reader"}

    old_arm, old_rec, old_out = _capped(tmp_path, "old", reader=pre_reader)
    kinds = [r["kind"] for r in arm.readings]
    # R5: the opening DATA check, then A_MAX idle turns and the terminal one
    assert kinds == ["SEPARABLE"] * (A_MAX + 2)
    assert len(arm.attempts) == len(old_arm.attempts) == A_MAX
    assert [a["reads"] for a in arm.attempts] == [a["reads"] for a in old_arm.attempts]  # R7
    assert old_rec.state == "UNRESOLVED"
    assert rec.state == out["state"] == "LEARNING_RULE_DEFICIT"
    # 2.8 unchanged; "admitted" = the disclosure-only admitted-unit count (not a 2.8 field)
    assert (
        set(out) - {"admitted"}
        == set(old_out) - {"admitted"}
        == {"solved", "future_solved", "size", "state"}
    )
    # (B, 23:13Z): the disclosure field cannot vanish or change form unseen
    for o in (out, old_out):
        assert type(o["admitted"]) is int and o["admitted"] >= 0
    assert gc.disposition(out, arm) == {
        "disposition": "LEARNING_RULE_DEFICIT",
        "reader_config": {"stack": "OFF"},
        "counts_toward_claim": False,
    }


def test_the_deficit_counts_only_if_every_idle_turn_read_separable():
    class Arm:
        kinds = ("SEPARABLE", "UNRESOLVED", "SEPARABLE", "SEPARABLE")
        terminal_readings = [{"kind": k, "size": 2} for k in kinds]

    assert gc.disposition({"state": "LEARNING_RULE_DEFICIT"}, Arm)["disposition"] == "UNRESOLVED"
    Arm.terminal_readings = [{"kind": "SEPARABLE", "size": 0}] * 4
    assert gc.disposition({"state": "LEARNING_RULE_DEFICIT"}, Arm)["disposition"] == (
        "LEARNING_RULE_DEFICIT (frozen-only witness, interim)"
    )
    assert gc.disposition({"state": "UNSOLVED"}, Arm)["disposition"] == "UNSOLVED"


def test_lake_bytes_and_sink_unchanged_after_a_reader_diagnosis_on_a_brain_backed_learner():
    """Point 5 on a REAL Brain's learner (reviewer A): the reader's copies (eligibility rows,
    verification probe) leave the brain's event sink out; the lake's bytes and the learner are
    unchanged, and the sink is never called."""
    import gc as pygc
    from pathlib import Path

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=SEED, persist=True)
        try:
            learner = brain.brain._ixn
            assert learner.event_sink is not None
            stack, learner.stack = learner.stack, None  # the reader runs stack OFF only (point 7)
            fixture = _arm()  # the witness segment, installed on the brain's learner as a fixture
            fixture._install(_witness())
            learner._g9_context = fixture.learner._g9_context
            calls, real = [], learner.event_sink
            learner.event_sink = lambda *a, **k: calls.append(a) or real(*a, **k)
            lake = Path(home.knowledge_path())
            before, state = hashlib.sha256(lake.read_bytes()).hexdigest(), _bytes(learner)
            try:
                d = cc.diagnose(
                    learner,
                    fixture.texts,
                    fixture.labels,
                    units=fixture.segment,
                    afferents=_chat_context(learner)[2],
                    taught=(fixture.texts, fixture.labels),
                )
            finally:
                learner.event_sink, learner.stack, learner._g9_context = real, stack, None
            assert d.kind == "SEPARABLE"
            assert calls == []
            assert hashlib.sha256(lake.read_bytes()).hexdigest() == before
            learner.event_sink = None
            learner.stack, learner._g9_context = None, fixture.learner._g9_context
            assert _bytes(learner) == state
            learner.event_sink, learner.stack, learner._g9_context = real, stack, None
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()
            del brain
            pygc.collect()


def test_a_plain_function_sink_is_not_shared_by_the_readers_copy():
    learner = _arm().learner
    learner.event_sink = learner.teach_sink = lambda *a, **k: None
    probe = cc._detached_copy(learner)
    assert probe.event_sink is None and probe.teach_sink is None and learner.event_sink is not None


def test_disposition_reads_the_terminal_snapshot_not_later_diagnoses(tmp_path):
    """B: a diagnosis after the run (a report, C9) appends a reading but cannot relabel it."""
    arm, _rec, out = _capped(tmp_path, "snap")
    before = gc.disposition(out, arm)
    arm.readings.append({"kind": "UNRESOLVED", "size": 2, "log": {}})
    assert gc.disposition(out, arm) == before
    with pytest.raises(ValueError, match="snapshot"):
        gc.disposition(out, _arm())


def test_the_reader_owns_its_taught_set():
    """B: the span is built on the taught items the caller names; none is refused, and the cone
    follows the taught labels (swapping them on ii.twin turns the cone away: no separator)."""
    arm = _twin_with_held_unit()
    learner, units = arm.learner, arm.segment
    aff = _chat_context(learner)[2]
    with pytest.raises(ValueError, match="taught"):
        cc.diagnose(learner, arm.texts, arm.labels, units=units, afferents=aff)
    with pytest.raises(ValueError, match="taught"):
        cc.diagnose(learner, arm.texts, arm.labels, units=units, afferents=aff, taught=((), ()))
    d = cc.diagnose(
        learner, arm.texts, arm.labels, units=units, afferents=aff, taught=(arm.texts, arm.labels)
    )
    assert d.kind == "SEPARABLE"
    assert arm.diagnose() == "SEPARABLE"  # the arm passes its own teach split
    assert d.log["taught_digest"] == arm.last_diagnosis.log["taught_digest"]
    swap = {
        a: b for a, b in zip(sorted(set(arm.labels)), sorted(set(arm.labels))[::-1], strict=True)
    }
    flipped = tuple(swap[y] for y in arm.labels)
    d = cc.diagnose(
        learner, arm.texts, arm.labels, units=units, afferents=aff, taught=(arm.texts, flipped)
    )
    assert d.kind == "UNRESOLVED"
