"""specs/022 T111 (G3) P4b: the growth campaign's score, verdict and isolation (2.8, 2.12a).

No learner runs here: the arm runners wait on the grown-segment port (owner question #2). These
tests charge what the instrument itself decides -- the failure penalty grid, the restricted score,
ruling 9 vs 9a on a degenerate sample, the 'fewer neurons' licence, preflight, and campaign
isolation (C13's fixture reds).
"""

import sys

import pytest

from snn_data_lake.instruments import growth_campaign as gc

OK = {"solved": True, "future_solved": True, "size": 18}
FAIL = {"solved": False, "future_solved": False, "size": None}


@pytest.mark.parametrize("batch,penalty", [(9, 54), (1, 53), (4, 56), (13, 65)])
def test_failure_penalty_is_the_next_grid_size_above_the_budget(batch, penalty):
    assert gc.failure_penalty(52, batch) == penalty and penalty > 52


def test_failure_penalty_refuses_nonpositive():
    with pytest.raises(ValueError):
        gc.failure_penalty(0, 9)


def test_restricted_score_penalises_every_kind_of_failure():
    assert gc.restricted_score(OK, 52, 9) == 18
    assert gc.restricted_score(FAIL, 52, 9) == 54
    assert (
        gc.restricted_score({**OK, "future_solved": False}, 52, 9) == 54
    )  # validation solve, future fails
    with pytest.raises(ValueError):
        gc.restricted_score({**OK, "size": None}, 52, 9)


def test_ruling_9_and_9a_read_a_degenerate_sample_differently():
    assert not gc.superiority("d", [9.0] * 8).met  # superiority: NOT MET
    assert gc.non_inferiority("e", [9.0] * 8).met  # NI: common value > 0 MET
    assert not gc.non_inferiority("e", [0.0] * 8).met


def _arm(extra, sizes=(18, 27, 18, 27, 18, 27, 18, 27)):
    return [{**OK, "size": s + extra * (i % 3)} for i, s in enumerate(sizes)]


def test_primary_passes_on_a_planted_win_and_licenses_fewer_neurons_only_when_both_solve():
    both = gc.primary(
        {"TARGETED": _arm(0), "PRESIZED_SELECTED": _arm(18), "RANDOM": _arm(27)}, 52, 9
    )
    assert both["pass"] and both["fewer_neurons"]
    # RANDOM never solves: the contrast still passes on the penalty, but it is a solve-rate result
    only_rate = gc.primary(
        {"TARGETED": _arm(0), "PRESIZED_SELECTED": _arm(18), "RANDOM": [FAIL] * 8}, 52, 9
    )
    assert only_rate["pass"] and not only_rate["fewer_neurons"]
    assert only_rate["solve_rates"] == {"TARGETED": 8, "PRESIZED_SELECTED": 8, "RANDOM": 0}


def test_primary_is_not_met_when_either_contrast_fails_or_is_degenerate():
    tied = gc.primary(
        {"TARGETED": _arm(0), "PRESIZED_SELECTED": _arm(0), "RANDOM": _arm(18)}, 52, 9
    )
    assert not tied["pass"] and not tied["D_sel"]["met"]
    uniform = (
        gc.primary(  # every seed wins by exactly one batch: ruling 9, degenerate reads NOT MET
            {
                "TARGETED": _arm(0),
                "PRESIZED_SELECTED": [{**OK, "size": o["size"] + 9} for o in _arm(0)],
                "RANDOM": [{**OK, "size": o["size"] + 9} for o in _arm(0)],
            },
            52,
            9,
        )
    )
    assert uniform["D_sel"]["contrast"].degenerate and not uniform["pass"]


def test_primary_below_the_floor_is_not_met():
    small = gc.primary(
        {"TARGETED": _arm(0), "PRESIZED_SELECTED": _arm(4), "RANDOM": _arm(4)}, 52, 9
    )
    assert not small["pass"]  # mean difference under one batch of 9


