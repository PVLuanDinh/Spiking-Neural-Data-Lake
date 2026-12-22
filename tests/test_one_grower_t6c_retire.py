"""One-grower T6c piece B, commit 2: the journaled retire operation (record section 19). A unit
named by its id comes out of the Brain's posed actor through the ONE common writer, and a fresh
process booting the same throwaway home finds it still out. Brain seed 9000 is a fixture only."""

import json
import os
import subprocess
import sys

import pytest
from test_one_grower_t6b import BRAIN_SEED, PID, _owner, _pose_args

from snn_data_lake.readout.posed_problem import (
    RETIRE_UNTRIALED,
    PosedRefused,
    actor_context,
    posed_source,
    unit_rows,
)
from snn_data_lake.substrate import home

_FRESH = (
    "import json, sys;"
    "from snn_data_lake.engine.brain import make_brain;"
    "b = make_brain(seed=int(sys.argv[1]), persist=True);"
    "a = b._g9_actors[sys.argv[2]];"
    "print(json.dumps([b._r2_fault is None, [u.unit_id for u in a.units], len(a.feed[0]),"
    " sorted({r['target'] for r in a.port.rows})]));"
    "b.close()"
)


def _fresh(pid=PID):
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(p for p in sys.path if p)}
    out = subprocess.run(
        [sys.executable, "-c", _FRESH, str(BRAIN_SEED), pid],
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


def _posed_sources():
    from snn_data_lake.substrate.binlog import unpack_episode

    rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    return [e["source"] for e in rows if e["kind"] == "posed_problem"]


def test_a_retire_is_journaled_by_the_common_writer_and_a_fresh_process_finds_the_unit_out():
    with home.throwaway_home():
        with _owner() as brain:
            problem, kw = _pose_args(brain)
            brain.grower.pose_taught(brain, problem, **kw)
            brain.grower.run(PID)
            actor = brain._g9_actors[PID]
            ids = [u.unit_id for u in actor.units]
            assert len(ids) >= 9
            gone, kept = ids[3], [i for i in ids if i != ids[3]]
            k = ids.index(gone)
            rows_before = [r for r in unit_rows(actor.units) if r["unit_id"] != gone]
            feed_before = [row[:k] + row[k + 1 :] for row in actor.feed]
            port_before = {
                (r["source"], r["target"]): actor.port.weights[i]
                for i, r in enumerate(actor.port.rows)
                if r["target"] != gone
            }
            ledger = brain.grower.ledger
            n_events, seq = len(_posed_sources()), brain._r2_seq
            # named by id, never by position; an unknown unit is refused BEFORE the writer appends
            for bad in (10**9, "3", -1):
                with pytest.raises(PosedRefused):
                    brain.retire_posed_unit(PID, bad, ledger=ledger)
                assert len(_posed_sources()) == n_events
            # a bare retire source (no transaction) is refused before any append
            with pytest.raises(PosedRefused):
                brain._g9_apply_source({"op": "retire", "problem_id": PID, "unit_id": gone})
            # the unit is in the published chat context: refused with a row (retire guard, chat leg)
            # Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no
            # context to unnamed chat any more, so the context is installed by hand as a named
            # chat-side read does (`Brain._g9_actor_context`); the guard is unchanged.
            assert brain.brain._ixn._g9_context is None  # P11b: the door published nothing
            brain.brain._ixn._g9_context = brain._g9_actor_context(actor, actor_context)
            row = brain.retire_posed_unit(PID, gone, ledger=ledger)
            assert row["reason"] == "unit in the published chat context"
            assert len(_posed_sources()) == n_events
            # a unit another posed actor holds is refused (planted: ids are not shared today)
            brain._g9_actors["planted"] = actor
            brain.brain._ixn._g9_context = None  # PLANTED: no published context (see below)
            with pytest.raises(PosedRefused, match="another posed actor holds"):
                brain.retire_posed_unit(PID, gone, ledger=ledger)
            del brain._g9_actors["planted"]
            assert len(_posed_sources()) == n_events
            assert brain._r2_fault is None and brain._r2_seq == seq

            # PLANTED above: the one actor here is the published one; a second problem would
            # publish its own context (the two-actor case is tests/test_retire_guard.py)
            assert brain.retire_posed_unit(PID, gone, ledger=ledger) is None
            value = json.loads(_posed_sources()[-1])
            assert value["unit_id"] == gone and value["trial"] == RETIRE_UNTRIALED
            after = brain._g9_actors[PID]
            assert _posed_sources()[-1] == posed_source(value)  # the same common writer
            assert len(_posed_sources()) == n_events + 1 and brain._r2_fault is None
            assert [u.unit_id for u in after.units] == kept
            # one step: the unit row, its feed column and its port entries together
            assert unit_rows(after.units) == rows_before and after.feed == feed_before
            assert len(after.feed) == 256 and {len(row) for row in after.feed} == {len(kept)}
            assert {
                (r["source"], r["target"]): after.port.weights[i]
                for i, r in enumerate(after.port.rows)
            } == port_before
            # P11b (dated 2026-12-15): the retire publishes no context; the named read of the
            # retired actor no longer holds the unit
            assert brain.brain._ixn._g9_context is None
            named = brain._g9_actor_context(after, actor_context)
            assert gone not in {r["unit_id"] for r in named["units"]}
            # the birth row is immortal: still in the lake
            assert gone in brain._g9_birth_records()
            # a second retire of the same unit is refused before any append
            with pytest.raises(PosedRefused, match="unit this actor holds"):
                brain.retire_posed_unit(PID, gone, ledger=ledger)
            assert len(_posed_sources()) == n_events + 1
            # the actor still teaches and reads after the retire (masks follow the new shape)
            brain.grower.problems[PID].learner.attempt(1)
            assert brain._r2_fault is None
        ok, units, width, targets = _fresh()
        assert ok and units == kept and width == len(kept) and gone not in targets
