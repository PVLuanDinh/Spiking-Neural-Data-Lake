"""G6 / T114 part (a)'s deciding-integration order (`campaign_a`): controls first, R0, exact
sabotage schedules, C5 and the dp_floor liveness guard (2026-10-15 amendment A2/A4 (a)).
Constructed runs only."""

import pytest

from snn_data_lake.instruments import sleep_pruner_census as spc

SEEDS = list(range(12011, 12019))
DEV = [12001, 12002]

# correct-of-total per arm: live wins over neuter and every sabotage/random twin
ACC = {
    "live": 30,
    "dp_neuter": 26,
    "dp_sabotage": 10,
    "dp_floor": 12,
    "ey_neuter": 26,
    "ey_sabotage": 10,
    "ll_neuter": 26,
    "ll_random": 10,
    "ll_sabotage": 10,
}


def _fake(floor_calls=5, cross=False, seen=None):
    def runner(seed, arm, *, ticks=spc.TICKS, schedule=None):
        if seen is not None:
            seen.append((seed, arm, None if schedule is None else list(schedule)))
        c = ACC[arm] + (seed % 3) * (2 if arm == "live" else 1)  # non-degenerate contrasts
        run = spc.ArmRun(seed=seed, arm=arm, ticks=ticks)
        run.nights = [[k, True, c] for k in range(1, 37)]
        run.night_ticks = [25 * k for k in range(1, 37)]
        run.refits = [[20 * k, 36, c] for k in range(1, 23)]
        run.ey_cuts = [[25 * k, 20 * k, 2 if k == 1 else 0] for k in range(1, 23)]
        run.expected_refits = 22
        run.ll = [[t, c, 36] for t in range(3)]
        run.ll_learned = 3
        run.removals = {pid: [[3, 2], [9, 1]] for pid in ("P-DP", "P-EY", "P-LL")}
        if cross and arm == "ey_neuter":
            run.removals["P-DP"] = [[1, 7]]  # before P-EY's first removal: a cross-pruner change
        run.work = {"P-DP": 100, "P-EY": 100, "P-LL": 100}
        run.floor_calls = floor_calls if arm == "dp_floor" else 0
        return run.finish()

    return runner


def _ok():
    return True, ""


def test_a_failed_control_halts_before_any_seed_runs():
    seen = []
    verdicts, runs = spc.campaign_a(
        SEEDS, DEV, runner=_fake(seen=seen), controls=lambda: (False, "C1")
    )
    assert runs == {} and seen == []
    assert all(v.disposition == "REFUSED" for v in verdicts.values())


def test_sabotage_twins_receive_the_live_arms_exact_schedule():
    seen = []
    spc.campaign_a(SEEDS, DEV, runner=_fake(seen=seen), controls=_ok)
    per_seed = [s for s in seen if s[0] == SEEDS[0]]
    assert per_seed[0][1] == "live"  # the live arm runs first
    for _seed, arm, sched in per_seed:
        want = [2, 1] if arm in spc.SABOTAGE_OF else None
        if arm == "ey_sabotage":  # amendment M: [grower tick, adopted cut] per refit
            want = [[20 * k, 2 if k == 1 else 0] for k in range(1, 23)]
        assert sched == want, arm


def test_r0_needs_two_dev_seeds():
    verdicts, _ = spc.campaign_a(SEEDS, DEV[:1], runner=_fake(), controls=_ok)
    # P-LL is refused earlier, by amendment F (no pinned harder held-out set)
    assert all("R0" in v.words for pid, v in verdicts.items() if pid != "P-LL")


def test_a_dead_floor_control_refuses_p_dp_only():
    verdicts, _ = spc.campaign_a(SEEDS, DEV, runner=_fake(floor_calls=0), controls=_ok)
    dp = verdicts["P-DP"]
    assert dp.disposition == "REFUSED" and any("never called" in r for r in dp.readings["refused"])
    assert verdicts["P-EY"].disposition != "REFUSED"


def test_a_c5_cross_pruner_change_refuses_that_pruner():
    verdicts, _ = spc.campaign_a(SEEDS, DEV, runner=_fake(cross=True), controls=_ok)
    ey = verdicts["P-EY"]
    assert ey.disposition == "REFUSED" and any("C5" in r for r in ey.readings["refused"])


