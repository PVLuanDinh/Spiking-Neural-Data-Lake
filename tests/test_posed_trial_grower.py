"""Posed trial fork, the GROWER half (posed-trial-fork-DESIGN-1206.md r1; ticket rule D, A+B
2026-12-06 05:26Z; door round 2 05:27Z). Reds: R-TRIAL-EQ (several fixture problems and seeds, with
the replay tripwire and `_last_drawn == []`), R-ID-INERT (static scan + call-graph scan to replay),
R-CLOSE-BODY (field half), the posed commit order and its recovery, R-REFUSED-BIRTHS, R-TICKET /
R-TICKET-HELD, the reservoir half of R-TRIAL-UNTOUCHED. Throwaway homes and fixtures only.

PLANTED, disclosed: `taught_problems.solved` -> True (the solve decision; teaching, reads and the
held reads are real); `taught_problems.BETA` = 4 (a second growing problem needs a beta, unset
until G3's dated amendment; 4 so c1d's budget covers its 32 taught codes); the held problem's
silent check is NAMED off (`assert_silent=False`), because trace-trained fixture units cross on
held texts and the backstop would refuse every batch."""

import ast
import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from test_one_grower_t6b import BRAIN_SEED, _owner, _pose_args

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import COMMIT_KIND, TRIAL_KIND, Held, TaughtRefused
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

SRC = Path(gl.__file__).resolve().parents[1]
HELD = "ii.xor"


@pytest.fixture
def planted(monkeypatch):
    monkeypatch.setattr(tp, "solved", lambda *a, **k: True)
    monkeypatch.setattr(tp, "BETA", 4)
    return monkeypatch


def _args(brain, pid, seed=BRAIN_SEED):
    problem, kw = _pose_args(brain)
    problem = tp.PROBLEMS[pid]
    kw["factory"] = {**kw["factory"], "problem_id": pid, "seed": seed}
    kw["teach_schedule"] = tuple(
        tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(seed, 8)
    )
    kw["admission"] = gl.make_admission(
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=1.1e5, seed=seed
    )
    return problem, kw


def _held_home(brain, *, held=True, seed=BRAIN_SEED):
    """Pose and solve HELD; return (grower, held adapter, kwargs to pose a second problem holding
    it, or posing it bare when held=False)."""
    g = brain.grower
    problem, kw = _args(brain, HELD, seed)
    adapter = g.pose_taught(brain, problem, **kw).learner
    assert g.run(HELD).state == "SOLVED"
    extra = {}
    if held:
        h = adapter.as_held()
        extra = {"held": {HELD: Held(h.read, h.texts, False)}, "report": lambda: {"n": 1}}
    return g, adapter, extra


@contextmanager
def _seeded_owner(seed):
    import gc

    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=seed, persist=True)
    try:
        assert brain._r2_fault is None
        yield brain
    finally:
        brain.close()
        del brain
        gc.collect()


def _posed(brain):
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    events = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)[0]
    return [
        (e["event_id"], json.loads(e["source"])) for e in events if e["kind"] == "posed_problem"
    ]


def _run_second(brain, pid, seed, *, held):
    g, _, extra = _held_home(brain, held=held, seed=seed)
    problem, kw = _args(brain, pid, seed)
    g.pose_taught(brain, problem, **kw, **extra)
    rec = g.run(pid)
    return g, rec


# ---- R-TRIAL-EQ (with D's replay tripwire and C's `_last_drawn` check) ----
#: the adapter takes the registered ii.xor / ii.twin / c1d problems only, at the brain's own seed;
#: fixture seeds 9900 and 9000 are the seeds the t6b fixtures already use
@pytest.mark.parametrize(
    "pid,seed", [("ii.twin", BRAIN_SEED), ("c1d", BRAIN_SEED), ("ii.twin", 9000)]
)
def test_r_trial_eq_a_committed_trial_equals_the_same_ops_through_the_live_door(planted, pid, seed):
    from snn_data_lake.substrate import home

    def tripwire(self, k=8):
        raise AssertionError("a posed op reached SpikingInteractionLearner.replay")

    planted.setattr(SpikingInteractionLearner, "replay", tripwire)  # every copy, trial and staged
    out = {}
    for held in (True, False):
        with home.throwaway_home(), _seeded_owner(seed) as brain:
            g, rec = _run_second(brain, pid, seed, held=held)
            actor = brain._g9_actors[pid]
            # every non-mark posed op of the problem, in journal order: the door's mask renames
            # them by ordinal, so the two homes' different real ids compare (R-ID-INERT, dynamic)
            ops = [(e, v) for e, v in _posed(brain) if v["problem_id"] == pid]
            ids = [e for e, v in ops if v["op"] not in posed_problem.BRACKET_MARKS]
            for a in brain._g9_actors.values():  # C: no posed op ever drew from the replay ring
                assert a.reader.learner._last_drawn == []
            out[held] = (
                rec.state,
                [u.unit_id for u in actor.units],
                brain._g9_slice_digest({pid: actor}, None, ids),
                [v["op"] for _, v in ops],
            )
            if held:
                assert [r for r in g.ledger.events() if r.get("kind") == COMMIT_KIND]
    trial_ops = [op for op in out[True][3] if op not in posed_problem.BRACKET_MARKS]
    assert out[True][3].count("trial_commit_open") == out[True][3].count("trial_commit_close") >= 1
    assert trial_ops == out[False][3]  # the same ops, in the same order
    assert out[True][:3] == out[False][:3]


