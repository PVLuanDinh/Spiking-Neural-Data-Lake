"""One-grower T2 + T3: labelled, ticketed percept admission at adoption; the ledger-bound restart.

Record: specs/022-unified-brain-arc/evidence/one-grower-t2t3-admission-1205.md (r3). Each guard
has a red here (the record's section 2 and the r2/r3 additions). Ledgers are explicit throwaway
paths (2.12a); the one persisting-brain red runs under throwaway_home. No live lake is touched.
"""

import hashlib
import io
import json

import numpy as np
import pytest

from snn_data_lake.gates import unit_label_gate as G
from snn_data_lake.growth import grower as GR
from snn_data_lake.growth.growth_loop import Ledger, LedgerError
from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
    growth_fingerprint,
)

SEED = 9000


def _engine(ledger=None, seed=SEED):
    eng = NeurogenesisSelfImprove(seed=seed, device="cpu")
    eng.unit_ledger = ledger
    return eng


def _grown(ledger=None, ticks=300, seed=SEED):
    eng = _engine(ledger, seed)
    SyntheticPerceptStream(seed=seed).drive(eng, ticks)
    assert eng.grown_units > 0, "the positive control grew nothing"
    return eng


@pytest.fixture
def ledger(tmp_path):
    return Ledger(str(tmp_path / "ledger.bin"), None)


def _live_births(ledger):
    retired = {e["unit_id"] for e in ledger.events() if e.get("kind") == "unit_retire"}
    return {
        r["unit_id"]: r
        for r in ledger.units()
        if r["problem_id"] == GR.PERCEPT_PROBLEM and r["unit_id"] not in retired
    }


# ---- T3: the admission ---------------------------------------------------------------------------
def test_adopted_rows_are_labelled_ticketed_journaled_units(ledger):
    eng = _grown(ledger)
    live = _live_births(ledger)
    assert sorted(live) == sorted(eng._unit_ids)
    for i, uid in enumerate(eng._unit_ids):
        row = live[uid]
        assert row["origin"] == "born" and row["encoder"] == "multimodal percept n=64"
        assert row["placement_source"] == GR.PLACEMENT_SOURCE
        assert row["placement_inputs"]["density_per_mm2"] == "DENSITY_FIXTURE_PER_MM2"
        w, b = eng._model.W[i].tolist(), float(eng._model.b[i])
        assert row["row_digest"] == GR.row_digest(w, b)
        assert eng.placement[i] == (row["position"][4], row["layer"], row["sign"])
    rep = eng.state()["admission"]
    assert set(rep) == {"admitted", "retired", "duplicate_rows", "candidates_drawn", "legacy_units"}
    assert rep["candidates_drawn"] > 0 and rep["legacy_units"] == 0
    assert not any(r.get("kind") == "problem" for r in ledger.rows()), "T3 writes no budget rows"


def test_the_ledger_does_not_move_the_fingerprint_or_the_placement(ledger):
    a, b = _grown(ledger), _grown(None)
    assert growth_fingerprint(a) == growth_fingerprint(b)
    assert a.placement == b.placement and a._unit_ids == b._unit_ids


def test_a_bare_engine_journals_nothing_and_keeps_its_tickets_in_memory():
    eng = _grown(None)
    assert eng.unit_ledger is None
    assert sorted(eng._journal) == sorted(eng._unit_ids)
    GR.check_active(eng._unit_ids, GR.model_digests(eng._model), eng._journal)


# ---- guard 1: one writer -------------------------------------------------------------------------
def test_guard1_the_live_instance_and_an_unpruned_fit_are_refused():
    eng = _grown(None)
    labels, ticket, batch = GR.label_percept(
        eng, n_before=0, n_after_fit=0, survivors=[], inherited=0
    )
    with pytest.raises(GR.AdmissionRefused, match="live model"):
        GR.admit_percept(
            eng, eng._model, labels, ticket, batch_id=batch, survivors=[], inherited=0, placed=[]
        )
    import copy

    fresh = copy.deepcopy(eng._model)
    fresh.pruned = False
    labels, ticket, batch = GR.label_percept(
        eng, n_before=0, n_after_fit=0, survivors=[], inherited=0
    )
    with pytest.raises(GR.AdmissionRefused, match="prune"):
        GR.admit_percept(
            eng, fresh, labels, ticket, batch_id=batch, survivors=[], inherited=0, placed=[]
        )