def test_the_floor_control_stores_a_counted_decoy_that_is_none_of_the_recalled_patterns():
    stored = []

    class Attractor:
        def store(self, pattern, reps):
            stored.append((pattern, reps))

    class B:
        attractor = Attractor()
        _patterns = [frozenset(range(i * 6, i * 6 + 6)) for i in range(3)]

    brain = B()
    run = spc.ArmRun(seed=12001, arm="dp_floor", ticks=0)
    ((target, name, fn),) = spc._arm_patches(brain, "dp_floor", run, [])
    assert target is brain.attractor and name == "store"
    fn(brain._patterns[0], 1)
    fn(brain._patterns[1], reps=1)
    assert run.floor_calls == 2
    decoy = stored[0][0]
    assert all(p == decoy and r == 1 for p, r in stored), "every call writes the same seeded decoy"
    assert len(decoy) == 6 and decoy not in brain._patterns
    assert decoy == spc._dp_decoy(brain, 12001) != spc._dp_decoy(brain, 12002)


def test_the_harder_held_out_set_keeps_the_benchmarks_shape_and_its_own_stream():
    from snn_data_lake.sleep import lifelong_consolidation as lc

    held = spc.ll_heldout(12001, 0.25)
    assert [len(t) for t in held] == [40, 40, 40]
    assert [sorted({y for _, y in t}) for t in held] == [[0, 1], [2, 3], [4, 5]]
    assert all(len(x) == lc.D and all(0.0 <= v <= 1.0 for v in x) for t in held for x, _ in t)
    assert held == spc.ll_heldout(12001, 0.25) != spc.ll_heldout(12002, 0.25)
    assert held != spc.ll_heldout(12001, 0.30)


def test_the_choice_is_the_easiest_value_where_the_twin_is_under_the_pin_on_every_seed():
    sweep = {
        0.1: {1: 120, 2: 120},
        0.2: {1: 100, 2: 109},
        0.3: {1: 100, 2: 108},
        0.4: {1: 90, 2: 90},
    }
    assert spc.choose_ll_sigma(sweep) == 0.3
    assert spc.choose_ll_sigma({0.1: {1: 120}, 0.5: {1: 109}}) is None, (
        "no value: blind, none tried"
    )


def test_the_twin_only_sweep_reads_the_standalone_twin_and_is_repeatable():
    sweep = spc.ll_twin_sweep([12001], grid=(0.06, 0.50))
    assert sweep == spc.ll_twin_sweep([12001], grid=(0.06, 0.50))
    assert sweep[0.06][12001] == 120 and sweep[0.50][12001] < 120


def test_p_ll_is_refused_while_no_harder_set_is_pinned():
    assert spc.LL_SIGMA is None
    verdicts, _ = spc.campaign_a(SEEDS, DEV, runner=_fake(), controls=_ok)
    assert verdicts["P-LL"].disposition == "REFUSED"


# ---- P-DP pre-data lines (a) (b) (c), 2026-12-05 ----
def _dp_rows(neuter, live_gain):
    """Eight P-DP seeds: OFF accuracy per seed, live = OFF + gain where OFF is below the ceiling."""
    rows = []
    for i, off in enumerate(neuter):
        live = off + (live_gain + ((i % 2) - 0.5) * 1e-3 if off < 1.0 else 0.0)
        rows.append(
            {
                "seed": 12011 + i,
                "live": live,
                "neuter": off,
                "readable": off < 1.0,
                "sabotage": 0.6 - (i % 2) * 1e-3,
                "floor": 0.4 + (i % 2) * 1e-3,
                "removals_live": 5,
                "work_live": 10,
                "work_neuter": 10,
            }
        )
    return rows


def test_dp_benefit_half_is_inconclusive_when_off_is_at_the_ceiling():
    rows = _dp_rows([1.0] * 4 + [0.9] * 4, 0.02)  # 4 below the ceiling, DP_BENEFIT_MIN = 5 needed
    v = spc.decide_pruner("P-DP", rows, repeat_ok=True)
    assert v.disposition == "INCONCLUSIVE" and "Not a null" in v.words, v
    assert len(v.readings["R3_readable_seeds"]) == 4 and v.readings["R4"].met


