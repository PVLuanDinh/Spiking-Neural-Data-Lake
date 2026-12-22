"""G10 rung C alpha route (DESIGN specs/022-unified-brain-arc/evidence/
g10-composition-alpha-route-DESIGN-1206.md r1, A+B confirmed 1404bca4 for build): a composite actor
Q reads its two parts' SELECTED answers, delivered by the door at the pinned offsets (2, 2)
inside its window-12 target unit. Reds of r1 sections 1-4 and 10. Fixtures only; no live path,
no claim (r1 section 9)."""

import copy
import inspect

import pytest
from test_g9_posed_actor import _bind, _episode
from test_r2_replay_hydration import _private_brain

from snn_data_lake.growth import grown_code
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import (
    COMPOSITE_OFFSETS,
    COMPOSITE_SCHEMA,
    PosedRefused,
    composite_sources,
)

PARTS = ["ii.xor", "ii.twin"]
Q = "c1d"


def _q_factory(brain, *, w_target=0.0, w_other=0.0, unit_id=40, threshold=0.5):
    """Q's factory: one constructed window-12 unit, rows from every keyed source (L1, r1 Q1): the
    two parts' GOAL rows at w_target, every other keyed row at w_other; own-label sources carry no
    row. Frozen input zero, so b(t) = 0 (the gate's setting)."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout.posed_problem import unit_rows

    labels = tuple(brain.brain._ixn.responses)
    unit = GrownUnit(unit_id, (0.0,) * 52, threshold, 12, 1, (0.0,) * len(labels))
    keyed = composite_sources(PARTS, labels)
    return {
        "problem_id": Q,
        "labels": list(labels),
        "seed": 0,
        "arm": "RSTDP_BRAIN",
        "population_origin": "constructed",
        "units": unit_rows((unit,)),
        "birth_rows": [],
        "w_feed": [[0.0] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": {s: 1 for s in (*labels, *keyed)},
        "attachments": [
            {
                "source": s,
                "target": unit_id,
                "sign": 1,
                "weight": float(w_target if s.endswith(":GOAL") else w_other),
                "delay": 0,
                "receipt": "3" * 64,
            }
            for s in keyed
        ],
        "out_eligible": [[True] * len(labels)],
        "composite": {"parts": list(PARTS), "offsets": list(COMPOSITE_OFFSETS)},
    }


def _three(brain, **kw):
    _, _, a = _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
    _, _, b = _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
    brain.bind_part_d_reader(_q_factory(brain, **kw))
    assert brain._r2_fault is None
    return a, b, brain._g9_actors[Q]


def _read_episode():
    from snn_data_lake.readout.taught_problems import Turn

    return tuple(Turn(t.text, t.role, None) for t in _episode())


def _masks(actor):
    return {
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * len(actor.port.rows),
        "return_neutered": False,
    }


def _part_events(brain, a, b):
    """One teach event per part; returns their event ids and the answers they SELECTED."""
    out = []
    for actor in (a, b):
        answer = brain.learn_part_d_episode(
            actor.factory["problem_id"], _episode(), **_masks(actor)
        )
        out.append((actor.last_event_id, answer))
    return out


def _captured_sources(monkeypatch, brain):
    rows = []
    real = brain._append_learner_event

    def capture(kind, payload):
        if kind == "posed_problem":
            rows.append(payload["source"])
        return real(kind, payload)

    monkeypatch.setattr(brain, "_append_learner_event", capture)
    return rows


# ---- port level: offsets, shifts, code pins (r1 sections 1-3) ----


def _port_unit(w):
    """A planted window-12 unit (frozen input 0, threshold 1.0 = theta) behind a two-source port."""
    from snn_data_lake.growth.grown_code import GrownReturnPort, GrownUnit

    unit = GrownUnit(0, (0.0,), 1.0, 12, 1, (0.0,))
    birth = {
        0: {
            "origin": "constructed",
            "unit_id": 0,
            "sign": 1,
            "w_in": [0.0],
            "threshold": 1.0,
            "window": 12,
        }
    }
    sources = ("A:GOAL", "B:GOAL", "A:GREET")
    rows = [
        {
            "source": s,
            "target": 0,
            "sign": 1,
            "weight": float(w if s.endswith("GOAL") else 0.0),
            "delay": 0,
            "receipt": "4" * 64,
        }
        for s in sources
    ]
    rule = {k: 1.0 for k in ("lr", "a_plus", "a_minus", "tau_plus", "tau_minus", "tau_e")}
    port = GrownReturnPort((unit,), birth, sources, dict.fromkeys(sources, 1), rows, rule)
    return port, unit


def _fires_at(port, unit, delivered, start=0.0):
    aff = port.context((unit,), start, delivered=delivered)
    return grown_code.latency(unit, (), 8.0, afferents=aff)


def test_r_offset_exact_a_delivered_offset_reads_exactly_its_value_at_a_large_clock():
    """R-OFFSET-EXACT: the context entry is the offset itself, byte for byte, at a clock of 2^40
    (never start + offset - start)."""
    port, unit = _port_unit(0.8)
    start = float(2**60)  # float spacing 256 here: start + 2 rounds back to start
    aff = port.context((unit,), start, delivered=[["A:GOAL", 2], ["B:GOAL", 2]])
    assert aff[0] == [(2.0, 0.8), (2.0, 0.8)]
    assert (start + 2) - start != 2.0  # the rounding the relative form avoids


@pytest.mark.parametrize("da", (-1, 0, 1))
@pytest.mark.parametrize("db", (-1, 0, 1))
def test_r_shift_the_planted_witness_holds_at_all_nine_shifts_of_the_pin(da, db):
    """R-SHIFT (r1 section 2): w_G = 0.8 (inside 0.657-1.098): both GOAL arrivals fire the unit at
    the step after the later one; one arrival alone never fires, at every +/-1 shift of (2, 2)."""
    port, unit = _port_unit(0.8)
    a, b = COMPOSITE_OFFSETS[0] + da, COMPOSITE_OFFSETS[1] + db
    assert _fires_at(port, unit, [["A:GOAL", a], ["B:GOAL", b]]) == max(a, b) + 1
    assert _fires_at(port, unit, [["A:GOAL", a]]) is None
    assert _fires_at(port, unit, [["B:GOAL", b]]) is None
    assert _fires_at(port, unit, [["A:GREET", a], ["B:GOAL", b]]) is None


def test_r_code_pins_psp_drive_and_latency_lines_behave_as_the_gate_assumed():
    """R-CODE-PINS (r1 section 3; grown_code.py _psp/_drive/latency): an arrival adds nothing at
    its own step (fires at step 3, not 2); an arrival at the window's last step (12) never fires."""
    port, unit = _port_unit(0.8)
    assert grown_code._psp(0.0, 8.0) == 0.0 and grown_code._psp(-1.0, 8.0) == 0.0
    assert _fires_at(port, unit, [["A:GOAL", 2], ["B:GOAL", 2]]) == 3
    assert _fires_at(port, unit, [["A:GOAL", 12], ["B:GOAL", 12]]) is None
    assert _fires_at(port, unit, [["A:GOAL", 11], ["B:GOAL", 11]]) == 12