# ---- R-CLOSE-BODY (field half) and the posed commit order ----
def test_the_close_carries_the_commit_row_field_for_field_and_goes_in_before_the_row(planted):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        loop = g.pose_taught(brain, problem, **kw, **extra)
        seen = []
        record = g.ledger.record_event

        def spy(row):
            if row.get("kind") == COMMIT_KIND:
                body = {k: v for k, v in row.items() if k not in ("kind", "max_abs_out")}
                seen.append(loop.learner.closed_commit(body))  # the close is already in
            return record(row)

        planted.setattr(g.ledger, "record_event", spy)
        g.run("ii.twin")
        rows = [r for r in g.ledger.events() if r.get("kind") == COMMIT_KIND]
        bodies = [{k: v for k, v in r.items() if k not in ("kind", "max_abs_out")} for r in rows]
        assert seen and all(seen)
        assert bodies == loop.learner.closed_commits()
        # the row is the close body plus the one report-only field (A+B 06:38Z), never another
        assert [set(r) - {"kind"} for r in rows] == [set(b) | {"max_abs_out"} for b in bodies]
        (close,) = [v for _, v in _posed(brain) if v["op"] == "trial_commit_close"]
        assert close["commit"] == bodies[0]


def test_a_posed_commit_row_with_no_closed_bracket_is_refused_void(planted):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        loop = g.pose_taught(brain, problem, **kw, **extra)
        planted.setattr(type(loop.learner), "closed_commit", lambda self, body: False)
        with pytest.raises(TaughtRefused, match="no closed bracket"):
            g.run("ii.twin")
        assert not [r for r in g.ledger.events() if r.get("kind") == COMMIT_KIND]
        (refusal,) = [r for r in g.ledger.events() if r.get("kind") == "taught_refusal"]
        assert refusal["rolled_back"] is False  # VOID: the grower closes


def test_a_crash_between_the_close_and_the_row_is_recovered_at_the_next_pose(planted):
    """Fork r1 3.6 row 3 / dated t6 amendment: the commit row is written from the close body at the
    next pose, BEFORE `_finish_trials`, so the committed units are not retired."""
    from test_r2_replay_hydration import _close_for_restart

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        with _owner() as brain:
            g, _, extra = _held_home(brain)
            problem, kw = _args(brain, "ii.twin")
            g.pose_taught(brain, problem, **kw, **extra)
            record = g.ledger.record_event

            def crash(row):
                if row.get("kind") == COMMIT_KIND:
                    raise RuntimeError("planted crash after the close, before the row")
                return record(row)

            planted.setattr(g.ledger, "record_event", crash)
            with pytest.raises(RuntimeError, match="planted crash"):
                g.run("ii.twin")
            body = brain._g9_closed_commits["ii.twin"][0]
            units = [u.unit_id for u in brain._g9_actors["ii.twin"].units]
            _close_for_restart(brain)
        # the recovered row is written once: later poses after later restarts add none (B, C, D)
        for restart in range(3):
            brain = make_brain(seed=BRAIN_SEED, persist=True)
            try:
                g = brain.grower
                assert brain._g9_closed_commits["ii.twin"] == [body]  # rebuilt at replay

                def again(pid, brain=brain):  # a re-pose names the restored factory (t6b)
                    problem, kw = _args(brain, pid)
                    factory = dict(brain._g9_actors[pid].factory)
                    factory.pop("engine_binding", None)
                    return problem, dict(kw, factory=factory)

                p, kw = again(HELD)
                h = g.pose_taught(brain, p, **kw).learner.as_held()
                problem, kw = again("ii.twin")
                extra = {"held": {HELD: Held(h.read, h.texts, False)}, "report": lambda: {"n": 1}}
                g.pose_taught(brain, problem, **kw, **extra)
                rows = [r for r in g.ledger.events() if r.get("kind") == COMMIT_KIND]
                assert rows == [{"kind": COMMIT_KIND, **body, "recovered": True}], restart
                retired = {
                    r["unit_id"] for r in g.ledger.events() if r.get("kind") == "unit_retire"
                }
                assert not retired & set(units)
                assert [u.unit_id for u in brain._g9_actors["ii.twin"].units] == units
                _close_for_restart(brain)
            finally:
                brain.close()