def test_guard4_a_fit_that_does_not_count_its_candidates_is_refused():
    import copy

    eng = _grown(None)
    m = copy.deepcopy(eng._model)
    del m.candidates_drawn
    labels, ticket, batch = GR.label_percept(
        eng, n_before=0, n_after_fit=0, survivors=[], inherited=0
    )
    with pytest.raises(GR.AdmissionRefused, match="guard 4"):
        GR.admit_percept(
            eng, m, labels, ticket, batch_id=batch, survivors=[], inherited=0, placed=[]
        )


def _tree(tmp_path, files):
    for rel, text in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return tmp_path


ENGINE_OK = (
    "class NeurogenesisSelfImprove:\n    def __init__(self):\n        self._model = None\n"
    "        self._unit_ids = []\n"
)


def test_guard1_static_rule_reds_each_planted_writer(tmp_path):
    eng_rel = "snn_data_lake/growth/neurogenesis_engine.py"
    root = _tree(tmp_path / "ok", {eng_rel: ENGINE_OK})
    assert G.model_writer_findings(src_root=root, writers=set()) == []
    plants = {
        "refit adopts directly": {
            eng_rel: ENGINE_OK + "    def _refit(self, model):\n        self._model = model\n"
        },
        "elsewhere": {"snn_data_lake/x.py": "def f(eng, m):\n    eng._model = m\n"},
        "rows elsewhere": {"snn_data_lake/x.py": "def f(eng, w):\n    eng._model.W = w\n"},
        "ids elsewhere": {"snn_data_lake/x.py": "def f(eng):\n    eng._unit_ids = []\n"},
        "legacy call": {"snn_data_lake/x.py": "def f(e):\n    migrate_legacy_percept(e)\n"},
    }
    for name, files in plants.items():
        root = _tree(tmp_path / name.replace(" ", "_"), {eng_rel: ENGINE_OK, **files})
        assert G.model_writer_findings(src_root=root, writers=set()), name
    # another class's own self._model is not the engine's (no finding)
    other = {"snn_data_lake/y.py": "class Y:\n    def f(self):\n        self._model = 1\n"}
    root = _tree(tmp_path / "other", {eng_rel: ENGINE_OK, **other})
    assert G.model_writer_findings(src_root=root, writers=set()) == []


def test_guard1_real_tree_is_clean():
    assert G.model_writer_findings() == []


# ---- guard 2: every active row is a journaled admitted row -------------------------------------
def _j(ids, digests):
    return dict(zip(ids, digests, strict=True))


def test_guard2_pairs_catch_extra_changed_dropped_and_swapped_rows():
    ids, dg = [1, 2, 3], ["a", "b", "a"]  # units 1 and 3 are identical rows
    assert GR.check_active(ids, dg, _j(ids, dg)) == 1  # tolerated, and counted
    reds = {
        "one row more than the tickets cover": ([1, 2, 3, 4], ["a", "b", "a", "c"]),
        "a row changed after its ticket": ([1, 2, 3], ["a", "x", "a"]),
        "drop one of two identical rows": ([1, 2], ["a", "b"]),
        "swap two different rows": ([1, 2, 3], ["b", "a", "a"]),
        "an id on two rows": ([1, 1, 3], ["a", "a", "a"]),
    }
    for name, (ids2, dg2) in reds.items():
        with pytest.raises(GR.AdmissionRefused):
            GR.check_active(ids2, dg2, _j(ids, dg))
        assert name


def test_guard2_a_row_installed_without_admission_is_refused_at_the_next_adoption(ledger):
    import torch

    eng = _grown(ledger, ticks=200)
    with torch.no_grad():
        eng._model.W[0, 0] += 1.0  # a path that skips admission rewrites a live row
    with pytest.raises(GR.AdmissionRefused, match="guard 2"):
        SyntheticPerceptStream(seed=SEED + 1).drive(eng, 400)


# ---- guard 3: write-ahead ------------------------------------------------------------------------
def test_guard3_birth_rows_are_durable_before_the_install(ledger, monkeypatch):
    eng = _grown(ledger, ticks=200)
    seen = []
    real = ledger.record_units

    def spy(units, *a, **k):
        seen.append([u.unit_id in eng._unit_ids for u in units])  # installed already?
        return real(units, *a, **k)

    monkeypatch.setattr(ledger, "record_units", spy)
    SyntheticPerceptStream(seed=SEED + 2).drive(eng, 400)
    assert seen, "no birth was journaled; the red has nothing to look at"
    assert not any(any(batch) for batch in seen), "a unit was installed before its birth row"


