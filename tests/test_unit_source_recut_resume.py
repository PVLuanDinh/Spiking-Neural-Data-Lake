"""Re-cut driver RESUME reds (INTENTS g3-unit-source-recut-INTENTS-1207.md sec 9.8, A+B 13:15Z): the
seed claim waits for these. Real port setup (solved set), real P bind, real shared-admit door;
the expensive reads are stubbed: the certificate licenses CAPACITY_IN_BAND (S = 1,3,6,7) until P
holds a grown unit and then reads a judged lift; the draw is the k* "oak fox" indicator
(unit-source-kstar/), so the door admits it and the jitter cases move the keys; the column is
sham_column's law; the door's carried-afferent bound is zeroed (blocker 2 of the dev STOP is
open with A+B; the reds test resume, not silence); every jitter case gets its own key set.

1. kill at a checkpoint, after a draw, mid-jitter: the resumed rows equal an uninterrupted run's;
2. a planted digest mismatch reaches VOID-RESUME, the seed reruns whole, rows equal the reference;
3. a mismatch with the whole rerun's mismatch already recorded is INVALID (both digests kept);
4. resume on another platform key is refused (never VOID, never rerun).
"""

import json
import pathlib
import shutil

import pytest

pytestmark = pytest.mark.slow

E_CAP, CHECKPOINT, E_HELD = 4, 2, 2
KSTAR = pathlib.Path(__file__).parents[1] / (
    "specs/022-unified-brain-arc/evidence/unit-source-kstar/i.S1C0.jsonl"
)


def _hooks():
    import unit_source_recut as R

    from snn_data_lake.growth import growth_loop as gl

    base = json.loads(KSTAR.read_text().splitlines()[0])
    w = base["indicators"][base["support_texts"].index("oak fox")][0]

    def cert(brain, seed):
        if len(brain._g9_actors[R.P].segment_units()) <= 1:
            return {"kind": "CAPACITY_IN_BAND", "support": [1, 3, 6, 7], "margin": 0.1, "T": 0.2}
        return {"kind": "SEPARABLE_IN_CONE", "support": [], "margin": 0.3, "T": 0.2}

    def draw(brain, seed, arm, ordinal, uid, support):
        return {
            "key": f"red:{ordinal}",
            "item": 3,
            "w_in": w,
            "uid": uid,
            "fires_on_support": [],
            "sign": 1,
        }

    def column(brain, seed, cand, kind):
        return {"column": gl.sham_column(cand["key"], range(256), n=256, dale=1), "seconds": 0.0}

    return {"certificate": cert, "draw": draw, "column": column}


def _distinct_keys(patch):
    """The stub unit's posed keys do not move under the shifts, so every jitter case would dedupe
    to one read; a unique key per case gives the mid-jitter kill several steps to cut."""
    import itertools

    import unit_source_recut as R

    n = itertools.count()
    patch.setattr(R, "certificate_keys", lambda actor, seed: next(n))


@pytest.fixture(autouse=True)
def _no_carried_bound(monkeypatch):
    from snn_data_lake.readout import posed_problem as pp

    monkeypatch.setattr(
        pp, "afferent_bound", lambda units, att, tau: {u.unit_id: 0.0 for u in units}
    )
    _distinct_keys(monkeypatch)


def _run(out, **kw):
    import unit_source_recut as R

    return R.run_resumable(
        0, "GROWTH", out, e_cap=E_CAP, checkpoint=CHECKPOINT, e_held=E_HELD, hooks=_hooks(), **kw
    )


def _rows(out):
    return pathlib.Path(out, "0-GROWTH.rows.jsonl").read_text().splitlines()


@pytest.fixture(scope="module")
def reference(tmp_path_factory):
    out = tmp_path_factory.mktemp("ref")
    _ref_patch = pytest.MonkeyPatch()
    from snn_data_lake.readout import posed_problem as pp

    _ref_patch.setattr(pp, "afferent_bound", lambda u, a, t: {x.unit_id: 0.0 for x in u})
    _distinct_keys(_ref_patch)
    try:
        r = _run(out)
    finally:
        _ref_patch.undo()
    rows = _rows(out)
    steps = [json.loads(x)["step"] for x in rows]
    assert "draw:1" in steps and any(s.startswith("jitter:") for s in steps), steps
    assert sum(s.startswith("jitter:") for s in steps) >= 2, steps
    return r, rows, steps


@pytest.mark.parametrize("at", ["cert:2", "draw:1", "jitter"])
def test_r_kill_and_resume_byte_identical(reference, tmp_path, at):
    import unit_source_recut as R

    r_ref, rows_ref, steps = reference
    name = next(s for s in steps if s.startswith(at))
    with pytest.raises(R.Kill):
        _run(tmp_path, kill=lambda step: step == name)
    r = _run(tmp_path)
    assert _rows(tmp_path) == rows_ref
    assert r["tier"] == r_ref["tier"] and r["checkpoints"] == r_ref["checkpoints"]
    assert r["resumed_at"] == [name]


def _tamper(out, rows, upto, field, value):
    k = next(i for i, x in enumerate(rows) if json.loads(x)["step"] == upto)
    kept = [json.loads(x) for x in rows[: k + 1]]
    kept[-1][field] = value
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    pathlib.Path(out, "0-GROWTH.rows.jsonl").write_text(
        "".join(json.dumps(x, sort_keys=True, default=str) + "\n" for x in kept)
    )


def test_r_planted_mismatch_void_resume_then_whole_rerun(reference, tmp_path):
    r_ref, rows_ref, _ = reference
    _tamper(tmp_path, rows_ref, "draw:1", "digest", "0" * 64)
    r = _run(tmp_path)
    assert "digest" in r["void_resume"]
    assert json.loads(pathlib.Path(tmp_path, "0-GROWTH.VOID-RESUME.json").read_text())[
        "status"
    ] == ("VOID-RESUME")
    assert pathlib.Path(tmp_path, "0-GROWTH.rows.void1.jsonl").exists()
    assert _rows(tmp_path) == rows_ref and r["checkpoints"] == r_ref["checkpoints"]


def test_r_second_mismatch_invalid(reference, tmp_path):
    _, rows_ref, _ = reference
    _tamper(tmp_path, rows_ref, "draw:1", "digest", "1" * 64)
    shutil.copy(
        pathlib.Path(tmp_path, "0-GROWTH.rows.jsonl"),
        pathlib.Path(tmp_path, "0-GROWTH.rows.void1.jsonl"),
    )
    r = _run(tmp_path)
    assert r["status"] == "INVALID" and "1" * 64 in r["why"]
    rec = json.loads(pathlib.Path(tmp_path, "0-GROWTH.INVALID.json").read_text())
    assert rec["status"] == "INVALID"


def test_r_resume_platform_bound(reference, tmp_path):
    import unit_source_recut as R

    _, rows_ref, _ = reference
    _tamper(tmp_path, rows_ref, "cert:2", "platform", "other-machine")
    with pytest.raises(R.ResumeRefused, match="RESUME_PLATFORM"):
        _run(tmp_path)
    assert not pathlib.Path(tmp_path, "0-GROWTH.rows.void1.jsonl").exists()
