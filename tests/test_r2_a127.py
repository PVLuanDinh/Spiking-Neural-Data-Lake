"""A12.7 (2026-12-10, joint A+B): the sequential P3 block. Seeds run in order up to A127_CAP and the
block stops at its A127_VALID-th non-degenerate seed; R2-c7 is read on exactly those. Synthetic
records only (no process runs): a fresh block is registered here as the claim will register it."""

import json

import pytest
from test_r2_a12 import _load, _per_seed
from test_r2_a126 import _a126_arms, _counts, _no_prior
from test_r2_instr_fix import _k1g_arms, _k1g_rec

from snn_data_lake.instruments import replay_hydration as rh

BLOCK = tuple(range(15300, 15300 + rh.A127_CAP))


@pytest.fixture
def a127_block(monkeypatch):
    """A P3 block registered under "A12.7", as the one-line claim (A127_BLOCK) registers it."""
    monkeypatch.setitem(
        rh.BLOCKS["P3"],
        f"{BLOCK[0]}-{BLOCK[-1]}",
        {"seeds": BLOCK, "reserves": (), "semantics": "A12.7"},
    )
    monkeypatch.setitem(rh.PART_SEEDS, "P3", BLOCK)
    monkeypatch.setitem(rh.READABLE_SEEDS, "P3", rh.READABLE_SEEDS["P3"] + BLOCK)
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    return list(BLOCK)


def _rec(kind, seed):
    """One seed's record: "ok" (valid, fired), "deg" (HOLDOUT_DEGENERATE, zero draws), "nh"
    (NO_HEADROOM after 64 draws), "miss" (valid, the control did not move: NOT MET), "inc" (an
    incomplete arm: O_buf exited 1)."""
    arms = _a126_arms()
    if kind == "deg":
        arms["K1g_PERM"] = {
            "role": "K1g_PERM",
            "before": _k1g_rec("K1g_PERM")["before"],
            "perm": rh._k1g_perm(_no_prior(_counts(34, 1)), seed),
        }
    elif kind == "nh":
        arms["K1g_PERM"] = {
            "role": "K1g_PERM",
            "before": _k1g_rec("K1g_PERM")["before"],
            "perm": {
                "draws": 64,
                "prior_score": None,
                "invalid": rh.K1G_PERM_NO_HEADROOM,
                "log": [1.0] * 64,
            },
        }
    elif kind == "inc":  # an arm that died: exit 1 with its stderr tail, no row
        arms["O_buf"] = {"role": "O_buf", "error": "exit 1", "stderr": "Traceback\nboom"}
    elif kind == "miss":
        arms["K1g_PERM"]["model"]["W"] = arms["twin_K1g"]["model"]["W"]
    return _per_seed(c7=rh.c7_seed(arms, "A12.7"))


def _per(seeds, kinds):
    return {s: _rec(k, s) for s, k in zip(seeds, kinds, strict=False)}


def test_it_stops_at_exactly_the_8th_non_degenerate_seed(a127_block):
    kinds = ["ok", "deg", "ok", "ok", "deg", "ok", "ok", "ok", "deg", "ok", "ok"]
    seeds = a127_block[: len(kinds)]
    per = _per(seeds, kinds)
    for n in range(len(kinds)):  # running until the 8th "ok", which is seeds[10]
        seq = rh.a127_sequence(per, a127_block, seeds[:n])
        assert seq["state"] == "running" and seq["next"] == a127_block[n]
    seq = rh.a127_sequence(per, a127_block, seeds)
    assert seq["state"] == "stopped" and seq["stop_seed"] == seeds[10] and seq["next"] is None
    assert seq["read"] == [s for s, k in zip(seeds, kinds, strict=True) if k == "ok"]
    v = rh.verdict(per, seeds)
    assert v["verdict"] == "PASS" and v["R2-c7"] == "PASS" and v["seeds"] == seq["read"], v
    assert v["sequential"]["degeneracy_block"] == "3 of 11"
    assert v["sequential"]["degeneracy_running"] == "8 of 37"  # 5 of 26 before the block
    assert v["sequential"]["report_only_a126"] == [15121, 15122, 15123, 15125, 15126]


