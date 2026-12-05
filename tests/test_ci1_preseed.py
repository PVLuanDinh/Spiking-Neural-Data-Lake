"""CI1 pre-seed table: closed over existing tests; a missing row reds; JUnit outcomes parse."""

import pytest

from snn_data_lake.instruments import ci1_preseed as ps


def test_the_table_names_only_existing_planted_tests():
    assert ps.check_table() == len(ps.TABLE) and ps.OWED


def test_planted_red_a_row_naming_a_missing_test(monkeypatch):
    monkeypatch.setattr(
        ps, "TABLE", (*ps.TABLE, ("2.3", "X", "test_ci1_driver.py::test_does_not_exist"))
    )
    with pytest.raises(ValueError, match="missing test"):
        ps.check_table()


def test_junit_outcomes_strip_params_and_keep_every_status(tmp_path):
    x = tmp_path / "r.xml"
    x.write_text(
        '<testsuites><testsuite><testcase classname="tests.test_a" name="test_f[w-LT0]"/>'
        '<testcase classname="tests.test_a" name="test_f[p-LT1]"><failure/></testcase>'
        "</testsuite></testsuites>"
    )
    assert ps._outcomes(x) == {"test_a.py::test_f": ["passed", "failure"]}
