"""T131 E.S1 posed reader behind the `reader_code` bind marker (design r1 2026-12-15,
/mnt/project-files/t131/POSED-READER-INFORMATIVE-DESIGN-R0-1215.md). Fixtures only; no live path:
a live-home bind with the marker is refused (READER_CODE_LIVE)."""

import hashlib
import json
import random

import pytest
from test_g9_posed_actor import _admit, _bind, _teach
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.event_code import CODE_RULE, EventCodeLearner, ZeroSpikePercept
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

#: PR 46 EventCodeLearner(["A","B","C"], 64, seed=11, scale="raw", bias=False) on the stream below,
#: run at PR 46 e1c901d45 under Python 3.14t (2026-12-15): weights digest and final reads.
PR46_DIGEST = "a642039cf627b890b3d5f026c0740d46cf19721106b50b85b6cfeac96d3c2339"
PR46_READS = "BBCACCCCCCACCCCBCCCCCCCCCACACCBCCACCCBCA"


def _stream():
    rng = random.Random(5)
    xs = [[1.0 if rng.random() < 0.3 else 0.0 for _ in range(64)] for _ in range(40)]
    xs = [x if any(x) else [1.0] + x[1:] for x in xs]
    return xs, [rng.choice("ABC") for _ in xs]


def test_r_port_byte_equal_to_pr46_e_s1():
    """R-PORT-EQUAL: the engine port reproduces PR 46's E.S1 (raw, no bias) weights bit for bit."""
    xs, ys = _stream()
    lr = EventCodeLearner(["A", "B", "C"], 64, seed=11)
    for _ in range(5):
        for x, y in zip(xs, ys, strict=True):
            lr.interact(x, y, _record=False)
    w = json.dumps([[float(v).hex() for v in n.w] for n in lr.neurons])
    assert hashlib.sha256(w.encode()).hexdigest() == PR46_DIGEST
    assert "".join(lr.respond(x) for x in xs) == PR46_READS


def test_the_incumbent_reads_through_the_seam_unchanged():
    """The `_label_drives` seam is the incumbent's own drive list (its answers do not move)."""
    xs, ys = _stream()
    lr = SpikingInteractionLearner(["A", "B", "C"], 64, seed=11)
    for x, y in zip(xs, ys, strict=True):
        lr.interact(x, y, _record=False)
    for x in xs:
        code = lr.encode(x)
        assert lr._label_drives(code) == [lr._drive(n, code) for n in lr.neurons]


def test_silent_lines_never_move_and_a_zero_spike_percept_is_refused():
    lr = EventCodeLearner(["A", "B"], 4, seed=3)
    before = [n.w[3] for n in lr.neurons]
    lr.interact([1.0, 0.0, 1.0, 0.0], "A", _record=False)
    assert [n.w[3] for n in lr.neurons] == before
    with pytest.raises(ZeroSpikePercept):
        lr.respond([0.0] * 4)
    with pytest.raises(ValueError, match="exactly 0.0 or 1.0"):
        lr.respond([0.5, 0.0, 0.0, 0.0])


def _bind_event(brain, monkeypatch, **extra):
    real = brain.bind_part_d_reader

    def marked(factory):
        return real({**factory, "reader_code": posed_problem.READER_CODE_EVENT, **extra})

    monkeypatch.setattr(brain, "bind_part_d_reader", marked)
    return _bind(brain)


@pytest.mark.pool
def test_a_marked_actor_reads_teaches_and_survives_a_real_restart(monkeypatch):
    """R-EVENT-ACTOR: a bind carrying reader_code teaches and reads through E.S1 (stamp names the
    event rule, the return packet carries only active lines), and its carrier survives a restart
    in a new process with the same semantic state."""
    with _private_brain() as (brain, private):
        _, _, actor = _bind_event(brain, monkeypatch)
        assert actor.factory["reader_code"] == posed_problem.READER_CODE_EVENT
        assert type(actor.reader.learner) is EventCodeLearner
        assert actor.reader.line_stamp()["rule"] == CODE_RULE
        w0 = [list(n.w) for n in actor.reader.learner.neurons]
        _teach(brain, actor)
        assert [list(n.w) for n in actor.reader.learner.neurons] != w0
        assert all(a < actor.clock for _, a in actor.port.pending)
        assert brain._flush_interaction_learner()
        _teach(brain, actor)
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected


@pytest.mark.pool
@pytest.mark.parametrize(
    "extra, why",
    [
        ({"reader_code": "event.v2/raw"}, "reader_code"),
        ({"reader_teach": posed_problem.READER_TEACH_PA1, "m_r": 1.0}, "reader_code"),
        ({"teach_key": "cold_v1"}, "reader_code"),
    ],
)
def test_the_marker_is_refused_off_its_form(monkeypatch, extra, why):
    with _private_brain() as (brain, _):
        with pytest.raises(Exception, match=why):
            _bind_event(brain, monkeypatch, **extra)