# ---- R-REFUSED-BIRTHS and the ticket (R-TICKET, R-TICKET-HELD) ----
def _losing_held(adapter):
    """PLANTED retention loss: the held read reports every item wrong while a trial is open."""
    real = adapter.as_held()

    def read(state):
        items = real.read(state)
        return tuple(False for _ in items) if state._trial_open_here() else items

    return {HELD: Held(read, real.texts, False)}


def test_a_refused_trial_leaves_no_posed_trace_and_its_ticket_is_consumed(planted):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, held_adapter, _ = _held_home(brain)
        before = (_posed(brain), brain._g9_slice_digest(dict(brain._g9_actors), None))
        problem, kw = _args(brain, "ii.twin")
        loop = g.pose_taught(
            brain, problem, held=_losing_held(held_adapter), report=lambda: {"n": 1}, **kw
        )
        tickets = []
        admit = type(loop.learner).admit

        def spy(self, units, labels, ticket):
            tickets.append(ticket)
            out = admit(self, units, labels, ticket)
            assert self.holds_ticket(ticket) and not ticket.consumed  # held, unpaid, in the trial
            return out

        planted.setattr(type(loop.learner), "admit", spy)
        g.run("ii.twin")
        events = g.ledger.events()
        trials = [r for r in events if r.get("kind") == TRIAL_KIND]
        assert trials and all(t["reason"].startswith("retention") for t in trials)
        refused = {u for t in trials for u in t["unit_ids"]}
        retired = {r["unit_id"] for r in events if r.get("kind") == "unit_retire"}
        assert refused <= retired
        assert tickets and all(t.consumed for t in tickets)  # consumed at discard (rule D)
        assert not loop.learner.holds_ticket(tickets[0])
        posed = [v for _, v in _posed(brain) if v["problem_id"] == "ii.twin"]
        assert [v["op"] for v in posed] == ["bind"]  # the journal never names a trial unit
        assert brain._g9_actors["ii.twin"].units == ()
        brain._g9_reconcile(["ii.twin"])  # births covered by their spend: nothing unsettled
        assert _posed(brain)[: len(before[0])] == before[0]


def test_ticket_rule_d_holds_one_exact_ticket_and_pays_it_once(planted):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        loop = g.pose_taught(brain, problem, **kw, **extra)
        adapter, seen = loop.learner, {}
        admit = type(adapter).admit

        def spy(self, units, labels, ticket):
            out = admit(self, units, labels, ticket)
            seen["ticket"] = ticket
            assert self.holds_ticket(ticket) and not ticket.consumed
            assert not self.holds_ticket(type(ticket)([]))  # another ticket object: not held
            with pytest.raises(posed_problem.PosedRefused, match="G9_TICKET_HELD"):
                admit(self, units, labels, ticket)  # a second admit while one is held
            return out

        planted.setattr(type(adapter), "admit", spy)
        g.run("ii.twin")
        ticket = seen["ticket"]
        assert ticket.consumed  # paid by the bracket's admit at the commit
        assert not adapter.holds_ticket(ticket)


def test_a_door_raise_in_the_commit_settles_the_held_ticket(planted):
    """C, D (2026-12-06): when the door's bracket raises, the held ticket is settled with the
    trial, so it never outlives the trial in memory."""
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        loop = g.pose_taught(brain, problem, **kw, **extra)
        adapter, seen = loop.learner, {}
        admit = type(adapter).admit

        def spy(self, units, labels, ticket):
            seen["ticket"] = ticket
            return admit(self, units, labels, ticket)

        def door_raises(self, commit, **kw):
            raise posed_problem.PosedRefused("planted door refusal inside the bracket")

        commit = type(adapter).trial_commit

        def at_raise(self, body):  # the state as trial_commit leaves it, before any discard
            try:
                return commit(self, body)
            except posed_problem.PosedRefused:
                seen["after"] = (self._held_ticket, seen["ticket"].consumed, self._trial)
                raise

        planted.setattr(type(adapter), "admit", spy)
        planted.setattr(type(adapter), "trial_commit", at_raise)
        planted.setattr(type(brain), "_g9_trial_commit", door_raises)
        with pytest.raises(TaughtRefused, match="commit bracket failed"):
            g.run("ii.twin")
        assert seen["after"] == (None, True, None)
        assert not adapter.holds_ticket(seen["ticket"])


