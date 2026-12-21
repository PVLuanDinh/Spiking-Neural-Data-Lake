"""Reds for the A-level runner R3 (A0/A1 pre-registration sections 6 and 10).

Stub examinees stand in for the brain, so these run without the grid interface."""

import ast
import json
import pathlib
import sys

import pytest

from snn_data_lake.instruments import arc_alevel_run as R
from snn_data_lake.instruments import arc_examinee as E

ECHO = (
    "import sys,json;j=json.loads(sys.stdin.readline());"
    "print(json.dumps({'results':{t['id']:[{'attempts':[x['input'],x['input']]}"
    " for x in t['test']] for t in j['tasks']},'interface':{'grid_answer_blob':'BLOB'}}))"
)


def _stub(blob="06547927aaaa"):
    return [sys.executable, "-c", ECHO.replace("BLOB", blob)]


def test_k_and_p0_match_record():
    assert R.k_for(0.0311) == 10
    assert R.k_for(0.5) > 10  # the floor only binds when baselines are weak
    assert R.cp_upper(0, 10) == pytest.approx(1 - 0.05 ** (1 / 10), abs=1e-6)


def test_b_echo_counts_match_recount(tmp_path):
    s = R.read_level("A0", tmp_path / "a0.jsonl", "reservoir", {"pool_seed": 0}, "0", cmd=_stub())
    assert s["exact_pass2"] == 0 and s["recount_ok"] and s["baselines_pass2"]["echo"] == 0


def test_d_examinee_never_sees_outputs(tmp_path):
    seen = tmp_path / "seen.json"
    spy = (
        "import sys,json;line=sys.stdin.readline();open(SEEN,'w').write(line);"
        "j=json.loads(line);"
        "print(json.dumps({'results':{t['id']:[{'attempts':[]} for x in t['test']]"
        " for t in j['tasks']},"
        "'interface':{'grid_answer_blob':'06547927'}}))"
    ).replace("SEEN", repr(str(seen)))
    R.read_level(
        "A0",
        tmp_path / "a0.jsonl",
        "percept",
        {"pool_seed": 0},
        "0",
        cmd=[sys.executable, "-c", spy],
    )
    job = json.loads(seen.read_text())
    assert all("output" not in x for t in job["tasks"] for x in t["test"])
    assert all(t["id"].startswith("task-") for t in job["tasks"])
    assert "map" not in json.dumps(job["tasks"])


def test_d_examinee_imports_neither_generator_nor_scorer():
    tree = ast.parse(pathlib.Path(E.__file__).read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            names += [node.module or ""] + [a.name for a in node.names]
    assert not any(
        ("arc_task_gen" in n or "arc_alevel_run" in n or "reasoning" in n) for n in names
    )


def test_e_record_carries_labels(tmp_path):
    out = tmp_path / "a0.jsonl"
    R.read_level("A0", out, "reservoir", {"pool_seed": 0}, "0", cmd=_stub())
    rows = [json.loads(x) for x in out.read_text().splitlines()]
    assert rows[0]["kind"] == "header" and rows[0]["arm"] == "reservoir" and rows[0]["dev"]
    assert rows[-1]["kind"] == "summary" and rows[-1]["label"].startswith("DEV")


def test_f_other_interface_refused_when_counted(tmp_path):
    with pytest.raises(R.RunRefused, match="pinned"):
        R.read_level(
            "A0",
            tmp_path / "a.jsonl",
            "reservoir",
            {"brain_home": str(tmp_path)},
            "0",
            dev=False,
            cmd=_stub("deadbeef"),
        )


def test_counted_read_needs_brain_home(tmp_path):
    with pytest.raises(R.RunRefused, match="brain_home"):
        R.read_level(
            "A0", tmp_path / "a.jsonl", "reservoir", {"pool_seed": 0}, "0", dev=False, cmd=_stub()
        )


def test_l_reads_ledger_counts(tmp_path):
    for _ in range(2):
        s = R.read_level(
            "A0", tmp_path / "a0.jsonl", "reservoir", {"pool_seed": 0}, "0", cmd=_stub()
        )
    assert s["reads_ledger_before"] == 1


def test_a1_uses_scored_stream_and_k(tmp_path):
    s = R.read_level("A1", tmp_path / "a1.jsonl", "percept", {"pool_seed": 0}, "7", cmd=_stub())
    assert s["n"] == 20 and s["k"] == 10 and s["seed_pass"] is False
    assert s["ceilings"]["demo_colour_map"] == 20


def test_scorer_refuses_wrong_count():
    t = R.load_fixtures()[0]
    assert R.score_one(t, [])["refused"]
