"""One-grower T2 + T3: labelled, ticketed percept admission at adoption; the ledger-bound restart.

Record: specs/022-unified-brain-arc/evidence/one-grower-t2t3-admission-1205.md (r3). Each guard
has a red here (the record's section 2 and the r2/r3 additions). Ledgers are explicit throwaway
paths (2.12a); the one persisting-brain red runs under throwaway_home. No live lake is touched.
"""

import hashlib
import io
import json
import math
from datetime import date, timedelta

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
        assert row["placement_inputs"]["density_per_mm2"] == 1.1e5  # adopted 2026-12-05
        assert "assumed, not measured" in row["placement_inputs"]["density_source"]
        w, b = eng._model.W[i].tolist(), float(eng._model.b[i])
        assert row["row_digest"] == GR.row_digest(w, b)
        assert eng.placement[i] == (row["position"][4], row["layer"], row["sign"])
    rep = eng.state()["admission"]
    assert set(rep) == {"admitted", "retired", "duplicate_rows", "candidates_drawn", "legacy_units"}
    assert isinstance(rep["candidates_drawn"], int) and rep["legacy_units"] == 0  # T5: may be 0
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
    # the adoption raises; the T5 commit (which checks first when a candidate is due) closes growth
    try:
        SyntheticPerceptStream(seed=SEED + 1).drive(eng, 400)
    except GR.AdmissionRefused as exc:
        assert "guard 2" in str(exc)
    else:
        assert eng.growth_refused and "guard 2" in eng.growth_refused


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


def _drop_row(blob, i):
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        data = {k: z[k] for k in z.files}
    for k in (
        "W",
        "b",
        "beta",
        "batch_beta",
        "unit_ids",
        "place_depth",
        "place_layer",
        "place_sign",
    ):
        if k in data:
            data[k] = np.delete(data[k], i, axis=0)
    data["n_units"] = np.array(int(data["n_units"]) - 1)
    buf = io.BytesIO()
    np.savez(buf, **data)
    return buf.getvalue()


def test_restart_is_exact_to_the_watermark_and_reconciles_after_it(ledger):
    eng = _grown(ledger)
    blob = eng.growth_state_bytes()
    with np.load(io.BytesIO(blob)) as z:
        assert int(z["ledger_watermark"]) == len(ledger.rows())
    SyntheticPerceptStream(seed=SEED + 3).drive(eng, 300)  # refits after the save
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob), dst.growth_refused
    live = _live_births(ledger)
    # ledger and brain agree: every live birth is active, nothing retired came back
    assert sorted(dst._unit_ids) == sorted(live)
    rep = dst.last_restore
    assert rep["rows"] == len(dst._unit_ids) == dst.grown_units
    with np.load(io.BytesIO(blob)) as z:
        saved = set(z["unit_ids"].tolist())
    assert rep["dropped"] == len(saved - set(live))
    assert rep["reinstalled"] == len(set(live) - saved)
    assert rep["dropped"] + rep["reinstalled"] > 0, "the run made no change after the save"
    for i, uid in enumerate(dst._unit_ids):
        assert (
            GR.row_digest(dst._model.W[i].tolist(), float(dst._model.b[i]))
            == live[uid]["row_digest"]
        )
    assert dst._batch_beta.shape == dst._model.beta.shape
    SyntheticPerceptStream(seed=SEED + 5).drive(dst, 200)  # and it keeps growing cleanly


def test_a_restart_that_rebuilds_the_rows_keeps_a_narrower_instrument(ledger):
    """The online readout widened the live beta after the last solve; the rows born after the save
    join the instrument at its own width (2026-12-30)."""
    eng = _grown(ledger)
    blob = eng.growth_state_bytes()
    with np.load(io.BytesIO(blob)) as z:
        beta, inst, ids = z["beta"], z["batch_beta"], z["unit_ids"].tolist()
    wide = np.hstack([beta, np.zeros((len(beta), 1), beta.dtype)])
    blob = _rewrite(blob, beta=wide, m_out=np.array(wide.shape[1]))
    SyntheticPerceptStream(seed=SEED + 3).drive(eng, 300)  # refits after the save
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob), dst.growth_refused
    assert dst.last_restore["dropped"] + dst.last_restore["reinstalled"] > 0
    assert dst._batch_beta.shape == (dst._model.beta.shape[0], inst.shape[1])
    for row, uid in zip(dst._batch_beta.numpy(), dst._unit_ids, strict=True):
        assert np.array_equal(row, inst[ids.index(uid)] if uid in ids else np.zeros_like(row))


