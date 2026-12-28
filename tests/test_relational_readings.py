"""G5: the two relational readings (docs/handoff/g5-relational-1228/DESIGN-1228.md).

Fixture RNG seeds only."""

import ast
import statistics
from pathlib import Path

import pytest

import snn_data_lake
from snn_data_lake.growth.placement import place_labeled
from snn_data_lake.readout import relational_readings as rr
from snn_data_lake.readout.g5_part_d_adaptors import AdaptorError, DeltaAdaptor

SEEDS = range(20261003, 20261011)  # SEEDS.md: RNG seeds of fixtures
RECORDS = rr.planted_records()
DEEP = rr.layer_lines(RECORDS)
UPPER = [k for k in range(48) if RECORDS[k]["layer"] in ("Layer 2", "Layer 3") and k % 8 < 6]


@pytest.mark.parametrize("seed", SEEDS)
def test_the_layer_reading_solves_the_deep_case_and_fails_the_upper_one(seed):
    layer, _, every = rr.layer_case(seed, DEEP)
    assert layer >= 0.9 and every >= 0.9
    layer, shuffled, every = rr.layer_case(seed, UPPER)
    assert layer <= 0.5 and every >= 0.9 and shuffled > layer


def test_the_planted_deep_case_passes_the_counted_line_against_the_shuffle():
    """Design section 5, layer line 1: mean gap >= 0.05, one-sided 95% lower limit > 0 (7 df)."""
    gaps = [a - b for a, b, _ in (rr.layer_case(s, DEEP) for s in SEEDS)]
    mean, sd = statistics.mean(gaps), statistics.stdev(gaps)
    assert mean >= 0.05 and mean - 1.895 * sd / len(gaps) ** 0.5 > 0


@pytest.mark.parametrize("seed", SEEDS)
def test_the_coupling_solves_the_relabelled_case_and_fails_the_merged_one(seed):
    coupled, totals, held, learning = rr.coupling_case(seed, False)
    assert coupled >= 0.9 and totals <= 0.1 and held <= 0.1 and learning >= 0.9
    coupled, _, _, learning = rr.coupling_case(seed, True)
    assert coupled <= 0.75 and learning >= 0.9


def test_layer_lines_reads_real_birth_records():
    records = place_labeled(
        200,
        unit_ids=range(500, 700),
        region="cortex",
        site=(0.0, 0.0),
        problem_id="fixture",
        batch_id="b0",
        seed=20261003,
        centre_um=(0.0, 0.0),
        density_per_mm2=1000.0,
    )
    lines = rr.layer_lines(records)
    assert lines == [
        k for k, r in enumerate(records) if r["layer"] in ("Layer 5", "Layer 6") and r["sign"] == 1
    ]
    assert 0 < len(lines) < 100


def test_the_shuffle_keeps_size_and_signs_and_moves_the_layers():
    out = rr.shuffled_layers(RECORDS, 1)
    lines = rr.layer_lines(out)
    assert len(lines) == len(DEEP) and lines != DEEP
    assert [r["sign"] for r in out] == [r["sign"] for r in RECORDS]
    assert [r["layer"] for r in out if r["sign"] == -1] == [
        r["layer"] for r in RECORDS if r["sign"] == -1
    ]
    assert RECORDS == rr.planted_records()  # the input is not changed
    assert out == rr.shuffled_layers(RECORDS, 1) != rr.shuffled_layers(RECORDS, 2)


def test_a_line_outside_the_deep_layers_never_moves_the_layer_reading():
    rows = rr.planted_rows(20261003, DEEP)
    a, b = rr.LayerReading(rr.LABELS4, RECORDS), rr.LayerReading(rr.LABELS4, RECORDS)
    for x, y in rows:
        a.learn(x, y)
        b.learn([v if k in DEEP else 1.0 - v for k, v in enumerate(x)], y)
    assert a.beta.tolist() == b.beta.tolist() and a.beta.abs().sum() > 0


def test_before_the_hold_and_without_counts_the_coupled_reader_is_the_delta_reader():
    rows = rr.planted_rows(20261003, range(16), width=16)
    for mode in rr.MODES:
        coupled, plain = rr.CoupledReading(rr.LABELS4, 16, mode), DeltaAdaptor(rr.LABELS4, 16)
        for x, y in rows[:120]:
            coupled.learn(x, y)
            plain.learn(x, y)
        assert coupled.counts.sum() == 0 and coupled.beta.tolist() == plain.beta.tolist()
        coupled.hold()
        assert all(coupled.respond(x) == plain.respond(x) for x, _ in rows)
        coupled.learn(rows[0][0], "c")
        assert coupled.beta.tolist() == plain.beta.tolist() and coupled.counts.sum() == 1


def test_the_coupling_matrix_by_hand():
    full, marg = rr.CoupledReading("abc", 2), rr.CoupledReading("abc", 2, "marg")
    for r in (full, marg):
        r.hold()
        for label in "bbb":  # no weight yet: the reader answers "a"
            r.learn([1.0, 0.0], label)
    assert full.coupling().tolist() == [[0.25, 0.75, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    assert marg.coupling().tolist() == [[0.25, 0.0, 0.0], [0.0, 4.0, 0.0], [0.0, 0.0, 1.0]]
    assert full.respond([1.0, 0.0]) == "b"


def test_refusals():
    with pytest.raises(AdaptorError, match="Layer 5 or 6"):
        rr.LayerReading(rr.LABELS4, [r for r in RECORDS if r["layer"] == "Layer 2"])
    with pytest.raises(AdaptorError, match="48 units"):
        rr.LayerReading(rr.LABELS4, RECORDS).learn([0.0] * len(DEEP), "a")
    with pytest.raises(AdaptorError, match="two answers"):
        rr.CoupledReading(("a", "b"), 4)
    with pytest.raises(AdaptorError, match="mode"):
        rr.CoupledReading(rr.LABELS4, 4, "perm")
    with pytest.raises(AdaptorError, match="unknown label"):
        rr.CoupledReading(rr.LABELS4, 2).learn([0.0, 0.0], "z")
    held = rr.CoupledReading(rr.LABELS4, 2)
    held.learn([1.0, 0.0], "a")
    held.hold()
    before = held.state()["beta_sha"]
    with pytest.raises(AdaptorError, match="not finite"):
        held.learn([float("nan"), 0.0], "b")
    assert held.counts.sum() == 0 and held.state()["beta_sha"] == before


def test_nothing_in_src_builds_either_reading():
    """Off by default: no other module imports this one (the registries name it as a string)."""
    src = Path(snn_data_lake.__file__).parent
    users = []
    for path in src.rglob("*.py"):
        if path.name == "relational_readings.py":
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.ImportFrom):
                names = [node.module or "", *(a.name for a in node.names)]
            elif isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            if any("relational_readings" in n for n in names):
                users.append(path.name)
    assert users == []


def test_self_check():
    rr.main()