def test_a_delivered_source_the_port_does_not_know_is_refused():
    port, unit = _port_unit(0.8)
    for bad in (
        [["C:GOAL", 2]],
        [["A:GOAL", 0]],
        [["A:GOAL", 2.0]],
        [["A:GOAL", 2], ["A:GOAL", 3]],
    ):
        with pytest.raises(ValueError, match="delivered packets"):
            port.context((unit,), 0.0, delivered=bad)


# ---- the door (r1 sections 1, 4, 10) ----


def test_r_part_missing_a_composite_event_without_its_recorded_part_answers_is_refused(monkeypatch):
    """R-PART-MISSING: no part events, an unknown event, a part event of the wrong problem, events
    in the wrong part order and a caller-supplied `delivered` are each refused before any append."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        (ea, _), (eb, _) = _part_events(brain, a, b)
        rows = _captured_sources(monkeypatch, brain)
        for part_events in (None, ["nope", eb], [eb, ea], [ea, ea]):
            with pytest.raises(PosedRefused):
                brain.learn_part_d_episode(Q, _episode(), part_events=part_events, **_masks(q))
            brain._r2_fault = None
        value = {
            "op": "teach",
            "problem_id": Q,
            "turns": [[t.text, t.role, t.label] for t in _episode()],
            "shifted_label": None,
            "part_events": [ea, eb],
            "delivered": [["ii.xor:GOAL", 2], ["ii.twin:GOAL", 2]],
            **_masks(q),
        }
        with pytest.raises(PosedRefused):
            brain._g9_apply_source(value)
        assert rows == []


def test_r_no_expected_label_the_delivered_answer_is_the_label_each_part_selected(monkeypatch):
    """R-NO-EXPECTED-LABEL (r1 item 5): planted, part A's readout selects ARM on an episode taught
    GOAL; the composite event's journaled `delivered` names ii.xor:ARM. Static: the door's fill and
    the answer record read no turn, label or shift field."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        monkeypatch.setattr(type(a.reader.learner), "respond", lambda self, features: "ARM")
        (ea, ans_a), (eb, ans_b) = _part_events(brain, a, b)
        assert ans_a == "ARM" and _episode()[-1].label != "ARM"
        rows = _captured_sources(monkeypatch, brain)
        brain.learn_part_d_episode(Q, _episode(), part_events=[ea, eb], **_masks(q))
        import json

        row = json.loads(rows[-1])
        assert ans_b == "ARM"  # the class-level plant answers ARM for every reader
        assert row["delivered"] == [["ii.xor:ARM", 2], ["ii.twin:ARM", 2]]
    from snn_data_lake.engine.brain import Brain

    for fn in (Brain._g9_composite_fill, Brain._g9_record_answer):
        src = inspect.getsource(fn).split('"""', 2)[-1]
        assert not any(w in src for w in ('"turns"', "shifted_label", ".label", "[2]"))