def test_restart_reds_a_dropped_save_and_a_retired_unit_in_the_save(ledger):
    eng = _grown(ledger)
    blob = eng.growth_state_bytes()
    n_rows = len(ledger.rows())
    dst = _engine(ledger)
    assert not dst.restore_growth_state(_drop_row(blob, 0)), "a save that dropped a row"
    assert "guard 2" in dst.growth_refused
    with np.load(io.BytesIO(blob)) as z:
        first = int(z["unit_ids"][0])
    ledger.record_event(
        {"kind": "unit_retire", "unit_id": first, "problem_id": GR.PERCEPT_PROBLEM, "tick": 0}
    )
    late_wm = _rewrite(blob, ledger_watermark=np.array(len(ledger.rows()), dtype=np.int64))
    dst = _engine(ledger)
    assert not dst.restore_growth_state(late_wm), (
        "a unit retired before the watermark is in the save"
    )
    # the same retirement AFTER the watermark is honoured: the unit is dropped, never brought back
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob) and first not in dst._unit_ids
    beyond = _rewrite(blob, ledger_watermark=np.array(10**6, dtype=np.int64))
    dst = _engine(ledger)
    assert not dst.restore_growth_state(beyond) and "watermark" in dst.growth_refused
    no_wm = _rewrite(blob, ledger_watermark=None)
    dst = _engine(ledger)
    assert not dst.restore_growth_state(no_wm)
    assert len(ledger.rows()) == n_rows + 1, "refusals write nothing"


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


