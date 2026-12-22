"""The certificate's separator probe on a REAL Brain's learner (dated fix 2026-12-05,
certificate-afferents-1205.md section "live probe"): the probe is a copy without the brain's event
sink, so the diagnosis runs and the probe's reads reach neither the sink nor the lake.

Gate 10 (2026-12-06, design gate10-posed-certificate-DESIGN-1206.md r1): a BOUND adapter now
certifies the posed read's code (`diagnose_posed`), so the chat-learner certificate these reds
pin is reached here through `capacity_certificate.diagnose` directly or through an UNBOUND
adapter on the same Brain learner (the branch that remains in
`CanonicalGrowthAdapter.diagnose`). Its kinds are "certificate on the chat learner (not the
taught learner)"."""

import gc
import os
from contextlib import contextmanager

from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter
from snn_data_lake.readout.taught_problems import PROBLEMS

SEED = 9900
PID = "ii.twin"  # separable: the only branch that builds the probe


@contextmanager
def _owner():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=SEED, persist=True)
        try:
            assert brain._r2_fault is None
            yield brain
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()
            del brain
            gc.collect()


def _bind(brain, pid=PID):
    labels = list(brain.brain._ixn.responses)
    problem = PROBLEMS[pid]
    projections = {
        "0": {
            "feed": [0.0] * 256,
            "return": [{"source": lab, "sign": 1, "weight": 0.2, "delay": 0} for lab in labels],
        }
    }
    factory = {
        "problem_id": pid,
        "labels": labels,
        "seed": SEED,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
    }
    schedule = tuple(tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(SEED, 3))
    return CanonicalGrowthAdapter.for_brain(
        brain, problem, factory=factory, teach_schedule=schedule, projections=projections
    )


def test_diagnose_runs_on_a_real_brains_learner_and_the_probe_reaches_no_sink_or_lake():
    from snn_data_lake.substrate import home

    with _owner() as brain:
        _bind(brain)
        learner = brain.brain._ixn
        adapter = CanonicalGrowthAdapter(learner, PROBLEMS[PID], seed=SEED)  # unbound: chat code
        assert learner.event_sink is not None  # the bound Brain method that holds the lock
        assert adapter.diagnose() == "SEPARABLE"  # was: TypeError, cannot pickle '_thread.RLock'
        assert adapter.last_diagnosis.log["licence"] == "frozen-only licence"
        assert adapter.evidence()["licence"] == adapter.evidence()["log"]["licence"]
        calls, real = [], learner.event_sink
        learner.event_sink = lambda *a, **k: calls.append(a) or real(*a, **k)
        weights = [list(n.w) for n in learner.neurons]
        size = os.path.getsize(home.knowledge_path())
        try:
            assert adapter.diagnose() == "SEPARABLE"
        finally:
            learner.event_sink = real
        assert calls == []
        assert [list(n.w) for n in learner.neurons] == weights
        assert os.path.getsize(home.knowledge_path()) == size


def _admit_one(brain, adapter):
    """One durable-born unit through the real ledger; its weights are a fixed random draw that, on
    the taught XOR items, removes the lift witness (checked below, not assumed)."""
    import random

    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
    from snn_data_lake.substrate import home

    rng = random.Random(0)
    w = tuple(rng.gauss(0, 1) for _ in range(52))
    unit = GrownUnit(0, w, rng.uniform(0.1, 1.5), 12, 1, (0.0,) * len(brain.brain._ixn.responses))
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    pid = adapter.problem.id
    ledger.open_problem(pid, adapter.problem.n_teach_codes(SEED))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )
    rows, ticket = admission(
        (unit,),
        pid,
        ledger.next_batch_id(),
        resolve_problem=lambda p: p == pid,
        known_unit=ledger.known_unit,
    )
    ledger.record_units((unit,), rows, pid, ledger.next_batch_id())
    ledger.record_spend(pid, 1, 3)
    adapter.admit((unit,), rows, ticket)
    return unit


