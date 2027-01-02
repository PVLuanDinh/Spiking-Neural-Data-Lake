"""SHARED-ADMIT ROW (y) r1 reds (design g10-shared-admit-DESIGN-1207.md secs 6 + 9; A+B
confirmed for build 2026-12-07 08:35Z with B's crash add). An admit on a multi-problem port's shared
population is one staged transaction: stage, silence, staged retention read (held items +
held_out.v1 + composite probe), then row append, install, ticket consumed last.

Fixture disclosure (as test_multi_problem_port_2dii): the fixture learner holds no held item after
one teach, so where a test needs the transaction's held items to hold, the held read is PLANTED
through _plant below (the per-item check answers by a rule; the transaction's own comparison
runs unchanged). held_out.v1 is never planted except in the drive-move red, where the plant is
named."""

import json
import struct
import subprocess
import sys
import types
from pathlib import Path

import pytest
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2di import _bind_b, _two
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused

ROOT = Path(__file__).resolve().parents[1]
#: the last build before this row (the admit field set without population_admit / trial)
OLD = "dca7473f"


def _unit(uid, *, loud=False):
    from snn_data_lake.growth.grown_code import GrownUnit

    return GrownUnit(uid, ((0.1 if loud else 0.001),) * 52, 0.5, 12, 1, (0.0,) * 9)


def _value_and_ticket(brain, pid, unit):
    """The door's admit op in the grower's shape (alpha_retention_port._admit), with only `pid`'s
    own birth rows; returns (value, ticket) without applying."""
    import copy

    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.substrate import home

    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    actor = brain._g9_actors[pid]
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_ASSUMED_PER_MM2,
        seed=9000,
    )
    batch = ledger.next_batch_id()
    labels, ticket = admission(
        (unit,), pid, batch, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit
    )
    ledger.record_units((unit,), labels, pid, batch)
    ledger.record_spend(pid, 1, 1)
    seg = actor.segment_units()
    attachments = copy.deepcopy(actor.factory["attachments"]) + [
        {
            "source": label,
            "target": unit.unit_id,
            "sign": 1,
            "weight": 0.001,  # small: the warm afferent bound stays under threshold
            "delay": 0,
            "receipt": "2" * 64,
        }
        for label in actor.reader.labels
    ]
    value = {
        "op": "admit",
        "problem_id": pid,
        "units": unit_rows((*seg, unit)),
        "birth_rows": [r for r in ledger.birth_records().values() if r["problem_id"] == pid],
        "w_feed": [row + [0.0] for row in actor.segment_feed()],
        "attachments": attachments,
    }
    return value, ticket


def _pop(brain):
    return json.dumps(brain._g9_population.state(), sort_keys=True, default=repr)


def _carriers(brain):
    return json.dumps(brain._g9_carrier_map(brain._g9_actors), sort_keys=True, default=repr)


def _counts(brain):
    return brain.__dict__.get("_g9_shared_admit_counts", {})


def _plant(monkeypatch, rule):
    """PLANTED held items (disclosed): the transaction's per-item read
    `Brain._g9_held(actor, epoch, record)`
    answers rule(actor, k) for item k. `read_held` itself stays real, so held_out.v1 (which reads
    through it) is never planted here."""
    from snn_data_lake.engine.brain import Brain

    def fake(actor, epoch, record=None):
        return tuple(bool(rule(actor, k)) for k in range(len(epoch)))

    monkeypatch.setattr(Brain, "_g9_held", staticmethod(fake))


def _live_true(monkeypatch):
    """PLANTED held items: every item holds (the fixture holds no item after one teach)."""
    _plant(monkeypatch, lambda actor, k: True)


# ---- 1 / 11. a silent unit is admitted; held_out bit-identical at n = 256 ----------------------


