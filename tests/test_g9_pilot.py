"""G9's pilot driver (sign-off text r9, S7): locked until the screen says GO. Nothing here builds
a brain; the arms themselves are tested with the screen's driver."""

import json
import math

import pytest

from snn_data_lake.instruments import g9_pilot as gp
from snn_data_lake.instruments import g9_screen as sc

CODE = {"commit": "c", "clean": True, "digest": "x"}
PASS = {"name": "PASS", "learned": 70, "no_units": 5, "record": "0" * 64}


@pytest.fixture
def lifted(monkeypatch):
    """Every lock filled in: the growth test's verdict, the screen's GO, the freeze, the board."""
    from snn_data_lake.instruments import growth_confirm

    monkeypatch.setattr(sc, "VERDICT", PASS)
    monkeypatch.setattr(sc, "BOARD_LINE", 998)
    monkeypatch.setattr(sc, "perception", lambda: {"tier": "eprop-snn", "assets": sc.PERCEPTION})
    for name, value in sc.MATH.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(growth_confirm, "code_identity", lambda: CODE)
    monkeypatch.setattr(gp, "SCREEN", {"reading": "GO", "record": "1" * 64})
    monkeypatch.setattr(gp, "FREEZE", "2" * 64)
    monkeypatch.setattr(gp, "BOARD_LINE", 999)


def test_the_pilot_ships_locked():
    assert {*gp.SCREEN.values(), gp.FREEZE, gp.BOARD_LINE} == {None}
    for seed in (*gp.SEEDS, *sc.SEEDS, 9901, 0):
        with pytest.raises(sc.ScreenRefused, match="^HOLD"):
            gp.check_run(seed, "gc.m1", sc.EPOCHS)
    with pytest.raises(sc.ScreenRefused, match="^PROBLEM"):
        gp.check_run(9900, "gc.m1", 1)
    gp.check_run(9900, "c1d", 1)


@pytest.mark.parametrize(
    "where, name, value, why",
    [
        (sc, "VERDICT", {**PASS, "name": "FAIL"}, "growth confirmation"),
        (gp, "SCREEN", {"reading": "STOP: engine floor on dev seeds", "record": "1" * 64}, "STOP"),
        (gp, "SCREEN", {"reading": "GO", "record": None}, "screen"),
        (gp, "FREEZE", None, "frozen"),
        (gp, "BOARD_LINE", None, "board"),
    ],
)
def test_each_missing_step_keeps_the_pilot_locked(lifted, monkeypatch, where, name, value, why):
    assert gp.hold() is None
    gp.check_run(gp.SEEDS[0], "gc.m1", sc.EPOCHS)
    monkeypatch.setattr(where, name, value)
    assert why in gp.hold()
    with pytest.raises(sc.ScreenRefused, match="^HOLD"):
        gp.check_run(gp.SEEDS[0], "gc.m1", sc.EPOCHS)


def test_a_seed_of_the_screen_and_a_wrong_setting_are_refused(lifted, monkeypatch):
    with pytest.raises(sc.ScreenRefused, match="^SEED"):
        gp.check_run(sc.SEEDS[0], "gc.m1", sc.EPOCHS)
    with pytest.raises(sc.ScreenRefused, match="^PROBLEM"):
        gp.check_run(gp.SEEDS[0], "c1d", sc.EPOCHS)
    with pytest.raises(sc.ScreenRefused, match="^EPOCHS"):
        gp.check_run(gp.SEEDS[0], "gc.m1", 1)
    monkeypatch.setenv("OMP_NUM_THREADS", "4")
    with pytest.raises(sc.ScreenRefused, match="^MATH"):
        gp.check_run(gp.SEEDS[0], "gc.m1", sc.EPOCHS)


def test_the_pilots_seeds_are_seventeen_of_g9s_own_and_not_the_screens():
    from snn_data_lake.growth.growth_loop import G9_BLOCK, check_spacing
    from snn_data_lake.instruments.g9_recut_run import SEEDS

    assert len(set(gp.SEEDS)) == 17 and not set(gp.SEEDS) & set(sc.SEEDS)
    assert (gp.SEEDS[0], gp.SEEDS[-1]) == (672704, 673792)
    for seed in gp.SEEDS:
        check_spacing(seed, G9_BLOCK)
        assert SEEDS[seed].startswith("G9's pilot")