def test_primary_refuses_unpaired_arms():
    with pytest.raises(ValueError):
        gc.primary(
            {"TARGETED": _arm(0), "PRESIZED_SELECTED": _arm(0)[:7], "RANDOM": _arm(0)}, 52, 9
        )


@pytest.mark.parametrize("n", [0, 7])
def test_primary_refuses_any_seed_count_but_the_registered_eight_by_name(n):
    # the read uses the 7-d.f. bar (paired_contrast.T_BAR), so any other n reads at the wrong d.f.
    with pytest.raises(ValueError, match="exactly 8 paired seeds"):
        gc.primary(
            {"TARGETED": _arm(0)[:n], "PRESIZED_SELECTED": _arm(9)[:n], "RANDOM": _arm(9)[:n]},
            52,
            9,
        )


def _outcomes(n, solved_by_control):
    """n paired seeds: TARGETED solves everywhere at 18; the controls solve at 36 on the first
    `solved_by_control` seeds and fail on the rest."""
    ctl = [{**OK, "size": 36} if i < solved_by_control else FAIL for i in range(n)]
    return {"TARGETED": [{**OK, "size": 18}] * n, "PRESIZED_SELECTED": ctl, "RANDOM": ctl}


def test_t_bar_follows_the_registered_seed_count():
    # the bar is the (S - 1)-d.f. one: registered bars only, never 1.895 by fallback
    assert gc.t_bar(8) == gc.pc.T_BAR
    assert gc.t_bar(31) == gc.pc.T_BAR_S31
    with pytest.raises(ValueError, match="no registered t bar"):
        gc.t_bar(10)


def test_primary_refuses_a_seed_count_with_no_registered_bar_by_name(monkeypatch):
    monkeypatch.setattr(gc, "CONFIRMATORY_SEEDS", tuple(range(9100, 9110)))
    with pytest.raises(ValueError, match="no registered t bar for 9 d.f."):
        gc.primary(_outcomes(10, 10), 52, 9)


def test_primary_reads_the_bar_of_the_registered_seed_count(monkeypatch):
    monkeypatch.setattr(gc, "CONFIRMATORY_SEEDS", tuple(range(9100, 9131)))  # S = 31
    seen = []
    real = gc.pc.contrast

    def spy(name, diffs, bar=gc.pc.T_BAR):
        seen.append(bar)
        return real(name, diffs, bar)

    monkeypatch.setattr(gc.pc, "contrast", spy)
    gc.primary(_outcomes(31, 31), 52, 9)
    assert seen == [gc.pc.T_BAR_S31, gc.pc.T_BAR_S31]


@pytest.mark.parametrize("solved,licensed", [(23, False), (24, True)])
def test_fewer_neurons_licence_is_the_registered_fraction_of_the_seed_count(
    monkeypatch, solved, licensed
):
    # 6 of 8 registered = 3/4; at S = 31 that is 24 solving seeds (23 is not enough)
    monkeypatch.setattr(gc, "CONFIRMATORY_SEEDS", tuple(range(9100, 9131)))
    got = gc.primary(_outcomes(31, solved), 52, 9)
    assert got["D_sel"]["fewer_neurons"] is licensed


# ---- preflight
def test_preflight_refuses_foreign_partial_and_ungated_confirmatory_seeds(monkeypatch):
    for bad in ([], [9000, 9000], [123], [8000], [9100], [9100, 9101], [9300, 9301]):
        with pytest.raises(PermissionError):
            gc.preflight(bad)
    with pytest.raises(PermissionError):  # the exact block still needs the written go
        gc.preflight(list(gc.CONFIRMATORY_SEEDS))
    gc.preflight(list(gc.CONFIRMATORY_SEEDS), go="lead, written")
    monkeypatch.setattr(gc, "G3_BOARD_CLAIM", None)  # without the board claim (amendment (b))
    with pytest.raises(PermissionError, match="board claim"):
        gc.preflight(list(gc.CONFIRMATORY_SEEDS), go="lead, written")
    gc.preflight(list(gc.DEV_SEEDS[:3]))
    gc.preflight(list(gc.RED_SEEDS[:3]))