def test_a_silent_unit_is_admitted_and_the_population_grows_as_join_appends(monkeypatch):
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)  # ii.xor solved and frozen; ii.twin unsolved (units 10, 11)
        assert a.reader.drive._pool.n == 256  # red 11's realistic width (the port fixture's pool)
        rec_before = brain.held_output_record("ii.xor")
        rows_before = list(a.port.rows)
        w_before = struct.pack(f"{len(a.port.weights)}d", *a.port.weights)
        feed_before = [list(r) for r in a.feed]
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
        assert ticket.consumed
        src = _sources()[-1]
        assert src["op"] == "admit" and src["population_admit"] == "shared_v1"
        assert (
            src["trial"]
            == {
                "judged": ["ii.xor"],
                "items": src["trial"]["items"],
                "lost": 0,
                "held_out": "unchanged",
            }
            and src["trial"]["items"] > 0
        )
        a, b = brain._g9_actors["ii.xor"], brain._g9_actors["ii.twin"]
        assert a.population is b.population is brain._g9_population
        assert [u.unit_id for u in a.units] == [0, 1, 2, 10, 11, 12]
        assert b.segment_ids() == [10, 11, 12] and a.segment_ids() == [0, 1, 2]
        assert [r[:5] for r in a.feed] == [r[:5] for r in feed_before]
        assert all(r[5] == 0.0 for r in a.feed)
        assert a.port.rows[: len(rows_before)] == rows_before  # appended at the end
        assert {r["target"] for r in a.port.rows[len(rows_before) :]} == {12}
        n = len(rows_before)
        assert struct.pack(f"{n}d", *a.port.weights[:n]) == w_before  # bit for bit
        # red 11 (B MEDIUM 1): held_out.v1 BIT-identical after a silent admit, no tolerance
        assert brain.held_output_record("ii.xor") == rec_before


# ---- 2 / 10. loud on a solved plain actor: refused at step 2, split recorded --------------------


def test_a_unit_loud_on_a_solved_plain_actor_is_refused_at_silence_and_nothing_moves():
    with _port_brain() as (brain, _):
        _two(brain)
        pop, n = _pop(brain), len(_sources())
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12, loud=True))
        with pytest.raises(PosedRefused, match=r"GATE10_HELD_SILENCE.*ii\.xor"):
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed  # red 15: a refusal does not consume the ticket
        assert _pop(brain) == pop and len(_sources()) == n
        c = _counts(brain)
        assert c["admit_shared_refused_silent_session_only"] == {"ii.xor": 1}
        assert c["admit_shared_refused_split_session_only"] == {"other": 1}  # red 10


# ---- 3 / 10. loud on a composite's cue: refused naming the composite ---------------------------


def test_a_unit_loud_on_a_composite_cue_is_refused_naming_it_and_the_composite_counter_moves():
    from test_g10_alpha_route import Q
    from test_g10_composite_port import _bind_q, _quiet_parts

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        value, ticket = _value_and_ticket(brain, "i.S0C0", _unit(60, loud=True))
        with pytest.raises(PosedRefused, match=f"GATE10_HELD_SILENCE.*{Q}"):
            brain._g9_apply_source(value, ticket=ticket)
        assert brain._g9_port_counts["composite_refused_not_silent_session_only"] == {Q: 1}
        assert _counts(brain)["admit_shared_refused_split_session_only"] == {"cue": 1}


# ---- 4. a planted channel moves a staged held read: refused at step 3 --------------------------


def test_a_staged_held_item_loss_is_refused_at_retention_and_the_live_objects_are_untouched(
    monkeypatch,
):
    with _port_brain() as (brain, _):
        _two(brain)
        pop, carriers, n = _pop(brain), _carriers(brain), len(_sources())
        live = dict(brain._g9_actors)
        # PLANTED: the live actors hold every item; the staged copy of ii.xor loses its first
        _plant(monkeypatch, lambda actor, k: actor is live[actor.factory["problem_id"]] or k > 0)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        with pytest.raises(PosedRefused, match="shared admit: held items lost"):
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed
        assert _pop(brain) == pop and _carriers(brain) == carriers and len(_sources()) == n
        assert all(brain._g9_actors[p] is live[p] for p in live)
        assert _counts(brain)["admit_shared_refused_retention_session_only"] == {"ii.xor": 1}


# ---- 5 / 12. a drive move with no answer flip: held_out moved, counted apart -------------------