def test_only_the_first_seed_carries_the_two_sleep_arms(tmp_path, monkeypatch):
    ran = []

    def run_arm(seed, problem_id, arm_id, epochs, size=None):
        ran.append((seed, arm_id, size))
        return {"seed": seed, "arm": arm_id, "void": None, "taught": {"unit_ids": [7] * 9}}

    assert gp.arms_of(gp.SEEDS[0]) == (*sc.ARMS, "A10", "A10T")
    assert all(gp.arms_of(s) == sc.ARMS for s in gp.SEEDS[1:])
    monkeypatch.setattr(sc, "run_arm", run_arm)
    monkeypatch.setattr(sc, "code_named", lambda: CODE)
    assert gp.main(["--seed", "9900", "--epochs", "1", "--out", str(tmp_path)]) == 0
    assert [r[1] for r in ran] == ["N0", "N0R", "A0", "A5", "A10", "A10T"]
    assert [r[2] for r in ran] == [None, None, None, 9, None, None]
    rows = [json.loads(x) for x in (tmp_path / "c1d-9900.jsonl").read_text().splitlines()]
    assert [r["arm"] for r in rows[1:]] == [r[1] for r in ran]
    with pytest.raises(sc.ScreenRefused, match="^DONE"):
        gp.main(["--seed", "9900", "--epochs", "1", "--out", str(tmp_path)])


def test_a_claimed_seed_writes_to_the_pilots_one_folder_only(lifted, tmp_path, monkeypatch):
    assert gp.OUT != sc.OUT
    with pytest.raises(sc.ScreenRefused, match="^OUT"):
        gp.main(["--seed", str(gp.SEEDS[0]), "--out", str(tmp_path)])
    assert not list(tmp_path.glob("*.jsonl"))
    row = {"void": None, "taught": {"unit_ids": [7]}}
    monkeypatch.setattr(sc, "run_arm", lambda seed, p, arm, *a: {**row, "seed": seed, "arm": arm})
    monkeypatch.setattr(sc, "code_named", lambda: CODE)
    monkeypatch.setattr(gp, "OUT", str(tmp_path))
    monkeypatch.setattr(sc, "fixture_digest", lambda: "f" * 64)
    with pytest.raises(sc.ScreenRefused, match="^FIXTURE"):
        gp.main(["--seed", str(gp.SEEDS[1]), "--out", str(tmp_path)])
    monkeypatch.setattr(sc, "fixture_digest", lambda: sc.FIXTURE)
    assert gp.main(["--seed", str(gp.SEEDS[1]), "--out", str(tmp_path)]) == 0
    assert [r["arm"] for r in sc.load(tmp_path / f"gc.m1-{gp.SEEDS[1]}.jsonl")] == list(sc.ARMS)


def _rows(n0=0, n0r=0, a0=17, a5=17, read=lambda i, arm: None):
    """The whole pilot, with the first k seeds of each arm solved."""
    solved, rows = {"N0": n0, "N0R": n0r, "A0": a0, "A5": a5, "A10": 1, "A10T": 1}, []
    for i, seed in enumerate(gp.SEEDS):
        for arm in gp.arms_of(seed):
            right = 48 if i < solved[arm] else 24
            slept = [{"asleep_ticks": 0 if arm == "A10" else 10}] * 16
            row = {"seed": seed, "problem": "gc.m1", "arm": arm, "epochs": sc.EPOCHS}
            row.update(rehearsal=False, code={**CODE, "machine": str(seed)}, void=None)
            row.update(read={"right": right, "n": 48, "answers": [right]}, solved=right == 48)
            row.update(silenced={"right": 24, "n": 48}, slept=slept)
            row.update(taught={"unit_ids": [7], "passed": [False] * 16}, **(read(i, arm) or {}))
            rows.append(row)
    return rows


def test_the_planning_rates_follow_the_signed_rule(lifted):
    # 70 of 84: the 80% lower limit; 17 of 17 in the pilot has upper limit 1, which never raises it
    out = gp.reading(_rows(n0=0, n0r=2))
    assert out["n0_planned"] == pytest.approx(0.24, abs=0.005)  # the larger of the two forms
    plan = out["a0_planned"]
    assert out["reading"].startswith("SIZE IT") and 0.75 < plan < 70 / 84
    # the pilot may lower A0's plan, to its own 80% upper limit
    low = gp.reading(_rows(a0=11))
    assert low["a0_planned"] < plan and low["a0_planned"] == pytest.approx(0.77, abs=0.03)


def test_a_small_gap_or_a_low_engine_stops_the_campaign(lifted):
    assert "gap not shown at 17 seeds" in gp.reading(_rows(n0r=9))["reading"]
    assert "A0's planned rate" in gp.reading(_rows(a0=5))["reading"]


