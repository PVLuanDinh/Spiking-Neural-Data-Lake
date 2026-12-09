"""R2 amendment A12 (FROZEN 2026-12-09, specs/022-unified-brain-arc/evidence/r2-amendment-A12-DRAFT-
2026-12-08.md), each rule with its own red: A12.1 the structural-red precondition (O_cursor, O_rw),
A12.2 the R2-c7 positive-control precondition and its report-only held-out flag, A12.3 the platform
stamp. Synthetic records; the recorded-data checks skip when the counted-run directory is absent."""

import copy
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest
from test_r2_instr_fix import P2_BLOCK, P3_BLOCK, _k1g_arms
from test_replay_hydration_instrument import _arms, _differ
from test_replay_hydration_instrument import _per_seed as _bare_per_seed

from snn_data_lake.instruments import replay_hydration as rh

COUNTED = Path(os.environ.get("R2_COUNTED_DIR", r"D:\AI-project\lanes\r2-machine-counted-1208"))
EVIDENCE = (
    Path(__file__).resolve().parents[1] / "specs/022-unified-brain-arc/evidence/r2-counted-1208"
)


PERCEPTION = {"tier": "stdlib", "real": False, "audio": False, "assets": {}}


def _per_seed(**over):
    """The shared synthetic seed record plus the recorded perception tier verdict() now requires."""
    return _bare_per_seed(perception=PERCEPTION, **over)


def _rewirer(pruned, regenerated):
    last = [["'pruned'", pruned], ["'regenerated'", regenerated], ["'turnover'", 0.0]]
    return [["'_budget'", 468], ["'_last'", last]]


def _twin_rw(moves):
    """A structural-ON twin whose nights moved `moves` = [(pruned, regenerated), ...] slots."""
    return {"rows": [{"rewirer": _rewirer(p, r)} for p, r in moves]}


def _mutant(_pruned, _regenerated):  # a precondition that ignores the move count
    return True


# ---- A12.1 ----------------------


def test_a12_r1_a_sign_stable_substrate_reads_invalid_and_a_mutant_that_ignores_moves_reads_valid(
    monkeypatch,
):
    still = _twin_rw([(0, 0)] * 6)
    rec = rh.c3_moves(still)
    assert rec["valid"] is False and rec["pruned"] == [0] * 6 and rec["regenerated"] == [0] * 6
    monkeypatch.setattr(rh, "_c3_precondition", _mutant)
    assert rh.c3_moves(still)["valid"] is True, "the mutant must read differently, or R1 is blind"


def _p2_verdict(monkeypatch, nights_per_seed, **over):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P2")
    per = {
        s: _per_seed(c3_moves=rh.c3_moves(_twin_rw(nights)), **over)
        for s, nights in zip(P2_BLOCK, nights_per_seed, strict=True)
    }
    return rh.verdict(per, list(P2_BLOCK)), per


MOVED, STILL = [(1, 1)] + [(0, 0)] * 5, [(0, 0)] * 6


def test_p2_one_invalid_seed_is_neither_fired_nor_missed_and_the_block_still_reads(monkeypatch):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P2")
    _, per = _p2_verdict(monkeypatch, [STILL] + [MOVED] * 7)
    per[P2_BLOCK[0]]["reds"]["O_cursor"] = (
        False  # the INVALID seed's red cannot fire: never counted
    )
    v = rh.verdict(per, list(P2_BLOCK))
    assert v["verdict"] == "PASS" and not v["unread"], v
    block = v["structural_precondition"]
    assert block["invalid_seeds"] == [P2_BLOCK[0]] and block["vacuity_rate"] == 1 / 8
    assert set(block["moves"]) == set(P2_BLOCK[1:])
    assert block["moves"][P2_BLOCK[1]] == {
        "pruned": [1, 0, 0, 0, 0, 0],
        "regenerated": [1, 0, 0, 0, 0, 0],
    }
    per[P2_BLOCK[1]]["reds"]["O_cursor"] = (
        False  # a VALID seed whose red does not fire is still RED
    )
    assert rh.verdict(per, list(P2_BLOCK))["verdict"] == "RED"


def test_p2_more_than_two_invalid_seeds_is_unread_never_a_pass_or_a_red(monkeypatch):
    v, _ = _p2_verdict(monkeypatch, [STILL] * 3 + [MOVED] * 5, c6={"K3": False})
    assert v["verdict"] == "UNREAD" and v["unread"] and v["R2-c3"] == "UNREAD", v
    assert v["structural_precondition"]["vacuity_rate"] == 3 / 8
    v, _ = _p2_verdict(monkeypatch, [STILL] * 2 + [MOVED] * 6)
    assert v["verdict"] == "PASS"  # two invalid is the floor (6 of 8 valid)