@pytest.mark.parametrize("go", [False, "", " ", "\n", 0, 1, ["written"]])
def test_preflight_requires_the_go_to_be_a_non_empty_string(go):
    with pytest.raises(PermissionError):
        gc.preflight(list(gc.CONFIRMATORY_SEEDS), go=go)


@pytest.mark.parametrize("gap", [9116, 9199, 9216, 9299, 9316, 9500, 9899])
def test_preflight_refuses_seeds_in_the_unregistered_gaps_of_g3s_block(gap):
    with pytest.raises(PermissionError, match="no registered block"):
        gc.preflight([gap])


def test_protected_seed_blocks_sit_outside_g3s_block():
    assert not set(gc.FAMILIES[0]) & {
        *range(300, 362),
        6000,
        6001,
        *range(6100, 6108),
        *range(7000, 7008),
    }
    assert all(gc.BLOCK[0] <= s < gc.BLOCK[1] for fam in gc.FAMILIES for s in fam)


# ---- campaign isolation (2.12a, C13's fixture reds)
def test_each_arm_gets_its_own_fresh_home(tmp_path):
    a = gc.arm_home(tmp_path, "primary", 9000, "TARGETED")
    b = gc.arm_home(tmp_path, "primary", 9000, "RANDOM")
    assert a != b and a.is_dir() and b.is_dir()
    with pytest.raises(FileExistsError):
        gc.arm_home(tmp_path, "primary", 9000, "TARGETED")
    with pytest.raises(ValueError):
        gc.arm_home(tmp_path, "primary", 9000, "NOPE")
    with pytest.raises(PermissionError):
        gc.arm_home(tmp_path, "primary", 123, "TARGETED")


def test_a_home_under_the_live_lake_is_refused(tmp_path, monkeypatch):
    from snn_data_lake.substrate import home

    monkeypatch.setattr(home, "_default_live_home", lambda: str(tmp_path / "live"))
    (tmp_path / "live").mkdir()
    with pytest.raises(home.LiveHomeRefused):
        gc.arm_home(tmp_path / "live", "primary", 9000, "TARGETED")


def test_arms_with_different_ledger_snapshots_refuse_to_pair(tmp_path):
    f1, f2 = tmp_path / "a.bin", tmp_path / "b.bin"
    f1.write_bytes(b"ledger")
    f2.write_bytes(b"ledger")
    same = gc.pair_snapshots([gc.snapshot_digest(f1), gc.snapshot_digest(f2)])
    assert same == gc.snapshot_digest(f1)
    f2.write_bytes(b"ledger+1")  # the red: one arm inherited another's spend
    with pytest.raises(PermissionError):
        gc.pair_snapshots([gc.snapshot_digest(f1), gc.snapshot_digest(f2)])
    with pytest.raises(PermissionError):
        gc.pair_snapshots([])


def test_child_without_its_home_refuses_and_a_matching_home_starts(tmp_path):
    with pytest.raises(PermissionError):
        gc.child_home(["x"], {"NORD_HOME": str(tmp_path)})  # no --home
    with pytest.raises(PermissionError):
        gc.child_home(["x", "--home", str(tmp_path)], {})  # no NORD_HOME
    with pytest.raises(PermissionError):
        gc.child_home(["x", "--home", str(tmp_path)], {"NORD_HOME": str(tmp_path / "other")})
    assert gc.child_home(["x", "--home", str(tmp_path)], {"NORD_HOME": str(tmp_path)}) == tmp_path


