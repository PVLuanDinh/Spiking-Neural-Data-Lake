from snn_data_lake.instruments import g5_d1_cg as cg


def test_self_check_cases():
    assert cg.self_check()


def test_dormant_until_ruling_9b_and_null_rate():
    assert cg.RULING_9B is None
    met, x = cg.reading_sign([0.5] * 7 + [0.0])
    assert met and x["nontied"] == 7 and x["null_rate"] == 1 / 128