def test_p2_a_mutant_precondition_that_ignores_moves_misreads_the_unread_block(monkeypatch):
    nights = [STILL] * 3 + [MOVED] * 5
    assert _p2_verdict(monkeypatch, nights)[0]["verdict"] == "UNREAD"
    monkeypatch.setattr(rh, "_c3_precondition", _mutant)
    v, _ = _p2_verdict(monkeypatch, nights)  # c3_moves is now recomputed under the mutant
    assert v["verdict"] != "UNREAD", "the red is blind: the mutant read the same as the rule"


def test_o_rw_is_invalid_the_same_way_in_the_part_that_reads_it(monkeypatch):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P1")
    block = tuple(range(15010, 15018))
    per = {s: _per_seed(c3_moves=rh.c3_moves(_twin_rw(MOVED))) for s in block}
    per[block[0]]["c3_moves"] = rh.c3_moves(_twin_rw(STILL))
    per[block[0]]["reds"]["O_rw"] = False
    v = rh.verdict(per, list(block))
    assert v["structural_precondition"]["invalid_seeds"] == [block[0]] and v["verdict"] == "PASS"


def test_a12_r2_a_planted_move_is_counted_and_a_fire_must_name_what_it_moved():
    rec = rh.c3_moves(_twin_rw([(1, 1)]))
    assert rec["valid"] is True and sum(rec["pruned"]) + sum(rec["regenerated"]) >= 1
    arms = _arms()
    _differ(arms["O_cursor"])
    c = rh.seed_comparisons(arms)
    assert c["attribution"]["O_cursor"] and c["reds"]["O_cursor"] is True
    neutered = _arms()  # records differ, but on nothing the attribution lists: not a fire
    neutered["O_cursor"]["rows"].pop()  # one night fewer: unequal, but nothing to attribute
    assert not rh.records_equal(neutered["O_cursor"], neutered["twin_K1"])
    c = rh.seed_comparisons(neutered)
    assert c["attribution"]["O_cursor"] == [] and c["reds"]["O_cursor"] is False


def test_seed_comparisons_records_the_structural_twins_moves():
    arms = _arms()
    arms["twin_rw"]["rows"] = _twin_rw([(1, 1), (0, 0)])["rows"]
    assert rh.seed_comparisons(arms)["c3_moves"] == {
        "pruned": [1, 0],
        "regenerated": [1, 0],
        "valid": True,
    }


@pytest.mark.skipif(not (COUNTED / "P2/rows.jsonl").exists(), reason="counted P2 record absent")
def test_the_recorded_p2_block_reads_15043_invalid_and_the_other_seven_valid():
    per = json.loads((COUNTED / "P2/per_seed.json").read_text(encoding="utf-8"))
    assert [s for s, c in per.items() if not c["c4_structural_moves"]] == ["15043"]
    moves = {}
    with (COUNTED / "P2/rows.jsonl").open(encoding="utf-8") as fh:
        for line in fh:  # 160 MB: one row at a time, never the whole file
            row = json.loads(line)
            if row["head"] == "r2":
                moves[row["seed"]] = rh.c3_moves(row["arms"]["twin_rw"])
    assert sorted(moves) == list(range(15040, 15048))
    assert [s for s, m in moves.items() if not m["valid"]] == [15043]
    assert all(
        sum(m["pruned"]) + sum(m["regenerated"]) == 2 for s, m in moves.items() if s != 15043
    )


# ---- A12.2 ----------------------


def _saturated_arms():
    arms = _k1g_arms()
    arms["twin_K1g"]["model"]["traj"] = [[4, 2, 1.0], [8, 2, 1.0]]
    return arms


def test_a12_c7_a_twin_scoring_1_at_the_minimum_model_reads_invalid_for_the_positive_control():
    c = rh.c7_seed(_saturated_arms())
    assert c["positive_control"] is False and c["ok"] is False
    assert c["positive_control_invalid"] == rh.K1G_POS_SATURATED
    ok = rh.c7_seed(_k1g_arms())
    assert ok["positive_control"] is True and ok["positive_control_invalid"] is None
    unsaturated = _k1g_arms()  # a perfect score at a LARGER model than the minimum is not saturated
    unsaturated["twin_K1g"]["model"]["traj"] = [[4, 2, 0.5], [8, 5, 1.0]]
    assert rh.c7_seed(unsaturated)["positive_control"] is True


def test_a12_c7_a_mutant_that_ignores_the_score_reads_the_saturated_seed_as_valid(monkeypatch):
    monkeypatch.setattr(rh, "_saturated", lambda model: False)
    c = rh.c7_seed(_saturated_arms())
    assert c["positive_control"] is True, "the mutant must read differently, or the red is blind"