def test_the_live_adapter_diagnoses_the_taught_items_with_the_learners_own_segment_and_queue():
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout.posed_problem import _chat_context, actor_context
    from snn_data_lake.readout.taught_problems import Reader

    with _owner() as brain:
        bound = _bind(brain, "ii.xor")
        learner = brain.brain._ixn
        adapter = CanonicalGrowthAdapter(learner, PROBLEMS["ii.xor"], seed=SEED)  # chat code
        assert adapter.diagnose() == "CAPACITY"
        before = adapter.evidence()
        assert before["licence"] == "frozen-only licence"  # nothing bound into the context yet
        _admit_one(brain, bound)
        # Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no context
        # to unnamed chat any more, so the adapter's chat learner holds the grown segment only
        # through a named chat-side read, installed here by hand (`Brain._g9_actor_context`)
        assert learner._g9_context is None
        actor = brain._g9_actors["ii.xor"]
        learner._g9_context = brain._g9_actor_context(actor, actor_context)
        assert learner._g9_context is not None
        seen, real = [], cc.diagnose

        def spy(learner_, texts, labels, history_texts=None, units=(), afferents=None, taught=None):
            seen.append((list(texts), list(labels), tuple(units), afferents, taught))
            return real(learner_, texts, labels, history_texts, units, afferents, taught)

        cc.diagnose = spy
        try:
            kind = adapter.diagnose()
        finally:
            cc.diagnose = real
        ((texts, labels, units, afferents, taught),) = seen
        assert taught == (adapter._texts, adapter._labels)  # the reader's span: the taught items
        # one queue: the units and the queue are the reader's own parse of the learner's context
        _, own_units, own_queue = _chat_context(learner)
        assert units == tuple(own_units) == bound.segment and afferents == own_queue
        # the taught items, never the validation items
        problem, reader = adapter.problem, Reader(learner, history=False)
        (epoch,) = problem.teach_epochs(SEED, 1)
        assert texts == [reader.text(e) for e in epoch] and labels == [e[-1].label for e in epoch]
        # after the admission the diagnosis can leave CAPACITY; the frozen code alone cannot
        assert kind != "CAPACITY"
        assert real(learner, texts, labels).kind == "CAPACITY"
        after = adapter.evidence()
        assert after["licence"] == "frozen + grown segment licence"
        assert after["scope"] == "canonical-frozen-plus-grown-segment"


def test_a_run_that_admits_nothing_reads_what_the_frozen_only_door_read():
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.readout.posed_problem import actor_context

    # starting case 1: a learner with NO context (the old call, argument for argument)
    bare = tp.canonical_incumbent(SEED)
    unbound = CanonicalGrowthAdapter(bare, PROBLEMS["ii.xor"], seed=SEED)
    assert bare._g9_context is None and unbound.diagnose() == "CAPACITY"
    alone = cc.diagnose(bare, unbound._texts, unbound._labels)
    assert unbound.last_diagnosis.witness.lam == alone.witness.lam
    assert unbound.evidence()["licence"] == "frozen-only licence"
    # starting case 2: a bound learner whose context holds ZERO units (the new argument path)
    with _owner() as brain:
        _bind(brain, "ii.xor")
        # Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the door publishes no context to
        # unnamed chat; the bound actor's zero-unit context is installed by hand as a named read
        assert brain.brain._ixn._g9_context is None
        actor = brain._g9_actors["ii.xor"]
        brain.brain._ixn._g9_context = brain._g9_actor_context(actor, actor_context)
        adapter = CanonicalGrowthAdapter(brain.brain._ixn, PROBLEMS["ii.xor"], seed=SEED)
        context = adapter.learner._g9_context
        assert context is not None and context["units"] == []
        kind = adapter.diagnose()
        frozen = cc.diagnose(adapter.learner, adapter._texts, adapter._labels)
        assert kind == frozen.kind == "CAPACITY"
        assert adapter.last_diagnosis.witness.lam == frozen.witness.lam
        assert adapter.evidence()["scope"] == "canonical-frozen-code-only"


def test_the_frozen_witness_probe_shares_no_plain_function_sink():
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout import taught_problems as tp

    learner = tp.canonical_incumbent(SEED)
    learner.stack = None
    calls = []
    learner.event_sink = lambda *a, **k: calls.append(
        a
    )  # atomic to deepcopy: the memo cannot strip it
    problem, reader = tp.PROBLEMS[PID], tp.Reader(learner)
    (epoch,) = problem.teach_epochs(SEED, 1)
    texts, labels = [reader.text(e) for e in epoch], [e[-1].label for e in epoch]
    assert cc.separating_witness(learner, texts, labels) is not None
    assert calls == [] and learner.event_sink is not None