def test_child_home_refuses_a_home_holding_an_alias_to_the_live_lake(tmp_path, monkeypatch):
    # home.require_isolated_home scans every entry; assert_not_live_home alone does not
    import os

    from snn_data_lake.substrate import home

    live = tmp_path / "live"
    live.mkdir()
    (live / "brain_lake.bin").write_bytes(b"lake")
    monkeypatch.setattr(home, "_default_live_home", lambda: str(live))
    iso = tmp_path / "arm"
    iso.mkdir()
    try:
        os.symlink(live / "brain_lake.bin", iso / "brain_lake.bin")
    except OSError as exc:
        pytest.skip(f"cannot create a symlink here: {exc}")
    with pytest.raises(home.LiveHomeRefused):
        gc.child_home(["x", "--home", str(iso)], {"NORD_HOME": str(iso)})


def test_launch_hands_the_home_as_argument_and_environment(tmp_path):
    code = (
        "import sys;from snn_data_lake.instruments import growth_campaign as gc;"
        "print(gc.child_home(sys.argv[1:]))"
    )
    done = gc.launch([sys.executable, "-c", code], tmp_path)
    assert done.returncode == 0 and str(tmp_path) in done.stdout, done.stderr
    bare = gc.subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )
    assert (
        bare.returncode != 0 and "PermissionError" in bare.stderr
    )  # a child launched bare refuses


def _listing(path):
    return sorted(str(p) for p in path.rglob("*"))


@pytest.mark.parametrize("sub", [(), ("newsub", "deeper")])
def test_a_refused_arm_home_creates_nothing_under_the_live_lake(tmp_path, monkeypatch, sub):
    # G7's probe: the guard ran AFTER mkdir(parents=True), so a refusal left directories behind
    from snn_data_lake.substrate import home

    live = tmp_path / "live"
    live.mkdir()
    monkeypatch.setattr(home, "_default_live_home", lambda: str(live))
    before = _listing(live)
    with pytest.raises(home.LiveHomeRefused):
        gc.arm_home(live.joinpath(*sub), "primary", 9000, "TARGETED")
    assert _listing(live) == before


def test_arm_home_refuses_a_name_that_could_leave_the_root(tmp_path):
    before = _listing(tmp_path)  # the conftest may already hold a home here
    for bad in ("../x", "a/b", "a\\b", "C:x", ""):
        with pytest.raises(ValueError):
            gc.arm_home(tmp_path, bad, 9000, "TARGETED")
    assert _listing(tmp_path) == before


def test_the_old_block_9100_9115_is_refused_by_name_and_the_moved_block_is_9400_9415():
    """Dated pre-data amendment 2026-12-05 (b): 9100-9105 are exposed to F32's probe and 9106-9115
    withdrawn; neither is confirmatory or reserve for any row, with or without a go or a claim."""
    assert gc.CONFIRMATORY_SEEDS == tuple(range(9400, 9408))
    assert gc.RESERVE_SEEDS == tuple(range(9408, 9416))
    assert gc.G3_BOARD_CLAIM["line"] == 47 and len(gc.G3_BOARD_CLAIM["sha256"]) == 64
    for old in (range(9100, 9108), range(9108, 9116), range(9100, 9106), [9106, 9107]):
        with pytest.raises(PermissionError, match="old block 9100-9115"):
            gc.preflight(list(old), go="lead, written")
    assert not set(gc.EXPOSED_F32) & gc.REGISTERED and not set(gc.WITHDRAWN) & gc.REGISTERED


def test_the_retention_block_9440_9455_and_the_confirmatory_block_admit_none_of_each_others_seeds():
    """Amendment (j), re-dated: two distinct families side by side; 9600-9615 is not registered."""
    assert gc.RETENTION_SEEDS == tuple(range(9440, 9448))
    assert gc.RETENTION_RESERVE_SEEDS == tuple(range(9448, 9456))
    families = (
        gc.CONFIRMATORY_SEEDS,
        gc.RESERVE_SEEDS,
        gc.RETENTION_SEEDS,
        gc.RETENTION_RESERVE_SEEDS,
    )
    assert sum(len(f) for f in families) == len(set().union(*families)) == 32
    for mixed in (
        gc.CONFIRMATORY_SEEDS[:7] + gc.RETENTION_SEEDS[:1],
        gc.RETENTION_SEEDS[:7] + gc.RESERVE_SEEDS[:1],
        gc.RETENTION_SEEDS + gc.RETENTION_RESERVE_SEEDS[:1],
    ):
        with pytest.raises(PermissionError, match="not that exact block"):
            gc.preflight(mixed, go="a written go")
    with pytest.raises(PermissionError, match="written go"):
        gc.preflight(gc.RETENTION_SEEDS)
    with pytest.raises(PermissionError, match="no registered block"):
        gc.preflight(tuple(range(9600, 9608)), go="a written go")