# ---- R-ID-INERT, static (A: also an ordering over the masked keys) and the call graph (C) ----
_ID_NAMES = {"event_id", "eid"}
_ID_ATTRS = {"_replay_ids", "_replay_counts", "_last_drawn", "last_event_id"}
_SINKS = ("sha", "blake", "md5", "crc", "hash", "seed", "Random", "rand", "choice", "shuffle")


def _id_flags(tree):
    flags = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = ast.unparse(node.func)
        sink = func == "sorted" or any(s in func for s in _SINKS)
        if not sink:
            continue
        for arg in [*node.args, *(k.value for k in node.keywords)]:
            for sub in ast.walk(arg):
                if (isinstance(sub, ast.Name) and sub.id in _ID_NAMES) or (
                    isinstance(sub, ast.Attribute) and sub.attr in _ID_ATTRS
                ):
                    flags.append(f"{func}({ast.unparse(arg)}) line {node.lineno}")
    return flags


def test_r_id_inert_no_event_id_reaches_a_draw_a_hash_or_an_ordering():
    modules = (
        "readout/interaction_learning.py",
        "growth/grown_code.py",
        "readout/posed_problem.py",
    )
    found = {m: _id_flags(ast.parse((SRC / m).read_text(encoding="utf-8"))) for m in modules}
    assert found == {m: [] for m in modules}
    planted = "sorted(self._replay_counts)\nhashlib.sha256(event_id)\nrng.choice(self._last_drawn)"
    assert len(_id_flags(ast.parse(planted))) == 3  # the scan sees each planted form


def _calls_by_name(paths):
    graph = {}
    for path in paths:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                called = graph.setdefault(node.name, set())
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call):
                        f = sub.func
                        called.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""))
    return graph


def test_no_replay_call_is_reachable_from_the_trial_ops():
    """C (05:31Z): over the whole call graph from the door's three trial ops (teach, read, admit:
    `PosedActor.apply` / `_effect` / `expanded`) into every readout module and grown_code, matched
    by NAME (an over-approximation: any function of that name anywhere counts), `replay` is never
    reached. Planted: a graph with one extra edge to `replay` is caught."""
    paths = [*sorted((SRC / "readout").glob("*.py")), SRC / "growth" / "grown_code.py"]
    graph = _calls_by_name(paths)

    def reach(graph):
        seen, todo = set(), ["apply", "_effect", "expanded"]
        while todo:
            name = todo.pop()
            if name in seen:
                continue
            seen.add(name)
            todo += sorted(graph.get(name, ()))
        return seen

    assert "replay" not in reach(graph)
    planted = {k: set(v) for k, v in graph.items()}
    planted["_effect"].add("replay")
    assert "replay" in reach(planted)


def test_r_mask_last_drawn_is_renamed_by_ordinal(planted):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        _held_home(brain, held=False)
        actor = brain._g9_actors[HELD]
        a = brain._g9_slice_digest({HELD: actor}, None, ["x:0"])
        actor.reader.learner._last_drawn = ["x:0"]
        b = brain._g9_slice_digest({HELD: actor}, None, ["x:0"])
        actor.reader.learner._last_drawn = ["y:0"]
        c = brain._g9_slice_digest({HELD: actor}, None, ["y:0"])
        assert b == c != a


# ---- the reservoir half of R-TRIAL-UNTOUCHED ----
def test_a_whole_trial_leaves_the_live_reservoir_structure_and_count_unchanged(planted):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        loop = g.pose_taught(brain, problem, **kw, **extra)
        pool = brain._reservoir_of()
        before = (pool.params_fingerprint(), pool.fingerprint(), pool.count)
        seen = []
        real = type(loop.learner).trial_commit

        def spy(self, commit):
            p = brain._reservoir_of()
            seen.append((p.params_fingerprint(), p.fingerprint(), p.count))
            return real(self, commit)

        planted.setattr(type(loop.learner), "trial_commit", spy)
        g.run("ii.twin")
        assert seen and all(s == before for s in seen)