@pytest.mark.pool
def test_a_live_home_bind_with_the_marker_is_refused(monkeypatch):
    """READER_CODE_LIVE: dormant until the design r1 pre-data line passes."""
    with _private_brain() as (brain, _):
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        with pytest.raises(Exception, match="READER_CODE_LIVE"):
            _bind_event(brain, monkeypatch)


@pytest.mark.pool
def test_a_marked_bind_row_replayed_on_the_live_home_is_refused(monkeypatch):
    """READER_CODE_LIVE at the replay site (lens D R1): the journaled marked bind row, replayed onto
    an empty registry as the boot does, is refused on the live home before any actor or join."""
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    with _private_brain() as (brain, _):
        _bind_event(brain, monkeypatch)
        rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
        event = [e for e in rows if e["kind"] == "posed_problem"][-1]
        assert json.loads(event["source"])["op"] == "bind"
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        actors = {}
        with pytest.raises(posed_problem.PosedRefused, match="READER_CODE_LIVE"):
            brain._g9_replay_event(brain.brain._ixn, actors, event, False)
        assert actors == {}


@pytest.mark.pool
def test_a_saved_marked_carrier_is_refused_alone_on_the_live_home(monkeypatch):
    """READER_CODE_LIVE at boot (precheck 2026-12-15): a marked carrier saved elsewhere, booted on
    the live home is refused by name, its carrier kept; nothing of it is installed."""
    from test_g9_posed_actor import _saved_one_actor

    from snn_data_lake.engine.brain import Brain, make_brain

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            lambda f: real({**f, "reader_code": posed_problem.READER_CODE_EVENT}),
        )
        _saved_one_actor(brain)
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        again = make_brain(seed=0, persist=True)
        try:
            assert "ii.xor" not in again._g9_actors
            entry = again._g9_refused["ii.xor"]
            assert entry["reason"].startswith("READER_CODE_LIVE") and entry["carrier"]
        finally:
            again.close()


def test_the_capacity_certificate_refuses_the_event_reader_by_name():
    from snn_data_lake.growth.capacity_certificate import item_ranks

    lr = EventCodeLearner(["A", "B"], 52, seed=0)
    with pytest.raises(ValueError, match="rank code only"):
        item_ranks(lr, ["dog cat"])


@pytest.mark.pool
def test_a_return_row_with_a_delay_is_refused_on_a_marked_bind(monkeypatch):
    """Dated line on the inert-return ruling: with t_post 1 the packet lands at start + 1 + delay,
    so a delay could put a crossing before the arrival (anticausal LTD): the marker needs delay
    0."""
    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader

        def delayed(factory):
            rows = [{**r, "delay": 2} for r in factory["attachments"]]
            return real({**factory, "attachments": rows})

        monkeypatch.setattr(brain, "bind_part_d_reader", delayed)
        with pytest.raises(Exception, match="reader_code"):
            _bind_event(brain, monkeypatch)


@pytest.mark.pool
@pytest.mark.parametrize("delay", [0, 2])
def test_an_admitted_unit_with_a_delayed_return_row_is_refused_on_a_marked_actor(
    monkeypatch, delay
):
    """The gap noted on 2026-12-15: the bind checks delay 0, and a unit admitted later brings its
    own return rows. The admitted factory passes the bind's check again, before any journal row."""
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind_event(brain, monkeypatch)
        ids, event = [u.unit_id for u in actor.units], actor.last_event_id
        rows, apply = [], brain._g9_apply_source

        def delayed(value, **kw):
            new = value["units"][-1]["unit_id"]
            for r in value["attachments"]:
                if r["target"] == new:
                    r["delay"] = delay
                    rows.append(r)
            return apply(value, **kw)

        monkeypatch.setattr(brain, "_g9_apply_source", delayed)
        if delay == 0:  # control: the same admission goes through
            assert len(_admit(brain, ledger, actor).units) == len(ids) + 1
        else:
            with pytest.raises(Exception, match="return rows at delay 0"):
                _admit(brain, ledger, actor)
            kept = brain._g9_actors["ii.xor"]
            assert [u.unit_id for u in kept.units] == ids and kept.last_event_id == event
            assert brain._r2_fault is None
        assert rows


