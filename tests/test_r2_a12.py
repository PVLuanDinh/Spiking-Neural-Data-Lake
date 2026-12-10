"""R2 amendment A12 (FROZEN 2026-12-09, specs/022-unified-brain-arc/evidence/r2-amendment-A12-DRAFT-
2026-12-08.md), each rule with its own red: A12.1 the structural-red precondition (O_cursor, O_rw),
A12.2 the R2-c7 positive-control precondition and its report-only held-out flag, A12.3 the platform
stamp. Synthetic records; the recorded-data checks skip when the counted-run directory is absent."""

import copy
import importlib.util
import inspect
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


# ---- A12.5 (2026-12-09): the reserve rule, the spent-seed refusal, the attribution reds ----------

#: the A12.5 rerun blocks, read once on 2026-12-09 and SPENT since 2026-12-10: their recorded data
#: stays readable, so these reds read them (`verdict`); P3 now runs 15120-15129 (A12.6)
P2_RERUN, P3_RERUN = tuple(range(15100, 15110)), tuple(range(15110, 15120))


def _p2_rerun(monkeypatch, n, still=(), **over):
    """`n` seeds of the P2 rerun block (8 + reserves in order); the seeds at `still` never moved."""
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P2")
    seeds = list(P2_RERUN[:n])
    per = {
        s: _per_seed(c3_moves=rh.c3_moves(_twin_rw(STILL if i in still else MOVED)), **over)
        for i, s in enumerate(seeds)
    }
    for i in still:
        per[seeds[i]]["reds"]["O_cursor"] = False  # the INVALID seed's red cannot fire
    return per, seeds


def _p3_rerun(monkeypatch, n, saturated=()):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    seeds = list(P3_RERUN[:n])
    per = {
        s: _per_seed(c7=rh.c7_seed(_saturated_arms() if i in saturated else _k1g_arms()))
        for i, s in enumerate(seeds)
    }
    return per, seeds


def test_the_rerun_ranges_are_eight_plus_two_reserves_and_only_p2s_is_spent():
    assert rh.PART_SEEDS["P3"] == tuple(range(15120, 15130))  # the fresh A12.6 block (2026-12-10)
    assert rh.PART_SEEDS["P2"] == P2_RERUN  # P2 has no executable fresh seeds: all spent
    assert rh.BLOCK_SEEDS == 8 and rh.MAX_RESERVES == 2
    assert set(rh.PART_SEEDS["P2"]) <= set(rh.SPENT_SEEDS)
    for part in ("P1", "P3"):
        assert not set(rh.PART_SEEDS[part]) & set(rh.SPENT_SEEDS), part
    assert set(rh.SPENT_SEEDS) == (
        set(range(15020, 15028)) | set(range(15030, 15038)) | set(range(15040, 15048))
        | set(range(15050, 15058)) | set(range(15060, 15068)) | set(range(15100, 15120))
    )  # fmt: skip
    for part, old in (("P2", range(15030, 15048)), ("P3", range(15050, 15068))) + (
        ("P2", P2_RERUN),
        ("P3", P3_RERUN),
    ):
        assert set(old) <= set(rh.READABLE_SEEDS[part]), part  # recorded data stays readable


def test_one_planted_invalid_seed_pulls_exactly_one_reserve_and_the_block_then_reads(monkeypatch):
    per, seeds = _p2_rerun(monkeypatch, 8, still=(3,))
    assert rh.reserves_needed(per, seeds) == 1
    with pytest.raises(ValueError, match="not read: needs reserve: 1 more"):
        rh.verdict(per, seeds)
    per, seeds = _p2_rerun(monkeypatch, 9, still=(3,))  # the reserve runs, and counts for every bar
    assert rh.reserves_needed(per, seeds) == 0
    v = rh.verdict(per, seeds)
    assert v["verdict"] == "PASS" and not v["unread"] and v["seeds"] == seeds, v
    block = v["structural_precondition"]
    assert block["invalid_seeds"] == [seeds[3]]  # it stays in the record ...
    assert seeds[3] not in block["moves"] and seeds[8] in block["moves"]
    assert not v["invalid_seeds"]  # ... excluded only from the bars where it is INVALID
    per[seeds[8]]["reds"]["O_cursor"] = False  # the reserve is a VALID seed: its miss is a RED
    assert rh.verdict(per, seeds)["verdict"] == "RED"
    per[seeds[8]]["reds"]["O_cursor"] = True
    per[seeds[8]]["c6"] = {"K3": False}  # and it counts for every OTHER bar too (c6 is every seed)
    assert rh.verdict(per, seeds)["R2-c6"] == "RED"