def test_a_degenerate_seed_never_counts_toward_the_8(a127_block):
    kinds = ["deg"] * 5 + ["ok"] * 7
    seq = rh.a127_sequence(_per(a127_block, kinds), a127_block, a127_block[:12])
    assert seq["state"] == "running" and len(seq["read"]) == 7 and len(seq["degenerate"]) == 5
    one_class = _per(a127_block[:1], ["ok"])
    arms = _a126_arms()
    arms["K1g_PERM"] = {
        "role": "K1g_PERM",
        "before": _k1g_rec("K1g_PERM")["before"],
        "perm": rh._k1g_perm(_no_prior(_counts(35)), a127_block[0]),
    }
    one_class[a127_block[0]] = _per_seed(c7=rh.c7_seed(arms, "A12.7"))
    seq = rh.a127_sequence(one_class, a127_block, a127_block[:1])
    assert seq["degenerate"] == [a127_block[0]], "ONE_CLASS is degenerate too (class counts)"


def test_no_seed_past_the_stop_is_ever_run_or_read(a127_block, monkeypatch, tmp_path):
    per = _per(a127_block, ["ok"] * 9)
    with pytest.raises(ValueError, match="ran past the A12.7 stop"):
        rh.a127_sequence(per, a127_block, a127_block[:9])
    with pytest.raises(ValueError, match="ran past the A12.7 stop"):
        rh.verdict(per, a127_block[:9])
    driver = _load("r2_campaign")
    kinds = ["ok", "deg"] + ["ok"] * 18
    ran, read = [], []

    def jobs(o, s, h, b, resume_check=True):
        ran.append(list(s))

    monkeypatch.setattr(driver, "run_jobs", jobs)
    monkeypatch.setattr(driver, "per_seed_of", lambda o, s, b: _per(s, kinds))
    monkeypatch.setattr(driver, "read", lambda o, s, b, label: read.append(list(s)))
    driver.campaign(tmp_path, a127_block, ["r2"], None, "counted P3 A12.7, win32")
    assert ran == [a127_block[: n + 1] for n in range(9)], "one seed at a time, checked after each"
    assert read == [a127_block[:9]] and not set(a127_block[9:]) & set(sum(ran, []))


def test_a_cap_reached_with_7_valid_reads_unread_and_lists_no_unspent(a127_block):
    kinds = ["ok"] * 7 + ["deg"] * 13
    per = _per(a127_block, kinds)
    with pytest.raises(ValueError, match="has not stopped"):
        rh.verdict(per, a127_block[:19])
    v = rh.verdict(per, a127_block)
    assert v["verdict"] == "UNREAD" and v["R2-c7"] == "UNREAD" and v["unread"], v
    assert v["sequential"]["state"] == "cap" and v["sequential"]["unspent"] == []
    assert v["sequential"]["degeneracy_block"] == "13 of 20"


def test_unused_seeds_are_listed_unspent(a127_block):
    per = _per(a127_block, ["ok"] * 8)
    v = rh.verdict(per, a127_block[:8])
    assert v["verdict"] == "PASS" and v["sequential"]["unspent"] == a127_block[8:]


def test_a_valid_seed_whose_control_does_not_fire_reads_not_met_not_unread(a127_block):
    per = _per(a127_block, ["ok"] * 3 + ["miss"] + ["ok"] * 4)
    v = rh.verdict(per, a127_block[:8])
    assert v["verdict"] == "NOT MET" and v["R2-c7"] == "NOT MET" and not v["unread"], v
    assert v["invalid_seeds"] == [a127_block[3]]