def test_restore_fails_closed_when_the_ledger_holds_units_and_the_blob_does_not_install(
    ledger, monkeypatch
):
    """Reviewer A C1: a missing, foreign, broken or mis-shaped blob, or an error inside the rebuild,
    on an engine whose ledger holds active percept units, CLOSES growth: no birth is written."""
    eng = _grown(ledger)
    blob = eng.growth_state_bytes()
    n_rows = len(ledger.rows())
    with np.load(io.BytesIO(blob)) as z:
        b = z["b"].copy()
    bad = {
        "missing blob": None,
        "corrupt blob": blob[: len(blob) // 2],
        "wrong format": _rewrite(blob, fmt=np.array("not-a-growth-format")),
        "missing array": _rewrite(blob, beta=None),
        "shape mismatch": _rewrite(blob, b=b[:-1]),
    }
    for name, planted in bad.items():
        dst = _engine(ledger)
        assert not dst.restore_growth_state(planted), name
        assert dst.growth_refused and "active units" in dst.growth_refused, name
        SyntheticPerceptStream(seed=SEED).drive(dst, 200)
        assert dst._model is None, f"{name}: growth must stay closed"
        assert len(ledger.rows()) == n_rows, f"{name}: no birth may be journalled"

    def boom(*a, **k):
        raise KeyError("planted rebuild fault")

    monkeypatch.setattr(GR, "fold_percept_journal", boom)  # inside the rebuild AND the C1 check
    dst = _engine(ledger)
    assert not dst.restore_growth_state(blob)
    assert dst.growth_refused and "KeyError" in dst.growth_refused
    monkeypatch.undo()
    SyntheticPerceptStream(seed=SEED).drive(dst, 200)
    assert dst._model is None and len(ledger.rows()) == n_rows


def test_restore_with_no_blob_stays_open_on_a_first_boot_and_without_a_ledger(ledger):
    """Control: no active percept unit in the ledger (a first boot), or no ledger at all, keeps the
    old contract -- nothing restored, growth open."""
    for led in (ledger, None):
        dst = _engine(led)
        assert not dst.restore_growth_state(None)
        assert dst.growth_refused is None
        SyntheticPerceptStream(seed=SEED).drive(dst, 300)
        assert dst._model is not None and dst.grown_units > 0


def test_a_post_cutover_blob_with_no_birth_rows_is_refused_not_migrated(tmp_path):
    blob = _grown(None).growth_state_bytes()  # carries unit_ids: written after the cutover
    empty = Ledger(str(tmp_path / "empty.bin"), None)
    dst = _engine(empty)
    assert not dst.restore_growth_state(blob, migrate_legacy=True)
    assert empty.rows() == [] and dst.growth_refused


# ---- the legacy migration (copies only) ----------------------------------------------------------
def _legacy_blob():
    return _rewrite(_grown(None).growth_state_bytes(), unit_ids=None, ledger_watermark=None)


def test_a_pre_ledger_blob_without_the_owners_go_is_refused(ledger):
    dst = _engine(ledger)
    assert not dst.restore_growth_state(_legacy_blob())
    assert "owner's go" in dst.growth_refused and ledger.rows() == []


def test_legacy_migration_writes_the_marker_first_then_one_row_per_unit(ledger):
    blob = _legacy_blob()
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob, position=42, migrate_legacy=True), dst.growth_refused
    rows = ledger.rows()
    assert rows[0]["kind"] == "legacy_migration"
    legacy = [e for e in rows if e["kind"] == "legacy_unit"]
    marker = rows[0]
    assert len(legacy) == marker["n_units"] == dst.grown_units
    assert [e["row_digest"] for e in legacy] == GR.model_digests(dst._model)
    assert marker["row_digests"] == [e["row_digest"] for e in legacy]
    assert marker["unit_ids"] == [e["unit_id"] for e in legacy] == dst._unit_ids
    sha = hashlib.sha256(blob).hexdigest()
    for e in legacy:
        assert e["origin"] == "legacy" and e["ticket"] is None and e["placement"] is None
        assert e["problem_id"] == GR.LEGACY_PROBLEM != GR.PERCEPT_PROBLEM
        assert e["growth_record_sha256"] == sha and e["growth_record_position"] == 42
        assert e["code_commit"] and e["migrated_at"]
    assert ledger.units() == [], "legacy units are never born"
    assert dst._legacy_ids == set(dst._unit_ids)
    SyntheticPerceptStream(seed=SEED + 4).drive(dst, 300)
    rep = dst.state()["admission"]
    assert rep is not None and rep["legacy_units"] <= len(dst._legacy_ids)
    # a later save carries ids and a watermark, and restores exactly against the legacy rows
    again = _engine(ledger)
    assert again.restore_growth_state(dst.growth_state_bytes()), again.growth_refused


def test_a_crash_after_row_k_is_finished_by_a_rerun(ledger, monkeypatch):
    blob = _legacy_blob()
    real = ledger.record_event
    written = {"n": 0}

    def crashy(row):
        if row.get("kind") == "legacy_unit":
            if written["n"] == 2:
                raise OSError("power cut")
            written["n"] += 1
        return real(row)

    monkeypatch.setattr(ledger, "record_event", crashy)
    crashed = _engine(ledger)  # reviewer A C1: the crash is a refusal (growth closed), not a raise
    assert not crashed.restore_growth_state(blob, migrate_legacy=True)
    assert "OSError" in crashed.growth_refused
    monkeypatch.setattr(ledger, "record_event", real)
    with pytest.raises(GR.AdmissionRefused, match="incomplete"):
        GR.fold_percept_journal(ledger)
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob, migrate_legacy=True), dst.growth_refused
    rows = ledger.rows()
    assert sum(r["kind"] == "legacy_migration" for r in rows) == 1
    legacy = [r for r in rows if r["kind"] == "legacy_unit"]
    assert len(legacy) == rows[0]["n_units"] == dst.grown_units
    # an idempotent re-run writes nothing more
    n = len(rows)
    assert _engine(ledger).restore_growth_state(blob, migrate_legacy=True)
    assert len(ledger.rows()) == n