def test_r_delivery_replay_applies_the_recorded_fill_and_never_the_answer_book(monkeypatch):
    """R-DELIVERY-REPLAY (P4b): the replay body never calls the door's fill; a restored copy that
    re-applies Q's RECORDED value reads identically after the answer book is planted to differ."""
    from snn_data_lake.engine.brain import Brain

    assert "_g9_composite_fill" not in inspect.getsource(Brain._g9_replay_event)
    with _private_brain() as (brain, _):
        a, b, q = _three(brain, w_target=0.8)
        (ea, _), (eb, _) = _part_events(brain, a, b)
        before = q.state_dict()
        rows = _captured_sources(monkeypatch, brain)
        live = brain.read_part_d_episode(Q, _read_episode(), part_events=[ea, eb], **_masks(q))
        import json

        value = json.loads(rows[-1])
        brain._g9_answers[ea] = (PARTS[0], "EXPLORE")  # planted: the book now says otherwise
        copy_ = posed_problem.PosedActor.restore(
            before, brain._g9_birth_records(), brain._reservoir_of
        )
        assert copy_._effect(value, event_id="replay-check") == live
        assert value["delivered"][0][0] != "ii.xor:EXPLORE"


def test_the_ruling_h_amendment_a_judged_composite_read_sees_only_its_delivered_packets():
    """r1 section 4: a judged (read_v 2) composite read starts cold: a planted queued arrival does
    not reach it, the delivered GOAL pair does, and the port is left as found."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain, w_target=0.0)
        port = q.port
        k = next(i for i, r in enumerate(port.rows) if r["source"] == "ii.xor:GOAL")
        port.pending.append((k, q.clock + 2.0))  # planted carry from an earlier event
        held = copy.deepcopy(port.state_dict())
        value = {
            "op": "read",
            "read_v": 2,
            "problem_id": Q,
            "turns": [[t.text, t.role, None] for t in _episode()],
            "shifted_label": None,
            "part_events": ["x", "y"],
            "delivered": [["ii.xor:GOAL", 2], ["ii.twin:GOAL", 2]],
            **_masks(q),
        }
        seen = []
        real = port.context

        def spy(*args, **kwargs):
            out = real(*args, **kwargs)
            seen.append(out)
            return out

        port.context = spy
        q._effect(value, event_id="h-check")
        del port.context
        kb = next(i for i, r in enumerate(port.rows) if r["source"] == "ii.twin:GOAL")
        assert seen[-1][40] == [(2.0, port.weights[k]), (2.0, port.weights[kb])]
        assert port.state_dict() == held


def test_a_composite_held_read_is_the_parts_cold_held_answers_delivered():
    """r1 section 4: compose_held_read reads each part cold (learning off) and delivers those
    answers; a composite held read without parts is refused."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        turns = [[t.text, t.role, None] for t in _episode()]
        got = {}
        real = q.read_held

        def spy(t, **kw):
            got.update(kw)
            return real(t, **kw)

        q.read_held = spy
        brain.compose_held_read(Q, [turns, turns], turns)
        del q.read_held
        assert got["parts"] == [a.read_held(turns), b.read_held(turns)]
        with pytest.raises(PosedRefused):
            q.read_held(turns)