def _marked(kw):
    """One distinct return weight per projection ordinal, so a unit's ordinal is readable."""
    out = {}
    for i, entry in kw["projections"].items():
        w = 0.2 + 1e-6 * int(i)
        out[i] = {**entry, "return": [{**r, "weight": w} for r in entry["return"]]}
    return dict(kw, projections=out)


def _ordinals(actor):
    """{unit id: the projection ordinal its return weight marks}."""
    return {a["target"]: round((a["weight"] - 0.2) / 1e-6) for a in actor.factory["attachments"]}


def _first_trial_refused(adapter):
    """PLANTED retention loss on the FIRST trial only; later trials read the held items as is."""
    real, state_seen = adapter.as_held(), {"refused": False}

    def read(state):
        items = real.read(state)
        if state._trial_open_here() and not state_seen["refused"]:
            return tuple(False for _ in items)
        return items

    return Held(read, real.texts, False), state_seen


def _refuse_in_goal_store(g, loop, pid):
    """The goal-store rows of one refused trial on a home with NO trial: births + spend, then the
    refused-trial row and the retire rows the grower writes (no posed op)."""
    from snn_data_lake.growth.grower import TRIAL_KIND

    ledger = g.ledger
    ledger.open_problem(pid, loop.n_codes)  # as the loop's run opens it
    units, evals, report = (*loop.source(loop.batch), {})[:3]
    batch_id = ledger.next_batch_id()
    labels, _ = loop.admission(
        units, pid, batch_id, resolve_problem=loop.resolve_problem, known_unit=ledger.known_unit
    )
    ledger.record_units(units, list(labels), pid, batch_id)
    ledger.record_spend(pid, len(units), evals=evals, **report)
    ids = [int(u.unit_id) for u in units]
    ledger.record_event(
        {
            "kind": TRIAL_KIND,
            "problem_id": pid,
            "unit_ids": ids,
            "reason": "retention: planted",
            "lost": {},
            "teaching_undone": True,
            "epochs": int(loop.epochs),
        }
    )
    for uid in ids:
        ledger.record_event(
            {
                "kind": "unit_retire",
                "problem_id": pid,
                "unit_id": uid,
                "reason": "taught trial refused",
            }
        )
    return ids


def test_r_trial_eq_holds_with_a_refused_trial_on_the_same_goal_store_history(planted):
    """Ruling (b) (A+B 05:51Z): ordinals are spent like ids, never reused. R-TRIAL-EQ restated: a
    committed trial equals the same ops through the live door on a home with the SAME goal-store
    history, the refused births included (same ordinals)."""
    from snn_data_lake.substrate import home

    out = {}
    for held in (True, False):
        with home.throwaway_home(), _owner() as brain:
            g, held_adapter, _ = _held_home(brain)
            problem, kw = _args(brain, "ii.twin")
            kw = _marked(kw)
            if held:
                h, seen = _first_trial_refused(held_adapter)
                loop = g.pose_taught(brain, problem, held={HELD: h}, report=lambda: {}, **kw)
                discard = type(loop.learner).trial_discard

                def spy(self, discard=discard, seen=seen):
                    seen["refused"] = True
                    return discard(self)

                planted.setattr(type(loop.learner), "trial_discard", spy)
            else:
                loop = g.pose_taught(brain, problem, **kw)
                _refuse_in_goal_store(g, loop, "ii.twin")
            g.run("ii.twin")
            actor = brain._g9_actors["ii.twin"]
            ops = [(e, v) for e, v in _posed(brain) if v["problem_id"] == "ii.twin"]
            ids = [e for e, v in ops if v["op"] not in posed_problem.BRACKET_MARKS]
            refused = sorted(
                u for r in g.ledger.events() if r.get("kind") == TRIAL_KIND for u in r["unit_ids"]
            )
            out[held] = (
                refused,
                _ordinals(actor),
                brain._g9_slice_digest({"ii.twin": actor}, None, ids),
                [v["op"] for e, v in ops if e in ids],
            )
    assert out[True][0] == out[False][0] and len(out[True][0]) == 9  # one refused batch each
    assert sorted(out[True][1].values())[0] == 9  # the committed batch takes the NEXT ordinals
    assert out[True][1:] == out[False][1:]


