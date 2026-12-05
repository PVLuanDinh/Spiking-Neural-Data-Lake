"""The generator's dev read (instruments/g10_generator_dev.py): readings on fixtures only."""

from snn_data_lake.instruments import g10_generator_dev as gd
from snn_data_lake.instruments import problem_generator as pg


def test_the_fixture_self_check_passes_with_its_reds():
    assert gd.main([]) == 0


def test_a_sitting_reports_the_scorers_cost_and_a_cost_per_label():
    pid = pg.ids("sep4", 0, 3)["exam"][0]
    out = gd.sit(gd._Rote(slow=2), pid, 0)
    assert out["solved"] and out["cost"] == 3 * 4 and not out["minimum"]
    assert set(out["cost_by_label"].values()) == {12}
    never = gd.sit(gd._Rote(slow=10**6), pid, 0)
    assert (never["solved"], never["cost"]) == (False, gd.CAP)
    assert set(never["cost_by_label"].values()) == {gd.CAP}


def test_the_last_generation_takes_no_decision():
    rows = gd.walk(lambda seed, rate: gd._Rote(), 0, 0, "sep3", 0.06)
    last = pg.generations("sep3") - 1
    assert {r["role"] for r in rows if r["generation"] == last} == {"train", "exam"}
    assert {r["role"] for r in rows if r["generation"] == last - 1} >= {"keep", "redraw"}


def _exam_rows(family, cost):
    return [
        {
            "arm": "carried",
            "family": family,
            "role": "exam",
            "rate": rate,
            "seed": seed,
            "generation": g,
            "cost": cost(rate, g >= pg.SHIFT_AT) + (seed * (1 + int(rate * 100))) % 5,
        }
        for rate in gd.RATES
        for seed in range(8)
        for g in range(pg.generations(family))
    ]


def test_a_planted_crossover_is_found_and_a_flat_stream_is_not():
    crossed = _exam_rows("sep34", lambda rate, late: 100 * (rate if late else 0.2 - rate) + 20)
    out = gd.crossover(crossed, "sep34")
    assert out["ok"] and (out["best_before"], out["best_after"]) == (0.2, 0.02)
    flat = _exam_rows("sep43", lambda rate, late: 100 * rate + 20)
    assert not gd.crossover(flat, "sep43")["ok"]
