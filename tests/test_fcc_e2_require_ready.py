"""LANE E2 phase 1 (gap-analysis 2.3 item 2): require_ready's red and its control.

CanonicalGrowthAdapter.require_ready (src/snn_data_lake/growth/growth_loop.py) computes a
`missing` list through readiness() and then raises G9_A_UNREADY UNCONDITIONALLY, and
readiness() hardcodes four missing pieces even for a fully bound adapter -- so the
grow-attempt loop's constructor gate (GrowthLoop.__init__ at growth_loop.py:466) can never
pass, and grow -> stop -> attempt -> solved-or-UNSOLVED has never run end to end.
DESIGN-E2.md (worktree root) proposes the phase-2 fix; this file pins its contract with
the brief's two tests:

  RED      a fully bound adapter passes require_ready -- FAILS on base because the raise
           is unconditional and the bound-branch missing list is hardcoded.
  CONTROL  a piece left unbound still raises with that piece named -- PASSES on base and
           must keep passing after phase 2.

The bound state is installed BY HAND from the real canonical learner and the problem's
real registered construction epoch, mirroring bind_engine's own shape (growth_loop.py:
757-795): bind_engine needs a live Brain owner, which is minutes of construction and
belongs to the engine integration slice. _require_engine revalidates the binding (owner,
latch, sha256, actor factory) on every read, so the fixture cannot smuggle a drifted
binding past the gate. What this does NOT show: that bind_engine itself produces such a
binding on a real Brain, or that the loop then runs end to end.
"""

import copy
import hashlib
import json
import types

import pytest

from snn_data_lake.growth import growth_loop
from snn_data_lake.growth.growth_loop import LedgerError


def _bound_adapter(pid="ii.xor"):
    """A canonical adapter carrying the engine binding bind_engine would have installed."""
    from snn_data_lake.instruments import taught_problems as tp

    learner = tp.canonical_incumbent(seed=9900)
    problem = tp.PROBLEMS[pid]
    adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
    epoch = next(problem.teach_epochs(adapter.seed, 1))
    config = {
        "schedule": [[[t.text, t.role, t.label] for t in episode] for episode in epoch],
        "projections": {},
    }
    source = json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False)
    adapter._engine_binding = {
        "owner": types.SimpleNamespace(
            _r2_fault=None,
            brain=types.SimpleNamespace(_ixn=learner),
            _g9_actors={
                problem.id: types.SimpleNamespace(
                    factory={"engine_binding": copy.deepcopy(config)}
                )
            },
        ),
        "schedule": (tuple(tuple(episode) for episode in epoch),),
        "config": source,
        "sha256": hashlib.sha256(source.encode()).hexdigest(),
        "retention": {},
    }
    return adapter


# ---- (a) the RED: a fully bound adapter passes the gate (fails on base) --------------------


def test_a_fully_bound_adapter_passes_require_ready():
    """Red on base: the raise is unconditional and readiness hardcodes four missing pieces."""
    adapter = _bound_adapter()
    assert adapter.require_ready() is None  # base: raises G9_A_UNREADY right here
    assert adapter.readiness() == ()  # base: the hardcoded bound-branch list, not ()


# ---- (b) the CONTROLS: a piece left unbound still raises, named (pass on base) ---------------


def test_an_adapter_with_the_engine_binding_left_unbound_still_raises_naming_it():
    """Control: without the binding the gate refuses, naming the pieces the binding carries."""
    from snn_data_lake.instruments import taught_problems as tp

    learner = tp.canonical_incumbent(seed=9900)
    adapter = growth_loop.CanonicalGrowthAdapter(learner, tp.PROBLEMS["ii.xor"], seed=9900)
    with pytest.raises(LedgerError, match="G9_A_UNREADY") as refused:
        adapter.require_ready()
    message = str(refused.value)
    assert "retention_select" in message
    assert "actual grown-source/admission binding" in message


def test_a_bound_adapter_with_only_the_beta_piece_unbound_raises_naming_it():
    """Control: exactly one piece missing (the source-owned beta) is named in the refusal."""
    adapter = _bound_adapter()
    with pytest.raises(LedgerError, match="source-owned BETA baseline"):
        adapter.require_ready(sequence=True)