@pytest.mark.pool
def test_r_plain_inert_holds_exactly_on_a_marked_actor(monkeypatch):
    """R-PLAIN-INERT (event reader): the packet's pre is set after the event's crossings and no
    arrival precedes them at delay 0, so rewarded teaches move no return weight at all."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind_event(brain, monkeypatch)
        before = list(actor.port.weights)
        crossed = 0
        for _ in range(6):
            _teach(brain, actor)
            crossed += any(p is not None for p in actor.port.post)
        assert crossed
        assert list(actor.port.weights) == before


@pytest.mark.pool
def test_a_refused_percept_is_refused_before_the_append(monkeypatch):
    """Lens D fold: a percept E.S1 refuses (no fired line) is refused in validate_effect, before the
    writer appends, so the learning latch stays open and nothing unreplayable is journaled."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind_event(brain, monkeypatch)
        event = actor.last_event_id

        def silent(stimulus):
            raise ZeroSpikePercept("EVENT_CODE: no line fired and this reader has no bias line")

        with monkeypatch.context() as m:
            m.setattr(actor.reader.learner, "encode", silent)
            with pytest.raises(Exception, match="READER_CODE_PERCEPT"):
                _teach(brain, actor)
        assert brain._r2_fault is None
        assert actor.last_event_id == event


def _held_reads(actor, monkeypatch):
    """Every held episode of ii.xor seed 0: (answer, label drives as float hex) through E.S1."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    seen, drives = [], EventCodeLearner._label_drives
    with monkeypatch.context() as m:
        m.setattr(
            EventCodeLearner,
            "_label_drives",
            lambda self, *a, **k: (lambda d: (seen.append([v.hex() for v in d]), d)[1])(
                drives(self, *a, **k)
            ),
        )
        out = []
        for ep in PROBLEMS["ii.xor"].episodes(0, "future"):
            seen.clear()
            answer = actor.read_held([[t.text, t.role, None] for t in ep])
            out.append((json.dumps(answer, sort_keys=True, default=str), seen[-1]))
    return out


@pytest.mark.pool
def test_held_answers_and_drives_are_bit_equal_after_a_restart(monkeypatch):
    """Pre-data r1 bar 6 (P4b): a taught marked actor's held answers and label drives (float hex)
    are the same after a restart as before it."""
    from test_g9_posed_actor import _saved_one_actor

    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            lambda f: real({**f, "reader_code": posed_problem.READER_CODE_EVENT}),
        )
        _saved_one_actor(brain)
        before = _held_reads(brain._g9_actors["ii.xor"], monkeypatch)
        assert before and all(d for _, d in before)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and not again._g9_refused
            actor = again._g9_actors["ii.xor"]
            assert type(actor.reader.learner) is EventCodeLearner
            assert _held_reads(actor, monkeypatch) == before
        finally:
            again.close()


def _bind_rule(brain, monkeypatch):
    """A marked bind taught by label_margin_v1 with the band (lens ruling 2026-12-15): m_r = the
    event reader's D1 per active line, the registered teach cap, the canonical band."""
    real = brain.bind_part_d_reader

    def marked(f):
        lr = EventCodeLearner(list(f["labels"]), 256, seed=f["seed"])
        w_max = posed_problem.canonical_out_w_max(len(f["labels"]), f["seed"])
        return real(
            {
                **f,
                "reader_code": posed_problem.READER_CODE_EVENT,
                "reader_teach": posed_problem.READER_TEACH_RULE,
                "m_r": posed_problem.reader_d1(lr),
                "teach_cap": posed_problem.teach_cap_for(f["problem_id"], f["seed"]),
                "reader_band": {"form": posed_problem.READER_BAND_FORM, "w_max": w_max},
            }
        )

    monkeypatch.setattr(brain, "bind_part_d_reader", marked)
    return _bind(brain)


def test_the_event_d1_is_the_drive_gain_of_one_deposit_on_its_own_percept():
    """D1 per active line x k = the drive change one +1 deposit on a percept makes on that percept
    (no band, all lines below it); margin_counted scales m_r by k."""
    lr = EventCodeLearner(["A", "B"], 64, seed=7)
    d1 = posed_problem.reader_d1(lr)
    x = [1.0 if i % 5 == 0 else 0.0 for i in range(64)]
    k = sum(x)
    code = lr.encode(x)
    before = lr._drive(lr.neurons[0], code)
    lr._deposit(0, code, 1.0)
    gain = lr._drive(lr.neurons[0], code) - before
    assert gain == pytest.approx(d1 * k, rel=1e-12)
    lead = lr._drive(lr.neurons[0], code) - lr._drive(lr.neurons[1], code)
    assert posed_problem.margin_counted(lr, x, 0, lead / k) == 0
    assert posed_problem.margin_counted(lr, x, 0, lead / k * (1 + 1e-9)) == -1