def test_the_first_no_headroom_seed_stops_the_block_unread_naming_it(a127_block):
    """Frozen (B's wording, A's addition): the first NO_HEADROOM seed STOPS the block; no further
    seed runs, the block reads UNREAD (c7 back to both reviewers), and the reading names that seed
    with its draw count and its per-draw prior scores."""
    per = _per(a127_block, ["ok"] * 2 + ["nh"] + ["ok"] * 5)
    seq = rh.a127_sequence(per, a127_block, a127_block[:3])
    assert seq["state"] == "stopped_no_headroom" and seq["stop_seed"] == a127_block[2]
    assert seq["next"] is None and seq["unspent"] == a127_block[3:]
    v = rh.verdict(per, a127_block[:3])
    assert v["verdict"] == "UNREAD" and v["R2-c7"] == "UNREAD" and v["unread"], v
    nh = v["sequential"]["no_headroom"]
    assert nh["seed"] == a127_block[2] and nh["draws"] == 64
    assert nh["prior_scores"] == [1.0] * 64


def test_no_seed_after_a_no_headroom_stop_is_ever_run_or_read(a127_block, monkeypatch, tmp_path):
    per = _per(a127_block, ["ok", "nh", "ok"])
    with pytest.raises(ValueError, match="ran past the A12.7 stop"):
        rh.a127_sequence(per, a127_block, a127_block[:3])
    with pytest.raises(ValueError, match="ran past the A12.7 stop"):
        rh.verdict(per, a127_block[:3])
    driver = _load("r2_campaign")
    kinds = ["ok", "deg", "nh"] + ["ok"] * 17
    ran, read = [], []
    monkeypatch.setattr(
        driver, "run_jobs", lambda o, s, h, b, resume_check=True: ran.append(list(s))
    )
    monkeypatch.setattr(driver, "per_seed_of", lambda o, s, b: _per(s, kinds))
    monkeypatch.setattr(driver, "read", lambda o, s, b, label: read.append(list(s)))
    driver.campaign(tmp_path, a127_block, ["r2"], None, "counted P3 A12.7, win32")
    assert ran == [a127_block[: n + 1] for n in range(3)] and read == [a127_block[:3]]


def test_an_a127_block_refuses_a_k1g_pos_record(a127_block):
    per = _per(a127_block, ["ok"] * 8)
    per[a127_block[2]] = _per_seed(c7=rh.c7_seed(_k1g_arms()))
    with pytest.raises(ValueError, match="K1g_POS"):
        rh.verdict(per, a127_block[:8])


def test_a_mutant_that_stops_on_a_control_outcome_is_caught(a127_block, monkeypatch):
    per = _per(a127_block, ["ok", "miss"] + ["ok"] * 7)
    monkeypatch.setattr(rh, "_a127_degenerate", lambda c7: not c7.get("positive_control"))
    with pytest.raises(ValueError, match="class counts only"):
        rh.a127_sequence(per, a127_block, a127_block[:9])


def test_a127_is_a_p3_tag_that_reads_k1g_perm():
    assert "A12.7" in rh.SEMANTICS and "A12.7" in rh.PERM_SEMANTICS
    assert rh.A127_CAP == 20 and rh.A127_VALID == 8
    assert rh.K1G_PERM_NO_HEADROOM not in rh.A127_DEGENERATE


def test_the_claimed_a127_block_is_registered_executable_and_sequential(monkeypatch):
    """Claimed 2026-12-10 after the A and B freeze; the spent A12.6 block (15120-15129, its unrun
    reserves 15128-15129 included: block seeds are spent by rule) is readable, never executable."""
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    block = rh.A127_BLOCK
    assert len(block) == rh.A127_CAP and rh.PART_SEEDS["P3"] == block
    assert not set(block) & set(rh.SPENT_SEEDS) and rh.check_seeds(block) == "P3"
    assert rh._p3_semantics(block) == "A12.7"
    assert block == tuple(range(15130, 15150))
    assert set(range(15120, 15130)) <= set(rh.SPENT_SEEDS)
    assert set(range(15120, 15130)) <= set(rh.READABLE_SEEDS["P3"])
    with pytest.raises(ValueError, match="SPENT"):
        rh.check_seeds([15128])