def test_a_crash_mid_trial_spends_the_ordinals_as_a_refusal_does(planted):
    """Ruling (b) condition 2: births reach the goal store before any trial op. A crash after them
    and before any refused row, then a restart (`_finish_trials` retires them at the re-pose): the
    next batch takes ordinal 9, as after a refused trial."""
    from test_r2_replay_hydration import _close_for_restart

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        with _owner() as brain:
            g, held_adapter, _ = _held_home(brain)
            problem, kw = _args(brain, "ii.twin")
            kw = _marked(kw)
            h = held_adapter.as_held()
            held = {HELD: Held(h.read, h.texts, False)}
            loop = g.pose_taught(brain, problem, held=held, report=lambda: {}, **kw)

            def crash(self, epochs):
                raise RuntimeError("planted crash inside the trial, after the births")

            real_attempt = type(loop.learner).attempt
            planted.setattr(type(loop.learner), "attempt", crash)
            with pytest.raises(RuntimeError, match="planted crash"):
                g.run("ii.twin")
            born = [r["unit_id"] for r in g.ledger.units() if r["problem_id"] == "ii.twin"]
            assert len(born) == 9 and brain._g9_actors["ii.twin"].units == ()
            _close_for_restart(brain)
        planted.setattr(gl.CanonicalGrowthAdapter, "attempt", real_attempt)
        brain = make_brain(seed=BRAIN_SEED, persist=True)
        try:
            g = brain.grower
            assert brain._r2_fault is None, brain._r2_fault
            assert set(brain._g9_actors) == {HELD, "ii.twin"}

            def again(pid, extra=None):
                problem, kw = _args(brain, pid)
                factory = dict(brain._g9_actors[pid].factory)
                factory.pop("engine_binding", None)
                return problem, dict(_marked(kw) if extra else kw, factory=factory)

            p, kw = again(HELD)
            h = g.pose_taught(brain, p, **kw).learner.as_held()
            p, kw = again("ii.twin", True)
            loop2 = g.pose_taught(
                brain, p, held={HELD: Held(h.read, h.texts, False)}, report=lambda: {}, **kw
            )
            retired = {r["unit_id"] for r in g.ledger.events() if r.get("kind") == "unit_retire"}
            assert set(born) <= retired  # the unfinished trial's units, retired at the re-pose
            # the next batch through the loop's own grow step (source, admission, births,
            # the adapter's admit inside the trial the admission opens); ordinals read on
            # the trial
            assert loop2._grow()
            trial_actor = brain._g9_trial["actors"]["ii.twin"]
            assert sorted(_ordinals(trial_actor).values())[0] == 9
            loop2.learner.trial_discard()
        finally:
            brain.close()


# ---- ruling S (A+B 2026-12-06 05:52Z): the projection table covers the lifetime births ----
def _bound_home(brain, planted, size):
    """ii.twin posed second with budget 9 (BETA planted 1 x the held problem's spend 9): its
    lifetime bound is 3 x 9 x (9 // 9) = 27 births. Every trial is refused (planted loss)."""
    g, held_adapter, _ = _held_home(brain)
    planted.setattr(tp, "BETA", 1)
    problem, kw = _args(brain, "ii.twin")
    kw = dict(kw, projections={i: e for i, e in kw["projections"].items() if int(i) < size})
    return g, problem, kw, _losing_held(held_adapter)


def test_a_table_short_of_the_lifetime_bound_is_refused_before_the_binding(planted):
    from snn_data_lake.growth.grower import AdmissionRefused
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, problem, kw, held = _bound_home(brain, planted, 26)
        rows = len(g.ledger.events())
        with pytest.raises(AdmissionRefused, match=r"G9_PROJECTION_TABLE_SHORT.*27 units.*\[26\]"):
            g.pose_taught(brain, problem, held=held, report=lambda: {"n": 1}, **kw)
        assert "ii.twin" not in brain._g9_actors and len(g.ledger.events()) == rows


def test_a_run_at_the_lifetime_bound_never_runs_out_of_projections(planted):
    """Three budgets, every trial refused: 27 births spend ordinals 0-26 of a 27-entry table and
    the ledger then admits no more (k_max). Past the table an admit refuses loudly."""
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, problem, kw, held = _bound_home(brain, planted, 27)
        loop = g.pose_taught(brain, problem, held=held, report=lambda: {"n": 1}, **kw)
        for budget in range(3):
            if budget:
                g.ledger.new_teaching("ii.twin")
            assert g.run("ii.twin").state == "UNSOLVED"
        born = [r["unit_id"] for r in g.ledger.units() if r["problem_id"] == "ii.twin"]
        refused = {
            u for r in g.ledger.events() if r.get("kind") == TRIAL_KIND for u in r["unit_ids"]
        }
        assert len(born) == 27 and set(born) == refused  # refusals spent every ordinal
        with pytest.raises(LedgerError, match="3 budgets drawn"):
            g.ledger.new_teaching("ii.twin")
        assert g.run("ii.twin").spend_units == 27  # the gate admits nothing more
        loop.learner.trial_open()  # past the loop's gate, by hand: the 28th birth has no column
        with pytest.raises(ValueError, match="G9_PROJECTION_REQUIRED"):
            loop._grow()


