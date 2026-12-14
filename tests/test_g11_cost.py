"""G11 cost instrument: the four planted defects are flagged, their clean twins are not,
and the real restore's size refusal is reported, not worked around."""

import json
import os

import pytest

from snn_data_lake.instruments import g11_cost as g

SIZES, REPS = g.PLANTED_SIZES, g.PLANTED_REPS


def _make(n):
    return [0.0] * n, list(range(0, n, n // g.ACTIVE))[: g.ACTIVE]


def test_fit_separates_slope_from_overhead_and_reads_the_exponent():
    f = g.fit([(n, 5.0 + 2.0 * n) for n in (10, 20, 40, 80)])
    assert f["slope"] == pytest.approx(2.0) and f["intercept"] == pytest.approx(5.0)
    assert g.fit([(n, 3.0 * n * n) for n in (10, 20, 40)])["exponent"] == pytest.approx(2.0)
    assert g.fit([(10, 1.0)])["slope"] is None  # one size: no slope, never a ratio


def test_red_a_planted_dense_answer_is_flagged():
    fs = g.findings({"reader.answer_s": g.scan(SIZES, _make, lambda s: sum(s[0]), REPS)})
    assert [f[:2] for f in fs] == [("DENSE", "reader.answer_s")]


def test_control_an_active_only_answer_is_not_flagged():
    pts = g.scan(SIZES, _make, lambda s: sum(s[0][i] for i in s[1]), REPS)
    fs = g.findings({"reader.answer_s": pts})
    assert fs == []


def test_red_b_planted_size_refusing_restore_is_flagged():
    def restore(n):
        if n != 256:
            raise ValueError("REFUSED: size changed")

    fs = g.findings({}, restores=g.restore_outcomes((256, 2_560), lambda n: n, restore))
    assert [f[:2] for f in fs] == [("RESTORE_REFUSED", 2_560)]


def test_control_a_size_accepting_restore_is_not_flagged():
    assert g.findings({}, restores=g.restore_outcomes((256, 2_560), lambda n: n, lambda n: n)) == []


def test_red_c_planted_quadratic_cost_is_caught_by_the_exponent():
    pts = g.scan((250, 500, 1000, 2000), lambda n: n, lambda n: sum(range(n * n)))
    assert [f[0] for f in g.findings({"planted.quadratic_s": pts})] == ["SUPERLINEAR"]


def test_control_a_linear_cost_is_not_flagged():
    pts = g.scan(SIZES, lambda n: n, lambda n: sum(range(n)), REPS)
    assert g.findings({"planted.linear_s": pts}) == []


def test_an_unconstructed_size_is_a_finding():
    assert g.findings({}, unconstructed={10**9: "MemoryError: "}) == [
        ("UNCONSTRUCTED", 10**9, "MemoryError: ")
    ]


def test_red_d_a_planted_dense_reader_inside_measure_size_is_flagged():
    assert ("DENSE", "reader.answer_s") in [f[:2] for f in g.planted_reader(True)]


def test_control_an_active_only_reader_inside_measure_size_is_not_flagged():
    assert g.planted_reader(False) == []


def test_the_flag_reads_the_top_pair_exponent_too():
    # flat, then a decade of linear growth: whole-span exponent 0.3, top pair 1
    late = [(1_000, 1.0), (10_000, 1.0), (100_000, 1.0), (1_000_000, 10.0)]
    assert g.fit(late)["exponent"] < g.DENSE_BAR
    assert [f[:2] for f in g.findings({"reader.answer_s": late})] == [("DENSE", "reader.answer_s")]


def test_build_pool_at_256_is_the_brains_reservoir():
    from snn_data_lake.engine.brain import _reservoir_binding, make_reservoir

    assert g.build_pool(256).fingerprint() == make_reservoir(g.SEED).fingerprint()
    assert _reservoir_binding(g.build_pool(256), g.SEED) == _reservoir_binding(
        make_reservoir(g.SEED), g.SEED
    )


def test_todays_restore_refuses_a_resized_pool_and_the_instrument_reports_it():
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    def save(n):
        pool = g.build_pool(n)
        return json.loads(json.dumps(reservoir_carrier(pool, g.SEED, 0)))

    out = g.restore_outcomes((256, 2_560), save, lambda rec: restore_reservoir(rec, g.SEED))
    assert out[256] == "accepted"
    assert "REFUSED" in out[2_560]
    assert [f[:2] for f in g.findings({}, restores=out)] == [("RESTORE_REFUSED", 2_560)]


def test_run_uses_a_scratch_home_and_reports_every_part(monkeypatch, tmp_path):
    before = str(tmp_path / "before")
    monkeypatch.setenv("NORD_HOME", before)
    monkeypatch.delenv("SNDL_LIVE_HOME_GUARD", raising=False)
    seen, measure = [], g.measure_size

    def spy(n, reps):
        seen.append((os.environ["NORD_HOME"], os.environ.get("SNDL_LIVE_HOME_GUARD")))
        return measure(n, reps)

    monkeypatch.setattr(g, "measure_size", spy)
    r = g.run((300, 600), reps=1)
    assert seen and all(h == r["scratch_home"] and guard == "1" for h, guard in seen)
    assert "g11_cost_" in r["scratch_home"] and not os.path.exists(r["scratch_home"])
    assert os.environ["NORD_HOME"] == before and "SNDL_LIVE_HOME_GUARD" not in os.environ
    assert r["born_restore"] == "accepted" and r["labels"] == len(g.LABELS)
    row = r["rows"]["300"]
    assert row["reservoir.quiet_active"] == 0.0
    for key in ("reservoir.bytes", "reservoir.join_s", "reader.answer_s", "save.reservoir_bytes"):
        assert key in row
    assert "restore.reservoir_s" not in row  # a refusal's time stays out of the fits
    assert row["restore.reservoir"].startswith("ValueError: REFUSED")
    assert ("RESTORE_REFUSED", 300) in [f[:2] for f in r["findings"]]
