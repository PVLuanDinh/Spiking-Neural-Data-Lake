from snn_data_lake.instruments import g5_d1_cg as cg


def test_self_check_cases():
    assert cg.self_check()


def test_dormant_until_ruling_9b_and_null_rate():
    assert "ruling 9b" in cg.RULING_9B
    met, x = cg.reading_sign([0.5] * 7 + [0.0])
    assert met and x["nontied"] == 7 and x["null_rate"] == 1 / 128


def test_reading_comes_only_from_the_frozen_map():
    import pytest

    with pytest.raises(ValueError, match="no registered reading"):
        cg.decided_reading({"x": "t"}, "y")
    assert cg.decided_reading({"x": "t"}, "x") == "t"
