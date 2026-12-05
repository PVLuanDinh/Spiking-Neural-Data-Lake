"""G6 / T114 part (a)'s deciding-integration order (`campaign_a`): controls first, R0, exact
sabotage schedules, C5 and the dp_floor liveness guard (2026-10-15 amendment A2/A4 (a)).
Constructed runs only."""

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
        run.refits = [[20, 36, c]]
        run.expected_refits = 1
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
        assert sched == ([2, 1] if arm in spc.SABOTAGE_OF else None), arm


def test_r0_needs_two_dev_seeds():
    verdicts, _ = spc.campaign_a(SEEDS, DEV[:1], runner=_fake(), controls=_ok)
    assert all("R0" in v.words for v in verdicts.values())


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