def test_dp_benefit_half_is_read_on_the_below_ceiling_seeds_at_their_own_bar():
    rows = _dp_rows([1.0] * 3 + [0.9] * 5, 0.02)
    v = spc.decide_pruner("P-DP", rows, repeat_ok=True)
    assert v.disposition == "KEEP" and "beneficial" in v.words, v
    assert len(v.readings["R3"].diffs) == 5
    none = spc.decide_pruner("P-DP", _dp_rows([1.0] * 3 + [0.9] * 5, 0.0), repeat_ok=True)
    assert none.disposition == "RETIRE-OR-EXEMPT", none  # five readable seeds: a real "no benefit"
    assert spc.T_BAR_BY_N[5] > spc.T_BAR_BY_N[6] > spc.T_BAR_BY_N[7] > spc.T_BAR_BY_N[8]


def test_arm_run_marks_removals_not_recorded_and_carries_the_pair_count():
    fields = {f.name for f in spc.ArmRun.__dataclass_fields__.values()}
    assert {"removals_not_recorded", "dp_nonzero_pairs"} <= fields
    assert spc.ARM_PRUNER["dp_sabotage"] == "P-DP" and "live" not in spc.ARM_PRUNER


def test_dp_readable_seed_is_symmetric_and_a_disagreement_is_inconclusive():
    rows = _dp_rows([1.0] * 4 + [0.9] * 4, 0.02)
    # OFF at the ceiling, live below it: readable (not selected on OFF alone)
    rows[0].update(live=0.98, readable=True)
    v = spc.decide_pruner("P-DP", rows, repeat_ok=True)
    assert len(v.readings["R3_readable_seeds"]) == 5 and "R3_all_seeds" in v.readings
    # subset of five met, all eight (three zero ties dilute it) not met -> the halves disagree
    rows = _dp_rows([1.0] * 3 + [0.9] * 5, 0.02)
    for row, gain in zip(rows[3:], (0.0, 0.0, 0.01, 0.01, 0.02), strict=True):
        row["live"] = row["neuter"] + gain
    v = spc.decide_pruner("P-DP", rows, repeat_ok=True)
    assert not v.readings["R3_all_seeds"].met and len(v.readings["R3_readable_seeds"]) == 5
    assert v.disposition == "INCONCLUSIVE" and "disagree" in v.words, v


def _dp_runner(misses, removals=((150, 4),)):
    """The campaign's fake, with P-DP at the ceiling except {(arm, night): correct} on five seeds.
    Night k is read at tick 25k; the live arm first removes at tick 151, so night 7 is the first it
    can move."""
    base = _fake()

    def runner(seed, arm, **kw):
        run = base(seed, arm, **kw)
        run.removals["P-DP"] = [[10, 0], *([t + 1, n] for t, n in removals)]
        if arm == "dp_neuter":  # an OFF arm's own removal row must never be the one used
            run.removals["P-DP"] = [[1, 9]]
        if arm in ("live", "dp_neuter"):
            hit = misses if seed - SEEDS[0] < 5 else {}
            run.nights = [[k, True, hit.get((arm, k), 36)] for k in range(1, 37)]
        return run.finish()

    return runner


@pytest.mark.parametrize("night, seeds_read", [(2, 0), (6, 0), (7, 5), (20, 5)])
def test_a_miss_before_the_pruner_acted_does_not_make_a_seed_readable(night, seeds_read):
    both = {("live", night): 24, ("dp_neuter", night): 24}  # OFF equals live throughout
    verdicts, _ = spc.campaign_a(SEEDS, DEV, runner=_dp_runner(both), controls=_ok)
    v = verdicts["P-DP"]
    assert len(v.readings["R3_readable_seeds"]) == seeds_read
    # early misses alone never end in "no benefit"
    assert v.disposition == ("RETIRE-OR-EXEMPT" if seeds_read else "INCONCLUSIVE"), v


def test_a_seed_is_readable_from_either_arm_and_never_without_a_removal():
    for arm in ("live", "dp_neuter"):
        run = _dp_runner({(arm, 9): 24})
        assert spc.dp_readable(run(SEEDS[0], "live"), run(SEEDS[0], "dp_neuter"))
    none = _dp_runner({("live", 9): 24}, removals=())
    assert not spc.dp_readable(none(SEEDS[0], "live"), none(SEEDS[0], "dp_neuter"))