def test_a_mutant_reserves_needed_that_ignores_the_move_count_pulls_no_reserve(monkeypatch):
    per, seeds = _p2_rerun(monkeypatch, 8, still=(3,))
    assert rh.reserves_needed(per, seeds) == 1
    monkeypatch.setattr(rh, "_c3_precondition", _mutant)
    per, seeds = _p2_rerun(monkeypatch, 8, still=(3,))  # c3_moves is recomputed under the mutant
    assert rh.reserves_needed(per, seeds) == 0, "the mutant must read differently: red is blind"


def test_a_block_is_never_read_partial_or_out_of_order(monkeypatch):
    per, seeds = _p2_rerun(monkeypatch, 8)
    assert rh.reserves_needed(per, seeds) == 0 and rh.verdict(per, seeds)["verdict"] == "PASS"
    spent_mixed = list(P2_BLOCK[:4]) + seeds[:4]  # a spent block never mixes into a rerun
    for bad in (seeds[:5], seeds[:7] + [P2_RERUN[9]], seeds[1:] + seeds[:1], spent_mixed):
        # a mixed list spans two registered blocks: fail closed by identity, not the order message
        word = (
            "not in exactly one registered block" if bad is spent_mixed else "not read: a P2 block"
        )
        with pytest.raises(ValueError, match=word):
            rh.verdict({s: _per_seed() for s in bad}, bad)


@pytest.mark.parametrize("n, still, want", [(8, (0, 1), 2), (9, (0, 1), 1), (10, (0, 1), 0)])
def test_two_invalid_seeds_need_both_reserves_and_then_read(monkeypatch, n, still, want):
    per, seeds = _p2_rerun(monkeypatch, n, still=still)
    assert rh.reserves_needed(per, seeds) == want
    if want:
        with pytest.raises(ValueError, match="needs reserve"):
            rh.verdict(per, seeds)
    else:
        assert rh.verdict(per, seeds)["verdict"] == "PASS"


@pytest.mark.parametrize("n", [8, 9, 10])
def test_three_invalid_seeds_are_unread_even_with_both_reserves(monkeypatch, n):
    per, seeds = _p2_rerun(monkeypatch, n, still=(0, 1, 2))
    assert rh.reserves_needed(per, seeds) == rh.MAX_RESERVES + 1
    v = rh.verdict(per, seeds)
    assert v["verdict"] == "UNREAD" and v["unread"] and v["R2-c3"] == "UNREAD", v


def test_an_invalid_reserve_counts_too_so_two_plus_one_is_unread(monkeypatch):
    per, seeds = _p2_rerun(monkeypatch, 10, still=(0, 1, 9))  # 7 valid of 10 for O_cursor
    assert rh.reserves_needed(per, seeds) == 3
    assert rh.verdict(per, seeds)["verdict"] == "UNREAD"


def test_an_invalid_by_the_existing_rules_seed_is_not_valid_for_the_other_bars(monkeypatch):
    per, seeds = _p2_rerun(monkeypatch, 8)
    per[seeds[2]]["c2"] = {"I_K1_equal": True, "I_K2_differs": False}  # the I_K2 twin never differs
    assert rh.reserves_needed(per, seeds) == 1
    per, seeds = _p2_rerun(monkeypatch, 9)
    per[seeds[2]]["c2"] = {"I_K1_equal": True, "I_K2_differs": False}
    v = rh.verdict(per, seeds)  # a reserve covers it, but the seed stays counted: NOT MET stands
    assert v["invalid_seeds"] == [seeds[2]] and v["verdict"] == "NOT MET", v


def test_p3_one_saturated_seed_pulls_one_reserve_and_the_block_then_reads(monkeypatch):
    per, seeds = _p3_rerun(monkeypatch, 8, saturated=(0,))
    assert rh.reserves_needed(per, seeds) == 1
    with pytest.raises(ValueError, match="needs reserve"):
        rh.verdict(per, seeds)
    per, seeds = _p3_rerun(monkeypatch, 9, saturated=(0,))
    assert rh.reserves_needed(per, seeds) == 0
    v = rh.verdict(per, seeds)
    assert v["verdict"] == "PASS" and v["R2-c7"] == "PASS" and not v["invalid_seeds"], v
    assert v["positive_control_precondition"]["invalid_seeds"] == [seeds[0]]
    per, seeds = _p3_rerun(monkeypatch, 10, saturated=(0, 8, 9))  # saturated reserves leave 7
    assert rh.reserves_needed(per, seeds) == 3 and rh.verdict(per, seeds)["verdict"] == "UNREAD"