def test_a_carried_sequence_runs_its_second_problem_with_the_first_one_held(tmp_path, monkeypatch):
    """One-grower record section 25 point 3: `held=` by construction. A second arm on the first
    arm's learner goes through run_held_arm with the first arm held; on its own learner, as before.
    The runs are stubbed (the real carried run: tests/test_g3_arm_port.py)."""
    import types

    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger

    path = tmp_path / "l.bin"

    def make_ledger():
        return Ledger(path, BudgetValues(first=52, beta=2.0))

    calls = []

    def first_run(name, arm, ledger, **run):
        calls.append(("run_arm", arm.problem_id))
        if arm.problem_id == gc.SEQUENCE[0]:  # the first problem: solved with positive spend
            ledger.open_problem(arm.problem_id, 4)
            ledger.record_run(arm.problem_id)
            ledger.record_spend(arm.problem_id, 9, evals=0)
            ledger.record_attempt(arm.problem_id, True, 1)
        return {"solved": True}

    def held_run(cell, arm, ledger, held_arms, **run):
        calls.append(("run_held_arm", cell, arm.problem_id, [h.problem_id for h in held_arms]))
        ledger.open_problem(arm.problem_id, 4)
        return {"solved": False}

    monkeypatch.setattr(gc, "run_arm", first_run)
    monkeypatch.setattr(gc, "run_held_arm", held_run)
    monkeypatch.setattr(gc, "fresh_baseline", lambda p: 9)
    monkeypatch.setattr(gc, "CARRIED_CHECK_OPENED", "fixture: planted")  # r2: the route opted in
    shared = object()

    def carried(pid, first):
        return types.SimpleNamespace(problem_id=pid, learner=shared)

    out = gc.sequence_outcome(carried, make_ledger, path)
    assert out["state"] == "READ"
    assert calls == [
        ("run_arm", gc.SEQUENCE[0]),
        ("run_held_arm", "C1", gc.SEQUENCE[1], [gc.SEQUENCE[0]]),
    ]


def test_every_contrast_reports_each_arms_admitted_units_and_changes_no_statistic():
    """g3-growth-loop.md addendum (g) r2 (A): disclosure only. A comparator that admitted more units
    than TARGETED and lost is flagged; outcomes with no count give None; the verdict stays."""
    bare = _outcomes(8, 4)
    counted = {
        arm: [{**o, "admitted": 45 if arm == "RANDOM" else 18} for o in rows]
        for arm, rows in bare.items()
    }
    plain, out = gc.primary(bare, 52, 9), gc.primary(counted, 52, 9)
    assert plain["D_rand"]["admitted"] == {"RANDOM": [None] * 8, "TARGETED": [None] * 8}
    assert plain["D_rand"]["comparator_admitted_more"] is None
    assert out["D_rand"]["admitted"] == {"RANDOM": [45] * 8, "TARGETED": [18] * 8}
    assert out["D_rand"]["comparator_admitted_more"] is True
    assert out["D_sel"]["comparator_admitted_more"] is False
    extra = ("admitted", "comparator_admitted_more")
    for name in ("D_sel", "D_rand"):
        assert {k: v for k, v in out[name].items() if k not in extra} == {
            k: v for k, v in plain[name].items() if k not in extra
        }
    assert (out["pass"], out["fewer_neurons"], out["solve_rates"]) == (
        plain["pass"],
        plain["fewer_neurons"],
        plain["solve_rates"],
    )