def test_the_campaign_takes_p_ll_level_only_from_a_pinned_attempt(tmp_path):
    import json

    rec = tmp_path / "ll.json"
    assert spc.ll_level(rec) is None
    pin = {"landing_pin": {"pin": spc.LANDING_PIN}}
    low = "REFUSED: the live arm is under the floor at the level"
    for body, want in (
        ({"started": True, "outcome": None, **pin}, None),
        ({"level": 0.4, "outcome": low, **pin}, None),
        ({"level": 0.4, "outcome": "LEVEL PINNED"}, None),  # void: no landing_pin
        ({"level": 0.4, "outcome": "LEVEL PINNED", "landing_pin": None}, None),
        ({"level": 0.4, "outcome": "LEVEL PINNED", "landing_pin": {"pin": "0" * 40}}, None),
        ({"level": 0.4, "outcome": "LEVEL PINNED", **pin}, 0.4),
    ):
        rec.write_text(json.dumps(body), encoding="utf-8")
        assert spc.ll_level(rec) == want
    base = _fake()

    def pinned(seed, arm, **kw):
        run = base(seed, arm, **kw)
        run.ll_level = 0.4
        return run.finish()

    verdicts, _ = spc.campaign_a(SEEDS, DEV, runner=pinned, controls=_ok)
    assert "F and G" not in str(verdicts["P-LL"].readings.get("refused"))
    blind, _ = spc.campaign_a(SEEDS, DEV, runner=base, controls=_ok)
    assert "F and G" in str(blind["P-LL"].readings["refused"])


# --- amendment M: the P-EY repair (2026-12-26).
@pytest.mark.parametrize("arm", spc.ARMS)
def test_every_arm_runs_on_a_real_brain_without_a_swallowed_sleep_fault(arm):
    from snn_data_lake.substrate.home import throwaway_home

    sched = {"dp_sabotage": [0, 0, 0], "ey_sabotage": [[40, 1]], "ll_sabotage": [0]}.get(arm)
    with throwaway_home():
        run = spc.run_arm(12031, arm, ticks=160, schedule=sched)
    assert run.expected_refits == len(run.refits) == len(run.ey_cuts) >= 3
    if arm == "ey_neuter":
        assert not any(n for *_, n in run.ey_cuts)
    if arm == "ey_sabotage":
        assert [t for _, t, n in run.ey_cuts if n] == [40] and run.sabotage_shortfall == 0


def test_an_arm_with_a_stale_signature_is_void_not_a_result(monkeypatch):
    from snn_data_lake.substrate.home import throwaway_home

    monkeypatch.setattr(spc, "_ey_neuter", lambda self, X, y, tol=0.0: 0)  # the 2026-10-06 form
    with throwaway_home(), pytest.raises(RuntimeError, match="swallowed sleep faults.*grow"):
        spc.run_arm(12031, "ey_neuter", ticks=90)


def _ey_runs(edit=None, n=22):
    runs = [spc.ArmRun(seed=1, arm=a, ticks=0) for a in ("live", "ey_neuter", "ey_sabotage")]
    for k, run in enumerate(runs):
        run.refits = [[20 * i, 10 + i, 5 + i - k] for i in range(1, n + 1)]
    if edit:
        edit(runs)
    return runs


def test_p_ey_scores_only_refits_every_arm_measured():
    def drop(*arms):
        return lambda runs: [runs[k].refits.pop(0) for k in arms]

    def shift(runs):
        runs[1].refits[4][1] += 1

    full, why = spc.ey_common(_ey_runs())
    assert why is None and full[0] > full[1] > full[2]
    accs, why = spc.ey_common(_ey_runs(drop(0, 1, 2)))  # missing in all three: allowed
    assert why is None and accs != full
    for edit in (drop(1), drop(0, 2), shift):
        accs, why = spc.ey_common(_ey_runs(edit))
        assert accs is None and "do not share" in why
    assert spc.ey_common(_ey_runs(n=spc.EY_MIN_REFITS))[1] is None
    assert "18 needed" in spc.ey_common(_ey_runs(n=spc.EY_MIN_REFITS - 1))[1]


def test_one_seed_without_a_removal_is_not_an_inert_pruner():
    rows = spc._constructed("P-EY", 0.9, 0.7, 0.5)
    rows[3]["removals_live"] = 0
    v = spc.decide_pruner("P-EY", rows, repeat_ok=True)
    assert v.disposition == "KEEP" and v.readings["inert_seeds"] == [3]
    for row in rows:
        row["removals_live"] = 0
    assert spc.decide_pruner("P-EY", rows, repeat_ok=True).disposition == "INERT"


