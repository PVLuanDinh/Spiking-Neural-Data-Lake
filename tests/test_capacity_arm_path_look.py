"""G10 capacity family, arm-path growth look (criteria r1; report only). Smoke reads use seed 11
only, with G3's seed guard widened in-test for that one seed; the run takes board seeds inside
G3's block."""

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator_pure as pg

REFUSED = "REFUSED (instrument cannot read units on stack-ON; carried certificate owed)"


@pytest.fixture
def seed11(monkeypatch):
    real = gl.seed_block
    monkeypatch.setattr(gl, "seed_block", lambda b=gl.SEED_BLOCK: b if b == (11, 12) else real(b))
    return (11, 12)


def test_combined_cannot_bind_to_the_arm_path_as_built_and_cell_a_can():
    assert sw.arm_binds("a") is True
    why = sw.arm_binds("combined")
    assert why is not True and "unsupported checkpoint value" in why


def test_terminal_unresolved_after_an_admission_reads_refused():
    assert sw.arm_reading("UNRESOLVED", 27, ["CAPACITY", "UNRESOLVED"]) == REFUSED
    assert sw.arm_reading("UNRESOLVED", 0, ["UNRESOLVED"]) == "UNRESOLVED"
    assert sw.arm_reading("SOLVED", 9, ["CAPACITY"]) == "SOLVED"


def test_unsolved_while_still_capacity_reads_source_did_not_find_a_set():
    out = sw.arm_reading("UNSOLVED", 45, ["CAPACITY"] * 6)
    assert out == "UNSOLVED: source did not find a separating set"
    assert sw.arm_reading("UNSOLVED", 9, ["CAPACITY", "UNRESOLVED"]) == "UNSOLVED"


def test_a_targeted_run_records_sets_selectivity_witness_stop_and_label(seed11):
    pid = pg.all_ids("cap4r", 0)[0]
    row = sw.arm_run(11, pid, "TARGETED", block=seed11, epochs=40)
    assert row["label"] == sw.ARM_LABEL and row["cell"] == "a, unprotected"
    assert row["admitted"] == len(row["units"]) > 0
    for u in row["units"]:
        assert set(u["fires_on"]) <= {0, 1, 2, 3} and isinstance(u["selective"], bool)
    assert row["distinct_sets"] == len({tuple(u["fires_on"]) for u in row["units"]})
    assert sum(row["fire_counts"].values()) == row["admitted"]
    assert set(row["fire_counts"]) == {"0", "1", "2+"}
    assert len(row["witness_after_admission"]) == row["admissions"]
    assert all("lift_witness" in r for r in row["readings"])
    assert row["stop_reason"] in sw.ARM_STOPS
    assert row["over_growth"] == max(0, row["admitted"] - sw.ARM_WITNESS_UNITS)
    assert isinstance(row["kstar_cover"], bool)
    firing = [u for u in row["units"] if u["fires_on"]]
    assert row["selective_firing_units"] == sum(u["selective"] for u in firing)


def test_sham_holds_outputs(seed11):
    row = sw.arm_run(11, pg.all_ids("cap4", 0)[0], "SHAM", block=seed11, epochs=20)
    assert row["arm"] == "SHAM" and row["label"] == sw.ARM_LABEL


def test_the_run_refuses_until_the_seed_line_is_filled(tmp_path, monkeypatch):
    monkeypatch.setattr(sw, "ARM_FIXTURE", ())
    with pytest.raises(ValueError, match="seed line"):
        sw.run_arm_look(tmp_path / "rows.jsonl", 9001, 0)


def test_seeds_must_sit_inside_g3s_block(tmp_path, monkeypatch):
    monkeypatch.setattr(sw, "ARM_FIXTURE", ((11, 0),))
    with pytest.raises(ValueError, match="9000"):
        sw.run_arm_look(tmp_path / "rows.jsonl", 11, 0)


def test_floor_and_static_read_the_cell_they_are_given(monkeypatch):
    seen = []
    real = sw.build
    monkeypatch.setattr(sw, "build", lambda seed, cell: seen.append(cell) or real(seed, cell))
    sw._why_arm(11, pg.all_ids("cap4", 0)[0], True, None, margin=sw.A4_MARGIN, cell="a")
    assert seen and set(seen) == {"a"}


def test_the_reading_counts_states_and_the_stack_on_point():
    def arm(state, kinds, admitted):
        return {"state": state, "reading": sw.arm_reading(state, admitted, kinds),
                "admitted": admitted,
                "readings": [{"kind": k, "size": 9 * i} for i, k in enumerate(kinds)],
                "over_growth": max(0, admitted - 4), "kstar_cover": False, "units": []}  # fmt: skip

    rows = [
        {"family": "cap4r", "floor_a": {"floor_solved": False}, "static": {"solved": True},
         "TARGETED": arm("UNRESOLVED", ["CAPACITY", "CAPACITY", "UNRESOLVED"], 18),
         "SHAM": arm("UNSOLVED", ["CAPACITY"] * 3, 18)},
        {"family": "cap4r", "floor_a": {"floor_solved": True}, "static": {"solved": True},
         "TARGETED": arm("UNSOLVED", ["CAPACITY"] * 4, 27),
         "SHAM": arm("UNSOLVED", ["CAPACITY"] * 3, 18)},
    ]  # fmt: skip
    out = sw.arm_look_reading(rows)["cap4r"]
    assert out["TARGETED"]["readings"] == {
        REFUSED: 1,
        "UNSOLVED: source did not find a separating set": 1,
    }
    assert out["stack_on"] == {"reach_unresolved": 1, "first_size": [18], "end_there": 1,
                               "capacity_throughout": 1}  # fmt: skip
    assert out["floor_a_solved"] == 1 and out["static_solved"] == 2


def test_the_seed_line_is_the_boards_line_107():
    assert sw.ARM_FIXTURE == ((9920, 0), (9921, 1))