# ---- A12.7 incomplete-arm ruling (A+B, 2026-12-10) -----------------------------------------------


def test_an_incomplete_arm_stops_the_block_unread_and_names_it(a127_block):
    per = _per(a127_block, ["ok", "ok", "inc"] + ["ok"] * 6)
    seq = rh.a127_sequence(per, a127_block, a127_block[:3])
    assert seq["state"] == "stopped_incomplete" and seq["stop_seed"] == a127_block[2]
    assert seq["next"] is None and seq["unspent"] == a127_block[3:]
    assert a127_block[2] not in seq["read"] + seq["degenerate"]
    with pytest.raises(ValueError, match="ran past the A12.7 stop"):
        rh.a127_sequence(per, a127_block, a127_block[:4])
    v = rh.verdict(per, a127_block[:3])
    assert v["verdict"] == "UNREAD" and v["R2-c7"] == "UNREAD" and v["unread"], v
    inc = v["sequential"]["incomplete"]
    assert inc["seed"] == a127_block[2] and inc["arm"] == "O_buf" and inc["error"] == "exit 1"
    assert inc["last_row"] is None and inc["log_tail"].endswith("boom")


def test_the_driver_stops_at_an_incomplete_seed_and_runs_or_reads_nothing_after_it(
    a127_block, monkeypatch, tmp_path
):
    driver = _load("r2_campaign")
    kinds = ["ok", "deg", "inc"] + ["ok"] * 17
    ran, read = [], []
    monkeypatch.setattr(
        driver, "run_jobs", lambda o, s, h, b, resume_check=True: ran.append(list(s))
    )
    monkeypatch.setattr(driver, "per_seed_of", lambda o, s, b: _per(s, kinds))
    monkeypatch.setattr(driver, "read", lambda o, s, b, label: read.append(list(s)))
    with pytest.raises(SystemExit, match=rf"seed {a127_block[2]} has an incomplete arm"):
        driver.campaign(tmp_path, a127_block, ["r2"], None, "counted P3 A12.7, win32")
    assert ran == [a127_block[: n + 1] for n in range(3)] and read == []


@pytest.fixture
def jobs(a127_block, monkeypatch):
    """The real driver over fake jobs: `plan[seed]` lists the kind of each attempt in turn (its last
    kind repeats); a row's arms carry only the kind, scored by `_rec`."""
    driver = _load("r2_campaign")
    plan, calls = {}, {}

    def run_job(seed, head, base_src, scratch):
        n = calls[seed] = calls.get(seed, 0) + 1
        kinds = plan.get(seed, ["ok"])
        return {"seed": seed, "head": head, "arms": {"kind": kinds[min(n, len(kinds)) - 1]}}

    monkeypatch.setattr(driver, "run_job", run_job)
    monkeypatch.setattr(driver, "stamp", dict)
    seeds_of = {}

    def comparisons(arms, base=None):
        return _rec(arms["kind"], seeds_of["s"])

    def per_seed_of(out, seeds, base_src, real=driver.per_seed_of):
        out_ = {}
        for s in seeds:
            seeds_of["s"] = s
            out_.update(real(out, [s], base_src))
        return out_

    monkeypatch.setattr(rh, "seed_comparisons", comparisons)
    monkeypatch.setattr(driver, "per_seed_of", per_seed_of)
    return driver, plan


def _campaign(driver, out, block):
    return driver.campaign(out, block, ["r2"], None, "counted P3 A12.7, win32")


