"""Reds for gates/delta_battery.py (owner 2026-12-17, "Use test-selection to speed up"; spec by
reviewers A+B).

Every refusal is constructed and must fire; the selection rules are checked on a constructed tree
and, for the 1216b case, on the real tests/ tree.
"""

import subprocess
from pathlib import Path

import pytest

from snn_data_lake.gates import delta_battery as db

ROOT = Path(__file__).resolve().parents[1]
SEL = {"mode": "selected", "envkey": "k"}


@pytest.mark.parametrize(
    "path",
    [
        "tests/test_x.py",
        "tests/_helper.py",
        "tests/pin/test_y.py",
        "docs/POLICIES.md",
        "README.md",
        "specs/022-unified-brain-arc/evidence/x.json",
    ],
)
def test_the_allowlist_admits_tests_docs_and_evidence_json(path):
    assert db.allowed(path)


@pytest.mark.parametrize(
    "path",
    [
        "src/snn_data_lake/engine/brain.py",
        "tests/conftest.py",
        "tests/pin/conftest.py",
        "tests/fixtures/f.py",
        "tests/instruments/i.py",
        "tests/data.json",
        "tools/always_run.txt",
        "specs/022-unified-brain-arc/plan.json",
        "pyproject.toml",
    ],
)
def test_everything_else_refuses_the_delta(path):
    assert not db.allowed(path)
    with pytest.raises(db.Refused, match="allowlist"):
        db.check_changes([("M", "tests/test_x.py"), ("M", path)])


def test_an_empty_diff_is_refused():
    with pytest.raises(db.Refused, match="empty"):
        db.check_changes([])


def test_the_chain_refusals():
    db.check_chain([SEL, {"mode": "delta"}, {"mode": "delta"}], "k")
    with pytest.raises(db.Refused, match="delta 4"):
        db.check_chain([SEL, *[{"mode": "delta"}] * 3], "k")
    with pytest.raises(db.Refused, match="not selected"):
        db.check_chain([{"mode": "full", "envkey": "k"}], "k")
    with pytest.raises(db.Refused, match="later link"):
        db.check_chain([SEL, {"mode": "selected"}], "k")
    with pytest.raises(db.Refused, match="no envkey"):
        db.check_chain([{"mode": "selected"}], "k")
    with pytest.raises(db.Refused, match="runtime key"):
        db.check_chain([SEL], "other")


def test_the_result_file_is_parsed_with_its_red_ids():
    text = (
        "\ufefflabel landing-batch-r3-1216b\nmode selected\nhead 3f7d\nverdict RED\nenvkey abc\n"
        "failing ids:\nFAILED for: nmnist\n"
        "FAILED tests/test_pool_marker_census.py::test_a - AssertionError: 4 == 5\n"
        "NEXT: not green; nothing committed\n"
    )
    r = db.parse_result(text)
    assert (r["label"], r["mode"], r["head"], r["envkey"]) == (
        "landing-batch-r3-1216b",
        "selected",
        "3f7d",
        "abc",
    )
    assert r["red"] == ["tests/test_pool_marker_census.py::test_a"]


def _tree(tmp_path):
    t = tmp_path / "tests"
    (t / "pin").mkdir(parents=True)
    files = {
        "_helper.py": "X = 1\n",
        "_mid.py": "import tests._helper as h\n",
        "test_local.py": "def test_a():\n    from tests._helper import X\n",
        "test_alias.py": "import _mid as m\n",
        "test_byname.py": "import importlib.util as u\nS = u.spec_from_file_location(\n"
        "    'h', '_helper.py')\n",
        "test_lister.py": "import os\nL = os.listdir('tests')\n",
        "test_doc.py": "P = 'docs/NOTES.md'\n",
        "test_always.py": "",
        "test_other.py": "def test_o():\n    pass\n",
        "pin/test_pin.py": "",
    }
    for rel, src in files.items():
        (t / rel).write_text(src, encoding="utf-8")
    return tmp_path


def test_a_helper_change_selects_every_importer_transitively(tmp_path):
    run, carried = db.select(_tree(tmp_path), [("M", "tests/_helper.py")], [], [])
    for f in ("test_local", "test_alias", "test_byname", "test_lister"):
        assert f"tests/{f}.py" in run
    assert "tests/test_other.py" in carried and "tests/test_doc.py" in carried


def test_changed_added_red_data_and_always_run_are_selected(tmp_path):
    root = _tree(tmp_path)
    changes = [("M", "tests/pin/test_pin.py"), ("A", "tests/test_other.py"), ("M", "docs/NOTES.md")]
    run, _ = db.select(root, changes, ["tests/test_alias.py::test_z"], ["tests/test_always.py"])
    for f in ("pin/test_pin", "test_other", "test_doc", "test_always", "test_lister"):
        assert f"tests/{f}.py" in run
    assert "tests/test_alias.py::test_z" in run
    assert "tests/test_local.py" not in run


def test_a_red_id_in_a_selected_file_runs_as_the_file(tmp_path):
    run, _ = db.select(
        _tree(tmp_path), [("M", "tests/test_other.py")], ["tests/test_other.py::test_o"], []
    )
    assert "tests/test_other.py" in run and "tests/test_other.py::test_o" not in run


@pytest.mark.parametrize("status", ["M", "D"])
def test_1216b_dropping_a_pool_marked_test_selects_the_pool_marker_census(status):
    """battery 1216b: a pool-marked test left test_real_percept_stream.py and only the census, which
    lists tests/ and counts the module's pool tests, saw it. Modifying or deleting that module must
    select the census on the real tree."""
    run, _ = db.select(ROOT, [(status, "tests/test_real_percept_stream.py")], [], [])
    assert "tests/test_pool_marker_census.py" in run


def test_the_self_check_is_green():
    assert db.self_check() == 0


def test_check_refuses_a_src_change_on_a_real_git_chain(tmp_path):
    def git(*a):
        return subprocess.run(
            ["git", *a], cwd=tmp_path, check=True, capture_output=True, text=True
        ).stdout

    git("init", "-q")
    git("config", "user.email", "t@t")
    git("config", "user.name", "t")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("")
    git("add", ".")
    git("commit", "-qm", "r")
    base = git("rev-parse", "HEAD").strip()
    res = tmp_path.parent / f"{tmp_path.name}.result.txt"
    res.write_text(
        f"label r\nmode selected\nhead {base}\nverdict RED\nenvkey {db.env_key(tmp_path)}\n"
    )
    (tmp_path / "tests" / "test_a.py").write_text("x = 1\n")
    git("commit", "-qam", "fix")
    results, changes = db.check([res], tmp_path)
    assert changes == [("M", "tests/test_a.py")]
    assert db.delta_from_args(results)[0].startswith(f"--delta-from=r,{base},")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "m.py").write_text("")
    git("add", ".")
    git("commit", "-qm", "src")
    with pytest.raises(db.Refused, match="allowlist"):
        db.check([res], tmp_path)
    (tmp_path / "tests" / "test_a.py").write_text("dirty\n")
    with pytest.raises(db.Refused, match="dirty"):
        db.check([res], tmp_path)