def test_the_heldout_flag_is_report_only_and_names_the_route():
    one_class = _saturated_arms()
    one_class["twin_K1g"]["before"]["buf_y"] = [1] * 35
    mixed = _saturated_arms()
    mixed["twin_K1g"]["before"]["buf_y"] = [0, 1] * 18
    assert rh.c7_seed(one_class)["heldout_single_class"] is True
    assert rh.c7_seed(mixed)["heldout_single_class"] is False
    assert rh.c7_seed(_k1g_arms())["heldout_single_class"] is False  # one row: nothing held out
    no_buffer = _k1g_arms()
    no_buffer["twin_K1g"]["before"]["buf_y"] = []
    assert rh.c7_seed(no_buffer)["heldout_single_class"] is None


def test_the_heldout_flag_never_changes_a_verdict(monkeypatch):
    seen = {}
    for flag in (True, False, None):
        monkeypatch.setattr(rh, "_heldout_single_class", lambda twin, f=flag: f)
        for name, arms in (("sat", _saturated_arms()), ("ok", _k1g_arms())):
            c = rh.c7_seed(arms)
            seen.setdefault(name, set()).add((c["ok"], c["positive_control"]))
    assert all(len(v) == 1 for v in seen.values()), seen


def _p3_verdict(monkeypatch, saturated):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    per = {
        s: _per_seed(c7=rh.c7_seed(_saturated_arms() if s in saturated else _k1g_arms()))
        for s in P3_BLOCK
    }
    return rh.verdict(per, list(P3_BLOCK))


def test_p3_floor_two_invalid_still_reads_three_invalid_is_unread(monkeypatch):
    v = _p3_verdict(monkeypatch, P3_BLOCK[:1])
    assert v["verdict"] == "NOT MET" and v["invalid_seeds"] == [P3_BLOCK[0]], v
    report = v["positive_control_precondition"]
    assert report["invalid_seeds"] == [P3_BLOCK[0]] and report["vacuity_rate"] == 1 / 8
    assert _p3_verdict(monkeypatch, P3_BLOCK[:2])["verdict"] == "NOT MET"
    v = _p3_verdict(monkeypatch, P3_BLOCK[:3])
    assert v["verdict"] == "UNREAD" and v["R2-c7"] == "UNREAD" and v["unread"], v


@pytest.mark.skipif(not (COUNTED / "P3/rows.jsonl").exists(), reason="counted P3 record absent")
def test_the_recorded_p3_block_reads_exactly_15061_invalid_and_flags_only_it():
    per = json.loads((COUNTED / "P3/per_seed.json").read_text(encoding="utf-8"))
    saturated, flagged = [], []
    with (COUNTED / "P3/rows.jsonl").open(encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if row["head"] != "r2":
                continue
            twin = row["arms"]["twin_K1g"]
            saturated += [row["seed"]] * rh._saturated(twin["model"])
            flagged += [row["seed"]] * bool(rh._heldout_single_class(twin))
    assert saturated == [15061] and flagged == [15061]
    assert [s for s, c in per.items() if not c["c7"]["positive_control"]] == ["15061"]


# ---- A12.3 ----------------------


def _load(name):
    spec = importlib.util.spec_from_file_location(f"a12_{name}", EVIDENCE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_stamp_is_sys_platform_and_an_unknown_platform_raises(monkeypatch):
    driver = _load("r2_resumable_campaign")
    assert driver.platform_key()["platform"] == sys.platform
    for unknown in ("darwin", "cloud", ""):
        monkeypatch.setattr(driver.sys, "platform", unknown)
        with pytest.raises(ValueError, match="unknown platform"):
            driver.platform_key()


def _block(part, platform):
    owners = {
        "R2-c1": "P1", "R2-c2": "P1", "R2-c3": "P1P2", "R2-c4": "P1", "R2-c6": "P2",
        "R2-c7": "P3", "R2-c8": "P1P2", "FAILWRITE": "P1",
    }  # fmt: skip
    verdict = {
        "part": part,
        "perception": None,
        "reds": {},
        "planted": {},
        **{b: "PASS" if part in o else f"not {part}'s verdict" for b, o in owners.items()},
    }
    if platform is not None:
        verdict["stamp"] = {"platform": platform}
    return verdict, set()


def test_the_aggregate_refuses_a_platform_that_does_not_match_the_records_stamp():
    aggregate = _load("t103_aggregate").aggregate
    blocks = {p: _block(p, "win32") for p in ("P1", "P2", "P3")}
    assert "win32" in aggregate(blocks, "win32")["verdict"]
    with pytest.raises(ValueError, match="does not match"):
        aggregate(blocks, "linux")
    mixed = copy.deepcopy(blocks)
    mixed["P3"][0]["stamp"]["platform"] = "linux"
    with pytest.raises(ValueError, match="does not match"):
        aggregate(mixed, "win32")
    unstamped = {**blocks, "P2": _block("P2", None)}
    with pytest.raises(ValueError, match="does not match"):
        aggregate(unstamped, "win32")
