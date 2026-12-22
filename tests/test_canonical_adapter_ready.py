"""LANE E2 (gap-analysis 2.3 item 2): require_ready is a gate, not a wall.

PHASE 1: src/ is untouched this round. These tests pin the contract of the
phase-2 change proposed in DESIGN-E2.md (worktree root; the src diff itself is
e2-round1-src.patch), so the red below fails on the base and every control
passes on the base and must keep passing after the change lands.

CanonicalGrowthAdapter.require_ready computes `missing` and then raises
G9_A_UNREADY unconditionally, so no adapter can ever be ready, and the audit
read the hardcoded missing pieces (retention_select, the actual grown-source/
admission binding) as unbuilt engine debt. Those two pieces are built on the
class itself -- read_retention (A14 select reads) and admit (durable births,
ticket, installation) -- and the grow-attempt loop's whole adapter surface
(diagnose/segment/admit/attempt) exists once bind_engine has run. The pinned
contract: the gate refuses exactly what is missing and passes a fully bound
adapter, while every debt that remains (the one-shot final read, the G6
carrier, the source-owned beta) stays refused at its own site.

The bound state is installed BY HAND from the real canonical learner and the
problem's real registered construction epoch: bind_engine needs a live Brain
owner, which is minutes of construction and belongs to the engine integration
tests. _require_engine revalidates the binding (owner, latch, sha256, actor
factory) on every read, so the fixture cannot smuggle a drifted binding past
the gate; what it does NOT show is that bind_engine itself produces such a
binding on a real Brain, or that the loop then runs end to end.

E2d (2026-11-17, DESIGN-E2b sections 6-7): all four readiness pieces are BUILT,
so the gate reds below are now pins of the built state; the phase-1 one-shot
final-read control was superseded per DESIGN-E2b 6.5 (this hand-bound fixture
has no lake) and is replaced by the durable-record control: the refusal reads
the retention_final row from the lake, not the adapter's memory.
"""

import copy
import hashlib
import json
import threading
import types

import pytest

from snn_data_lake.growth import growth_loop
from snn_data_lake.growth.capacity_certificate import item_ranks
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError, make_admission
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

ADMISSION = make_admission(
    site=(0.5 / 14, 1.5 / 4),
    centre_um=(0.0, 0.0),
    density_per_mm2=DENSITY_FIXTURE_PER_MM2,
    seed=9000,
)


def _canonical_fixture(pid="ii.xor"):
    """The real canonical incumbent learner and its registered problem (no Brain)."""
    from snn_data_lake.readout import taught_problems as tp

    return tp.canonical_incumbent(seed=9900), tp.PROBLEMS[pid]


def _bound_adapter(pid="ii.xor"):
    """A canonical adapter with the engine binding bind_engine would have installed."""
    # The schedule is the problem's REAL registered construction epoch (the same one the
    # adapter froze at __init__), so the config mirrors bind_engine's shape from actual
    # registered turns, not an invented one.
    learner, problem = _canonical_fixture(pid)
    adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
    epoch = next(problem.teach_epochs(adapter.seed, 1))
    config = {
        "schedule": [[[t.text, t.role, t.label] for t in episode] for episode in epoch],
        "projections": {},
    }
    source = json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False)
    adapter._engine_binding = {
        "owner": types.SimpleNamespace(
            # E2e round 2: every bound read path (bind_engine, admit, attempt and
            # read_retention's critical section) holds the real owner's R2 lock
            # (Brain sets threading.RLock, engine/brain.py:5756, re-entrant); the
            # fake owner mirrors it because the adapter's bound contract requires it.
            _r2_lock=threading.RLock(),
            _r2_fault=None,
            brain=types.SimpleNamespace(_ixn=learner),
            _g9_actors={
                problem.id: types.SimpleNamespace(
                    factory={"engine_binding": copy.deepcopy(config)},
                    # gate 10 (2026-12-06): a bound adapter certifies the actor's posed code; this
                    # fake actor's "posed code" is the learner's own rank code of the taught texts
                    # arm=None: no arm keeps gate 10 point 6's reading (branch K reads
                    # actor.reader.arm since 666697933; a real reader always carries one)
                    reader=types.SimpleNamespace(learner=learner, arm=None),
                    units=(),
                    return_neutered=False,
                    posed_keys=lambda episodes: {
                        "keys": item_ranks(learner, adapter._texts),
                        "turns": [tuple(e) for e in episodes],
                        "digests": {},
                    },
                )
            },
        ),
        "schedule": (tuple(tuple(episode) for episode in epoch),),
        "config": source,
        "sha256": hashlib.sha256(source.encode()).hexdigest(),
        "retention": {},
    }
    return adapter


# ---- the gate passes a fully bound adapter (RED on the base) -------------------------------