# ---- A+B 2026-12-06: concurrent discards spend budget; counted and named on terminal rows ----
@pytest.mark.parametrize("concurrent", [True, False])
def test_a_budget_spent_under_concurrency_never_reads_as_a_plain_unsolved(planted, concurrent):
    """Budget 9 (one batch). Its one trial is discarded as concurrent (PLANTED door outcome), or
    refused by a planted retention loss (control): the paused row names the concurrency only in
    the first case; every terminal row carries the count."""
    from snn_data_lake.growth.grower import BLOCKED_KIND
    from snn_data_lake.growth.growth_loop import BUDGET_UNDER_CONCURRENCY
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, problem, kw, losing = _bound_home(brain, planted, 27)
        extra = {"held": losing} if not concurrent else {}
        if concurrent:
            h = g.problems[HELD].learner.as_held()
            extra = {"held": {HELD: Held(h.read, h.texts, False)}}
        loop = g.pose_taught(brain, problem, report=lambda: {"n": 1}, **kw, **extra)
        if concurrent:
            planted.setattr(
                type(loop.learner), "trial_fault", lambda self: ("concurrent", "planted chat")
            )
        assert g.run("ii.twin").state == "UNSOLVED"
        events = g.ledger.events()
        trials = [r for r in events if r.get("kind") == TRIAL_KIND]
        assert [bool(t.get("concurrent")) for t in trials] == [concurrent]
        rows = g.ledger.rows()
        state = [r for r in rows if r.get("op") == "state" and r["problem_id"] == "ii.twin"]
        assert state[-1]["concurrent_discards"] == int(concurrent)
        assert (state[-1].get("reason") == BUDGET_UNDER_CONCURRENCY) is concurrent
        for row in (r for r in events if r.get("kind") == BLOCKED_KIND):
            assert row["concurrent_discards"] == int(concurrent)
        # A's condition: the fold the N2 block reads splits it out of a plain UNSOLVED count
        rec = g.ledger.ledger("ii.twin")
        assert rec.state == "UNSOLVED"
        assert rec.outcome == ("UNSOLVED_UNDER_CONCURRENCY" if concurrent else "UNSOLVED")


def test_commit_and_snapshot_rows_report_the_largest_grown_out_weight_per_unit(planted):
    """A+B 2026-12-06 06:38Z, report only: every commit row and every solve snapshot row carries
    max |out| per unit of the segment going in (the trial's at a commit, the solved one's at a
    snapshot)."""
    from snn_data_lake.growth.grower import SOLVE_SNAPSHOT_KIND
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **kw, **extra)
        assert g.run("ii.twin").state == "SOLVED"
        want = {
            str(u.unit_id): max(abs(w) for w in u.out) for u in brain._g9_actors["ii.twin"].units
        }
        events = g.ledger.events()
        commits = [r for r in events if r.get("kind") == COMMIT_KIND]
        snaps = [r for r in events if r.get("kind") == SOLVE_SNAPSHOT_KIND]
        assert commits and snaps and want  # the fixture's outs do not learn (out_eligible [])
        assert commits[-1]["max_abs_out"] == want
        assert [r["max_abs_out"] for r in snaps if r["problem_id"] == "ii.twin"] == [want]
        assert all(set(r["max_abs_out"]) == {str(i) for i in r["unit_ids"]} for r in commits)


def test_max_abs_out_is_the_largest_magnitude_per_unit():
    from types import SimpleNamespace

    from snn_data_lake.growth.grower import _max_abs_out

    seg = [SimpleNamespace(unit_id=4, out=(0.3, -0.5)), SimpleNamespace(unit_id=7, out=(0.0,))]
    assert _max_abs_out(SimpleNamespace(segment=seg)) == {"4": 0.5, "7": 0.0}


