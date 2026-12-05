"""The certificate's separator probe on a REAL Brain's learner (dated fix 2026-12-05,
certificate-afferents-1205.md section "live probe"): the probe is a copy without the brain's event
sink, so the diagnosis runs and the probe's reads reach neither the sink nor the lake."""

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


def _bind(brain):
    labels = list(brain.brain._ixn.responses)
    problem = PROBLEMS[PID]
    factory = {
        "problem_id": PID,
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
        brain, problem, factory=factory, teach_schedule=schedule, projections={}
    )


def test_diagnose_runs_on_a_real_brains_learner_and_the_probe_reaches_no_sink_or_lake():
    from snn_data_lake.substrate import home

    with _owner() as brain:
        adapter = _bind(brain)
        learner = brain.brain._ixn
        assert learner.event_sink is not None  # the bound Brain method that holds the lock
        assert adapter.diagnose() == "SEPARABLE"  # was: TypeError, cannot pickle '_thread.RLock'
        # the posed door's rows carry the frozen-only licence label (A+B, 2026-12-05)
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
