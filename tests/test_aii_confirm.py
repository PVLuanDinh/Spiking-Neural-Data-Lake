"""A_ii repair stage B runner (aii_confirm, Fold 20): the decision table, E3's reds, the patch-hash
refusal, the read's order and refusals, driven by a synthetic child (no brain, no confirmatory
seed)."""

import json
from pathlib import Path

import pytest

from snn_data_lake.instruments import aii_confirm as C
from snn_data_lake.instruments import aii_stage_a as A

REPO = Path(C.__file__).resolve().parents[3]


def test_selfcheck_runs():
    C.selfcheck()


def test_r2_patch_hashes_match_the_registered_table():
    for cname, chash, sname, shash in C.R2.values():
        C.patch_file(REPO, cname, chash)
        C.patch_file(REPO, sname, shash)
    with pytest.raises(RuntimeError, match="no r3"):
        C.patch_file(REPO, "K-EI.r2.patch", "0" * 16)


def test_the_read_refuses_without_e5_an_existing_file_and_a_bad_pick(tmp_path):
    with pytest.raises(RuntimeError, match="E5"):
        C.read_confirm(tmp_path / "a.jsonl", "K-EI")
    (tmp_path / "b.jsonl").write_text("{}\n")
    with pytest.raises(RuntimeError, match="read once"):
        C.read_confirm(tmp_path / "b.jsonl", "K-EI", e5=lambda s, t: True)
    with pytest.raises(RuntimeError, match="pick"):
        C.read_confirm(tmp_path / "c.jsonl", "K-HS", e5=lambda s, t: True)


def _fake(cand_stable, orig_stable=lambda s: False, bare_stable=lambda s: True, sham_differs=()):
    e3 = C.e3_deltas()

    def child(src, job):
        kind = job["kind"]
        if kind == "once_orig":
            return dict(e3=e3, rd3=dict.fromkeys(A.MECHS, 0.0), rd3b=dict.fromkeys(A.MECHS, 0.0))
        if kind == "once":
            return dict(e3=e3, e4=["x"], rd1=False, rd2=False)
        if kind == "b8":
            return dict(ok=True)
        s = job["seed"]
        e2 = dict.fromkeys(C.E2_ARMS, True)
        if kind == "seed_orig":
            e1 = dict(stable=orig_stable(s), record="r", weights="w")
            return dict(
                e1=e1,
                bare=dict(stable=bare_stable(s)),
                three_off={},
                e2=e2,
                harness={},
                reported={},
            )
        if kind == "seed_cand":
            return dict(e1=dict(stable=cand_stable(s)), e2=e2)
        return dict(
            e1=dict(
                stable=orig_stable(s), record="r", weights="w" + ("x" if s in sham_differs else "")
            )
        )

    return child


@pytest.fixture
def no_fetch(monkeypatch):
    monkeypatch.setattr(
        A, "main_blobs", lambda repo: {f: A.MAIN_BLOBS[f][-1] for f in A.PINNED_FILES}
    )


def _lines(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines()]


def test_met_at_the_first_look(tmp_path, no_fetch):
    out = tmp_path / "met.jsonl"
    got = C.read_confirm(out, "K-EI", repo=REPO, child=_fake(lambda s: True), e5=lambda s, t: True)
    lines = _lines(out)
    assert got == "MET" and lines[0]["pick"] == "K-EI" and lines[0]["design"]["eff"] == [8, 10, 12]
    assert lines[-1]["seeds_read"] == 10 and [r["seed"] for r in lines[2:12]] == list(
        range(8100, 8110)
    )


def test_e5_failing_everywhere_reads_not_met_at_the_cap(tmp_path, no_fetch):
    out = tmp_path / "e5.jsonl"
    got = C.read_confirm(out, "K-BF", repo=REPO, child=_fake(lambda s: True), e5=lambda s, t: False)
    assert got == "NOT MET, powered" and _lines(out)[-1]["seeds_read"] == 30


def test_rd4_voids_when_the_original_solves(tmp_path, no_fetch):
    got = C.read_confirm(
        tmp_path / "v.jsonl",
        "K-EI",
        repo=REPO,
        child=_fake(lambda s: True, lambda s: True),
        e5=lambda s, t: True,
    )
    assert got.startswith("VOID (RD-4")


def test_rd6_sham_mismatch_voids_at_once(tmp_path, no_fetch):
    out = tmp_path / "s.jsonl"
    got = C.read_confirm(
        out,
        "K-COMP",
        repo=REPO,
        child=_fake(lambda s: True, sham_differs={8103}),
        e5=lambda s, t: True,
    )
    assert got.startswith("VOID (RD-6") and _lines(out)[-1]["seeds_read"] == 4


def test_a_red_that_does_not_fire_halts_before_any_seed(tmp_path, no_fetch):
    fake = _fake(lambda s: True)

    def child(src, job):
        r = fake(src, job)
        return dict(r, rd1=True) if job["kind"] == "once" else r

    out = tmp_path / "h.jsonl"
    got = C.read_confirm(out, "K-EI", repo=REPO, child=child, e5=lambda s, t: True)
    assert got.startswith("HALT") and "rd1" in got and _lines(out)[-1]["seeds_read"] == 0