def test_gate_10_refuses_posed_diagnosis_on_a_composite_actor():
    """A+B Q4 (fail-closed): no composite gate-10 key, so posed_keys refuses."""
    with _private_brain() as (brain, _):
        _, _, q = _three(brain)
        with pytest.raises(PosedRefused, match="composite"):
            q.posed_keys([[(t.text, t.role, None) for t in _episode()]])


def test_a_non_composite_actor_refuses_delivered_and_keeps_its_schema():
    with _private_brain() as (brain, _):
        a, _, _ = _three(brain)
        assert a.state_dict()["schema"] == "g9.posed.actor.v1"
        with pytest.raises(PosedRefused):
            brain.learn_part_d_episode(PARTS[0], _episode(), part_events=["x", "y"], **_masks(a))


# ---- carriers and the one-way door (r1 sections 8 and 10) ----


def test_a_composite_carrier_round_trips_under_its_own_schema():
    with _private_brain() as (brain, _):
        _, _, q = _three(brain, w_target=0.8)
        saved = q.state_dict()
        assert saved["schema"] == COMPOSITE_SCHEMA
        back = posed_problem.PosedActor.restore(
            saved, brain._g9_birth_records(), brain._reservoir_of
        )
        assert back.state_dict() == saved
        wrong = {**saved, "schema": "g9.posed.actor.v1"}
        with pytest.raises(PosedRefused):
            posed_problem.PosedActor.restore(wrong, brain._g9_birth_records(), brain._reservoir_of)