def test_p3_three_saturated_seeds_are_unread_even_with_both_reserves(monkeypatch):
    for n in (8, 10):
        per, seeds = _p3_rerun(monkeypatch, n, saturated=(0, 1, 2))
        assert rh.reserves_needed(per, seeds) == rh.MAX_RESERVES + 1
        assert rh.verdict(per, seeds)["verdict"] == "UNREAD"


def test_p3_a_mutant_that_ignores_the_saturation_pulls_no_reserve(monkeypatch):
    monkeypatch.setattr(rh, "_saturated", lambda model: False)
    per, seeds = _p3_rerun(monkeypatch, 8, saturated=(0,))  # c7_seed recomputed under the mutant
    assert rh.reserves_needed(per, seeds) == 0, "the mutant must read differently"


def test_the_dev_block_and_the_spent_blocks_keep_their_own_rules(monkeypatch):
    monkeypatch.delenv("R2_CONFIRMATORY_GO", raising=False)
    per = {s: _per_seed() for s in rh.DEV_SEEDS}
    assert rh.reserves_needed(per, list(rh.DEV_SEEDS)) == 0
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P2")
    assert rh.reserves_needed({s: _per_seed() for s in P2_BLOCK}, list(P2_BLOCK)) == 0


# ---- A12.5: a spent seed is never run again ---------------------------------------------------


@pytest.mark.parametrize("part, seed", [("P2", 15030), ("P2", 15047), ("P3", 15050), ("P3", 15067)])
def test_a_spent_seed_is_refused_by_every_execution_path(monkeypatch, tmp_path, part, seed):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", part)
    boom = lambda *a, **k: pytest.fail("the execution path went past the spent-seed refusal")  # noqa: E731
    monkeypatch.setattr(rh, "run_process", boom)
    monkeypatch.setattr(rh, "_fw_reference", boom)
    with pytest.raises(ValueError, match=f"SPENT.*{seed}|{seed}.*SPENT"):
        rh.check_seeds([seed])
    with pytest.raises(ValueError, match=str(seed)):
        rh.run_seed(seed, tmp_path)
    with pytest.raises(ValueError, match=str(seed)):
        rh.run_campaign(tmp_path, [seed])
    with pytest.raises(ValueError, match=str(seed)):
        rh.run_failwrite("fw_ref_A", seed, str(tmp_path / "o.json"))


def test_a_spent_p1_block_is_refused_to_run_but_its_data_stays_readable(monkeypatch):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P1")
    spent = tuple(range(15020, 15028))
    with pytest.raises(ValueError, match="SPENT"):  # explicit, not the licence error
        rh.check_seeds(spent)
    assert rh.check_seeds(spent, reading=True) == "P1"
    assert rh.check_seeds(rh.PART_SEEDS["P1"]) == "P1"  # P1's unspent 15010-17 is unchanged


def test_reading_recorded_spent_data_is_unaffected(monkeypatch):
    for part, block in (("P2", P2_BLOCK), ("P3", P3_BLOCK)):
        monkeypatch.setenv("R2_CONFIRMATORY_GO", part)
        assert rh.verdict({s: _per_seed() for s in block}, list(block))["part"] == part


def test_the_driver_reads_spent_data_but_never_runs_it(monkeypatch, tmp_path):
    driver = _load("r2_resumable_campaign")
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P2")
    seeds = ",".join(map(str, P2_BLOCK))
    with pytest.raises(ValueError, match="SPENT"):
        driver.main([str(tmp_path), "--seeds", seeds])
    with pytest.raises(SystemExit, match="not read: jobs without a row"):  # past the check: reading
        driver.main([str(tmp_path), "--read", "--seeds", seeds, "--label", "x"])


