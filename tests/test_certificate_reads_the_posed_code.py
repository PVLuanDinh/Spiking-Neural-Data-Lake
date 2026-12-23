"""Gate 10 hazard red (A+B DECIDED 2026-12-06 01:40Z, form T/X; rebuilt through the REAL adapter at
A+B's 01:48Z folds): the certificate must read the code the posed read uses. Today it does not:
CanonicalGrowthAdapter is bound to the Brain's chat learner (growth_loop.py `for_brain`,
`cls(owner.brain._ixn, ...)`) and certifies its keys over the chat context's units (the operated
actor's own SEGMENT), while the posed read runs the actor's OWN Part D learner
(OwnedPartDReader.learner, over the actor's pool fork) with EVERY population unit driving it.
The two reads live in different code spaces (52 text-feature lines vs pool lines).

What is certified is captured from the adapter itself: the adapter is built by `for_brain` and
`capacity_certificate.diagnose` is wrapped to record the learner and units the adapter passes (no
helper re-types the adapter's reads). The preconditions are plain tests that must pass. The two
property asserts were STRICT xfails until the gate 10 build (design gate10-posed-certificate-
DESIGN-1206.md r1): a bound adapter now certifies the posed read's code, and they pass with the
markers removed. P8 FINDING record: specs/022-unified-brain-arc/evidence/gate10-certificate-chat-
learner-FINDING-1206.md."""

import dataclasses
import gc
from contextlib import contextmanager

import pytest
import test_g9_growth_adapter as ga
from test_g9_posed_actor import _bind, _teach
from test_multi_problem_port_2di import _bind_b
from test_one_grower_t6b import PID, _pose_args
from test_one_grower_t6b import _owner as _t6b_owner

from snn_data_lake.growth import capacity_certificate as cc


def _recording(monkeypatch):
    """Wrap capacity_certificate.diagnose: each call's learner and unit ids, as passed."""
    calls = []
    for name in ("diagnose", "diagnose_posed"):  # whichever certificate the adapter calls
        real = getattr(cc, name)

        def recorded(learner, *args, _real=real, **kwargs):
            calls.append((learner, tuple(u.unit_id for u in kwargs.get("units", ()))))
            return _real(learner, *args, **kwargs)

        monkeypatch.setattr(cc, name, recorded)
    return calls


@contextmanager
def _two_problem_port(monkeypatch):
    """Port Brain at seed 9900 (inside the adapter's seed block): ii.xor bound, taught and solved by
    the 2d-i fixture; ii.twin bound THROUGH `CanonicalGrowthAdapter.for_brain` with the 2d-i
    fixture's own factory (its births recorded by `_bind_b`; only the seed is the Brain's). Yields
    (brain, adapter, twin actor, recorded diagnose calls)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=ga.SEED, persist=True, multi_problem_port=True)
        try:
            _, _, xor = _bind(brain, n=3)
            _teach(brain, xor)
            brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
            factories = []

            def capture(factory):  # take the fixture's factory; the adapter installs it
                factories.append(factory)
                raise LookupError("captured")

            with monkeypatch.context() as m:
                m.setattr(brain, "bind_part_d_reader", capture)
                with pytest.raises(LookupError, match="captured"):
                    _bind_b(brain)
            factory = dict(factories[0], seed=ga.SEED)
            adapter = ga._bind(brain, "ii.twin", factory=factory)
            calls = _recording(monkeypatch)
            adapter.diagnose()
            yield brain, adapter, brain._g9_actors["ii.twin"], calls
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()
            del brain
            gc.collect()


def test_preconditions_two_actors_and_other_problems_units_drive_the_posed_read(monkeypatch):
    """Plain (must pass): the fixture is the hazard's case; the adapter diagnosed once."""
    with _two_problem_port(monkeypatch) as (brain, adapter, twin, calls):
        assert sorted(brain._g9_actors) == ["ii.twin", "ii.xor"]
        driving = {u.unit_id for u in twin.units}  # every unit drives every read (2d-i)
        assert set(twin.segment_ids()) < driving  # ii.xor's units drive ii.twin's read
        assert adapter.learner is brain.brain._ixn  # for_brain's own binding
        assert len(calls) == 1


def test_with_another_problems_units_the_certificate_reads_the_posed_code(monkeypatch):
    with _two_problem_port(monkeypatch) as (_, _, twin, calls):
        ((learner, certified),) = calls
        assert learner is twin.reader.learner
        assert set(certified) == {u.unit_id for u in twin.units}


@contextmanager
def _one_actor(monkeypatch):
    """One actor (ii.xor) bound through `for_brain`; yields (brain, recorded diagnose calls)."""
    with ga._owner() as (brain, _):
        adapter = ga._bind(brain, "ii.xor")
        calls = _recording(monkeypatch)
        adapter.diagnose()
        yield brain, calls


