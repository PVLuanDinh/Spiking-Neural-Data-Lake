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
DONE = "always_run=done,parallel=done,timing=done,pool=done"
SEL = {"mode": "selected", "envkey": "k", "stages": DONE}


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
        db.check_chain([{"mode": "full", "envkey": "k", "stages": DONE}], "k")
    with pytest.raises(db.Refused, match="later link"):
        db.check_chain([SEL, {"mode": "selected"}], "k")
    with pytest.raises(db.Refused, match="no envkey"):
        db.check_chain([{"mode": "selected", "stages": DONE}], "k")
    with pytest.raises(db.Refused, match="runtime key"):
        db.check_chain([SEL], "other")


def test_the_result_file_is_parsed_with_its_red_ids():
    text = (
        "\ufefflabel landing-batch-r3-1216b\nmode selected\nhead 3f7d\nverdict RED\nenvkey abc\n"
        "failing ids:\nFAILED for: nmnist\nERROR tests/test_setup.py::test_s - fixture boom\n"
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
    assert r["red"] == ["tests/test_setup.py::test_s", "tests/test_pool_marker_census.py::test_a"]


def _tree(tmp_path):
    t = tmp_path / "tests"
    (t / "pin").mkdir(parents=True, exist_ok=True)
    files = {
        "_helper.py": "X = 1\n",
        "_mid.py": "import tests._helper as h\n",
        "test_local.py": "def test_a():\n    from tests._helper import X\n",
        "test_alias.py": "import _mid as m\n\n\ndef test_z():\n    pass\n",
        "test_byname.py": "import importlib.util as u\nS = u.spec_from_file_location(\n"
        "    'h', '_helper.py')\n",
        "test_lister.py": "import os\nL = os.listdir('tests')\n",
        "test_doc.py": "P = 'docs/NOTES.md'\n",
        "test_evidence.py": "import glob\nE = glob.glob('specs/*/evidence/*.json')\n",
        "test_always.py": "",
        "test_other.py": "def test_o():\n    pass\n",
        "pin/test_pin.py": "",
    }
    for rel, src in files.items():
        (t / rel).write_text(src, encoding="utf-8")
    return tmp_path


def test_a_helper_change_selects_every_importer_transitively(tmp_path):
    run, carried, _ = db.select(_tree(tmp_path), [("M", "tests/_helper.py")], [], [])
    for f in ("test_local", "test_alias", "test_byname", "test_lister"):
        assert f"tests/{f}.py" in run
    assert "tests/test_other.py" in carried and "tests/test_doc.py" in carried


def test_changed_added_red_data_and_always_run_are_selected(tmp_path):
    root = _tree(tmp_path)
    changes = [("M", "tests/pin/test_pin.py"), ("A", "tests/test_other.py"), ("M", "docs/NOTES.md")]
    run, _, _ = db.select(root, changes, ["tests/test_alias.py::test_z"], ["tests/test_always.py"])
    for f in ("pin/test_pin", "test_other", "test_doc", "test_always", "test_lister"):
        assert f"tests/{f}.py" in run
    assert "tests/test_alias.py::test_z" in run
    assert "tests/test_local.py" not in run


def test_a_new_evidence_json_selects_a_test_that_globs_that_directory(tmp_path):
    """Reviewer A: a data-only change still reaches a test that LISTS the directory it lands in."""
    run, _, _ = db.select(_tree(tmp_path), [("A", "specs/022-x/evidence/new.json")], [], [])
    assert "tests/test_evidence.py" in run and "tests/test_lister.py" in run
    assert "tests/test_other.py" not in run


def test_a_red_id_in_a_selected_file_runs_as_the_file(tmp_path):
    run, _, _ = db.select(
        _tree(tmp_path), [("M", "tests/test_other.py")], ["tests/test_other.py::test_o"], []
    )
    assert "tests/test_other.py" in run and "tests/test_other.py::test_o" not in run


@pytest.mark.parametrize("status", ["M", "D"])
def test_1216b_dropping_a_pool_marked_test_selects_the_pool_marker_census(status):
    """battery 1216b: a pool-marked test left test_real_percept_stream.py and only the census, which
    lists tests/ and counts the module's pool tests, saw it. Modifying or deleting that module must
    select the census on the real tree."""
    run, _, _ = db.select(ROOT, [(status, "tests/test_real_percept_stream.py")], [], [])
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
        f"stages {DONE}\n"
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
    git("checkout", "-q", "tests/test_a.py")
    git("reset", "-q", "--hard", "HEAD~1")
    d1 = tmp_path.parent / f"{tmp_path.name}.d1.txt"
    head = git("rev-parse", "HEAD").strip()
    d1.write_text(f"label d1\nmode delta\nhead {head}\nverdict RED\n")
    with pytest.raises(db.Refused, match="re-roll"):  # reviewer B HIGH 1: no flaky re-rolls
        db.check([res, d1], tmp_path)


def test_a_red_id_the_fix_removed_refuses_the_delta(tmp_path):
    """Reviewer B HIGH 2: a RED must pass, not disappear."""
    with pytest.raises(db.Refused, match="gone from the head"):
        db.select(
            _tree(tmp_path), [("M", "tests/test_other.py")], ["tests/test_other.py::test_x"], []
        )
    with pytest.raises(db.Refused, match="gone from the head"):
        db.select(
            _tree(tmp_path), [("D", "tests/test_gone.py")], ["tests/test_gone.py::test_g"], []
        )
    run, _, _ = db.select(
        _tree(tmp_path), [("M", "docs/NOTES.md")], ["tests/test_other.py::test_o[1]"], []
    )
    assert "tests/test_other.py::test_o[1]" in run


def test_a_red_id_running_alone_marks_its_file_partial(tmp_path):
    red = ["tests/test_other.py::test_o"]
    _, carried, _ = db.select(_tree(tmp_path), [("M", "docs/NOTES.md")], red, [])
    assert "tests/test_other.py partial" in carried


def test_a_change_reaching_a_conftest_refuses_the_delta(tmp_path):
    """Reviewer B MEDIUM (a): a conftest importing a changed helper has unreachable hooks."""
    root = _tree(tmp_path)
    (root / "tests" / "conftest.py").write_text("pytest_plugins = ['tests._helper']\n")
    with pytest.raises(db.Refused, match="conftest"):
        db.select(root, [("M", "tests/_helper.py")], [], [])


def test_a_helper_naming_a_changed_data_file_seeds_the_walk(tmp_path):
    """Reviewer B MEDIUM (b): a data file read through a helper reaches the helper's importers."""
    root = _tree(tmp_path)
    (root / "tests" / "_helper.py").write_text("P = 'specs/x/evidence/rows.json'\n")
    run, _, _ = db.select(root, [("M", "specs/x/evidence/rows.json")], [], [])
    assert "tests/test_local.py" in run and "tests/test_alias.py" in run


def test_every_red_id_must_pass_in_the_junit_reports(tmp_path):
    """Reviewer B HIGH 2: fail, error, skip, xfail or not collected all refuse the delta."""
    j = tmp_path / "j.xml"
    j.write_text(
        "<testsuites><testsuite>"
        '<testcase classname="tests.test_a" name="test_ok"/>'
        '<testcase classname="tests.test_a.TestK" name="test_p[1]"/>'
        '<testcase classname="tests.test_a" name="test_f"><failure/></testcase>'
        '<testcase classname="tests.test_a" name="test_s"><skipped/></testcase>'
        "</testsuite></testsuites>"
    )
    red = [
        "tests/test_a.py::test_ok",
        "tests/test_a.py::TestK::test_p[1]",
        "tests/test_a.py::test_f",
        "tests/test_a.py::test_s",
        "tests/test_a.py::test_missing",
    ]
    bad = db.verify_red(red, [j])
    assert bad == [
        "tests/test_a.py::test_f: did not pass",
        "tests/test_a.py::test_s: did not pass",
        "tests/test_a.py::test_missing: not collected",
    ]


def test_a_file_level_red_passes_only_when_its_file_collects_and_all_pass(tmp_path):
    """Reviewer B: a collection-error RED (no `::`) needs at least one case, every one passing."""
    j = tmp_path / "j.xml"
    j.write_text(
        "<testsuites><testsuite>"
        '<testcase classname="tests.test_ok" name="test_1"/>'
        '<testcase classname="tests.test_ok.TestK" name="test_2"/>'
        '<testcase classname="tests.test_half" name="test_1"/>'
        '<testcase classname="tests.test_half" name="test_2"><failure/></testcase>'
        "</testsuite></testsuites>"
    )
    red = ["tests/test_ok.py", "tests/test_half.py", "tests/test_none.py"]
    assert db.verify_red(red, [j]) == [
        "tests/test_half.py: did not pass",
        "tests/test_none.py: not collected",
    ]


def test_an_unrelated_edit_cannot_re_roll_a_red(tmp_path):
    """Reviewer B: each RED of the previous link must be reached by the diff since that link."""
    root = _tree(tmp_path)
    red = ["tests/test_other.py::test_o"]
    with pytest.raises(db.Refused, match="re-roll"):
        db.select(root, [("M", "docs/NOTES.md")], red, [], (red, [("M", "README.md")]))
    since = [("M", "tests/test_other.py")]
    run, _, _ = db.select(root, [("M", "tests/test_other.py")], red, [], (red, since))
    assert "tests/test_other.py" in run
    red = ["tests/test_local.py::test_a"]  # reached through its helper's import walk
    db.select(root, [("M", "tests/_helper.py")], red, [], (red, [("M", "tests/_helper.py")]))


def test_verify_takes_red_ids_from_the_chain_results_not_red_txt(tmp_path):
    """Reviewer B: an emptied red.txt cannot pass; verified.json carries the result files' shas."""
    res = tmp_path / "r.result.txt"
    res.write_text("label r\nmode selected\nhead h\nfailing ids:\nFAILED tests/test_a.py::test_x\n")
    out = tmp_path / "out"
    out.mkdir()
    (out / "chain.json").write_text(db.json.dumps([{"path": str(res)}]))
    (out / "red.txt").write_text("\n")
    j = tmp_path / "j.xml"
    j.write_text('<testsuites><testcase classname="tests.test_a" name="test_y"/></testsuites>')
    assert db.main(["--verify", str(out), str(j)]) == 2
    v = db.json.loads((out / "verified.json").read_text())
    assert v["passed"] is False and v["chain_shas"] == [db._sha(res)]
    j.write_text('<testsuites><testcase classname="tests.test_a" name="test_x"/></testsuites>')
    assert db.main(["--verify", str(out), str(j)]) == 0


@pytest.mark.parametrize(
    "stages",
    [
        None,
        "always_run=done,parallel=done,timing=done",
        "always_run=done,parallel=stopped,timing=not_run,pool=not_run",
        "always_run=done,parallel=done,timing=done,pool=not_run",
    ],
)
def test_a_base_whose_pytest_stages_did_not_all_finish_is_refused(stages):
    """Reviewer B (PR 121): a battery stopped at its first red never measured later stages."""
    base = {"mode": "selected", "envkey": "k", **({"stages": stages} if stages else {})}
    with pytest.raises(db.Refused, match="did not all finish"):
        db.check_chain([base], "k")