def test_a_staged_drive_move_with_no_answer_flip_is_refused_and_counted_drive_only(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        live = dict(brain._g9_actors)
        _live_true(monkeypatch)
        real = PosedActor.held_output

        def nudged(self, episodes, parts_list=None):  # PLANTED on the staged copies only
            items = real(self, episodes, parts_list)
            if self is live.get(self.factory["problem_id"]):
                return items
            ans, drives = items[0]
            bumped = float.fromhex(drives[0]) + 1e-12
            return [[ans, [bumped.hex(), *drives[1:]]], *items[1:]]

        monkeypatch.setattr(PosedActor, "held_output", nudged)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        with pytest.raises(PosedRefused, match="shared admit: held_out moved"):
            brain._g9_apply_source(value, ticket=ticket)
        c = _counts(brain)
        assert c["admit_shared_refused_drive_only_session_only"] == {"ii.xor": 1}
        assert c["admit_shared_refused_retention_session_only"] == {"ii.xor": 1}


# ---- 6. an admit onto a solved actor stays refused ---------------------------------------------


def test_an_admit_onto_a_solved_actor_stays_refused():
    with _port_brain() as (brain, _):
        _two(brain)
        pop = _pop(brain)
        value, ticket = _value_and_ticket(brain, "ii.xor", _unit(12))
        with pytest.raises(PosedRefused, match="SHARED_ADMIT: the admitting actor is solved"):
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed and _pop(brain) == pop


# ---- 7. R-NO-GAP --------------------------------------------------------------------------------


def test_r_no_gap_the_judged_staged_registry_is_the_installed_one(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        judged = []
        real = type(brain)._g9_population_admit

        def capture(self, actors, value, born):
            judged.append(real(self, actors, value, born))
            return judged[-1]

        monkeypatch.setattr(type(brain), "_g9_population_admit", capture)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
        (staged,) = judged
        assert all(brain._g9_actors[p] is staged[0][p] for p in staged[0])
        assert brain._g9_population is staged[1]


# ---- 8. replay byte-identical; an older build refuses the row ----------------------------------


def _restart(brain):
    from snn_data_lake.engine.brain import make_brain

    brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
    _close_for_restart(brain)
    return make_brain(seed=0, persist=True, multi_problem_port=True)


def test_replay_of_a_shared_admit_row_reproduces_the_population_byte_identical(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        assert brain._flush_interaction_learner()  # the checkpoint is BEFORE the admit
        with monkeypatch.context() as m:
            _live_true(m)
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
            brain._g9_apply_source(value, ticket=ticket)
        pop, carriers = _pop(brain), _carriers(brain)
        again = _restart(brain)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert _pop(again) == pop and _carriers(again) == carriers
        finally:
            again.close()


def _old_posed_problem():
    src = subprocess.run(
        ["git", "show", f"{OLD}:src/snn_data_lake/readout/posed_problem.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    mod = types.ModuleType("old_posed_problem")
    mod.__dict__["__name__"] = "snn_data_lake.readout.old_posed_problem"
    mod.__dict__["__package__"] = "snn_data_lake.readout"
    exec(compile(src, "old_posed_problem.py", "exec"), mod.__dict__)
    return mod


def test_an_older_build_refuses_the_shared_admit_row_by_its_field_set(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
        src = _sources()[-1]
        assert posed_problem.posed_source(src)  # this build accepts it
        old = _old_posed_problem()
        with pytest.raises(old.PosedRefused, match="admission fields"):
            old.posed_source(src)


# ---- 9. a non-port Brain's admit path is unchanged ---------------------------------------------


def test_a_private_admit_row_carries_no_shared_admit_fields():
    from test_g9_posed_actor import _admit, _bind
    from test_r2_replay_hydration import _private_brain

    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain)
        _admit(brain, ledger, actor)
        src = _sources()[-1]
        assert src["op"] == "admit"
        assert set(src) == {"op", "problem_id", "units", "birth_rows", "w_feed", "attachments"}
        assert "_g9_shared_admit_counts" not in brain.__dict__


# ---- 13 / 16. order and crash ------------------------------------------------------------------


def test_a_crash_before_the_append_leaves_nothing_and_the_ticket_unconsumed(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        pop, n = _pop(brain), len(_sources())
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))

        def boom(*a, **k):
            raise RuntimeError("constructed crash before the append")

        monkeypatch.setattr(type(brain), "_append_learner_event", boom)
        with pytest.raises(RuntimeError, match="before the append"):
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed and len(_sources()) == n and _pop(brain) == pop


def test_b_crash_between_install_and_ticket_pays_exactly_once_after_restart(monkeypatch):
    """B's add (08:35Z): the ticket is consumed last, so a crash between the row/install and the
    ticket must still pay exactly once. The restart replays the row (install); consumption is
    derived from the admit row itself, so the ticket cannot pay a later batch."""
    from snn_data_lake.gates.unit_label_gate import AdmissionTicket

    with _port_brain() as (brain, _):
        _two(brain)
        assert brain._flush_interaction_learner()
        with monkeypatch.context() as m:
            _live_true(m)
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))

            real = AdmissionTicket.consume

            def boom(self, rows):  # the door's own final consume only (its check uses a copy)
                if self is ticket:
                    raise RuntimeError("constructed crash before the ticket")
                return real(self, rows)

            m.setattr(AdmissionTicket, "consume", boom)
            with pytest.raises(RuntimeError, match="before the ticket"):
                brain._g9_apply_source(value, ticket=ticket)
        assert brain._r2_fault is not None and not ticket.consumed
        admits = [s for s in _sources() if s["op"] == "admit"]
        assert len(admits) == 1 and admits[0]["population_admit"] == "shared_v1"
        again = _restart(brain)
        try:
            assert again._r2_fault is None
            ids = [u.unit_id for u in again._g9_population.units]
            assert ids.count(12) == 1 and again._g9_actors["ii.twin"].segment_ids() == [10, 11, 12]
            with monkeypatch.context() as m:
                _live_true(m)
                with pytest.raises(PosedRefused, match="G7_TICKET_PAID"):
                    again._g9_apply_source(value, ticket=ticket)
            assert len([s for s in _sources() if s["op"] == "admit"]) == 1
        finally:
            again.close()


# ---- 14. trial then discard leaves the live state byte-unchanged -------------------------------


def test_admit_inside_a_trial_then_discard_leaves_the_live_state_byte_unchanged(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        pop, carriers, n = _pop(brain), _carriers(brain), len(_sources())
        rec = brain.held_output_record("ii.xor")
        _live_true(monkeypatch)
        brain._g9_trial_open("ii.twin")
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_trial_apply(value, ticket=ticket)
        trial = brain._g9_trial
        assert [u.unit_id for u in trial["population"].units][-1] == 12  # staged on the trial only
        assert not ticket.consumed  # a trial never consumes its ticket
        brain._g9_trial_discard()
        assert _pop(brain) == pop and _carriers(brain) == carriers and len(_sources()) == n
        assert brain.held_output_record("ii.xor") == rec


# ---- 16. (2026-12-28) one judge reads each solved actor's texts once, not four times ------------


def _reads(monkeypatch, brain, pid):
    """The number of `pid`'s held texts, and a list that grows by one for each held read of it."""
    from snn_data_lake.readout.taught_problems import growth_problem

    real, seen = PosedActor.read_held, []

    def counted(self, turns, **kw):
        if self.factory["problem_id"] == pid:
            seen.append(self)
        return real(self, turns, **kw)

    monkeypatch.setattr(PosedActor, "read_held", counted)
    (epoch,) = growth_problem(pid).teach_epochs(brain._g9_actors[pid].factory["seed"], 1)
    return len(epoch), seen


def _trial_admit(monkeypatch, brain, uid):
    """One more unit admitted into the open trial, its value built on the trial's own actors."""
    with monkeypatch.context() as m:
        m.setattr(brain, "_g9_actors", brain._g9_trial["actors"])
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(uid))
    brain._g9_trial_apply(value, ticket=ticket)


def _held_from_answers(monkeypatch):
    """PLANTED: every item counts as right (the fixture holds none), but a record must be given: the
    judge takes the right and the wrong from the reads it compares, not from reads of its own."""
    from snn_data_lake.engine.brain import Brain

    def fake(actor, epoch, record=None):
        assert len(record["items"]) == len(epoch)
        return (True,) * len(epoch)

    monkeypatch.setattr(Brain, "_g9_held", staticmethod(fake))


def test_a_judge_reads_both_copies_once_and_the_next_one_in_the_trial_only_the_staged_one(
    monkeypatch,
):
    with _port_brain() as (brain, _):
        _two(brain)
        _held_from_answers(monkeypatch)
        items, seen = _reads(monkeypatch, brain, "ii.xor")
        brain._g9_trial_open("ii.twin", admissions=3)
        for uid, passes in ((12, 2), (13, 1), (14, 1)):
            seen.clear()
            _trial_admit(monkeypatch, brain, uid)
            assert len(seen) == passes * items
        assert "ii.xor" in brain._g9_trial["judged"] and not brain._g9_judged
        brain._g9_trial_discard()  # the records go with the trial
        assert brain._g9_trial is None and not brain._g9_judged


def test_in_pieces_every_judge_reads_both_copies_and_no_snapshot_outlives_a_stop(monkeypatch):
    """Night practice in pieces: a tick or chat may come at every stop, so nothing read before one
    is kept for the next judge, and each text is read from a snapshot taken after the last stop."""
    from snn_data_lake.engine.brain import Brain

    with _port_brain() as (brain, _):
        _two(brain)
        _held_from_answers(monkeypatch)
        items, seen = _reads(monkeypatch, brain, "ii.xor")
        brain._g9_trial_open("ii.twin", admissions=2)
        steps, inside, real = [], [], Brain._g9_rest_inside
        monkeypatch.setattr(brain, "_practice_rest", lambda long=False: steps.append("stop"))
        monkeypatch.setattr(
            Brain, "_g9_rest_inside", lambda self: (inside.append(self._g9_aside), real(self))
        )
        take = PosedActor.snapshot

        def snapshot(self):
            if self.factory["problem_id"] == "ii.xor":
                steps.append("snapshot")
            return take(self)

        monkeypatch.setattr(PosedActor, "snapshot", snapshot)
        read = PosedActor.read_held

        def read_held(self, turns, **kw):
            if self.factory["problem_id"] == "ii.xor":
                steps.append("read")
            return read(self, turns, **kw)

        monkeypatch.setattr(PosedActor, "read_held", read_held)
        for uid in (12, 13):
            for old in (seen, steps, inside):
                old.clear()
            _trial_admit(monkeypatch, brain, uid)
            assert len(seen) == 2 * items == steps.count("read")
            assert inside and None not in inside and steps.count("stop") >= 2 * items
            last = [steps[:k][::-1] for k, step in enumerate(steps) if step == "read"]
            assert all(s.index("snapshot") < s.index("stop") for s in last if "stop" in s)
        monkeypatch.setattr(brain, "_practice_rest", None)
        brain._g9_trial_discard()


def test_held_items_takes_a_snapshot_for_each_read_only_in_pieces(monkeypatch):
    from snn_data_lake.growth.growth_loop import held_items
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _port_brain() as (brain, _):
        _two(brain)
        seed = brain._g9_actors["ii.xor"].factory["seed"]
        items, _ = _reads(monkeypatch, brain, "ii.xor")
        plain = held_items(brain, PROBLEMS["ii.xor"], seed)
        taken, stops, take = [], [], PosedActor.snapshot
        monkeypatch.setattr(
            PosedActor, "snapshot", lambda self: (taken.append(None), take(self))[1]
        )
        assert held_items(brain, PROBLEMS["ii.xor"], seed) == plain and len(taken) == 1
        taken.clear()
        monkeypatch.setattr(brain, "_practice_rest", lambda long=False: stops.append(None))
        assert held_items(brain, PROBLEMS["ii.xor"], seed) == plain
        assert len(taken) == len(stops) == items


def test_a_live_admit_always_reads_the_live_actor_again(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        _held_from_answers(monkeypatch)
        items, seen = _reads(monkeypatch, brain, "ii.xor")
        for uid in (12, 13):
            seen.clear()
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(uid))
            brain._g9_apply_source(value, ticket=ticket)
            assert len(seen) == 2 * items
            assert not brain._g9_judged


def test_a_solved_actor_that_moved_between_two_admits_of_one_trial_is_refused(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        _held_from_answers(monkeypatch)
        brain._g9_trial_open("ii.twin", admissions=2)
        _trial_admit(monkeypatch, brain, 12)
        for neuron in brain._g9_trial["actors"]["ii.xor"].reader.learner.neurons:  # PLANTED
            neuron.w = [w + 0.01 for w in neuron.w]
        with pytest.raises(PosedRefused, match="shared admit: held_out moved"):
            _trial_admit(monkeypatch, brain, 13)


def test_a_cold_read_on_a_shared_population_moves_nothing_and_answers_as_with_the_whole_port_saved(
    monkeypatch,
):
    from snn_data_lake.growth.grown_code import GrownReturnPort

    with _port_brain() as (brain, _):
        _, a, b = _two(brain)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
        pop, carriers = _pop(brain), _carriers(brain)
        new = {p: brain.held_output_record(p) for p in ("ii.xor", "ii.twin")}
        assert _pop(brain) == pop and _carriers(brain) == carriers
        with monkeypatch.context() as m:  # the whole port saved and put back, as before
            m.setattr(GrownReturnPort, "episode_state", GrownReturnPort.state_dict)
            m.setattr(GrownReturnPort, "load_episode_state", GrownReturnPort.load_state_dict)
            assert {p: brain.held_output_record(p) for p in new} == new
        assert _pop(brain) == pop and _carriers(brain) == carriers


# ---- 15. ticket exactly once -------------------------------------------------------------------


def test_ticket_unconsumed_on_refusal_consumed_once_at_commit_and_reuse_refused(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        live = dict(brain._g9_actors)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        with monkeypatch.context() as m:  # PLANTED staged loss -> refused at step 3
            _plant(m, lambda actor, k: actor is live[actor.factory["problem_id"]] or k > 0)
            with pytest.raises(PosedRefused, match="held items lost"):
                brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed
        _live_true(monkeypatch)
        brain._g9_apply_source(value, ticket=ticket)
        assert ticket.consumed
        with pytest.raises(PosedRefused, match="actual unconsumed G7 ticket required"):
            brain._g9_apply_source(value, ticket=ticket)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