def test_guard3_a_crash_in_the_journal_installs_nothing(ledger, monkeypatch):
    eng = _grown(ledger, ticks=200)
    at_crash = {}

    def crash(*a, **k):
        at_crash.update(model=eng._model, ids=list(eng._unit_ids))
        raise OSError("lake write failed")

    monkeypatch.setattr(ledger, "record_units", crash)
    with pytest.raises(OSError):
        SyntheticPerceptStream(seed=SEED + 2).drive(eng, 400)
    assert eng._model is at_crash["model"] and eng._unit_ids == at_crash["ids"]


def test_extra_birth_fields_cannot_overwrite_the_birth_row(ledger):
    from snn_data_lake.growth.grown_code import GrownUnit

    eng = _engine(ledger)
    labels, _ticket, batch = GR.label_percept(
        eng, n_before=0, n_after_fit=1, survivors=[0], inherited=0
    )
    u = GrownUnit(labels[0]["unit_id"], (0.0,), 0.0, 15, labels[0]["sign"], ())
    with pytest.raises(LedgerError, match="overwrite"):
        ledger.record_units([u], labels, GR.PERCEPT_PROBLEM, batch, extra={u.unit_id: {"sign": 1}})


# ---- T2: the restart -----------------------------------------------------------------------------
def _rewrite(blob, **arrays):
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        data = {k: z[k] for k in z.files}
    for k, v in arrays.items():
        if v is None:
            data.pop(k, None)
        else:
            data[k] = v
    buf = io.BytesIO()
    np.savez(buf, **data)
    return buf.getvalue()


def test_restart_restores_against_the_ledger_and_counts_the_lag(ledger):
    eng = _grown(ledger)
    blob = eng.growth_state_bytes()
    SyntheticPerceptStream(seed=SEED + 3).drive(eng, 200)  # refits after the save: the lag
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob)
    assert growth_fingerprint(dst) != 0 and dst.growth_refused is None
    assert dst.last_restore["rows"] == len(dst._unit_ids)
    lagged = len({r["unit_id"] for r in ledger.units()} - set(dst._unit_ids))
    assert dst.last_restore["lag_units"] == lagged


def test_restart_reds_a_planted_blob_rows_divergence_and_fails_safe(ledger):
    eng = _grown(ledger)
    blob = eng.growth_state_bytes()
    with np.load(io.BytesIO(blob)) as z:
        W, ids = z["W"].copy(), z["unit_ids"].copy()
    n_rows = len(ledger.rows())
    W2 = W.copy()
    W2[0, 0] += 1.0
    swapped = ids.copy()
    if len(ids) > 1:
        swapped[[0, 1]] = swapped[[1, 0]]
    reds = {
        "changed row": _rewrite(blob, W=W2),
        "swapped ids": _rewrite(blob, unit_ids=swapped),
        "unknown id": _rewrite(blob, unit_ids=ids + 10_000),
    }
    for name, bad in reds.items():
        dst = _engine(ledger)
        assert not dst.restore_growth_state(bad), name
        assert dst._model is None and dst.growth_refused and dst.growth_restore_faults == 1
        SyntheticPerceptStream(seed=SEED).drive(dst, 200)
        assert dst._model is None, "growth must stay closed after a refused restart"
        assert len(ledger.rows()) == n_rows, "a refused restart writes nothing (no repair row)"


def test_a_post_cutover_blob_with_no_birth_rows_is_refused_not_migrated(ledger, tmp_path):
    blob = _grown(None).growth_state_bytes()  # carries unit_ids: written after the cutover
    empty = Ledger(str(tmp_path / "empty.bin"), None)
    dst = _engine(empty)
    assert not dst.restore_growth_state(blob, migrate_legacy=True)
    assert empty.rows() == [] and "no birth row" in dst.growth_refused


# ---- the legacy migration (copies only) ----------------------------------------------------------
def _legacy_blob():
    return _rewrite(_grown(None).growth_state_bytes(), unit_ids=None)


def test_a_pre_ledger_blob_without_the_owners_go_is_refused(ledger):
    dst = _engine(ledger)
    assert not dst.restore_growth_state(_legacy_blob())
    assert "owner's go" in dst.growth_refused and ledger.rows() == []


def test_legacy_migration_writes_one_batch_and_a_marker(ledger):
    blob = _legacy_blob()
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob, position=42, migrate_legacy=True)
    legacy = [e for e in ledger.events() if e["kind"] == "legacy_unit"]
    (marker,) = [e for e in ledger.events() if e["kind"] == "legacy_migration"]
    assert len(legacy) == marker["n_units"] == dst.grown_units
    assert [e["row_digest"] for e in legacy] == GR.model_digests(dst._model)
    assert marker["row_digests"] == [e["row_digest"] for e in legacy]
    sha = hashlib.sha256(blob).hexdigest()
    for e in legacy:
        assert e["origin"] == "legacy" and e["ticket"] is None and e["placement"] is None
        assert e["problem_id"] == GR.LEGACY_PROBLEM != GR.PERCEPT_PROBLEM
        assert e["growth_record_sha256"] == sha and e["growth_record_position"] == 42
        assert e["code_commit"] and e["migrated_at"]
    assert ledger.units() == [], "legacy units are never born"
    assert dst._legacy_ids == set(dst._unit_ids)
    # legacy units are reported apart from admitted growth
    SyntheticPerceptStream(seed=SEED + 4).drive(dst, 300)
    rep = dst.state()["admission"]
    assert rep is not None and rep["legacy_units"] >= 0