def test_the_campaign_runs_the_block_then_only_the_reserves_asked_for(monkeypatch, tmp_path):
    driver = _load("r2_resumable_campaign")
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P2")
    # P2 has no fresh block since 2026-12-10: the mechanism is pinned on the spent rerun block with
    # its spent check lifted for this test only (the P3 A12.6 block's run: test_r2_a126.py)
    monkeypatch.setattr(rh, "SPENT_SEEDS", tuple(s for s in rh.SPENT_SEEDS if s not in P2_RERUN))
    ran, still = [], {P2_RERUN[3]}

    def fake_jobs(out, seeds, heads, base_src, resume_check=True):
        ran.append(list(seeds))

    def fake_per(out, seeds, base_src):
        return {
            s: _per_seed(c3_moves=rh.c3_moves(_twin_rw(STILL if s in still else MOVED)))
            for s in seeds
        }

    read = []
    monkeypatch.setattr(driver, "run_jobs", fake_jobs)
    monkeypatch.setattr(driver, "per_seed_of", fake_per)
    monkeypatch.setattr(driver, "read", lambda out, seeds, base, label: read.append(list(seeds)))
    driver.campaign(tmp_path, list(P2_RERUN), ["r2"], None, "x")
    assert ran == [list(P2_RERUN[:8]), list(P2_RERUN[:9])] and read == [list(P2_RERUN[:9])]
    ran.clear()
    read.clear()
    still.clear()  # no invalid seed: the reserves are never run
    driver.campaign(tmp_path, list(P2_RERUN), ["r2"], None, "x")
    assert ran == [list(P2_RERUN[:8])] and read == [list(P2_RERUN[:8])]
    still.update(P2_RERUN[:3])  # three invalid: UNREAD with no reserve run at all
    ran.clear()
    read.clear()
    driver.campaign(tmp_path, list(P2_RERUN), ["r2"], None, "x")
    assert ran == [list(P2_RERUN[:8])] and read == [list(P2_RERUN[:8])]


# ---- A12.5: the attribution rule's reds (deviation 2) ------------------------------------------
# The rule "a fire with no fault latch must name what it moved" is conditional on the ABSENCE of the
# arm's own latch. Unconditional, it broke test_cursor_completed_step_intended_mismatch_still_fires
# and test_r3_omission_fault_provenance[mismatch-O_cursor], which fire by the arm's own latch.

OWN_PROBE = {"binding_valid": True, "redo_steps": 1, "mismatch_verified": True}
FOREIGN_PROBE = {"binding_valid": True, "redo_steps": 1, "foreign_exception": "OSError: x"}


def _latched(probe):
    arms = _arms()  # the O_cursor arm equals its twin on every compared record: empty attribution
    arms["O_cursor"].update(
        fault={"phase": "restore", "cause": "ValueError: R2 sleep redo digest/progress mismatch"},
        cursor_probe=dict(probe),
    )
    return arms


def _mutated(old, new):
    src = inspect.getsource(rh.seed_comparisons)
    assert old in src, "the mutation target moved"
    namespace = dict(vars(rh))
    exec(src.replace(old, new), namespace)  # noqa: S102
    return namespace["seed_comparisons"]


def test_the_arms_own_latch_firing_with_empty_attribution_counts_as_fired():
    c = rh.seed_comparisons(_latched(OWN_PROBE))
    assert c["attribution"]["O_cursor"] == [] and c["reds"]["O_cursor"] is True
    unconditional = _mutated('if arm.get("fault") is None:', "if True:")
    assert unconditional(_latched(OWN_PROBE))["reds"]["O_cursor"] is False, "the red is blind"


def test_a_foreign_latch_with_empty_attribution_reads_not_fired():
    c = rh.seed_comparisons(_latched(FOREIGN_PROBE))
    assert c["attribution"]["O_cursor"] == [] and c["reds"]["O_cursor"] is False
    assert "O_cursor" in c["incomplete"]  # a foreign fault makes the seed incomplete, never a fire
    unattributed = _latched({"binding_valid": True, "redo_steps": 1})  # no mismatch_verified
    assert rh.seed_comparisons(unattributed)["reds"]["O_cursor"] is False
    blind = _mutated('arm.get("fault") is not None and not attributed', "False")
    assert blind(_latched(unattributed["O_cursor"]["cursor_probe"]))["reds"]["O_cursor"] is True, (
        "the mutant that ignores the latch's provenance must fire, or the red is blind"
    )


# ---- A12.5 binding review: execute-refusal, block identity -----

RECORDED = {  # part -> recorded counted dir (per_seed.json, verdict.json) the verdict must re-read
    "P1": (COUNTED / "P1", range(15020, 15028)),
    "P2": (COUNTED / "P2", range(15040, 15048)),
    "P3": (COUNTED / "P3", range(15060, 15068)),
}
SPENT_BLOCKS = [
    range(15020, 15028),
    range(15030, 15038),
    range(15040, 15048),
    range(15050, 15058),
    range(15060, 15068),
]