def test_a_void_gating_row_goes_back_to_the_reviewers(lifted):
    void = lambda i, arm: {"void": "planted"} if (i, arm) == (3, "N0R") else None  # noqa: E731
    out = gp.reading(_rows(read=void))
    assert out["reading"].startswith("BACK TO C AND D") and out["a0_planned"] is None
    spare = lambda i, arm: {"void": "planted"} if (i, arm) == (3, "A5") else None  # noqa: E731
    out = gp.reading(_rows(read=spare))
    assert out["reading"].startswith("SIZE IT") and out["a0_minus_a5"]["n"] == 16


def test_the_spread_of_a0_minus_a5_is_on_the_plans_score_with_its_80_percent_limit(lifted):
    out = gp.reading(_rows(a0=17, a5=8))["a0_minus_a5"]  # 9 seeds differ by 1 on 2 * right / n - 1
    sd = math.sqrt(sum((d - 9 / 17) ** 2 for d in [1] * 9 + [0] * 8) / 16)
    assert out["mean"] == pytest.approx(9 / 17) and out["sd"] == pytest.approx(sd)
    assert out["sd_80_upper"] / sd == pytest.approx(1.2, abs=0.02)  # the sign-off text's factor


def test_the_spread_is_not_measured_with_more_than_two_pairs_missing(lifted):
    """Reviewer D, 2026-12-28: a void A5 need not be random, so the missing seeds are named."""

    def void(k):
        return lambda i, arm: {"void": "planted"} if i < k and arm == "A5" else None

    two, three = (gp.reading(_rows(read=void(k))) for k in (2, 3))
    assert two["a0_minus_a5"]["n"] == 15 and two["a0_minus_a5"]["sd"] is not None
    assert two["a0_minus_a5"]["missing"] == {str(s): ["A5"] for s in gp.SEEDS[:2]}
    assert "only A5 is missing" in two["a0_minus_a5"]["chosen_seeds"]  # reviewer C
    both = lambda i, arm: {"void": "planted"} if i == 0 and arm in ("A0", "A5") else None  # noqa: E731
    out = gp.reading(_rows(read=both))["a0_minus_a5"]
    assert out["missing"] == {str(gp.SEEDS[0]): ["A0", "A5"]} and "chosen_seeds" not in out
    assert three["a0_minus_a5"] == {
        "n": 14,
        "missing": {str(s): ["A5"] for s in gp.SEEDS[:3]},
        "chosen_seeds": three["a0_minus_a5"]["chosen_seeds"],
        "not_measured": "more than 2 pairs missing; it sizes no leg",
    }
    assert three["reading"].startswith("SIZE IT")


@pytest.mark.parametrize(
    "arm, change",
    [
        ("A10", {"slept": [{"asleep_ticks": 10}]}),
        ("A10", {"void": "planted"}),
        ("A10T", {"read": {"right": 47, "n": 48}}),
        ("A10T", {"void": "planted"}),
    ],
)
def test_a_fault_of_the_sleep_switch_stops_the_sleep_legs_only(lifted, arm, change):
    assert gp.reading(_rows())["sleep_switch"] == "shown"
    out = gp.reading(_rows(read=lambda i, a: change if a == arm else None))
    assert out["sleep_switch"].startswith("SLEEP SWITCH NOT SHOWN: no sleep leg may be carried")
    assert out["reading"].startswith("SIZE IT")


def test_the_reading_wants_every_row_and_one_code_version(lifted):
    rows = _rows()
    for wrong in (rows[:-1], [*rows, rows[0]], [{**rows[0], "seed": sc.SEEDS[0]}, *rows[1:]]):
        with pytest.raises(sc.ScreenRefused, match="^ROWS"):
            gp.reading(wrong)
    rows[5]["code"] = {**rows[5]["code"], "commit": "d"}
    with pytest.raises(sc.ScreenRefused, match="^ROWS"):
        gp.reading(rows)


def test_the_reading_from_files_equals_the_reading_of_the_rows(lifted, tmp_path, capsys):
    rows = _rows()
    for seed in gp.SEEDS:
        head = {"seed": seed, "code": {**CODE, "machine": str(seed)}}
        lines = [head, *(r for r in rows if r["seed"] == seed)]
        text = "".join(json.dumps(x) + "\n" for x in lines)
        (tmp_path / f"gc.m1-{seed}.jsonl").write_text(text)
    assert gp.main(["--read", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out.splitlines()[-1]) == gp.reading(rows)