def test_legacy_reds(ledger, tmp_path):
    blob = _legacy_blob()
    dst = _engine(ledger)
    assert dst.restore_growth_state(blob, migrate_legacy=True)
    # a migration of a different growth record after the marker
    with pytest.raises(GR.AdmissionRefused, match="different growth record"):
        GR.migrate_legacy_percept(
            _engine(ledger), ["d"], [[0.0]], [0.0], blob_sha256="x", blob_position=1
        )
    # an extra legacy row the marker does not plan
    ledger.record_event(
        {"kind": "legacy_unit", "unit_id": 99_999, "row_digest": "zz", "problem_id": "x"}
    )
    with pytest.raises(GR.AdmissionRefused, match="count or digests"):
        GR.fold_percept_journal(ledger)
    # a legacy row after a gated birth
    born = Ledger(str(tmp_path / "born.bin"), None)
    _grown(born, ticks=200)
    born.record_event({"kind": "legacy_migration", "n_units": 0, "unit_ids": [], "row_digests": []})
    with pytest.raises(GR.AdmissionRefused, match="after a gated percept birth"):
        GR.fold_percept_journal(born)
    with pytest.raises(GR.AdmissionRefused):
        GR.migrate_legacy_percept(
            _engine(born), ["d"], [[0.0]], [0.0], blob_sha256="x", blob_position=1
        )
    # the growth record must precede the ledger's first percept row in lake order
    fresh = Ledger(str(tmp_path / "fresh.bin"), None)
    with pytest.raises(GR.AdmissionRefused, match="lake order"):
        GR.migrate_legacy_percept(
            _engine(fresh), ["d"], [[0.0]], [0.0], blob_sha256="x", blob_position=9, ledger_start=5
        )
    assert fresh.rows() == []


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