@pytest.mark.parametrize("go", ["P1", "P2", "P3"])
@pytest.mark.parametrize("block", SPENT_BLOCKS, ids=lambda b: f"{b[0]}-{b[-1]}")
def test_every_spent_seed_is_refused_to_execute_in_every_part(monkeypatch, tmp_path, go, block):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", go)
    out = (str(tmp_path / "h"), str(tmp_path / "o.json"))
    for seed in (block[0], block[-1]):
        calls = (  # the real run_process: check_seeds is its first line, nothing is mocked
            lambda s=seed: rh.check_seeds([s]),
            lambda s=seed: rh.check_seeds([s], reading=False),
            lambda s=seed: rh.run_process("r2_K1", s, *out),
            lambda s=seed: rh.run_seed(s, tmp_path),
            lambda s=seed: rh.run_campaign(tmp_path, [s]),
            lambda s=seed: rh.run_failwrite("fw_ref_A", s, out[1]),
        )
        for call in calls:
            with pytest.raises(ValueError, match=rf"seeds \[[^\]]*{seed}[^\]]*\] are SPENT"):
                call()


def test_a_spent_seed_mixed_into_a_live_block_is_refused_naming_it(monkeypatch):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")  # the live block is P3's 15120-15129 now
    with pytest.raises(ValueError, match=r"\[15067\] are SPENT"):
        rh.check_seeds([15120, 15067])


def test_the_driver_main_refuses_a_spent_seed_on_its_run_path(monkeypatch, tmp_path):
    driver = _load("r2_resumable_campaign")
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P1")
    with pytest.raises(ValueError, match=r"\[15020\] are SPENT"):
        driver.main([str(tmp_path), "--seeds", "15020"])


def test_the_registry_covers_every_readable_seed_and_is_tagged():
    for part, entries in rh.BLOCKS.items():
        for label, e in entries.items():
            assert e["semantics"] in rh.SEMANTICS, (part, label)
    unregistered = {  # readable by the licence but in no block: `verdict` fails closed on them
        (part, s)
        for part, seeds in rh.READABLE_SEEDS.items()
        for s in seeds
        if not any(s in e["seeds"] or s in e["reserves"] for e in rh.BLOCKS[part].values())
    }
    assert unregistered == {("P2", 15038), ("P2", 15039), ("P3", 15058), ("P3", 15059)}
    tags = {(p, k): e["semantics"] for p, es in rh.BLOCKS.items() for k, e in es.items()}
    assert {k for k, t in tags.items() if t == "A12.5"} == {
        ("P2", "15100-15109"),
        ("P3", "15110-15119"),
    }
    assert {k for k, t in tags.items() if t == "A12.6"} == {("P3", "15120-15129")}
    assert tags[("dev", "15000-15007")] == tags[("P1", "15010-15017")] == "recorded"
    assert [e["reserves"] for e in rh.BLOCKS["P2"].values()][-1] == (15108, 15109)


def _read_recorded(part):
    d, seeds = RECORDED[part]
    per = {int(k): v for k, v in json.loads((d / "per_seed.json").read_text("utf-8")).items()}
    rec = json.loads((d / "verdict.json").read_text("utf-8"))
    return per, list(seeds), rec


def _bytes(v):
    return json.dumps(v, sort_keys=True).encode()


def _assert_recorded_identity(part):
    """The recorded block re-reads byte-identical to its verdict.json, under the old semantics."""
    per, seeds, rec = _read_recorded(part)
    assert rh.check_seeds(seeds, reading=True) == part
    assert rh._reserve_block(part, seeds) is False  # registered "recorded": the old rule
    v = rh.verdict(per, seeds)
    assert v["verdict"] == rec["verdict"]
    for k in (set(rec) - {"reading", "stamp"}) | {"invalid_seeds"}:
        assert _bytes(v[k]) == _bytes(rec[k]), k  # bars, lines, reds, invalid_seeds, scope ...


_NO_P1 = not (COUNTED / "P1" / "per_seed.json").exists()


@pytest.mark.skipif(_NO_P1, reason="no recorded counted data")
@pytest.mark.parametrize("part, word", [("P1", "PASS"), ("P2", "RED"), ("P3", "NOT MET")])
def test_recorded_blocks_reread_byte_identical_to_their_recorded_verdict(monkeypatch, part, word):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", part)
    _assert_recorded_identity(part)
    assert _read_recorded(part)[2]["verdict"] == word
    if part == "P3":
        assert _read_recorded(part)[2]["invalid_seeds"] == [15061]