def test_legacy_reds(ledger, tmp_path):
    blob = _legacy_blob()
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob, migrate_legacy=True)
    # a second legacy batch after the marker
    again = _engine(ledger)
    with pytest.raises(GR.AdmissionRefused, match="already"):
        GR.migrate_legacy_percept(again, ["d"], [[0.0]], [0.0], blob_sha256="x", blob_position=1)
    # a count mismatch / an extra row: one more legacy row than the marker covers
    ledger.record_event(
        {"kind": "legacy_unit", "unit_id": 99_999, "row_digest": "zz", "problem_id": "x"}
    )
    with pytest.raises(GR.AdmissionRefused, match="count or digests"):
        GR.fold_percept_journal(ledger)
    # a legacy row after a gated birth
    born = Ledger(str(tmp_path / "born.bin"), None)
    _grown(born, ticks=200)
    born.record_event({"kind": "legacy_migration", "n_units": 0, "row_digests": []})
    with pytest.raises(GR.AdmissionRefused, match="after a gated percept birth"):
        GR.fold_percept_journal(born)
    with pytest.raises(GR.AdmissionRefused, match="gated percept births"):
        GR.migrate_legacy_percept(
            _engine(born), ["d"], [[0.0]], [0.0], blob_sha256="x", blob_position=1
        )


def test_a_persisting_brain_refuses_pre_ledger_growth_without_the_go(tmp_path):
    """The record's persisting-brain red: the Brain binds the ledger over its owner store, and a
    pre-ledger growth record in its lake is refused (fail safe), with nothing written."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.save_growth(_legacy_blob())
        b = make_brain(seed=7, persist=True)
        try:
            assert b.neuro.unit_ledger is not None
            assert b.neuro._model is None and "owner's go" in b.neuro.growth_refused
            assert not any(
                e.get("kind") in ("legacy_unit", "legacy_migration")
                for e in b.neuro.unit_ledger.rows()
            )
        finally:
            b.close()
        nb = make_brain(seed=7, persist=False)
        try:
            assert nb.neuro.unit_ledger is None
        finally:
            nb.close()


# ---- gates ---------------------------------------------------------------------------------------
def test_density_literal_red_and_the_real_tree(tmp_path):
    assert G.density_literal_findings() == []
    for i, lit in enumerate(["2.7e4", "27000.0", "2.7e+4", "27_000", "-(1.0)", "3 * 9000"]):
        root = _tree(tmp_path / f"t{i}", {"m.py": f"f(density_per_mm2={lit})\n"})
        assert G.density_literal_findings(src_root=root) == ["m.py:1"], lit
    root = _tree(tmp_path / "ok", {"m.py": "f(density_per_mm2=DENSITY_FIXTURE_PER_MM2)\n"})
    assert G.density_literal_findings(src_root=root) == []


def test_provisional_debt_reds_past_its_date_and_when_stale():
    assert G.provisional_findings(today="2026-12-05") == []
    late = G.provisional_findings(today="2027-01-01")
    assert len(late) == len(G.KNOWN_PROVISIONAL) and all("expired" in f for f in late)
    stale = G.provisional_findings(
        today="2026-12-05", table={"snn_data_lake/growth/grower.py::gone": ("o", "w", "2026-12-31")}
    )
    assert stale == ["snn_data_lake/growth/grower.py::gone [stale: no such function]"]


def test_the_candidate_exemption_is_one_named_function_and_stale_checked():
    assert set(G.CANDIDATE_COMPUTATION) == {"snn_data_lake/growth/ng_snn.py::NGSNN.fit"}
    assert G.KNOWN_UNGATED_ROW_GROWTH == {}
    assert G.stale_known(out_of_scope={"snn_data_lake/x.py::gone": "r"}) == [
        "snn_data_lake/x.py::gone"
    ]
    assert G.row_growth_findings() == []
    assert json.dumps(G.GROWN_SEGMENTS["neurogenesis_engine"][4]).endswith('admit_percept"')