def test_preconditions_one_actor(monkeypatch):
    """Plain (must pass): one actor only, and the adapter diagnosed once."""
    with _one_actor(monkeypatch) as (brain, calls):
        assert list(brain._g9_actors) == ["ii.xor"]
        assert len(calls) == 1


def test_with_one_actor_the_certified_learner_is_the_posed_readers_learner(monkeypatch):
    """B's one-actor variant of assertion (i): no second problem needed for the learner mismatch."""
    with _one_actor(monkeypatch) as (brain, calls):
        ((learner, _units),) = calls
        assert learner is brain._g9_actors["ii.xor"].reader.learner


def test_the_posed_paths_terminal_row_carries_the_certificates_reason(monkeypatch):
    """CanonicalGrowthAdapter.diagnosis_reason (A+B 2026-12-06): on the posed path
    (Grower.pose_taught, gated, diagnosis on) the terminal row carries the certificate's own reason.
    Kind and reason are planted (UNRESOLVED on every read, so no unit grows and the
    loop goes terminal after A_MAX attempts); before the method the row had no reason."""
    from snn_data_lake.substrate import home

    real, why = cc.diagnose_posed, "planted: the certificate's own reason"

    def planted(*args, **kwargs):
        d = real(*args, **kwargs)
        return dataclasses.replace(d, kind="UNRESOLVED", log={**(d.log or {}), "why": why})

    monkeypatch.setattr(cc, "diagnose_posed", planted)
    with home.throwaway_home(), _t6b_owner() as brain:
        problem, kw = _pose_args(brain)
        g = brain.grower
        g.pose_taught(brain, problem, **dict(kw, diagnosis=True, uncounted=True))
        rec = g.run(PID)
        assert rec.state == "UNRESOLVED" and rec.open
        (terminal,) = [r for r in g.ledger._problem_rows(PID) if r.get("op") == "state"]
        assert terminal["reason"] == why


def test_gate10_refusal_fails_closed_and_an_uncounted_run_says_so(tmp_path):
    """Design r1 point 1 (A+B 2026-12-06): ANY canonical-adapter run with diagnosis on is refused
    unless marked uncounted=True; a truthy non-True mark, an absent mark and uncounted=False are all
    refused. diagnosis=False is not touched. The uncounted pose row says so."""
    import test_canonical_adapter_ready as car

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.substrate import home

    adapter = car._bound_adapter()
    args = (adapter, adapter.problem.id, gl.Ledger(tmp_path / "l.bin", gl.BudgetValues(52, 1.5)))
    kw = dict(admission=car.ADMISSION, resolve_problem=lambda p: True)
    for mark in ({}, {"uncounted": False}, {"uncounted": 1}, {"uncounted": "yes"}):
        with pytest.raises(gl.LedgerError, match="GATE10_REFUSED"):
            gl.GrowthLoop(*args, lambda n: [], 9, **kw, **mark)
    assert gl.GrowthLoop(*args, lambda n: [], 9, diagnosis=False, **kw).uncounted is False
    assert gl.GrowthLoop(*args, lambda n: [], 9, uncounted=True, **kw).uncounted is True
    with home.throwaway_home(), _t6b_owner() as brain:
        problem, kw2 = _pose_args(brain)
        g = brain.grower
        with pytest.raises(gl.LedgerError, match="GATE10_REFUSED"):
            g.pose_taught(brain, problem, **dict(kw2, diagnosis=True))
        assert PID not in brain._g9_actors and g.ledger.values is None  # before any binding
    with home.throwaway_home(), _t6b_owner() as brain:
        problem, kw2 = _pose_args(brain)
        g = brain.grower
        g.pose_taught(brain, problem, **dict(kw2, diagnosis=True, uncounted=True))
        (pose,) = [r for r in g.ledger.events() if r.get("kind") == "taught_pose"]
        assert pose["uncounted"] is True


def test_under_h_the_adapter_key_does_not_depend_on_return_neutering(monkeypatch):
    """Replaces A's fold (02:29Z: the key read used the read's own neutering) at the H merge (PR 48
    a5d75483, A+B 03:39Z): a judged read starts from an empty-arrival port, where neutering changes
    nothing, so `posed_keys` takes no neutering and the adapter's keys are the same under either.
    Control: the actor's neutering really changed between the two diagnoses."""
    import inspect

    from snn_data_lake.readout.posed_problem import PosedActor

    assert "return_neutered" not in inspect.signature(PosedActor.posed_keys).parameters
    with _two_problem_port(monkeypatch) as (_, adapter, twin, _calls):
        seen, real = [], PosedActor.posed_keys

        def recorded(self, episodes):
            out = real(self, episodes)
            seen.append((self.return_neutered, out["keys"], out["digests"]))
            return out

        monkeypatch.setattr(PosedActor, "posed_keys", recorded)
        for value in (True, False):
            twin.return_neutered = value
            adapter.diagnose()
        assert [n for n, _, _ in seen] == [True, False]
        assert seen[0][1:] == seen[1][1:]