@pytest.mark.skipif(_NO_P1, reason="no recorded counted data")
@pytest.mark.parametrize(
    "part, label", [("P1", "15020-15027"), ("P2", "15040-15047"), ("P3", "15060-15067")]
)
def test_mutant_a_recorded_entry_retagged_a12_5_fails_the_byte_identity_test(
    monkeypatch, part, label
):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", part)
    _assert_recorded_identity(part)  # green on the real registry
    bad = copy.deepcopy(rh.BLOCKS)
    bad[part][label]["semantics"] = "A12.5"
    monkeypatch.setattr(rh, "BLOCKS", bad)
    with pytest.raises(AssertionError):  # the semantics came from the entry, so the identity breaks
        _assert_recorded_identity(part)


def test_the_dev_block_reads_under_the_recorded_semantics(monkeypatch):
    monkeypatch.delenv("R2_CONFIRMATORY_GO", raising=False)
    seeds = list(rh.DEV_SEEDS)
    per = {s: _per_seed() for s in seeds}
    assert rh._reserve_block("dev", seeds) is False
    assert rh.reserves_needed(per, seeds) == 0
    assert rh.verdict(per, seeds)["part"] == "dev"


def test_a_planted_invalid_seed_in_15100_pulls_exactly_one_reserve_on_eight_valid(monkeypatch):
    per, seeds = _p2_rerun(monkeypatch, 8, still=(2,))
    assert rh._block_entry("P2", seeds)[0] == "15100-15109"
    assert rh._reserve_block("P2", seeds) is True
    assert rh.reserves_needed(per, seeds) == 1
    per, seeds = _p2_rerun(monkeypatch, 9, still=(2,))
    assert rh.reserves_needed(per, seeds) == 0
    assert rh.verdict(per, seeds)["part"] == "P2"


def test_mutant_retagging_the_dev_block_changes_what_verdict_decides(monkeypatch):
    monkeypatch.delenv("R2_CONFIRMATORY_GO", raising=False)
    bad = copy.deepcopy(rh.BLOCKS)
    bad["dev"]["15000-15007"]["semantics"] = "A12.5"
    monkeypatch.setattr(rh, "BLOCKS", bad)
    assert rh._reserve_block("dev", list(rh.DEV_SEEDS)) is True


@pytest.mark.parametrize("bad_tag", [None, "", "A12.4", "reserve"])
def test_an_untagged_or_unknown_entry_fails_closed(monkeypatch, bad_tag):
    per, seeds = _p2_rerun(monkeypatch, 8)
    bad = copy.deepcopy(rh.BLOCKS)
    if bad_tag is None:
        del bad["P2"]["15100-15109"]["semantics"]
    else:
        bad["P2"]["15100-15109"]["semantics"] = bad_tag
    monkeypatch.setattr(rh, "BLOCKS", bad)
    for call in (
        lambda: rh._reserve_block("P2", seeds),
        lambda: rh.reserves_needed(per, seeds),
        lambda: rh.verdict(per, seeds),
    ):
        with pytest.raises(ValueError, match="unmarked block fails closed"):
            call()


def test_a_block_missing_from_the_registry_fails_closed_naming_it(monkeypatch):
    per, seeds = _p2_rerun(monkeypatch, 8)
    bad = copy.deepcopy(rh.BLOCKS)
    del bad["P2"]["15100-15109"]
    monkeypatch.setattr(rh, "BLOCKS", bad)
    with pytest.raises(ValueError, match="15100.*no registry entry"):
        rh.verdict(per, seeds)
    with pytest.raises(ValueError, match="no registry entry"):
        rh.reserves_needed(per, seeds)


def test_the_semantics_is_not_a_numeric_range_test(monkeypatch):
    # a new block with the A12.5 tag in an arbitrary range gets the reserve rule; the same range
    # registered "recorded" does not: identity of the entry, not seed arithmetic, decides
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P2")
    new = tuple(range(16000, 16008))
    for tag, want in (("A12.5", True), ("recorded", False)):
        bad = copy.deepcopy(rh.BLOCKS)
        bad["P2"]["16000-16009"] = {"seeds": new, "reserves": (16008, 16009), "semantics": tag}
        monkeypatch.setattr(rh, "BLOCKS", bad)
        assert rh._reserve_block("P2", list(new)) is want