def test_a_fully_bound_adapter_reports_nothing_missing_and_passes_the_gate():
    """Red on base: readiness hardcoded four missing pieces and require_ready always raised."""
    adapter = _bound_adapter()
    assert adapter.readiness() == ()
    assert adapter.require_ready() is None


def test_a_fully_bound_adapters_evidence_reports_no_missing_pieces():
    """Red on base: evidence hardcoded the unbound _MISSING list for every adapter."""
    adapter = _bound_adapter()
    adapter.diagnose()  # whatever kind it certifies: the evidence row must report THIS adapter
    assert adapter.evidence()["missing"] == []


def test_the_growth_loop_accepts_a_fully_bound_canonical_adapter(tmp_path):
    """Red on base: GrowthLoop's ctor gate raised G9_A_UNREADY unconditionally."""
    adapter = _bound_adapter()
    loop = growth_loop.GrowthLoop(
        adapter,
        adapter.problem.id,
        Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=1.5)),
        lambda n: [],
        9,
        admission=ADMISSION,
        resolve_problem=lambda p: True,
        uncounted=True,  # gate 10 (2026-12-06): diagnosis on needs an uncounted mark
    )
    assert loop.learner is adapter and loop.batch == 9


# ---- controls: the debts that remain stay refused at their own sites -----------------------


def test_an_unbound_adapter_is_still_refused_with_every_missing_piece():
    """Control: without the engine binding the gate still walls off all four pieces."""
    learner, problem = _canonical_fixture()
    adapter = growth_loop.CanonicalGrowthAdapter(learner, problem, seed=9900)
    with pytest.raises(LedgerError, match="G9_A_UNREADY") as refused:
        adapter.require_ready()
    assert all(name in str(refused.value) for name in adapter._MISSING)


def test_a_bound_adapter_still_refuses_the_sequence_family_without_beta():
    """Control: readiness passing does not drop the source-owned beta requirement."""
    adapter = _bound_adapter()
    with pytest.raises(LedgerError, match="BETA"):
        adapter.require_ready(sequence=True)


def test_a_bound_adapter_with_a_positive_spend_baseline_still_requires_beta(tmp_path):
    """Control: an actual baseline needs beta even when the caller omits the flag."""
    adapter = _bound_adapter()
    ledger = Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=None))
    ledger.open_problem("solved", n_codes=4)
    ledger.record_spend("solved", 10, evals=0)
    ledger.record_attempt("solved", solved=True)
    assert ledger.baseline() == 10
    with pytest.raises(LedgerError, match="BETA"):
        adapter.require_ready(ledger=ledger)


def test_a_bound_adapter_refuses_a_final_read_the_durable_record_marks_consumed(
    tmp_path, monkeypatch
):
    """Control: piece 4's refusal reads the durable lake row, never the adapter's memory."""
    from snn_data_lake.instruments.joint_mask_search import Meter
    from snn_data_lake.substrate import home

    meter = Meter(None)  # never consulted past its frozen flag and winner
    meter.freeze((True,))
    lake = tmp_path / "lake.bin"
    Ledger(lake, BudgetValues(first=52, beta=1.5)).record_event(
        {"kind": "retention_final", "problem_id": "ii.xor", "winner": [True], "consumed": True}
    )
    monkeypatch.setattr(home, "knowledge_path", lambda: str(lake))
    adapter = _bound_adapter()
    with pytest.raises(LedgerError, match="G9_RETENTION_FINAL_CONSUMED"):
        adapter.read_retention(adapter.problem.id, meter=meter)
    # the row stays the one durable fact: a fresh view over the same lake row refuses again
    assert Ledger(lake, BudgetValues(first=52, beta=1.5)).events()[-1]["kind"] == "retention_final"


def test_an_unfrozen_meter_cannot_reach_the_final_read_either():
    """Control: the selection-leak guard still stands in front of the final read."""
    from snn_data_lake.instruments.joint_mask_search import SelectionLeak

    adapter = _bound_adapter()
    with pytest.raises(SelectionLeak, match="before the winner was frozen"):
        adapter.read_retention(adapter.problem.id, meter=object())


def test_a_drifted_binding_is_refused_before_readiness_is_reported():
    """Control: readiness validates the binding, so a drifted actor factory cannot pass."""
    adapter = _bound_adapter()
    actor = adapter._engine_binding["owner"]._g9_actors[adapter.problem.id]
    actor.factory["engine_binding"]["schedule"] = []
    with pytest.raises(LedgerError, match="G9_ENGINE_CONFIG_DRIFT"):
        adapter.readiness()


def test_a_closed_latch_is_refused_before_readiness_is_reported():
    """Control: a latched owner closes the binding even on a ready-shaped adapter."""
    adapter = _bound_adapter()
    adapter._engine_binding["owner"]._r2_fault = RuntimeError("latched")
    with pytest.raises(LedgerError, match="binding is closed"):
        adapter.readiness()