def test_a_door_discard_at_the_commit_is_the_concurrent_outcome_never_a_refusal(planted):
    """C 2026-12-06 (check 3): the door re-checks under its lock inside `_g9_trial_commit` and may
    raise `G9_TRIAL_DISCARDED (concurrent)` when a chat turn lands after the grower's own
    `trial_fault()`. PLANTED: the door's re-check reports concurrent once, right after the grower's
    check passed. The grower writes the uncounted concurrent rows, nothing latches, and the next
    trial commits."""
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        loop = g.pose_taught(brain, problem, **kw, **extra)
        grower_fault, door_fault = type(loop.learner).trial_fault, type(brain)._g9_trial_fault
        state = {"armed": False, "fired": 0}

        def grower_check(self):
            out = grower_fault(self)
            state["armed"] = out is None and not state["fired"]  # the chat turn lands now
            return out

        def door_check(self):
            if state["armed"]:
                state.update(armed=False, fired=state["fired"] + 1)
                return ("concurrent", "planted chat sync between the checks")
            return door_fault(self)

        planted.setattr(type(loop.learner), "trial_fault", grower_check)
        planted.setattr(type(brain), "_g9_trial_fault", door_check)
        rec = g.run("ii.twin")
        assert state["fired"] == 1 and brain._r2_fault is None
        events = g.ledger.events()
        trials = [r for r in events if r.get("kind") == TRIAL_KIND]
        assert len(trials) == 1 and trials[0]["concurrent"] is True
        assert trials[0]["reason"] == "trial fork: planted chat sync between the checks"
        assert rec.state == "SOLVED" and [r for r in events if r.get("kind") == COMMIT_KIND]


def test_no_grower_ledger_write_lands_inside_an_open_bracket(planted):
    """Door ruling 5D (non-bracket appends refused while a bracket is open): the grower writes its
    rows before the bracket opens or after it closes, never inside it."""
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        g, _, extra = _held_home(brain)
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **kw, **extra)
        record, inside = g.ledger.record_event, []

        def spy(row):
            inside.append(brain._g9_bracket is not None)
            return record(row)

        planted.setattr(g.ledger, "record_event", spy)
        assert g.run("ii.twin").state == "SOLVED"
        assert inside and not any(inside)
        assert [r for r in g.ledger.events() if r.get("kind") == COMMIT_KIND]


def test_the_door_discard_message_and_the_grower_parser_agree():
    """C 2026-12-06 (low): the grower routes the door's in-commit discard by its message. Pin the
    format on both sides: the door's `_g9_trial_commit` raises exactly
    f"G9_TRIAL_DISCARDED ({fault[0]}): {fault[1]}", and the grower's parser reads both outcomes."""
    from snn_data_lake.engine import brain as brain_module
    from snn_data_lake.growth.grower import _door_discard

    tree = ast.parse(Path(brain_module.__file__).read_text(encoding="utf-8"))
    (fn,) = [
        n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_g9_trial_commit"
    ]
    raised = [
        ast.unparse(n.exc)
        for n in ast.walk(fn)
        if isinstance(n, ast.Raise)
        and n.exc is not None
        and "G9_TRIAL_DISCARDED" in ast.unparse(n.exc)
    ]
    # twice since 2026-12-28 (practice in pieces): before the commit, and again after its rehearsal
    assert raised == ["PosedRefused(f'G9_TRIAL_DISCARDED ({fault[0]}): {fault[1]}')"] * 2
    for outcome in ("concurrent", "trial"):
        exc = posed_problem.PosedRefused(f"G9_TRIAL_DISCARDED ({outcome}): a reason")
        assert _door_discard(exc) == (outcome, "a reason")
    assert _door_discard(posed_problem.PosedRefused("G9_TRIAL_VOID: moved")) is None


def test_a_slice_digest_writes_an_unchanged_part_once_and_keeps_its_value(planted, monkeypatch):
    """The digest goes into a commit's open row, so its value must stay the sorted JSON's."""
    import hashlib
    import json

    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        _held_home(brain, held=False)
        actors, population = dict(brain._g9_actors), brain._g9_population

        def whole():
            tree = {p: brain._g9_renamed_state(a, {}) for p, a in actors.items()}
            tree["__population__"] = None if population is None else population.state()
            text = json.dumps(tree, sort_keys=True, separators=(",", ":"), default=repr)
            return hashlib.sha256(text.encode()).hexdigest()

        assert brain._g9_slice_digest(actors, population) == whole()
        kept = {p: [text for _, text in memo] for p, memo in brain._g9_slice_texts.items()}
        actors[HELD].reader.learner._last_drawn = ["x:0"]
        assert brain._g9_slice_digest(actors, population) == whole()
        for p, memo in brain._g9_slice_texts.items():
            assert memo[0][1] is kept[p][0] and len(memo) == (2 if p == HELD else 1)