def test_a_persisting_brain_closes_growth_when_the_lake_read_fails(monkeypatch):
    """Reviewer A, C1 leftover: load_growth raising inside _make_neuro, while the ledger holds
    active percept units (planted through the fold), closes growth; with no active unit it stays
    open."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    def broken(*a, **k):
        raise OSError("planted lake read fault")

    monkeypatch.setattr(home, "load_growth", broken)
    with home.throwaway_home():
        b = make_brain(seed=7, persist=True)  # first boot: no active unit, growth open
        try:
            assert b.neuro.unit_ledger is not None and b.neuro.growth_refused is None
        finally:
            b.close()
        monkeypatch.setattr(GR, "fold_percept_journal", lambda *a, **k: ({1: "d"}, {}, set(), None))
        b = make_brain(seed=7, persist=True)
        try:
            assert b.neuro.growth_refused and "active units" in b.neuro.growth_refused
        finally:
            b.close()


# ---- gates ---------------------------------------------------------------------------------------
def test_density_literal_red_and_the_real_tree(tmp_path):
    assert G.density_literal_findings() == []
    for i, lit in enumerate(["2.7e4", "27000.0", "2.7e+4", "27_000", "-(1.0)", "3 * 9000"]):
        root = _tree(tmp_path / f"t{i}", {"m.py": f"f(density_per_mm2={lit})\n"})
        assert G.density_literal_findings(src_root=root) == ["m.py:1"], lit
    root = _tree(tmp_path / "ok", {"m.py": "f(density_per_mm2=DENSITY_ASSUMED_PER_MM2)\n"})
    assert G.density_literal_findings(src_root=root) == []


def test_provisional_debt_reds_past_its_date_and_when_stale():
    assert G.provisional_findings(today="2026-12-05") == []
    # each row by its own date: quiet on it, red the day after
    for key, row in G.KNOWN_PROVISIONAL.items():
        last = date.fromisoformat(row[2])
        assert G.provisional_findings(today=str(last), table={key: row}) == []
        late = G.provisional_findings(today=str(last + timedelta(days=1)), table={key: row})
        assert late == [f"{key} [expired {last}]"]
    migration = G.KNOWN_PROVISIONAL["snn_data_lake/growth/grower.py::migrate_legacy_percept"]
    assert migration[2] == GR.PROVISIONAL_EXPIRES  # the marker row carries the same date
    stale = G.provisional_findings(
        today="2026-12-05", table={"snn_data_lake/growth/grower.py::gone": ("o", "w", "2026-12-31")}
    )
    assert stale == ["snn_data_lake/growth/grower.py::gone [stale: no such function]"]


def test_the_battery_goes_red_after_the_provisional_expiry(monkeypatch, capsys):
    assert G.main(["--assert"]) == 0
    first = min(row[2] for row in G.KNOWN_PROVISIONAL.values())
    monkeypatch.setattr(G, "_today", lambda: str(date.fromisoformat(first) + timedelta(days=1)))
    assert G.main(["--assert"]) == 1
    assert f"expired {first}" in capsys.readouterr().out


def test_lock3_a_new_reader_of_a_placement_label_reds(tmp_path):
    assert G.label_reader_findings() == []
    for i, code in enumerate(
        ["def f(r):\n    return r['position']\n", "def f(r):\n    return r.get('region')\n"]
    ):
        root = _tree(tmp_path / f"r{i}", {"m.py": code})
        assert G.label_reader_findings(src_root=root, known={}) == [
            "m.py::f [unreviewed placement-label reader]"
        ]
    root = _tree(tmp_path / "ok", {"m.py": "def f(r):\n    return r['layer']\n"})
    assert G.label_reader_findings(src_root=root, known={}) == []
    stale = G.label_reader_findings(src_root=root, known={"m.py::gone": "x"})
    assert stale == ["m.py::gone [stale reader row]"]


def test_the_candidate_exemption_is_one_named_function_and_stale_checked():
    assert set(G.CANDIDATE_COMPUTATION) == {"snn_data_lake/growth/ng_snn.py::NGSNN.fit"}
    # 2026-12-15 (PR 96 merge): the debt holds only the parked library installer, never more;
    # 2026-12-16: that row is now the restart's one-pass rebuild (G11 design (c))
    assert set(G.KNOWN_UNGATED_ROW_GROWTH) <= {
        "snn_data_lake/reservoir/recurrent_pool.py::KernelLsmPool.rebuild_joins"
    }
    assert G.stale_known(out_of_scope={"snn_data_lake/x.py::gone": "r"}) == [
        "snn_data_lake/x.py::gone"
    ]
    assert G.row_growth_findings() == []
    assert json.dumps(G.GROWN_SEGMENTS["neurogenesis_engine"][4]).endswith('admit_percept"')


# ---- section 10: the per-refit candidate seed ----------------------------------------------------
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_each_refit_draws_from_its_own_candidate_seed(ledger, monkeypatch):
    from snn_data_lake.growth import neurogenesis_engine as NE

    seeds = []
    real = NE.NGSNN

    def spy(*a, **k):
        seeds.append(k.get("seed"))
        return real(*a, **k)

    monkeypatch.setattr(NE, "NGSNN", spy)
    eng = _grown(ledger)
    assert len(seeds) >= 3 and len(set(seeds)) == len(seeds), "two refits replayed one seed"
    # the cursor is durable: a blob carries next_batch, and a restored bare engine resumes from it
    blob = eng.growth_state_bytes()
    with np.load(io.BytesIO(blob)) as z:
        assert int(z["next_batch"]) == eng._next_batch >= ledger.next_batch_id()


def test_the_density_change_moves_only_the_disc_radius():
    """A's red (2026-12-05 density adoption): (depth, layer, sign) are byte-identical at the retired
    2.7e4 and the adopted 1.1e5; density enters only radius_um, and the x/y offsets come from their
    own RNG stream, so only x and y move (by the radius ratio sqrt(2.7e4 / 1.1e5))."""
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2, place_labeled

    kw = dict(
        unit_ids=list(range(40)), region="cortex", site=GR.PERCEPT_SITE, problem_id="percept",
        batch_id=0, seed=9000, centre_um=(0.0, 0.0),
    )  # fmt: skip
    old = place_labeled(40, density_per_mm2=2.7e4, **kw)
    new = place_labeled(40, density_per_mm2=DENSITY_ASSUMED_PER_MM2, **kw)
    key = lambda r: (r["position"][4], r["layer"], r["sign"])  # noqa: E731
    assert [repr(key(r)) for r in old] == [repr(key(r)) for r in new]
    ratio = math.sqrt(2.7e4 / DENSITY_ASSUMED_PER_MM2)
    for a, b in zip(old, new, strict=True):
        assert math.isclose(b["position"][2], a["position"][2] * ratio, rel_tol=1e-9, abs_tol=1e-9)
        assert math.isclose(b["position"][3], a["position"][3] * ratio, rel_tol=1e-9, abs_tol=1e-9)


def test_no_src_file_uses_the_deprecated_fixture_name():
    import pathlib

    src = pathlib.Path(GR.__file__).resolve().parents[1]
    hits = [
        p.relative_to(src).as_posix()
        for p in src.rglob("*.py")
        if "DENSITY_FIXTURE" in p.read_text(encoding="utf-8")
    ]
    assert hits == ["growth/placement.py"]  # the alias's own definition


# ---- oracle FIX ROW step 3 (ORACLE-BLOCK-RESULT-1212.md): refit candidate streams ----------------
def _seed_spy(monkeypatch):
    from snn_data_lake.growth import neurogenesis_engine as NE

    seeds = []
    real = NE.NGSNN

    def spy(*a, **k):
        seeds.append(k.get("seed"))
        return real(*a, **k)

    monkeypatch.setattr(NE, "NGSNN", spy)
    return seeds


@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_refits_refused_after_the_fit_do_not_replay_one_stream(monkeypatch):
    """B's why-look case: a refit whose fit the slot refuses ("post") advances no batch id, so
    under the (seed, batch) key every refit until the next admission replayed ONE candidate
    stream. With the refit's tick in the key, each refit draws its own."""
    seeds = _seed_spy(monkeypatch)
    eng = _engine()
    eng.admission = lambda phase, n: phase != "post"  # every fit refused after it ran
    SyntheticPerceptStream(seed=SEED).drive(eng, 300)
    assert eng._next_batch == 0, "a refused fit must not advance the batch cursor (fixture premise)"
    assert len(seeds) >= 3, "the fixture ran too few refits to test"
    assert len(set(seeds)) == len(seeds), "refits at one batch id replayed one candidate stream"