@pytest.mark.parametrize("arm, twin", [("live", False), ("ll_sabotage", True)])
def test_a_real_brain_scores_the_pinned_level_as_the_attempts_sweep_does(monkeypatch, arm, twin):
    from snn_data_lake.sleep.lifelong_consolidation import LifelongConsolidator
    from snn_data_lake.substrate.home import throwaway_home

    level, born = spc.LL_G_GRID[0], LifelongConsolidator.__init__
    monkeypatch.setattr(spc, "ll_level", lambda: level)
    # the brain as the counted read ran it: its pruner is off since 2026-12-26 (section N)
    monkeypatch.setattr(
        LifelongConsolidator, "__init__", lambda *a, **k: born(*a, **{**k, "prune": True})
    )
    with throwaway_home():
        run = spc.run_arm(12031, arm, ticks=160)
    assert run.ll_level == level and run.ll_learned == 3
    assert [n for _, _, n in run.ll] == [40, 40, 40]
    alone = spc.ll_twin_sweep([12031], [level], per_mode=spc.LL_G_PER_MODE, twin=twin)
    assert sum(c for _, c, _ in run.ll) == alone[level][12031]


def test_the_live_brains_lifelong_learner_no_longer_prunes():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.sleep.lifelong_consolidation import LifelongConsolidator
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        brain = make_brain(seed=12031)
    pruned = LifelongConsolidator(dim=brain._ll.dim, budget=6, seed=12031)
    for i, task in enumerate(brain._ll_tasks):
        brain._ll.learn_task(i, task["train"])
        pruned.learn_task(i, task["train"])
    assert pruned.n_units == 6  # the red: what the retired prune left
    assert brain._ll.n_units == 12 and sorted(brain._ll.labels) == sorted([*range(6), *range(6)])


def test_the_attempts_marker_and_record_both_carry_the_pin(tmp_path):
    import json

    rec, pin, seen = tmp_path / "a.json", {"pin": spc.LANDING_PIN}, []

    def sweep(seeds, grid, **kw):
        seen.append(json.loads(rec.read_text(encoding="utf-8"))["landing_pin"])
        return {g: {s: 100 for s in seeds} for g in grid}

    spc.ll_reopening(rec, [1], sweep=sweep, pin=pin)
    assert seen[0] == pin and json.loads(rec.read_text(encoding="utf-8"))["landing_pin"] == pin
    assert spc.ll_level(rec) == spc.LL_G_GRID[0]


# --- amendment G machinery. Reds seed 12031 only: 12041-12048 are the one attempt, never read ----
def test_the_reopening_set_is_the_training_mixture_on_its_own_stream():
    from snn_data_lake.sleep import lifelong_consolidation as lc

    held = spc.ll_heldout(12031, 0.25, spc.LL_G_PER_MODE)
    assert [len(t) for t in held] == [40, 40, 40] and held != spc.ll_heldout(12031, 0.25)
    assert (
        spc.LL_G_PER_MODE[0] * lc.TRAIN_PER_MODE[1] == spc.LL_G_PER_MODE[1] * lc.TRAIN_PER_MODE[0]
    )
    assert spc.LL_G_GRID[:9] == spc.LL_SIGMA_GRID and spc.LL_G_GRID[-1] == 0.80
    assert spc.LL_G_SEEDS == tuple(range(12041, 12049)) and spc.LL_G_LIVE_FLOOR == 72


def test_the_reopening_reads_the_twin_alone_first_and_the_live_arm_only_as_a_gate(tmp_path):
    calls = []

    def sweep(seeds, grid, *, per_mode, twin=True):
        calls.append((tuple(grid), per_mode, twin))
        if twin:
            return {g: {s: (120 if g < 0.3 else 100) for s in seeds} for g in grid}
        return {g: {s: live for s in seeds} for g in grid}

    live = 80
    out = spc.ll_reopening(tmp_path / "a.json", [1, 2], sweep=sweep)
    with pytest.raises(RuntimeError, match="ONE attempt"):
        spc.ll_reopening(tmp_path / "a.json", [1, 2], sweep=sweep)
    assert len(calls) == 2, "a second run reads nothing"
    assert out["level"] == 0.3 and out["outcome"] == "LEVEL PINNED"
    assert calls == [(spc.LL_G_GRID, (15, 5), True), ((0.3,), (15, 5), False)]
    live = 71
    assert spc.ll_reopening(tmp_path / "b.json", [1, 2], sweep=sweep)["outcome"].startswith(
        "REFUSED: the live arm"
    )
    calls.clear()
    blind = spc.ll_reopening(
        tmp_path / "c.json",
        [1],
        sweep=lambda s, g, **k: calls.append(k) or {x: {1: 120} for x in g},
    )
    assert blind["outcome"].startswith("REFUSED: no level") and blind["live"] is None
    assert len(calls) == 1, "the live arm is not read when no level is chosen"


