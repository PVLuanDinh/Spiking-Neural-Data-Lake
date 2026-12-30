"""Cross red between G4 Part B-L (PR 123, `score_h01_f4`) and Part E (PRs 128 and 162): Part E
reads the records the producer really writes. The fixture is PLANTED, never a reading of H01. The
committed H01 files get arithmetic only: run() is never called on them (10090 is spent)."""

import hashlib
import json
from pathlib import Path

import pytest

from snn_data_lake.instruments import g4_part_e as E

FIXTURE = Path(__file__).parent / "fixtures" / "f4_record_PLANTED_FIXTURE.json"
EVIDENCE = Path(__file__).parents[1] / "specs" / "022-unified-brain-arc" / "evidence"


def _record():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["record"]


def test_the_planted_f4_record_is_refused_as_saved():
    rec = _record()
    assert rec["planted"] is True
    with pytest.raises(E.T4Refused, match="planted"):
        E.t4_inputs(rec)


def test_the_same_record_is_read_once_the_marker_is_stripped_and_runs_only_as_a_fixture():
    rec = _record()
    del rec["planted"]
    rec["synthetic"] = True
    _, sigma, dens, db, beta, fallback = E.t4_inputs(rec)
    assert sigma == rec["sigma_um"] and db == rec["dbar"]["dbar"]
    bands = rec["density"]["per_band_per_mm2"]
    assert dens == pytest.approx(sum(bands[str(b)] for b in E.L26_BANDS))
    assert (beta, fallback) == (0.0, True)
    # the counted seed never runs on it: a synthetic record is a fixture
    out = E.run(rec, seeds=E.CONFIRMATORY_SEEDS, substrate_seed=E.COUNTED_SUBSTRATE_SEED)
    assert out["state"] == "REFUSED" and out["fixture"] is True and "fixture" in out["why"]
    # and run() finds every key it reads: a small dev-seed fixture run reaches the arms
    out = E.run(rec, n=400, louvain_seeds=(13900, 13901))
    assert out["state"] == "SCORED" and out["fixture"] is True
    assert out["depth_scope"] == rec["depth_scope"] and out["dbar_label"] == E.DBAR_LOWER_LABEL


def test_the_committed_h01_files_are_the_counted_reads_and_give_its_size():
    counted = json.loads(
        (EVIDENCE / "g4-part-e" / "counted-10090-RESULT.json").read_text(encoding="utf-8")
    )
    raw = [
        (EVIDENCE / "g4-partb-f4" / name).read_bytes().replace(b"\r\n", b"\n")
        for name in ("RECORD-f4-h01.json", "planted-f4-h01fit.json")
    ]
    assert [hashlib.sha256(b).hexdigest() for b in raw] == [
        counted["record_sha256"],
        counted["n_row"]["planted_check_sha256"],
    ]
    rec, worlds = json.loads(raw[0])["record"], json.loads(raw[1])
    _, sigma, dens, db, *_ = E.t4_inputs(rec)
    n = E.n_after_planted_check(rec, dens, worlds, E.choose_larger_n(rec, sigma, dens))
    assert (n, E.edge_count(n, db)) == (counted["n"], counted["m"]) == (25000, 126511)