@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_the_refit_seed_is_keyed_on_engine_seed_batch_and_tick(monkeypatch):
    """The key is (engine seed, batch id, refit tick) through numpy's SeedSequence, all three
    durable (seed: construction; batch: ledger / blob next_batch; tick: blob ticks), so a restart
    that equals live draws the same stream. Each part moves the seed on its own."""
    from snn_data_lake.growth.neurogenesis_engine import refit_seed

    base = refit_seed(SEED, 3, 40)
    assert isinstance(base, int) and 0 <= base < 2**32
    assert base == refit_seed(SEED, 3, 40)
    assert (
        len({base, refit_seed(SEED + 1, 3, 40), refit_seed(SEED, 4, 40), refit_seed(SEED, 3, 41)})
        == 4
    )
    assert refit_seed(-1, 0, 0) == refit_seed(
        2**32 - 1, 0, 0
    )  # 32-bit engine seed, as NGSNN reads it
    from snn_data_lake.growth import neurogenesis_engine as NE

    keys = []

    def key_spy(*a):
        keys.append(a)
        return refit_seed(*a)

    monkeypatch.setattr(NE, "refit_seed", key_spy)
    seeds = _seed_spy(monkeypatch)
    eng = _grown()
    assert len(keys) == len(seeds) >= 3
    assert seeds == [refit_seed(*k) for k in keys]
    assert all(k[0] == eng.seed for k in keys) and len({k[2] for k in keys}) == len(keys)