@pytest.mark.pool
def test_a_marked_label_margin_bind_gates_its_steps_and_holds_the_band(monkeypatch):
    """A marked bind with label_margin_v1 + band: a right answer by at least D1 x k deposits
    nothing; a wrong (or thin) one takes the label step; no weight leaves the band."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind_rule(brain, monkeypatch)
        lr = actor.reader.learner
        assert type(lr) is EventCodeLearner and actor.factory["reader_teach"] == "label_margin_v1"
        steps = []
        real = EventCodeLearner.interact
        monkeypatch.setattr(
            EventCodeLearner,
            "interact",
            lambda self, *a, **k: (steps.append(a[1]), real(self, *a, **k))[1],
        )
        for _ in range(40):
            _teach(brain, actor)
            actor = brain._g9_actors["ii.xor"]
        lr = actor.reader.learner
        band = lr._g9_reader_band
        assert band is not None and all(abs(v) <= band for n in lr.neurons for v in n.w)
        assert steps, "a fresh reader must take label steps"
        n_steps = len(steps)
        for _ in range(5):
            _teach(brain, actor)
        assert len(steps) == n_steps, "a right answer by the margin must deposit nothing"


@pytest.mark.pool
def test_the_gate10_key_read_refuses_a_marked_actor(monkeypatch):
    """Lens D N3: posed_keys names the rank code only."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind_event(brain, monkeypatch)
        with pytest.raises(posed_problem.PosedRefused, match="GATE10_REFUSED"):
            actor.posed_keys([[["cat dog sun sky", "probe", None]]])


@pytest.mark.pool
def test_a_solved_marked_carrier_restores_and_a_stamp_with_another_field_is_refused(monkeypatch):
    """The restore's field check takes exactly the five fields of a solved stamp."""
    from test_r1_solved_line_set import _solve

    with _private_brain() as (brain, _):
        _, _, actor = _bind_event(brain, monkeypatch)
        _teach(brain, actor)
        _solve(brain)
        reader = actor.reader
        saved, stamp = reader.state_dict(bind=True), dict(reader.solved)
        assert saved["behaviour"] and set(stamp) == {"born", "joined", "t_post", "rule", "digest"}
        reader.load_state_dict(saved)
        assert reader.solved == stamp
        more = {**{k: v for k, v in stamp.items() if k != "digest"}, "ticks": 2}
        saved["solved"] = {**more, "digest": posed_problem._stamp_digest(more)}
        with pytest.raises(posed_problem.PosedRefused, match="READOUT_LINE_MAP_MISMATCH"):
            reader.load_state_dict(saved)


@pytest.mark.pool
def test_a_solved_marked_actor_retires_a_unit_and_keeps_its_stamp(monkeypatch):
    """The same check runs in every restage (expanded, admitted_onto, retired, retired_onto)."""
    from test_one_grower_t6b import PID, _owner, _pose_args
    from test_r1_solved_line_set import _solve

    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        real, code = brain.bind_part_d_reader, posed_problem.READER_CODE_EVENT
        monkeypatch.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": code}))
        problem, kw = _pose_args(brain)
        brain.grower.pose_taught(brain, problem, **kw)
        brain.grower.run(PID)
        _solve(brain, PID)
        actor = brain._g9_actors[PID]
        ids, stamp = [u.unit_id for u in actor.units], dict(actor.reader.solved)
        assert stamp["rule"] == CODE_RULE and len(ids) >= 2
        staged = actor.retired({"unit_id": ids[0]}, brain._g9_birth_records())
        assert [u.unit_id for u in staged.units] == ids[1:]
        assert staged.reader.solved == stamp
        assert staged.reader.learner._snapshot() == actor.reader.learner._snapshot()


@pytest.mark.pool
def test_after_a_join_an_open_marked_reader_is_refused_and_a_solved_one_reads_its_lines(
    monkeypatch,
):
    """As test_5 of test_posed_vrls_reader.py: on a pool a join made wider, `lines` refuses an open
    reader by name and cuts a solved one's read to the 256 lines it was solved at."""
    from test_r1_solved_line_set import _join_one, _read, _reset, _solve

    for solved in (False, True):
        with _private_brain() as (brain, _), monkeypatch.context() as m:
            _, _, actor = _bind_event(brain, m)
            _teach(brain, actor)
            if solved:
                _solve(brain)
            stamp = actor.reader.solved and dict(actor.reader.solved)
            _join_one(brain)
            _reset(brain)
            assert brain.reservoir.n == 257
            actor = brain._g9_actors["ii.xor"]
            if not solved:
                for op in (_teach, _read):
                    with pytest.raises(posed_problem.PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
                        op(brain, actor)
                continue
            widths, encode = [], EventCodeLearner.encode
            m.setattr(
                EventCodeLearner,
                "encode",
                lambda self, f, widths=widths, encode=encode: (
                    widths.append(len(f)) or encode(self, f)
                ),
            )
            assert _read(brain, actor) in actor.reader.labels
            assert widths and set(widths) == {256} and actor.reader.solved == stamp