def _older_posed(sha="1404bca4"):
    import subprocess
    import sys
    import types
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    src = subprocess.run(
        ["git", "show", f"{sha}:src/snn_data_lake/readout/posed_problem.py"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    mod = types.ModuleType("_posed_before_alpha")
    mod.__dict__["__package__"] = "snn_data_lake.readout"
    sys.modules[mod.__name__] = mod
    exec(compile(src, "posed_problem@" + sha, "exec"), mod.__dict__)
    return mod


def test_r_composite_door_an_older_build_refuses_composite_rows_by_exact_field_set():
    """R-COMPOSITE-DOOR (r1 item 6): the build before the route (1404bca4) refuses a composite
    bind (factory fields), a composite pose (pose fields) and a composite carrier (schema check)."""
    old = _older_posed()
    with _private_brain() as (brain, _):
        f = _q_factory(brain)
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": f})
        with pytest.raises(old.PosedRefused, match="pose fields"):
            old.posed_source(
                {
                    "op": "teach",
                    "problem_id": Q,
                    "turns": [[t.text, t.role, t.label] for t in _episode()],
                    "shifted_label": None,
                    "neuron_mask": [True],
                    "return_mask": [True],
                    "return_neutered": False,
                    "part_events": ["x", "y"],
                    "delivered": [["ii.xor:GOAL", 2], ["ii.twin:GOAL", 2]],
                }
            )
        a, b, q = _three(brain)
        # owed line (c): the older build's restore checks the schema string FIRST (posed_problem.py
        # at 1404bca4, PosedActor.restore: `saved["schema"] == ...` -> "complete actor carrier"),
        # so an unknown schema raises before any actor is staged: nothing is restored
        with pytest.raises(old.PosedRefused, match="complete actor carrier"):
            old.PosedActor.restore(q.state_dict(), brain._g9_birth_records(), brain._reservoir_of)


def test_delivered_rows_are_the_only_rows_r_stdp_pairs_on_a_composite_teach(monkeypatch):
    """The learnability path (r1 section 7): on a composite teach whose delivered pair fires the
    unit (every keyed row planted at 0.8), eligibility is non-zero on exactly the two delivered
    rows, and no row outside them changes weight.
    DATED AMENDMENT (2026-12-06, eligibility row r1): the trace is consumed inside the event and
    zeroed after it, so it is read at the reward step (`reward_deltas`), and is empty after."""
    seen = []
    real = grown_code.reward_deltas

    def spy(e, d, lr):
        seen.append({k for k, v in e.items.items() if v != 0.0})
        return real(e, d, lr)

    monkeypatch.setattr(grown_code, "reward_deltas", spy)
    with _private_brain() as (brain, _):
        a, b, q = _three(brain, w_target=0.8, w_other=0.8)
        (ea, ans_a), (eb, ans_b) = _part_events(brain, a, b)
        before = list(q.port.weights)
        seen.clear()
        brain.learn_part_d_episode(Q, _episode(), part_events=[ea, eb], **_masks(q))
        q = brain._g9_actors[Q]
        hit = {
            k
            for k, r in enumerate(q.port.rows)
            if r["source"] in (f"{PARTS[0]}:{ans_a}", f"{PARTS[1]}:{ans_b}")
        }
        assert len(hit) == 2
        assert seen == [hit]
        assert not q.port.eligibility.items
        assert all(q.port.weights[k] == before[k] for k in range(len(before)) if k not in hit)


# ---- learnability INTENTS (r2 folds, A+B 21:12Z): the polytope and the two starts ----


def test_the_polytope_reads_r1s_symmetric_interval_and_both_starts_fail_it():
    """INTENTS section 3: on the symmetric slice with w_R = 0 the polytope is r1's 0.657-1.098; the
    two pinned starts S-high (all 0.80: GR fires) and S-low (all 0.40: GG does not fire) are each
    OUTSIDE, with exactly those failures, so learning has to move both."""
    from snn_data_lake.readout.posed_problem import composite_polytope_misses as misses

    assert misses((0.66, 0.66, 0.0, 0.0)) == [] and misses((1.09, 1.09, 0.0, 0.0)) == []
    assert misses((0.65, 0.65, 0.0, 0.0)) and misses((1.10, 1.10, 0.0, 0.0))
    high = {k[0] for k in misses((0.80, 0.80, 0.80, 0.80))}
    assert "GR silent" in high and "RG silent" in high and "GG fires" not in high
    low = {k[0] for k in misses((0.40, 0.40, 0.40, 0.40))}
    assert low == {"GG fires"}
    assert misses((0.80, 0.70, 0.0, 0.0)) == []  # an asymmetric point counts


# ---- piece 2, R-PART-CHANGE (design sec 12 intents, 9b191120) ----


def _grower_ledger():
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
    from snn_data_lake.substrate import home

    return Ledger(home.knowledge_path(), BudgetValues(52, None))


def _three_born_a(brain):
    """Part A born (a retire needs born units), part B constructed, Q composite."""
    _, _, a = _bind(brain, problem_id=PARTS[0], first=0, origin="born")
    _, _, b = _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
    brain.bind_part_d_reader(_q_factory(brain))
    assert brain._r2_fault is None
    return a, b, brain._g9_actors[Q]


def _part_plant(actor, changed=None):
    """A part's held read, planted: right on even items of its first teach epoch, a fixed wrong
    label (EXPLORE) on odd ones; `changed` = an odd item that answers MEMORY instead (wrong to
    wrong, so the part's own retire guard loses no right item, yet the composite probe sees it)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    pid = actor.factory["problem_id"]
    (epoch,) = PROBLEMS[pid].teach_epochs(actor.factory["seed"], 1)
    index = {tuple(t.text for t in ep): (i, ep[-1].label) for i, ep in enumerate(epoch)}

    def read_held(turns, **kw):
        i, label = index[tuple(t[0] for t in turns)]
        if i % 2 == 0:
            return label
        return "MEMORY" if i == changed else "EXPLORE"

    return read_held


def _solved_and_planted(brain, q, a, b):
    """Both parts and then Q solved THROUGH THE DOOR (the composite's solve row records the
    baseline); parts' held reads planted; Q's held read planted as a join of the delivered answers
    (the red's object is the check wiring; the delivery path is piece 1's red)."""
    for part in (a, b):
        part.read_held = _part_plant(part)
        brain._g9_apply_source({"op": "solved", "problem_id": part.factory["problem_id"]})
    q.read_held = lambda turns, parts=None, **kw: "+".join(parts)
    brain._g9_apply_source({"op": "solved", "problem_id": Q})
    q = brain._g9_actors[Q]
    assert q.reader.solved is not None and q.factory["composite_solved"]["probe"]
    return q


def test_r_part_change_digest_moves_with_a_part_and_only_then():
    with _private_brain() as (brain, _):
        a, _, q = _three(brain)
        first = brain.composite_held_digest(Q)
        assert brain.composite_held_digest(Q) == first
        own = q.held_digest()
        a.held_digest = lambda: "planted part change"
        assert q.held_digest() == own
        assert brain.composite_held_digest(Q) != first
        del a.held_digest
        assert brain.composite_held_digest(Q) == first


@pytest.mark.parametrize("changed", [1, None])
def test_r_part_change_a_part_retire_that_changes_a_composite_answer_is_refused(
    monkeypatch, changed
):
    real = posed_problem.PosedActor.retired

    def retired(self, value, births):
        copy_ = real(self, value, births)
        copy_.read_held = _part_plant(copy_, changed=changed)
        return copy_

    monkeypatch.setattr(posed_problem.PosedActor, "retired", retired)
    with _private_brain() as (brain, _):
        a, b, q = _three_born_a(brain)
        _solved_and_planted(brain, q, a, b)
        ledger = _grower_ledger()
        row = brain.retire_posed_unit(PARTS[0], 0, ledger=ledger)
        units = [u.unit_id for u in brain._g9_actors[PARTS[0]].units if u.active]
        if changed is not None:
            assert row["reason"] == "composite held items changed"
            assert row["composite"] == Q and row["changed"] and row["retention_loss_found"] == []
            assert 0 in units
            assert any(
                r.get("kind") == "retire_refused" and r.get("composite") == Q
                for r in ledger.events()
            )
        else:
            assert row is None
            assert brain._r2_fault is None


def test_r_part_change_mutant_without_the_check_the_planted_change_retires(monkeypatch):
    real = posed_problem.PosedActor.retired

    def retired(self, value, births):
        copy_ = real(self, value, births)
        copy_.read_held = _part_plant(copy_, changed=1)
        return copy_

    monkeypatch.setattr(posed_problem.PosedActor, "retired", retired)
    with _private_brain() as (brain, _):
        a, b, q = _three_born_a(brain)
        _solved_and_planted(brain, q, a, b)
        monkeypatch.setattr(type(brain), "_g9_solved_composites_of", lambda self, pid: [])
        assert brain.retire_posed_unit(PARTS[0], 0, ledger=_grower_ledger()) is None


def test_r_part_change_loss_found_a_baseline_answer_already_changed_live_is_reported(monkeypatch):
    """Ruling F's finding line, on the composite: the live probe before the retire already differs
    from the solve row's baseline -> refused, with retention_loss_found."""
    real = posed_problem.PosedActor.retired

    def retired(self, value, births):
        copy_ = real(self, value, births)
        copy_.read_held = _part_plant(copy_)
        return copy_

    monkeypatch.setattr(posed_problem.PosedActor, "retired", retired)
    with _private_brain() as (brain, _):
        a, b, q = _three_born_a(brain)
        _solved_and_planted(brain, q, a, b)
        b.read_held = _part_plant(b, changed=1)  # a part's answer moved after the composite's solve
        row = brain.retire_posed_unit(PARTS[0], 0, ledger=_grower_ledger())
        assert row["reason"] == "composite held items changed" and row["retention_loss_found"]


def test_r_part_change_no_solve_baseline_refuses():
    with _private_brain() as (brain, _):
        a, b, q = _three_born_a(brain)
        q.reader.solved = q.reader.line_stamp()  # marked solved with no solve row: no baseline
        row = brain.retire_posed_unit(PARTS[0], 0, ledger=_grower_ledger())
        assert row["reason"] == "no solve baseline" and row["composite"] == Q


def test_a_composite_with_an_unsolved_part_is_never_marked_solved_naming_the_part():
    """The solved rule (A+B 21:46Z): every part solved at that moment; teaching stays allowed."""
    with _private_brain() as (brain, _):
        a, _, q = _three(brain)
        brain._g9_apply_source({"op": "solved", "problem_id": PARTS[0]})
        with pytest.raises(PosedRefused, match=r"COMPOSITE_PARTS_UNSOLVED: \['ii.twin'\]"):
            brain._g9_apply_source({"op": "solved", "problem_id": Q})
        assert q.reader.solved is None and "composite_solved" not in q.factory
        brain._g9_apply_source({"op": "solved", "problem_id": PARTS[1]})
        brain._g9_apply_source({"op": "solved", "problem_id": Q})
        base = brain._g9_actors[Q].factory["composite_solved"]
        assert set(base["parts"]) == set(PARTS)
        assert all(
            r == {"solved": True, "digest": brain._g9_actors[p].held_digest()}
            for p, r in base["parts"].items()
        )


def test_owed_plain_teaching_on_a_solved_part_is_refused_and_the_digest_holds():
    """A's owed red (21:46Z), posed leg: a solved part takes no posed teach (G9_SOLVED_FROZEN), so
    the composite digest is unchanged. The chat / sleep / bout legs stay owed (they teach the chat
    learner, not the posed actor; named in the design's owed lines)."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        for p in (*PARTS, Q):
            brain._g9_apply_source({"op": "solved", "problem_id": p})
        first = brain.composite_held_digest(Q)
        with pytest.raises(PosedRefused, match="G9_SOLVED_FROZEN"):
            brain.learn_part_d_episode(PARTS[0], _episode(), **_masks(a))
        assert brain.composite_held_digest(Q) == first


def test_r_composite_part_trial_is_refused_under_a_solved_composite_only():
    with _private_brain() as (brain, _):
        _, _, q = _three(brain)
        brain._g9_trial_open(PARTS[0])  # unsolved composite: opens
        brain._g9_trial_discard()
        q.reader.solved = q.reader.line_stamp()
        with pytest.raises(PosedRefused, match="COMPOSITE_PART_TRIAL"):
            brain._g9_trial_open(PARTS[0])
        assert brain._g9_trial is None


def test_the_composite_probe_is_read_only():
    import json

    with _private_brain() as (brain, _):
        _three(brain)

        def states():
            return json.dumps(
                {p: a.state_dict() for p, a in brain._g9_actors.items()},
                sort_keys=True,
                default=repr,
            )

        before = states()
        first = brain._g9_composite_probe(Q, {})
        assert len(first) > 0
        assert states() == before
        assert brain._g9_composite_probe(Q, {}) == first