# --- amendment I: the landing-head pin refuses before any seed is read ---
def _git(repo, *a):
    import subprocess

    return subprocess.run(
        ["git", "-C", str(repo), *a], check=True, capture_output=True, text=True
    ).stdout.strip()


def _pin_repo(tmp_path):
    import hashlib
    import json

    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "t@t")
    _git(tmp_path, "config", "user.name", "t")
    pkg = tmp_path / "src/snn_data_lake"
    (pkg / "instruments").mkdir(parents=True)
    (tmp_path / "tools").mkdir()
    (pkg / "engine.py").write_text("brain = 1\n")
    (pkg / "neutral.py").write_text("x = 1\n")
    (pkg / "instruments/g6_x.py").write_text("inst = 1\n")
    (tmp_path / "tools/determinism_baseline.json").write_text("{}\n")
    (tmp_path / ".gitignore").write_text("src/snn_data_lake/_native.*\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "pin")
    pin = _git(tmp_path, "rev-parse", "HEAD")
    (pkg / "neutral.py").write_text("x = 1  # reviewed neutral edit\n")
    blob = _git(tmp_path, "hash-object", "src/snn_data_lake/neutral.py")
    pyd = pkg / "_native.so"
    pyd.write_bytes(b"kernel")
    side = {
        "build_fp": "fp",
        "pyd": "_native.so",
        "pyd_sha256": hashlib.sha256(b"kernel").hexdigest(),
    }
    (pkg / "_native.build.json").write_text(json.dumps(side))
    return pin, {"src/snn_data_lake/neutral.py": blob}


def _pin(tmp_path, pin, blobs, loaded=None):
    return spc.landing_pin(
        tmp_path,
        pin,
        exempt=("src/snn_data_lake/instruments/g6_*.py",),
        blobs=blobs,
        loaded=loaded or tmp_path / "src/snn_data_lake/_native.so",
    )


def test_the_pin_passes_on_its_own_tree_and_records_the_instrument(tmp_path):
    pin, blobs = _pin_repo(tmp_path)
    rec = _pin(tmp_path, pin, blobs)
    assert rec["pin"] == rec["head"] == pin and len(rec["instrument_digest"]) == 64
    assert (rec["build_fp"], rec["pyd_sha256"]) == ("fp", spc.hashlib.sha256(b"kernel").hexdigest())
    (tmp_path / "src/snn_data_lake/instruments/g6_x.py").write_text("inst = 2\n")
    moved = _pin(tmp_path, pin, blobs)  # an allowlisted instrument floats; its digest says so
    assert moved["instrument_digest"] != rec["instrument_digest"]
    (tmp_path / "src/snn_data_lake/instruments/g6_new.py").write_text("y = 1\n")
    assert _pin(tmp_path, pin, blobs)["instrument_digest"] != moved["instrument_digest"]


@pytest.mark.parametrize(
    "change",
    [
        "edit",
        "untracked",
        "ignored_py",
        "baseline",
        "neutral_file",
        "native",
        "sidecar",
        "hidden",
        "second_ext",
        "loaded_elsewhere",
        "space_name",
    ],
)
def test_red_any_brain_side_change_refuses_before_any_seed(tmp_path, change):
    pin, blobs = _pin_repo(tmp_path)
    pkg = tmp_path / "src/snn_data_lake"
    if change == "edit":
        (pkg / "engine.py").write_text("brain = 2\n")
    elif change == "untracked":
        (pkg / "new.py").write_text("x = 1\n")
    elif change == "ignored_py":
        (pkg / "_native.py").write_text("x = 1\n")  # ignored by .gitignore, still source
    elif change == "baseline":
        (tmp_path / "tools/determinism_baseline.json").write_text("{} \n")
    elif change == "neutral_file":
        (pkg / "neutral.py").write_text("x = 2\n")  # the blob-pinned file may not float
    elif change == "native":
        (pkg / "_native.so").write_bytes(b"other kernel")
    elif change == "sidecar":
        (pkg / "_native.build.json").unlink()
    elif change == "second_ext":
        (pkg / "_native.cpython-315t-x86_64-linux-gnu.so").write_bytes(b"stale kernel")
    elif change == "loaded_elsewhere":
        with pytest.raises(spc.PinRefused, match="imports"):
            _pin(tmp_path, pin, blobs, loaded=tmp_path / "elsewhere/_native.so")
        return
    elif change == "space_name":
        (pkg / "a b.py").write_text("x = 1\n")  # a name git would quote without -z
    else:
        _git(tmp_path, "update-index", "--assume-unchanged", "src/snn_data_lake/engine.py")
        (pkg / "engine.py").write_text("brain = 3\n")
    with pytest.raises(spc.PinRefused, match="amendment I"):
        _pin(tmp_path, pin, blobs)


def test_red_a_run_under_another_freeze_refuses_and_head_is_not_compared():
    rec = {"pin": "p", "instrument_digest": "d", "build_fp": "b", "pyd_sha256": "s", "head": "h1"}
    assert spc.check_freeze(rec, {**rec, "head": "h2"}) is rec
    for k in spc.FREEZE_KEYS:
        with pytest.raises(spc.PinRefused, match=k):
            spc.check_freeze(rec, {**rec, k: "other"})


def test_red_the_cli_pins_before_admitting_a_seed_and_refuses_unpinned_dev_runs(
    tmp_path, monkeypatch
):
    import json

    calls = []
    monkeypatch.setattr(spc, "admit_seed", lambda s: calls.append(s))
    monkeypatch.setattr(spc, "landing_pin", lambda: (_ for _ in ()).throw(spc.PinRefused("x")))
    freeze = tmp_path / "freeze.json"
    freeze.write_text(json.dumps({}))
    for argv in (
        ["--pinned", str(freeze), "--arm", "12001", "live"],
        ["--ll-reopening", str(freeze)],
    ):
        with pytest.raises(spc.PinRefused):
            spc._cli(argv)
    assert calls == [], "a refused pin must stop before any seed is admitted"
    for argv in (["--arm", "12001", "live"], ["--census", "--seed", "12001"]):
        with pytest.raises(spc.PinRefused, match="--pinned"):
            spc._cli(argv)


def test_the_freeze_recomputes_build_fp_and_refuses_a_stale_sidecar(tmp_path, monkeypatch):
    import json

    rec = {"pin": "p", "instrument_digest": "d", "build_fp": "b", "pyd_sha256": "s", "head": "h"}
    monkeypatch.setattr(spc, "landing_pin", lambda: rec)
    monkeypatch.setattr(spc, "_build_fp_now", lambda: "other")
    with pytest.raises(spc.PinRefused, match="build_fp"):
        spc._cli(["--write-freeze", str(tmp_path / "stale.json")])
    assert not (tmp_path / "stale.json").exists()
    monkeypatch.setattr(spc, "_build_fp_now", lambda: "b")
    spc._cli(["--write-freeze", str(tmp_path / "f.json")])
    assert json.loads((tmp_path / "f.json").read_text())["build_fp"] == "b"


def test_red_amendment_g_refuses_when_it_cannot_fetch(tmp_path):
    _pin_repo(tmp_path)  # no origin remote: the fetch fails, so another machine's attempt is unseen
    with pytest.raises(spc.PinRefused, match="fetch"):
        spc._fetched(tmp_path)


def test_red_amendment_g_record_in_any_commit_refuses_a_second_attempt(tmp_path):
    _pin_repo(tmp_path)
    rec = tmp_path / spc.LL_G_RECORD
    spc._ll_record_unused(tmp_path, spc.LL_G_RECORD)  # unused: passes
    rec.parent.mkdir(parents=True)
    rec.write_text("{}")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "g")
    _git(tmp_path, "rm", "-q", spc.LL_G_RECORD)
    assert not rec.exists()
    with pytest.raises(spc.PinRefused, match="ONE attempt"):
        spc._ll_record_unused(tmp_path, spc.LL_G_RECORD)


def test_red_a_crash_mid_attempt_leaves_the_attempt_spent(tmp_path):
    def crash(*a, **k):
        raise MemoryError("killed mid-sweep")

    with pytest.raises(MemoryError):
        spc.ll_reopening(tmp_path / "g.json", [1], sweep=crash)
    assert spc.json.loads((tmp_path / "g.json").read_text())["started"] is True
    with pytest.raises(RuntimeError, match="ONE attempt"):
        spc.ll_reopening(tmp_path / "g.json", [1], sweep=crash)