def test_an_outside_kill_reruns_the_seed_once_from_scratch_and_the_verdict_discloses_it(
    a127_block, jobs, tmp_path
):
    driver, plan = jobs
    killed = a127_block[1]
    plan[killed] = ["inc", "ok"]
    with pytest.raises(SystemExit, match="incomplete arm"):
        _campaign(driver, tmp_path, a127_block)
    driver.outside_kill(tmp_path, killed, "machine restart at 03:10", ["r2"], None)
    rows = driver.load(tmp_path / "rows.jsonl")
    assert rows[(killed, "r2")]["attempt"] == 2 and rows[(killed, "r2")]["arms"]["kind"] == "ok"
    gone = (tmp_path / "discarded-rows.jsonl").read_text(encoding="utf-8")
    assert '"inc"' in gone and '"inc"' not in (tmp_path / "rows.jsonl").read_text("utf-8")
    _campaign(driver, tmp_path, a127_block)
    v = json.loads((tmp_path / "verdict.json").read_text(encoding="utf-8"))
    assert v["verdict"] == "PASS" and v["seeds"] == a127_block[:8], v
    events = [(e["event"], e["seed"]) for e in v["outside_kills"]]
    assert events == [("cause", killed), ("discarded", killed)]
    assert v["outside_kills"][0]["cause"] == "machine restart at 03:10"


def test_a_second_incomplete_run_after_the_flag_stops_the_block_and_the_flag_is_refused(
    a127_block, jobs, tmp_path
):
    driver, plan = jobs
    killed = a127_block[1]
    plan[killed] = ["inc"]
    with pytest.raises(SystemExit, match="incomplete arm"):
        _campaign(driver, tmp_path, a127_block)
    driver.outside_kill(tmp_path, killed, "lock yield", ["r2"], None)
    with pytest.raises(SystemExit, match=rf"seed {killed} has an incomplete arm"):
        _campaign(driver, tmp_path, a127_block)
    with pytest.raises(SystemExit, match="already reran once"):
        driver.outside_kill(tmp_path, killed, "lock yield again", ["r2"], None)
    driver.read(tmp_path, a127_block[:2], None, "counted P3 A12.7, win32")
    v = json.loads((tmp_path / "verdict.json").read_text(encoding="utf-8"))
    assert v["verdict"] == "UNREAD" and v["sequential"]["incomplete"]["seed"] == killed
    assert [e["event"] for e in v["outside_kills"]] == ["cause", "discarded"]


def test_the_flag_is_refused_on_a_complete_seed_without_a_cause_and_after_a_read(
    a127_block, jobs, tmp_path, monkeypatch
):
    driver, plan = jobs
    plan[a127_block[2]] = ["inc"]
    with pytest.raises(SystemExit, match="incomplete arm"):
        _campaign(driver, tmp_path, a127_block)
    before = (tmp_path / "rows.jsonl").read_text(encoding="utf-8")
    with pytest.raises(SystemExit, match="last attempt is complete"):
        driver.outside_kill(tmp_path, a127_block[0], "power loss", ["r2"], None)
    assert (tmp_path / "rows.jsonl").read_text(encoding="utf-8") == before
    assert [e["event"] for e in driver.kill_log(tmp_path)] == ["cause", "refused_complete"]
    block = ",".join(map(str, a127_block))
    with pytest.raises(SystemExit, match="needs --cause"):
        driver.main([str(tmp_path), "--outside-kill", str(a127_block[2]), "--seeds", block])
    driver.read(tmp_path, a127_block[:3], None, "counted P3 A12.7, win32")
    with pytest.raises(SystemExit, match="cause comes before a read"):
        driver.outside_kill(tmp_path, a127_block[2], "controller deadline", ["r2"], None)


def test_a_mutant_that_keeps_the_discarded_rows_is_caught_before_any_read(
    a127_block, jobs, tmp_path, monkeypatch
):
    driver, plan = jobs
    killed = a127_block[1]
    plan[killed] = ["inc", "ok"]
    with pytest.raises(SystemExit, match="incomplete arm"):
        _campaign(driver, tmp_path, a127_block)
    monkeypatch.setattr(driver, "_discard_rows", lambda out, seed: 0)
    driver.outside_kill(tmp_path, killed, "machine restart", ["r2"], None)
    with pytest.raises(SystemExit, match="an outside kill discarded"):
        _campaign(driver, tmp_path, a127_block)
    assert not (tmp_path / "verdict.json").exists()
