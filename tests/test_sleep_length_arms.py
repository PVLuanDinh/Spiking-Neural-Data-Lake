"""G6 (e): the night-length arms: what a set of records is refused for, and the carrier rule. The
arms run brains in their own processes (one end-to-end case here, on a constructed-red seed)."""

import copy
import json

import pytest

from snn_data_lake.instruments import sleep_length_arms as sla
from snn_data_lake.instruments import sleep_plasticity_ab as ab

SEED = 16900
SEEDS = ab.SEED_SETS["dev"]


def _record(arm, seed=SEED, right=15):
    stages = sla.stages_of(arm, seed)
    total = sla.stages_total(stages)
    taught = sla.stages_total(s for s in stages if s[0] != "rem")
    parts = 1 if arm in ("NONE", sla.ONE_BOUT) else len(sla.night_parts(stages, seed))
    one = {"forward": total, "taught": taught, "before": "start", "after": "end"}
    one |= {"writes": taught, "moved": 1.0, "rem_pools": [], "wall_s": 0.1, "cpu_s": 0.1}
    runs = [{**one, "parts": [parts, parts]}]
    if arm.endswith(sla.TWO_PROCESSES):
        cut = {**one, "forward": 32, "taught": 32, "after": "mid", "parts": [1, parts]}
        runs = [cut, {**runs[0], "forward": total - 32, "taught": taught - 32, "before": "mid"}]
    return {
        "arm": arm,
        "seed": seed,
        "processes": runs,
        "restored": [1] * right + [0] * (20 - right),
        "margin": 0.5,
        "eval_before": "e",
        "eval_after": "e",
    }


def test_the_self_check_runs_and_the_arms_are_twenty():
    sla.main()
    assert len(sla.ARMS) == len(set(sla.ARMS)) == 20


def test_a_full_set_of_good_records_has_no_fault():
    assert sla.faults([_record(arm) for arm in sla.ARMS]) == []


def _change(path, value):
    def do(rec):
        *way, last = path
        for k in way:
            rec = rec[k]
        rec[last] = value

    return do


@pytest.mark.parametrize(
    "arm, change, named",
    [
        ("FLAT-LONG", _change(["processes", 0, "forward"], 1281), "WORK"),
        ("STAGED-SHORT", _change(["processes", 0, "taught"], 80), "WORK"),
        ("SHUFFLED-MEDIUM", _change(["processes", 0, "parts", 0], 1), "UNFINISHED"),
        ("NONE", _change(["processes", 0, "before"], "another"), "START"),
        ("NONE", _change(["eval_after"], "learned"), "EVALUATION"),
        ("STAGED-LONG-STOPPED", _change(["processes", 1, "before"], "lost"), "STOP"),
        ("STAGED-LONG-KILLED", _change(["processes", 0, "parts", 0], 2), "STOP"),
        ("STAGED-LONG-KILLED", _change(["processes", 1, "after"], "other"), "CONTINUED"),
        ("STAGED-LONG-STOPPED", _change(["margin"], 0.4), "CONTINUED"),
    ],
)
def test_each_fault_is_named(arm, change, named):
    recs = [_record(a) for a in sla.ARMS]
    change(recs[sla.ARMS.index(arm)])
    assert f"{named} {arm} {SEED}" in sla.faults(recs)


def test_a_stopped_night_without_its_uninterrupted_twin_is_a_fault():
    assert sla.faults([_record("STAGED-LONG-STOPPED")]) == [f"CONTINUED STAGED-LONG-STOPPED {SEED}"]


@pytest.mark.parametrize(
    "gains, chosen",
    [
        ({}, None),
        ({"FLAT-MEDIUM": 3, "FLAT-LONG": 4}, "FLAT-MEDIUM"),  # the shortest that beats none
        ({"STAGED-SHORT": 3, "FLAT-SHORT": 3}, "FLAT-SHORT"),  # staged must beat flat too
        ({"STAGED-SHORT": 5, "FLAT-SHORT": 2}, "STAGED-SHORT"),
        ({"STAGED-SHORT": 3}, "STAGED-SHORT"),
        ({"SHUFFLED-LONG": 5, "FLATN-LONG": 5}, None),  # only flat and staged are candidates
    ],
)
def test_the_carrier_is_the_shortest_night_that_beats_none(gains, chosen):
    recs = [_record(arm, s, 10 + gains.get(arm, 0)) for arm in sla.ARMS for s in SEEDS]
    # a spread in every difference: one without any is never read as a win
    for r in recs:
        r["restored"][-1] = int(r["arm"].startswith(("NONE", "FLAT")[r["seed"] % 2]))
    assert sla.carrier(recs, SEEDS)[0] == chosen


@pytest.mark.parametrize("spoiled", [False, True])
def test_a_faulty_set_chooses_no_carrier(tmp_path, capsys, spoiled):
    recs = [_record(arm, s) for arm in sla.ARMS for s in SEEDS]
    if spoiled:
        recs[0]["eval_after"] = "learned"
    for r in recs:
        (tmp_path / f"{r['arm']}_{r['seed']}.json").write_text(json.dumps(r), encoding="ascii")
    sla._cli(["read", "--out", str(tmp_path)])
    out = capsys.readouterr().out
    assert ("no carrier: the records are faulty" in out) is spoiled
    assert ("carrier for (c):" in out) is not spoiled


def test_only_the_exposed_practice_seeds_run(tmp_path):
    with pytest.raises(SystemExit, match="refused"):
        sla._cli(["run", "--out", str(tmp_path), "--seeds", "16100", "--arms", "NONE"])


@pytest.mark.slow
@pytest.mark.pool  # spawns brain child pythons; never beside xdist
def test_a_night_stopped_or_killed_ends_as_the_uninterrupted_one(tmp_path):
    """Six real processes: same weights, same answers; and a changed record is caught."""
    arms = ["STAGED-SHORT", "STAGED-SHORT-STOPPED", "STAGED-SHORT-KILLED"]
    recs = [sla.run_arm(str(tmp_path), arm, SEED) for arm in arms]
    assert sla.faults(recs) == []
    assert [len(r["processes"]) for r in recs] == [1, 2, 2]
    bad = copy.deepcopy(recs)
    bad[2]["processes"][1]["after"] = bad[2]["processes"][0]["after"]
    assert sla.faults(bad) == [f"CONTINUED STAGED-SHORT-KILLED {SEED}"]
